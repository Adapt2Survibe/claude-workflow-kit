# claude-workflow-kit

A small marketplace of [Claude Code](https://claude.com/claude-code) plugins — Chris's curated workflow skills, packaged so anyone can install them and pull updates.

It ships **two plugins**:

| Plugin | What it gives you |
|---|---|
| **`chris-workflow`** | Seven workflow skills + six review agents (four dispatched by the skills, two direct-dispatch only) — prompt engineering, post-build review, a pre-install reviewer wall, first-principles reasoning, session retro/recovery, and project scaffolding-from-a-plan. Full inventory in [What's inside](#whats-inside). |
| **`chris-starter-tools`** | Two beginner-friendly starter skills: `scaffold-project` (create a clean starter folder from a short idea, with a secrets-aware `.gitignore` and an `open-work/` tracker) and `open-work` (capture and track deferred to-dos inside a project). |

---

## Requirements

- **`python3`** — the only hard dependency. Two skills run bundled python3 scripts: `/gauntlet`'s grounding-check and `/restart`'s session scanner (nothing else needed — no `rg`, no `sed`). Check with `python3 --version`.
- **For the full `/rev` experience** — `/rev` routes to a few specialist review plugins (all publicly installable; see [Optional: full /rev setup](#optional-full-rev-setup) below). Without them, `/rev`'s core routing still runs and tells you exactly which reviewer is missing — it just can't run that reviewer.

Everything else `chris-workflow` needs (the six review agents, the `/gauntlet` grounding-check script, and its frozen prompting-best-practices rubric) is **bundled** in the plugin.

---

## Install

Type these **inside a Claude Code chat session** (not your terminal):

```
/plugin marketplace add Adapt2Survibe/claude-workflow-kit
/plugin install chris-workflow@chris-tools
/reload-plugins
```

Why `@chris-tools` when the repo is `claude-workflow-kit`? The marketplace *registers* under its internal name, `chris-tools` — that's the name install and update commands use, not the repo name.

**Check it worked:** run `/plugin` and confirm `chris-workflow` shows as installed — or just type `/chris-workflow:` and watch the skills appear in the typeahead. The seven skills and six review agents load on the next session.

> **Three terms, if you're new to Claude Code:** a **skill** is a set of instructions a slash command (like `/rev`) loads into your session; an **agent** is a separate specialist Claude can spin up to work independently and report back; **dispatching** an agent just means spinning one up. The kit ships both kinds.

Plugin skills load under a namespace — `/chris-workflow:rev`, `/chris-workflow:gauntlet`, and so on. The short forms used in this README (`/rev`, `/gauntlet`) work whenever the name doesn't clash with another installed skill.

**Optional — the beginner starter skills.** If you'd also like `scaffold-project` + `open-work`, install the second plugin:

```
/plugin install chris-starter-tools@chris-tools
/reload-plugins
```

Skip `chris-starter-tools` if you already have your own project-scaffolding or to-do skills — `chris-workflow` doesn't depend on it.

---

## What's inside

Everything below links into the **[docs/ field guides](docs/README.md)** — per-tool guides with modes, tips, gotchas, and FAQ, plus [tips, chained workflows & learning order](docs/tips-and-faq.md).

### The seven skills

| Skill | What it does | Reach for it when… |
|---|---|---|
| [`/rev`](docs/rev.md) | Post-build review router with three modes (code / plan / agent, auto-detected from your git diff) — routes to the right specialist reviewers and checks diffs against any Floor Contract from a first-principles run. | You just built something and want it reviewed before calling it done. |
| [`/gauntlet`](docs/gauntlet.md) | The pre-install reviewer wall — 3 adversarial reviewers in parallel (platform truth / longevity / red team), plus a 4th seat that auto-fires by target type, synthesized into one verdict. | The artifact will affect every future session (a new skill, agent, hook, config) or an architectural decision that's hard to reverse. |
| [`/first-principles`](docs/first-principles.md) | First-principles reasoning protocol (the "Idiot Index" method) — decompose to irreducibles, sort Laws from Defaults, find the true floor, rebuild upward. | A cost, architecture, or plan smells like "that's just how it's done" and you want the real floor. |
| [`agent-prompt-engineering`](docs/agent-prompt-engineering.md) | The general-purpose tool for any moment a prompt needs to be precise — new phases, handoffs to another instance, audit swarms, overnight builds — via a 7-layer formula plus a dispatch decision tree. | The work is known and it has to be said exactly right — especially anything running in another session. |
| [`/make-it-exist`](docs/make-it-exist.md) | Ships a project skeleton from a locked plan — structure, stubs, `.gitignore`, security gates, first commit — with implementation explicitly deferred. | Planning is done and you want the artifact to exist before you build it out. |
| [`/retro`](docs/retro-and-restart.md) | An under-2-minute end-of-session retrospective — 3 questions + instance observations, appended to a project-local `workflow-evolution.md`. | Wrapping a significant session and you don't want the lessons to evaporate. |
| [`/restart`](docs/retro-and-restart.md) | Finds dead/crashed Claude Code sessions by their last messages and hands back paste-ready `claude --resume` commands. | You crashed, rebooted, or lost track of which terminal was which. |

(The two `chris-starter-tools` skills — `scaffold-project` and `open-work` — have [their own guide](docs/starter-tools.md).)

### The six agents

Skills dispatch these automatically, but every one is **also directly usable** — mention one by name (type `@agent-` and pick it from the typeahead, e.g. `@agent-chris-workflow:red-team-reviewer`) or just ask Claude to dispatch it. Full guide with a which-one-do-I-pick table: [docs/agents.md](docs/agents.md).

| Agent | Lens |
|---|---|
| `claude-code-design-reviewer` | Platform truth — does this skill/agent/hook/config actually work the way Claude Code works? |
| `longevity-reviewer` | Will you actually still use this in 6 months, or will it rot and get bypassed? |
| `red-team-reviewer` | Adversarial what-am-I-missing — hidden assumptions, failure modes, silent-failure paths. |
| `first-principles-reviewer` | Whole-approach-wrong — is this thing even the right machine for the job? Three modes (REVIEW / RESEARCH / interactive PERSONA). |
| `external-contribution-reviewer` | How will this land with an external recipient — tone, evidence discipline, etiquette — for anything you're about to post publicly. |
| `prose-reviewer` | Independent editorial review of prose — tighter, clearer, more impactful; optionally enforces a voice file. |

### When to use `/rev` vs `/gauntlet`

Match the review to the blast radius. **`/rev`** is for routine work — code changes, refactors, plans — where the damage of a miss is bounded to the current project. **`/gauntlet`** is for anything a future session will execute unsupervised (skills, agents, hooks, configs) or an architectural direction that's expensive to reverse. When in doubt: if it'll only run inside the current pipeline, `/rev`; if it'll follow you around for a year, `/gauntlet`.

---

## The flagship workflow

The kit's tools chain into one loop worth knowing on day one: **plan with `/first-principles`** (it pressure-tests the approach and writes a `### Floor Contract` — the irreducible job, the Laws honored, the Defaults rejected — into your plan) → **build** → **`/rev` the diff**, whose drift check automatically asks whether the build re-imported a Default the contract rejected. The drift check only has something to enforce if a contract exists — **which means it depends on running `/first-principles` at planning or spec time.** No contract, no cost: the check reports "none in scope" and moves on.

The full first-principles system (the SPAR/SOLVE modes, the reviewer agent's three modes including the `claude --agent` planning-persona, Floor Contracts, the reps log) is documented in [docs/first-principles.md](docs/first-principles.md), and the rest of the kit's chained workflows, learning order, and FAQ live in [docs/tips-and-faq.md](docs/tips-and-faq.md).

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

To uninstall instead: `/plugin uninstall chris-workflow@chris-tools` (and `/plugin marketplace remove chris-tools` to drop the marketplace entirely).

---

## Related tools

- **browser-harness** — direct browser control via the Chrome DevTools Protocol (connects to your already-running Chrome). It's a separate, third-party project, so install it from its own upstream repo rather than from here: **<https://github.com/browser-use/browser-harness>** (follow that repo's own install instructions).

---

## More to come

This marketplace is a starting set — more workflow tools may be added over time. Update with the commands above to pick them up.

---

_Built by Chris ([@Adapt2Survibe](https://github.com/Adapt2Survibe)). The skills are general-purpose — they refer to "the user," so they work for anyone who installs them._
