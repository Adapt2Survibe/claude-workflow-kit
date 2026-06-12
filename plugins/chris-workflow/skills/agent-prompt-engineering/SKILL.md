---
name: agent-prompt-engineering
description: Write surgical agent prompts using a canonical 7-layer formula (Identity / Files to Read / Mission / Checklist / Output Specification / Conflict Resolution / Behavioral Guardrails). Use when spawning agents, writing autonomous build instructions, creating audit swarms, or crafting any prompt that delegates work to AI agents. Triggers on "write a prompt for", "spawn an agent", "create agent instructions", "prompt engineering", "how should I prompt this", "write instructions for an agent", "launch agents". Includes a dispatch-vehicle decision tree (Workflow for parallel fan-out, native multi-Agent for trivial fan-out, CLI-handoff for recursive/hook/multi-hour). For handoff prompts that include hook installs, recursive subagent dispatch, multi-hour autonomous runs, or `${CLAUDE_PROJECT_DIR}` placeholders, applies the mandatory Handoff Dispatch Protocol — explicit terminal-CLI dispatch instructions appended to the prompt; never Agent-tool subagent for those handoff types. Produces prompts that achieve 95%+ first-pass success rates on complex multi-step tasks.
metadata:
  type: user
---

# Agent Prompt Engineering — The 7-Layer Formula

---

## When this skill fires

Triggers on:
- "write a prompt for"
- "spawn an agent"
- "create agent instructions"
- "prompt engineering"
- "how should I prompt this"
- "write instructions for an agent"
- "launch agents"
- Any task where work is being delegated to an AI agent

For parallel, recursive, or deferred dispatch, see the **Dispatch-vehicle decision tree** below (Workflow / native multi-Agent / CLI-handoff / scheduled).

### 4.8 dispatch additions (tool-use + subagent count)

When the generated agent's job depends on reliable tool calls (verification, audits, state checks, any verify-before-write work):
- Tell the agent explicitly: "call the tool — do not reason about what it would return." On 4.8, low effort makes an agent shortcut by reasoning about a tool's likely output instead of calling it, which silently breaks verify-state work.
- Flag that the dispatch should run at RAISED effort for the same reason.

When the dispatch needs parallel subagents:
- State the COUNT and the per-agent contract explicitly ("spawn N subagents in parallel, each does X, all return shape Y"). 4.8 is conservative about spawning subagents and leans toward the main thread — it will not self-select a swarm.
- BUT only spawn subagents when the work is genuinely parallel/independent. Subagent orchestration is a native strength, not a default — a single in-thread pass beats a swarm for sequential or small work. Steer the count UP when parallel work is real; do NOT manufacture a swarm to look busy. The lever is bidirectional: 4.8 under-spawns by default (steer up explicitly), and a reflexive "always spawn N" over-corrects (spawn only when warranted).

→ This subsection owns the COUNT and EFFORT steer. For WHICH vehicle to dispatch with (single Agent / Workflow / fresh-CLI handoff / scheduled), see the **Dispatch-vehicle decision tree** in the dispatch section near the end of this skill.

---

## Prompting principles the formula bakes in (Opus-4.8 era)

The 7 layers are the *structure*. These principles are *why each layer is shaped the way it is* — apply them while filling every layer. Sourced from Anthropic's Opus-4.8 prompting guidance.

1. **Frame positively — say what to do, not what to avoid.** "Tell Claude what to do instead of what not to do." A DON'T is a last resort, reserved for true hard prohibitions (safety, the anti-hallucination guard). When you catch yourself writing a prohibition, first try to rewrite it as the positive behavior you want. Example: instead of "don't be vague," write "name the deliverable and its acceptance criterion." **Exception — do NOT rewrite these as positives:** the anti-hallucination guard ("flag uncertainty / mark INFERRED / cite sources") and any irreversible-action prohibition (ask before deleting / force-pushing / affecting shared systems) STAY as flat DON'Ts. The prohibition is the point; a "positive" rephrasing weakens it.

2. **Give every instruction its WHY.** Providing the motivation behind an instruction lets the agent generalize correctly to cases the instruction didn't enumerate — "Claude is smart enough to generalize from the explanation." A guardrail with no rationale is a guardrail the agent will misapply at the first edge case. One clause is enough: "...so the output stays comparable across the N items."

3. **The colleague test (golden rule).** Before dispatch, read the prompt as if you were a colleague with no context on the task. If a competent stranger would be confused, the agent will be too. This is the concrete bar for "is this prompt clear and direct."

4. **Ask explicitly for "above and beyond."** The agent will not infer that you want a thorough, fully-featured result from a terse ask. If you want more than the literal minimum, request it in the Mission ("go beyond the basics," "include as many relevant features as possible"). The patience-licensing closer is the floor of this, not the ceiling.

5. **The prompt's own style leaks into the output.** Formatting in the prompt influences the agent's response formatting. If you want flowing prose back, write the prompt in prose; if you want terse structured findings, write the prompt terse. When output format matters, state it explicitly (see Layer 5) AND match the prompt's style to it.

6. **Front-load the whole spec.** State the task, its intent, and its constraints up front in one well-formed prompt rather than dribbling clarifications across turns. A complete first prompt outperforms an incremental one.

7. **When thinking is OFF, scaffold the reasoning manually.** If the target agent runs with adaptive/extended thinking disabled (see `effort-thinking-config`), give it an explicit two-part shape: a `<thinking>` block to reason in, then an `<answer>` block for the final output. This recovers chain-of-thought benefit without the thinking budget. Omit when thinking is ON — the scaffold is redundant then. (Tag mechanics defer to `xml-harness-wide`.)

8. **Prescribe the WHAT; stay general on the HOW.** Be prescriptive about the *deliverables* — the Layer-5 output schema, the 7-layer structure, and Layer-4 ordering where sequence is load-bearing. Stay general about the agent's *reasoning*: don't hand-script how it thinks — a clear goal plus "think thoroughly about X" beats a human-written step-by-step reasoning plan, because on 4.8-class models the model's reasoning exceeds what you'd prescribe (over-scripting it caps the agent below its own planning). This is the leg that keeps the formula's prescriptive spine coherent rather than contradictory: Layer 4's "execute the numbered sequence faithfully" governs the ORDER of the *deliverables* (the WHAT), and the Layer-4 deliverables-not-reasoning-steps guard keeps the *reasoning* (the HOW) un-scripted — the two rules act on different objects (deliverable order vs. internal reasoning), so they never conflict.

---

## The 7-Layer Formula (canonical layer names)

Every well-formed agent prompt contains seven layers in this exact order. The high-quality prompts contain all seven. Some handoffs add a Layer 0 (Why this exists / Pre-flight) before Layer 1; this is documented as a variant.

### Canonical XML tag vocabulary

When a generated prompt mixes 2+ content types (instructions + context + input + example output) or ships 20k+ inline tokens, wrap each layer's content in a named XML tag so Opus 4.8 parses it unambiguously. Why: 4.8 reads mixed-content prompts more reliably when each content type is delimited, and a *consistent* tag vocabulary across every prompt the harness emits means the model never has to relearn the schema.

Use this fixed vocabulary (tag names mirror the layer names, so the schema is self-documenting):

| Layer | Tag |
|---|---|
| 1 Identity | `<identity>` (or state inline as a role sentence; tag optional for one-liners) |
| 2 Files to Read | `<files_to_read>` |
| 3 Mission | `<mission>` |
| 4 Checklist | `<checklist>` |
| 5 Output Specification | `<output_spec>` |
| 6 Conflict Resolution | `<conflict_resolution>` |
| 7 Behavioral Guardrails | `<guardrails>` |
| examples | `<example>` (single) / `<examples>` (multiple) |
| inline source documents | `<documents>` → `<document index="n">` → `<source>` + `<document_content>` |

Do NOT XML-wrap short single-purpose prompts (a one-line role + one-line ask) — forcing tags there is bloat and adds a 4.8 over-thinking tax.

### Layer 0 — Why this exists *(optional preamble)*

A short framing block answering "why does this work exist? What's upstream?" before the agent gets to its identity. Common in multi-hour autonomous builds. Optional but valuable when context shifts the agent's posture (e.g., "this is part of a 3-step migration; you are step 2").

### Layer 1 — Identity

A single sentence (or compound sentence) that frames the agent's identity AND the task at once.

**Pattern:** `You are [task-specific role]. [Task statement in active voice].`

**Discipline:**
- The role is task-specific, not a generic title (e.g., "forensic content extractor," "reconstructor," "reverse-engineer-er")
- The goal is stated in plain language a non-technical person would understand
- No abstractions
- **Why the role line earns its place:** setting a role focuses the agent's behavior and tone for the task — even a single sentence measurably changes output. This is the cheapest steering lever in the prompt; never skip it. (Principle 2: the role IS the WHY for the whole prompt.)

### Layer 2 — Files to Read (in this exact order)

The absolute paths to every file/folder the agent must read or write, given as a numbered or bulleted list IN PRIORITY ORDER. Variant name in some handoffs: "Context — what to read first."

**Discipline:**
- All paths absolute, never relative
- Order matters — first files are read first
- File sizes often included so agent knows the scale
- Multiple paths grouped logically with one-line annotations explaining each
- Output paths deeply nested and intention-revealing (`/outputs/<skill-name>/spec.md`)
- **Verify every Layer 2 file is visible on the build agent's starting branch** (per `feedback_handoff_layer2_files_visible_to_build.md`) — stale-base failure mode is the #1 handoff bug

### Layer 3 — Mission

What "done" looks like, stated as a clear bounded goal. NOT a list of steps (that's Layer 4); a statement of the terminating outcome.

**Discipline:**
- One paragraph max
- Names the deliverable + its acceptance criterion
- Distinguishes the work from adjacent work the agent should NOT do
- If the work has a hard stop condition, name it here
- **State the intent, not just the deliverable.** Say *why* this work exists in one clause — the agent generalizes the goal correctly to cases the acceptance criterion didn't spell out.
- **If you want "above and beyond," ask for it here.** The agent won't infer ambition from a terse Mission. When thoroughness or feature-completeness matters, request it explicitly ("go beyond the basics," "cover the edge cases, not just the happy path").

### Layer 4 — [Task-specific checklist]

The numbered or milestone-broken checklist the agent works through. **Layer 4's NAME is variable by domain:**
- Brainstorm prompts: "The Five Questions" (or N Questions)
- Plan-execution prompts: "Phase 0 + N-Milestone Checklist" (with self-checks between milestones)
- Audit prompts: "The N-Item Checklist" / "Findings to Address"
- Build prompts: "Phase Sequence"

**Discipline:**
- Numbered list, NOT bulleted (sequence is verifiable)
- Each item is concrete and testable
- Multi-hour autonomous builds use Phase 0 (pre-flight) + milestones (M1, M2, ...) with "Self-check before M(N+1)" sub-lists
- Paired with Layer 5 (output schema): Layer 4 says WHAT to do, Layer 5 says how the output is shaped
- 4.8 executes a numbered sequence faithfully in order without skipping, reordering, or injecting steps — so put real ordering IN the numbers; don't rely on prose to imply sequence

**Guard — deliverables, not reasoning steps (Opus-4.8):** Layer 4 enumerates DELIVERABLES and milestones — WHAT the agent must produce and in what order when order matters — never the internal reasoning sequence. Do NOT script HOW the agent should think (no "first consider X, then weigh Y"); on 4.8-class models that caps the agent below its own planning. State the goal + success criterion and let it reason. Prescribe the destination and the deliverables; leave the route to the model.

### Layer 5 — Output Specification

The exact shape the agent's output should take. Often a fenced code block showing the literal template, OR a contract describing the deliverable's structure.

**Discipline:**
- Templates fenced as markdown code blocks
- Naming conventions specified explicitly (`<type>_<filename>_<line>.txt`)
- When format is "one file per item," naming pattern is given
- Output paths absolute
- File extensions explicit
- **When output format matters, specify it positively.** State the format you want ("flowing prose paragraphs," "a numbered list," "JSON matching this schema") rather than what to avoid. For markdown-sensitive output, say so explicitly — the agent's default markdown density may not match what you want.
- **Provide steps as a numbered list when order or completeness matters.** Sequence-dependent work belongs in numbered Layer 4 items; one-shot output shape belongs here.
- For LENGTH, describe verbosity per output type (e.g. "one-line verdict + ranked punch list") rather than a global "be concise"/"be thorough" — 4.8 calibrates verbosity to the task when not over-constrained
- **Override LaTeX for prose deliverables (Opus-4.8).** 4.8 defaults to LaTeX for math/technical content. Most reports, handoffs, and findings are plain prose — when the deliverable is prose (not a math doc), bake the doc's plain-text instruction into the emitted prompt verbatim: "Format your response in plain text only. Do not use LaTeX, MathJax, or any markup notation such as \( \), $, or \frac{}{}. Write all math expressions using standard text characters (e.g., "/" for division, "*" for multiplication, and "^" for exponents)." Pair with the markdown-preferences bullet above.

### Layer 5b — Examples *(optional but high-leverage)*

Examples are one of the most reliable ways to steer output format, tone, and structure — often more reliable than describing the format in prose. Add them when the output shape is hard to specify abstractly (a voice, a finding format, a non-obvious template).

**Discipline:**
- **Relevant:** each example mirrors the actual use case closely, not a toy.
- **Diverse:** examples vary enough that the agent doesn't latch onto an unintended pattern; cover at least one edge case, not just the happy path.
- **Count:** include 3–5 examples for best results. One example teaches a pattern; 3–5 teach the *boundaries* of the pattern.
- **Self-check meta-step:** before dispatch, you can ask a fresh pass to evaluate your examples for relevance and diversity, or to generate additional ones from your initial set.
- **Show the reasoning, not just the answer (multishot CoT):** when the example's VALUE is the reasoning pattern (not just the output shape), wrap the worked-through reasoning in `<thinking>` tags inside the example so the agent learns *how* to get there, not only *what* the endpoint looks like. Tag mechanics defer to `xml-harness-wide` if it has shipped.
- Wrapping examples in tags so the agent separates them from instructions is governed by the `xml-harness-wide` spec; if that spec has shipped, follow its tag vocabulary here.

### Layer 6 — Conflict Resolution

The trust hierarchy + tiebreak rules for when sources disagree. Trust-hierarchy structure, typically 4 numbered items:

```markdown
## Layer 6: Conflict Resolution

1. **[Source X] is AUTHORITATIVE** for [scope] — when X and Y disagree on [scope], X wins.
2. **[Source Y] is AUTHORITATIVE** for [scope] — when ...
3. **When two findings overlap** — apply the more conservative reading.
4. **When in doubt, ask the user BEFORE [destructive/expensive action].**
```

This layer is what lets future operators / reviewers override the handoff's defaults when the handoff contradicts the work's stated purpose.

### Layer 7 — Behavioral Guardrails

Four sub-sections, always in this order:

**How to fill these sub-sections (Opus-4.8 framing):**

- **DO carries the weight; DON'T is the exception.** Express each guardrail as the behavior you want whenever possible. Move a prohibition to DON'T only when it's a genuine hard line — safety, the anti-hallucination guard, or an irreversible-action boundary. "Don't refactor adjacent code" → prefer DO: "change only lines that trace to the Mission." (Principle 1.)
- **Give each guardrail its WHY in one clause.** A guardrail with a rationale generalizes to edge cases the wording didn't cover. (Principle 2.)
- **Keep the hard bars hard.** The anti-hallucination guard, read-only constraints, and any "ask before destructive/irreversible action" rule stay in DON'T as firm prohibitions — positive-framing does NOT mean softening these. (See the autonomy/safety boundary: confirm before deleting files, force-pushing, or affecting shared systems.)
- **If the agent has tools, prompt for tool use explicitly.** Opus-4.8 follows tool direction precisely but will *suggest* rather than *act* if the ask is soft. When the agent must edit/run/fetch, say so in the imperative ("make these edits," "read the file before answering") — never "you could suggest changes." Add as a DO item.

```markdown
## Layer 7: Behavioral Guardrails

### DO:
- [positive directives — what behaviors to actively perform]

### DON'T:
- [hard prohibitions — what NEVER to do]
- [anti-hallucination guard: "flag uncertainty," "mark INFERRED," or "cite sources"]
- [operational constraints: read-only, don't modify outside scope]
- [STATE THE SCOPE of every guardrail explicitly — 4.8 applies the literal scope you write. "Always X" reads as literally always; if you mean "always when editing files," write that. Do NOT add forced progress-update cadence ("report after each step") — 4.8 holds coherence over long runs natively and forced cadence derails it into performing updates instead of working. Genuine human-verified phase gates are control points, not cadence — keep those.]

### IF STUCK:
- [fallback procedures: what to do if a Layer 2 file is missing, if a tool fails, if context runs out]

### Stop conditions:  (alternative header: "STOP WHEN:")
1. [terminating condition 1]
2. [terminating condition 2]
3. [any condition that should HALT work and surface to the user]
```

This sub-structure is non-negotiable for shippable handoffs. Verified across 8 production handoffs.

**Optional drop-in snippets (use only when the default is miscalibrated):**

- **Progress-update cadence (describe, don't force):** Opus-4.8 may skip verbal summaries after tool calls and jump to the next action. If you specifically want visibility, *describe* the cadence — do not bolt on a rigid "summarize every N tool calls" scaffold (that fights the model's calibration; see the overtrigger spec):
  > "After completing a task that involves tool use, provide a quick summary of the work you've done."
- **Decrease verbosity:** when an agent over-explains, state the target directly rather than adding nags:
  > "Be concise. Report findings and decisions; skip narration of routine steps. Match this prompt's brevity in your output."

**Canonical agentic guardrail snippets (Opus-4.8 verbatim — synced to Anthropic's Opus-4.8 prompting guidance; re-verify the wordings at model change).** When the emitted agent will edit code, answer questions about files, or create scratch files, drop the matching platform-tuned block into its Layer 7 — paste verbatim; these are the exact wordings 4.8 is tuned for. They REINFORCE the hard bars (never soften them).

*When the agent edits code or files* — minimize overengineering (encoding the simplicity-first and surgical-changes principles):

```
Avoid over-engineering. Only make changes that are directly requested or clearly necessary. Keep solutions simple and focused:

- Scope: Don't add features, refactor code, or make "improvements" beyond what was asked. A bug fix doesn't need surrounding code cleaned up. A simple feature doesn't need extra configurability.

- Documentation: Don't add docstrings, comments, or type annotations to code you didn't change. Only add comments where the logic isn't self-evident.

- Defensive coding: Don't add error handling, fallbacks, or validation for scenarios that can't happen. Trust internal code and framework guarantees. Only validate at system boundaries (user input, external APIs).

- Abstractions: Don't create helpers, utilities, or abstractions for one-time operations. Don't design for hypothetical future requirements. The right amount of complexity is the minimum needed for the current task.
```

*When the agent answers questions about code/files* — minimize hallucinations (encoding verify-state-before-answering; this REINFORCES the anti-hallucination guard, never softens it):

```
<investigate_before_answering>
Never speculate about code you have not opened. If the user references a specific file, you MUST read the file before answering. Make sure to investigate and read relevant files BEFORE answering questions about the codebase. Never make any claims about code before investigating unless you are certain of the correct answer - give grounded and hallucination-free answers.
</investigate_before_answering>
```

For a non-code research/audit agent, generalize "code" → "source material" but keep the `<investigate_before_answering>` tag name and the "you MUST read the file before answering" clause verbatim — those are the load-bearing parts.

*When the agent may create temporary scratch files* — clean up after itself:

```
If you create any temporary new files, scripts, or helper files for iteration, clean up these files by removing them at the end of the task.
```

Scope "temporary" narrowly when you emit this snippet: it means scratch/iteration files the agent itself created — NOT checkpoint files, phase outputs, state files (`progress.txt` / `tests.json`), `*-wip` drafts, or anything a downstream step, the next phase, or the user will read. Pair it with an explicit exclusion: "Do NOT delete checkpoints, output artifacts, or in-progress work." (A keep-in-progress-work and no-`git add -A` posture overrides a blanket cleanup.)

### The Closer (grounding always; thoroughness gated)

Every prompt ends with a GROUNDING instruction — always present, near-zero cost, reinforces Verify-State/anti-hallucination: **"Read the actual files, don't guess."**

Add a THOROUGHNESS cue — **"Be thorough. Take as long as needed."** — ONLY for genuinely hard, multi-step, ambiguous, or multi-hour autonomous handoffs. Do NOT stamp it onto scoped or mechanical tasks: on Claude 4.8 a blanket "take as long as you need" is read literally and inflates effort/latency where it isn't wanted. The handoff class this skill generates for autonomous multi-hour builds automatically qualifies for the thoroughness cue.

Optionally pair the thoroughness cue with a stakes anchor ("The user is asleep and wants me to use this time well"). This is the **patience-licensing pattern** — used where short-circuiting is the risk, not everywhere.

**Self-check before returning (bake into the closer when the task has a checkable success criterion):** emit an explicit final-verification instruction — "Before you finish, verify your output against [the Mission's acceptance criterion / Layer 5 schema / Layer 7 stop conditions]; if any check fails, fix it before returning." This is the prompt-level encoding of loop-until-verified and iterate-with-yourself-first: the agent runs its own filter before handing back, which is cheaper than the user's filter. Add it whenever Layer 3 or Layer 5 gives the agent something concrete to check against.

Whether to count the Closer as Layer 8 vs. a structural fixture below Layer 7 is left open.

---

## Compact Template

```markdown
[Optional Layer 0: Why this exists]

You are [task-specific role]. [One-sentence task statement].

## Layer 2: Files to Read (in this exact order)

1. `/absolute/path/1` ([annotation: size, age, what it is])
2. `/absolute/path/2` ([annotation])

## Layer 3: Mission

[One-paragraph statement of done-state + acceptance criterion.]

## Layer 4: [Task-specific checklist name]

1. [Concrete checkable item 1]
2. [Concrete checkable item 2]
3. ...

## Layer 5: Output Specification

Save to `/absolute/output/path/` as `<naming-pattern>.ext`.

\```
[fenced code block showing literal template the agent should render]
\```

## Layer 6: Conflict Resolution

1. **[Source X] is AUTHORITATIVE** for [scope] ...
2. **[Source Y] is AUTHORITATIVE** for [scope] ...
3. **When findings overlap** — [conservative reading]
4. **When in doubt, ask the user BEFORE [action].**

## Layer 7: Behavioral Guardrails

### DO:
- [positive directives]

### DON'T:
- [hard prohibitions + anti-hallucination guard]

### IF STUCK:
- [fallback procedures]

### Stop conditions:
1. [terminating condition 1]
2. ...

---

Read the actual files, don't guess. [If the task is hard/multi-step/multi-hour: "Be thorough. Take as long as needed." + optional stakes anchor.]
```

### XML-tagged variant (for mixed-content / long-context dispatches)

```
<identity>
You are a [role] working on [project]. [Posture sentence.]
</identity>

<files_to_read>
- /absolute/path/one
- /absolute/path/two
</files_to_read>

<mission>
[one-paragraph goal with acceptance criterion]
</mission>

<checklist>
1. [first verifiable step]
2. [second verifiable step]
</checklist>

<output_spec>
[exact return shape — file path, format, structure]
</output_spec>

<conflict_resolution>
[escalation path]
</conflict_resolution>

<guardrails>
- [behavioral rule]
- [behavioral rule]
</guardrails>
```

For dispatches that feed multiple files inline, put the longform data at the TOP (above mission/instructions) wrapped as:

```
<documents>
  <document index="1">
    <source>/absolute/path/one</source>
    <document_content>
      {{FILE_ONE}}
    </document_content>
  </document>
</documents>
```

…then the `<mission>` / `<checklist>` below it. Queries-at-the-end can lift response quality up to 30% on multi-document inputs (per Anthropic's 4.8 prompting guidance — re-verify the figure at model change).

---

## Quality Checklist (15 items — 2026-05-30 4.8 hardening)

Pre-flight checks. Run before dispatching:

1. ✅ **Identity specified.** Layer 1 names a task-specific role, not generic "you are an agent."
2. ✅ **All Layer 2 paths absolute and verified.** Zero relative paths. Every file confirmed to exist on the agent's starting branch.
3. ✅ **Mission stated in one paragraph.** Done-state + acceptance criterion both present.
4. ✅ **Layer 4 checklist numbered, not bulleted.** Sequence is verifiable.
5. ✅ **Layer 5 output schema fenced.** If producing files, literal template in a markdown code block. Naming pattern explicit.
6. ✅ **Layer 6 conflict resolution defaults specified.** At least 2 authority assignments + "ask the user before destructive action" tiebreak.
7. ✅ **Layer 7 has all four sub-sections.** DO + DON'T + IF STUCK + Stop conditions present.
8. ✅ **Last-verified stamp present + launch-context fallback tested.** (Pass-1 fix #10 — added 2026-05-01)
9. ✅ **Colleague test passed.** Re-read the whole prompt as a stranger with no task context. If any layer would confuse a competent colleague, it'll confuse the agent — revise. (This is the iterate-first pass for prompts.)
10. ✅ **Guardrails positive-first, with WHY.** Layer 7 expresses behaviors as DO wherever possible; DON'T holds only genuine hard lines (safety, hallucination guard, irreversible-action boundary). Each non-obvious guardrail carries a one-clause rationale.
11. ✅ **Tool-use is explicit (if the agent has tools).** Any agent expected to edit/run/fetch is told so in the imperative, not asked to "suggest."
12. ✅ **"think"-word lint (when thinking is off).** If the target agent runs with thinking OFF, replace bare "think" / "think about" with "consider," "evaluate," or "reason through." The literal token "think" can mis-trigger thinking behavior — the source names **Claude Opus 4.5** specifically (4.8 applicability unverified; the swap is harmless either way). (No change needed when thinking is ON.)
13. ✅ **XML-tagged when mixed-content.** If the prompt mixes 2+ content types or ships 20k+ inline tokens, each layer is wrapped in its canonical XML tag (see the tag vocabulary above).
14. ✅ **Return shape wrapped in a named output tag** (not just described in prose) — strengthens literal-block convergence on parallel-wave/gauntlet/rev dispatches.
15. ✅ **Multi-doc dispatches put longform data at the top,** wrapped in `<documents>`/`<document index="n">` with `<source>`+`<document_content>`.

If any check fails, revise before dispatching.

---

## Anti-Patterns

| Anti-pattern | Why it fails | Correct alternative |
|---|---|---|
| "I'll just write the prompt manually" | Loses 7-layer formula; agent picks vague approach | Invoke the skill |
| Generic role ("you are a helpful agent") | Loses task-specific priming | Use task-specific role |
| Relative paths (`./outputs/`) | Subagent CWD differs from dispatcher | Always absolute (`/Users/.../outputs/`) |
| Vague "extract everything useful" | Agent picks subset without verifiability | Numbered Layer 4 checklist with concrete checks |
| Missing anti-hallucination guard | Agent invents content when evidence is thin | Embed "flag uncertainty, don't fabricate" in Layer 7 DON'T |
| No Layer 5 output template | Agent invents schema; inconsistent files | Fence the exact template |
| Open-ended budget ("be quick") on a hard task | Agent short-circuits; produces shallow work | Add "Be thorough. Take as long as needed." — for hard/multi-step tasks only |
| Blanket "be thorough" on a scoped/mechanical task | 4.8 reads it literally; inflates effort + latency | Gate the thoroughness cue to task complexity; keep only the grounding closer |
| Agent-tool subagent for the build handoff | Recursive Task fails in default permission mode + `${CLAUDE_PROJECT_DIR}` empty | Fresh top-level CLI dispatch |
| "Re-rev framing in prompts" as substitute for /rev twice | Loses skill's intent baking | Invoke /rev TWICE via the skill |
| Skipping pre-flight to move faster | Handoff prompt rot, stale-base failure | Never skip pre-flight |
| All-prohibition guardrails ("don't X, never Y") | Agent has no positive target; misapplies at edge cases | Express as DO; reserve DON'T for hard lines + give each a WHY |
| "Can you suggest changes…" to an agent meant to act | 4.8 follows it literally — suggests instead of editing | Imperative tool direction: "make these edits," "read the file first" |
| No examples for a hard-to-describe output (voice, finding format) | Prose spec underdetermines the shape; output drifts | Add 3–5 relevant, diverse examples (Layer 5b) |
| Unfenced return shape (prose, not a named output tag) | Weakens literal-block convergence on parallel-wave/gauntlet/rev | Wrap the required return shape in a named output tag (`<output_spec>`) |

---

## Prefill-removal migration (Opus-4.6+ — assistant-turn prefill now 400s)

Prefilling the last assistant turn (seeding the start of the response) is removed in 4.6+ and returns a 400. Any emitted prompt or dispatch script that relied on prefill must migrate. When generating a prompt, do NOT instruct the operator to prefill the assistant turn; instead bake the intended steering into the prompt body using these five replacements:

1. **Use structured outputs instead of prefill-to-shape.** If prefill was used to force JSON/format, specify the output schema in Layer 5 (and use the platform's structured-output mechanism) rather than seeding the opening token.
2. **Eliminate preambles by instruction, not by prefill.** Where prefill was used to skip "Sure, here's...", add an explicit instruction: "Respond directly with [the deliverable]; no preamble, no sign-off." (Cross-ref the claude-md no-preamble norm.)
3. **Handle refusals via the prompt.** Where prefill forced past an over-cautious refusal, instead state the legitimate purpose and constraints in Layer 1/Layer 3 so the model has the context to proceed correctly — do not engineer around the safety surface.
4. **Continuations:** for long outputs that previously used prefill to continue, instruct the agent to produce the full deliverable in one pass (or to checkpoint to a file), rather than seeding a continuation token.
5. **Context hydration & role consistency:** where prefill anchored a persona/role, move that into the Layer 1 role line and Layer 0 context — the role line (Principle 2 / the role-rationale bullet) is the supported steering lever now, not assistant-turn prefill.

---

## Handoff Dispatch Protocol (MANDATORY for specific handoff types)

For handoff prompts that involve:
- Hook installs
- Recursive subagent dispatch
- Multi-hour autonomous runs
- `${CLAUDE_PROJECT_DIR}` placeholders

**DO NOT use Agent-tool subagent dispatch.**

**Instead:** Generate the handoff prompt as a file, then provide the user with the terminal command to execute it in a fresh top-level `claude` CLI session:

```bash
cd <target-worktree-path>
claude --append-system-prompt-file <handoff-path>
# OR for interactive resume:
claude
# Then paste the handoff in the first message
```

**Why:**
1. Recursive dispatch fails in Agent-tool subagents (current architecture limit)
2. `CLAUDE_PROJECT_DIR` is empty in Zed-launched subagents; many handoff scripts depend on it
3. Top-level CLI ensures full plugin loading, SessionStart hook firing, MEMORY.md auto-load

### Proportionality gate

Match the dispatch shape to the task's scope. Don't use a 4-hour autonomous run for a 10-minute task; don't use Agent-tool subagent for a multi-hour build. The dispatch shape comparison table:

| Dispatch shape | When to use | When NOT |
|---|---|---|
| Agent-tool subagent | Single-task tight scope, no recursive dispatch, <1 hour | Multi-hour, recursive, hook-installing |
| Fresh top-level CLI | Multi-hour autonomous builds, hook installs, recursive needed | Tiny tasks |
| Workflow / native parallel-wave (one message, multiple Agent calls) | N independent agents on shared context — see the dispatch-vehicle decision tree | Sequential dependencies |
| Scheduled remote | Time-deferred work (cron, future trigger) | Immediate needs |

### Parallel-wave carve-out

When dispatching N agents in parallel via a SINGLE Agent-tool message (one message, multiple Agent calls), the recursive-Task rule doesn't apply — each agent is a leaf, not a re-dispatcher. This is native parallel dispatch (see the dispatch-vehicle decision tree's **Native parallel dispatch** note).

```python
# CORRECT — single message, multiple parallel dispatches
[
  Agent(description="Agent A", subagent_type=..., prompt=..., run_in_background=True),
  Agent(description="Agent B", subagent_type=..., prompt=..., run_in_background=True),
  Agent(description="Agent C", subagent_type=..., prompt=..., run_in_background=True),
]
```

### Verification step

Before declaring the handoff dispatch-ready, run:
1. `ls` on every Layer 2 file path (confirm visible)
2. `git branch --show-current` to confirm the branch (per the parallel-instance commit-branch rule)
3. Confirm the `Last verified:` stamp matches today's date

### Last-verified stamp

Every handoff carries a `**Last verified:** YYYY-MM-DD` near the top so future operators can detect handoff rot before dispatching. The stamp is updated each time the handoff's preconditions are re-checked.

### Launch-context fallback

If the build agent finds `${CLAUDE_PROJECT_DIR}` is empty at runtime (Zed-launched subagents have this bug):

```bash
# Explicit export at top of any bash heredoc the handoff uses
export CLAUDE_PROJECT_DIR="/absolute/path/to/<project>"
```

### Vocabulary lock

Locked terms — don't substitute synonyms in handoff prose:

- "Mission" (not "goal" / "task" / "purpose")
- "Behavioral Guardrails" (not "rules" / "constraints" / "limits")
- "Conflict Resolution" (not "tiebreak" / "priority" / "trust hierarchy" — though "trust hierarchy" is acceptable as a paraphrase in the section's prose)
- "Stop conditions" or "STOP WHEN" (not "exit conditions" / "termination criteria")

### Provisional status

When the handoff is dispatch-ready but has known open questions, mark the Status field:

```markdown
**Status:** PROVISIONAL — pending [open question 1], [open question 2]
```

vs. the final values: `ACTIVE` / `SHIPPED` / `ABANDONED` / `SUPERSEDED`.

---

## Handoff Convention

Every handoff document carries a structured header at the top:

```markdown
**Created:** YYYY-MM-DD
**Status:** ACTIVE | SHIPPED | ABANDONED | SUPERSEDED | PROVISIONAL
**Branch:** <branch-name> | NA (annotation in parens explaining why no branch)
```

### Status field semantics

- **`ACTIVE`** — handoff is dispatch-ready; the work it describes is unfinished
- **`SHIPPED`** — work completed and merged; handoff is historical (move to archive)
- **`ABANDONED`** — work decided against; handoff is historical (move to archive); reason captured
- **`SUPERSEDED`** — work was started but replaced by a different approach; pointer to successor handoff
- **`PROVISIONAL`** — dispatch-ready but has open questions blocking execution

### Branch field shapes

- `**Branch:** menu-build-wip` — named build branch
- `**Branch:** NA (small-scope hardening — branch chosen at dispatch time, not pre-named)`
- `**Branch:** NA (brainstorm output is two artifacts: a spec doc + a build-ready handoff. No code branch needed.)`
- `**Branch:** \`cost-tracking-wip\`` — backtick-wrapped values are tolerated by the parser (per P3 deferred work item)

### Location rules

- **Active handoffs** live in `docs/handoffs/` (or per-project equivalent)
- **SHIPPED/ABANDONED/SUPERSEDED handoffs** move to `docs/handoffs/archive/`
- Inside `open-work/<slug>/` projects (per the project CLAUDE.md open-work architecture), use `handoff-<phase>.md` naming with the phase suffix indicating which transition

### Three rot proxies

The handoff convention defines three programmatically-detectable rot signals. The `plan-archaeology` agent (built 2026-05-02) implements detection against these proxies:

- **Proxy 1 (R1):** `Status: ACTIVE` AND named branch no longer exists per `git show-ref --verify refs/heads/<name>`
- **Proxy 2 (R2):** `Status: ACTIVE` AND last-commit-touched-file-mtime > 3 weeks (use `git log -1 --format=%at`)
- **Proxy 3 (R3):** `Status: ACTIVE` AND related handoff has been archived (≥2-token topic-substring overlap heuristic for "related")

When any rot proxy fires on an ACTIVE handoff, surface for triage — likely the work shipped, was abandoned, or got superseded but the Status field wasn't updated.

---

## Dispatch-vehicle decision tree (which tool to dispatch with)

Advisory on **vehicle selection only** — the main instance owns the vehicle choice (Workflow vs native multi-Agent vs CLI-handoff vs scheduled) by task shape. The MANDATORY routing is NOT advisory: item 3's "fresh top-level CLI, NEVER an Agent-tool subagent" for recursive/hook/multi-hour dispatch is a hard rule (see the Handoff Dispatch Protocol above), and **all of your standing hard-bars apply unchanged** — those in the Handoff Dispatch Protocol above plus your global CLAUDE.md (never force-push to main, never `git add -A`, ask before pushing / installing / editing CLAUDE.md / creating repos). Pick the vehicle by the task's shape and state the choice in the emitted prompt so the executor uses it:

1. **Single bounded task, <1 hour, no recursion, no hook install** → one `Agent()` call (or run it in-thread).
2. **2–N independent sub-tasks, shared output shape, genuinely parallel** → instruct the agent to use the **Workflow tool** (`parallel()` / `pipeline()`) — it gives deterministic concurrency, schema-validated structured output with retry, concurrency caps, and resume/journaling. For the trivial 2–3-agent case, multiple `Agent()` calls in ONE message also works (native fan-out, no skill needed). State the explicit count + per-agent contract — see the **4.8 dispatch additions** (near the top) for the count-steering, since 4.8 under-spawns by default.
3. **Recursive subagent dispatch, hook installs, multi-hour autonomous runs, `${CLAUDE_PROJECT_DIR}` placeholders** → the **Handoff Dispatch Protocol** (fresh top-level CLI), NEVER an Agent-tool subagent. (This protocol already exists above — unchanged.)
4. **Time-deferred work (cron / future trigger)** → scheduled remote agent.

Why state the vehicle explicitly: 4.8 is conservative about spawning subagents and leans toward the main thread — it will NOT self-select a swarm. If the task fans out, name "use the Workflow tool" (or the explicit Agent count) in the emitted prompt. In ultracode mode Workflow fires automatically regardless; everywhere else it's instruction-following, so the instruction must be present.

**Native parallel dispatch.** When you dispatch N agents in parallel via a SINGLE Agent-tool message (one message, multiple Agent calls), each agent is a leaf, not a re-dispatcher — so the recursive-Task rule doesn't apply. The mechanics are native: a pre-flight convergence check (will the N outputs combine cleanly?), all agents dispatched in ONE message, output paths that don't collide, and a results-merge step after all complete. For anything beyond trivial fan-out, prefer the Workflow tool (item 2) — it does this deterministically with schema validation and resume.

---

## Last-verified stamp

When generating prompts that will live for hours/days, include a last-verified timestamp at the top:

```markdown
**Last verified:** 2026-MM-DD (paths/inputs match world state)
```

This lets future-self spot stale prompts before dispatching.
