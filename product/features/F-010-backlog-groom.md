---
id: F-010
title: Backlog & groom
status: backlog
parent: null
blocked: null
personas: [product-owner, maintainer]
owns:
  code: [commands/groom.md, af_lib/backlog.py]
  tests: [tests/test_backlog.py]
  docs: [docs/backlog.md]
requirements:
  - id: R1
    must: "The BACKLOG.md Queue lists backlog-status features only; a queue entry whose feature is no longer backlog is stale, not an error"
    test: "python3 -m pytest tests/test_backlog.py::test_queue_backlog_only -q"
  - id: R2
    must: "Feature PRs never edit BACKLOG.md: the gate ignores stale queue entries, and /af:groom sweeps them in its own commits — queue order changes only in groom commits"
    test: "python3 -m pytest tests/test_backlog.py::test_stale_entries_and_groom_sweep -q"
  - id: R3
    must: "The Ideas section accepts intake entries with [bug] and [feedback] tags (successor to ISSUES.md and FEEDBACK_LOG.md)"
    test: "python3 -m pytest tests/test_backlog.py::test_ideas_intake_tags -q"
  - id: R4
    must: "/af:build with no argument takes the top non-stale Queue entry"
    test: "python3 -m pytest tests/test_backlog.py::test_build_takes_queue_top -q"
  - id: R5
    must: "af status and /af:groom group and filter features by area: for a monorepo portfolio view"
    test: "python3 -m pytest tests/test_backlog.py::test_area_grouping -q"
---
## Why

An ordered queue that is conflict-tolerant by design: because feature PRs never touch BACKLOG.md,
the every-PR-conflicts-with-every-PR failure mode is dead. Groom owns ordering, epic breakdown
(parent:), and stale-entry sweeps in its own commits; Ideas is the single intake channel for
bugs and feedback.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-006 + cap 6
  (Ordered Backlog; BACKLOG.json → human-readable markdown, ISSUES/FEEDBACK folded into Ideas).

## Acceptance review

(pending — written by the verifier at /af:done)
