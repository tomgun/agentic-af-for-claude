---
name: planning
description: Draft an implementation plan for a feature, save it to product/plans/ before any review, run the fresh-context critic + advocate panel as a bounded consensus loop (default 3 rounds, ceiling 5, one closing outcome line), and synthesize under "accept findings, judge fixes, preserve intent" — the planning knowledge behind /af:plan
---

# Planning — the dialectical review contract

The one mechanism the old framework's empirical record says worked, kept
exactly. You draft; a fresh-context panel attacks and defends; you synthesize.
The plan file is the artifact — git-tracked from the first draft, never
conversation state.

## Sequence

1. **Load essential context**: the feature file (its requirements ARE the
   scope), product/VISION.md, docs/ANTIPATTERNS.md, and the files the feature
   `owns`. Nothing else — small batches, essential context. Resolve the
   feature's effective lens set with `./bin/af spec lenses <ID>` (its rows
   are the set; never derive it by hand) and load `docs/lenses/<slug>.md`
   per effective slug, under
   the Platform docs rules below applied with the effective set for
   `platforms:` and `docs/lenses/` for `docs/domain/` (one rule set,
   referenced never copied): the Load rule and the UNCOMMITTED handling
   apply; lens docs are exempt from the 90-day staleness clause — a project's
   simplicity or testing questions do not move on a vendor's schedule, and a
   hand-tuned lens doc is never re-minted by a plan run (regeneration is a
   human's explicit request). `af init` seeds every catalog starter under
   `docs/lenses/` with each `## Project specifics` value reset to
   `<fill at the first /af:plan>` (F-005); an effective catalog slug with no
   repo doc is a deleted seed — rerun the plugin's `af init` (idempotent) to
   restore it, never a hand copy; then every effective lens doc that still
   carries that literal has its values filled WITH THE HUMAN in this plan's
   commit (`af check` fails an in-progress feature on an unfilled doc). Only
   a slug outside the catalog (the table in `docs/spec-format.md`) follows
   the JIT fallback rule, its doc shaped by that file's lens template and
   committed alongside the plan, human-reviewed in the same PR.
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

   **Lens self-report.** When the effective lens set is non-empty,
   `## Design` carries a `### Lens self-report` subsection: one line per
   effective lens answering that doc's `Self-report:` line. Absent when the
   set is empty.
   That lens's `specialist` checks the answer against its `## Plan-time`
   questions — a missing or evasive line is its finding.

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
     Model: `models.research` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
   - **Panel input**: matched platform docs join each reviewer's spawn-prompt
     input list — the five inputs plus `docs/domain/<slug>.md` per matched
     platform (every later round's re-spawns carry the same set).
3. **Panel, round r (r ≥ 1)**: Spawn EVERY reviewer fresh, IN PARALLEL, in
   the foreground (one message, all calls): the `critic` and `advocate`
   subagents, plus one `specialist` subagent per effective lens (`lens:
   <slug> (project default)` or `lens: <slug> (added)` — the second column
   of that `./bin/af spec lenses <ID>` row, parenthesised — and `target: plan`) in the SAME
   parallel message, every round — the same five
   inputs plus `docs/lenses/<slug>.md` plus the matched platform docs;
   findings `<slug>-1..n` in round 1 and `r<N>-<slug>-k` from round 2
   (`r2-simplicity-1`, the round prefix supplied by the spawn prompt), the
   critic's verdict vocabulary; specialist findings enter the same
   disposition table and its verdicts the convergence test; the fail-closed
   panel rule below covers a specialist's missing verdict exactly as the
   critic's. No flag selects reviewers — the feature's effective lens set
   does. Inputs per reviewer, fresh context, exactly
   five: the plan file, the feature file, product/VISION.md,
   docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md — plus
   `docs/domain/<slug>.md` per matched platform (a specialist alone also
   holds its own `docs/lenses/<slug>.md`). From round 2 on the plan
   file carries the revision plus all prior `## Review` rounds, and the spawn
   prompt adds this pinned audit sentence (three clauses — a closed set; a
   fourth needs a checkpoint-observed failure, not a review):
   Model: `models.critic` / `models.advocate` / `models.specialist.<slug>`, then `models.specialist` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

   > Audit round r: (1) verify the prior rounds' dispositions were honest —
   > an "accepted" disposition names the section it was applied in and that
   > section carries it, a "deferred" one names where it lands; (2) rule on
   > every blocker carried to you as an ordinary finding that names the
   > carried ID — `r<N>C<k> — upholds <ID> (blocker): …` or `r<N>C<k> —
   > withdraws <ID>: …`; (3) a new finding against a section no accepted
   > disposition names (the disposition table is the authority on what
   > changed) must say why the prior round missed it.

   Finding IDs: round 1 `C1..Cn`, `A1..An`, `<slug>-1..n`; from round 2 on
   the prefix `r<N>` — `r2C1`, `r3A2`, `r2-simplicity-1` — so every ID in the
   disposition table names its round.

   **Fail-closed panel.** Synthesis never starts on a partial panel: wait for
   every reviewer's return. A reviewer output lacking its literal verdict
   line, or carrying a verdict outside its vocabulary (crash, timeout,
   truncation, a background spawn that never reported, `verdict: approve`),
   counts as reject — recorded in the round paragraph as `<reviewer>: no
   verdict line → reject`. A single miss is retried: the round is labelled
   `not converged: verdict` and loops while r < cap (step 6.4 never fires on
   a partial panel). Two misses in one run, any reviewers, end the run
   through the ordinary exit: `outcome: escalated (round N)` and
   `blocked: "panel could not report — <reviewer(s)>; see
   product/plans/F-NNN-plan.md"` — no new path, so `/af:auto` step 4 and
   `/af:build` precondition 3 handle it unchanged. Fail-closed means
   retry-then-escalate, never escalate-on-first-miss (a transient timeout
   must not block a clean plan).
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

   Each round paragraph names every reviewer's verdict inline, counts
   findings and blockers, and ends with that round's result — `converged`,
   `not converged: blocker | contest | verdict`, or `no-progress stop`. Every
   `accepted` disposition names the section it was applied in
   (`accepted — §1 step 6`), which is what makes the audit sentence's clause
   (3) decidable.
6. **Converge or loop.** Evaluated IN THIS ORDER after recording round r:

   1. Substitute `no verdict line → reject` for every missing or
      off-vocabulary verdict.
   2. If this round RAISED a blocker or a contested finding →
      `not converged: blocker` / `not converged: contest`. Raised = any
      blocker-severity finding output by this round's reviewers, new or
      `upholds` — an upheld blocker re-applied in the same round is as
      unaudited as a new one. A round that raised one is never the
      converging round: if r < cap, one fresh audit round follows and its
      verdicts settle it — the planner never judges its own contest; if
      r = cap, escalate (step 6.6). This holds even when the planner accepted
      and applied the blocker in the same round. Contested = a finding whose
      suggested fix another reviewer's finding or PROTECT SET forbids. A
      rejected major or minor with a stated reason is planner judgment, not
      a contest.
   3. Else, if the convergence test holds → `converged`. CONVERGED holds when
      all three hold: (a) every reviewer verdict is in its accepting set —
      critic and every specialist reviewer
      `shippable | shippable-once-fixed`, advocate `yes | qualified yes`;
      (b) no blocker-severity finding is disposed as rejected or deferred;
      (c) no blocker is open. Open means: raised (new or `upholds`) in this
      round; `carried` to a round that has not run; `upheld` but not
      applied; or raised or upheld in round r−1 and not named by a round-r
      `withdraws` finding — silence never closes a blocker (silence is
      permission).
      A blocker's only planner dispositions are `accepted (applied in §…)`
      or `carried to round r+1`; the audit round's fresh reviewer rules
      `upheld` (then it is accepted and applied, or the plan has not
      converged) or `withdraws <ID>: fix verified | not a blocker` — the
      reviewer's declaration that it is no longer open; the planner never
      rejects or defers a blocker alone. This is the "proceed with caveats"
      ban. The blocker disposition vocabulary is a closed set of four:
      accepted, carried, upheld, withdrawn.
   4. Else, if every reviewer reported this round (no substituted reject),
      every blocker from round r−1 received a `withdraws`/`upholds` ruling,
      and the round made no progress — the planner accepted zero new
      findings and changed no prior disposition → `no-progress stop` →
      escalate (step 6.6). A no-progress round from a full, ruling panel is by
      construction one whose verdicts fail the test; a clean round (zero
      findings) converges at step 3 and is never labelled no-progress; a
      partial or silent panel loops at step 5 instead, bounded by the cap.
   5. Else, if r < cap → apply dispositions to the plan's sections, then
      round r+1. Label: `not converged: verdict` when (a) failed,
      `not converged: blocker` when (c) failed.
   6. Else → `outcome: escalated (round r)`; set `blocked:` on the feature
      naming the standing finding IDs and the plan path —
      `blocked: "plan review escalated at round N — standing: <IDs /
      reviewer: verdict>; see product/plans/F-NNN-plan.md"` — no planner
      override. Softer disagreement (accepting verdicts, minor/major findings
      the planner rejected with a stated reason) is planner judgment,
      self-attested like the rest of `## Review` (residual trust: the
      verifier's `## Review` check plus human merge review).

   **Cap.** Default 3 rounds; `--rounds N` sets it, 1 ≤ N ≤ 5, never more
   than 5 rounds. `--rounds 1` is the forced happy path: a round-1 blocker or
   contested finding has no audit round and escalates, even if applied.

   **Outcome line.** `## Review` ends with exactly one line —
   `outcome: converged (round N)` or `outcome: escalated (round N)` — N being
   the last round run. It is the last line of the plan file (`## Review` is
   the last section). `/af:build` precondition 3 requires the literal
   `outcome: converged`.

   **Re-entry after escalation.** `/af:plan F-NNN` on a plan whose
   `## Review` already ends with `outcome: escalated` starts a NEW RUN:
   precondition — the feature's `blocked:` has been cleared by a human and
   the answer recorded as a dated Notes line (a re-run with `blocked:` still
   set is refused: blocked is answered by humans, never planned over). The
   prior run's paragraphs and table stay under a bold
   `**Run 1 — escalated at round N**` heading, its outcome line demoted to
   plain text `(run 1 outcome: escalated (round N))`; the new run's rounds
   follow as `**Run 2, Round 1**`…, the cap counts rounds within a run, and
   the file still ends with exactly one `outcome:` line — the current run's.
   Audit history is never discarded.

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
- `## Review` — placeholder until the panel returns, then the contract above,
  closing with the `outcome:` line.
