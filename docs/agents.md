# The six agents — one lens each, directly usable

[← Kit README](../README.md) · [All docs](README.md)

These are the reviewers behind [`/gauntlet`](gauntlet.md) and [`/rev`](rev.md) — but every one is also a standalone tool. Mention one in chat (type `@agent-` and pick it, e.g. `@agent-chris-workflow:red-team-reviewer`) or just describe a matching task ("red-team this plan", "review this reply before I post"). Each reads your artifact through a single fixed lens and returns a short, blunt punch list. None of them edit your files — they critique, you decide. Reach for one directly when you want a single targeted opinion fast, rather than the full reviewer wall.

## Which one do I pick?

| You're worried about… | Agent | What you get back |
|---|---|---|
| "Does this skill/hook/agent/config actually work the way Claude Code works?" | `claude-code-design-reviewer` | Per-design-choice verdicts: ✓ supported (with citation) / ✗ doesn't work (with what actually happens) / ⚠ verify first. Catches invented frontmatter fields, fake tool parameters, wrong inheritance assumptions. Platform-correctness only — no taste, no aesthetics. |
| "Will I actually still use this in 6 months?" | `longevity-reviewer` | 12 reality checks — the first-task experience minute by minute, the 90% case, maintenance that won't get done, rot scenarios with concrete timeframes ("by month 3, with 30 entries, X happens") — each with the smallest fix. Built for tools where author and user are the same person. |
| "What am I missing?" (high-stakes plan, PR, design) | `red-team-reviewer` | An adversarial break-it pass: hidden assumptions, unhappy paths, trust gaps, race conditions, irreversibility, scaling arithmetic, escape hatches that won't actually work. Prioritized, quotes exact lines, no softening, no "great work but…" preamble. |
| "Is the whole approach wrong, not just the details?" | `first-principles-reviewer` | Reconstructs the irreducible job, tags every element Law or Default, and returns **MINIMAL** (already near its floor — stop worrying) / **OVER-FLOOR** (sound, but carrying Defaults it doesn't need) / **WRONG-APPROACH** (a different machine does this job — sketched). The verdict no line-level reviewer produces. |
| "How will this land?" (anything posted publicly or sent to a maintainer) | `external-contribution-reviewer` | Reads your draft the way the recipient will read it cold — it fetches the actual thread (gh CLI, WebFetch fallback) and calibrates against the recipient's real vocabulary and severity scale. Flags both overreach *and* excessive hedging, LLM-prose tells, missing citations — with inline rewrites. Assumes the content is factually right (that's red-team's job). |
| "This writing needs fresh eyes." | `prose-reviewer` | 8–15 numbered editorial findings — exact quote, proposed replacement, HIGH/MEDIUM confidence — plus a "what works well" section. Never changes facts or numbers. |

## The first-principles-reviewer's three modes

This one is richer than the others — say which mode you want:

- **REVIEW** — open the dispatch with `MODE: REVIEW` and point it at something built (a diff, module, plan, spec). Read-only critique; returns the MINIMAL / OVER-FLOOR / WRONG-APPROACH verdict.
- **RESEARCH** — open with `MODE: RESEARCH` and give it an open question ("what should X actually cost?"). It runs the protocol forward, using web search for real prices, rate limits, and regulation — a floor built on guessed numbers is not a floor.
- **PERSONA** — run **`claude --agent chris-workflow:first-principles-reviewer`** *in your terminal* (it starts a new session — this is the one command in this kit that isn't typed into chat; the short form `claude --agent first-principles-reviewer` also works when no other installed agent shares the name). It becomes your planning partner for the whole session: it can write plans and specs, spars the protocol with you per the [skill's](first-principles.md) SPAR default, holds your Floor Contract in context, and calls out "the going rate" / "what everyone does" justifications the moment they appear.

## Tips

- **prose-reviewer's power move is the voice file:** pass a path to a voice/tone guide in your dispatch and it enforces your banned words, vocabulary, and structural rules. Without one it deliberately runs general editing only — if you expected brand-tone enforcement and got generic edits, you forgot the voice file.
- **Give external-contribution-reviewer the URL.** It pulls the real conversation and calibrates against it; if both fetch paths fail it proceeds with a loud "Thread context unavailable" warning — read that before trusting its tone judgments.
- **Stack them — they're built for it.** Each agent has explicit "what I DON'T do" boundaries excluding the others' territory, so two lenses on one artifact produce near-zero overlap. A natural manual stack for outbound technical writing: red-team (is it correct?) → external-contribution (does it land?).
- **They'll vindicate you honestly.** Red-team won't manufacture ten complaints, first-principles returns MINIMAL and stops when you're near the floor, external-contribution says "the draft is clean" rather than padding.
- The five reviewer agents cap output (600–800 words) and lead with the worst finding; prose-reviewer instead caps finding *count* (8–15 high-signal items) and orders them by location in your document.

## Gotchas

- `first-principles-reviewer` self-appends an entry to `~/.claude/first-principles-log.md` on every dispatched run, and reproduces the entry in its output so the write is visible. Expected — don't be surprised by the file.
- It also depends on the bundled `first-principles` skill (it verifies the protocol actually loaded, and falls back to reading the SKILL.md itself if not — noting that in its output).
- It deliberately pins no tools list and no model — a restriction would cripple its `claude --agent` persona mode. Its read-only behavior in REVIEW mode is behavioral, not mechanical.
- The fixes are yours to apply: every agent returns a review as its final message and leaves your files alone.

## FAQ

**Can I use these without the skills?** Yes — every agent is directly dispatchable. The skills are routers that bundle several of them; the agents are standalone.

**Can I run more than one on the same thing?** Yes — that's literally what `/gauntlet` does (design + longevity + red-team in parallel, findings merged). Manually stacking two complementary lenses works the same way.

---

**Up next:** [/gauntlet — the reviewer wall they power](gauntlet.md) · [/rev — the router that dispatches them](rev.md) · [/first-principles](first-principles.md) · [Tips & FAQ](tips-and-faq.md) · [All docs](README.md)
