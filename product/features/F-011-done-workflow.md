---
id: F-011
title: Done workflow (/af:done)
status: shipped
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [commands/done.md, agents/verifier.md, skills/completing/]
  tests: [tests/test_done_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:done runs af check plus the feature's requirement tests before anything else, and stops on red"
    test: "python3 -m pytest tests/test_done_command.py::test_runs_check_and_tests_first -q"
  - id: R2
    must: "A fresh-context verifier subagent diffs the spec against actual behavior, tests, and docs, and writes an ## Acceptance review section with verdict: match|mismatch, reviewed-sha (PR head), and per-requirement notes"
    test: "python3 -m pytest tests/test_done_command.py::test_verifier_writes_acceptance_review -q"
  - id: R3
    must: "/af:done refuses the shipped flip on verdict: mismatch or when reviewed-sha is stale relative to the PR head (post-review fixes force a re-run)"
    test: "python3 -m pytest tests/test_done_command.py::test_refuses_mismatch_or_stale_sha -q"
  - id: R4
    must: "Requirements marked manual: true are re-verified with the human at /af:done and the outcome recorded in the Acceptance review"
    test: "python3 -m pytest tests/test_done_command.py::test_manual_requirements_recorded -q"
  - id: R5
    must: "The status flip to shipped rides inside the feature's own PR — no separate state commit ever"
    test: "python3 -m pytest tests/test_done_command.py::test_flip_rides_in_feature_pr -q"
---
## Why

Mechanics prove linkage and co-change; they cannot prove a test genuinely asserts its must: or
that docs are truthful. The verifier pass owns that content-truth boundary, and the gate consumes
its verdict + head SHA — no shipped flip without a current match. Shipped ≠ accepted: agents mark
shipped, humans accept by merging.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability cap 2 + cap 8
  (Spec-Driven Development "done = requirements verified"; Spec Contracts & Migration
  verdict + SHA consumption).
- 2026-08-28 [Discovered] 2026-08-28 plan panel round 1 (C1-C8/A1-A10, no round 2): zero backend LOC — gate verdict+freshness consumption shipped in F-003; two compatibility round-trips through the real gate parser added to tests (pinned verifier format parses; in-progress mismatch review is gate-inert)
- 2026-08-28 [Discovered] 2026-08-28 activation checkpoint contract: scratch repo via af init (vendors ./bin/af — verified); scenarios red (stop before verifier), green+manual (match review + one-commit flip), stale (post-review edit refuses flip); human-started, zero artifacts here
- 2026-08-28 [Discovered] 2026-08-28 ratchet extension: from F-011-shipped, shipped flips ride /af:done; F-011's own flip is the first mandatory in-repo use
- 2026-08-28 [Discovered] activation checkpoint passed in a fresh session (2026-08-28): /af:done loaded from the plugin against an af-init scratch repo per the pinned fixture (init vendored ./bin/af, re-verified live; ./bin/af check --all --strict asserted running BEFORE scenario (i); fixture: one in-progress feature with pytest R1 + manual R2 owning a code+test+doc triple, plan file present). (i) RED — committed regression → stopped at step 1 with the finding relayed verbatim, no verifier spawn, no flip; (ii) GREEN — fix committed, human confirmed R2 verbatim ('yes. greet() produced a natural sentence with the given name'), fresh verifier wrote match @ scratch head 3eaa415, review + shipped flip landed as ONE approved commit touching only the feature file, post-flip af check --fast --changed ok relayed verbatim; (iii) STALE — fresh verifier review then a post-review owned-file amend → freshness guard saw two porcelain paths at an unchanged head, flip refused, stale review discarded, re-run demanded. Zero artifacts in this repo
- 2026-08-31 [Discovered] /af:retro's first real run (2026-08-30) found stale 'manual per the founding plan until F-012 ships; /af:build thereafter' phrasing in commands/done.md, skills/completing/SKILL.md, and docs/workflow.md — F-012 shipped long ago, so this future-tense hedge was inaccurate content drift, not a requirements/owns change. Corrected all three to plain present-tense text naming /af:build as the fix-loop's home; tests/test_done_command.py's F-012-substring tripwire updated to assert on /af:build instead, since the wording it was pinning no longer exists.
- 2026-09-07 [Discovered] Coordinated F-017 edit: agents/verifier.md gained the pinned per-requirement Code-quality bullet (check implementation against docs/CODE_QUALITY.md's concepts; violations cited by name; must-breaking violation = mismatch, otherwise a named note never silently dropped); tests/test_done_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-08 [Discovered] Coordinated F-019 edit: agents/verifier.md gained the pinned per-requirement Security bullet (check implementation against docs/SECURITY_PRINCIPLES.md's concepts; violations cited by name; must-breaking violation = mismatch, otherwise a named note never silently dropped) — deliberately parallel to the Code-quality bullet's shape; nothing else in the file changed, one-writer contract and example block untouched. tests/test_done_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-13 [Discovered] Coordinated F-017 edit (2026-09-13): the verifier's Per requirement theater bullet now requires at least one mutation probe per test node (scratch copy, break the must's behavior, rerun, require red, name probe and result in the note; a green probe is theater -> mismatch). Positional pin in tests/test_code_quality_doc.py; test_done_command.py's own pins unchanged.
- 2026-09-23 [Discovered] Coordinated F-022 edit (2026-09-23, commit 8f73e03): agents/verifier.md gained one whole-feature Plan review bullet at the end of the Per requirement list — the plan's ## Review must end with outcome: converged, the last round paragraph's inline verdicts must all be in their accepting sets (a converged over a reject/no is the hand-written abuse that promotes the outcome line to af check), and every disposition marked accepted must be present in the plan section it names; an unapplied acceptance, an off-set inline verdict or a missing/escalated outcome line is a named note on the feature, a plan with no ## Review at all is a mismatch (ANTIPATTERNS 10). Nothing else in the file changed — one-writer contract, example block and the two 'cite any violated concept by name' bullets untouched, so tests/test_done_command.py's pins hold unedited; the new bullet is pinned by tests/test_plan_command.py::test_review_outcome_line (F-022's file). Rationale in LOG 2026-09-23 (F-022 entry).

## Acceptance review

- verdict: match
- reviewed-sha: 7f33033
- date: 2026-08-28
- R1: test_runs_check_and_tests_first genuinely tripwires the ordering — an
  index compare on router text fails if the verifier spawn ever precedes
  `./bin/af check --all --strict`; stop-on-red, no-fix-loop (F-012 named,
  no dead reference), and both preconditions (in-progress status, clean
  tree) pinned in router and skill. Ran the command live: green at this SHA.
  Firing evidence beyond text: checkpoint scenario (i) RED — stop at step 1,
  no verifier spawn, no flip (recorded in Notes, commit 7f33033)
- R2: agents/verifier.md carries the full pinned contract (fresh context,
  mismatch-by-default, single-Edit-target license with honest label,
  wholesale replace, writes-NOTHING abort on dirty tree / SHA mismatch,
  verdict grammar + reviewed-sha). The C1 round-trip is real, not theater:
  the exact example block is fed through af_lib/gate.py's `_review` and I
  re-ran the parse independently — ('match', '3f2a9c1'); the pending stub
  parses to (None, None), confirming inertness before review. One-writer
  rule pinned on both session surfaces. Live firing evidence: this review
  is being written by that verifier, spawned via /af:done in this repo
- R3: mismatch path (relay verbatim, evidence commit, STAYS in-progress) and
  the staleness mechanic as two LITERAL commands (head-SHA equality +
  porcelain listing exactly the feature file) pinned verbatim in router and
  skill; the C7 round-trip drives the REAL gate with an in-progress feature
  carrying a mismatch review on a non-flipping range and asserts zero
  findings — inertness verified, not assumed. Structural half confirmed
  present in af_lib/gate.py (verdict: match required, sha resolution,
  ancestry, feature-file-at-sha checks) — owned by test_gate.py, not
  re-claimed. Checkpoint scenario (iii) STALE exercised the refusal live
- R4: manual protocol pinned — router index compare puts manual
  re-verification before the verifier spawn; unconfirmed → mismatch and
  never-auto-confirmed pinned in router, skill (with the F-013 headless
  consequence), and verifier (`RN (manual): human confirmed — <outcome>`).
  Checkpoint scenario (ii) exercised it with a verbatim human outcome.
  F-011 itself carries no manual: true requirements — spawn prompt and
  frontmatter agree (all five R's have pytest nodes)
- R5: one-commit review+flip rule, never-a-separate-state-commit, the commit
  message shape, post-flip-red = flip UNSOUND (C4), no-auto-commit (C8),
  and shipped ≠ accepted all pinned in router and skill; budget assertions
  are deltas (no budgets finding names commands/skills/CLAUDE.md/LOC —
  confirmed green via check_budgets on the real repo) plus existence of the
  three new files. This very flip is the requirement's first in-repo
  execution: review + flip ride F-011's own PR branch as one commit
- docs: docs/workflow.md /af:done section matches behavior as implemented —
  the sequence table mirrors the skill step-for-step; the "what pytest
  proves" split is truthful (I verified both round-trips call the real
  parser); the gate claims (verdict: match, reviewed-sha ancestry, two-part
  freshness) match gate.py; "CI re-runs the requirement tests" matches
  ci.yml (`af check --all --strict --gate` on PR range and main); ratchet
  extension and named residual (post-review must-softening → human merge)
  both stated; frontmatter summary updated to include /af:done
- notes: existence ≠ activation satisfied twice over — the human-attested
  three-scenario checkpoint (blocked at 74f0ddb, pass recorded + unblocked
  at 7f33033, scratch head 3eaa415) and this review itself as live firing
  of router + verifier. Honest residual, by design and labeled everywhere:
  the pytest nodes are content tripwires that cannot prove session
  obedience — that stays with the checkpoint, the F-003 gate at merge, and
  the human. test_refuses_mismatch_or_stale_sha's C7 leg asserts a
  zero-findings claim (inertness), so it would not catch a gate that flags
  nothing — the positive-direction gate assertions live in test_gate.py,
  which owns them. No unnamed debts found
