---
id: F-001
title: Feature spec format
status: in-progress
parent: null
blocked: null
personas: [maintainer, product-owner]
owns:
  code: [af_lib/spec.py]
  tests: [tests/test_spec.py]
  docs: [docs/spec-format.md]
requirements:
  - id: R1
    must: "Frontmatter of every product/features/**/*.md parses and validates: required fields present, status in enum, requirement entries have must + (test or manual)"
    test: "python3 -m pytest tests/test_spec.py::test_schema_validation -q"
  - id: R2
    must: "IDs are unique repo-wide; a duplicate ID is a blocking check failure"
    test: "python3 -m pytest tests/test_spec.py::test_duplicate_id -q"
  - id: R3
    must: "NFR-NNN files use the identical format and are parsed by the same code path"
    test: "python3 -m pytest tests/test_spec.py::test_nfr_same_format -q"
  - id: R4
    must: "A file with broken YAML is reported with its path and does not crash the parser (callers decide fail-hard vs fail-soft)"
    test: "python3 -m pytest tests/test_spec.py::test_corrupt_frontmatter -q"
---
## Why

The spec format is the framework's product-management core: the frontmatter is the machine-checkable
half of a feature (identity, lifecycle, ownership links, requirements), the body is the human half
(intent, decisions, acceptance review). Everything else — gates, status derivation, the done
workflow — consumes this format, so it ships first and this very file is its first instance.

## Notes / decisions

- 2026-08-23 [decision] Format defined in docs/spec-format.md; this feature is in-progress until
  the Phase 1 parser (af_lib/spec.py) validates the format against its own spec files in CI.
- 2026-08-23 shipping condition met: the parser landed via PR #1, and the CI wall (PR #2)
  runs it against the repo's own spec files on every run (green on main). This PR adds the
  YAML-subset contract + status-semantics/reviewed-sha clarifications to docs/spec-format.md
  (plan-review findings C4/C13, diff-critic finding F4) and flips to shipped.

## Acceptance review

(pending — written by the verifier at /af:done)
