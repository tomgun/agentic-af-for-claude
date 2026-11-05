---
id: NFR-001
title: Constitution & meta-docs ownership
status: shipped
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
- 2026-08-31 [Discovered] /af:retro's first real run (2026-08-30) found README.md's status line stale: said 'Phase 3 complete... Phase 4 is next' and named 13 features, but 16 features are now shipped through Phase 5 (autonomy and retro both shipped since). Corrected to reflect current reality and name the two remaining not-yet-spec'd Phase 5 items (budget audit, v1.0 tag).
- 2026-10-18 [Discovered] Coordinated F-006 edit (2026-10-18, R12): docs/SESSION_HYGIENE.md gains the measured per-session description tax (the plugin's ≈5.0k chars against the ECC review's ≈107k) as the reason behind the skills ≤8 / commands ≤12 budgets; tests/test_hooks.py::test_description_tax_documented re-measures it and goes red whenever the rounded figure changes.
- 2026-11-05 [Discovered] coordinated F-021 R8 edit (2026-11-05): README.md gains the entry-point sentence; owned text otherwise untouched

## Acceptance review

- verdict: match
- reviewed-sha: f3195c2
- date: 2026-08-23
- R1: manual — all five owns.docs files exist; skim found nothing contradicting the
  repo's current state; content accuracy remains human-verified at merge and each
  phase boundary.
- docs: no concrete inaccuracies found (SESSION_HYGIENE.md mentions `af status` and a
  `--verbose` flag in present tense — forward-looking Phase 1/2 mechanisms in a design
  doc, not contradictions of what exists).
- notes: `./bin/af check --fast` ok (15 features); NFR frontmatter spot-checked against
  docs/spec-format.md — identical schema to F-NNN files.
