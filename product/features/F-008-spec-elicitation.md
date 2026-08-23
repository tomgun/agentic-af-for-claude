---
id: F-008
title: Spec elicitation (/af:spec)
status: backlog
parent: null
blocked: null
personas: [product-owner, maintainer]
owns:
  code: [commands/spec.md, skills/spec-writing/]
  tests: [tests/test_spec_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:spec runs an interview flow — idea → goal → users/personas → acceptance-shaped requirements → owns skeleton → open questions captured into blocked: — producing a schema-valid feature file"
    test: "python3 -m pytest tests/test_spec_command.py::test_interview_flow_output -q"
  - id: R2
    must: "/af:spec F-NNN evolves an existing feature file, marking implementation-time findings with [Discovered] and updating requirements rather than creating a new file"
    test: "python3 -m pytest tests/test_spec_command.py::test_evolve_mode_discovered -q"
  - id: R3
    must: "/af:spec mints the next free ID from main, also checking open PRs via gh when available; parallel collisions are caught by the duplicate-ID gate check"
    test: "python3 -m pytest tests/test_spec_command.py::test_id_minting -q"
---
## Why

The PM front door and the missing front half of the old loop: this is where detailed requirements
actually get made, in an acceptance-shaped form the checker and gates can consume. Starting rough
is OK (2–3 bullets are a valid spec); the same command carries [Discovered] evolution back into
the spec so it stays the source of truth.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-002 + cap 15
  (Spec-Driven Development, Project Kickoff; successor to the writing-specs skill).

## Acceptance review

(pending — written by the verifier at /af:done)
