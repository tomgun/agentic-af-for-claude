---
id: F-004
title: Status dashboard
status: shipped
parent: null
blocked: null
personas: [maintainer, product-owner]
lenses: [testing, simplicity]
owns:
  code: [af_lib/status.py]
  tests: [tests/test_status.py]
  docs: [docs/status.md]
requirements:
  - id: R1
    must: "af status lists features by status and derives workflow position (planned / plan-approved / building / awaiting-human / awaiting-merge) from main plus branch artifacts, with nothing stored as state"
    test: "python3 -m pytest tests/test_status.py::test_derived_positions -q"
  - id: R2
    must: "Features with blocked: set are surfaced first in the output as questions for the human"
    test: "python3 -m pytest tests/test_status.py::test_blocked_first -q"
  - id: R3
    must: "Output includes the Queue top entry, currently failing checks, and an unwired-hooks probe (core.hooksPath and Claude hook wiring)"
    test: "python3 -m pytest tests/test_status.py::test_queue_checks_and_wiring_probe -q"
  - id: R4
    must: "af status fails SOFT on corrupted frontmatter: the unparseable file is reported with its path and the dashboard still renders — it never crashes"
    test: "python3 -m pytest tests/test_status.py::test_fail_soft_corrupt_frontmatter -q"
  - id: R5
    must: "Default output is quiet and terse (structured lines, no logs); --verbose is the only way to get more"
    test: "python3 -m pytest tests/test_status.py::test_quiet_output -q"
  - id: R6
    must: "af status prints one worktrees: line only when at least one local branch not merged into main has a diff against main touching product/features/ whose features are backlog or in-progress at that ref — worktrees first naming the worktree path, then bare branches, most-recent-commit order, capped at three with '+N more: af status -v'; --verbose lists all with age; detached worktrees and remote-only branches are never listed; every fragment passes through _line"
    test: "python3 -m pytest tests/test_status.py::test_worktree_line -q"
  - id: R7
    must: "af status --where F-NNN prints exactly one line locating the feature — the worktree path or bare branch name whose diff against main carries product/features/F-NNN*.md, the current checkout first — and exits 0; when no local ref carries it, prints 'F-NNN: not on any local branch' and exits 1 (the only non-zero exit of af status, so route text can branch on it)"
    test: "python3 -m pytest tests/test_status.py::test_where_flag -q"
  - id: R8
    must: "When the Queue has no live entry, the queue line appends the count of backlog-status features absent from the Queue and the count of ## Ideas entries and points at groom ('queue: empty · 1 backlog unqueued · 38 ideas → /af:groom'); a zero count is omitted and both zero renders today's line unchanged"
    test: "python3 -m pytest tests/test_status.py::test_queue_empty_hint -q"
  - id: R9
    must: "The formal render carries a 'last: <age> · <subject>' line after the header, age as one coarse unit (m, h, d) and subject through _line; the line is omitted, never 'unknown', when HEAD is unborn or the repository is unavailable"
    test: "python3 -m pytest tests/test_status.py::test_last_line -q"
  - id: R10
    must: "The discovery render's Open for you heading carries the open-item count ('Open for you (N)') and, only when N > 0, one explainer line stating that an item is answered by striking, checking, or removing the line in the commit that resolves it; N = 0 renders exactly today's output"
    test: "python3 -m pytest tests/test_status.py::test_open_for_you_count_and_explainer -q"
  - id: R11
    must: "Each open PR is attributed to at most one feature, decided before position precedence: the feature whose own file the PR touches wins; otherwise the sole feature whose owns globs hit; a PR hitting only globs shared by several features attributes to none of them; a blocked feature still renders awaiting-human and its PR is not re-attributed to another feature"
    test: "python3 -m pytest tests/test_status.py::test_pr_attribution_shared_globs -q"
---
## Why

Derived state replaces STATUS.md/JOURNAL churn: the dashboard is computed live from frontmatter,
branches, and plan files, so it can't go stale and generates zero commits. Injected at
SessionStart, it is the fresh-clone and interrupted-session safety net. Unlike the gates it is
fail-soft — a bad merge must never brick the dashboard.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-015 + cap 1
  (Session Continuity; STATUS.md/JOURNAL.md state files eliminated by design).
- 2026-09-13 [Discovered] Fix from the first security scan (F-019 R5 checkpoint, 2026-09-13), Low: the dashboard is injected into the agent's session context by the SessionStart hook, and blocked: was rendered verbatim while spec.py expands backslash-n escapes inside double-quoted scalars, so a feature file could plant multi-line text imitating dashboard structure or an instruction block. build_status now passes every repository-derived field -- blocked:, the queue-top title, check finding messages, unparseable-file messages -- through one helper that collapses whitespace to a single line and strips control characters (the sink is where the text changes channel; F-006's delimiter is the other half). R2's test node pins a hostile blocked: value rendering as one line; docs/status.md's blocked row says one line, not verbatim. Named option not taken: refusing newline escapes in blocked: at the spec boundary (F-001) as specgen does for --discovered -- defense in depth, deferred until a second consumer of blocked: appears.
- 2026-09-26 [Discovered] Worktree blindness (2026-09-13/14, F-020): a cleared session on main read 'in-progress 0, queue empty' while F-020 lived in worktree agentic-af-f-020, and /af:done F-020 from the main checkout stopped at unknown ID until the session searched branches by hand. The dashboard derives from files at HEAD only, so work on any other local ref is invisible. Fix spec'd 2026-09-26 as R6 (one worktrees: summary line, worktrees named by path first, bare branches after, capped, -v lists all with age) and R7 (af status --where F-NNN, the locator the done/build/plan 'feature not on this branch' route-text ideas will call).
- 2026-09-26 [Discovered] Empty-queue hiding (2026-09-14 to 2026-09-26): 'queue: empty' rendered for two weeks while one backlog feature sat unqueued and the Ideas list grew to 38 entries (PRs #49, #57 intake), so parked DX evolutions were invisible to every session until a human remembered them. R8: the empty-queue line carries the unqueued-backlog and ideas counts and points at /af:groom.
- 2026-09-26 [Discovered] DX extras from the 2026-09-13 dashboard session, both derived from the repository with no state: R9 adds a last: line (age and subject of HEAD) to the formal render; R10 gives the discovery render's Open for you group an item count in its heading plus a one-time explainer of the strike-to-answer mechanic, since the mechanic is documented only in docs/status.md and a fresh session never sees it.
- 2026-09-26 [Discovered] PR mis-attribution (observed 2026-08, PR #18): _pr_number attributes a PR to the first feature whose owns globs hit ANY file in the PR, and _position skips the PR check for blocked features, so PR #18 (F-011's) rendered as F-012's via the shared docs/workflow.md glob while F-011 was blocked. R11 pins one-PR-one-feature attribution decided before precedence: the feature whose own file the PR touches wins, a sole owns-glob owner second, shared-glob-only overlap attributes to nobody.
- 2026-09-26 [Discovered] Code-quality follow-up (F-020 verifier, 2026-09-14): two comments in af_lib/status.py cite review IDs or change history (near the queue-line and hooks-line helpers, F-010 C4 and F-007 R6 as of main dc27811) against CODE_QUALITY 'comments say why, never which review'. Rewritten in this evolution's PR as a code-quality change with no requirement of its own.
- 2026-09-26 [Discovered] Budget position at spec time (2026-09-26): custom LOC 2873 of 3000, features 25 of 25. Evolve is the only route (no feature slot without a LOG-backed raise), and the F-006 mini-dashboard evolution queued behind this one draws on the same LOC headroom. The plan must land R6-R11 inside roughly 100 LOC or propose a governed raise, and shares the worktree locator with F-006 so the detection exists once.

## Acceptance review

- verdict: match
- reviewed-sha: 84cede4
- date: 2026-08-23
- R1: pass — all five positions asserted incl. precedence collisions (blocked>building,
  PR>building, shipped never merges) plus a byte-level repo snapshot proving nothing
  is stored.
- R2: pass — blocked block occupies the lines immediately after the header, question
  verbatim, everything else strictly after.
- R3: pass — queue top with stale-skip, empty-vs-missing-section distinction, failing
  fast-check surfacing, full wiring probe (core.hooksPath + hooks.json +
  settings-registration, F-006-pending suffix both ways).
- R4: pass — real subprocess on corrupt frontmatter: exit 0, path under
  `unparseable (1):`, valid features still render; handler catch-all yields exactly
  one degraded line exit 0 while `af check` on the same repo still exits 1.
- R5: pass — golden full-output equality pins the quiet surface; --verbose is a
  strict superset; gh degrade on nonzero exit AND a 5s hang bounded <4.5s proves the
  3s timeout.
- docs: truthful — precedence, queue grammar/three-way, verdict-token-value-ignored,
  gh degrade + files cap, degraded one-liner + CI consumer, probe semantics,
  --verbose additivity all match code; checks.md cross-ref and CLAUDE.md
  session-start line updated.
- notes: real-repo runs clean (F-004 correctly derived awaiting-merge #9 pre-flip).
  Pre-flip gate evidence: exactly three reverse_ownership findings on F-004's new
  files — the gate demanding this flip. Non-blocking observation: no direct test
  with a non-approve verdict value (documented behavior).
