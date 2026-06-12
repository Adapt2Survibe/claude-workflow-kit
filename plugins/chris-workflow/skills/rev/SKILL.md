---
name: rev
description: Post-build review router. Use when the user says /rev, /rev code, /rev plan, or /rev agent. Auto-detects mode from git diff if no mode keyword present. Routes to existing review skills and agents — compound-engineering persona reviewers (ce-code-review, ce-doc-review), pr-review-toolkit:silent-failure-hunter, and plugin-dev:skill-reviewer — which handle their own confidence gating and severity scales.
metadata:
  type: user
---

# /rev — Post-Build Review Router

You are running a structured post-build review. Your job is to figure out what was built, then route to the right review tools. You do NOT implement review logic — you delegate to existing skills and agents that already handle confidence gating, deduplication, and severity scales.

Every mode follows the same pattern: load an existing skill for the heavy lifting, optionally dispatch one specialist for the gap that skill doesn't cover.

> **Requires companion plugins (install these first).** `/rev` is a router — it does NOT bundle its reviewers. It dispatches to three other plugins that must be installed separately: **`compound-engineering`** (`EveryInc/compound-engineering-plugin`), **`pr-review-toolkit`**, and **`plugin-dev`** (both from `anthropics/claude-plugins-official`). Without them, `/rev` runs its mode detection and then reports which reviewer id didn't resolve — it won't crash, but it can't review until the companion plugins are present. See the kit's README for the exact install commands.

## Dependencies

`/rev` does not own the review logic — it dispatches four cross-plugin targets it does not control. If one is renamed or its plugin is removed, the only signal (before this manifest existed) was a runtime failure mid-dispatch. The **id** is the stable primary key. The on-disk install path is version-rotated — it sits under `plugins/cache/<plugin>/<version>/` and rotates on every plugin update — so this table gives a **version-proof `find` command** to locate each target's current file rather than a hard-coded path. Never hard-code or probe a fixed install path anywhere.

| Id | Type | Used by | Owning plugin | Locate the current file (version-proof) |
|---|---|---|---|---|
| `compound-engineering:ce-code-review` | skill | Code mode | compound-engineering | `find ~/.claude/plugins -path '*compound-engineering*/skills/ce-code-review/SKILL.md'` |
| `compound-engineering:ce-doc-review` | skill | Plan + Agent mode | compound-engineering | `find ~/.claude/plugins -path '*compound-engineering*/skills/ce-doc-review/SKILL.md'` |
| `pr-review-toolkit:silent-failure-hunter` | agent | Code mode | pr-review-toolkit | `find ~/.claude/plugins -path '*pr-review-toolkit*/agents/silent-failure-hunter.md'` |
| `plugin-dev:skill-reviewer` | agent | Agent mode | plugin-dev | `find ~/.claude/plugins -path '*plugin-dev*/agents/skill-reviewer.md'` |
| `chris-workflow:first-principles-reviewer` | agent | Floor-contract drift check (all modes) | chris-workflow (this plugin — bundled) | `find ~/.claude/plugins -path '*chris-workflow*/agents/first-principles-reviewer.md'` |

When a delegated target IS renamed, update this table AND the mode body that dispatches it — two edit sites, both required. (History: compound-engineering renamed `ce-code-review` / `ce-doc-review` on 2026-06-03; the rename surfaced only as a runtime failure — which this manifest + the dispatch-failure handling below exist to turn into a self-diagnosing message instead.)

## Step 1: Determine the mode

Check if the user specified a mode in the arguments:

- `/rev code [args]` → **Code mode.** Everything after `code` is passed through.
- `/rev plan [args]` → **Plan mode.** Everything after `plan` is passed through.
- `/rev agent [args]` → **Agent mode.** Everything after `agent` is passed through.

If no mode keyword is present (`/rev` by itself or `/rev` with only pass-through args like `mode:report-only`), **auto-detect from the git diff:**

1. Run `git diff --name-only` (unstaged) and `git diff --cached --name-only` (staged) to see what changed.
2. If the working tree is clean, apply the Scope Fallback (see below) to get the diff file list.
3. Classify the changed files (`git diff` lists **repo-relative** paths — match against those, not absolute paths):
   - **Code files** → `.py`, `.js`, `.ts`, `.sh`, `.bash` files, or files in `scripts/`, `lib/`, `tests/`
   - **Plan files** → files in `docs/superpowers/plans/`, `docs/brainstorms/`, `docs/superpowers/specs/`, OR any `open-work/**/spec.md` or `open-work/**/plan.md`, OR a bare `spec.md` / `plan.md`
   - **Agent files** → skill/agent definitions: a `SKILL.md` under a `skills/` tree, or an agent `.md` under an `agents/` tree. Because diff paths are repo-relative, match the forms they actually take: `.claude/agents/*.md`, `.claude/skills/*/SKILL.md` (project-level), and — when `/rev` runs inside the `~/.claude` repo itself — `agents/*.md`, `skills/*/SKILL.md`, `plugins/local/*/skills/**/SKILL.md`. If the user passes an explicit path to a personal skill/agent (e.g. `~/.claude/skills/foo/SKILL.md`), classify it as an agent file directly.
4. If all changed files are one type → use that mode.
5. If mixed types → ask the user: "I see changes to both [types]. Which should I review? (code / plan / agent)"
6. If NO changed file matches any bucket → don't guess and don't stall. Ask the user: "I couldn't classify the changed files ([list the actual files here]) as code / plan / agent. Which mode? (code / plan / agent)"

## Scope Fallback

When the working tree is clean and you need to determine what to review:

1. **Branch is NOT main** → `git diff main...HEAD --name-only` (all changes on this branch vs. main)
2. **Branch IS main** → Show the last commit: run `git log -1 --oneline` and `git diff HEAD~1 --name-only`. Ask the user: "Review this commit? [subject line] ([N] files changed)"
3. **No changes found** → Tell the user: "Nothing to review. Working tree is clean and no recent changes detected."

## Step 2: Execute the mode

### When a delegated target fails to resolve

Each mode below dispatches one or more of the cross-plugin targets in ## Dependencies. If any `Skill(...)` or `Agent(...)` dispatch errors because its id no longer resolves (unknown-skill / unknown-subagent_type), do NOT swallow it and do NOT silently substitute another reviewer. Instead:

1. STOP that mode.
2. Tell the user: "/rev <mode> couldn't dispatch `<id>` — it didn't resolve, likely renamed or its plugin was removed. Locate the current file with the `find` command in the ## Dependencies table, then update BOTH the ## Dependencies table AND the <mode> body to the new id."
3. Don't present a partial run as a complete review — a missing reviewer means the mode's coverage is incomplete; say so explicitly.

This dispatch-failure handling, plus the ## Dependencies manifest, is the v1 fix for the silent skill-rename rot: it turns a silent runtime failure into a self-diagnosing message. (A pre-dispatch filesystem probe — catching a rename *before* the wasted dispatch — was considered and deferred to a followup; the catch-and-diagnose path here covers all failure modes, just post-hoc.)

### Code Mode

1. Tell the user: "Running code review: loading ce-code-review + dispatching silent-failure-hunter."

2. Load the `compound-engineering:ce-code-review` skill, passing through all arguments after the mode keyword.

   Example: if the user typed `/rev code mode:report-only`, load the skill with arguments `mode:report-only`.
   If the user typed just `/rev code` or mode was auto-detected, load the skill with no arguments (it auto-scopes from git diff).

3. While ce-code-review is running (or after it completes), dispatch the `pr-review-toolkit:silent-failure-hunter` agent on the same diff scope. Use the Agent tool:

   ```
   Agent({
     description: "Silent failure review of recent changes",
     subagent_type: "pr-review-toolkit:silent-failure-hunter",
     prompt: "Review the recent code changes in this project for silent failures, inadequate error handling, and inappropriate fallback behavior. Focus on: swallowed exceptions (except: pass or bare except), catch blocks that log but don't re-raise, fallback values that hide failures, and error paths that silently degrade. Focus on the languages actually present in the diff scope (infer from the changed files' extensions) and apply those languages' error-handling idioms. Report only findings specific to the recent changes, not the entire codebase."
   })
   ```

4. After both complete, present ce-code-review's verdict and findings as-is.

5. Present silent-failure-hunter's findings as their OWN separate section — never merged into ce-code-review's (see Rules). Within that separate section, list the findings unique to this scan; if some overlap ones ce-code-review already reported, don't re-list them inline — append a one-line count so nothing is silently dropped:

   ```
   ## Silent Failure Findings (separate scan — items not already covered by ce-code-review above)
   [list the findings unique to this scan]
   (N silent-failure findings overlapped ce-code-review's and are not repeated here.)
   ```

   Omit the overlap line when N is 0. If the scan surfaced nothing beyond ce-code-review: "Silent failure scan: clean. No additional findings beyond ce-code-review."

6. If the project keeps an `agent-log.md` (see Agent Logging below), log the silent-failure-hunter dispatch there (ce-code-review handles its own logging).

### Plan Mode

1. Tell the user: "Running plan review: loading ce-doc-review."

2. Load the `compound-engineering:ce-doc-review` skill, passing through all arguments after the mode keyword.

   Example: if the user typed `/rev plan docs/superpowers/plans/some-plan.md`, load the skill with arguments `docs/superpowers/plans/some-plan.md`.
   If the user typed just `/rev plan` or mode was auto-detected, load the skill with no arguments (it finds the most recent plan).

3. That's it. ce-doc-review handles everything: persona selection, dispatch, confidence gating, dedup, presentation, and refinement loop.

4. Logging: ce-doc-review logs its own persona dispatches per its conventions. Plan Mode dispatches no agents directly itself — but the floor-contract drift check (below) can fire in any mode, including this one; when it does, log that dispatch at the /rev level (if the project keeps an agent-log.md).

### Agent Mode

1. Tell the user: "Running agent review: loading ce-doc-review (headless) + dispatching skill-reviewer."

2. Identify the agent/skill file path. Check the git diff for `.md` files in `.claude/agents/`, `.claude/skills/`, or `~/.claude/plugins/local/*/skills/`. If multiple files match, use the most recently modified one. If the user passed a path in the arguments, use that instead.

3. Load the `compound-engineering:ce-doc-review` skill in headless mode with the agent file path:

   Pass arguments: `[agent-file-path] mode:headless`

   Example: `Skill("compound-engineering:ce-doc-review", ".claude/agents/prose-reviewer.md mode:headless")`

4. In parallel, dispatch the `plugin-dev:skill-reviewer` agent on the same file:

   ```
   Agent({
     description: "Skill/agent structural review",
     subagent_type: "plugin-dev:skill-reviewer",
     prompt: "Review the skill/agent definition at [agent-file-path]. Check: frontmatter structure and required fields, description quality and triggering effectiveness, word count and content organization, progressive disclosure implementation, and adherence to skill-creator best practices. Provide specific recommendations for improvement."
   })
   ```

5. Present ce-doc-review's output first under a header:

   ```
   ## Document Review (coherence, feasibility, conditional personas)
   [ce-doc-review output]
   ```

6. Present skill-reviewer's output as a separate section:

   ```
   ## Skill Structure Review
   [skill-reviewer output]
   ```

7. If the project keeps an `agent-log.md` (see Agent Logging below), log the skill-reviewer dispatch there (ce-doc-review handles its own logging).

## Floor-contract drift check (all modes)

Runs in every mode, alongside the mode's primary review. It is contract-gated: no contract in scope → one status line, zero dispatches, zero cost. (Floor contracts are written by the `first-principles` skill, bundled in this plugin; if you've never run it, this check will simply report "none in scope".)

1. **Find candidate contracts.** Search the diff-scope files plus the repo's `open-work/` and `docs/` trees for the literal heading `### Floor Contract` — with existence guards so missing dirs don't spray stderr: `[ -d open-work ] && grep -rln '### Floor Contract' open-work/`; same pattern for `docs/`; plus a grep over the diff'd files themselves. (Contracts are machine-written by the first-principles skill into plans and open-work READMEs — those trees are where they're *supposed* to live; a contract pasted elsewhere is invisible to this check, which is accepted.)

2. **Discard template matches.** A match is a LIVE contract only if its fields are filled — the lines under the heading carry real content, not the template's `<one sentence>` / `<list>` placeholders — and it sits in rendered prose, not inside a code fence. Matches inside the first-principles skill or agent files, or in docs *quoting* the template, are not contracts. This test is mechanical: placeholder angle-brackets = template, skip it.

3. **Judge scope structurally first.** A contract governs the diff when the diff touches files belonging to the same open-work item or the build that the contract's plan describes — prefer that structural match over interpretive target-reading. Where only the `<target>` line is available, be honest, not generous: a contract for feature A does not govern feature B's adjacent diff. No live contract in scope → report `Floor-contract check: none in scope` and move on.

4. **Contract in scope → dispatch** the `chris-workflow:first-principles-reviewer` agent with a prompt opening `MODE: REVIEW`, containing the contract block verbatim and the diff scope, scoped explicitly: "Check this diff against this floor contract ONLY — were rejected Defaults re-imported without justification, and were the Laws honored? Drift report, not a full first-principles review. If the diff consistently builds a different shape than the contract describes, report 'contract appears stale — build pivoted' as a single finding instead of itemizing every delta as drift. Artifact read-only." Present its findings as their own section (`## Floor-Contract Drift`), never merged into the mode's primary output. Log the dispatch per Agent Logging below. The agent self-appends a reps-log entry (`Source: dispatched`) — expected.

5. **If the dispatch fails to resolve,** apply the same handling as "When a delegated target fails to resolve" above: stop the check, tell the user (`first-principles-reviewer` is bundled in this plugin — locate it via the Dependencies-table find command), and don't present the run's coverage as complete.

## Agent Logging

**Only if the project keeps an `agent-log.md` dispatch log.** Many projects don't — check for an existing `agent-log.md` in the project root first; if there isn't one, skip this section entirely (don't create the file or the convention). When one exists, after every agent dispatch from this skill, append an entry in this format:

```markdown
## YYYY-MM-DD HH:MM | /rev [mode] — [brief description]
- **Project:** [current project name from working directory]
- **Agent type:** [exact agent type dispatched]
- **Purpose:** Post-build review dispatch via /rev skill. [mode] mode.
- **Specialized agent available:** YES → [agent name]
- **Task category:** Post-Build Review
- **Outcome:** [completed/failed — update after dispatch returns]
- **Files/scope:** [what files or diff scope the agent reviewed]
- **Notes:** Dispatched by /rev skill. [any relevant context]
```

Only log agent DISPATCHES (silent-failure-hunter, skill-reviewer, first-principles-reviewer when the drift check fires). Skill INVOCATIONS (ce-code-review, ce-doc-review) are logged by those skills' own conventions.

## Escalation: when to use /gauntlet instead

`/rev` is for routine code review — single-agent persona routing, bounded blast radius. If the diff includes a new skill, agent, hook, MCP config, or settings.json change — any artifact whose blast radius extends to "every future Claude Code session" — escalate to `/gauntlet` instead.

Single-agent persona routing won't catch regressions that only surface when the artifact is invoked autonomously by future sessions. The 3-reviewer wall (design-truth + longevity + red-team) will. See the cost-stratified review ladder in the `gauntlet` skill for the full tier framing.

Quick rule: if the change being reviewed will be executed by some future session you can't predict, use `/gauntlet`. If it'll only be executed by the current build pipeline or a one-shot script run, `/rev` is right.

## Rules

- **Don't skip mode detection.** Even if the mode seems obvious, run through the detection logic. The whole point of this skill is consistency.
- **Don't add extra reviewers.** The agent lists per mode were chosen deliberately. Don't dispatch coderabbit, feature-dev:code-reviewer, or other redundant reviewers "for good measure." (The floor-contract drift check is a first-class step of this skill, not an extra reviewer — it's contract-gated, it checks settled intent rather than relitigating it, and it costs nothing when no contract exists.)
- **Don't merge outputs across tools.** In code mode, present ce-code-review's output and silent-failure-hunter's output as separate sections. In agent mode, present ce-doc-review's output and skill-reviewer's output as separate sections. Don't interleave one tool's findings into another's or reformat them into a shared list. (Collapsing overlaps into a one-line count *within* silent-failure-hunter's own separate section — Code Mode step 5 — is not merging: the sections stay distinct, and the count keeps the trim from silently dropping a finding.)
- **Don't run tests.** This skill is for review, not verification. Tests should already pass before `/rev` is invoked.
- **Pass through arguments faithfully.** If the user typed `/rev code mode:autofix`, the `mode:autofix` goes to ce-code-review verbatim. Don't interpret, filter, or modify pass-through arguments.
