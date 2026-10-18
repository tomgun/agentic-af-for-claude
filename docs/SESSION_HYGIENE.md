---
summary: "How to run token-efficient Claude Code sessions with this framework"
---

# Session hygiene

The framework operationalizes most of this for you; the rest are habits worth keeping.

**The framework does:**
- Fresh context per task is the default workflow shape — one feature per session or subagent;
  `af status` makes starting fresh cheap (~15 lines of reorientation, not a codebase re-read).
- `af` is quiet by default (`--verbose` opt-in); run noisy commands (test runners) inside
  subagents or with quiet flags so logs never accrete into your conversation history.
- Specs are frontmatter-first; skills pass exact file paths so context arrives attached to the
  message instead of via Read roundtrips.
- **description tax** — every skill, command and agent `description:` is loaded into context on
  each session start. This plugin's measured sum is ≈5.0k chars; the ECC baseline (the
  2026-09-23 review's figure, not re-measured) is
  ≈107k chars ≈27k tokens over 292 skills / 94 commands / 68 agents.
  That tax is why the budgets are `skills ≤8` and `commands ≤12` (home: `docs/checks.md`).

**You should:**
- `/clear` between unrelated tasks — old context is re-read (and re-billed) on every turn.
- Set `/model` and `/effort` up front — changing them mid-conversation busts the prompt cache.
- `@`-mention files instead of describing them — saves a Read roundtrip.
- Audit `/context` in a fresh session occasionally — framework overhead should be near zero;
  if it isn't, something is violating the budgets.
- `/compact` before stepping away — prompt caches expire (~1h on subscription, ~5min on API);
  summarizing while the cache is warm is much cheaper.
