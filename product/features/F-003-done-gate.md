---
id: F-003
title: Done gate
status: backlog
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [af_lib/gate.py]
  tests: [tests/test_gate.py]
  docs: [docs/gates.md]
requirements:
  - id: R1
    must: "On the PR range to main, a diff touching a feature's owns.code without also touching its owns.tests AND owns.docs is blocked unless a Sync-Waived trailer applies; pure renames/moves (git rename detection) are exempt"
    test: "python3 -m pytest tests/test_gate.py::test_co_change_and_waiver -q"
  - id: R2
    must: "Reverse ownership check applies post-baseline: new or changed code owned by no feature is blocked, and unowned tests/docs are blocked in --strict mode"
    test: "python3 -m pytest tests/test_gate.py::test_reverse_ownership -q"
  - id: R3
    must: "Changing the requirements of a shipped feature is blocked unless the same diff adds a ## Notes / decisions entry to that feature file"
    test: "python3 -m pytest tests/test_gate.py::test_shipped_requirements_protection -q"
  - id: R4
    must: "A PR may flip status: only for features whose owned files it touches, and the count of in-progress features evaluated against main must not exceed wip_limit (default 2)"
    test: "python3 -m pytest tests/test_gate.py::test_status_flip_and_wip_limit -q"
  - id: R5
    must: "A flip to shipped requires an ## Acceptance review with verdict: match whose reviewed-sha equals the PR head SHA; a retiring PR is exempt from owns checks and may delete the feature's requirement tests, given a decisions entry"
    test: "python3 -m pytest tests/test_gate.py::test_shipped_flip_and_retire -q"
---
## Why

The done gate is how "shipped means code, tests, and docs all match the spec" becomes mechanical
where mechanics can reach: diff-based co-change on owns globs, reverse ownership, shipped
protection, and verdict + head-SHA consumption. Waivers are commit trailers only — cheap to
grant, impossible to grant silently, counted by /af:retro.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-012 + cap 3
  (Atomic Delivery, Documentation Drift & Lifecycle).

## Acceptance review

(pending — written by the verifier at /af:done)
