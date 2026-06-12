# claude-workflow-kit

A small marketplace of [Claude Code](https://claude.com/claude-code) plugins — Chris's curated workflow skills, packaged so anyone can install them and pull updates.

It ships **two plugins**:

| Plugin | What it gives you |
|---|---|
| **`chris-workflow`** | Seven workflow skills + the six review agents they dispatch — prompt engineering, post-build review, a pre-install reviewer wall, first-principles reasoning, session retro/recovery, and project scaffolding-from-a-plan. Full inventory in [What's inside](#whats-inside). |
| **`chris-starter-tools`** | Two beginner-friendly starter skills: `scaffold-project` (create a clean starter folder from a short idea, with a secrets-aware `.gitignore` and an `open-work/` tracker) and `open-work` (capture and track deferred to-dos inside a project). |

---

## Requirements

- **`python3`** — the only hard dependency. The `/gauntlet` skill bundles a deterministic grounding-check script that needs `python3` on your `PATH` (nothing else — no `rg`, no `sed`). Check with `python3 --version`.
- **For the full `/rev` experience** — `/rev` routes to a few specialist review plugins (all publicly installable; see [Optional: full /rev setup](#optional-full-rev-setup) below). Without them, `/rev`'s core routing still runs and tells you exactly which reviewer is missing — it just can't run that reviewer.

Everything else `chris-workflow` needs (the six review agents, the `/gauntlet` grounding-check script, and its frozen prompting-best-practices rubric) is **bundled** in the plugin.

---

## Install

```
/plugin marketplace add Adapt2Survibe/claude-workflow-kit
/plugin install chris-workflow@chris-tools
/reload-plugins
```

That's it — the seven skills and six review agents load on the next session.

Plugin skills load under a namespace — `/chris-workflow:rev`, `/chris-workflow:gauntlet`, and so on. The short forms used in this README (`/rev`, `/gauntlet`) work whenever the name doesn't clash with another installed skill.

**Optional — the beginner starter skills.** If you'd also like `scaffold-project` + `open-work`, install the second plugin:

```
/plugin install chris-starter-tools@chris-tools
/reload-plugins
```

Skip `chris-starter-tools` if you already have your own project-scaffolding or to-do skills — `chris-workflow` doesn't depend on it.

---

## What's inside

### The seven skills

| Skill | What it does | Reach for it when… |
|---|---|---|
| `/rev` | Post-build review router — auto-detects whether you changed code, a plan, or a skill/agent definition, and routes to the right specialist reviewers. Also checks diffs against any Floor Contract from a first-principles run (see below). | You just built something and want it reviewed before calling it done. |
| `/gauntlet` | The pre-install reviewer wall — 3 adversarial reviewers in parallel (platform truth / longevity / red team), plus a 4th seat that auto-fires by target type, synthesized into one verdict. | The artifact will affect every future session (a new skill, agent, hook, config) or an architectural decision that's hard to reverse. |
| `/first-principles` | First-principles reasoning protocol (the "Idiot Index" method) — decompose to irreducibles, sort Laws from Defaults, find the true floor, rebuild upward. Details in [the first-principles system](#the-first-principles-system). | A cost, architecture, or plan smells like "that's just how it's done" and you want the real floor. |
| `agent-prompt-engineering` | Writes surgical agent prompts using a 7-layer formula (Identity / Files to Read / Mission / Checklist / Output Spec / Conflict Resolution / Guardrails), plus a dispatch-vehicle decision tree. | You're delegating real work to an agent and want it to land on the first pass. |
| `/make-it-exist` | Ships a project skeleton from a locked plan — structure, stubs, `.gitignore`, security gates, first commit — with implementation explicitly deferred. | Planning is done and you want the artifact to exist before you build it out. |
| `/retro` | A under-2-minute end-of-session retrospective — 3 questions + instance observations, appended to a project-local `workflow-evolution.md`. | Wrapping a significant session and you don't want the lessons to evaporate. |
| `/restart` | Finds dead/crashed Claude Code sessions by their last messages and hands back paste-ready `claude --resume` commands. | You crashed, rebooted, or lost track of which terminal was which. |

### The six agents

Skills dispatch these automatically, but every one is **also directly usable** — mention one by name (type `@agent-` and pick it from the typeahead, e.g. `@agent-chris-workflow:red-team-reviewer`) or just ask Claude to dispatch it.

| Agent | Lens |
|---|---|
| `claude-code-design-reviewer` | Platform truth — does this skill/agent/hook/config actually work the way Claude Code works? |
| `longevity-reviewer` | Will you actually still use this in 6 months, or will it rot and get bypassed? |
| `red-team-reviewer` | Adversarial what-am-I-missing — hidden assumptions, failure modes, silent-failure paths. |
| `first-principles-reviewer` | Whole-approach-wrong — is this thing even the right machine for the job? (See below.) |
| `external-contribution-reviewer` | How will this land with an external recipient — tone, evidence discipline, etiquette — for anything you're about to post publicly. |
| `prose-reviewer` | Independent editorial review of prose — tighter, clearer, more impactful; optionally enforces a voice file. |

### When to use `/rev` vs `/gauntlet`

Match the review to the blast radius. **`/rev`** is for routine work — code changes, refactors, plans — where the damage of a miss is bounded to the current project. **`/gauntlet`** is for anything a future session will execute unsupervised (skills, agents, hooks, configs) or an architectural direction that's expensive to reverse. When in doubt: if it'll only run inside the current pipeline, `/rev`; if it'll follow you around for a year, `/gauntlet`.

---

## The first-principles system

`/first-principles` runs a five-step reasoning protocol (the "Idiot Index" method): decompose a problem to its irreducibles, sort every constraint into **Laws** (immutable: physics, math, real regulation) vs **Defaults** (inherited habit: "how it's done," copied architecture, vendor convention), find the true floor, and rebuild upward adding back only Laws. By default it runs as a sparring partner — you do the decompose and the sort, it challenges weak answers — because the point is building the instinct; say "solve it" to have it run the whole protocol itself.

The skill is the front door; three more pieces make it a system:

**The `first-principles-reviewer` agent** — dispatchable on its own, in three modes:

- **REVIEW** — point it at anything already built (a diff, module, plan, spec) and it reconstructs the irreducible job, tags every element Law or Default, and returns a **MINIMAL / OVER-FLOOR / WRONG-APPROACH** verdict — the "a different machine does this job" call that line-level reviewers structurally can't make. Open the dispatch prompt with `MODE: REVIEW`.
- **RESEARCH** — give it an open question with no artifact behind it ("what should X actually cost?", "what's the floor for doing Y?") and it runs the protocol forward, using real web data for the Laws. Open with `MODE: RESEARCH`.
- **PERSONA** — run `claude --agent chris-workflow:first-principles-reviewer` to make it your planning partner for a whole session: it spars the protocol with you, holds the resulting Floor Contract in context, and calls out the moment your plan re-imports a rejected Default.

**Floor Contracts** — a forward-looking run on something about to be built ends by writing a short `### Floor Contract` block (the irreducible job, the Laws honored, the Defaults rejected) into your plan or open-work notes. That block is the drift reference for the whole build.

**The `/rev` drift check** — every `/rev` run searches your diff scope, `open-work/`, and `docs/` for a live Floor Contract, and when one governs the diff, dispatches the reviewer to answer one question: did the build re-import a Default the contract rejected? **This check only has something to enforce if a contract exists — which means it depends on you running `/first-principles` at planning or spec time.** Our suggested workflow for anything non-trivial: run `/first-principles` while planning → let it write the Floor Contract into the plan → build → `/rev` catches the drift automatically. No contract, no cost — the check reports "none in scope" and moves on.

**`/gauntlet`'s fourth seat** — on architectural-direction targets (a plan or spec that picks an approach), gauntlet auto-seats `first-principles-reviewer` as a fourth reviewer alongside its core three.

One heads-up: the skill keeps a running log of busted assumptions at `~/.claude/first-principles-log.md` (created on first run, in your home directory) so you can see which assumptions you habitually treat as Laws.

---

## Optional: full `/rev` setup

`/rev` is a router — it delegates the heavy lifting to existing review plugins rather than reimplementing it. To get every `/rev` mode working, install these three (all public):

```
# compound-engineering — powers /rev's code and plan modes
/plugin marketplace add EveryInc/compound-engineering-plugin
/plugin install compound-engineering@compound-engineering-plugin

# pr-review-toolkit and plugin-dev — from Anthropic's official marketplace
/plugin marketplace add anthropics/claude-plugins-official
/plugin install pr-review-toolkit@claude-plugins-official
/plugin install plugin-dev@claude-plugins-official

/reload-plugins
```

`/gauntlet` needs none of these — it runs entirely on its bundled reviewers: three core lenses always, plus the bundled `first-principles-reviewer` fourth seat on architectural-direction targets. (A second optional fourth, the `claude-code-harness-architect` agent, fires on harness-change targets only if you've separately installed it; otherwise gauntlet runs its three-reviewer core and notes the missing lens.)

---

## Updating

Third-party plugins don't auto-update — you pull updates manually:

```
/plugin marketplace update chris-tools
/reload-plugins
```

The plugins intentionally omit a `version` field, so updates are driven by the latest commit on the marketplace repo. After updating, confirm the new content actually loaded (open a skill and check it changed). If a stale cache sticks, the reliable fallback is to remove and re-add the marketplace:

```
/plugin marketplace remove chris-tools
/plugin marketplace add Adapt2Survibe/claude-workflow-kit
/reload-plugins
```

---

## Related tools

- **browser-harness** — direct browser control via the Chrome DevTools Protocol (connects to your already-running Chrome). It's a separate, third-party project, so install it from its own upstream repo rather than from here: **<https://github.com/browser-use/browser-harness>** (follow that repo's own install instructions).

---

## More to come

This marketplace is a starting set — more workflow tools may be added over time. Update with the commands above to pick them up.

---

_Built by Chris ([@Adapt2Survibe](https://github.com/Adapt2Survibe)). The skills are general-purpose — they refer to "the user," so they work for anyone who installs them._
