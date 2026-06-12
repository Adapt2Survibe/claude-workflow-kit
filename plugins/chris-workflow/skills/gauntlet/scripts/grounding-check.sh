#!/usr/bin/env bash
# grounding-check.sh — the V primitive: deterministic "is this quote TRUE?" checker.
#
# Used by the /gauntlet conformance lens to fact-check quoted current-text before
# the reviewers run. It is a SCRIPT, not an agent — a deterministic checker is
# callable from anywhere and cannot hallucinate.
#
# What it does (one job): given (quote, file, [line]) triples, report whether the
# quote literally occurs in the file (whitespace/list-marker tolerant, NOT semantic),
# and — if a line is cited — whether it occurs within +/-3 lines of it.
#   MISSING       quote not found anywhere in the file (fabrication class)
#   LINE-MISMATCH quote exists but >3 lines from the cited line (stale-anchor class)
#   FILE-MISSING  cited file does not exist / not readable / no file cited
# It does NOT judge paraphrase faithfulness — that is the reviewers' judgment lens.
#
# Usage:
#   grounding-check.sh --claims <claims.jsonl>                      # batch mode (primary)
#   grounding-check.sh --quote "<text>" --file <path> [--line N]    # single-shot mode
#   grounding-check.sh --selftest                                   # hermetic contract check
#
# INPUT (batch): claims.jsonl — one JSON object per line:
#   {"quote":"<verbatim text>","file":"<abs path>","line":<optional int>,"id":"<optional>"}
#
# OUTPUT (stdout, JSON):
#   {"checked":N,"ok":K,"failed":M,
#    "failures":[{"id":...,"file":...,"quote":...,"status":"MISSING|LINE-MISMATCH|FILE-MISSING",
#                 "found_at_line":<int or null>}]}
#
# EXIT: 0 = all claims OK; 1 = at least one failure (a quote is unverified at its cited
#       location); 2 = usage / IO error (bad args, unreadable/unparseable claims file).
#
# Pure: no network, no AI, writes nothing durable (stdout only) — so it needs no lockfile.
# Diagnostics go to STDERR so stdout stays a clean JSON contract for callers to parse.
#
# Conventions: set -u, UTC-timestamped log() to stderr, python3 for JSON, defensive
# arg validation.

set -u

LINE_TOLERANCE=3

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] grounding-check: $*" >&2; }

usage() {
  cat >&2 <<'EOF'
Usage:
  grounding-check.sh --claims <claims.jsonl>
  grounding-check.sh --quote "<text>" --file <path> [--line N]
  grounding-check.sh --selftest
Exit: 0 all OK | 1 any failure | 2 usage/IO error
EOF
}

# JSON-escape a string via python (handles quotes, backslashes, control chars safely).
json_escape() { python3 -c 'import json,sys; print(json.dumps(sys.argv[1]))' "$1"; }

# ---- The deterministic matching core (stdin script; argv1=claims file, argv2=tolerance) ----
run_core() {
  python3 - "$1" "$2" <<'PYEOF'
import sys, json, re

claims_file = sys.argv[1]
tol = int(sys.argv[2])

LIST_MARKER = re.compile(r'^\s*(?:[-*+]|\d+[.)])\s+')   # one leading bullet / numbered marker
WS = re.compile(r'\s+')

def norm(s):
    if s is None:
        return ""
    s = LIST_MARKER.sub('', s)   # strip a single leading list marker
    s = WS.sub(' ', s)           # collapse whitespace runs (markdown rewrap tolerance)
    return s.strip()

_cache = {}
def load_file(path):
    """Return (joined_normalized_text, pos->1based-line map) or None if unreadable."""
    if path in _cache:
        return _cache[path]
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as fh:
            raw = fh.read()
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError, PermissionError, OSError):
        _cache[path] = None
        return None
    parts, pos_to_line = [], []
    for i, line in enumerate(raw.split('\n'), start=1):
        nl = norm(line)
        if nl == '':
            continue
        if parts:                       # single-space join between source lines
            parts.append(' '); pos_to_line.append(i)
        for ch in nl:
            parts.append(ch); pos_to_line.append(i)
    _cache[path] = (''.join(parts), pos_to_line)
    return _cache[path]

def find_lines(joined, pos_to_line, nq):
    out, start = [], 0
    while True:
        idx = joined.find(nq, start)
        if idx == -1:
            break
        out.append(pos_to_line[idx]); start = idx + 1
    return out

checked = ok = 0
failures = []

try:
    with open(claims_file, 'r', encoding='utf-8') as fh:
        raw_lines = fh.readlines()
except OSError as e:
    sys.stderr.write("grounding-check: cannot read claims file: %s\n" % e)
    sys.exit(2)

for raw in raw_lines:
    raw = raw.strip()
    if not raw:
        continue
    try:
        c = json.loads(raw)
    except json.JSONDecodeError:
        sys.stderr.write("grounding-check: malformed JSON in claims line\n")
        sys.exit(2)
    checked += 1
    cid, cfile, cquote, cline = c.get("id"), c.get("file"), c.get("quote"), c.get("line")

    if not cfile:
        failures.append({"id":cid,"file":cfile,"quote":cquote,"status":"FILE-MISSING","found_at_line":None}); continue
    loaded = load_file(cfile)
    if loaded is None:
        failures.append({"id":cid,"file":cfile,"quote":cquote,"status":"FILE-MISSING","found_at_line":None}); continue
    joined, pos_to_line = loaded

    nq = norm(cquote)
    if nq == "":
        failures.append({"id":cid,"file":cfile,"quote":cquote,"status":"MISSING","found_at_line":None}); continue

    found = find_lines(joined, pos_to_line, nq)
    if not found:
        failures.append({"id":cid,"file":cfile,"quote":cquote,"status":"MISSING","found_at_line":None}); continue

    if cline is None:
        ok += 1; continue
    try:
        cl = int(cline)
    except (ValueError, TypeError):
        sys.stderr.write("grounding-check: non-integer line in claim\n")
        sys.exit(2)
    nearest = min(found, key=lambda L: abs(L - cl))
    if abs(nearest - cl) <= tol:
        ok += 1
    else:
        failures.append({"id":cid,"file":cfile,"quote":cquote,"status":"LINE-MISMATCH","found_at_line":nearest})

print(json.dumps({"checked":checked,"ok":ok,"failed":len(failures),"failures":failures}))
sys.exit(1 if failures else 0)
PYEOF
}

# ---- Hermetic self-test (re-runnable contract check for A3/A4) ----
selftest() {
  local d good rc fails=0
  d=$(mktemp -d "${TMPDIR:-/tmp}/gcheck-selftest.XXXXXX") || { log "FATAL: mktemp -d failed"; exit 2; }
  # shellcheck disable=SC2064
  trap "rm -rf '$d'" RETURN
  good="$d/fixture.md"
  printf '%s\n' \
    "# selftest fixture" \
    "Be clear and direct in your instructions." \
    "" \
    "- State the scope explicitly so the model does not generalize." \
    "Use XML tags to structure complex prompts." > "$good"

  echo "== grounding-check.sh --selftest ==" >&2
  check() { # <expected-rc> <label>; reads actual rc from $rc
    if [ "$rc" -eq "$1" ]; then echo "  ok   — $2" >&2; else echo "  FAIL — $2 (rc=$rc, want $1)" >&2; fails=$((fails+1)); fi
  }
  "$0" --quote "Be clear and direct in your instructions." --file "$good" --line 2 >/dev/null 2>&1; rc=$?; check 0 "good quote at cited line -> 0"
  "$0" --quote "State the scope explicitly so the model does not generalize." --file "$good" >/dev/null 2>&1; rc=$?; check 0 "list-marker/wrap tolerance -> 0"
  "$0" --quote "audit every endpoint for auth bypass" --file "$good" >/dev/null 2>&1; rc=$?; check 1 "fabricated quote -> 1 (MISSING)"
  "$0" --quote "Be clear and direct in your instructions." --file "$good" --line 999 >/dev/null 2>&1; rc=$?; check 1 "stale anchor -> 1 (LINE-MISMATCH)"
  "$0" --quote "x" --file "$d/nope.md" >/dev/null 2>&1; rc=$?; check 1 "missing file -> 1 (FILE-MISSING)"
  "$0" >/dev/null 2>&1; rc=$?; check 2 "no args -> 2 (usage)"

  if [ "$fails" -eq 0 ]; then echo "  ALL PASS" >&2; return 0; else echo "  $fails FAILED" >&2; return 1; fi
}

# ---- Arg parsing ----
CLAIMS="" QUOTE="" FILE="" LINE="" DO_SELFTEST="" HAVE_QUOTE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --claims) [ $# -ge 2 ] || { usage; exit 2; }; CLAIMS="$2"; shift 2 ;;
    --quote)  [ $# -ge 2 ] || { usage; exit 2; }; QUOTE="$2"; HAVE_QUOTE=1; shift 2 ;;
    --file)   [ $# -ge 2 ] || { usage; exit 2; }; FILE="$2"; shift 2 ;;
    --line)   [ $# -ge 2 ] || { usage; exit 2; }; LINE="$2"; shift 2 ;;
    --selftest) DO_SELFTEST=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) log "unknown arg: $1"; usage; exit 2 ;;
  esac
done

if [ -n "$DO_SELFTEST" ]; then
  selftest; exit $?
fi

# Mutually exclusive: batch XOR single-shot.
if [ -n "$CLAIMS" ] && { [ -n "$HAVE_QUOTE" ] || [ -n "$FILE" ]; }; then
  log "use EITHER --claims OR --quote/--file, not both"; usage; exit 2
fi

CLAIMS_FILE=""
CLEANUP_TMP=""
cleanup() { [ -n "$CLEANUP_TMP" ] && rm -f "$CLEANUP_TMP"; }
trap cleanup EXIT INT TERM

if [ -n "$CLAIMS" ]; then
  # Batch mode
  if [ ! -r "$CLAIMS" ]; then log "claims file not readable: $CLAIMS"; exit 2; fi
  CLAIMS_FILE="$CLAIMS"
elif [ -n "$HAVE_QUOTE" ]; then
  # Single-shot mode
  if [ -z "$FILE" ]; then log "--quote requires --file"; usage; exit 2; fi
  if [ -n "$LINE" ] && ! [[ "$LINE" =~ ^[0-9]+$ ]]; then log "--line must be a non-negative integer, got: $LINE"; exit 2; fi
  CLEANUP_TMP=$(mktemp "${TMPDIR:-/tmp}/gcheck-claim.XXXXXX") || { log "FATAL: mktemp failed"; exit 2; }
  CLAIMS_FILE="$CLEANUP_TMP"
  q=$(json_escape "$QUOTE"); f=$(json_escape "$FILE")
  if [ -n "$LINE" ]; then
    printf '{"id":"single","quote":%s,"file":%s,"line":%s}\n' "$q" "$f" "$LINE" > "$CLAIMS_FILE"
  else
    printf '{"id":"single","quote":%s,"file":%s}\n' "$q" "$f" > "$CLAIMS_FILE"
  fi
else
  usage; exit 2
fi

result=$(run_core "$CLAIMS_FILE" "$LINE_TOLERANCE"); rc=$?
# rc 2 from the core (malformed JSON / unreadable) propagates; otherwise emit the JSON.
if [ "$rc" -eq 2 ]; then
  exit 2
fi
printf '%s\n' "$result"
exit "$rc"
