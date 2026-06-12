---
name: make-it-exist
description: "Ship a project skeleton from a locked plan: directory structure + stubs + symlinks + git commit, with implementation explicitly deferred. Use when the user says /make-it-exist, 'make it exist,' 'let's make it real,' 'enough planning ship it,' or after a long planning conversation has produced a clear shape and the user signals they want the artifact in the world. Walks the user's Purpose → Shape → Structure → Goal sequence as a checklist; refuses to write implementation logic, install dependencies, modify shell config, create remotes, or make architectural decisions the user hasn't already made; ends with a strict 'exists' verification per surface type. This skill does NOT fire when the user asks for implementation or working features ('build the feature,' 'implement X,' 'make it work') — those route to a different workflow."
---

# /make-it-exist — Ship the skeleton

**Locked sequence:** Purpose → Shape → Structure → Goal. Each stage informs the next. Purpose seeds shape; shape constrains structure; goal verifies. Goal goes last because it's the verifier, not the seed.

**Locked terminology:** "Make it exist" is the phrase. Not "scaffold," not "stub out," not "MVP." Make it exist.

**Sister skill:**
- `/retro` after the skeleton verifies (after Step 8), not after the implementation lands.

**Canonical example throughout this file:** a "Vault" project (a personal knowledge base). When you see vault-librarian, slash commands at `~/.claude/commands/`, or two-vault structure as examples, those are one concrete instance, not generic templates. Adapt the shape to the project at hand.

---

## Step 0: Gate check (mandatory)

Before you do anything, confirm you're in the right tool. If any of the following is true, stop and route elsewhere:

- **No `plan.md` exists.** This skill ships from a `plan.md` specifically. If you don't have one yet, write the plan.md first — by hand, or distilled from whatever foundation/brainstorm doc you have. plan.md is what this skill ships from.
- **The plan is fuzzy OR contains unresolved architectural forks.** If you can't name the Purpose in one sentence, the Shape in one paragraph, and the Structure as a directory tree, the plan needs more work first. ALSO: scan the Structure tree for OR/EITHER/TBD/decide-later markers (e.g., "sqlite-vec OR Qdrant"). If any architectural fork exists in Structure, resolve it in the plan before scaffolding. The Refuse-to-do list will block you from picking unilaterally mid-build.
- **The user asked for implementation, not skeleton.** Phrases like "build the feature," "make it work," "implement X" mean they want working code. This skill explicitly refuses to write implementation logic. Hand off to a different workflow.
- **The work is fewer than 5 files AND has no surfaces (no slash commands, no CLI, no module to import) AND no new git repo needed.** A small change doesn't need this skill's ceremony. Just do the edit. If unsure, ask.

If the gate clears, proceed.

---

## Step 1: Lock the four-tuple

State the four-tuple discipline, then confirm each stage explicitly with the user before proceeding: the user articulates Purpose → Shape → Structure → Goal in their own words; you echo each back to confirm; lock in before stacking.

**Purpose** — Why this should exist at all. The problem it answers, the workflow phase it serves. One sentence, not a paragraph.

> Vault example: "Vault exists because the user forgets things and wants a sourced personal Wikipedia they can recall from."

**Shape** — The broad form that creates the function. Form creates function. What surfaces will the user (or other users, or other systems) touch? Slash commands? CLI? Web UI? MCP tools? File watcher?

> Vault example: "Filesystem-backed second brain with two physically isolated vaults; an MCP server provides semantic search; seven personal slash commands plus deferred company commands; agent personas (Scribe, Surgeon, Scout) handle ingest, synthesis, audit."

**Structure** — The components arranged inside the shape. The directory tree. The pieces that hold the shape up.

> Vault example:
> ```
> vault/
> ├── vault-personal/        data, gitignored
> ├── vault-company/         data, gitignored
> ├── vault-librarian/       MCP server, Python package
> ├── agents/                agent persona placeholders
> ├── slash-commands/        source-of-truth files
> ├── plan.md                locked phases
> ├── README.md              orientation
> └── .gitignore             excludes data dirs
> ```

**Goal** — The desired end state. A goal is the recognizable end state, not the activity. Answer: how will we know this exists? What does `git status` look like? What can be invoked? What is explicitly deferred?

> Vault example: "Goal = single git commit on main, working tree clean, all 7 personal slash commands callable from `~/.claude/commands/`, vault-librarian skeleton importable as a Python package, agent placeholders documenting open questions, plan.md locked. Implementation of every component explicitly deferred."

Confirm the four-tuple back to the user in three to five lines max. If they correct any, update and re-confirm. If a correction propagates upstream (e.g., Shape change invalidates Structure), re-derive the downstream stages before locking. Lock in before stacking.

---

## Step 2: Inventory the deferral

Enumerate what's in-scope-for-scaffold vs out-of-scope-deferred — two columns, two lists.

Build a two-column inventory:

| In-scope (scaffold now) | Out-of-scope (defer) |
|---|---|
| Directory structure | Implementation logic in any function |
| README.md (orientation) | Agent prompts that need design decisions |
| .gitignore (canonical, see Step 5) | Architectural choices not yet made by the user |
| Config templates (`config.example.yaml`) | Tests, CI/CD, deploy pipelines |
| Plan.md (locked) | Cron schedules, daemons, services |
| Stub files with docstrings naming what they will do | Helper scripts that automate not-yet-real workflows |
| Slash command source-of-truth files | Real data, secrets, fixtures |
| Symlinks wiring source to live surface | Database schemas with real tables |
| Pre-commit hooks (gitleaks + PII scanner) | Anything the user explicitly said "don't build yet" |

For each component on the right, write a placeholder (`<thing>.md` or stub `<thing>.py` with docstring) that names:
1. What it will be
2. Why it's deferred
3. The open design questions to resolve in its eventual session
4. **For security-relevant components** (anything that will touch credentials, PII, third-party APIs, or user-facing endpoints): a "Security questions to resolve" bullet covering auth model, data sensitivity, trust boundary. This frames security from the start of the next session instead of bolting it on after.

Placeholders are not laziness. They are the design briefs for the next session. They prevent cargo-culting and false starts.

---

## Step 3: Confirm prereqs (one parallel batch)

Run these in parallel before any creation, in one tool call block:

- `git config --global user.name` and `user.email` — confirm git identity exists
- `which gitleaks` — verify secret scanner installed; if missing, **stop and ask the user to install** (`brew install gitleaks`). Don't auto-install system packages — ask the user first.
- `which pre-commit` — same; if missing, stop and ask
- **`which detect-secrets`** *(v2.1 micro-fix)* — required for PII scanning per Step 4 #5 / Step 6 #3; if missing, stop and ask the user to install (`brew install detect-secrets` or `pipx install detect-secrets`)
- `ls ~/.claude/commands/` AND `ls ~/.claude/agents/` (if your shape includes either) — list contents and check against your planned names. **On any naming collision with an existing file, hard-stop and require explicit confirmation from the user showing the existing target's resolved path.** Overwriting a slash command silently hijacks its trigger phrases; treat as equivalent to modifying production behavior.

If any prereq is missing or any collision is detected, stop and ask. Don't proceed.

---

## Step 4: Security checklist gate (mandatory before any commit)

Before the first commit, verify ALL of these before proceeding to Step 5. If any item fails, stop and resolve before scaffolding. The skeleton's first commit IS the point where these rules apply.

1. **gitleaks installed** (verified in Step 3)
2. **pre-commit installed** (verified in Step 3)
3. **Keychain audit:** `grep -E 'API_KEY|TOKEN|SECRET|PASSWORD' ~/.zshrc ~/.zprofile 2>/dev/null` returns empty (or only comments). If plaintext keys are found, stop and route the user to move them to macOS Keychain before scaffolding.
4. **Env-var convention asserted:** README and config templates (Step 5) reference secrets ONLY via env var names (e.g., `${OPENAI_API_KEY}`), never literal values
5. **PII pre-commit scanning planned:** the `.pre-commit-config.yaml` template (Step 5) will include both gitleaks AND a PII scanner — `detect-secrets` with PII plugin OR a custom regex hook for phone/email/address/bar-number patterns. PII scanning is mandatory here, not optional.
6. **Canonical .gitignore planned:** template (Step 5) covers all 6 global categories — secrets/keys, env files, PII files, generated outputs, cache dirs, OS junk

---

## Step 5: Build the skeleton (one parallel batch)

Build everything at once in one parallel write batch. Sequential file-by-file is friction; this work is independent across files.

Order of operations within the batch:
1. **mkdir -p** the entire directory tree in one command.
2. **Write every file** in parallel via the Write tool: README.md, .gitignore (canonical, see below), .pre-commit-config.yaml (with gitleaks + PII scanner), plan.md (if not already present), all stubs, all placeholders, all config templates, all slash command source-of-truth files.
3. After the batch completes, verify the tree on disk matches what you intended.

### Canonical `.gitignore` (six required categories)

The `.gitignore` MUST cover all six global categories. Use this base template, expanded per project:

```
# Secrets / keys
.env
.env.*
!.env.example
*.key
*.pem
*.p12
secrets/
credentials.json

# PII files (project-specific; expand to fit the project's data shape)
prospects*.csv
*-pii.json
*-leads.csv
*-bar-numbers.csv

# Generated outputs
dist/
build/
*.egg-info/

# Cache dirs
__pycache__/
*.pyc
.pytest_cache/
.ruff_cache/
node_modules/
.cache/

# OS junk
.DS_Store
Thumbs.db
*.swp
```

### Module-importability per language

For language-specific scaffolds, ensure the project's native build/import command succeeds against the empty skeleton:

| Language | Required scaffold | Verify command (Step 8 #2) |
|---|---|---|
| Python | `__init__.py` in every package dir (incl. `tests/`) | `python -c "import <package>"` returns without error |
| TypeScript | `package.json` + `tsconfig.json` (even if minimal) | `npx tsc --noEmit` returns without error |
| JavaScript | `package.json` + entry file | `node -e "require('./')"` returns without error |
| Go | `go.mod` with module path matching project name; `cmd/<name>/main.go` for CLIs | `go build ./...` returns without error |
| Rust | `Cargo.toml` + `src/lib.rs` (lib) or `src/main.rs` (bin) | `cargo check` returns without error |
| Ruby | `Gemfile` + gem skeleton | `ruby -rbundler/setup -e ''` returns without error |
| Other languages | Ask the user which build/import command verifies module-importability |

For slash commands or shell-installable surfaces, do the path rewrites here too. If the source-of-truth files reference paths from a draft, rewrite them to the actual project paths before writing.

---

## Step 6: Wire the live surfaces (sequential, deliberate)

After the parallel batch, do these sequentially because they depend on each other:

1. **`git init -b main`** in the project root. Use `-b main` explicitly so the default branch matches the user's GitHub convention. (If running inside an existing git repo, do not run `git init` again — ask the user how to handle the nested case.)
2. **`pre-commit install --install-hooks`** to wire git hooks AND pre-fetch hook environments. The `--install-hooks` flag avoids first-commit network stalls when hook repos haven't been cloned yet.
3. **Manual security sweep** before first commit:
   - `gitleaks detect --source . --no-banner` on the working tree. Should report "no leaks found."
   - PII sweep using the same tool installed in Step 5 (e.g., `detect-secrets scan` with PII plugin).
   - If either reports findings, stop and fix.
4. **Symlinks**, if applicable. For each `slash-commands/<name>.md` (or `agents/<name>.md`):
   - **Pre-check:** `test -e ~/.claude/commands/<name>.md`. If exists, hard-stop and require confirmation from the user showing the existing target. Never overwrite without explicit approval.
   - **If clear:** `ln -s` with absolute path target so the symlink survives moves.
5. **Smoke test surfaces per surface type** (definitions in Step 8 condition 2). Don't skip.

---

## Step 7: Commit (the artifact becomes real here)

Per the user's CLAUDE.md, stage files BY NAME, not with `git add .` or `git add -A`. The reason is to prevent accidentally staging a secret or large binary that slipped past `.gitignore`. Stage by top-level path:

```
git add .gitignore .pre-commit-config.yaml README.md plan.md <other-top-level-paths>
```

This is **directory-level protection** that trusts gitignore to filter within the subtree. If you suspect any subtree contains secrets, generated artifacts, or anything not on the intended-tracking list, stage individual files instead and review each.

Run `git status` after staging to verify what's about to commit. If anything surprising appears, stop and inspect.

Commit with HEREDOC and the user's commit conventions:

Use a "chore: scaffold X project structure" message, with a body listing what was scaffolded vs what was deferred.

---

## Step 8: Verify "exists" (the strict test, mandatory)

A scaffold exists if and only if all conditions hold. Run them as a checklist and report each result back to the user explicitly:

1. **`git status` is clean AND post-commit gitleaks is clean.**
   - `git status` shows working tree clean, nothing to commit
   - `gitleaks detect --source . --no-banner --log-opts='-1'` against the committed HEAD (not just working tree) reports no leaks. This catches cases where the pre-commit hook was misconfigured or skipped via a path that bypasses hooks.
   - If either fails: you committed something the gitignore didn't catch, OR the pre-commit hook didn't fire. Investigate before declaring exists.

2. **All user-facing surfaces are callable per their type:**
   - **Slash command:** symlink resolves (`ls -la ~/.claude/commands/<name>.md` shows target), YAML frontmatter parses, body has >0 lines describing intent
   - **CLI entry point:** `<command> --help` exits 0
   - **Code module (Python/JS/TS/Go/Rust/Ruby):** the language's import/build command per Step 5 table returns without error
   - **MCP tool:** registered in the server's tool registry (or list-from-registry check passes), not just declared in a file
   - **REST endpoint:** route is registered in the router config, even if the handler raises NotImplementedError
   - **Web app (Next.js, Astro, etc.):** dev server config exists and references the entry file. `npm run dev` boot is acceptable as "pending" if dependencies aren't installed (which they aren't, per refuse-to-do).

3. **`.gitignore` actually catches what it should.** Verify by:
   - `git ls-files | grep -E '\.(env|key|pem|p12)$|\.DS_Store|node_modules|__pycache__|\.pyc$|prospects.*\.csv$'` returns empty (no offenders tracked)
   - `.gitignore` contains explicit entries for all 6 global categories from Step 4 #6

4. **All symlinks (or copies, if appropriate) wired and verified** — `ls -la` shows correct target paths, no broken links, no overwritten existing files.

5. **`plan.md` is locked and present at the project root.** A future maintainer should be able to open `plan.md` alone and know what was decided. plan.md — not a higher-level foundation doc — is what this skill ships from; if you only had a foundation doc, Step 0 should have had you produce the plan.md before scaffolding started.

6. **No file contains executed implementation logic, scoped by file category:**
   - **Code files (.py, .js, .ts, .rb, .go, .rs):** every executable code path raises `NotImplementedError` (or language equivalent) within 3 lines of the function signature. No business logic, no parsing, no I/O beyond opening config templates. If you find yourself writing a real algorithm in a code file, you crossed the line from "exist" to "complete."
   - **Prompt files (SKILL.md, agent prompts, README):** contain the invocation contract and design briefs only. No fully-specified outputs to hypothetical inputs, no example responses generated for cases the user didn't ask about. The natural-language sequencing/decision-logic IS the contract; that's allowed. Generated content masquerading as scaffolding is not.

### Conflict resolution: when verification contradicts purpose

If a Step 8 condition contradicts a Step 1 purpose/shape statement (e.g., goal says "single commit" but a multi-stack project naturally produced two), **stop and escalate to the user with both framings.** Don't silently honor goal at purpose's expense or vice versa. Show both, ask which wins, document the resolution in the commit body.

If any condition fails, the scaffold is incomplete, not scaffolded. Fix and re-verify.

---

## Step 9: Hand back

Report to the user in 5-7 lines max:

- One line: what was built (the shape, in one phrase)
- One line: what was explicitly deferred (the placeholders)
- One line: what to test right now to confirm it works (a specific surface, a specific command)
- One line: what the next brainstorm-plan-build session should design first
- One line: memory pointer added to your project-memory file (e.g. `~/.claude/projects/<encoded-project-path>/memory/project_<name>.md`), if you keep one, per your memory convention
- (Optional) One line on anything surprising in the build

Don't ship a wall of text summarizing the skill's own steps. The user already knows what `/make-it-exist` does. They need the delta: what's new on disk and what to do next.

---

## Refuse to do

This list is non-negotiable. If a step in your build process matches anything below, stop and ask before proceeding.

- **Do not write implementation logic** (function bodies, real algorithms, data processing, API handlers). Stubs with docstrings only.
- **Do not run** `npm install`, `pip install`, `bundle install`, `cargo build` (with deps), `go mod download`, or any dependency fetching. List dependencies in config files (pyproject.toml, package.json, Gemfile, Cargo.toml) but don't install them. Installing happens in the implementation session.
- **Do not auto-install system packages** (`brew install`, `apt install`, `port install`). If a prereq is missing, stop and ask the user to install it. System-package install is user-state mutation that requires the user's explicit consent.
- **Do not modify `~/.zshrc`, `~/.zprofile`, environment variables, shell aliases, or macOS Keychain entries.** Required env vars are documented in README; Keychain setup is the user's manual step. Never silently mutate user environment to "satisfy" a security gate.
- **Do not write tests, CI/CD configs, or deploy scripts.** All three assume a running system. The skeleton has no running system.
- **Do not auto-deploy or push to remote.** First commit is local-only. The user pushes manually when they're ready.
- **Do not run `git remote add`, create a GitHub repo (`gh repo create`), or pick the project name unilaterally.** All require explicit confirmation from the user. Use the name from the locked plan; don't infer from context.
- **Do not overwrite existing files at `~/.claude/commands/`, `~/.claude/agents/`, or any user-controlled config location.** On naming collision, hard-stop and require explicit confirmation from the user showing the existing target. Treat overwrite as equivalent to modifying production behavior.
- **Do not make architectural decisions the user hasn't explicitly made.** If the locked plan is silent on a choice (e.g., sqlite-vec vs Qdrant), write a config that supports either and a placeholder pointing at the relevant phase in the plan.md. Don't invent phase numbers; reference whatever the plan uses.
- **Do not include real data, fixtures, or seed content.** If a folder needs a placeholder for git to track an otherwise-empty dir, use an empty `.gitkeep` and document it as a placeholder.
- **Do not skip the verification checklist** (Step 8). The "exists" test is what distinguishes this skill from "I wrote some files." If verification fails, the skill is not done.
- **Do not write a walkthrough summary** of what the skill itself does in the final hand-back. The user can read the SKILL.md if they want to know.

---

## When this skill succeeds (signals to confirm)

- The user can open the directory and see the shape in under 5 seconds
- The first commit message reads "chore: scaffold X project structure" and the body honestly says what's deferred
- Within an hour of skeleton existence, the user is touching the artifact (testing a surface, opening a file, planning the first implementation session)
- A future maintainer (or a fresh agent picking this project up) can orient in under 5 minutes by reading README.md and plan.md
- Post-commit gitleaks is clean AND PII sweep is clean

## When this skill fails (signals to course-correct)

- The skeleton has a working feature that wasn't in the plan
- A placeholder file is empty (no docstring, no description of what it'll be)
- `git status` is dirty after the "commit" step
- A symlink overwrote an existing file at `~/.claude/commands/`
- The user has to ask "what does each of these files do?" after the skeleton lands
- The hand-back to the user is longer than 7 lines
- `brew install` ran without an explicit ask
- The .gitignore is missing one of the 6 global categories
- The skeleton is for a non-enumerated language and verification was hand-waved

If you notice any of these, stop and fix before declaring exists.
