---
id: F-012
title: Build & verify-fix loop (/af:build)
status: in-progress
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [commands/build.md, skills/implementing/]
  tests: [tests/test_build_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:build F-NNN assembles per-task context from ONLY the feature file, its plan, its owns files, VISION.md, and ANTIPATTERNS.md — nothing else"
    test: "python3 -m pytest tests/test_build_command.py::test_minimal_context_assembly -q"
  - id: R2
    must: "Implementation runs in a fresh subagent on the feature's own branch, returning results as files, not conversation state"
    test: "python3 -m pytest tests/test_build_command.py::test_fresh_subagent_own_branch -q"
  - id: R3
    must: "The build ends with af check plus the feature's tests; on red it spawns a fix subagent from the failure output, re-runs, and after at most 3 iterations stops and reports"
    test: "python3 -m pytest tests/test_build_command.py::test_verify_fix_loop_max_3 -q"
  - id: R4
    must: "/af:build on a new feature recommends /clear when prior-task context is detected in the session"
    test: "python3 -m pytest tests/test_build_command.py::test_recommends_clear -q"
  - id: R5
    must: "A feature is never marked done while checks or tests are red"
    test: "python3 -m pytest tests/test_build_command.py::test_never_done_on_red -q"
---
## Why

Operationalizes the first-class design rule "LLMs get work in small batches with essential
context": frontmatter-first specs, per-task context assembly, fresh subagent per unit, and a
bounded verify-fix loop with zero custom engine code — the platform's subagents do the looping.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-030 (Autonomous
  Execution Engine / VerifyLoop, reduced to a skill-driven loop with max 3 iterations).
- 2026-08-29 [Discovered] activation checkpoint pinned (plan commit 3): human-started scratch-repo session, four scenarios — green path, deterministic constructed-red fix loop, max-3 stop with zero commits, /clear recommendation
- 2026-08-29 [Discovered] router landed ~90 lines vs the plan's ~34 estimate — plan-pinned preconditions/steps don't fit 34; A9 overflow rule honored in the load-bearing sense (full contract in the skill, no hard line trimmed)
- 2026-08-29 [Discovered] zero-LOC confirmed at build: counter unchanged (~2130/3000); no-arg /af:build (queue top via af backlog next) is best-effort until first real use — no Rn covers it
- 2026-08-29 [Discovered] activation checkpoint PASSED (fresh Sonnet sessions, installed plugin, scratch fixtures): (i) green path with flip riding batch 1, (ii) constructed-red repaired by the fix loop, (ii-b) exactly-3-iteration stop with zero commits and license held, (iii) /clear recommended before any spawn; bonus: full /af:done cycle passed against the fixture

## Acceptance review

(pending — written by the verifier at /af:done)
