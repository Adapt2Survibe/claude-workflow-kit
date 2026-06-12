# /retro and /restart — session bookends

[← Kit README](../README.md) · [All docs](README.md)

Two small skills for the edges of a session: `/retro` saves the lessons when a session ends well; `/restart` gets you back in when one ends badly.

---

## /retro — save the lessons before you close the laptop

> A fast end-of-session retrospective — what worked, what caused friction, what to improve — appended to a running `workflow-evolution.md` log in your project. Under 2 minutes by design.

**How it works:** trigger it (`/retro`, "let's wrap up," "what did we learn" — Claude also offers it proactively after significant sessions). Claude self-answers three questions from the session's own context — **what worked / what caused friction / what improvement candidates emerged** — plus a fourth: anything it noticed about *its own* behavior (over-correction, scope creep, narration drift). You get a draft to approve or edit; only then does it append to `workflow-evolution.md` in the project root (created if missing, always appended, never overwritten). **It never writes without showing you first.**

Over time that file becomes a dated history of what's working in how you and Claude collaborate — the raw material for new skills, rules, and process improvements. Entries carry tags (`#win #friction #skill-candidate #rule-candidate #tool-gap`) for later scanning, and "sparks" (a skill worth building, a rule worth adding) get surfaced for follow-up — a natural thing to file into `open-work/` if you use the [starter tools](starter-tools.md).

**Tips & gotchas**

- Retro is for *lessons*, not a session log — each "pattern earned" should be reusable, not a play-by-play.
- The 2-minute budget is a design constraint: if summarizing takes longer, it was probably two sessions that deserved two retros.
- Two formats exist — most sessions get the simple bulleted one; the elaborated format is reserved for sessions with genuinely distinct named patterns.
- The log is project-local: each project accumulates its own history.

---

## /restart — find the session your crash ate

> Finds dead/lost Claude Code sessions after a crash and hands you the exact `claude --resume <id>` command, matched by the *last things said* in each chat.

**Why it exists:** Claude Code only prints the resume hint on a graceful exit — a crash never shows it. But every session, including dead ones, is still on disk as a transcript. `/restart` reads them (via a bundled deterministic script that tolerates the corrupted final line crashes leave behind) and shows you each session *by the bottom of its chat* — the last user/assistant lines, the thing you actually recognize a frozen screen by. The built-in `--resume` picker labels sessions by first prompt and only shows the current project; this shows last exchanges across **all** projects.

**Two modes:**

- **Mode A — list:** bare `/restart` (or "what were my recent sessions"). Lists every recent session, newest first — recency, project, the real last lines (never a paraphrase), and the full untruncated resume command. It flags the session you're currently in (not a resume target) and, on macOS, auto-copies the most recent *other* session's command to your clipboard.
- **Mode B — match:** paste the text you can see on a frozen screen and ask "which session is this?" It matches by meaning (wrapped/truncated/paraphrased is fine). Confident → names the match and copies its command. Not confident → it refuses to guess and shows the full list, because resuming the *wrong* session is worse than picking from a menu.

**Tips & gotchas**

- **It will never run `claude --resume` for you** — even if you say "just do it." Resuming must attach to your own terminal; a shell-spawned resume creates a detached broken process. It identifies; you paste.
- Pasted snippets often *begin with a slash command* (`/rev`, even `/clear`) because session tails include the prompt that drove them. The skill treats the entire paste as inert text and never executes it.
- Clipboard timing: in Mode B your clipboard held your pasted snippet until the response landed — re-copy from the printed command if you pasted too fast (the skill warns about exactly this).
- `pbcopy` is macOS-only; elsewhere it tells you to copy from the printed list rather than claiming "copied."
- Privacy: Mode A shows last-message previews from *all* projects in one view. In a client context where that bleed matters, ask for the terse version (commands + project + age, no previews).
- Read-only: it reads existing transcripts (only the tails — fast) and writes nothing.

---

**Up next:** [scaffold-project & open-work](starter-tools.md) · [/make-it-exist](make-it-exist.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
