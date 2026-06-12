# Tips, workflows, and FAQ

[← Kit README](../README.md) · [All docs](README.md)

No single skill in this kit is the product — the product is the loop they form. This page documents the connective tissue: how the tools chain, the habits that make them pay off, and the questions everyone asks.

## The master concept: blast radius

Almost every routing decision in the kit reduces to one question: **"will a future session I can't predict execute this?"** Damage bounded to the current project → [`/rev`](rev.md) (~1× cost). Anything future sessions will run unsupervised — skills, agents, hooks, configs — or an architecture that's expensive to reverse → [`/gauntlet`](gauntlet.md) (~3–4× the cost — dollars on API pricing, rate-limit budget on a subscription). Want exactly one lens instead of a wall → [dispatch a single agent directly](agents.md). Internalize that one question and the kit's routing becomes obvious.

## The workflows worth stealing

**Plan → contract → build → drift check** *(the kit's flagship loop)*
Run [`/first-principles`](first-principles.md) while planning → let it write its `### Floor Contract` into the plan or open-work README → build → run `/rev`, whose drift check automatically asks: did the build sneak back in a Default the contract rejected? The check is free when no contract exists — but there's no retroactive way to get it. **A contract written at planning time is free insurance; that's why you run first-principles before building, not after.**

**Plan → skeleton → implement later**
Lock a `plan.md` → [`/make-it-exist`](make-it-exist.md) ships the verified skeleton (stubs, security gates, one clean commit) → implementation happens in a later session, starting from the placeholder design-briefs → `/retro` after the skeleton verifies, not after implementation lands.

**The starter rhythm** *(day-1 friendly)*
[`scaffold-project`](starter-tools.md) ("start a new project for X") → `open-work` ("park this for later") as deferred items surface → [`/retro`](retro-and-restart.md) at session end. The scaffold pre-seeds the exact `open-work/` structure the filing skill uses — a designed pair.

**The delegation flow**
[`agent-prompt-engineering`](agent-prompt-engineering.md) writes the 7-layer prompt → its decision tree picks the vehicle → multi-hour/recursive/hook-installing work launches in a **fresh `claude` session**, never a subagent → file the handoff into `open-work/` so it survives until dispatch.

**The crash loop**
Terminal died → [`/restart`](retro-and-restart.md) → paste the resume command it hands you. (It will never run the resume itself — that's deliberate.)

## What order to learn the tools

Start where ceremony is lowest: **`scaffold-project` + `open-work`** (if you installed the starter plugin) **+ `/rev`** — they fire on plain language. One setup note: `/rev` only reviews once its three companion plugins are installed ([README § full /rev setup](../README.md#optional-full-rev-setup)) — do that before your first `/rev` or your day-1 experience will be "couldn't dispatch X." Add **`/retro`** as an end-of-session habit. Grow into **`/first-principles`** the first time a cost or architecture smells like "that's just how it's done," **`/gauntlet`** the first time you build something future sessions will execute, and **`agent-prompt-engineering`** the first time you delegate work that must land on the first pass. `/restart` you'll learn the day you crash.

## Tips that don't fit anywhere else

- **Tests pass *before* `/rev`.** Review and verification are different steps — `/rev`'s own rules say it's not a test runner.
- **Don't ask `/rev` for extra reviewers** — the curation is deliberate. If the work deserves more eyes, that's what escalation to `/gauntlet` is for.
- **Let `/gauntlet` talk you down.** It confirms before burning $1+ on a trivial artifact and suggests `/rev` instead. Over-review is a named failure mode, same as under-review.
- **A single agent dispatch is the cheap middle ground** between no review and a full gauntlet — one red-team or longevity pass costs a fraction and often catches the thing you were worried about.
- **Floor Contracts go in durable files** (the plan, an open-work README) — "a contract that compaction ate mid-build protects nothing."
- **`scaffold-project` vs `/make-it-exist`:** the starter skill gives a small idea a home (2–3 questions, minimal folder); `/make-it-exist` is the ceremonial version for planned multi-surface projects (requires a locked `plan.md`, runs security gates). Start with the first, graduate to the second.
- **The grounding/thoroughness closer discipline generalizes:** "Read the actual files, don't guess" belongs on every prompt you write; "Be thorough, take as long as needed" only on genuinely hard multi-step work — blanket thoroughness inflates cost on mechanical tasks.

## FAQ

**Do I need both plugins?**
No. `chris-workflow` stands alone. `chris-starter-tools` is an optional beginner add-on — skip it if you already have scaffolding/to-do tooling.

**Why does `/rev` say it can't review anything?**
It's a router, not a reviewer — its modes delegate to three companion plugins that install separately (the README's [full /rev setup](../README.md#optional-full-rev-setup) has the commands). It names exactly which reviewer didn't resolve rather than crashing or silently substituting. `/gauntlet`, by contrast, is fully self-contained (needs only `python3`).

**What does a typical session look like?**
Roughly: plan the work (running `/first-principles` if an assumption smells inherited — letting it write the Floor Contract) → make the artifact exist (`scaffold-project` for a small tool, `/make-it-exist` from a locked plan) → build → `/rev` the diff (drift check included) → file anything deferred via `open-work` → `/retro` before closing. `/gauntlet` replaces `/rev` only when the artifact is high-blast-radius.

**Why didn't `/first-principles` fire when I said "best practice"?**
By design — it's deliberate-invocation only and never interrupts normal work. Invoke it by name or its vocabulary ("find the floor," "is this a law or a default").

**My update didn't seem to change anything.**
Third-party plugins don't auto-update, and caches can stick. `/plugin marketplace update chris-tools` + `/reload-plugins`, then verify a skill actually changed; the reliable fallback is remove-and-re-add (see [Updating](../README.md#updating)).

**Are two of the agents really unreachable through the skills?**
Correct — `external-contribution-reviewer` and `prose-reviewer` aren't routed to by any bundled skill. They're [direct-dispatch only](agents.md): mention them when you need the lens.

**What's the one hard dependency again?**
`python3` on your PATH — `/gauntlet`'s grounding-check and `/restart`'s session scanner both run bundled python3 scripts. Everything else is bundled or optional.

---

**Up next:** [All docs](README.md) · [Kit README](../README.md)
