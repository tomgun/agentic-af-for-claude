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

   ### Architecture-time standing instructions

   Apply these eight lenses WHILE drafting — architectural shape is cheapest
   to fix before code exists. The list is closed at eight (F-016); depth for
   each lives in the named doc.

   - Coupling and cohesion: give every module one clear job; ask the
     blast-radius question before settling a boundary. Self-report: name any
     new dependency the touched files gain and each file's one-line job.
     Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Feature over layer: things that change together live together — plan
     directories by feature, not by kind. Self-report: how many files one
     idea touches, and why. Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Deep modules, narrow interfaces: write the interface first; count what
     the caller must know. Self-report: after a refactor, state what each new
     module now hides. Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Isolate the volatile: one boundary module per vendor; no vendor types
     leak out. Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Optimize for deletion: run the deletion drill before building; features
     never depend on each other. Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Tactical vs. strategic: any shortcut trading future understandability
     for speed is a named, logged tradeoff, never a silent default.
     Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - Design it twice: sketch two genuinely different module boundaries and
     compare their interfaces. Depth: docs/ARCHITECTURE_PRINCIPLES.md
   - General-purpose vs. special-purpose: push one caller's special case up
     into the caller. Depth: docs/ARCHITECTURE_PRINCIPLES.md

   ### Platform docs (domain knowledge)

   When the feature's `platforms:` field is set, these rules apply — the
   Load rule's effect lands at step 1's context load; the JIT and staleness
   decisions land before panel spawn (F-018).

   - **Load rule**: resolve each `platforms:` entry to `docs/domain/<entry>.md`
     at context-load time (step 1); matching is exact string equality between
     the entry and the basename minus `.md`. More than two matched docs on
     one feature is a named tradeoff line in the plan, never a silent load.
   - **Staleness rule**: for each matched doc, check just-in-time from git —
     `git log -1 --format=%cs -- docs/domain/<slug>.md` — and when the last
     commit is older than 90 days, flag it: record a `STALE (last commit
     YYYY-MM-DD)` line in the plan's Design section and offer the human a
     re-research pass before panel spawn. Empty output (a doc on disk but
     never committed — e.g. an aborted plan run's leftover) means the doc is
     NOT yet knowledge: flag `UNCOMMITTED`, treat as unseeded, and confirm
     with the human before use or regeneration. Never a tracking file, never
     auto-regeneration.
   - **JIT fallback rule**: when no matching doc exists, BEFORE panel spawn:
     first list the existing `docs/domain/` basenames and surface
     near-matches — a genuinely-new slug requires explicit human confirmation
     before any research runs, so a typo never births a duplicate doc. Then
     one bounded research pass: a single fresh subagent whose only write is
     the new `docs/domain/<slug>.md`, following the pinned template and
     content bar (actionable, tool-named, thresholded, 3–7 items per section;
     generation-metadata frontmatter naming date, model, key sources;
     WebSearch/WebFetch where available, sources recorded honestly —
     `sources: ["model knowledge only — <model id>"]` when no external
     research ran, never fabricated citations). The doc is committed
     alongside the plan and human-reviewed in the same PR. Fail path: a
     failed, empty, or off-template JIT pass HALTS before panel spawn and
     escalates to the human — retry, proceed docless (a named Notes entry on
     the feature), or drop the `platforms:` entry; never a silent proceed.
   - **Panel input**: matched platform docs join each reviewer's spawn-prompt
     input list — the five inputs plus `docs/domain/<slug>.md` per matched
     platform (round 2 re-spawns carry the same set).
3. **Panel, round 1**: spawn the `critic` and `advocate` subagents IN PARALLEL
   (one message, both calls), each with fresh context and exactly five inputs:
   the plan file, the feature file, product/VISION.md, docs/ANTIPATTERNS.md,
   docs/ARCHITECTURE_PRINCIPLES.md — plus `docs/domain/<platform>.md` for
   each platform the feature's `platforms:` field matches.
   With `--panel <personas>`, spawn one additional reviewer per persona in the
   same message: same five inputs plus a one-line persona lens, findings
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
   Re-spawn the reviewers as fresh instances with the same inputs (including
   any matched platform docs); the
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
