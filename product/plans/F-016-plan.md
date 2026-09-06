# Plan: F-016 — Architecture-time principles for plan review

See `product/features/F-016-architecture-time-principles-for-plan-review.md`
for the founding context: neither the planner drafting a plan nor the
critic/advocate panel reviewing it has any lens on architectural shape. The
feature file's `## Notes / decisions` carries the complete distillation —
one pass, 2026-08-31, all eight concepts as concrete rules plus the three
self-report habits — as the content source. This plan cites and structures
that content; it does not re-derive it.

## Goal

Ship `docs/ARCHITECTURE_PRINCIPLES.md` (eight concepts, each heading paired
with the concrete rules from F-016's Notes) and wire it in at two altitudes:
write-time (`skills/planning/SKILL.md` standing instructions, so the planner
applies the principles while drafting) and review-time (the critic/advocate
panel's required-input set widens from four to five). F-016 owns the new doc
and its test. The widening is a coordinated cross-feature edit to F-009's
owned surfaces in the same diff: F-009's R2 must-text rewords to five inputs
(satisfying `shipped_requirements` — docs/gates.md Checks table — via a dated
Notes entry on F-009), and the diff touches F-009's `owns.tests`
(tests/test_plan_command.py) and `owns.docs` (docs/workflow.md) — an honest
touch, not a `Sync-Waived` stub. One additional stale-reference fix outside
R2's four surfaces: `agents/verifier.md:17` says "the critic's four-input
rule" by analogy; it becomes "five-input" in the same diff (F-011 territory
— one word, no behavior change, `Sync-Waived: F-011 tests:` trailer; the
docs half of F-011's co-change is already satisfied by this diff's
docs/workflow.md touch).

**Why always-on, not contextually gated**: this doc is general cross-cutting
design guidance — the same fixed-input role `docs/ANTIPATTERNS.md` already
plays. It is not the platform-specific knowledge VISION's "no generic advice
frontloaded into context" value warns against; that is F-018's territory,
correctly gated there by the `platforms:` field.

**Closed list, and what this addition bounds** (ANTIPATTERNS #9 — a fix that
only adds is incomplete): the eight concepts are fixed by this feature; a
ninth later is a new `[Discovered]` entry plus a deliberate decision, never a
side effect of an unrelated review or fix. The doc itself is capped at 8192
bytes (ANTIPATTERNS.md-sized, asserted structurally in R1's test) so the
always-on load stays inside VISION's token-economics foundation. And the
panel's input-set budget is now FIVE: a sixth input must displace one, never
stack. What this feature defers rather than adds: code-time principles
(F-017), domain knowledge (F-018), security (F-019).

## Scope

Covers F-016's R1–R4.

**Not in scope, and where it lives instead**:
- Code-time principles, verifier and implementing-skill wiring — F-017.
- Domain/platform knowledge, JIT research, staleness — F-018.
- Security principles and the scheduled scan — F-019.
- Efficiency and errorless enforcement — dispositioned in F-017's and
  F-018's `why` sections (measurable per-platform targets; honest partial
  mapping), not gates here.
- Any edit to `skills/implementing/` — F-017's and F-019's territory. The
  only `agents/verifier.md` change here is the one-word analogy fix above.

## Design

1. **`docs/ARCHITECTURE_PRINCIPLES.md`** (new). Attribution line at top:
   Ousterhout's *A Philosophy of Software Design* named for deep modules,
   tactical-vs-strategic, design-it-twice, and general-vs-special-purpose;
   "an external AI-coding course" for the rest — matching what the Notes
   record, never quoting either source. Then one `##` heading per concept,
   pinned exact text so pytest can assert by substring:
   `## Coupling and cohesion`, `## Feature over layer`,
   `## Deep modules, narrow interfaces`, `## Isolate the volatile`,
   `## Optimize for deletion`, `## Tactical vs. strategic`,
   `## Design it twice`, `## General-purpose vs. special-purpose`.
   Each section: one paragraph of why, then the rules from F-016's Notes in
   our own words, with the self-report habit stated alongside where the
   Notes pair one (coupling/cohesion, feature-vs-layer, deep modules). The
   preamble carries the closed-list statement, the 8192-byte ceiling, AND a
   one-sentence version of the always-on rationale (this doc is
   ANTIPATTERNS-analogous cross-cutting guidance, not F-018-style gated
   domain knowledge) — so the defense against future "gate it contextually"
   fixes lives in the artifact agents load, not only in this plan.

2. **`commands/plan.md`** — line 18's `"exactly four inputs: the plan file,
   the feature file, product/VISION.md, docs/ANTIPATTERNS.md — nothing
   else"` becomes `"exactly five inputs: the plan file, the feature file,
   product/VISION.md, docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md
   — nothing else"`. No other four-wording exists in the file (verified by
   grep at plan time).

3. **`skills/planning/SKILL.md`** — three edits:
   a. Step 3: `"exactly four inputs:"` → five, doc appended to the list.
   b. `--panel` sentence: `"same four inputs"` → `"same five inputs"`; step 6
      (round 2): `"the same four inputs"` → `"the same five inputs"`.
   c. Step 2 (Draft) gains a subsection `### Architecture-time standing
      instructions`: eight short lines, one per concept, each naming
      `docs/ARCHITECTURE_PRINCIPLES.md` for depth, carrying the self-report
      habit where the Notes pair one. Each line contains its pinned concept
      keyword (the R3 test's needles, fixed here so build time improvises
      nothing): `cohesion`, `Feature over layer`, `Deep modules`,
      `volatile`, `deletion`, `Tactical`, `twice`, `special-purpose`.

4. **`agents/critic.md` / `agents/advocate.md`** — in each: the
   `description:` line's "four inputs" → "five inputs"; the `Inputs:`
   sentence gains `docs/ARCHITECTURE_PRINCIPLES.md` ("exactly the five files
   named in your spawn prompt — the plan under review, the feature file,
   product/VISION.md, docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md");
   "the four-input restriction" → "the five-input restriction".

5. **`docs/workflow.md`** — the `/af:plan F-NNN` row (line 91): "exactly
   four inputs each: the plan, the feature file, VISION.md, ANTIPATTERNS.md"
   → five, ARCHITECTURE_PRINCIPLES.md appended; the `--panel` row (line 92):
   "same four inputs" → "same five inputs"; the tripwire note (line 105):
   "the four-input contract" → "the five-input contract".

6. **`agents/verifier.md`** — line 17's "the critic's four-input rule" →
   "the critic's five-input rule". Nothing else in the file changes.

7. **F-009's own file** — R2's `must:` reworded: "whose stated required
   inputs are exactly the plan, the feature file, VISION.md, and
   ANTIPATTERNS.md" → "... VISION.md, ANTIPATTERNS.md, and
   ARCHITECTURE_PRINCIPLES.md"; plus a dated Notes entry: `[Decision] R2
   widened from four to five required panel inputs —
   docs/ARCHITECTURE_PRINCIPLES.md added by F-016, coordinated cross-feature
   edit, tests updated in the same diff.`

8. **`tests/test_plan_command.py::test_panel_fresh_context_inputs`** —
   the needle tuple gains `"docs/ARCHITECTURE_PRINCIPLES.md"`; the router
   assertion `"exactly four inputs"` becomes `"exactly five inputs"`.

9. **`product/decisions/LOG.md`** — one appended dated line: the panel's
   fixed-input protocol widened from four to five inputs by F-016 (repo-wide
   review-mechanism change, CLAUDE.md's decision-logging rule; no ADR exists
   for the original four-input choice, so a LOG line is the right weight).

10. **`tests/test_architecture_principles.py`** (new, single landing — see
    Commits): three nodes matching R1/R2/R3's `test:` commands, all in the
    first content commit.

## Tests

- **R1** — `test_doc_covers_eight_concepts`: asserts the doc exists, is
  nonempty, at most 8192 bytes (the growth ceiling — round-1 C4/A3), all
  eight pinned headings are present, AND two pinned rule substrings per
  section appear under the matching heading (from the Notes: e.g. "what else
  would break" and "10 imports" under coupling/cohesion; "write the
  interface first" and "pass-through" under deep modules; "deletion drill"
  under optimize-for-deletion; "two genuinely different" under
  design-it-twice). Substring presence only — structural, never
  prose-quality grading; rule fidelity beyond the pins is verifier + human
  territory.
- **R2** — `test_five_input_wording_consistent`: asserts all four named
  surfaces (`agents/critic.md`, `agents/advocate.md`, `commands/plan.md`,
  `docs/workflow.md`) contain `docs/ARCHITECTURE_PRINCIPLES.md` and the
  words "five inputs", and that none contains "four inputs" or "four-input".
  The companion edit to `test_panel_fresh_context_inputs` (F-009's own test,
  same diff) is the `co_change` satisfaction, not a separate claim. One
  labeled extra assert (round-1 C5): `agents/verifier.md` does not contain
  "four-input" — a repo-prose-consistency check on the one-word analogy fix,
  explicitly NOT a claim about F-011's behavior (docstring says so).
- **R3** — `test_planning_skill_carries_instructions`: asserts
  `skills/planning/SKILL.md` contains the `### Architecture-time standing
  instructions` heading, eight lines each pairing a pinned concept keyword
  (the list in Design 3c) with the doc path, AND — round-1 C2 — that the
  skill contains no stray "four inputs"/"four-input" wording, closing the
  half-applied-edit gap on the one surface that steers the orchestrating
  session. Honest label: pytest cannot assert the planner applies the
  instructions — that is R4 plus verifier/human review.
- **R4** — manual (ACTIVATION CHECKPOINT below). Pass criterion is the
  review-time wiring specifically (round-1 C1): a panel reviewer cites an
  ARCHITECTURE_PRINCIPLES.md concept by name — R4's must-text verbatim, the
  only pass. The spawn's input listing is diagnostic evidence recorded in
  the checkpoint's Notes entry, never a pass (re-plan rC1: the earlier
  or-branch disagreed with the spec and is deleted). The draft plan citing a
  concept is
  supplementary evidence for R3, never the pass. The demonstration runs in a
  scratch repo (F-009's checkpoint precedent), so the demo feature never
  exists in this repo at all — which also keeps this repo's feature-count
  budget untouched (round-1 C9, resolved against reality: an untracked
  F-999 here would push the count past 20 and redden the wall). Durable
  record: a dated Notes entry on F-016.

**Build preflight (round-1 C7)**: before editing, the build session re-greps
every quoted string and named test node in this plan (line numbers may have
drifted); any mismatch is a logged plan deviation in F-016's Notes, never a
silent adaptation. Two checks added at re-plan (rC2/rC5, rA4): (a) gate
range semantics — verified 2026-08-31 against reality, not assumed: the
gate runs ONLY in CI and ONLY on ranges (`.github/workflows/ci.yml` line 24,
`--gate "origin/<base>...<head>"` on PRs; line 33, `"${BASE}...HEAD"` on
main pushes), both local githooks run `af check --fast --changed` (no gate,
no tests), and `af_lib/gate.py` diffs a committed BASE...HEAD range; the
preflight re-confirms those two ci.yml lines and both hook bodies are
unchanged. (b) owns-membership — re-read F-009's and F-011's frontmatter:
the co-change/waiver claims assume `agents/verifier.md` ∈ F-011 `owns.code`
and F-011 `owns.docs` = `[docs/workflow.md]` (both verified 2026-08-31) and
F-009's owns as quoted in the Goal.

## Commits

**Re-planned 2026-08-31 after a build-discovered sequencing bug.** The bug
lives outside the panel's four inputs, in `af_lib/checks.py` (`check_tests`):
`af check --all` executes EVERY non-manual requirement `test:` of an
in-progress feature, and the `backlog → in-progress` flip must ride the
first content commit (build-router hard rule). The original commit 1 (doc +
R1-only test file, flip riding) therefore left the wall red with two exit-4
findings naming R2/R3's missing pytest nodes — verified empirically on the
build branch before any commit. Green-after-every-batch forces the first
content commit to carry the doc, ALL THREE test nodes, and every surface
those nodes assert on, atomically. What this replaces: the two-stage
test-file landing (original commits 1–2) collapses into one 10-file commit,
and F-009's prose reword moves to the bookkeeping commit. Same-diff shape
holds: the gate's `co_change` and `shipped_requirements` both evaluate the
BASE...HEAD range, not single commits (verified 2026-08-31, not assumed —
the gate's only invocations are CI's range-scoped ones and neither local
githook runs it; citations pinned in the Build preflight), so F-009's reword
+ Notes entry in commit 2 sit in the same diff as the owns-touch in commit
1; only round-1
A8's tighter same-COMMIT pairing is relinquished, while the machine-checked
halves (`tests/test_plan_command.py`, `docs/workflow.md`) stay in commit 1
with the wiring they assert. Unit-1 evidence already in the working tree
(the doc + the R1-only test file) is kept and extended, never discarded;
its deferral docstring is rewritten when R2/R3's nodes land.

1. `feat(F-016): add architecture principles doc, wire five-input panel` —
   `docs/ARCHITECTURE_PRINCIPLES.md`, `tests/test_architecture_principles.py`
   (all three nodes R1/R2/R3), `commands/plan.md`, `skills/planning/SKILL.md`,
   `agents/critic.md`, `agents/advocate.md`, `agents/verifier.md` (one word),
   `docs/workflow.md`, `tests/test_plan_command.py`, and F-016's own file
   (the `backlog → in-progress` flip riding its first content commit; the
   dead-glob rule is satisfied because both owned files land here). 10 files
   — at the 5–10 ceiling exactly, an atomicity forced by the wall (any split
   leaves a red batch), not batch laziness. ONE unconditional trailer
   (round-1 C8 reasoning unchanged: F-016's owns.code is empty, so no F-016
   waiver can ever be demanded):
   `Sync-Waived: F-011 tests: one-word analogy update (four-to-five) in
   verifier.md prose; no verifier behavior change` (F-011's docs half is
   satisfied by this commit's docs/workflow.md touch — owns-membership
   verified, see Build preflight). Ceiling contingency (rC3/rA3): commit 1
   admits no eleventh file — a preflight-discovered extra surface rides
   commit 2 if nothing in commit 1's test set asserts on it; otherwise set
   `blocked:` with a logged deviation in F-016's Notes for a human
   sequencing decision. Never a silent 11-file commit, never an improvised
   split (any split reds the wall by this preamble's own analysis).
2. `chore(F-016): reword F-009 R2, log panel widening; set R4 checkpoint
   blocker` — F-009's file (reworded R2 must-text + dated Notes entry, the
   `shipped_requirements` evidence for the range), `product/decisions/LOG.md`
   (the four→five protocol line; same PR as the widening it records), and
   F-016's own file (`blocked:` set naming the checkpoint below, per the
   build router's convention). 3 files — the coordination record round-1 C3
   demanded be pinned instead of improvised.
3. ACTIVATION CHECKPOINT (human-run, in a SCRATCH repo per F-009's
   checkpoint precedent — the demo feature never exists in this repo): seed
   the scratch repo via `af init` plus manual copies of VISION.md,
   ANTIPATTERNS.md, and the new ARCHITECTURE_PRINCIPLES.md (the known
   F-009-recorded adoption gap: init scaffolds none of them), mint a demo
   feature with a deliberate coupling problem there, run `/af:plan`.
   The plugin surfaces (`commands/plan.md`, `agents/critic.md`,
   `agents/advocate.md`, `skills/planning/`) must resolve from THIS build
   branch's checkout, never an installed/marketplace plugin version — load
   the plugin explicitly from the branch worktree, and the checkpoint's
   Notes entry records which plugin source actually ran (rC4; plugin-loading
   gaps have bitten real checkpoint runs before). Pass = a panel reviewer
   cites a concept by name — R4's must-text verbatim, the only pass; the
   spawn's input listing goes into the Notes entry as diagnostic evidence,
   never a pass (rC1); a draft-only citation is not a pass (round-1 C1). If
   /af:plan or `af` rejects the scratch setup, that discovery is itself
   logged (round-1 C9). Outcome lands as
   `chore(F-016): record R4 activation checkpoint` — F-016's file only:
   dated Notes entry + `blocked:` cleared. `/af:done F-016` only after that
   entry exists.

## Review

**Round 1.** Critic and advocate spawned fresh, in parallel, with exactly
the four pinned inputs (this plan, the feature file, VISION.md,
ANTIPATTERNS.md). Critic verdict: `shippable-once-fixed` (C1–C9, none at
blocker severity). Advocate verdict: `yes` (A1–A9 plus an explicit PROTECT
SET). No blocker and no contested finding — every accepted critic fix is
compatible with the protect set (C1 strengthens A5's checkpoint; C4's cap is
A3's own suggestion) — so **no round 2**, per the round-2 trigger rule.
Synthesis applied under "accept findings, judge fixes, preserve intent —
every accepted fix states what it replaces or defers."

PROTECT SET (advocate, preserved unchanged): both wiring altitudes together;
always-on ungated loading with its stated rationale; all eight concepts +
closed-list preamble; the three self-report habits in doc and SKILL.md; R4's
real-run checkpoint with `blocked:` until the dated Notes entry; pinned-
substring structural testing (neither headings-only nor prose grading); the
same-diff cross-feature edits; the honest-limits labels.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | major — R4's draft-OR-reviewer criterion lets the review-time half go unproven | Accepted, fix applied: pass criterion is now reviewer-citation (or doc verifiably in the spawn inputs); draft citation demoted to supplementary R3 evidence; R4's spec must-text reworded to match (backlog feature, session edit) |
| C2 | major — stray four-input wording in skills/planning/SKILL.md checked by nothing | Accepted, fix applied: R3's test gains the negative assertion (no "four inputs"/"four-input" in SKILL.md) — R3 owns the skill surface, cleaner than widening R2 |
| C3 | major — blocked:/Notes mechanics unpinned; commit 2 at the 10-file ceiling | Accepted, judged fix (critic offered LOG-or-F-009 move; F-009 stays same-commit per protect set): LOG.md moves to a pinned 2-file commit 3 with the blocked: set; checkpoint outcome gets its own named 1-file record commit [commit shape superseded by 2026-08-31 re-plan — see Commits preamble; the substance (pinned blocked:/Notes mechanics, named record commit) survives] |
| C4 | major — always-on fifth input has no size budget, names nothing it replaces | Accepted, fix applied (= A3): 8192-byte ceiling asserted in R1's test; Goal now states the #9 sentence — input budget is five (a sixth displaces one), deferrals named |
| C5 | minor — verifier.md one-word fix rests on hope | Accepted, fix applied: one labeled assert (verifier.md contains no "four-input") in R2's test, documented as prose-consistency, never an F-011 behavior claim |
| C6 | minor — R3's eight keywords unpinned, invites build-time improvisation | Accepted, fix applied: keywords pinned in Design 3c (cohesion / Feature over layer / Deep modules / volatile / deletion / Tactical / twice / special-purpose) |
| C7 | minor — plan cites mechanisms outside the panel's four inputs (line numbers, gate names, test nodes) | Accepted, fix applied: Build preflight pinned — re-grep every quoted string before editing; mismatches are logged deviations, never silent adaptations (all strings were grep-verified at plan time; the preflight guards drift) |
| C8 | minor — conditional F-016 waiver defers a knowable decision | Accepted, resolved now: co_change triggers on diff ∩ owns.code and F-016's owns.code is empty — conditional waiver deleted, F-011 trailer stated unconditionally |
| C9 | minor — transient demo feature's lifecycle unpinned | Accepted, judged fix: checkpoint moves to a scratch repo (F-009 precedent) — also resolves a hazard the critic couldn't see from four inputs: an untracked F-999 here would breach the ≤20 feature budget and redden the wall |
| A1 | endorsement — both wiring altitudes are the feature | Preserved; protect-set item 1 |
| A2 | suggestion — carry the always-on rationale into the doc's preamble | Accepted, fix applied: Design 1's preamble now carries a one-sentence version alongside the closed-list statement |
| A3 | suggestion — byte ceiling on the always-on doc | Accepted, same fix as C4 |
| A4 | endorsement — self-report habits must survive intact | Preserved; protect-set item 4 |
| A5 | endorsement — R4's checkpoint is the #5/#13 payload | Preserved and strengthened by C1's fix |
| A6 | constraint — commit 2 at ceiling; fixes may not add files | Accepted; C3's restructure gives commit 2 headroom (9 files), and no accepted fix added a file to it |
| A7 | observation — R2's blanket negative assert mildly brittle later | Accepted as-is per the advocate's own recommendation: it fails loud and closed, the right direction |
| A8 | endorsement — same-diff cross-feature shape is correct | Preserved; F-009's reword now rides the same COMMIT as its test change, tighter than before [same-COMMIT pairing superseded by 2026-08-31 re-plan — relinquished by name in the Commits preamble; the protected same-DIFF shape survives at the BASE...HEAD range] |
| A9 | endorsement — no compensating-for-agent-behavior smell | No change needed |

**Re-plan round (2026-08-31).** Trigger: /af:build's verify, with the
mandatory status flip applied, went red with two exit-4 findings naming
R2/R3's missing pytest nodes — `check_tests` (`af_lib/checks.py`) runs every
non-manual requirement test of an in-progress feature, which the panel could
not see from its four inputs. The `## Commits` section was restructured (see
its preamble) and the panel re-spawned fresh, in parallel, same four pinned
inputs, with an explicit ask to audit the restructure against round-1's
dispositions and protect set. Critic verdict: `shippable-once-fixed`
(rC1–rC6, none at blocker severity). Advocate verdict: `qualified yes`
(rA1–rA7; round-1 protect set verified intact item-by-item, carried forward
plus two new items: commit 1's atomicity rationale — no accepted fix may
split it or grow it past 10 files — and the preamble's named-relinquishment
sentence, which later revisions must not edit away). No blocker and no
contested finding — rC2's failure scenario was closed by direct session
verification rather than left open — so no second round of this cycle.
Synthesis applied under "accept findings, judge fixes, preserve intent —
every accepted fix states what it replaces or defers."

| # | Finding (severity) | Disposition |
|---|---|---|
| rC1 | major — plan's R4 pass criterion carried an or-branch (spawn-listing) the spec's must-text does not have; the only activation gate weakened to existence-not-activation | Accepted, fix applied: or-branch deleted from Tests R4 and the checkpoint's pass line; spawn-listing demoted to diagnostic evidence recorded in the checkpoint Notes entry. What this replaces: round-1 C1's disjunction — the spec's stricter criterion is the pass, no spec edit needed |
| rC2 | major — the restructure's BASE...HEAD range-semantics claim was asserted, not verified; per-commit gates would red commit 2 mid-build (= rA4) | Accepted, resolved at re-plan time by verification outside the panel's inputs: the gate runs ONLY in CI on ranges (ci.yml lines 24/33), both local githooks run `af check --fast --changed` (no gate, no tests), `af_lib/gate.py` diffs BASE...HEAD. Citations pinned in preamble + Build preflight, which now re-confirms those lines. Replaces the critic's scratch-branch dry-run (direct verification is stronger); the per-commit fallback is moot |
| rC3 | minor — commit 1 at the 10-file ceiling with no pinned contingency for a preflight-discovered 11th surface (= rA3) | Accepted, fix applied: ceiling-contingency sentence pinned in commit 1 — extra surface rides commit 2 when nothing in commit 1's test set asserts on it, else `blocked:` + logged deviation; never a silent 11-file commit or improvised split |
| rC4 | minor — checkpoint doesn't pin where /af:plan's panel definitions resolve from; an installed plugin version would test the wrong artifact | Accepted, fix applied: plugin surfaces pinned to the build branch's checkout, loaded explicitly from the branch worktree; the checkpoint Notes entry records which plugin source actually ran |
| rC5 | minor — Sync-Waived trailer's docs-half claim assumed F-011 owns-membership unverified | Accepted, resolved: F-011 frontmatter read 2026-08-31 — `agents/verifier.md` ∈ owns.code, owns.docs = `[docs/workflow.md]`; owns-membership re-check added to the Build preflight |
| rC6 | minor — round-1 table rows C3/A8 contradicted the restructured Commits (mirror drift inside one file) | Accepted, fix applied: both rows annotated with bracketed superseded-by notes; round-1 history preserved, never rewritten |
| rA1 | verification — re-plan relinquishes exactly what it names; protected same-diff shape survives at range level | No change needed |
| rA2 | verification — round-1 protect set intact item-by-item | No change needed |
| rA3 | constraint — at-ceiling guard must transfer to commit 1 | Accepted, same fix as rC3 |
| rA4 | risk — range-semantics premise unverified | Accepted, same resolution as rC2 |
| rA5 | verification — round-1 C3's substance survives the commit merge | No change needed |
| rA6 | endorsement — pure sequencing collapse, no accretion, compensates for checker reality not agent behavior | Preserved |
| rA7 | endorsement — no scope cowardice; forced atomicity honestly justified | Preserved |
