---
id: F-002
title: af check core + CI wall
status: backlog
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [af_lib/checks.py, af_lib/cli.py, bin/af, .github/workflows/ci.yml]
  tests: [tests/test_checks.py, tests/test_cli.py]
  docs: [docs/checks.md]
requirements:
  - id: R1
    must: "af check validates the frontmatter of every product/features/**/*.md against the spec-format schema and exits nonzero on any violation, printing the failing path and field"
    test: "python3 -m pytest tests/test_checks.py::test_schema_validation_all_files -q"
  - id: R2
    must: "Reference checks are scoped by status: a backlog feature referencing a not-yet-written test file stays green, while a shipped feature's requirement tests are executed and must pass on every CI run"
    test: "python3 -m pytest tests/test_checks.py::test_status_scoped_refs -q"
  - id: R3
    must: "A duplicate feature ID anywhere under product/features/ is a blocking failure, and any internal exception in af check exits nonzero (fail-closed, never fail-open)"
    test: "python3 -m pytest tests/test_checks.py::test_duplicate_id_and_fail_closed -q"
  - id: R4
    must: "Budget checks block when CLAUDE.md exceeds 60 lines or 6KB, when custom LOC counted by af's built-in counter over bin/ af_lib/ .githooks/ (tests excluded; non-blank non-comment lines) exceeds 3000, or when counts exceed hooks 2, skills 8, commands 12, features 20"
    test: "python3 -m pytest tests/test_checks.py::test_budget_checks -q"
  - id: R5
    must: "af check supports --fast, --changed, and --all modes, and .github/workflows/ci.yml runs af check --all --strict with fetch-depth: 0 as the required status check"
    test: "python3 -m pytest tests/test_cli.py::test_modes_and_ci_workflow -q"
  - id: R6
    must: "Branch protection on main requires the CI wall job so a red check blocks merge; verified by activation evidence recorded in the acceptance review (PR blocked until green; lying-spec PR shown merge-blocked)"
    manual: true
---
## Why

The deterministic checker is the framework's primary wall: out-of-session, un-bypassable,
fail-closed. CI is the source of enforcement truth — local hooks and Claude hooks only mirror it.
Phase 1's proof is that CI goes red when F-001's own spec lies.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 1) / old-repo capability F-009 + DEV-002 + cap 12
  (Quality Gates); shipped-requirement protection (cap 8) folds into this checker + F-003.
- 2026-08-23 [decision] R4 reworded cloc → built-in counter (a gate must not depend on an
  optional external tool) and count budgets folded in; R6 (manual) added for wall-activation
  evidence. Plan review findings C1/C2/A1/A4.

## Acceptance review

(pending — written by the verifier at /af:done)
