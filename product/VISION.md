---
summary: >
  Founding vision for Agentic AF for Claude (v6): a product-management-for-agents
  framework — plan/track features and requirements, keep tests/code/docs in sync
  with specs. Claude Code-first plugin + one deterministic checker (`af`). Three
  foundations (developer-friendly, sustainable quality, token economics), 17 values,
  explicit out-of-scope list. Read during planning to keep decisions aligned.
status: founding document
version: 6
---

# Agentic AF for Claude — Vision

## What & Why

Agentic AF is **product management for agents**: it plans and tracks features and
detailed requirements, and keeps tests, code, and docs in sync with specs.
"Shipped" means code + tests + docs match the spec — not "code compiles."
It is **Claude Code–first**, packaged as a **plugin plus one small deterministic
checker (`af`)**. It exists for **long-lived real products** (months/years of
development), for **teams and solo developers**, including **monorepos with
multiple projects sharing common requirements**. It is a ground-up rebuild (v6)
of a proven framework, distilled to what actually earned its keep.

### Problems it solves (from five versions of field experience)

| # | Problem | # | Problem |
|---|---------|---|---------|
| 1 | Context amnesia — new sessions start blank | 6 | No scaling — one agent, one context window |
| 2 | No definition of "done" — complete ≠ compiles | 7 | All-or-nothing control — no involvement spectrum |
| 3 | Quality drift — old features break silently | 8 | Spec drift — requirements change, shipped behavior breaks silently |
| 4 | Token waste — re-reading codebases, rewriting whole files | 9 | Unreviewed plans — flaws caught only after code exists |
| 5 | Stale documentation — code ships, docs don't | 10 | Work chaos — no clear "what's next" |

## Three Foundations

1. **Developer-friendly experience** — the framework remembers so the human doesn't;
   state is reconstructable, decisions are surfaced, no manual required.
2. **Sustainable quality** — specs + criteria + tests mean agents can't silently
   regress working features; projects stay reliable across months and team changes.
3. **Token & context economics** — tokens cost money, context windows are finite;
   every design decision respects both. Token efficiency IS the green-coding
   practice — every token saved reduces compute energy (one line, not a separate principle).

## Values

Each value states the practice and the WHY. When values conflict, KISS wins.

**KISS (meta-principle).** Favor the simplest approach that works, everywhere.
Simpler frameworks get followed; complex ones get ignored.

**Human–agent partnership.** Humans define WHAT, agents handle HOW. Specs are the
collaboration interface — plain files readable and editable by both. Shipped ≠ accepted:
humans accept by merging. Agents escalate uncertainty via the spec's `blocked:` field.
Make review efficient; never try to eliminate it.

**Deterministic enforcement + promotion rule.** Critical behavior is enforced by
exit codes, not hope — docs get ignored, gates don't. A behavioral rule skipped
3+ times is misclassified: promote it to a structural gate. The reverse holds too:
noisy gates get fixed or deleted.

**Durable artifacts / zero-token human access.** Project truth lives in plain files
humans can `cat` — status at zero token cost. Git is the memory; never machine-local
memory, which is invisible to teammates and lost across machines.

**Small batch + acceptance-driven.** WIP limit, 5–10 files per commit, acceptance
criteria before code. Starting rough is OK — 2–3 bullets are a valid spec; specs
evolve during implementation with `[Discovered]` markers, and the human verifies
the evolved spec. Small batches keep changes verifiable and reversible.

**Living documentation.** Docs update in the same commit as code; one authoritative
location per topic; accurate > complete. Stale docs are worse than no docs.

**Anti-hallucination.** Never fabricate APIs, signatures, or behavior. "I don't know"
is explicitly encouraged — wrong code that looks right is worse than no code.

**No auto-commits without approval.** Interactive sessions: human approves every
commit. Autonomous runs: an adversarial critic reviews every diff before commit.
Review is the safety gate that stops mistakes from compounding.

**Check before creating.** Search for existing equivalents before creating any file,
test, or component. Duplicates waste effort and drift apart.

**Convention over configuration.** Sensible defaults, override when needed. Nobody
reads a 50-page manual — the framework must work out of the box.

**LLM-optimized file formats.** YAML frontmatter for discovery, consistent field
patterns for parsing, tables where lookup beats prose. Every file an LLM reads is
designed for LLM consumption while staying human-readable.

**Small batches of work with essential context.** Fresh subagents per unit of work,
per-task context assembly, frontmatter-first specs. Focused 5–10K contexts outperform
100K of accumulated drift.

**Process by default (ADR-001).** The plugin takes care of the process; the developer
just talks to Claude. Nobody has to remember a command to get the framework's quality
lenses, context discipline, review or light documentation — commands are the explicit
spelling of what any session in an af repo does by default. Discovery is lighter in
content (no specs, no owns), never in whether the loop runs.

**Intelligence as core value (post-v1).** Domain-specific knowledge — patterns,
quality checklists, test strategies — surfaced at the right workflow moment, not
generic advice frontloaded into context.

**Involvement-mode spectrum.** Tech Lead / Product Visionary / Fully Autonomous are
init presets on one continuous settings spectrum, not locked bundles. Developers
choose their involvement per review point; hybrids compose naturally.

**Upgrades preserve customizations.** Regenerate to `.new` + diff, never overwrite.
Users invest in their setup; upgrades must not destroy that investment.

**Dogfooding from the first commit.** The framework develops itself with its own
methodology. If a rule isn't worth following here, it isn't worth shipping.

## Success Looks Like

Install into any repo and immediately get spec-driven development with session
continuity and quality walls — without reading a manual. A product owner opens a
plain file and sees truthful feature/requirement status at zero token cost. Agents
resume work with full awareness, "done" is measurable, and upgrades never destroy
customizations.

## Explicitly Out of Scope

- Multi-tool instruction parity (Cursor, Copilot, Codex) — Claude Code–first
- Custom token-accounting subsystems
- In-session enforcement beyond the hook budget (3 under ADR-001, 2 until its Stop hook lands; every hook state-based,
  fail-closed, entered by promotion rule or ADR)
- IDE plugins or extensions
- Cloud-hosted agent orchestration
