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

## Acceptance review

(pending — written by the verifier at /af:done)
