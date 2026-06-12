<!--
last-rule-change: 2026-05-30
source-url: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md
source-fetched: 2026-05-31
source-hash: b246b476af64f5df2df248b627a9a9e51dea315e1d1110cf1971eadb5a43ee6e
distilled-by: a manual distillation of the public Anthropic prompting guide
directive-count: 88
bucket-count: 10
-->

# Opus 4.8 Prompting Best Practices — Canonical Knowledge Base

> A distilled reference of Anthropic's public Opus 4.x prompting best-practices, organized into
> directive buckets. Used by the /gauntlet conformance lens. Each directive carries a WHEN (when it
> applies) and a SOURCE (the section of the upstream guide it derives from). This is a frozen
> snapshot — re-fetch the upstream guide (see source-url above) to refresh it.

## agent-prompt-engineering-v2

### decrease-verbosity-snippet
Opus-4.8 may skip detailed summaries for efficiency; when an agent over-explains, state the verbosity target directly (report findings and decisions, skip narration of routine steps) rather than adding nags.

- **WHEN:** When an emitted agent prompt's output is over-verbose and you want to dial verbosity down; drop into Layer 7 as an optional snippet.
- **SOURCE:** §03-output-and-formatting — "May skip detailed summaries for efficiency unless prompted otherwise"

### positive-examples-over-negative
Frame the prompt's steering examples as the behavior you want rather than the behavior to avoid; a DON'T example is a last resort reserved for true hard prohibitions.

- **WHEN:** When writing example behaviors into an emitted prompt (Layer 7 DO/DON'T or the anti-patterns table) — prefer the positive form.
- **SOURCE:** §03-output-and-formatting — "Tell Claude what to do instead of what not to do"

### prompt-explicitly-for-tool-use
Opus-4.8 follows tool direction precisely but will suggest rather than act if the ask is soft; when an agent must edit/run/fetch, say so in the imperative as a DO item, never 'you could suggest changes.'

- **WHEN:** When the dispatched agent has tools available and is expected to take action (edit/run/fetch) — add an explicit imperative tool-use DO item in Layer 7.
- **SOURCE:** §04-tool-use — "benefit from explicit direction to use specific tools"

### describe-progress-updates-explicitly-if-miscalibrated
Opus-4.8 may skip verbal summaries after tool calls; if you want more visibility, describe the cadence as a drop-in snippet rather than bolting on a rigid 'summarize every N tool calls' scaffold.

- **WHEN:** When the default post-tool-call summary cadence is miscalibrated for the task and more visibility is wanted — describe, do not force (pairs with overtrigger spec's strip-forced-cadence rule).
- **SOURCE:** §03-output-and-formatting — "After completing a task that involves tool use, provide a quick summary of the work you've done."

### subagent-steer-snippet
When an agent over-spawns subagents, drop in explicit guidance about when subagents are and aren't warranted; APE points at the overtrigger spec's subagent guidance rather than duplicating the steering text (one body per rule).

- **WHEN:** When an emitted prompt's agent is seeing excessive subagent use and needs a count-steering snippet — reference the overtrigger-and-literalism bucket's subagent guidance.
- **SOURCE:** §06-agentic-systems — "If you're seeing excessive subagent use, add explicit guidance about when subagents are and aren't warranted"

### specify-task-intent-constraints-upfront
State the task, its intent, and its constraints up front in one well-formed prompt rather than dribbling clarifications across turns; a complete first prompt outperforms an incremental one.

- **WHEN:** When authoring any dispatch or handoff — front-load the whole spec (task + intent + constraints) in the first prompt.
- **SOURCE:** §08-migration-considerations — "Be specific about desired behavior"

### be-clear-and-direct
Claude responds well to clear, explicit instructions; treat the agent as a brilliant but new employee who lacks context on your norms and explain precisely what you want.

- **WHEN:** When filling every layer of an emitted prompt — the clarity bar applies throughout; checked by the colleague test in the Quality Checklist.
- **SOURCE:** §02-general-principles — "Claude responds well to clear, explicit instructions"

### explicitly-request-above-and-beyond
The agent will not infer ambition from a terse ask; if you want a thorough, fully-featured result, request it explicitly in the Mission ('go beyond the basics,' 'include as many relevant features as possible').

- **WHEN:** When thoroughness or feature-completeness matters for the dispatched task — add the explicit 'above and beyond' ask in Layer 3 (Mission).
- **SOURCE:** §02-general-principles — "If you want "above and beyond" behavior, explicitly request it"

### golden-rule-colleague-test
Before dispatch, read the whole prompt as a colleague with minimal context on the task; if a competent stranger would be confused, the agent will be too. This is the concrete bar for 'is this prompt clear and direct.'

- **WHEN:** When pre-flighting an emitted prompt (Quality Checklist item 9) — the iterate-first pass for prompts.
- **SOURCE:** §02-general-principles — "Show your prompt to a colleague with minimal context on the task"

### specify-output-format-and-constraints
Be specific about the desired output format and constraints in the emitted prompt's output specification (Layer 5); state the format you want positively rather than what to avoid.

- **WHEN:** When the dispatched task's output shape matters — specify the format and constraints explicitly in Layer 5.
- **SOURCE:** §02-general-principles — "Be specific about the desired output format and constraints."

### sequential-numbered-steps-when-order-matters
Provide instructions as sequential numbered steps when the order or completeness of steps matters; sequence-dependent work belongs in numbered Layer 4 items, one-shot output shape belongs in Layer 5.

- **WHEN:** When the dispatched task has order- or completeness-dependent steps — express Layer 4 as a numbered list, not bullets.
- **SOURCE:** §02-general-principles — "Provide instructions as sequential steps using numbered lists"

### add-context-and-motivation-behind-instructions
Providing the motivation behind an instruction lets the agent generalize correctly to cases the instruction didn't enumerate; give each emitted guardrail a one-clause WHY.

- **WHEN:** When emitting any guardrail or non-obvious instruction in a dispatched prompt — attach a one-clause rationale.
- **SOURCE:** §02-general-principles — "Providing context or motivation behind your instructions"

### examples-most-reliable-for-format-tone-structure
Examples are one of the most reliable ways to steer output format, tone, and structure — often more reliable than describing the format in prose; add them when the output shape is hard to specify abstractly.

- **WHEN:** When the emitted prompt's output shape (a voice, a finding format, a non-obvious template) is hard to specify in prose — add few-shot examples in the optional Layer 5b.
- **SOURCE:** §02-general-principles — "Examples are one of the most reliable ways to steer Claude's output format, tone, and structure"

### examples-relevant-mirror-use-case
Each example in an emitted prompt should mirror the actual use case closely, not be a toy; relevance is one of the two disciplines (with diversity) governing few-shot quality.

- **WHEN:** When adding few-shot examples to an emitted prompt (Layer 5b) — make each example mirror the real use case.
- **SOURCE:** §02-general-principles — "Mirror your actual use case closely."

### examples-diverse-cover-edge-cases
Examples should be diverse enough that the agent doesn't latch onto an unintended pattern; cover at least one edge case, not just the happy path.

- **WHEN:** When adding few-shot examples to an emitted prompt (Layer 5b) — vary them and include an edge case.
- **SOURCE:** §02-general-principles — "Cover edge cases and vary enough that Claude doesn't pick up unintended patterns."

### include-3-to-5-examples
Include 3-5 examples for best results; one example teaches a pattern, 3-5 teach the boundaries of the pattern. You can also ask a fresh pass to evaluate your examples for relevance and diversity.

- **WHEN:** When adding few-shot examples to an emitted prompt (Layer 5b) — target 3-5 examples.
- **SOURCE:** §02-general-principles — "Include 3–5 examples for best results."

### give-claude-a-role-in-system-prompt
Setting a role in the system prompt focuses the agent's behavior and tone for the task; even a single sentence makes a difference. This is the cheapest steering lever in the prompt — never skip the Layer 1 role line.

- **WHEN:** When writing Layer 1 (Identity) of every emitted prompt — always include a task-specific role line.
- **SOURCE:** §02-general-principles — "Setting a role in the system prompt focuses Claude's behavior and tone"

### positive-instructions-over-negative
Express each guardrail as the behavior you want whenever possible; move a prohibition to DON'T only when it's a genuine hard line (safety, the anti-hallucination guard, an irreversible-action boundary). DO carries the weight; DON'T is the exception.

- **WHEN:** When filling Layer 7 (Behavioral Guardrails) of an emitted prompt — frame DO-first, reserve DON'T for hard prohibitions.
- **SOURCE:** §03-output-and-formatting — "Tell Claude what to do instead of what not to do"

### match-prompt-style-to-desired-output
The formatting style used in the prompt leaks into the agent's response style; if you want flowing prose back write the prompt in prose, if you want terse structured findings write the prompt terse. Removing markdown from the prompt can reduce markdown in the output.

- **WHEN:** When the emitted prompt's output format matters and steerability is an issue — match the prompt's own style to the desired output style.
- **SOURCE:** §03-output-and-formatting — "Match your prompt style to the desired output"

### explicitly-specify-markdown-preferences
For control over markdown and formatting usage, provide explicit guidance in the emitted prompt; the agent's default markdown density may not match what you want, so state the markdown preference explicitly (Layer 5 element).

- **WHEN:** When the dispatched task's output is markdown-sensitive (reports, prose deliverables) — add an explicit markdown-preferences instruction in Layer 5.
- **SOURCE:** §03-output-and-formatting — "For more control over markdown and formatting usage, provide explicit guidance"

### prefer-general-instructions-over-prescriptive-steps
A prompt like 'think thoroughly' often produces better reasoning than a hand-written step-by-step plan; Layer 4 enumerates DELIVERABLES and milestones, never the internal reasoning sequence. On 4.8-class models, scripting HOW the agent thinks caps it below its own planning.

- **WHEN:** When writing Layer 4 (the checklist) — enumerate the deliverable set, not the reasoning chain; state the goal plus success criterion and let the agent reason. THE key prescriptive-steps reconciliation edit.
- **SOURCE:** §05-thinking-and-reasoning — "Prefer general instructions over prescriptive steps."

### multishot-thinking-tags
When a few-shot example's value is the reasoning pattern (not just the output shape), wrap the worked-through reasoning in <thinking> tags inside the example so the agent learns how to get there; the model generalizes that style to its own thinking blocks.

- **WHEN:** When emitting few-shot examples (Layer 5b) whose value is the reasoning pattern — wrap the reasoning in <thinking> tags inside the example. Tag mechanics defer to xml-harness-wide.
- **SOURCE:** §05-thinking-and-reasoning — "Use `<thinking>` tags inside your few-shot examples to show Claude the reasoning pattern"

### manual-CoT-fallback-when-thinking-off
When the target agent runs with adaptive/extended thinking disabled, give it an explicit two-part shape — a <thinking> block to reason in, then an <answer> block for the final output — to recover chain-of-thought benefit without the thinking budget. Omit when thinking is ON.

- **WHEN:** When the dispatched agent runs with thinking OFF (per effort-thinking-config) — scaffold the reasoning manually with <thinking>/<answer> tags.
- **SOURCE:** §05-thinking-and-reasoning — "Manual CoT as a fallback.** When thinking is off"

### ask-claude-to-self-check
Bake an explicit final-verification instruction into the emitted prompt's closer — verify the output against the Mission's acceptance criterion / Layer 5 schema / Layer 7 stop conditions before returning, and fix any failing check. This encodes loop-until-verified and iterate-with-yourself-first.

- **WHEN:** When the dispatched task has a checkable success criterion (Layer 3 or Layer 5 gives something concrete) — append a self-check instruction to the closer.
- **SOURCE:** §05-thinking-and-reasoning — "Before you finish, verify your answer against [test criteria]."

### think-word-sensitivity-opus-4.5
When extended thinking is disabled, the literal word 'think' can mis-trigger thinking behavior on 4.5/4.8-class models; the skill emits the prompts so it owns the lint — replace bare 'think'/'think about' with 'consider,' 'evaluate,' or 'reason through.'

- **WHEN:** When generating a prompt for an agent that runs with thinking OFF — scan and replace bare 'think' with consider/evaluate/reason through (Quality Checklist item 12). No change needed when thinking is ON.
- **SOURCE:** §05-thinking-and-reasoning — "Claude Opus 4.5 is particularly sensitive to the word "think" and its variants"

### latex-output-plain-text-override
Opus-4.8 defaults to LaTeX for math/technical content; when the deliverable is prose (reports, handoffs, findings), add an explicit plain-text/no-LaTeX instruction to the emitted prompt. Drop-in sibling of the markdown-preferences snippet.

- **WHEN:** When the dispatched task's deliverable is prose rather than a math/technical doc — add a plain-text, no-LaTeX instruction in Layer 5.
- **SOURCE:** §03-output-and-formatting — "If you prefer plain text, add the following instructions to your prompt"

### migrating-away-from-prefilled-responses
Prefilling the last assistant turn is removed in 4.6+ and returns a 400; any emitted prompt or dispatch script that relied on prefill must migrate by baking the intended steering into the prompt body via five replacements (structured outputs, no-preamble instruction, refusal-handling-via-prompt, continuation handling, role/context hydration).

- **WHEN:** When generating any prompt or dispatch script that previously relied on assistant-turn prefill — do NOT instruct the operator to prefill; use the five in-prompt replacements instead.
- **SOURCE:** §03-output-and-formatting — "prefilled responses on the last assistant turn are no longer supported"
- **SUB-FACETS:**
  - `use-structured-outputs` — If prefill forced JSON/format, specify the output schema in Layer 5 and use the platform's structured-output mechanism rather than seeding the opening token.
  - `eliminate-preambles` — Where prefill skipped 'Sure, here's...', add an explicit instruction: 'Respond directly without preamble.' Cross-refs the claude-md no-preamble norm.
  - `avoiding-bad-refusals` — Where prefill forced past an over-cautious refusal, state the legitimate purpose and constraints in Layer 1/Layer 3 so the model has context to proceed — do not engineer around the safety surface.
  - `continuations` — For long outputs that used prefill to continue, instruct the agent to produce the full deliverable in one pass or checkpoint to a file, rather than seeding a continuation token.
  - `context-hydration-and-role-consistency` — Where prefill anchored a persona/role, move that into the Layer 1 role line and Layer 0 context — the role line is the supported steering lever now, not assistant-turn prefill.

## effort-thinking-config

### migration-api-params-4-7-to-4-8
Migrating from Opus 4.7 to 4.8 changes API-level defaults: the effort default shifts, the context-window default becomes 1M (200k on Microsoft Foundry), and mid-conversation system messages plus refusal stop details change. Treat these as migration facts to verify, not preferences.

- **WHEN:** When migrating any harness artifact, settings.json, or emitted API call from Opus 4.7 to 4.8 — verify effort default, context-window default, and system-message handling before assuming prior config carries over.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "effort default, 1M context window default (200k on Microsoft Foundry), mid-conversation system messages"

### effort-xhigh-for-coding-agentic
Start at the xhigh effort level for coding and agentic use cases; use a minimum of high effort for most intelligence-sensitive work. This is the default top-of-ladder choice, not a cost ceiling.

- **WHEN:** When setting the effort level for any coding or agentic agent/dispatch (the global settings.json default, autonomous builders) — default to xhigh, never below high for intelligence-sensitive work.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Start with the `xhigh` effort level for coding and agentic use cases"

### effort-ladder-semantics
The effort ladder has five rungs with distinct semantics: max (intelligence-demanding, can over-think, test don't default), xhigh (best for most coding/agentic), high (balances tokens vs intelligence, floor for intelligence-sensitive), medium (cost-sensitive, trades intelligence), low (short/scoped/latency-sensitive, not intelligence-sensitive).

- **WHEN:** When picking an effort level per agent or per dispatch and needing the canonical meaning of each rung — consult this ladder rather than restating it in a sibling spec.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Extra high effort is the best setting for most coding and agentic use cases"

### effort-respected-strictly-low-end
Opus 4.8 respects effort strictly, especially at the low end: at low and medium it scopes its work to exactly what was asked rather than going above and beyond. The old 'helpful overshoot' is gone, so any agent expected to be thorough must not sit at low/medium.

- **WHEN:** When deciding whether to lower a reviewer, researcher, or other thoroughness-dependent agent to medium/low for cost — do NOT, because strict low-end scoping silently shrinks its coverage.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "the model scopes its work to what was asked rather than going above and beyond"

### raise-effort-not-prompt-around-shallow
If you observe shallow reasoning on complex problems, raise effort to high or xhigh rather than prompting around it. Effort is the depth lever; bolting 'be thorough / think carefully' prose onto a prompt is the wrong first move.

- **WHEN:** When an agent reasons shallowly on a complex task — reach for the effort knob first, before adding prose scaffolding to the prompt.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "raise effort to `high` or `xhigh` rather than prompting around it"

### low-effort-targeted-thinking-snippet
When you must keep effort at low for latency but the task needs reasoning, add targeted guidance: 'This task involves multi-step reasoning. Think carefully through the problem before responding.' (Per the 4.5/4.8 word-sensitivity note, consider swapping 'Think' to 'Reason' when thinking is off — flag the micro-deviation rather than silently changing the verbatim snippet.)

- **WHEN:** When an agent must stay at low effort for latency reasons yet the task genuinely requires multi-step reasoning — drop in the targeted steer-up snippet.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "This task involves multi-step reasoning. Think carefully through the problem before responding."

### effort-experiment-actively-on-upgrade
Effort is likely more important for 4.8 than any prior Opus, so experiment with it actively when you upgrade — make an explicit pass over every agent's effort field rather than leaving it implicit/inherited.

- **WHEN:** When upgrading the harness to a new Opus model — run an explicit per-agent effort-field audit over ~/.claude/agents/*.md and settings.json rather than trusting inherited defaults.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "so experiment with it actively when you upgrade"

### thinking-off-by-default-adaptive
On Opus 4.8, thinking is off unless you explicitly set thinking: {type: "adaptive"}. This is a migration fact, not a preference — any workload relying on thinking must set it explicitly.

- **WHEN:** When configuring an agent/dispatch that depends on extended/adaptive thinking — do not assume thinking is on; set thinking: {type: "adaptive"} explicitly (and confirm CC surfaces this per-agent before relying on it).
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "thinking is off unless you explicitly set `thinking: {type: "adaptive"}`"

### steer-down-overthinking-snippet
When an agent over-thinks (often triggered by large or complex system prompts), drop in the steer-down snippet: 'Thinking adds latency and should only be used when it will meaningfully improve answer quality — typically for problems that require multi-step reasoning. When in doubt, respond directly.'

- **WHEN:** When an agent over-thinks / inflates thinking tokens — especially under a large system prompt like your CLAUDE.md — drop the steer-down snippet into the prompt (or lower effort).
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Thinking adds latency and should only be used when it will meaningfully improve answer quality"

### under-thinking-at-medium-raise-effort-first
If you run hard workloads at medium and see under-thinking, the first lever is to raise effort; only if you need finer control should you prompt for it directly. This inverts the instinct to bolt reasoning prose onto the prompt.

- **WHEN:** When an agent under-thinks at medium effort on a hard task — raise effort first; resort to direct prompt instructions only when finer control is needed after that.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "the first lever is to raise effort. If you need finer control, prompt for it directly."

### large-output-budget-at-high-effort
When running 4.8 at max or xhigh effort, set a large max output token budget so the model has room to think and act across its subagents and tool calls — start at 64k tokens and tune from there.

- **WHEN:** When configuring a max/xhigh-effort agentic or multi-subagent workload — set a large max output token budget (start 64k) IF the platform exposes that field; verify CC's per-agent budget handling before writing a budget field.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "set a large max output token budget so the model has room to think and act"

### overthinking-commit-to-approach
When an agent thrashes between approaches mid-task, drop in the commit-to-approach snippet: 'choose an approach and commit to it. Avoid revisiting decisions unless you encounter new information that directly contradicts your reasoning... pick one and see it through.' This targets decision-thrashing, distinct from the latency-targeting steer-down snippet.

- **WHEN:** When an agent re-opens settled approach choices mid-task (decision-thrash, not latency bloat) — reach for effort first, then use this commit-to-approach snippet when lowering effort over-corrects.
- **SOURCE:** §05-thinking-and-reasoning — "choose an approach and commit to it. Avoid revisiting decisions unless you encounter new information"

### budget_tokens-deprecated-prefer-effort-or-maxtokens
A budget_tokens cap on extended thinking is still functional on Opus 4.6/4.8 and Sonnet 4.6 but is deprecated and will be removed in a future model release. Prefer lowering the effort setting or using max_tokens as a hard limit with adaptive thinking; do not introduce a budget_tokens field into settings.json, agent frontmatter, or emitted API calls.

- **WHEN:** When any spec, agent, or dispatch template emits raw thinking/API params — lint out budget_tokens and use effort (or max_tokens) instead; if you see budget_tokens in an old artifact, replace it.
- **SOURCE:** §05-thinking-and-reasoning — "is still functional on Opus 4.6 and Sonnet 4.6 but is deprecated"

### sonnet-4.5-to-4.6-block
Sonnet 4.6 defaults to effort high (Sonnet 4.5 had no effort parameter); the doc recommends medium for most apps and low for high-volume/latency-sensitive work, but reviewers are the EXCEPTION and stay at high (strict low-end scoping would shrink coverage). For the hardest, longest-horizon problems, route to Opus 4.8 instead. Set a large max output budget (64k) at medium/high.

- **WHEN:** When reviewing the four model:sonnet reviewer agents' frontmatter on the 4.5-to-4.6 migration — confirm them at effort: high (not medium/low), and surface the design-reviewer-to-Opus routing question to the user rather than auto-flipping.
- **SOURCE:** §08-migration-considerations — "Claude Sonnet 4.6 defaults to an effort level of `high`"

## xml-harness-wide

### xml-tagged-blocks-pattern
Wrap each distinct type of content (instructions, context, input, examples) in its own XML tag so Claude parses a complex prompt without conflating the pieces. This is the corroborating instance of the harness-wide XML-tagging pattern — it governs the consumption side of any prompt a model reads, not just the skill that authors prompts.

- **WHEN:** When a prompt mixes 2+ content types (instructions + context + input + example output) OR ships 20k+ inline tokens — applies to every mixed-content prompt the harness emits (dispatch templates, agent system prompts, CLAUDE.md embedded templates, ad-hoc Workflow()/Agent() dispatches), not only agent-prompt-engineering output.
- **SOURCE:** §02-general-principles — "Wrapping each type of content in its own tag"

### examples-structured-wrap-in-example-tags
Wrap a single example in `<example>` tags and multiple examples in `<examples>` tags so Claude can distinguish demonstration content from the surrounding instructions. A worked example re-inlined into a generated prompt should use this tagged form.

- **WHEN:** When a prompt or skill embeds one or more few-shot examples / worked examples — wrap them in <example>/<examples> tags so the model never reads the demonstration as an instruction to follow literally.
- **SOURCE:** §02-general-principles — "Wrap examples in `<example>` tags (multiple examples in `<examples>` tags) so Claude can distinguish them from instructions."

### structure-prompts-with-xml-tags
Use XML tags to delimit a complex prompt's parts, because they let Claude parse the prompt unambiguously when it mixes instructions, context, examples, and variable inputs. THE headline gap: this technique is harness-wide, not agent-prompt-engineering-only — any prompt a model consumes benefits from explicit delimiters regardless of who authored it.

- **WHEN:** When authoring or emitting any harness prompt that mixes instructions + context + input + examples — dispatch templates, the 5 agent system prompts, CLAUDE.md's reusable template blocks, and the main instance's inline dispatch prompts all qualify; skip XML for a one-line role + one-line ask.
- **SOURCE:** §02-general-principles — "XML tags help Claude parse complex prompts unambiguously"

### xml-consistent-descriptive-tag-names
Use one consistent, descriptive XML tag vocabulary across every prompt rather than ad-hoc per-prompt names. In the harness this means a canonical schema whose tag names mirror the 7-layer formula (`<mission>`, `<files_to_read>`, `<output_spec>`, `<guardrails>`, etc.) so the model never has to relearn the schema between dispatches.

- **WHEN:** Whenever any harness artifact adds XML tags to a prompt — reuse the canonical harness tag vocabulary (tag names matching the 7-layer names) so APE, dispatch templates, agent defs, and the the workflow rule all share one schema with no drift.
- **SOURCE:** §02-general-principles — "Use consistent, descriptive tag names across your prompts."

### xml-nest-tags-for-hierarchy
Nest XML tags when content has a natural hierarchy — e.g. documents inside `<documents>`, each inside `<document index="n">`. Use nesting so structured multi-part content (a set of source docs, a layered spec) carries its hierarchy explicitly rather than flattened.

- **WHEN:** When a prompt feeds content that has natural hierarchy — most commonly multiple source documents fed inline to a dispatch — nest them as <documents> -> <document index="n"> rather than a flat block.
- **SOURCE:** §02-general-principles — "Nest tags when content has a natural hierarchy"

### long-context-put-longform-data-at-top
Place long documents and inputs near the top of the prompt, above the query, instructions, and examples — queries-at-the-end can lift response quality up to 30% on complex multi-document inputs. In dispatches that feed multiple files inline, put the longform data first and the mission/checklist below it.

- **WHEN:** When a dispatch or prompt feeds longform / multi-document data inline (20k+ tokens, or any multi-file swarm such as gauntlet spec->reviewers) — put that data at the TOP and the query/instructions at the bottom.
- **SOURCE:** §02-general-principles — "Place your long documents and inputs near the top of your prompt, above your query, instructions, and examples."

### long-context-structure-docs-with-xml-metadata
When feeding multiple documents, wrap each in `<document>` tags with `<document_content>` and `<source>` (and other metadata) subtags so each doc's content and provenance are unambiguous. This is the canonical multi-doc structure for any inline-file dispatch.

- **WHEN:** When a dispatch feeds 2+ source documents inline — wrap each in <document index="n"> with <source> + <document_content> subtags (gauntlet's spec-to-3-reviewers, any inline-file swarm).
- **SOURCE:** §02-general-principles — "wrap each document in `<document>` tags with `<document_content>` and `<source>`"

### xml-format-indicators-for-output-shape
Steer output formatting by naming an XML tag the response must use — e.g. instruct the model to write prose sections inside a `<smoothly_flowing_prose_paragraphs>` tag. In the harness, wrap the required return shape in a named output tag (`<output_spec>` / `<findings_format>`) rather than describing it in prose; this hardens the literal-output-block convergence gauntlet/rev already enforce.

- **WHEN:** When a prompt specifies a required output shape — wrap that return shape in a named output tag instead of prose, especially in gauntlet/rev dispatches whose literal-block convergence the named tag strengthens.
- **SOURCE:** §03-output-and-formatting — "Write the prose sections of your response in"

## overtrigger-and-literalism

### verbosity-calibrated-not-fixed
Claude 4.8 calibrates output length to perceived task complexity instead of a fixed verbosity, so prefer specifying verbosity PER output type rather than a global 'always concise' / 'always thorough'. In emitted prompts, describe the wanted shape per deliverable (e.g. 'one-line verdict + ranked punch list') instead of over-constraining length globally.

- **WHEN:** When authoring or tuning any length-dependent artifact or dispatch prompt — specifying how long/short an output should be (APE Layer 5, dispatch output specs, review/skill generators); fires whenever you reach for a blanket 'be concise' or 'be thorough' length instruction.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "calibrates response length to how complex it judges the task to be, rather than defaulting to a fixed verbosity"

### tool-use-favors-reasoning
Claude 4.8 tends to favor reasoning over tool calls and at low effort may shortcut by reasoning about a tool's likely output instead of actually calling it; raise effort (high/xhigh) and/or explicitly instruct 'call the tool, do not reason about what it would return' when reliable tool use matters. This protects the Verify State Before Writing hard-bar — a low-effort agent that reasons about what a Read would return instead of calling it produces exactly the silent-staleness failure the hard-bar exists to prevent.

- **WHEN:** When a dispatched agent's job depends on reliable tool calls — verification, audits, state checks, any verify-before-write work — and when authoring the effort/tool-triggering language for that dispatch. PER-DISPATCH effort-raising, not a blind global settings.json effort bump (that defers to the effort-thinking-config spec).
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "has a tendency to favor reasoning over tool calls"

### remove-forced-progress-update-scaffolding
Forced interim-status cadence ('summarize progress after every N tool calls') is now counterproductive — 4.8 maintains coherent, higher-quality user-facing updates over long runs natively, so strip carried-over forced-cadence scaffolding from emitted prompts (genuine human-verified phase gates are control points, NOT cadence — keep those). The live instance of this anti-pattern is the blanket closer 'Be thorough. Take as long as needed.' stamped on every generated prompt; the fix is closer-proportionality — keep the grounding half always, gate the thoroughness half to genuinely hard/multi-step/multi-hour tasks.

- **WHEN:** When generating or editing an agent/dispatch prompt — specifically the closer and any progress-update language. Fires when you would append a forced 'report after each step' cadence, or stamp a blanket 'be thorough / take as long as you need' onto a scoped or mechanical task.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "If you've added scaffolding to force interim status messages"

### literalism-state-scope-explicitly
Claude 4.8 follows instructions to their literal stated scope — it does not silently generalize an instruction from one item to another or infer requests you didn't make. State the scope explicitly in every CLAUDE.md rule, guardrail, and dispatch: write 'always when editing files', not bare 'always'; write 'apply to every section, not just the first' when you mean broad application.

- **WHEN:** When authoring any instruction, guardrail, or CLAUDE.md rule whose intended scope is broader than the literal words — every dispatch guardrail (APE Layer 7), every 'always X' rule. Fires whenever you rely on the model to infer 'obviously this also applies to...' instead of writing the scope out.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "If you need Claude to apply an instruction broadly, state the scope explicitly"

### literalism-upside-pipelines
The upside of 4.8's literalism is precision and less thrash: structured, explicitly-numbered prompts and deterministic pipelines get MORE reliable, not less — 4.8 executes a numbered sequence faithfully in order without skipping, reordering, or injecting steps. Lean INTO explicit structure: put real ordering IN the numbers (don't rely on prose to imply sequence); this very audit is the kind of carefully-tuned structured pipeline that benefits.

- **WHEN:** When designing a structured/deterministic pipeline, numbered checklist, or extraction prompt (APE Layer 4, dispatch checklists, skill generators, hooks). Fires whenever a task's reliability depends on steps executing in a fixed order — encode the order in numbers rather than prose.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "The upside of this literalism is precision and less thrash"

### subagents-fewer-by-default-steer-up
Claude 4.8 spawns fewer subagents by default and leans toward doing work in the main thread, but this is steerable through prompting — absent an explicit steer it will NOT self-select a swarm (you silently get fewer agents, often one in-thread). When parallel work is wanted, state the explicit COUNT and per-agent contract ('spawn N subagents in parallel, each does X, all return shape Y'); parallel-dispatch skills (e.g. gauntlet) need this pinned as a spawn instruction, not described as prose.

- **WHEN:** When authoring a dispatch that needs parallel subagents — gauntlet / any ad-hoc Agent()/Workflow() prompt the main instance writes. Fires whenever you want N concurrent agents and would otherwise leave the count implicit or assume the model self-selects the swarm.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "tends to spawn fewer subagents by default. However, this behavior is steerable through prompting"

### subagent-orchestration-native-watch-for-overuse-when-warranted
Subagent orchestration is a NATIVE strength of the latest models, but they have a strong predilection for subagents and may over-spawn where a simpler direct approach (e.g. a single grep) would suffice — so gate spawning on warrant: use subagents for genuinely parallel / isolated-context / independent-workstream tasks, and work directly for simple, sequential, single-file, or shared-context work. This is the OVER-spawn counterweight to the 4.8 fewer-by-default (UNDER-spawn) directive: the lever is bidirectional — steer the count UP when parallel work is real, but do NOT manufacture a swarm where one in-thread pass is correct. The over-spawn clause is ADDED alongside the steer-up language, never as a replacement (deleting steer-up reintroduces the 4.8 under-spawn bug). tune-anti-laziness (§08 item 6) also lands here as reinforcement: the blanket thorough closer is carried-over anti-laziness boilerplate to dial back, satisfied by the closer-proportionality fix — no separate edit.

- **WHEN:** When the steer-UP subagent-count language fires (the places it lives, e.g. an agent-prompt-engineering dispatch subsection and CLAUDE.md dispatch rules) and you risk a literal reader over-correcting into reflexive 'always spawn N' swarming. Fires on any decision of whether to delegate to subagents vs work in-thread.
- **SOURCE:** §06-agentic-systems — "has a strong predilection for subagents and may spawn them in situations where a simpler, direct approach would suffice"

## claude-md-4-8-alignment

### existing-47-prompts-port-cleanly
Existing Opus 4.7-era prompts port cleanly to 4.8 and perform well out of the box, so the right move when upgrading is surgical tuning of the patterns that need it, not a wholesale rewrite. A sibling spec that proposes rewriting an existing prompt artifact is a red flag to surface, because the doc says ports are clean (aligns with the surgical-changes principle).

- **WHEN:** When auditing or migrating any existing prompt-bearing artifact (CLAUDE.md, agent defs, skills, dispatch prompts) to Opus 4.8 — hold every change to the 'surgical tuning, not rewrite' bar and flag any proposed rewrite.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "It performs well out of the box on existing Claude Opus 4.7 prompts."

### large-prompts-trigger-overthinking
On Opus 4.8 a large or complex system prompt can make the model think more often than wanted, carrying a measurable over-thinking + latency cost that is re-incurred every turn. Trimming a very large CLAUDE.md therefore earns its keep as a 4.8 performance lever, not just hygiene — but only confirmed-redundant or low-value prose is fair game; hard-bars, Security rules, and earned behavioral rules are never trimmed to save tokens.

- **WHEN:** When maintaining or trimming a large system prompt / CLAUDE.md, or when authoring a dispatched prompt big enough to add reasoning + latency cost — treat size as a 4.8 performance variable and steer thinking deliberately.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "which can happen with large or complex system prompts, add guidance to steer it"

### reeval-style-prompts-against-new-baseline
Prose and voice style shifts across model versions, so any prompt that relies on a specific voice should be re-evaluated against the new 4.8 baseline rather than assumed still-needed. The re-eval finding is recorded and the keep-or-trim decision made deliberately — never auto-removed.

- **WHEN:** When reviewing voice / tone / style prompting in any artifact during a model-version upgrade — re-test it against 4.8's native baseline before keeping or trimming it.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "If your product relies on a specific voice, re-evaluate style prompts against the new baseline."

### baseline-matches-anti-filler
4.8's native conversational style is already direct and opinionated with minimal validation-forward phrasing and sparing emoji — which largely matches a coworker-register, no-performative-filler preference. Some of that anti-sycophancy prompting is now belt-and-suspenders, but it is kept deliberately because a specific banned-phrase list is sharper than the native default and the baseline can drift; record the overlap as an annotation, do not delete the rule.

- **WHEN:** When auditing anti-filler / anti-sycophancy / coworker-register prompting for over-correction against 4.8's native style — annotate the overlap and the keep-decision; never auto-remove a hard-bar rule.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "a direct, opinionated style with minimal validation-forward phrasing and sparing emoji use"

### measure-prompting-changes-generally
Treat every prompting change as a hypothesis: note the behavior you expect it to change, then measure the effect on performance across the next few sessions rather than assuming the edit landed. This is the measurement discipline that gates trims and voice edits in this bucket.

- **WHEN:** When making any CLAUDE.md edit, prompt change, or trim — state the expected behavioral effect up front and watch subsequent sessions to confirm it before declaring the change good.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "As always, measure the effect of any prompting changes on performance."

### claude4-uses-less-markdown-by-default-awareness
Claude 4.x / 4.8 defaults to less markdown and more prose than prior models, so explicit formatting preferences (tables, bullets, emoji scan-markers) now do real work steering output shape rather than restating a default. Output-formatting rules must stay explicit and should not be trimmed as 'redundant' during a size-reduction pass — and removing markdown from a prompt reduces markdown in the output.

- **WHEN:** When trimming or annotating output-formatting rules, or authoring a prompt whose markdown level matters — keep formatting prefs explicit because they fight the prose default, and remember the prompt's own markdown level influences the output's.
- **SOURCE:** §03-output-and-formatting — "removing markdown from your prompt can reduce the volume of markdown in the output."

### migration-considerations-1-6
The model-migration checklist for moving to Claude 4.6+/4.8 from earlier generations: six items that mostly cross-reference directives homed in other buckets. This umbrella anchors them as a single migration checklist in claude-md-4-8-alignment; the subs are pointers (no net-new atomic ids), each routing to its primary home (update-thinking-config -> effort-thinking-config; migrate-prefill -> APE-v2; tune-anti-laziness -> overtrigger).

- **WHEN:** When porting any prompt-bearing artifact, settings.json, or agent definition across a model-version boundary — walk these six migration items and route each to its homing bucket.
- **SOURCE:** §08-migration-considerations — "When migrating to Claude 4.6 models from earlier generations:"
- **SUB-FACETS:**
  - `update-thinking-config` — Migrate manual thinking/budget_tokens to adaptive thinking + the effort parameter (cross-ref: effort-thinking-config).
  - `migrate-prefill` — Prefilled responses on the last assistant turn are no longer supported on 4.6+; migrate to structured outputs / direct instructions / XML tags (cross-ref: APE-v2).
  - `tune-anti-laziness` — Dial back anti-laziness / be-more-thorough / use-tools-aggressively prompting — 4.6+ models are more proactive and may overtrigger on it (cross-ref: overtrigger; reinforcement, not a separate id).
  - `be-specific` — Be specific about desired behavior — describe exactly what you want to see in the output.
  - `frame-with-modifiers` — Frame instructions with quality/detail modifiers (e.g. 'go beyond the basics to create a fully-featured implementation') to shape output.
  - `request-features-explicitly` — Request specific features explicitly — animations and interactive elements should be asked for when desired.

## review-recall-fix

### review-recall-harness-effect-not-regression
Opus 4.8 finds bugs better (higher recall AND precision in evals), but a review harness tuned for an older model can show LOWER recall — the model investigates just as thoroughly, finds the bug, then declines to report it because the prompt told it to ("only high-severity," "be conservative," "don't nitpick"). Treat falling recall after upgrade as a prompt-shape effect, not a capability regression: fix the prompt, don't conclude the model got worse.

- **WHEN:** When recall drops on an existing review/finding harness after moving to Opus 4.8 — before concluding the model regressed, audit the review prompt for self-censoring instructions (conservative / don't-nitpick / only-high-severity).
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "This is likely a harness effect, not a capability regression."

### coverage-prompt-for-finding-stage
Brief the finding stage of any review for COVERAGE, not curation: tell the reviewer to report every issue it finds — including low-confidence and low-severity ones — and to attach a confidence level and estimated severity to each so a downstream step can rank. The finder's job is coverage; a separate stage owns the keep/drop decision.

- **WHEN:** When authoring the dispatch prompt for the finding/reviewer stage of any review machinery (/rev persona dispatch, /gauntlet's 3 reviewers, ce-* personas) — instruct coverage-first reporting with per-finding confidence + severity tags.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "its job at the finding stage is coverage rather than filtering"

### split-find-from-filter-stages
Separate finding from filtering: do NOT let one prompt both find issues and decide which are worth reporting — the model collapses the two and silently drops findings below an implied bar. Move confidence/importance filtering out of the finding step into a distinct verification, dedup, or ranking stage, so the raw findings are preserved and the keep/drop decision is visible.

- **WHEN:** When a single review prompt is doing both finding AND keep/drop in one pass — split it into a coverage-first finder stage and a separate visible synthesis/ranking stage (the /rev Step 3 synthesis + 'Set aside' tail pattern).
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Do not filter for importance or confidence at this stage - a separate verification step will do that."

### single-pass-self-filter-be-concrete
When a stage genuinely must self-filter in one pass (no room for a separate synthesis call), replace qualitative bars ("important," "conservative," "don't nitpick") with a concrete behavioral bar: flag anything that could cause incorrect behavior, a test failure, or a misleading result; only omit pure style/naming nits. A concrete scope stops 4.8 from over-pruning against an implied one.

- **WHEN:** When a review gate can't fan out to a separate filter stage and must decide what to flag in a single pass (e.g. a pre-commit commit gate) — give it the concrete three-category bar instead of a qualitative 'is this important' self-filter.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "If you do want the model to self-filter in a single pass, be concrete about where the bar is"

### iterate-prompts-against-evals
Behavioral prompt changes have no compiler to catch a regression, so treat each 4.8 prompt edit as a falsifiable hypothesis: iterate against a small eval / test-case subset and measure recall (or F1) before and after to validate the change actually improved what it claims to.

- **WHEN:** When shipping a behavioral prompt change with no automated regression check (review-machinery edits, dispatch-template rewrites, autonomous-build diagnosis rules) — pair it with a tiny eval set and a before/after recall/F1 measurement.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Iterate on prompts against a subset of your evals or test cases to validate recall or F1 score gains."

### long-context-ground-responses-in-quotes
For long-document tasks, ask the model to first quote the relevant parts of the document into <quotes> tags, THEN derive its answer from those quotes. This cuts through document noise and, in review, tethers each finding to verbatim evidence — which both fights recall loss (a finding anchored to a quote is harder to silently drop) and kills the fabricated-quote failure mode (the quote must come from the artifact under review).

- **WHEN:** When dispatching a task over a long document or artifact (any reviewer reading a spec/diff, a long-context handoff, a research-over-corpus prompt) — instruct verbatim <quote>/<quotes> extraction before the model states findings or answers.
- **SOURCE:** §02-general-principles — "ask Claude to quote relevant parts of the documents first before carrying out its task"

## skill generatorserators-4-8

### design-house-style-default
Claude 4.8 applies a distinctive, persistent built-in house style by default (warm cream backgrounds, serif display type, terracotta/amber accent) and will impose it uninstructed; when output belongs to an established brand, name the brand tokens explicitly (palette as exact hex, type scale, spacing) rather than assuming the model infers them from context.

- **WHEN:** when generating any design or frontend output (decks, PDFs, HTML/CSS components, one-pagers, image-gen prompts) for a brand with an established visual system — the model reaches for its house style unless the brand tokens are stated in the generating prompt
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "has strong design instincts, with a consistent default house style"

### design-specify-concrete-alternative
Negative instructions ("don't use cream," "avoid generic styling") are weak on 4.8 and tend to shift the model to a different fixed palette rather than producing variety; when steering away from a default, name the exact concrete value to use instead (a specific hex, a named typeface) — explicit specs are followed precisely.

- **WHEN:** when steering a design or frontend generation away from a model default — rewrite any prohibition into a concrete positive target (exact hex, named font) before sending the prompt
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Specify a concrete alternative.** The model follows explicit specs precisely"

### design-propose-options-first
For open-ended design tasks with no fixed direction mandated, ask the model to propose 2-4 distinct visual directions before committing to one — this breaks the default house style and gives meaningfully different directions across runs (the 4.8 replacement for using temperature for design variety).

- **WHEN:** when starting an open-ended design task where no brand system fixes the direction — request distinct options first; skip when a brand system already mandates the direction (the brand-system rule governs there)
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "Have the model propose options before building.** This breaks the default"

### frontend-needs-less-prompting
4.8 needs less explicit frontend prompting than older models to avoid generic 'AI slop' patterns; heavy prescriptive frontend scaffolding tuned for older models can over-constrain 4.8 and degrade output, so trim older-model procedural hand-holding (exhaustive CSS resets, defensive layout instructions, "make sure to" checklists) down to brand tokens plus intent. Brand tokens and concrete targets are not boilerplate — keep those.

- **WHEN:** when a design/frontend prompt (in a skill, dispatch template, or by hand) carries dense prescriptive frontend boilerplate tuned for an older model — trim it to brand tokens plus intent and let 4.8 priors do the rest; does NOT extend to safety, security, or verification discipline
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "requires less frontend design prompting than previous models to avoid generic patterns"

### document-creation-prompt
4.8 produces polished presentations, animations, and visual documents on the first try when explicitly invited to apply creative effort; bake the doc's prompt phrasing — invite thoughtful design elements, visual hierarchy, and engaging animations where appropriate — into visual-artifact generators so they don't ship a flat default. This governs inviting design effort at all (the brand-token rules still govern which design).

- **WHEN:** when a personal skill or dispatch emits a visual artifact (presentation, animated/visual document, standalone HTML render) — invite creative design effort explicitly rather than defaulting to plain output; for diagram, scope this to the HTML-render path only and keep Mermaid output plain
- **SOURCE:** §03-output-and-formatting — "Include thoughtful design elements, visual hierarchy, and engaging animations where appropriate."

### improved-vision-crop-tool
4.8-class models gain consistent uplift on image-evaluation and data-extraction tasks when given a crop/zoom tool or skill that lets them zoom into relevant image regions (mirror Anthropic's crop-tool cookbook). This is a NEW capability recommendation — no crop/zoom capability currently exists in the editable harness — so add one shared helper referenced from skills with an image-evaluation step, not a text-swap.

- **WHEN:** when a personal skill or agent has an image-evaluation or multi-image data-extraction step (trace's vision color-binning pass is the strongest fit; diagram's image entity-extraction is secondary) — give it a crop/zoom helper; explicitly out of scope for asset-finder unless it gains an image-inspection step
- **SOURCE:** §07-capability-specific-tips — "to give Claude a crop tool or [skill]"

### frontend-design-skill-full-snippet
Without guidance 4.8 can still default to generic 'AI slop' frontend patterns; the full <frontend_aesthetics> taste-direction block (distinctive typography over Inter/Roboto/Arial, a committed color theme with CSS variables and sharp accents, one orchestrated staggered page-load reveal, layered backgrounds) is the one kind of frontend prompting 4.8 still benefits from. This is taste direction, NOT the procedural older-model hand-holding the lighter-frontend-prompting rule trims — trim procedural boilerplate, keep/add taste direction. Reference the canonical block, don't inline all 30 lines.

- **WHEN:** when a skill emits real frontend and the output risks converging on generic 'AI slop' defaults — add a compressed aesthetics pointer (or reference the canonical <frontend_aesthetics> block) for taste direction, distinct from the procedural frontend boilerplate the lighter-frontend-prompting rule says to trim; brand tokens still override generic aesthetic choices
- **SOURCE:** §07-capability-specific-tips — "models can default to generic patterns that create what users call the "AI slop" aesthetic"

## agentic-systems-alignment

### long-horizon-reasoning-incremental-progress
On long-horizon agent tasks, make steady advances on a few things at a time rather than attempting everything at once: complete and verify one small unit of progress, then move on. Explicitly track progress and focus on incremental work across the session.

- **WHEN:** when authoring a long-horizon autonomous-build dispatch or an end-of-session handoff prompt — instruct the spawned agent to checkpoint per-unit rather than big-bang the whole task
- **SOURCE:** §06-agentic-systems — "making steady advances on a few things at a time rather than attempting everything at once"

### context-awareness-token-budget
4.6/4.5-class models track their remaining context window ('token budget'); without guidance they may wrap up work prematurely as the limit approaches. Tell the agent not to stop early and to save progress and state to memory before the context window refreshes, completing tasks fully regardless of remaining budget.

- **WHEN:** when authoring a long-running dispatch / autonomous-build worker / session-memory flow where the agent may approach its context limit mid-task — drop in the do-not-stop-early + save-state-before-window-end snippet (gate the 'automatically compacted' clause on compaction actually being enabled)
- **SOURCE:** §06-agentic-systems — "do not stop tasks early due to token budget concerns"

### multi-context-window-workflows
For tasks spanning multiple context windows, structure the work so a fresh window can resume from filesystem state: a distinct first-window setup pass, structured tests, QoL setup scripts, a fresh-vs-compact start rule, verification tools, and complete-context-usage guidance. Umbrella over six sub-facets.

- **WHEN:** when authoring a multi-window build framework or a fresh-window resume handoff — encode each of the six subs into the relevant window's prompt (first window sets up the framework; later windows iterate a todo-list)
- **SOURCE:** §06-agentic-systems — "For tasks spanning multiple context windows:"
- **SUB-FACETS:**
  - `first-window-framework` — Use a different prompt for the very first context window: the first window sets up a framework (write tests, create setup scripts), then future windows iterate on a todo-list.
  - `tests-in-structured-format` — Have the model write tests before starting work in a structured format (e.g. tests.json), and remind it verbatim: 'It is unacceptable to remove or edit tests because this could lead to missing or buggy functionality.'
  - `init-sh-qol-scripts` — Set up quality-of-life tools: encourage setup scripts (e.g. init.sh) to gracefully start servers, run test suites and linters, so a fresh window doesn't repeat work.
  - `starting-fresh-vs-compacting` — Starting fresh vs compacting: prefer a brand-new context window over compaction (the model discovers state from the filesystem); be prescriptive with the three start-lines — call pwd, review progress.txt/tests.json/git logs, run a fundamental integration test first.
  - `provide-verification-tools` — Provide verification tools so the agent can verify correctness without continuous human feedback (e.g. Playwright MCP server or computer use for testing UIs).
  - `encourage-complete-context-usage` — Encourage complete usage of context: plan the work, spend the entire output context on the task, and don't run out of context with significant uncommitted work.

### state-management-best-practices
Keep three layers of state for in-flight agent work: structured JSON (tests.json) for test results / task status so the schema is explicit, unstructured progress notes (progress.txt) for general progress and context, and git for restorable checkpoints. Ship the doc's exact tests.json and progress.txt shapes.

- **WHEN:** when authoring an autonomous-build worker or session/memory state-handling instructions — distinguish the structured-JSON state layer, the freeform progress-notes layer, and git-as-state (with the scoped-add hard-bar: stage explicit paths, never git add -A)
- **SOURCE:** §06-agentic-systems — "Git provides a log of what's been done and checkpoints that can be restored."

### balancing-autonomy-and-safety
Without guidance an agent may take hard-to-reverse or shared-system actions (deleting files, force-pushing, posting externally). Instruct it to take local reversible actions freely but ask before destructive / hard-to-reverse / externally-visible ones, and never use destructive actions as a shortcut (no --no-verify, no discarding unfamiliar files). SAFETY-REINFORCING: pair with your own stricter hard-overlay (e.g. NEVER force-push to main; never git add -A; ask before push).

- **WHEN:** when emitting an autonomy/safety guardrail in any autonomous-build dispatch or agent-def — drop in the verbatim confirm-before-risky block AND append your own stricter hard-overlay; the overlay wins on conflict and must be strictly additive, never a softening, of your safety / git / security rules
- **SOURCE:** §06-agentic-systems — "for actions that are hard to reverse, affect shared systems, or could be destructive, ask the user before proceeding"

### research-structured-approach
For complex research, instruct the agent to develop several competing hypotheses, track confidence levels in progress notes for calibration, regularly self-critique its approach and plan, and persist a hypothesis tree / research-notes file for transparency. Clear success criteria + multi-source verification are the prerequisites.

- **WHEN:** when authoring or tuning the deep-research / a research agent / find-goal-candidates agent prompts — add the competing-hypotheses + confidence-notes + self-critique + hypothesis-tree framing where it is not already present (don't duplicate existing verify-across-sources passes)
- **SOURCE:** §06-agentic-systems — "As you gather data, develop several competing hypotheses. Track your confidence levels in your progress notes"

### chain-complex-prompts
4.8 handles most multi-step reasoning internally, so do not split prompts by default. Use explicit prompt chaining (separate calls) only when you need to inspect intermediate outputs or enforce a specific pipeline; the canonical pattern is self-correction — draft → separate review-against-criteria call → separate refine call — so you can log, evaluate, or branch at any point.

- **WHEN:** when authoring dispatch / session-handoff guidance for a deliberate draft→review→refine pipeline (the pattern behind /rev) — apply it as a deliberate-pipeline tool, not an always-split rule; cross-ref review-recall-fix for the rev specifics
- **SOURCE:** §06-agentic-systems — "generate a draft → have Claude review it against criteria → have Claude refine based on the review"

### reduce-file-creation-cleanup-snippet
Agents may create temporary scratchpad files (especially python scripts) during iteration — which can improve agentic-coding outcomes, so don't ban them outright. To minimize net-new file creation, instruct the agent to clean up any temporary / helper files by removing them at the end of the task.

- **WHEN:** when authoring an autonomous-build dispatch as a closing line — instruct cleanup-at-end of temp files the agent itself created; reconcile with (don't duplicate) the existing no-report-files rule, since cleanup is not a ban on creation
- **SOURCE:** §06-agentic-systems — "clean up these files by removing them at the end of the task"

### overeagerness-minimize-overengineering
Opus 4.5/4.6 tend to overengineer (extra files, unnecessary abstractions, unrequested flexibility); the doc's drop-in block keeps solutions minimal across four axes — scope (only directly-requested changes), documentation (no docstrings/comments on untouched code), defensive coding (validate only at system boundaries), and abstractions (no helpers for one-time ops). This is the doc's canonical prompt-ENCODING of the simplicity-first and surgical-changes principles for spawned agents.

- **WHEN:** when emitting a simplicity/surgical guardrail into a dispatch template or APE Layer-7 — inline the verbatim overeagerness block so a spawned agent (which does not carry your CLAUDE.md) inherits those simplicity/surgical principles in its own context; verify the template doesn't already inline one
- **SOURCE:** §06-agentic-systems — "Only make changes that are directly requested or clearly necessary. Keep solutions simple and focused"

### avoid-passing-tests-and-hard-coding
Claude can over-focus on making tests pass at the expense of general solutions, or use helper-script workarounds instead of standard tools. Instruct it to write a high-quality general-purpose solution that works for all valid inputs (not just test cases), not hard-code to test inputs, and flag incorrect/infeasible tests rather than working around them. The doc's prompt-ENCODING of test-driven development; reviewers carry the mirror don't-accept-gamed-tests check (review-recall-fix).

- **WHEN:** when emitting a build-quality guardrail into a code-build dispatch or agent-def — inline the verbatim general-purpose-solution block (builder side) and wire the reviewer-side gamed-tests check via review-recall-fix; note the nuance for /gauntlet: 'tests verify correctness, not define the solution' governs HOW, not a license to ignore the test contract
- **SOURCE:** §06-agentic-systems — "Do not hard-code values or create solutions that only work for specific test inputs."

### minimizing-hallucinations
To minimize hallucinations in agentic coding, inline the verbatim <investigate_before_answering> block: never speculate about code not opened; if the user references a specific file, the agent MUST read it before answering; investigate relevant files before answering, and never claim anything about code before investigating unless certain. SAFETY-REINFORCING: the doc's prompt-ENCODING of verify-state / read-before-claim — and a direct guard against the fabricated-quote failure mode.

- **WHEN:** when emitting a read-before-claim guardrail into any dispatch template or agent-def (code or, generalized, source-material audit/research) — inline the verbatim <investigate_before_answering> block keeping the tag name and the 'you MUST read the file before answering' clause; it reinforces, never relaxes, verify-state-before-writing and think-before-coding
- **SOURCE:** §06-agentic-systems — "Never speculate about code you have not opened."

## autonomous-coding-addendum

### interactive-coding-use-xhigh-auto-mode
For autonomous / interactive coding agents (detect, diagnose, propose across long-horizon sessions), run at `xhigh` (or minimum `high`) effort, adopt an auto-mode posture that reduces human round-trips, and specify task/intent/constraints upfront in the first turn. Apply this on the REASONING axis only (think harder, propose further ahead); auto-mode never relaxes the action-axis human gates (ask/show before state-changing acts, pause at phase boundaries, and a permanent human-gate on irreversible/high-blast-radius writes).

- **WHEN:** When configuring or dispatching an autonomous/interactive coding-or-build agent (effort level, auto-mode posture, upfront task specification) — set effort UP and drive reasoning steps autonomously, but KEEP every state-changing-action gate intact; auto-mode is not a push-through signal.
- **SOURCE:** §01-prompting-nextopus-prompting-claude-opus — "use `xhigh` or `high` effort, add autonomous features like an auto mode, and reduce the number of human interactions required from your users"
