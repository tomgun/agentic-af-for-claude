---
id: F-014
title: Retro & promotion rule (/af:retro)
status: in-progress
parent: null
blocked: null
personas: [maintainer, product-owner]
owns:
  code: [commands/retro.md, af_lib/retro.py]
  tests: [tests/test_retro.py]
  docs: [docs/retro.md]
requirements:
  - id: R1
    must: "/af:retro counts Sync-Waived trailers and skipped behavioral rules from git history"
    test: "python3 -m pytest tests/test_retro.py::test_counts_waivers_and_skips -q"
  - id: R2
    must: "3+ occurrences of the same waived/skipped rule produce a proposal to promote it into an af check rule — or to demote/delete a gate that is too noisy"
    test: "python3 -m pytest tests/test_retro.py::test_promotion_threshold -q"
  - id: R3
    must: "/af:retro audits shipped features for spec-vs-reality drift (the content-truth boundary the gates cannot reach)"
    test: "python3 -m pytest tests/test_retro.py::test_shipped_drift_audit -q"
  - id: R4
    must: "/af:retro runs at every phase boundary; a phase is not closed without it"
    test: "python3 -m pytest tests/test_retro.py::test_phase_boundary_run -q"
  - id: R5
    must: "The retro lists deletion candidates: anything built but unused since the previous phase"
    test: "python3 -m pytest tests/test_retro.py::test_deletion_candidates -q"
---
## Why

The learning loop, in git instead of machine-local memory: a behavioral rule skipped 3+ times is
misclassified and gets promoted to structure; a gate waived constantly gets fixed or deleted.
The deletion-candidate list guards against the failure that killed v5 — the deletion phase that
never ran.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 5) / old-repo capability: learning loop (memory
  seed / behavioral corrections / insight capture) + the promotion-rule principle from PRINCIPLES.md.
- 2026-08-30 [Discovered] owns.code gains af_lib/retro.py — the deterministic backend for R1/R2/R5, mirroring F-010's af_lib/backlog.py precedent; commands/retro.md alone can't host genuinely deterministic counting/threshold/reference-scan logic

## Acceptance review

(pending — written by the verifier at /af:done)
