---
id: "F-015"
title: "af init scaffolds a .gitignore"
status: "in-progress"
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

(pending — written by the verifier at /af:done)
