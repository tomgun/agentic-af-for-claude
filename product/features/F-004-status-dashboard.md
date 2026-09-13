---
id: F-004
title: Status dashboard
status: shipped
parent: null
blocked: null
personas: [maintainer, product-owner]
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
