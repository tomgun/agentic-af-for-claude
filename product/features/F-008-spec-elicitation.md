---
id: F-008
title: Spec elicitation (/af:spec)
status: in-progress
parent: null
blocked: null
personas: [product-owner, maintainer]
owns:
  code: [af_lib/specgen.py, commands/spec.md, skills/spec-writing/]
  tests: [tests/test_spec_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:spec runs an interview flow (idea → goal → users/personas → acceptance-shaped requirements → owns skeleton → open questions captured into blocked:) whose file-writing half is deterministic: an af backend renders structured interview output into a schema-valid feature file that passes af's own parser and fast checks; the interview's content quality stays owned by plan review and the verifier, never asserted by pytest"
    test: "python3 -m pytest tests/test_spec_command.py::test_interview_flow_output -q"
  - id: R2
    must: "/af:spec F-NNN evolves the existing feature file in place — never creating a second file for the same ID — marking implementation-time findings as dated [Discovered] entries in ## Notes / decisions; the backend's evolve mode refuses an unknown ID and leaves unrelated file content byte-identical"
    test: "python3 -m pytest tests/test_spec_command.py::test_evolve_mode_discovered -q"
  - id: R3
    must: "ID minting is deterministic and collision-averse: next ID = max existing + 1 (never gap-filling — retired/renamed IDs stay dead), scanning product/features/** on the current checkout and open-PR head branches via gh when available (silently degrading to local-only without gh); parallel collisions remain caught by the duplicate-ID gate check"
    test: "python3 -m pytest tests/test_spec_command.py::test_id_minting -q"
  - id: R4
    must: "/af:spec never edits BACKLOG.md (queue order changes only in groom commits — the anti-conflict rule); the command file stays a thin router with the elicitation knowledge in skills/spec-writing/, and both land within CI budgets (commands <=12, skills <=8)"
    test: "python3 -m pytest tests/test_spec_command.py::test_no_backlog_edit_and_budgets -q"
---
## Why

The PM front door and the missing front half of the old loop: this is where detailed requirements
actually get made, in an acceptance-shaped form the checker and gates can consume. Starting rough
is OK (2–3 bullets are a valid spec); the same command carries [Discovered] evolution back into
the spec so it stays the source of truth.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-002 + cap 15
  (Spec-Driven Development, Project Kickoff; successor to the writing-specs skill).
- 2026-08-24 [decision] spec evolved at /af:spec against repo reality: (1) the original R1-R3
  pointed pytest at an LLM interview — dishonest tests. Requirements reworded around the
  F-007-established split: deterministic halves (file rendering, evolve-in-place, ID minting)
  live in an af backend and are pytest-asserted; interview content quality stays with plan
  review + verifier (content truth, not mechanics). (2) "next free ID" disambiguated to
  max+1, never gap-filling — a resurrected retired ID would collide with history. (3) R4
  added: /af:spec must not edit BACKLOG.md (founding anti-conflict rule: queue changes only
  in groom commits) and the router-plus-skill layout rides within CI budgets. LOC headroom
  checked: 1676/3000 before this feature.
- 2026-08-24 [decision] panel round 1 (C1-C12/A1-A10, dispositions in the plan's ## Review):
  R4's enforcement split stated honestly (C6) — pytest covers the backend tripwire and budget
  deltas; the LLM-behavior half (a session editing BACKLOG.md) is prose-enforced in the router
  and verifier-checked, with the named escalation being a gate check via the promotion rule if
  it recurs. Emitter hardened against our own parser's comment-stripping/coercion (C1,
  blocker); evolve/new gained fail-closed injection guards for gate-trusted body sections
  (C2). Version-skew degrade for pre-F-008 vendored checkers: stop + `af init --upgrade`,
  never hand-write (C5).
- 2026-08-24 [decision] owns staged under the dead-glob rule (in-progress features may
  not hold globs matching no file): commit 1 carries af_lib/specgen.py + tests only;
  commands/spec.md + skills/spec-writing/ join owns.code in commit 2, docs/workflow.md
  joins owns.docs in commit 3 — each glob lands in the commit that creates its file.
- 2026-08-24 [Discovered] activation checkpoint passed in a fresh session (2026-08-24): router + spec-writing skill loaded from the plugin; (a) interview mode against a scratch repo minted F-001 and rendered a schema-valid file via af spec new (only check finding: scratch repo's own missing CLAUDE.md); (b) evolve appended one dated entry to a scratch F-004 copy, byte-identical elsewhere, unknown ID F-999 refused exit 1

## Acceptance review

(pending — written by the verifier at /af:done)
