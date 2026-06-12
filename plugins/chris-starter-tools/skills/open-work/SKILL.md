---
name: open-work
description: Capture and track to-dos and deferred work inside the current project. Use whenever the user wants to save something for later — "track this", "add a to-do", "remind me to", "file this for later", "park this", "queue this up", "note this for later", "open-work item". Creates a dated folder under open-work/ with a README, adds a row to open-work/INDEX.md, and reports exactly what it made with a one-line undo. Files an item on a clear request, asks first if the request is ambiguous, and never writes silently.
allowed-tools: Read Glob Write Edit Bash(date *)
---

# open-work — capture and track deferred work

Turn "I should do X later" into a tracked item inside the project you're working in: one dated folder with a README, plus a row in a top-level index. Single project only — everything lives under `open-work/` in the current working directory.

## Act vs confirm — decide first
- **Clear request → file it, then report.** "track this", "add a to-do for X", "remind me to X", "file this for later" with an obvious item → run the pipeline and write immediately. The Step 6 report is the guard; don't ask "should I?" first.
- **Ambiguous or musing → confirm first.** A vague phrase ("maybe I should park that") or an unclear item → state what you'd file, get a one-word OK, then run it.

## Pipeline (in order)
1. **Date + slug.** Today's date: run `date +%F`. Slug = kebab-case of the title (lowercase, hyphens, strip punctuation). If the title can't make a sensible slug, ask for a short one.
2. **Collision check.** Glob for any existing `open-work/*-<slug>/` (any date). If one exists, STOP and surface it — likely the same item. Don't overwrite.
3. **Ensure the index exists.** If `open-work/INDEX.md` is missing, create it from the INDEX template below. If `open-work/` already has item folders but no index, flag that creating one means backfilling the existing items, and file this item without a row for now.
4. **Write the item.** Create `open-work/<YYYY-MM-DD>-<slug>/` and write `README.md` from the README template below. Fill real prose where you can; use "Not yet known" rather than inventing content.
5. **Add the index row.** Append a row to the table in `open-work/INDEX.md`: `| <slug or title> | <date> | open | <one-line summary> |`.
6. **Report + undo.** Re-read `INDEX.md` to confirm the row landed and the table isn't malformed. Report: the folder path, that `README.md` was written, and the exact row added. Give the undo: `rm -rf open-work/<YYYY-MM-DD>-<slug>/` plus "remove the row added to open-work/INDEX.md".

## README template
```markdown
# <Item title>

**Created:** <YYYY-MM-DD>
**Status:** open

## What this is
What the to-do is, in enough detail to pick it up cold later.

## Why it's deferred
Why this is queued instead of done now.

## Next step
The first concrete action to take when you revisit this.
```

## INDEX template
```markdown
# Open Work

To-dos and deferred work for this project. Each item has a folder under `open-work/`.

| Item | Created | Status | Summary |
|------|---------|--------|---------|
```

## When NOT to use
- Editing an existing item — just edit its `README.md` directly.
- Saving a plain fact or preference — that's a note, not deferred work.
