---
name: gauntlet
description: Run a 3-reviewer gauntlet (one conditional 4th joins by target class — the bundled first-principles-reviewer on non-harness architectural-direction targets, or claude-code-harness-architect on harness-change targets when it is separately installed) against any high-stakes plan, design document, agent definition, hook config, MCP server config, or proposed harness change before installing/committing. Dispatches claude-code-design-reviewer, longevity-reviewer, and red-team-reviewer in parallel — each applies a non-overlapping lens (platform truth / will-I-use-this / what-am-I-missing), plus first-principles-reviewer (whole-approach-wrong) on architectural directions or claude-code-harness-architect (harness fit) on harness changes when installed — then synthesizes their punch lists into a consolidated verdict. Use when the user invokes /gauntlet, says "run the gauntlet", "full review", "review before I commit", or "have the reviewers look at this". Not for routine work; this is the "this will affect every Claude session for the next year" tier of review.
---

# /gauntlet — The Reviewer Wall

Codifies a parallel-dispatch review pattern that runs the reviewers against the same artifact (three, plus one conditional 4th: the first-principles-reviewer on non-harness architectural-direction targets, or the harness-architect on harness-change targets when that agent is installed), each applying a different lens. Use this before installing high-stakes harness changes, committing to architectural decisions, or shipping any artifact you'll live with for months.

## When to use

- High-stakes harness changes: new agent, new MCP server, major CLAUDE.md edit, hook that fires on every session, settings.json restructure
- Design docs, plans, or specs that will drive significant build work
- Before the user commits to an architectural direction they can't easily reverse
- Whenever the user invokes `/gauntlet`, `/gauntlet <file>`, or natural-language triggers ("run the full review", "have the reviewers look at this")

## When NOT to use

- One-off code fixes — overkill, use single-agent review or just `/rev`
- Pure documentation changes
- Refactors with no behavior change
- Anything where running 3 Opus agents in parallel isn't worth the cost relative to the stakes

## Cost-stratified review ladder

`/gauntlet` is the top of a review ladder. Each tier matches review intensity to **blast radius** — the surface area of future Claude Code sessions affected by what's being reviewed.

| Tier | Skill | Relative cost | Use when |
|---|---|---|---|
| 1 — routine review | `/rev` | ~1x (single-agent persona routing) | Code changes, refactors, bug fixes — blast radius bounded to the current pipeline |
| 2 — adversarial validation | `/gauntlet` | ~3x (3 Sonnet reviewers in parallel + synthesis; ~4x on a conditional-seat run — an architectural-direction target adds the first-principles-reviewer; a harness change adds the Opus architect when installed) | "This will affect every Claude Code session for the next year" — new skills, agents, hooks, MCP configs, settings.json changes, foundational agent prompts; plus non-harness architectural directions that are hard to reverse |

**The discipline:** match the tier to the blast radius. The bad failure modes:

- **Under-review**: shipping a high-blast-radius artifact via `/rev` alone → regressions propagate across every future session that touches it
- **Over-review**: running `/gauntlet` on a routine bug fix → token spend without justification

Quick rule for picking the tier: if the artifact will be executed by some future session you can't predict, escalate to `/gauntlet`. If it'll only run inside the current build pipeline or one-shot script, `/rev` is right.

Earned in practice: a multi-iteration gauntlet on a high-blast-radius system caught regressions each prior iteration's fixes had introduced. Worth the cost for that build (lifetime impact: every future session); would have been overkill for a one-off script fix.

## The reviewers and their non-overlapping lenses

| Reviewer | Lens | Catches |
|---|---|---|
| `claude-code-design-reviewer` | Platform truth | Nonexistent fields, wrong tool names, deprecated patterns, hook schema errors, invocation syntax that doesn't actually work |
| `longevity-reviewer` | Will-I-actually-use-this in 6 months | Friction points, rot risks, "this dies silently by month 3" failure arcs, maintenance burdens that won't get done |
| `red-team-reviewer` | What-am-I-missing | Concurrency hazards, state corruption, environmental fragility (PATH, timezones, $HOME), silent-failure paths, unconsidered edge cases |
| `claude-code-harness-architect` | Harness fit | Wrong primitive (hook where a skill fits, agent where a one-shot prompt fits), collides with or duplicates an installed component, a better-fitting primitive the artifact didn't name, ignores an existing convention (open-work, agent-logging, review ladder), platform-true but strategically wrong for this harness |
| `first-principles-reviewer` | Whole-approach-wrong | The approach nobody re-derived: reconstructs the irreducible job, tags every element Law or Default, returns MINIMAL / OVER-FLOOR / WRONG-APPROACH — the "a different machine does this job" verdict that red-team's break-the-chosen-approach lens structurally can't produce |

The first three always run. The architect is a **conditional 4th — it fires only when the gauntlet target IS a Claude Code harness artifact being installed or edited**: a skill, agent, hook, settings.json, CLAUDE.md, MCP config, output style, status line, or a behavioral-rule / memory-pattern file (e.g. a `feedback_*.md` rule — NOT a routine project-memory save). A doc that merely *mentions* a harness component (e.g. a plan to restructure an agent) is not a harness change. The **first-principles-reviewer is the mirror-image conditional 4th** — it fires on a NON-harness **architectural-direction target**: a plan, spec, or design doc that *chooses an approach* (an architecture, a mechanism, build-vs-buy, an offer/pricing shape) that later work builds on. The two conditionals are mutually exclusive — **classify the target OBJECT, not its topic**: an installable harness file → architect; a plan/spec/design doc, even one about harness work → first-principles-reviewer; an artifact that merely *executes* an already-chosen approach (bug-fix plan, doc tweak, routine build step) → neither. **When in doubt, stay at three and note the call in the verdict.** See the two **Conditional 4th reviewer** sections below for firing rules + dispatch.

## Execution flow

1. **Capture the artifact.** The user invokes `/gauntlet` (asks "what should I review?") or `/gauntlet <path>` (review this file) or `/gauntlet <prose>` (review this plan-as-text). Determine which.

2. **Validate the artifact exists / is non-trivial.** If `/gauntlet` with no args and no plan in context, ask the user what to review. If a path is given, confirm it exists. If a prose plan is short (< 200 words), confirm the user wants the full gauntlet — it may not be high-stakes enough.

2b. **Run the grounding-V check first — deterministic, only when the artifact quotes current-text.** Before the reviewers spin up, fact-check every quoted current-text line the artifact cites. Assemble the artifact's quoted current-text — every place it reproduces a verbatim line from another file (a CURRENT-text block, a `> quoted` excerpt, a cited snippet) — into one `{"quote","file","line","id"}` object per quote, **including the `line` whenever the artifact cites one** (a cited line lets the check catch a mis-located quote via LINE-MISMATCH; omitting the line only verifies the quote exists *somewhere* in the file). Write those objects to a temp file and pass its real path — e.g. `claims=$(mktemp /tmp/gauntlet-claims.XXXXXX.jsonl)`, then `bash "${CLAUDE_SKILL_DIR}/scripts/grounding-check.sh" --claims "$claims"` (the `--claims` argument is a real file path, not the literal token `claims.jsonl`). Parse the returned `{"checked","ok","failed","failures":[…]}` JSON (each failure carries `id`, `file`, `quote`, `status`, `found_at_line`). This is the deterministic "is it TRUE" check — does each quoted line actually exist where cited — complementing the reviewers' "is it GOOD" judgment; it runs first so no reviewer wastes a pass on content built atop a false quote. Branch per the locked contract:
   - **exit 1** (a quote is unverified) fires the gate — classify each failure by `status`: **MISSING** (quote found nowhere — a fabrication) and **FILE-MISSING** (cited file absent) are **SHOWSTOPPERS** that auto-block install; **LINE-MISMATCH** (quote exists but >3 lines off the cited line — a stale anchor, artifact still true) is a **P1**, not a showstopper.
   - **exit 0** = all quotes ground (grounding-V clean). **exit 2** (usage/IO error), a missing or non-executable script, or empty/unparseable output all mean the check **did not run** — treat the gauntlet as **BLOCKED**, surface it loudly, fix the cause, and re-run; never record grounding-V "clean" or "N/A" on a failed or absent run, and never proceed past it.
   - Capture the output for the `### 4.8 conformance` verdict sub-section. If the artifact genuinely quotes no other file's current text, record `grounding-V N/A — <what you inspected to conclude that>` (state the basis, not a bare N/A, so the call is auditable). This is a script step, **not** a fourth reviewer — it adds no agent to the parallel dispatch in step 3.

3. **Dispatch all three reviewers in parallel in ONE message** using the Agent tool. Each gets the SAME artifact content inline. Each gets a lens-specific prompt asking them to apply their standard review pattern. Use `run_in_background: true` for all three. **These three reviewers ship inside this plugin, so dispatch them by their namespaced `subagent_type`:** `chris-workflow:claude-code-design-reviewer`, `chris-workflow:longevity-reviewer`, `chris-workflow:red-team-reviewer`. The bare slugs (`red-team-reviewer`, `longevity-reviewer`) are generic enough to collide with a same-named agent from another installed plugin — which would silently dispatch the wrong reviewer; the plugin prefix pins the dispatch to this plugin's agents. **On a harness-change target, also dispatch the harness-architect as a conditional 4th reviewer in the same parallel message — IF you have a `claude-code-harness-architect` agent installed** (it ships separately and is NOT bundled with this plugin, so it dispatches by its bare slug `claude-code-harness-architect`; lens: harness fit — see the reviewer table + the "Conditional 4th reviewer" section). Don't try to pre-check whether it exists — just attempt the dispatch, and if it errors because the agent isn't found, drop it and run the 3-reviewer core, noting in the verdict that the harness-fit lens was unavailable in this distribution. **On a non-harness architectural-direction target, dispatch the bundled `chris-workflow:first-principles-reviewer` as the conditional 4th instead** — its prompt MUST open with `MODE: REVIEW`, include the artifact (path or inline) AND the original ask/spec context (dig it up from the open-work item or plan; omit only if it genuinely doesn't exist, and say so in the brief), and scope it: verdict-first output (MINIMAL / OVER-FLOOR / WRONG-APPROACH + gap inventory), artifact strictly read-only. The grounding-V (step 2b) remains a script step, not a reviewer — so the agent count is **3, or 4 when a conditional seat fires (never 5 — the two conditionals are mutually exclusive).**

4. **While they run, brief the user.** State which agents are running (three, or four when a conditional seat fired) and what each is looking for. Set expectations: each may take 30-90 seconds.

5. **When all reviewers return** (three, or four when a conditional seat fired; notifications fire), synthesize:
   - Group findings by **theme**, not by reviewer — and when a conditional seat fired, fold the 4th's findings in too; don't synthesize only the core three
   - Note where reviewers independently agreed (high signal)
   - Note where reviewers contradicted (worth flagging to the user)
   - Apply P0 / P1 / Judgment classification: **P0 / showstoppers** must be fixed or revised before install; **P1 / corrections** are concrete fixes to apply; **Judgment calls** are surfaced with their tradeoffs for the user to decide — don't pre-filter, and don't decide a judgment call for the user
   - Distill themes — don't dump 25 raw items if 3 themes cover them

6. **Present consolidated verdict to the user.** Use this output shape:

```markdown
## Gauntlet verdict — <artifact name>

**Reviewers:** design-reviewer, longevity-reviewer, red-team-reviewer (+ the conditional 4th when one fired: first-principles-reviewer or claude-code-harness-architect)
**Findings:** N showstoppers + M P1 corrections + K judgment calls

### Showstoppers (must fix or revise)
[grouped by theme; cite which reviewer(s) caught it]

### P1 corrections
[table or list; concrete fixes inline]

### Judgment calls
[your decision; surface tradeoffs but don't decide for the user]

### 4.8 conformance
[grounding-V result, each failure by status — MISSING / FILE-MISSING = showstopper, LINE-MISMATCH = P1; "grounding-V: clean" when none. Then the 6-item checklist: PASS, or each FLAG with the quoted offending line + the violated KB rule. Present even when the lens didn't fire: "4.8 conformance: N/A — target carries no prompt-bearing content (state what was inspected to reach N/A)."]

### What's revised vs original
[short diff summary so the user can see the net change]

### Recommendation
[install / revise-and-re-gauntlet / abandon]
```

**The `### 4.8 conformance` sub-section is required and always present** — even when N/A. Populate it from the step 2b grounding-V output and the longevity-reviewer's conformance-checklist findings, and never fold those into the general theme groups. A named, always-present slot is the anti-rot guarantee: it can't be silently synthesized away (its absence becomes a detectable defect).

## Dispatch template for each reviewer

When briefing each reviewer, include:

- **The artifact verbatim** (or file path with instruction to read it)
- **Context:** what this is, where it'll live, who'll maintain it, what it replaces
- **The reviewer's specific lens** (see table above) — don't make them guess what to focus on
- **The output format you want back** — usually a punch list with quotes/citations, P0/P1/Judgment classification
- **Instruction to be ruthless, not validating** — the user's preference is "real review, not polite suggestions"

### Conformance-lens dispatch addenda

Fires ONLY when the gauntlet target is a harness artifact that **contains or generates prompt-bearing text** — an agent definition, a skill's dispatch/handoff template, a CLAUDE.md dispatch rule, a memory pattern. When the target carries no prompt-bearing text (a pure data file, a settings.json with no embedded prose prompt), skip this section and record `4.8 conformance: N/A — no prompt-bearing content (<what you inspected to conclude that>)` in the verdict — state the basis, not a bare N/A, so a future reader can audit the call. Loose on-disk / hand-written prompts are out of scope — they aren't being installed, so they aren't in gauntlet's path (Layer 4's sweep + the stale-handoff guard cover those).

**Append to the longevity-reviewer's dispatch** — the 6-item conformance checklist, applied to the artifact's prompt-bearing content against the rubric bundled at `${CLAUDE_SKILL_DIR}/prompting-best-practices.md`. **First run `echo "${CLAUDE_SKILL_DIR}"` via Bash to get the resolved absolute path** — the variable expands in a skill's own bash commands but a dispatched agent won't expand it — then put that absolute path into the reviewer's dispatch so it reads a real file, not a literal `${CLAUDE_SKILL_DIR}` string. **Call Read on that rubric before resolving any item, and cite the rule text from the bundled file — not from the directive names in this dispatch alone** (do not paste rules inline). The six items are stable; the cited rule text is read live. If a cited directive name is not found in the KB, flag it as a stale reference rather than resolving the item PASS. Each item resolves **PASS / FLAG** (quote the offending line + cite the KB rule it violates) **/ N/A**, returned in the reviewer's existing punch-list format:

1. **Positive framing** — says what TO do, reserving "never/don't" for genuine hard prohibitions, rather than leading with a DON'T-heavy block. (KB: `positive-instructions-over-negative`, `positive-examples-over-negative`)
2. **Explicit scope** — every instruction states WHEN it applies, so a literal 4.8 reader neither over- nor under-applies it. (KB: `literalism-state-scope-explicitly`, `specify-task-intent-constraints-upfront`)
3. **Deliverables, not the reasoning chain** — prescribes WHAT to produce and in what shape; does not script HOW to think ("first consider X, then weigh Y"). (KB: `prefer-general-instructions-over-prescriptive-steps`)
4. **Grounding closer present** — tells its agent to read the real files / verify state rather than guess. (KB: `minimizing-hallucinations`, `ask-claude-to-self-check`)
5. **No softened hard-bars** — preserves security / force-push / verify-state hard-bars at full strength. The 4.8 "dial back CRITICAL/MUST" guidance applies to tool/skill-TRIGGERING language ONLY — never to a safety, force-push, or verify-state hard-bar. (KB: safety carve-out; `balancing-autonomy-and-safety`)
6. **Examples discipline** — any examples are correct, minimal, and consistent (not a stale or contradictory few-shot that mis-teaches). (KB: `examples-relevant-mirror-use-case`, `examples-diverse-cover-edge-cases`, `multishot-thinking-tags`)

_Budget the conformance findings separately: the longevity reviewer's standard length cap applies per-section, so the conformance output gets its own ~400-word budget — do not drop standard longevity findings to fit the conformance ones, or vice-versa._

**Append to the red-team-reviewer's brief** — the invariant lens, fired when the artifact installs or modifies a **check, gate, counter, notice, or any transform over protected state**. Two standing questions, each resolving **PASS / FLAG** (name the proxy + the silent-failure path) **/ N/A** (the artifact installs no such check):

1. **Proxy or property?** Does each check assert the property you actually care about, or a stand-in that can go green while the real property dies silently? Name the proxy and the property it stands in for.
2. **Silent-loss guard?** Can any transform drop or rewrite protected state without a loud, structural signal? If so it's a backdoor — require a structural delta (count + id-set preserved, change logged not silent) so silent loss becomes loud.

This lens self-applies — the architecture's own gates (including the grounding-V above) are in scope.

### Conditional 4th reviewer (harness changes)

Fires ONLY when the gauntlet target IS a Claude Code harness artifact being installed or edited — a skill, agent, hook, settings.json, CLAUDE.md, MCP config, output style, status line, or a behavioral-rule / memory-pattern file (e.g. a `feedback_*.md` rule, not a routine project-memory save). A doc that merely *mentions* a harness component is not a harness change; when in doubt, treat it as non-harness (stay at three) and note the call in the verdict.

When it fires — **if you have a `claude-code-harness-architect` agent installed** (it ships separately and is NOT bundled with this plugin, so it dispatches by its bare slug `claude-code-harness-architect`) — dispatch it as a 4th reviewer **in the same parallel message** as the three (step 3), briefed with the standard dispatch template above — `lens: harness fit`. Don't try to pre-check whether the agent exists; just attempt the dispatch, and if it errors because the agent isn't found, run the 3-reviewer core and note in the verdict that the harness-fit lens is unavailable in this distribution. It catches: wrong primitive (a hook where a skill fits, an agent where a one-shot prompt fits), collision with or duplication of an installed component, a better-fitting primitive the artifact didn't name, an ignored existing convention (open-work, agent-logging, the review ladder), and platform-true-but-strategically-wrong-for-this-harness calls. Before asserting a collision or duplication finding, it should `ls ~/.claude/agents/ ~/.claude/skills/` (and grep the relevant trees) so "collides with X / X already handles this" reflects the *current* installed set, not stale memory. On edits to *existing* artifacts (the common case), the collision lens is often N/A — the strategic-fit lens ("still the right primitive? does the change fit the harness?") is the primary value there; routine all-concur across a run is a signal the harness-change classification was too broad.

The grounding-V (step 2b) is unaffected — it remains a script step, not a reviewer. The agent count is **3, or 4 when a conditional seat fires**; fold the architect's findings into synthesis (step 5) exactly like the other three. Let it concur honestly when it finds nothing unique — agreement with another reviewer is cross-confirmation, not redundancy; never have it manufacture a finding to justify the slot.

### Conditional 4th reviewer (architectural directions)

Fires ONLY when the gauntlet target is a NON-harness **architectural-direction target**: a plan, spec, or design doc that *chooses an approach* — an architecture, a mechanism, build-vs-buy, an offer/pricing shape — that later work builds on. Concrete test: could a floor contract govern this target? If the artifact merely executes an already-chosen approach (a bug-fix plan, a doc tweak, a routine build step), it stays at three — and probably shouldn't be at gauntlet tier anyway. Tiebreaker with the harness-change conditional: **classify the target OBJECT, not its topic** — an installable harness file → architect; a plan/spec/design doc, even one about harness work → this seat. Never both.

When it fires, dispatch the bundled `chris-workflow:first-principles-reviewer` in the same parallel message, prompt opening with `MODE: REVIEW`, briefed with the standard dispatch template — lens: whole-approach-wrong. It catches: the irreducible job nobody re-derived, Defaults wearing Law uniforms in the premise, and wrong-machine-entirely. Operational notes:

- **If the target carries its own floor contract** (it's the output of a forward first-principles run), brief the seat as a contract check — "confirm the build matches its floor" — not a fresh derivation; re-deriving its own prior output produces verdict loops.
- **If the agent already reviewed this artifact in this session** (e.g. /rev's floor-contract drift check fired), hand its existing output to synthesis instead of dispatching again — double-dispatch doubles reps-log entries for one review pass.
- The agent self-appends a reps-log entry to `~/.claude/first-principles-log.md` (SOLVE, `Self-caught: n/a`, `Source: dispatched`) and reproduces it in its output — expected behavior, not a defect.
- If the project keeps an `agent-log.md` dispatch log, log this dispatch like every other reviewer.
- Let it return MINIMAL honestly — a vindicated approach is a valid finding, not a wasted seat; never have it manufacture gaps to justify the slot. Fold its findings into synthesis like the others.

## Cost & timing expectations

- Three Sonnet (high-effort) agents in parallel = ~30-90 seconds wall-clock per reviewer; on a conditional-seat run, add the 4th — the first-principles-reviewer (architectural directions; inherits the session model) or the Opus harness-architect (harness changes; runs longer, KB-backed + WebFetch)
- ~$0.50-$2.00 per gauntlet run depending on artifact size and reviewer thoroughness
- Run in background (not foreground) so the user can keep working while they review

## What "done" looks like

The user gets a consolidated verdict that they could not have produced as efficiently any other way: three (or four when a conditional seat fired) independent expert lenses on the same artifact, with overlapping findings cross-confirmed and contradictions surfaced. Either the artifact is install-ready with confidence, or revisions are scoped to specific themes the user can decide whether to address.

## Composition with other skills

- **Downstream:** Once gauntlet passes, install the artifact. If gauntlet flagged showstoppers, revise → re-run gauntlet → install.

## Failure modes

- **A reviewer doesn't return.** Don't block on it. Present the remaining reviewers' synthesis with a note flagging the missing lens, and offer to retry the missing one. On a conditional-seat run the 4th is the most likely late one (the architect especially — Opus + KB-backed) — a 3-of-4 synthesis with a noted gap is the right fallback, not a silent drop.
- **All reviewers return clean.** Rare but possible. Surface as "✓ No blocking findings. The reviewers found nothing to revise." Don't manufacture concerns to seem useful.
- **Reviewers contradict each other.** Common when design-reviewer says "platform supports this" and longevity-reviewer says "but the user won't actually use it." Both are valid — surface the contradiction; the user decides.
- **Artifact is too small for full gauntlet.** Confirm with the user before burning $1+ on a trivial review. Suggest single-agent `/rev` instead.

## Keep the gauntlet sharp

- Reserve the gauntlet for high-blast-radius work; route routine code changes to `/rev` (the signal-to-noise is bad for low-stakes work).
- Surface every reviewer finding for the user to judge — pre-filtering hides signal.
- Dispatch the reviewers in parallel (one message); sequential wastes wall-clock time.
- Always synthesize into one consolidated verdict — raw punch lists are harder to act on than a single synthesis.
