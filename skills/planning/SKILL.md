---
name: planning
description: Draft an implementation plan for a feature, save it to product/plans/ before any review, run the fresh-context critic + advocate panel in parallel, and synthesize under "accept findings, judge fixes, preserve intent" — the planning knowledge behind /af:plan
---

# Planning — the dialectical review contract

The one mechanism the old framework's empirical record says worked, kept
exactly. You draft; a fresh-context panel attacks and defends; you synthesize.
The plan file is the artifact — git-tracked from the first draft, never
conversation state.

## Sequence

1. **Load essential context**: the feature file (its requirements ARE the
   scope), product/VISION.md, docs/ANTIPATTERNS.md, and the files the feature
   `owns`. Nothing else — small batches, essential context.
2. **Draft** the plan into `product/plans/F-NNN-plan.md`
   (`NFR-NNN-plan.md` for NFRs) using the template below. SAVE BEFORE REVIEW —
   the panel reads the file, not your conversation.
3. **Panel, round 1**: spawn the `critic` and `advocate` subagents IN PARALLEL
   (one message, both calls), each with fresh context and exactly four inputs:
   the plan file, the feature file, product/VISION.md, docs/ANTIPATTERNS.md.
   With `--panel <personas>`, spawn one additional reviewer per persona in the
   same message: same four inputs plus a one-line persona lens, findings
   numbered P1..Pn prefixed by the persona name, ending with the critic's
   verdict vocabulary. Persona findings enter the same disposition table and
   require dispositions like any other.
4. **Synthesize** under the rule (verbatim, load-bearing — this sentence is
   the pinned canonical phrasing; other surfaces paraphrase it):
   **accept findings, judge fixes, preserve intent — every accepted fix states
   what it replaces or defers**. The critic's diagnosis is reliable; the
   critic's treatment is not (empirical record: critics recommend removing the
   capability that motivated the feature). A fix that only adds is incomplete.
   Apply accepted dispositions to the plan's own sections — a Review table
   nobody applied is decoration.
5. **Record** the `## Review` section: one round paragraph per round with
   per-reviewer verdicts recorded inline, then a findings-disposition table
   covering EVERY finding — accepted, rejected, or deferred, never silently
   dropped:

   `| # | Finding (severity) | Disposition |`

6. **Round 2 — only when round 1 produced a blocker or contested finding.**
   Re-spawn the reviewers as fresh instances with the same four inputs; the
   plan file now carries the revision plus the round-1 ## Review, and the
   reviewers are explicitly asked to verify the round-1 dispositions were
   honest. Round-2 findings gain rows in the same disposition table. Max 2
   rounds — never a round 3. Escalation is concrete: any reviewer verdict of
   reject/no still standing after round 2 sets `blocked:` on the feature — no
   planner override. Softer disagreement is planner judgment, self-attested
   like the rest of ## Review (residual trust: verifier cross-check + human
   merge review).

## Plan template

Title line (`# Plan: F-NNN — <title>`), a pointer to the feature file and its
founding context, then exactly these sections:

- `## Goal` — one paragraph; what ships and who owns which truth.
- `## Scope` — the requirements covered (= the feature's Rn set) AND an
  explicit NOT-in-scope list naming where each exclusion lives instead.
- `## Design` — pinned mechanics per owned surface. Anything left unpinned
  here gets improvised at build time and escapes review — pin insertion
  points, refusal paths, exact strings, orderings.
- `## Tests` — per requirement: what the test genuinely asserts, and an honest
  label for what it cannot assert (pytest never claims LLM behavior; tripwires
  are named tripwires; the activation checkpoint and verifier own the rest).
- `## Commits` — small batches, 5–10 files each; status flips ride the commit
  that makes them true (dead-glob rule: an in-progress feature's owns globs
  all match files). Framework features that add session-loaded surfaces put
  an ACTIVATION CHECKPOINT between the last content commit and the shipped
  flip (F-007 precedent) — existence is never activation.
- `## Review` — placeholder until the panel returns, then the contract above.
