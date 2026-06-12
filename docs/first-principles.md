# /first-principles — find the real floor

[← Kit README](../README.md) · [All docs](README.md)

> A reasoning sparring partner that strips a decision or cost down to its irreducible floor (the "Idiot Index" method), so you can see how far above the true minimum your current answer sits.

## What it's really for

For the moments you suspect you're paying too much, building too much, or accepting "how it's done" without checking whether it has to be done that way. Comparing your answer to what others do (reasoning by analogy) only ever gets you slightly-better-than-average; this forces the question *"what are the irreducible inputs, and what must this actually cost?"* It's deliberately a training tool, not just an answer machine: by default it makes **you** do the hard reasoning steps so the instinct becomes automatic. Spend it on expensive, repeated, or high-leverage decisions — pricing, build-vs-buy, architecture — not on cheap reversible calls.

## SPAR vs SOLVE

| Mode | How you get it | What happens |
|---|---|---|
| **SPAR** (default) | `/first-principles`, or its vocabulary ("idiot index", "find the floor", "is this a law or a default") | Claude coaches while *you* do the two instinct-building steps: the decomposition and the Laws/Defaults sort. A weak answer gets challenged once — then Claude supplies its own and moves on. No endless Socratic loop. |
| **SOLVE** | Say **"solve it"** or **"run it"** — literally | Claude runs the whole protocol itself and shows the work. Sounding rushed does *not* flip it — the rep is the product, so it stays in SPAR until you say the words. |

## The protocol, in plain terms

1. **State the target** and the current answer or cost. You can't find a gap without a starting point.
2. **Decompose to irreducibles** — parts that can't be broken further. Stop one level past "obvious"; deeper is a rabbit hole.
3. **Sort every constraint: Law or Default.** Laws are immutable (physics, math, real regulation, signed contracts, hard rate limits). Defaults are habit (convention, inherited tooling, vendor pricing models, convenience). *The single highest-value move in the method is catching a Default wearing a Law's uniform.*
4. **Find the floor** — forks by problem shape:
   - *A number exists* (dollars, hours, tokens): compute the **Magic Wand Number** — best case if you could rearrange the irreducibles for free (it's allowed to feel absurdly low). Then **Idiot Index = current ÷ floor.** A high index needs a *named cause*; a low index is a valid finding — you're near-optimal, stop optimizing.
   - *No honest number* (architecture, product shape, process): the floor is the **irreducible job**, and the output is a **gap inventory** — every element above the floor, tagged Law (keep) or Default (challenge). Never force a fake number onto a qualitative problem.
5. **Rebuild upward from the floor**, adding back only Laws, justifying each one out loud. The rebuilt answer isn't expected to land *at* the floor — it lands at floor-plus-Laws, which is still far below where analogy would have left you.

**Worked-example shape:** a daily digest email to 200 users, proposed as queue + worker pool + webhooks + retry service, collapses to *cron + function + bounded retry loop* — the rate limit and transient-failure handling were the only real Laws; everything else was copied architecture and speculative scaling.

## Floor Contracts — where this pays off later

A run on something about to be built ends with a short block written into your plan or open-work notes:

```markdown
### Floor Contract — <target>
- Irreducible job: <one sentence>
- Laws honored: <list>
- Defaults rejected: <list — do NOT re-import without saying so>
```

That block is the drift reference for the whole build — re-importing a rejected Default becomes a visible, checkable event instead of a feeling. **[`/rev`](rev.md) greps for the literal `### Floor Contract` heading** and dispatches the `first-principles-reviewer` agent to check your diff against it. Two practical consequences: keep the heading format exactly as written (the integration matches it literally), and for multi-session builds let the skill write the contract into the plan or open-work README — session context is lossy, and a contract that compaction ate protects nothing.

## The reps log

Every run appends to `~/.claude/first-principles-log.md` (created on first use — global personal state, follows you across projects). Each entry records the floor, the index, the busted assumption, and **Self-caught: yes/no** — whether you busted the fake constraint before being prompted. A rising self-caught ratio is the graduation metric: the skill putting itself out of a job. Roughly every five interactive runs it opens with a 3-line read-back of your patterns — and if your recent runs are mostly SOLVE, it says plainly that the reps are dying.

For client or confidential work, keep the entry generic or skip it (the skill announces "log skipped" so a skipped rep never silently passes for a logged one).

## When NOT to use it

- **Cheap, reversible decisions** — this is expensive thinking; take the Default and move on.
- **When the constraint genuinely is a Law and the index is low** — report it and stop; don't manufacture a gap.
- **Contrarianism** — the method should sometimes vindicate the status quo. If it never does, it's rationalizing, not reasoning.
- **Mid-build second-guessing** — once a Floor Contract exists, re-run only when a Law changes or drift is flagged.

## FAQ

**Why won't it just give me the answer?** Because the instinct is the product. Say "solve it" when you genuinely want the answer machine.

**What's the Analogy Trap?** "The going rate is…", "everyone uses…", "that's best practice" — those tell you what's *normal*, not what's *possible*. In SPAR mode the skill stops and names it when you reach for one. Analogy is a sanity check *after* the floor is found, never the starting point.

**Does it fire on its own?** No — deliberate invocation only. It's forbidden from interrupting normal work just because someone said "industry standard."

**Related:** the [`first-principles-reviewer` agent](agents.md) runs this protocol *retroactively* against things already built, and [`/gauntlet`](gauntlet.md) auto-seats it on architectural-direction reviews.

---

**Up next:** [The six agents — the reviewer’s three modes](agents.md) · [/rev — the drift check](rev.md) · [/gauntlet — the conditional seat](gauntlet.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
