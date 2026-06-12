#!/usr/bin/env python3
"""Enumerate recent Claude Code sessions from the on-disk transcript store.

Read-only. Writes nothing. Reads ~/.claude/projects/<encoded-cwd>/<session-id>.jsonl,
which Claude Code already maintains for every session, and emits a JSON array of the
most-recently-active sessions so the /restart skill can list them or match a pasted
snippet to the right one.

The verification anchor is the BOTTOM of the chat. When you recover a crashed session you
are looking at the last things that were said on the frozen screen, so this script surfaces
the last few messages (in chronological order) as the thing you match against -- not what
the session was about at the start.

Design notes (these are load-bearing, not incidental):
  * The glob is exactly one level deep (projects/*/*.jsonl). That captures real session
    transcripts and excludes subagent sidechains, which live one level deeper in
    <session-id>/subagents/agent-*.jsonl. Do not make the glob recursive.
  * We TAIL each transcript (seek from the end) instead of reading it whole. Sessions
    can be many megabytes; we only need the last exchange, so a full read would be
    pointlessly slow on exactly the busy sessions you most want to recover.
  * We TOLERATE a corrupt/truncated trailing JSON line. An unclean shutdown -- the
    crash case this whole tool exists for -- frequently leaves the last line half-written.
    A naive json.loads over every line would choke on precisely the sessions we care about.
  * We run during the crash window, when Claude Code may be rotating/deleting transcripts
    underneath us. Every filesystem touch is guarded so one vanished file can't abort the
    whole scan and leave the caller with empty output -- the worst failure for a recovery tool.
  * We read `cwd` from INSIDE the transcript content, not by decoding the folder name.
    The folder name is the path with '/' swapped for '-', which is lossy when the path
    itself contains dashes/underscores (a documented source of --resume bugs).
  * The transcript JSON schema is observed, not a documented contract -- it can drift. If it
    does, message extraction silently yields nothing, so main() emits a stderr warning when
    most sessions come back with no readable messages, turning silent rot into a visible signal.
  * session_id == the .jsonl filename without extension.
"""

import argparse
import glob
import json
import os
import sys
import time

PROJECTS_DIR = os.path.expanduser("~/.claude/projects")
TAIL_LINES = 200  # generous enough to surface several text messages past tool-call noise

# Claude Code injects these system blobs as user/assistant text. They are machine noise to a
# human trying to recognize a session by its last words, so they are dropped from previews.
SYSTEM_PREFIXES = (
    "<command-",
    "<local-command",
    "<task-notification",
    "<bash-input",
    "<bash-stdout",
    "<system-reminder",
)


def safe_mtime(path):
    """Modification time, or 0.0 if the file vanished (rotated/deleted mid-scan)."""
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


def tail_lines(path, n, block=8192):
    """Return up to the last n non-empty lines, reading only from the end of the file."""
    try:
        with open(path, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            data = b""
            # Read backwards in blocks until we have more than n newlines or hit the top.
            while size > 0 and data.count(b"\n") <= n:
                read = min(block, size)
                size -= read
                f.seek(size)
                data = f.read(read) + data
        lines = [ln for ln in data.split(b"\n") if ln.strip()]
        return [ln.decode("utf-8", "replace") for ln in lines[-n:]]
    except OSError:
        return []  # unreadable file -> empty tail; caller still emits the id + resume command


def parse_line(line):
    """Parse one JSONL line, tolerating corruption -- a mangled line returns None, not an error."""
    line = line.strip()
    if not line:
        return None
    try:
        return json.loads(line)
    except (json.JSONDecodeError, ValueError):
        return None


def message_text(obj):
    """Extract (role, text) from a transcript line, or None if it carries no readable text.

    Skips tool-result/tool-use lines (no text blocks) and system-injected blobs, which are
    noise for a human trying to recognize a session by its last words.
    """
    role = obj.get("type")
    if role not in ("user", "assistant"):
        return None
    content = obj.get("message", {}).get("content")
    text = ""
    if isinstance(content, str):
        text = content
    elif isinstance(content, list):
        # `b.get("text") or ""` (not the "" default) so an explicit {"text": null} block
        # contributes an empty string instead of raising in the join.
        text = " ".join(
            (b.get("text") or "") for b in content if isinstance(b, dict) and b.get("type") == "text"
        )
    text = " ".join(text.split())  # collapse whitespace/newlines for a clean preview
    if not text or text.startswith(SYSTEM_PREFIXES):
        return None
    return role, text


def relative_age(epoch):
    d = max(0, time.time() - epoch)
    if d < 90:
        return f"{int(d)}s ago"
    if d < 3600:
        return f"{int(d // 60)} min ago"
    if d < 86400:
        return f"{int(d // 3600)} hr ago"
    days = int(d // 86400)
    return f"{days} day{'s' if days != 1 else ''} ago"


def build_record(path, preview_chars, n_messages):
    session_id = os.path.splitext(os.path.basename(path))[0]
    mtime = safe_mtime(path)

    cwd = None
    messages = []  # chronological; the tail end is the verification anchor
    for line in tail_lines(path, TAIL_LINES):
        obj = parse_line(line)
        if not obj:
            continue
        if obj.get("cwd"):
            cwd = obj["cwd"]  # keep the LAST cwd in the tail -- where the session was working when it died
        got = message_text(obj)
        if got:
            messages.append({"role": got[0], "text": got[1]})
    if not cwd:  # last-resort fallback; folder name is lossy
        cwd = os.path.basename(os.path.dirname(path)).replace("-", "/")

    def clip(s):
        return s if len(s) <= preview_chars else s[: preview_chars - 1] + "…"

    last = [{"role": m["role"], "text": clip(m["text"])} for m in messages[-n_messages:]]

    return {
        "session_id": session_id,
        "cwd": cwd,
        "project": os.path.basename(cwd.rstrip("/")) or cwd,
        "last_active_epoch": mtime,
        "last_active": relative_age(mtime),
        "last_messages": last,  # the bottom of the chat, oldest-to-newest
        "resume": f"claude --resume {session_id}",
    }


def main():
    ap = argparse.ArgumentParser(description="List recent Claude Code sessions for /restart.")
    ap.add_argument("--limit", type=int, default=20, help="max sessions to return (newest first)")
    ap.add_argument("--preview-chars", type=int, default=240, help="truncate each message to this length")
    ap.add_argument("--messages", type=int, default=4, help="how many trailing messages to include")
    args = ap.parse_args()

    paths = glob.glob(os.path.join(PROJECTS_DIR, "*", "*.jsonl"))
    paths.sort(key=safe_mtime, reverse=True)  # guarded: a file vanishing mid-sort won't abort the run

    records = []
    for path in paths[: args.limit]:
        try:
            records.append(build_record(path, args.preview_chars, args.messages))
        except Exception as e:  # surface the failure as data; never sink the whole list
            sid = os.path.splitext(os.path.basename(path))[0]
            records.append({"session_id": sid,
                            "error": f"{type(e).__name__}: {e}",
                            "resume": f"claude --resume {sid}"})

    # Format-drift early warning: if most sessions yield no readable messages, the transcript
    # schema probably changed. Emit to stderr so the signal is visible without corrupting stdout JSON.
    scored = [r for r in records if "error" not in r]
    blank = [r for r in scored if not r.get("last_messages")]
    if scored and len(blank) * 2 >= len(scored):
        print("WARNING: most sessions have no readable last messages -- the Claude Code "
              "transcript format may have changed; see scan_sessions.py message_text().",
              file=sys.stderr)

    print(json.dumps(records, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
