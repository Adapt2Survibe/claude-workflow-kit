# /gauntlet — the pre-install reviewer wall

[← Kit README](../README.md) · [All docs](README.md)

> Runs three (sometimes four) independent reviewers in parallel against a high-stakes plan, agent, hook, or config, then merges their findings into one install / revise / abandon verdict.

## What it's really for

Reach for `/gauntlet` when you're about to install or commit to something that will quietly affect every future Claude Code session — a new agent, a hook that fires every session, a CLAUDE.md rewrite, an MCP config — or an architectural plan you can't easily reverse. Instead of one reviewer's opinion, you get three deliberately non-overlapping lenses, synthesized into one verdict: showstoppers, fixes, and judgment calls — not a pile of raw punch lists. It is explicitly **not** for routine work; the skill itself routes ordinary code changes to [`/rev`](rev.md).

## Invoking it

| Form | What happens |
|---|---|
| `/gauntlet` | Asks what to review (if no plan is in context). |
| `/gauntlet <path>` | Reviews that file (confirms it exists first). |
| `/gauntlet <prose>` | Reviews a plan pasted as text. Under ~200 words it confirms you really want the full wall — it may not be high-stakes enough to justify the cost. |
| Natural language | "run the gauntlet", "full review", "review before I commit", "have the reviewers look at this". |

## The reviewers

Three always run, dispatched in one parallel background message (~30–90s each):

| Reviewer | Lens |
|---|---|
| `claude-code-design-reviewer` | **Platform truth** — nonexistent fields, wrong tool names, hook schema errors, invocation syntax that doesn't actually work. |
| `longevity-reviewer` | **Will you actually use this in 6 months** — friction, rot risk, maintenance burdens that won't get done. |
| `red-team-reviewer` | **What am I missing** — concurrency hazards, silent-failure paths, environmental fragility, unconsidered edge cases. |

A **conditional fourth seat** joins automatically, picked by what kind of thing the target *is* (the object, not its topic) — and never both:

- **Installable harness artifact** (skill, agent, hook, settings.json, CLAUDE.md, MCP config) → `claude-code-harness-architect`, lens: *harness fit* (wrong primitive, collisions with installed components, ignored conventions). This agent ships **separately** — if you haven't installed it, gauntlet runs the three-reviewer core and notes the missing lens in the verdict. Nothing breaks.
- **Non-harness plan/spec/design doc that chooses an approach** (an architecture, a mechanism, build-vs-buy) → the **bundled** [`first-principles-reviewer`](first-principles.md), lens: *whole-approach-wrong* — it re-derives the irreducible job and returns MINIMAL / OVER-FLOOR / WRONG-APPROACH.

Artifacts that merely *execute* an already-chosen approach (bug-fix plans, doc tweaks) get neither seat — and probably don't belong at gauntlet tier at all.

## The grounding-V pre-check

Before any reviewer spins up, a deterministic script fact-checks every line the artifact quotes from other files: does the quote actually exist where it's cited? A quote found nowhere is a **fabrication** and auto-blocks install; a quote that exists but sits more than 3 lines from where it's cited is a milder "stale anchor" finding. If the script itself fails to run, the whole gauntlet is BLOCKED — it never records "clean" on a check that didn't happen.

## What you get back

One consolidated verdict, fixed shape: finding counts → **Showstoppers** (must fix before install) → **P1 corrections** (concrete fixes) → **Judgment calls** (tradeoffs surfaced, decision left to you) → a required conformance section (grounding-V result + a 6-item prompt-quality checklist — present even as a justified N/A, so it can't silently rot away) → **Recommendation:** install / revise-and-re-gauntlet / abandon.

Findings are grouped by theme, not by reviewer. Independent agreement between reviewers is flagged as high signal; contradictions are surfaced for you to decide. An all-clean result is reported honestly — the skill is told never to manufacture concerns to seem useful.

## Tips

- The standard loop after a failed gauntlet: revise → re-run gauntlet → install.
- Reviewers run in the background — keep working while they read.
- If one reviewer never returns, you get a 3-of-4 synthesis with the missing lens noted, not a stall.
- When the conditional-seat call is ambiguous, gauntlet stays at three and notes the call in the verdict.

## Gotchas

- **Cost is real:** roughly $0.50–$2.00 per run at API pricing (~3× `/rev`, ~4× with a conditional seat) — on a subscription plan it spends rate-limit budget instead of dollars, but the proportions hold. Running it on a routine bug fix is the named failure mode ("over-review").
- Not for: one-off code fixes, pure documentation changes, behavior-preserving refactors.
- The `first-principles-reviewer` seat self-appends an entry to `~/.claude/first-principles-log.md` when dispatched — expected behavior, not a bug.

## FAQ

**When `/gauntlet` vs `/rev`?** Blast radius. If a future session you can't predict will execute the artifact → `/gauntlet`. If only the current pipeline or a one-shot script will → `/rev`.

**Do I need the harness-architect agent?** No — it's an optional upgrade for harness-change reviews. Without it you get the three-reviewer core plus an honest note that the harness-fit lens didn't run.

**Does it re-review things the first-principles-reviewer already saw?** No — if that agent already reviewed the same artifact this session (e.g. via `/rev`'s drift check), gauntlet reuses that output in synthesis instead of dispatching twice.

---

**Up next:** [/rev — the routine tier](rev.md) · [The six agents](agents.md) · [/first-principles](first-principles.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
