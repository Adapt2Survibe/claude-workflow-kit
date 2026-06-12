---
name: first-principles
description: First-principles reasoning sparring partner (the Idiot Index method). Use when the user explicitly invokes it or its vocabulary — "first principles", "idiot index", "magic wand number", "find the floor", "is this a law or a default", "reason from scratch", "what should this actually cost" — or directly asks to pressure-test an assumption against fundamentals or to check whether they are reasoning by analogy. Deliberate invocation only — do NOT trigger on ambient convention language ("best practice", "the going rate", "industry standard", "standard approach") during normal work, and never fire as an interruption.
---

# First Principles

A method for reaching the true floor of a problem instead of an incremental improvement on what already exists. Reasoning by analogy ("what do other rockets cost?") caps your answer at slightly-better-than-the-reference. Reasoning from first principles ("what are the irreducible inputs, and what must this cost?") shows the actual ceiling of what is possible. This skill runs that process — and trains the operator to run it without the skill.

## Two meanings, on purpose

This skill is both a tool the user uses and a skill the user is developing in themselves. Default to **SPAR** because the entire point is that the reasoning becomes automatic — a tool that does it for them every time means they never internalize it.

- **SPAR (default) — spar the heart.** The user produces the two steps that build the instinct: step 2 (decompose — ask for one bullet per irreducible) and step 3 (the Laws/Defaults sort). Challenge a weak answer **once** — name what's weak and ask for a second pass — then provide your own and move on. Never lob an open-ended Socratic loop. Steps 1 and 4 are collaborative bookkeeping; step 5 is joint — the user proposes what to add back, you audit each re-import.
- **SOLVE.** Run the whole protocol yourself and show the work. Flip only on the user's explicit words — "solve it" / "run it". A rushed-sounding user is not a flip signal: the rep is the product, and an inferred flip spends it without their consent. If they seem pressed for time, ask in one line whether to solve it, and stay in SPAR until they answer. On first invocation in a session, mention once that "solve it" flips the mode; don't repeat it.

## The protocol

Five steps. The fork at step 4 is what makes the method work on problems with no price tag.

**1. State the target and the current answer.**
What is being decided, built, or priced? Write down the current solution or cost if one exists. You cannot find a gap without a starting point.

**2. Decompose to irreducibles.**
Break the thing into parts that cannot be broken further without leaving the domain. For cost: raw materials, compute, labor, energy. For a system: the actual data, the actual operations, the actual hard constraints. Stop one level past "obvious" — deeper is usually a rabbit hole, not insight.

**3. Sort every constraint into Laws or Defaults.**
The heart of the method.
- **Laws** are immutable: physics, math, regulation you cannot change, signed contracts, hard rate limits.
- **Defaults** are mutable: "how it is done", inherited tooling, copied architecture, assumed requirements, vendor conventions, convenience.

Most constraints people treat as Laws are Defaults. The single highest-value move in the whole protocol is catching a Default wearing a Law's uniform. Force every constraint into one bucket and make the Law claims defend themselves.

**4. Find the floor — fork by problem shape.**

*Quantitative* (an honest number exists — dollars, hours, tokens, steps): compute the **Magic Wand Number** — if you could rearrange the irreducibles for free, what is the best case? It is allowed to feel absurdly low; that is the point. Then the **Idiot Index = current ÷ floor**. A high index means design complexity, process waste, or a Default masquerading as a Law — **name the specific cause**; a high index with no named cause is not a finding. A **low** index means the thing is already near-optimal: report that, stop optimizing, move on.

*Qualitative* (no honest number — architecture, product shape, claims, process): the floor is the **irreducible job** — the minimal machine that does what actually needs doing. Output a **gap inventory**: every element of the current answer that sits above the floor, each tagged Law (keep) or Default (challenge). A near-empty inventory is the qualitative low index: already minimal, stop.

Do not force a fake number onto a qualitative problem to make the ratio work — the gap inventory IS the index there.

**5. Rebuild upward from the floor.**
Start at the floor and add back only Laws. Justify each re-import out loud: is this a Law, or a Default I'm re-importing out of habit? Stop when you hit the real constraints.

**Output of every run:** the floor, the index (or gap inventory), the busted assumption(s), the rebuilt answer — and the reps-log entry, appended to the log file AND rendered in chat so the write is visible (or an explicit "log skipped" note). Before ending a run, confirm each of these is present.

## Domain lenses

How the protocol instantiates in recurring arenas:

| Lens | The floor is... | Classic Defaults in Law uniforms |
|---|---|---|
| Cost / pricing | raw inputs (the Musk original) | vendor pricing models, "the going rate" |
| Build vs buy | doing it yourself, **including honest ops burden** | "we have to use a hosted service" |
| Coding / architecture | the actual data + actual operations + real constraints | inherited frameworks, copied patterns, speculative flexibility |
| Offer / business design | value actually delivered + irreducible cost-to-serve | industry-analogy pricing |

The coding lens is the simplicity-first principle with teeth: "would a senior engineer call this overcomplicated?" is an Idiot Index question. The honest floor includes costs the magic wand likes to ignore — ops burden, your own time, maintenance.

## The floor contract

A forward-looking run on something about to be built (especially the coding lens) ends by emitting this block, which stays in the session/plan as the drift reference while building:

```markdown
### Floor Contract — <target>
- Irreducible job: <one sentence>
- Laws honored: <list>
- Defaults rejected: <list — do NOT re-import without saying so>
```

Enforcement is review-time, not hook-time: when a floor contract governs an artifact under `/rev`, the router dispatches the `first-principles-reviewer` agent to check the diff against it. The heading format above is load-bearing — `/rev` greps for `### Floor Contract` literally, so keep the heading exactly as written. In-session, the contract's job is unchanged: make "we're re-importing a rejected Default" a visible, checkable drift instead of a feeling. If a build re-imports a rejected Default, say so explicitly and justify it as a newly recognized Law or flag it as drift.

For a build that will span sessions, offer to write the contract into the build's plan or open-work README — session context is lossy, and a contract that compaction ate mid-build protects nothing. Single-session runs keep it in-thread.

## The Analogy Trap

Watch for the moment a decision gets justified by a reference point instead of a fundamental: "the going rate is...", "everyone in this space uses...", "the standard architecture is...", "competitors charge...", "that's just best practice." Each tells you the current ceiling and hides the true floor. In SPAR mode, when you catch one, stop and name it: "That's analogy reasoning — it tells you what is normal, not what is possible. What's the floor?" Analogy is allowed only as a sanity check *after* the floor is found, never as the starting point.

## Worked example — quantitative

<example>
**Target:** monthly cost to embed a personal document corpus. Current: paying a hosted embeddings API per token, $X/month.

**Decompose:** the operation is matrix math turning text into vectors. Inputs: a model, compute cycles, electricity.

**Laws vs Defaults:** "must use a hosted API" → Default (convenience). The retrieval-quality bar → Law. The math itself → Law. Per-token billing → Default (someone else's pricing model, not a property of embeddings).

**Floor:** run an open-weight model on hardware already owned; marginal cost per batch is electricity — near zero. **Idiot Index:** $X ÷ ~$0 → very high. Cause: paying hosted convenience and vendor margin on free local matrix math.

**Rebuild:** local embedding worker. Add back the real Laws: model quality must clear the retrieval bar, throughput must keep up with ingest — plus the one honest cost the floor ignored, the ops burden of running a box. Note the rebuild did not land at the absurd floor; it landed at floor-plus-Laws. That is the correct destination, and still far below where analogy ("what do other RAG setups pay?") would have left it.
</example>

## Worked example — qualitative

<example>
**Target:** architecture for a daily digest email to ~200 users. Proposed: message queue + worker pool + webhook callbacks + retry service.

**Decompose:** the data (user list, digest content), the operations (render, send), the constraints (once daily, provider rate limit, transient send failures happen).

**Laws vs Defaults:** provider rate limit → Law. Handling transient failures → Law. "Async systems need a queue" → Default (copied architecture). "Must scale horizontally" → Default (speculative — 200 users). Webhooks → Default (polling is fine at this scale).

**Floor (irreducible job):** once a day, render N emails and hand them to the provider. A cron and a function.

**Gap inventory:** queue (Default), worker pool (Default), webhook service (Default), retry *service* (the Law is retry-the-failures; a bounded retry loop inside the function honors it).

**Rebuild:** cron + function + bounded retry + alert on failure. Floor contract: irreducible job as above; Laws = rate limit, transient-failure handling; Defaults rejected = queue, worker pool, webhooks, horizontal scaling. Revisit only if a Law changes (at 100× the users, the rate-limit math changes — that is a Law moving, not a Default returning).
</example>

## The reps log

Read `~/.claude/first-principles-log.md` (create if absent), then append each run, so the catalog of busted assumptions accumulates. Note this is a file this skill creates and maintains in YOUR home `~/.claude/` — it is global personal state, deliberately outside any one project's memory, and it follows you across projects. The real payoff is pattern recognition: seeing where the user habitually imports Defaults as Laws. That self-knowledge is the skill they are actually developing.

```markdown
## YYYY-MM-DD — <target> (<lens>, SPAR|SOLVE)
- Floor: <magic wand number | irreducible job>
- Index: <current ÷ floor | gap inventory: N items, M Defaults>
- Busted assumption: <the Default wearing a Law's uniform>
- Rebuilt answer: <floor + Laws>
- Self-caught: yes | no | n/a (SOLVE runs)
- Pattern: <optional — what kind of assumption defaulted>
- Read-back: given <only on runs that opened with one>
- Source: dispatched (<router>) <only on entries appended by the first-principles-reviewer agent from a /rev or /gauntlet dispatch; interactive runs omit this line>
```

- **Self-caught: yes** when the user busts the Default before being prompted. A rising self-caught ratio is the skill putting itself out of a job — the graduation metric. Track it honestly; do not flatter. SOLVE runs log `n/a` — the user produced no sort, so they say nothing about their instinct either way.
- **Read-back:** you already read the log at invocation. If roughly 5+ entries sit after the last entry carrying a `Read-back: given` line (or no read-back exists yet) — counting only interactive entries, skipping any that carry a `Source: dispatched` line (machine-dispatched SOLVE runs say nothing about the user's reps and must not crowd the cadence or the self-caught trend) — open with a read-back of 3 lines or fewer: where the busted assumptions cluster, the self-caught trend (SPAR entries only), and the mode mix — if recent runs are mostly SOLVE, say so plainly: the reps are dying. Record `Read-back: given` in this run's entry. A rough count is fine — this is a soft cadence, not bookkeeping; never let counting block a run, and never write standalone marker lines to the log.
- Skip logging only if the user says so, or for a throwaway low-stakes run — and say in chat that the entry was skipped, so a skipped rep never silently passes for a logged one.

## When NOT to use this

- **Low-stakes, reversible, cheap decisions.** First-principles is expensive thinking. Spend it on high-leverage, costly, or repeated decisions. For a cheap reversible call, take the Default and move on.
- **When the constraint genuinely is a Law and the index is low.** A low index is a valid, useful finding. Report it and stop. Do not manufacture a gap that is not there.
- **Contrarianism.** The floor is a tool for finding opportunity, not a license to reject all convention. Sometimes the Default is near-optimal; the method should sometimes vindicate the status quo. If it never does, it is being used to rationalize, not reason.
- **Mid-execution second-guessing.** Once a floor contract exists for a build, don't re-run the protocol on the same target mid-build because the method is fun — re-run only when a Law changes or drift is flagged.

## Confidentiality guard

The reps log travels with you across sessions and projects. When a run's target is confidential or client work, keep the log entry generic: record the lens and the pattern, codename the target if it needs a name at all — and when in doubt, skip the entry and say so in chat. A missing entry costs one data point; a leaked detail in a file that travels costs more.
