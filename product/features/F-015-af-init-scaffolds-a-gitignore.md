---
id: "F-015"
title: "af init scaffolds a .gitignore"
status: "shipped"
parent: null
blocked: null
personas: ["adopter", "maintainer"]
owns:
  code: ["af_lib/init.py"]
  tests: ["tests/test_init.py"]
  docs: ["docs/adoption.md"]
requirements:
  - id: "R1"
    must: "af init scaffolds a .gitignore at the adopting repo's root (idempotent, skip-on-exists like every other step) containing at least __pycache__/ and *.pyc"
    test: "python3 -m pytest tests/test_init.py::test_gitignore_scaffolded -q"
  - id: "R2"
    must: "a rerun of af init against a repo with an existing .gitignore never overwrites it (skip-on-exists, matching every other init step's contract)"
    test: "python3 -m pytest tests/test_init.py::test_gitignore_not_overwritten -q"
---
## Why

af init never writes a .gitignore into the adopting repo, so __pycache__/*.pyc bytecode gets committed the moment anyone runs af check or pytest before the first commit, then keeps re-dirtying the working tree under a different interpreter on every later run. This breaks the clean-tree preconditions /af:build and /af:done both require, and was independently observed at both the F-012 and F-013 activation checkpoints (filed as a feedback entry in BACKLOG.md's Ideas section) as well as inside an F-013 CI-mode real-fire run, where it burned a large share of the turn budget on repeated cleanup attempts.

## Notes / decisions

- 2026-08-30 seeded at /af:spec

## Acceptance review

- verdict: match
- reviewed-sha: 0c939bea270284251f4e8a29b4efe7ea26e1b195
- date: 2026-08-30
- R1: `test_gitignore_scaffolded` genuinely asserts the causal git behavior,
  not just file content — it creates a real `af_lib/__pycache__/x.pyc` after
  `run_init` and asserts `git status --porcelain` omits it and
  `git check-ignore -q` exits 0, so the test would fail if `.gitignore` were
  never written or its contents didn't actually cover the path. Ran
  `python3 -m pytest tests/test_init.py -q`: 7 passed. `af_lib/init.py`
  `_scaffold()` writes `GITIGNORE = "__pycache__/\n*.pyc\n"` via the shared
  skip-on-exists `_write()` helper (same idempotency contract as every other
  scaffolded artifact); behavior matches the must
- R2: `test_gitignore_not_overwritten` pre-seeds a custom `.gitignore`, runs
  `run_init`, and asserts both byte-identical content afterward AND the
  `skip: .gitignore (exists)` stdout line — a real overwrite would fail the
  byte-identity assertion, so this isn't theater. `_write()`'s
  `path.exists()` guard confirms the same behavior in code; behavior matches
  the must
- docs: `docs/adoption.md` step-1 row lists `.gitignore` (`__pycache__/`,
  `*.pyc`) among scaffold's writes, and the added paragraph (lines 57-62)
  correctly states `_scaffold()` runs unconditionally on every `af init`
  invocation (verified in `run_init()`: `_scaffold(root)` executes before the
  `if upgrade:` branch) and that already-tracked bytecode needs a one-time
  human `git rm --cached`; both claims match implementation as read
- notes: `product/decisions/LOG.md` carries the promised two scoping-call
  entry (bytecode-only scope; no `--upgrade` special-casing) dated
  2026-08-30, per plan commit-1 requirement. No `manual: true` requirements
  on this feature.
