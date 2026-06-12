# claude-workflow-kit

A small marketplace of [Claude Code](https://claude.com/claude-code) plugins — Chris's curated workflow skills, packaged so anyone can install them and pull updates.

It ships **two plugins**:

| Plugin | What it gives you |
|---|---|
| **`chris-workflow`** | Seven workflow skills + the six review agents they dispatch: surgical agent-prompt engineering, a post-build review router (`/rev`), the `/gauntlet` pre-install reviewer wall, an end-of-session `/retro`, crash/session recovery (`/restart`), ship-the-skeleton (`/make-it-exist`), and first-principles reasoning (`/first-principles` — the Idiot Index method). |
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

**Optional — the beginner starter skills.** If you'd also like `scaffold-project` + `open-work`, install the second plugin:

```
/plugin install chris-starter-tools@chris-tools
/reload-plugins
```

Skip `chris-starter-tools` if you already have your own project-scaffolding or to-do skills — `chris-workflow` doesn't depend on it.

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

`/gauntlet` needs none of these — it runs entirely on its bundled reviewers: three core lenses always, plus a bundled `first-principles-reviewer` fourth seat on architectural-direction targets. (A second optional fourth, the `claude-code-harness-architect` agent, fires on harness-change targets only if you've separately installed it; otherwise gauntlet runs its three-reviewer core and notes the missing lens.)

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
