# Backlog

Queue lists backlog-status features only; feature PRs never edit this file; /af:groom sweeps
stale entries. (F-001 is in-progress, so not queued.)

## Queue

1. F-012 — Build & verify-fix loop (/af:build) (Phase 3)
2. F-013 — Autonomy (/af:auto + CI mode) (Phase 4)
3. F-014 — Retro & promotion rule (/af:retro) (Phase 5)

## Ideas

- [idea] Spec-clarification taxonomy (old T-0029)
- [idea] Post-PR auto-review pass (old T-0040)
- [idea] Framework-verification meta-loop (old T-0062)
- [idea] Project-specific reviewer personas for /af:plan --panel (old T-0092)
- [idea] PyPI packaging for af (re-entry: second external adopter)
- [idea] docs/knowledge/ JIT quality-knowledge system (post-v1)
- [idea] App-store publishing workflow (old F-040)
- [feedback] af init scaffolds neither product/VISION.md nor docs/ANTIPATTERNS.md, yet both are required inputs of the /af:plan panel — observed at the F-009 checkpoint, re-confirmed live at the F-010 checkpoint (seeded by hand in both scratch repos)
- [feedback] af status PR-attribution: shared-owns globs can attribute a PR to the wrong feature — blocked-precedence hid the true match (observed 2026-08: PR #18 was F-011's, shown as F-012 via docs/workflow.md overlap)
- [feedback] clean-tree preconditions and the /af:done freshness guard count untracked paths (git porcelain ??): repos without a .gitignore hit false dirty/stale trips from pytest __pycache__ etc — observed in the F-012 checkpoint fixtures (af init scaffolds no .gitignore)
