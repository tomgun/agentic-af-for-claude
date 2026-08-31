# Backlog

Queue lists backlog-status features only; feature PRs never edit this file; /af:groom sweeps
stale entries. (F-001 is in-progress, so not queued.)

## Queue

1. F-016 — Architecture-time principles for plan review (code-quality initiative)
2. F-017 — Code-time principles for build and verification (code-quality initiative)
3. F-019 — Security principles and scheduled scan (code-quality initiative)
4. F-018 — Domain-knowledge system for platform-specific conventions (code-quality initiative; blocked: platform seeding, decided at /af:plan)

## Ideas

- [idea] Spec-clarification taxonomy (old T-0029)
- [idea] Post-PR auto-review pass (old T-0040)
- [idea] Framework-verification meta-loop (old T-0062)
- [idea] Project-specific reviewer personas for /af:plan --panel (old T-0092)
- [idea] PyPI packaging for af (re-entry: second external adopter)
- [idea] App-store publishing workflow (old F-040)
- [feedback] af init scaffolds neither product/VISION.md nor docs/ANTIPATTERNS.md, yet both are required inputs of the /af:plan panel — observed at the F-009 checkpoint, re-confirmed live at the F-010 checkpoint (seeded by hand in both scratch repos)
- [feedback] af status PR-attribution: shared-owns globs can attribute a PR to the wrong feature — blocked-precedence hid the true match (observed 2026-08: PR #18 was F-011's, shown as F-012 via docs/workflow.md overlap)
- [bug] F-014 /af:retro: --since is never applied to the R1/R2 counts -- count_waivers/count_skips neither accept nor resolve a since-ref (only deletion_candidates resolves one, discarding the result), so waiver/skip counts silently cover all history instead of the requested window, and commands/retro.md step 1 describes a _resolve_since mechanism that does not exist in shipped code (ANTIPATTERNS #14). Found by verified Fable re-review 2026-08-31, recorded in F-014 Notes.
- [bug] F-014 deletion/reference scan accuracy cluster: _unreferenced_elsewhere excludes the entire features dir instead of only the candidate's owning feature file (plan said 'excluding the file's own path' -- cross-feature prose references silently discarded, concrete instance in F-014's own Notes naming af_lib/backlog.py); docs/retro.md's 'anywhere else in tracked content' is inaccurate given that carve-out; no two-feature cross-reference regression test; _reference_name's /af:<name> mapping branch has zero test coverage; _trailers counts rebased duplicates or quoted trailer text toward the 3-occurrence threshold. Fable re-review 2026-08-31, F-014 Notes.
- [bug] F-013 never-merges guarantee is text-tier only in reality: the branch-protection backstop commands/auto.md and docs/autonomy.md cite does not exist and cannot be enabled on this private repo (GitHub plan limit) -- ANTIPATTERNS #5 drift in the docs' claim; free structural fix available: narrow CI mode's unscoped Bash(gh *) --allowedTools to the subcommands the router actually uses (pr create/comment/ready/list, auth status), closing gh pr merge at the permission tier. Fable re-review 2026-08-31, F-013 Notes.
- [bug] F-015 test strengthening: test_gitignore_scaffolded's git status --porcelain assertions are vacuous (af_lib/ untracked collapses to '?? af_lib/'; causal proof rests solely on git check-ignore -q), and no fixture exercises the documented adopted-repo-rerun guarantee (delete .gitignore from an adopted repo, rerun af init, assert it reappears). Fable re-review 2026-08-31, F-015 Notes.
