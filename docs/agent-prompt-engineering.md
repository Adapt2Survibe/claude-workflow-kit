# agent-prompt-engineering — say it exactly right

[← Kit README](../README.md) · [All docs](README.md)

> Generates precise, structured prompts using a 7-layer formula — for subagents, parallel swarms, multi-hour autonomous builds, or handoffs to a fresh session.

## What it's really for

Don't let the name undersell it: this is not just "write a prompt for an agent." It's the **general-purpose tool for any moment a prompt needs to be precise** — starting a new phase, handing known work to another Claude instance, any *"we know what to do, now say it exactly right"* situation. Reach for it whenever winging the prompt would cost you a failed dispatch: complex multi-step tasks, audit swarms, overnight builds, session handoffs. It also decides **how** the work should be dispatched — in-thread, parallel agents, or a fresh terminal session — not just what the prompt says.

It triggers on "write a prompt for…", "spawn an agent", "how should I prompt this", "launch agents" — or just ask for it by name when you're about to kick off something that has to land on the first pass.

## The 7-layer formula

Every generated prompt has seven layers in fixed order, closing with the grounding instruction *"Read the actual files, don't guess."*

| Layer | What it pins down |
|---|---|
| 1 — Identity | A task-specific role sentence (never "you are a helpful agent"). |
| 2 — Files to Read | Absolute paths, in priority order, verified to exist. |
| 3 — Mission | One paragraph: done-state + acceptance criterion. |
| 4 — Checklist | Numbered deliverables (what to produce, in what order — never a script for *how to think*). |
| 5 — Output Specification | The exact output template, usually fenced; optionally 3–5 examples (often more reliable than describing the format in prose). |
| 6 — Conflict Resolution | Which source wins when inputs disagree. |
| 7 — Behavioral Guardrails | DO / DON'T / IF STUCK / Stop conditions — positive-first, each with its WHY. |

Before declaring a prompt dispatch-ready it runs a 15-item quality checklist (absolute paths verified, numbered not bulleted, the "colleague test" — would a stranger with zero context follow this? — and more). Any failed check means revise first.

## The dispatch decision — where the prompt should run

The skill picks the vehicle and names it in the prompt:

- **Single bounded task, under an hour** → one agent call, or just do it in-thread.
- **Genuinely parallel sub-tasks** → a parallel fan-out, with the agent count and per-agent contract stated explicitly (models under-spawn by default — and conversely, never manufacture a swarm for sequential work).
- **Hook installs, recursive subagent dispatch, multi-hour autonomous runs** → the **Handoff Dispatch Protocol**: the prompt is saved as a file and you get a terminal command to run it in a fresh top-level `claude` session. This is a hard rule, not advice — subagents can't dispatch their own subagents, and a fresh session is the only way to guarantee full plugin loading and session-start hooks.

Handoffs get a structured header (Created / Status / Branch), a `Last verified:` date stamp, and a pre-dispatch verification step (`ls` every file path, confirm the git branch) — because the #1 handoff bug is a referenced file that isn't visible where the next session starts.

## Best practice: pair it with open-work

**File generated handoffs into your project's `open-work/` folder** (the [`open-work` skill](starter-tools.md) from `chris-starter-tools` gives you exactly this structure). A handoff that lives only in chat dies with the session; one filed as an open-work item survives, carries its Status field (ACTIVE / SHIPPED / ABANDONED / SUPERSEDED), and is sitting there ready to dispatch when you (or a future session) pick the work back up. This pairing is the closest thing the kit has to a project memory for in-flight work.

## Tips

- Want a thorough run? The "Be thorough. Take as long as needed." closer is *gated* — the skill stamps it only on genuinely hard multi-step work, because on scoped tasks the model reads it literally and inflates effort.
- Imperative beats polite for agents meant to act: "make these edits," never "can you suggest changes" (you'll get suggestions).
- Long source material goes at the *top* of the prompt with the question at the end — worth up to 30% on multi-document inputs.
- It ships verbatim guardrail snippets tuned to the current model: anti-overengineering for code-editing agents, an investigate-before-answering block for Q&A agents, scratch-file cleanup (scoped so it never deletes checkpoints).

## Gotchas

- Relative paths break subagents (their working directory differs from yours) — every path must be absolute.
- Don't XML-wrap a one-liner prompt; tags on short prompts add bloat.
- Don't add forced "report after each step" cadence — current models hold coherence natively, and forced cadence derails them into performing updates instead of working.

## FAQ

**Why not just type the prompt myself?** For quick stuff, do. The skill earns its keep when failure is expensive — its own anti-pattern table opens with "I'll just write the prompt manually → agent picks a vague approach."

**What's a handoff, concretely?** A prompt file that hands known work to another Claude instance — typically pasted as the first message of a fresh session. The skill writes it, verifies its file references, stamps it, and tells you exactly how to launch it.

**Does it work with `/gauntlet` and `/rev`?** Yes — high-stakes artifacts it produces (agent definitions, hook-installing handoffs) should go through [`/gauntlet`](gauntlet.md) before install, and finished work products through [`/rev`](rev.md).

---

**Up next:** [scaffold-project & open-work — where handoffs live](starter-tools.md) · [/gauntlet](gauntlet.md) · [/rev](rev.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
