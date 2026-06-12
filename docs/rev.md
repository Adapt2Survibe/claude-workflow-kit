# /rev — the post-build review router

[← Kit README](../README.md) · [All docs](README.md)

> Run it after you build something. It figures out whether you changed code, a plan, or a skill/agent definition, and dispatches the right specialist reviewers — it never reviews anything itself.

## What it's really for

`/rev` is the "have someone else look at this before I call it done" button. It's deliberately a thin router: the actual reviewing is done by skills and agents from three companion plugins (see [the README's /rev setup](../README.md#optional-full-rev-setup)) plus one bundled agent. Reach for it as the routine quality gate at the end of any build. Reach for `/gauntlet` instead when the thing you built will affect every future session — a new skill, agent, hook, or config going live.

## The modes

| Mode | Invocation | What happens |
|---|---|---|
| **Code** | `/rev code [args]` | Loads `ce-code-review` (compound-engineering) for the main review, and in parallel dispatches `silent-failure-hunter` (pr-review-toolkit) on the same diff to hunt swallowed exceptions, log-but-don't-re-raise catches, and failure-hiding fallbacks. Two separate output sections — never merged. |
| **Plan** | `/rev plan [args]` | Loads `ce-doc-review` (compound-engineering), which handles everything: persona selection, confidence gating, dedup, refinement loop. With no args it finds the most recent plan. |
| **Agent** | `/rev agent [args]` | For skill/agent definition files. Runs `ce-doc-review` in headless mode on the file AND dispatches `skill-reviewer` (plugin-dev) to check frontmatter, description quality, and structure. Two separate sections. |
| **Auto-detect** | `/rev` (bare) | Classifies your git diff: code files → code mode; plan/spec docs → plan mode; `SKILL.md` / agent `.md` files → agent mode. Mixed types or unclassifiable → it asks you rather than guessing. |

**Clean working tree** (nothing uncommitted)? The scope fallback kicks in: on a feature branch it reviews the whole branch vs `main`; on `main` it shows the last commit and asks "review this?"; with no changes at all it says so.

**Pass-through arguments** are forwarded verbatim to the downstream reviewer — `/rev code mode:report-only` hands `mode:report-only` straight to ce-code-review. `/rev` never interprets or filters them.

## The floor-contract drift check (all modes)

Alongside every run, `/rev` searches the diff scope plus your `open-work/` and `docs/` trees for a live `### Floor Contract` block — the artifact a [`/first-principles`](first-principles.md) planning run writes. If a contract governs the diff, it dispatches the bundled `first-principles-reviewer` with one question: did this build re-import a Default the contract rejected? Findings come back as their own `## Floor-Contract Drift` section.

**This check only has something to enforce if a contract exists** — which means it depends on you running `/first-principles` at planning or spec time. No contract → one status line ("none in scope"), zero cost. The suggested rhythm for anything non-trivial: plan with `/first-principles` → it writes the contract into the plan → build → `/rev` catches drift automatically.

## Tips

- Point agent mode at any file directly: `/rev agent ~/.claude/skills/foo/SKILL.md` works without the file being in your diff.
- `/rev mode:report-only` (bare, pass-through arg only) still auto-detects the mode from the diff.
- If a delegated reviewer fails to resolve, `/rev` stops that mode and tells you exactly which id broke and how to find it — it refuses to silently substitute a different reviewer or present a partial run as complete.
- Outputs are never merged across tools: each reviewer keeps its own section, and overlapping silent-failure findings collapse to a one-line count so nothing is silently dropped.

## Gotchas

- **It bundles no reviewers.** Without the three companion plugins installed, `/rev` detects the mode, then reports which reviewer id didn't resolve. Install them first ([README](../README.md#optional-full-rev-setup)).
- It needs a git repo. And `/rev` doesn't run tests — it's review, not verification; tests should already pass.
- On `main` with a clean tree, it asks before reviewing the last commit — it won't run fully hands-off there.
- A Floor Contract pasted somewhere other than your plan/`open-work/`/`docs/` is invisible to the drift check.

## FAQ

**Do I need all three companion plugins?** For full coverage, yes. Code mode needs compound-engineering + pr-review-toolkit; plan mode needs compound-engineering; agent mode needs compound-engineering + plugin-dev. Missing ones produce a clear "couldn't dispatch X" message, not a crash.

**When do I use `/rev` vs `/gauntlet`?** Blast radius. Current-project work → `/rev`. Anything a future session will execute unsupervised, or an architectural call that's hard to reverse → [`/gauntlet`](gauntlet.md).

**Can I make it review a specific thing instead of the diff?** Yes — pass a path (plan mode and agent mode both accept one).

---

**Up next:** [/gauntlet — when the stakes are higher](gauntlet.md) · [/first-principles — where Floor Contracts come from](first-principles.md) · [The six agents](agents.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
