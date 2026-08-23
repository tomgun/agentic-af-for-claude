---
id: F-001
title: duplicate id on purpose (Phase 1 proof)
status: backlog
owns:
  code: []
  tests: []
  docs: []
requirements:
  - id: R1
    must: "this file exists only to prove the duplicate-ID check fires in CI"
    test: "true"
---
## Why
Phase 1 proof: CI must go red on a lying spec. Never merge.
