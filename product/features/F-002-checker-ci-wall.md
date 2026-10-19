---
id: F-002
title: af check core + CI wall
status: shipped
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
    must: "Budget checks block when CLAUDE.md exceeds 60 lines or 6KB, when custom LOC counted by af's built-in counter over bin/ af_lib/ .githooks/ hooks/ (tests excluded; non-blank non-comment lines) exceeds 3000, or when counts exceed hooks 2, skills 8, commands 12, features 20"
    test: "python3 -m pytest tests/test_checks.py::test_budget_checks -q"
  - id: R5
    must: "af check supports --fast, --changed, and --all modes, and .github/workflows/ci.yml runs af check --all --strict with fetch-depth: 0 as the required status check"
    test: "python3 -m pytest tests/test_cli.py::test_modes_and_ci_workflow -q"
  - id: R6
    must: "The CI wall runs on every PR to main and every push to main, with activation evidence recorded in the acceptance review (a real green run and a lying-spec run gone red). Merge-blocking branch protection is deferred by decision — re-entry: repo goes public or plan upgrades"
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
- 2026-08-23 [decision] Shipped flip deferred, status set in-progress with blocked: —
  branch protection is unavailable on the private free-plan repo (per-plan escalation,
  finding C2). Phase-1 red-CI proof ran and passed (see Acceptance review R6).
- 2026-08-23 [decision] Human resolution of blocked:: unprotected main accepted while the
  repo is private (Tomas). R6 amended accordingly — wall-on-every-PR/push + activation
  evidence is the requirement; merge-blocking protection has a named re-entry path
  (repo public or plan upgrade). Status flipped to shipped; humans accept by merging.
- 2026-08-30 [Discovered] /af:retro's first real run (2026-08-30) found R4's must: text listed only bin/ af_lib/ .githooks/ for the LOC-counted dirs, but F-006 added hooks/ to LOC_DIRS (af_lib/checks.py) and docs/checks.md already documented it — the must: text was never updated to match. Corrected here; code/tests/docs were already right.
- 2026-09-13 [Discovered] Fix from the first security scan (F-019 R5 checkpoint, 2026-09-13): check_tests runs each test: as an argument vector -- punctuation-aware shlex, no shell, operators (; | && || & redirects parentheses backticks) refused as a tests finding before anything runs, unrunnable commands a finding -- and ci.yml declares permissions: contents: read. Re-assessment recorded in LOG.md: the scan's RCE premise is moot since CI runs pytest on PR content by design; the argv change is argument-array-rule compliance and the read-only token is the real blast-radius control. Plan carries a dated Design amendment; R2's and R5's test nodes pin the new behavior.
- 2026-09-26 [Discovered] Coordinated F-023 edit (2026-09-25, commit ea7efe8): af_lib/checks.py gained check_lenses, placed after check_refs and status-scoped like it — every `lenses:` entry of an in-progress/shipped feature must resolve to docs/lenses/<slug>.md by exact basename equality (a slug carrying a separator or `..` is the same finding); backlog/retired exempt because /af:plan mints a missing lens doc JIT; a non-list value stays check_schema's finding, never silently skipped. run_checks adds it to the --fast set directly after refs, --changed-scoped. docs/checks.md gained the `lenses` row and names it in the --fast mode list; tests/test_checks.py pins the pipeline surfacing a `lenses` finding (break seen: the run_checks line absent). Custom LOC +19, 2854 to 2873 of 3000 — the 4-line docstring counts under count_loc, so the plan's ≈16 undercounted. Resolution was deliberately NOT folded into check_refs: a lens doc is not an owns glob and must not look owned by every feature naming it. Rationale: LOG 2026-09-26 (F-023 entry).
- 2026-10-18 [Discovered] Coordinated F-006 edit (2026-10-18): af_lib/checks.py MAX_LOC 3400 → 3600 provisional for the F-006 mini-dashboard evolution (plan §10, LOG 2026-10-18), to be tightened to the measured build total at its /af:done; no check logic changed.

## Acceptance review

- verdict: match
- reviewed-sha: f2a60d4 (history rewritten 2026-08-23 to scrub attribution trailers;
  tree byte-identical to the originally reviewed 9d890e2)
- date: 2026-08-23
- R1: test node passed; genuine — real-repo clean, bogus status → finding naming path +
  `status` field, ParseError and zero-features-vacuous-pass are findings, run_checks wiring
  asserted; finding→exit-1 mapping asserted in test_cli.
- R2: test node passed; genuine — backlog/retired stay green with dead refs AND failing
  test commands; shipped/in-progress tests execute (fail → finding with req id + command);
  manual skipped; empty-owns finding; trailing-`/` subtree vs bare-dir; `--fast` never
  executes tests; timeout = failure. The "every CI run" half is closed by ci.yml running
  `--all` (asserted under R5).
- R3: test node passed; genuine — duplicate ID across a subdirectory reaches run_checks;
  fail-closed truly tested (run_checks monkeypatched to raise → cli.main returns 1,
  error on stderr, never 0).
- R4: test node passed; genuine and boundary-exact — 61 lines, 6144 vs 6145 bytes,
  3000 vs 3001 LOC, counter semantics, hooks 3>2 + unparseable JSON, skills 9>8,
  commands 13>12, features 21>20; green mini-repo clean.
- R5: test node passed; genuine — four flag combos green; red fixture: `--fast` 0 /
  `--all` 1; `--changed` scopes in and out while unscoped `--all` still fails; ci.yml
  asserted to contain `af check --all --strict`, `fetch-depth: 0`, job `wall`;
  `./bin/af check --all --strict` at repo root: ok (14 features), exit 0.
- R6: verified (manual, amended 2026-08-23) — the wall demonstrably runs on PRs and
  main pushes (PR #2 green: actions/runs/32637753629; lying-spec PR #3 red with
  duplicate_id + ghost-file refs + dead pytest node, `af check: 3 finding(s)`:
  actions/runs/32637820105, closed unmerged; post-merge main push green:
  actions/runs/32641976646). Branch protection returned 403 on the private free plan;
  the human resolved blocked: by accepting an unprotected main (decision in Notes),
  and R6 was amended to match — the human decision IS the manual verification.
- docs: docs/checks.md truthful — scoping, modes, `--changed` set, exact budget
  definitions, exit semantics, honest-limit all match the implementation; only
  unverified claim is the cosmetic "<2s" for `--fast`.
- notes: verdict `match` covers R1–R5 content truth; R6 (manual) verified per its
  amended text after the human resolved blocked:. Reviewed the working tree at the
  implementation head (f2a60d4, identical tree to 9d890e2) with the review/flip commits
  on top per the C13 convention. R5's test proves workflow content; the "required"
  designation is deferred with R6's protection half (named re-entry path).
