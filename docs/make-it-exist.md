# /make-it-exist — ship the skeleton

[← Kit README](../README.md) · [All docs](README.md)

> Turns a locked `plan.md` into a real, committed project skeleton — directory tree, stub files, security gates, and a first git commit — while explicitly refusing to write any actual implementation.

## What it's really for

The bridge between "we've planned this thing to death" and "it's a real artifact on disk." After a long planning conversation has produced a clear shape, this makes the project *exist* as a verifiable skeleton — folders, stubs with docstrings, README, security scanning hooks, one clean commit — without anyone sneaking in real code. Every function raises `NotImplementedError`; every deferred piece gets a placeholder that doubles as a design brief for the next session. The run ends with a strict "does it actually exist" checklist, not a vibe.

Triggers: `/make-it-exist`, "make it exist," "let's make it real," "enough planning ship it."

## How a run goes

1. **Gate check** — it refuses to start without a `plan.md`, refuses if the plan has unresolved forks ("sqlite-vec OR Qdrant" — resolve those first; it won't pick for you), and refuses if you actually asked for *working* code (that routes elsewhere).
2. **Lock the four-tuple** — you articulate, it echoes back and locks: **Purpose** (one sentence: why this should exist) → **Shape** (the surfaces people touch) → **Structure** (the directory tree) → **Goal** (the recognizable end state — last, because it's the verifier, not the seed).
3. **Inventory the deferral** — what gets scaffolded now vs deferred, with each deferred piece getting a placeholder naming what it'll be, why it's deferred, and its open design questions (security-relevant pieces get auth/data-sensitivity/trust-boundary questions baked in).
4. **Prereqs + security gate** — git identity, `gitleaks`, `pre-commit`, `detect-secrets` must exist; it asks you to install any that are missing rather than installing system packages itself (macOS: `brew install gitleaks pre-commit detect-secrets`; other platforms: your package manager or `pipx install pre-commit detect-secrets` + your distro's gitleaks package). Plaintext API keys found in your shell config block the run until moved somewhere safe (the macOS Keychain, or your platform's secret store / environment management).
5. **Build + wire + commit** — the whole tree in one parallel write batch, then live surfaces wired sequentially (git init, hooks, symlinks — with hard stops on any name collision at `~/.claude/commands/`), then a commit staged by explicit path, never `git add -A`.
6. **Verify "exists"** — clean git status AND gitleaks-clean *committed HEAD*, every surface callable per its type (Python imports clean, CLIs exit 0 on `--help`, symlinks resolve), the `.gitignore` proven to actually catch offenders, and no implementation logic anywhere. Any failure = "incomplete, not scaffolded."
7. **Hand-back in 5–7 lines** — what was built, what was deferred, what to test right now, what to design next. (A longer hand-back is listed as a failure signal.)

## What it will never do

Install dependencies. Write tests, CI, or deploy scripts. Modify your shell config, env vars, or Keychain. Push to a remote or create a GitHub repo (the first commit is local-only — you push when ready). Add real data or fixtures. Pick a name the plan didn't pick. Overwrite an existing slash command. These are non-negotiable by design — the skill's contract is *make it exist, not make it work*.

## Tips

- Placeholders are the product, not laziness — they're the design briefs your next implementation session starts from.
- Run [`/retro`](retro-and-restart.md) after the skeleton verifies, not after implementation lands — that's the documented pairing.
- Too small for the ceremony? Under 5 files, no surfaces, no new repo → it tells you to just do the edit.
- If verification contradicts the locked purpose (goal said one commit, the project naturally made two), it stops and shows you both framings instead of silently picking.

## FAQ

**What do I actually get?** A committed repo on `main`: full tree, README, a six-category `.gitignore` (secrets, env, PII, generated outputs, caches, OS junk), pre-commit secret+PII scanning, `plan.md` at the root, stubs and design-brief placeholders, surfaces wired and callable. Zero working features.

**Why won't it write the code while it's at it?** The verification step literally checks that no file contains implementation logic — a working feature that wasn't in the plan is a *failure signal*. Implementation belongs to the next session, armed with the placeholders.

**No plan.md yet?** Write one first — by hand, or distilled from whatever brainstorm/foundation doc you have. The skill ships from `plan.md` specifically.

---

**Up next:** [scaffold-project — the lightweight sibling](starter-tools.md) · [/retro & /restart](retro-and-restart.md) · [/first-principles — pressure-test the plan first](first-principles.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
