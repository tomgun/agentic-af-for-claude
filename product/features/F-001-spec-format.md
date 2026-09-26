---
id: F-001
title: Feature spec format
status: shipped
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
- 2026-09-26 [Discovered] Coordinated F-023 edit (2026-09-25, commit ea7efe8): af_lib/spec.py gained the optional `lenses:` frontmatter field — Feature.lenses, `lenses` in _FIELDS, and the optional-list validation loop now covers personas/platforms/lenses with the existing message shape (`lenses: must be a list of strings, got …`); absent = None = valid; the unknown-key policy and every other field are untouched. docs/spec-format.md gained the `lenses` row in the frontmatter table and a `## Lens docs` section: the per-doc template, its shape rules, the 90-day staleness exemption, and the 13-row catalog as a menu (four seeded, the four `none` code-time cells as the anti-mirror rule). tests/test_spec.py pins the non-list value as a `lenses:`-named schema error. af_lib/spec.py is now co-owned with F-023 (an owns overlap, surfaced as info). Rationale: LOG 2026-09-26 (F-023 entry).

## Acceptance review

- verdict: match
- reviewed-sha: e266243
- date: 2026-08-23
- R1: `pytest tests/test_spec.py::test_schema_validation -q` passed; genuine — validates
  all 14 repo spec files clean, then asserts field-named errors for missing
  title/must/requirements/owns.docs, bad status enum, bad id, missing test-or-manual,
  and accepts `manual: true`.
- R2: `pytest tests/test_spec.py::test_duplicate_id -q` passed; genuine — two files
  sharing F-100 yield exactly one error naming the id and both paths; blocking is real:
  checks.py surfaces it as a Finding and cli.py returns exit 1 on any finding.
- R3: `pytest tests/test_spec.py::test_nfr_same_format -q` passed; genuine — NFR-001
  goes through the identical load_features/validate path (single ID_PATTERN accepts
  both F- and NFR-), and validates clean.
- R4: `pytest tests/test_spec.py::test_corrupt_frontmatter -q` passed; genuine —
  anchor/mis-indent/unterminated files each reported with path + `line N:` message
  while the good file survives; also asserts parse_frontmatter returns errors as data
  (never raises) and covers comment/quote/inline-list edge cases.
- docs: truthful — schema table matches validate() exactly; all 8 spot-checks of the
  YAML-subset section reproduce documented behavior verbatim (`x: 123` → string "123";
  `blocked: what's next? # ask` → `"what's next?"`; `owns: - x` → line-2
  sequence-entry error; unquoted `: ` accepted; duplicate keys, tabs, `~`/empty→null
  as stated). No divergence found. (Trailing-`/` glob semantics is checks-layer
  behavior, outside spec.py.)
- notes: shipping condition verified — `./bin/af check --fast` ok (14 features) exit 0,
  wired bin/af → af_lib.cli → af_lib.checks → af_lib.spec; ci.yml runs pytest +
  `./bin/af check --all --strict` on every push/PR to main. Working tree clean at
  e266243. Code+tests+docs match the spec.
