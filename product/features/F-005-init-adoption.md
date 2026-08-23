---
id: F-005
title: Init & adoption
status: in-progress
parent: null
blocked: null
personas: [adopter, maintainer]
owns:
  code: [af_lib/init.py, .githooks/]
  tests: [tests/test_init.py]
  docs: [docs/adoption.md]
requirements:
  - id: R1
    must: "af init scaffolds product/ (including a starter feature file), installs .githooks and sets core.hooksPath, drops .github/workflows/ci.yml, and appends at most 5 marker-guarded lines to the project's CLAUDE.md"
    test: "python3 -m pytest tests/test_init.py::test_scaffold_and_wiring -q"
  - id: R2
    must: "af init records the adoption commit as a baseline in product/baseline.json, and ownership checks apply only to files added or modified after the baseline (pre-existing unowned files are grandfathered)"
    test: "python3 -m pytest tests/test_init.py::test_baseline_grandfathering -q"
  - id: R3
    must: "af init vendors the pinned checker into the adopting repo so hooks and CI run it with no network or package manager"
    test: "python3 -m pytest tests/test_init.py::test_vendored_checker -q"
  - id: R4
    must: "af init self-verifies activation — probes that the git hooks actually fire and the CI workflow file exists — and fails loudly on a partial install (existence is not activation)"
    test: "python3 -m pytest tests/test_init.py::test_self_verified_activation -q"
  - id: R5
    must: "af init --upgrade regenerates ci.yml, .githooks, and the vendored checker to *.new files and prints a diff instruction; it never overwrites existing files"
    test: "python3 -m pytest tests/test_init.py::test_upgrade_to_new_files -q"
---
## Why

Adoption — greenfield and brownfield — must be one command that leaves the walls actually
standing, not merely present. The baseline makes brownfield adoption honest (only post-adoption
code needs an owner), vendoring makes enforcement work offline and pinned, and self-verified
activation kills the old repo's wiring-theater failure mode.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-001 (Project
  Initialization) + T-0088 init-verifies-wiring lesson; upgrade path carries UPGRADING.md intent.
- 2026-08-23 plan amendments (review panel C1–C8 / A1–A7, one round; full record in
  product/plans/F-005-plan.md): (1) R1's `.claude/settings.json` plugin reference deferred to
  F-007 as a tracked requirement there — the plugin doesn't exist yet, and naming a dead
  mechanism is forbidden; R1 reworded to the real deliverables. (2) owns.code gains
  `.githooks/` — committed hook scripts are budget-counted code needing an owner.
  (3) ADOPTER MODE = `product/baseline.json` present: the gate exempts the installed framework
  footprint (bin/af, af_lib/, .githooks/, .github/workflows/ci.yml, CLAUDE.md) from reverse
  ownership, and check_budgets is skipped — the framework repo (no baseline) keeps full
  strictness on both. Also pinned: the CLAUDE.md marker `<!-- af -->` rides inline in appended
  line 1 (append == 5 lines, C6); the baseline condition is state-based — baseline absent AND
  no feature files beyond the scaffolded starter AND HEAD exists (C8/A2); self-verify executes
  the pre-commit hook and passes only on exit 0 or a recognized `af check: N finding(s)`
  summary — internal errors are wiring failures (C4); R5's "never overwrites" means the
  originals — `.new` files are staging artifacts a later --upgrade may overwrite (C7).
- 2026-08-23 [decision] Diff-critic round (D1–D5): adopter mode made NOT self-grantable —
  the footprint exemption needs the baseline at the gated base or a genuine adoption range
  (zero features at base); introducing baseline.json into an af-managed repo is a blocking
  finding; check_budgets requires a schema-valid baseline (garbage never disables budgets);
  early not-a-git-repo guard before any writes; status flipped to in-progress in the
  implementation commit (the gate demanded it).

## Acceptance review

(pending — written by the verifier at /af:done)
