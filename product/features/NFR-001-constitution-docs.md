---
id: NFR-001
title: Constitution & meta-docs ownership
status: backlog
parent: null
blocked: null
personas: [maintainer]
owns:
  code: []
  tests: []
  docs: [CLAUDE.md, README.md, docs/ANTIPATTERNS.md, docs/SESSION_HYGIENE.md, docs/CAPABILITIES.md]
requirements:
  - id: R1
    must: "The constitution and meta-docs stay accurate to the framework's actual state; reviewed by a human at each phase boundary"
    manual: true
---
## Why

F-003's reverse-ownership check demands an in-progress/shipped owner for every
non-exempt file. The constitution docs are living documents, not gate code — giving
them a real owner (this NFR) beats growing a hardcoded exempt list, and exercises the
NFR-NNN path for the first time. Cross-cutting by nature: these docs constrain every
feature.

## Notes / decisions

- 2026-08-23 [decision] Created per F-003 plan review (amendment 2 / finding A2): owner
  for constitution docs instead of exempt-list growth. Requirement is manual — content
  accuracy is human-owned, phase-boundary cadence.

## Acceptance review

(pending — written by the verifier at /af:done)
