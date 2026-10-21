---
id: F-003
title: Done gate
status: shipped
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
    must: "Reverse ownership applies post-baseline outside the exempt set (product/**, .claude/**, .gitignore): new or changed code owned by no in-progress or shipped feature is blocked (backlog ownership does not satisfy), and unowned tests/docs are blocked in --strict mode"
    test: "python3 -m pytest tests/test_gate.py::test_reverse_ownership -q"
  - id: R3
    must: "Changing the requirements or owns of a shipped feature is blocked unless the same diff adds a ## Notes / decisions entry to that feature file"
    test: "python3 -m pytest tests/test_gate.py::test_shipped_requirements_protection -q"
  - id: R4
    must: "A PR may flip status: only for features whose owned files it touches (the feature's own file subtracted) — with one exemption: a flip to shipped that passes R5's full freshness evidence (verdict: match, ancestor reviewed-sha, requirements and owns parsed-identical, zero owned-file drift) needs no owned-file touch, because R5 already ties that flip to reviewed, landed content (merge-first-done-after flow); any freshness finding restores the owned-file-touch demand fail-closed. The count of in-progress features evaluated on the head tree of every gated range must not exceed wip_limit (default 2), and product/af.json's optional mode key is validated against the known involvement-mode set (a typo is a blocking finding)"
    test: "python3 -m pytest tests/test_gate.py::test_status_flip_and_wip_limit -q"
  - id: R5
    must: "A flip to shipped (including a new file entering at shipped) requires an ## Acceptance review with verdict: match whose reviewed-sha is an ancestor of the gated head with requirements and owns parsed-identical at reviewed-sha and head and no owned-file changes between them (the feature file itself excluded); a retiring PR is exempt from owns checks and may delete the feature's requirement tests, given a decisions entry"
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
- 2026-08-23 [decision] R2/R4/R5 musts amended per plan review C1–C16/A1–A10;
  amendments 1–3: two-part freshness replaces the impossible reviewed-sha == head,
  pinned exempt set + active-owner rule, wip evaluated on the head tree of every
  gated range.
- 2026-08-23 [decision] Diff-critic round (findings D1–D12, six proven evasions):
  id permanence (in-place id change blocked); baseline.json requires ancestry of the
  gated base + a decisions line; decisions evidence = non-whitespace LOG/Notes growth;
  exempt-zone paths are not status-flip tickets; R3 extended to owns changes of
  shipped features; glob matcher unified (`*` never crosses `/`); retiring features'
  base owns still satisfy reverse-ownership; main re-gate covers the full pushed range.
- 2026-08-30 [Discovered] /af:retro's first real run (2026-08-30) found R4's must: text described only status-flip eligibility and wip_limit, omitting the product/af.json 'mode' field validation F-007 added to af_lib/gate.py's _wip_limit() — R4's own test (test_status_flip_and_wip_limit) already asserts this. Corrected the must: text to match; code/tests/docs were already right.
- 2026-09-06 [Discovered] F-016's post-merge /af:done exposed R4/R5 double coverage: PR #26 (flip-only diff, verifier match @ db0bf22, zero owned-file drift) was blocked by status_flip's owned-file-touch demand even though R5's freshness evidence already proves the flip corresponds to reviewed, landed content — the gate forbade the legitimate merge-first-done-after flow. R4 amended: a flip to shipped that passes R5's full freshness check needs no owned-file touch; drive-by protection for every other flip unchanged.
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19, F-002 R8): af_lib/gate.py gained the budget_raise leg, run as check 2b right after reverse ownership — pure budget_changes and _budget_raise over the two af_lib/checks.py texts (merge-base and head), a wall_touched boolean over added, modified, deleted and both sides of pure renames, the existing _log_grew (now bound once as log_grew, reused by decisions and the retire check) over the range _resolve_range returns, and check 2's adopter boolean standing the MAX_* leg down while the ci.yml leg runs everywhere; FRAMEWORK_FOOTPRINT now names init.CI_PATH instead of its own ci.yml literal; tests/test_gate.py::test_budget_raise_co_change added, docs/gates.md gained the budget_raise row and the LOG-only sentence under Decisions-line addition
- 2026-10-21 [Discovered] Coordinated F-023 edit (2026-10-21, F-023 R10 — the per-role model map): af_lib/gate.py _wip_limit reads the allowed af.json keys from spec.AF_JSON_KEYS (now with "models") and judges models with spec.validate_model_map (null = absent); the schema finding is built from AF_JSON_KEYS with one value shape per key, so its key order is now wip_limit, mode, phase, lenses, models, and it appends " — " plus the validator message when the map is bad; tests/test_gate.py gains test_af_json_models_schema (R10 gate leg); docs/gates.md row 27 names "models" — the existing and/or "mode"/"phase"/"lenses" substring pins hold unchanged

## Acceptance review

- verdict: match
- reviewed-sha: 35b6e00
- date: 2026-08-23
- R1: test_co_change_and_waiver passed; genuinely asserts tests-AND-docs blocking,
  all/scoped/refactor waiver grammar with loud malformed/empty-reason/unknown-id
  findings, pure-rename exemption (-M100%), the base-side owns-narrowing dodge, and
  the retiring exemption.
- R2: test_reverse_ownership passed; genuinely asserts backlog-ownership-does-not-
  satisfy, exempt set product/**+.claude/**+.gitignore, strict-only unowned
  tests/docs/*.md, baseline grandfathering incl. the inside-range baseline kill
  switch and fail-closed bad schema, retiring base-owns.
- R3: test_shipped_requirements_protection passed; genuinely asserts requirements AND
  owns changes of a shipped feature blocked without non-whitespace Notes growth
  (whitespace-only rejected), owns-widening laundering, in-place id-change
  permanence, unparseable-base finding.
- R4: test_status_flip_and_wip_limit passed; genuinely asserts drive-by flip blocked
  (own file subtracted), exempt-zone owns not a flip ticket, head-tree wip count vs
  default 2, af.json schema/ceremony incl. whitespace-LOG and 0/true rejections;
  "every gated range" holds in code (check runs unconditionally).
- R5: test_shipped_flip_and_retire passed; genuinely asserts verdict:match required,
  unresolvable and non-ancestor reviewed-sha, both freshness parts (parsed-identical
  reqs/owns + zero owned-file drift, feature file excluded), new-at-shipped routing,
  delete-blocked/retire-instead, retire needs decisions entry and may delete tests,
  fail-closed ranges.
- docs: gates.md (table, waiver grammar, two-part freshness with globs as parsed at
  reviewed-sha, baseline-ancestor rule, id-permanence, exempt-zone flip
  ineligibility, glob semantics, CI ranges) and checks.md --gate/--strict rows all
  match gate.py and ci.yml as implemented.
- notes: self-catch evidence — `af check --gate origin/main...HEAD --strict` at the
  pre-flip head exited 1 with exactly three reverse_ownership findings on F-003's own
  files (the gate demanding its own flip; same on gate PR #7's first CI run,
  actions/runs/32645631142). Lying-proof PR #8 red with two co_change findings naming
  F-001 (actions/runs/32645646433); waiver-green demonstration recorded post-flip in
  LOG.
