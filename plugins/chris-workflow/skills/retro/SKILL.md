---
name: retro
description: End-of-session retrospective. Use when the user says /retro, "let's wrap up," "save session learnings," "end of session," or "what did we learn." Also use proactively at the end of any significant session (3+ hours, major deliverable completed, or multiple tasks finished) even if the user doesn't ask. The instance runs **3 questions + instance observations** from session context (what worked, what caused friction, what evolution candidates emerged, plus self-observation), presents a draft for human verification, then writes to a project-local workflow-evolution.md. Takes under 2 minutes.
metadata:
  type: user
---

# /retro — End-of-Session Retrospective

A fast end-of-session retrospective: answer 3 questions plus an instance-behavior observation, draft an entry in the standard format, verify it with the user, then append it to a running retro log.

---

## Triggers

- `/retro`
- "let's wrap up"
- "save session learnings"
- "end of session"
- "what did we learn"

**Proactive trigger:** At the end of any significant session (3+ hours, major deliverable completed, multiple tasks finished) — even if the user doesn't ask. Better to offer than to lose the lesson.

---

## The 3 Questions + Instance Observations (the prompt structure)

The retro is structured around 3 questions the user answers (or the agent self-answers in auto-mode), PLUS a 4th prompt about instance behavior:

1. **What worked?** — Patterns earned, framings that landed, code/process moves that paid off, anything reusable.
2. **What caused friction?** — Time costs, wrong turns, anti-patterns that surfaced, things that should have been smoother.
3. **What evolution candidates emerged?** — New skills to build, new memory entries, new mental models, new harness rules, new hookify gates, new process patterns, tool gaps. The "what could we improve next" question.
4. **Instance observations** (separate prompt) — Anything you noticed about your own behavior that's worth flagging? Patterns of over-correction, narration drift, scope creep, etc. Distinct from mental models (which are how the user reasons).

Plus a **Tags** line at the end categorizing the entry (#win, #friction, #skill-candidate, #process-candidate, #rule-candidate, #tool-gap, #repeated-correction, etc.).

## Process

### Step 1 — Self-analysis (no prompt yet, do this internally)

From the session context, answer the 3 questions above + identify instance observations. Also identify:

1. **Session arc** — what was the work this session covered? Multi-day continuation? Single focused build? Multi-task day?
2. **Sparks** — any candidates for new skills, new memory entries, new mental models, new harness rules surfaced by the 3-question answers.
3. **Rule applied, then inverted** (sometimes) — did a rule earned earlier get overridden by new info during the session?
4. **Harness influences earned** — any new patterns affecting how I (the instance) work? Goes in the "Instance observations" answer.

### Step 2 — Draft retro entry in the standard format

**Two output formats exist in the corpus.** Use whichever fits the session better; both are canonical:

**Format A — Elaborated (longer arc, for sessions with distinct named patterns):**

```markdown
## YYYY-MM-DD · <session label> (<context: single-session / multi-day / etc>)

**Session arc:** [1-3 sentences describing what the session covered]

**Patterns earned:**
1. **<Pattern name>** — [what it is, why it worked, when to apply]
2. **<Pattern name>** — [same]
...

**Frictions:**
- [Friction 1 + lesson]
- [Friction 2 + lesson]
...

**Rule applied, then inverted:** (optional, if applicable) [explain]

### Harness influences earned <date> (instance behavior, not the user's mental models)

1. **<Instance-behavior rule>** — [what it is, when to apply]
2. **<Instance-behavior rule>** — [same]
...
```

**Format B — Simpler (2026-05-02 through 2026-05-13 paste-recovered retros; faster):**

```markdown
## YYYY-MM-DD | <project> | Session Retro

[Optional: 1-line context note]

**What worked:**
- [bullet]
- [bullet]
...

**Friction:**
- [bullet]
- [bullet]
...

**Evolution candidates:**
- **<skill/rule/process candidate>** — [what + why]
- [bullet]
...

**Instance observations:**
- [bullet]
- [bullet]
...

**Tags:** #win #friction #skill-candidate #process-candidate #rule-candidate #tool-gap
```

**Pick Format A** when the session genuinely had distinct named patterns AND a rule got applied-then-inverted AND harness-influence patterns are worth surfacing as a sub-section.

**Pick Format B** when the day was straightforward 3-questions-answered + brief self-observation. Most retros use Format B.

### Step 3 — Present draft to the user for verification

Present the draft: "Here's the retro draft. Approve, edit, or extend?" The user can edit inline.

### Step 4 — On approval, append to workflow-evolution.md

Append the approved entry to `workflow-evolution.md` in the project root. Don't overwrite — append.

If the file doesn't exist yet, create it.

### Step 5 — Surface sparks for further action

Any sparks identified in Step 1 that warrant action:
- **New skill candidate** → surface it for follow-up
- **New memory entry** → note it for a memory update
- **New mental model** → add it to your mental-models file
- **New harness rule** → note it as a candidate CLAUDE.md edit
- **Open-work follow-up** → file it to `open-work/`
- **Dropped** → mention in retro that the spark was considered but not actioned

---

## Output Format

Standard workflow-evolution.md entry header format:

```
## YYYY-MM-DD · <session label> (<context>)
```

Example:
- `## 2026-05-13 · auth-refactor v5 (multi-day session)`

Note: the separator between date and label is **`·`** (middle dot), not a hyphen or em-dash.

---

## Time Budget

**Under 2 minutes** for self-analysis + draft + verification. Don't make this a 20-minute production. The point is to capture the lesson while it's fresh, not write a dissertation.

If the session arc requires more than 2 minutes to summarize, the session was probably 2 sessions that should be retro'd separately.

---

## What NOT to do

- ❌ Don't auto-write to workflow-evolution.md without verification
- ❌ Don't pad with filler. Each "Pattern earned" should be reusable, not a play-by-play.
- ❌ Don't conflate harness influences (how I work) with mental models (how the user reasons) — they go to different files.
- ❌ Don't recreate full work summaries that belong in a session log instead — retro is for LESSONS, not LOG.
