---
name: scaffold-project
description: "Create a sensible starter folder for a new project or tool from a short idea. Use when the user says 'scaffold a project', 'start a new project', 'set up a new folder for', 'create a new tool', 'spin up a starter', or describes a small script/tool they want a home for. Asks 2-3 quick questions only if the idea is vague, then creates the folder, a README, a sensible minimal structure, an open-work/ tracker, and a .gitignore that excludes secrets and sensitive data. Asks before running git init; never inits silently. Verifies and reports exactly what it created."
---

# scaffold-project — Create a starter folder

Given a short project idea, create a clean starter folder the user can build in immediately. Keep it minimal and self-contained.

## Step 1: Get the essentials

If the idea already tells you what it is, the language/tool, and where it should live, just proceed. If anything is vague, ask up to 3 quick questions:

1. **What is it?** One line — what does this do?
2. **Language or tool?** (Python, Node, a shell script, plain folder, etc.)
3. **Where should it live?** Confirm a folder path and name.

Don't over-ask. One round of questions max, then build.

## Step 2: Create the folder and structure

Make the project folder, then a minimal structure that fits the kind of thing requested:

- **Python script/tool:** `main.py` (or a sensibly named entry file), `requirements.txt` (empty is fine).
- **Node tool:** `index.js` (or `index.ts`), a minimal `package.json`.
- **Shell script:** a single executable `*.sh` with a shebang.
- **Plain/unknown:** just the folder plus README and a `src/` dir.

Add only what the request implies. No extra abstractions, no boilerplate the user didn't ask for.

**Also seed deferred-work tracking.** Create an `open-work/` directory so the project can track to-dos from day one — this pairs with the `open-work` skill, which files items here later. Create exactly two things:

- `open-work/INDEX.md` with this exact content:
  ```markdown
  # Open Work

  To-dos and deferred work for this project. Each item has a folder under `open-work/`.

  | Item | Created | Status | Summary |
  |------|---------|--------|---------|
  ```
- `open-work/archive/` — an empty directory for closed-out items. Put an empty `.gitkeep` file inside it so the directory is tracked once the project is under git.

## Step 3: Write the supporting files

- **README.md** — title, a one-line purpose, and a "How to run" stub (e.g. `python main.py`, `node index.js`, `./script.sh`). Leave the steps as a clear placeholder if unknown.
- **.gitignore** — this keeps secrets and sensitive files out of version control. Exclude at minimum:
  ```
  # Secrets — never commit these
  .env
  .env.*
  *.key
  *.pem
  credentials*
  secrets/

  # Cache / OS junk
  __pycache__/
  node_modules/
  .DS_Store
  ```
  If the project will hold sensitive data files (for example, a CSV with personal info), add those specific paths here too. Don't blanket-ignore all data files — only the ones that shouldn't be tracked.

## Step 4: Git — ask first

Do NOT run `git init` automatically. After files exist, ask: "Want me to run `git init` in this folder?" Only init if the user says yes. (The .gitignore above means secrets stay out of any future commits.)

## Step 5: Verify and report

Confirm the folder tree on disk matches what you intended (`ls -la` the project root). If anything you meant to create is missing, create it and re-check. Report back in a few lines: the folder path, the files/dirs created (including `open-work/`), and the one command to run it. Note whether git was initialized.
