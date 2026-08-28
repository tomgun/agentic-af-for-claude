---
id: F-011
title: Done workflow (/af:done)
status: in-progress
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

## Acceptance review

(pending — written by the verifier at /af:done)
