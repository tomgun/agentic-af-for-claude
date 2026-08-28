---
id: F-010
title: Backlog & groom
status: in-progress
parent: null
blocked: null
personas: [product-owner, maintainer]
owns:
  code: [commands/groom.md, af_lib/backlog.py]
  tests: [tests/test_backlog.py]
  docs: [docs/backlog.md]
requirements:
  - id: R1
    must: "af_lib/backlog.py parses BACKLOG.md deterministically (## Queue ordered entries + ## Ideas intake): a Queue entry whose feature is no longer backlog-status is classified stale — reported, never an error; a Queue entry naming a feature ID that does not exist is an error (dead reference); Queue order is preserved exactly as written — pytest asserts parse + classification on fixture repos"
    test: "python3 -m pytest tests/test_backlog.py::test_queue_backlog_only -q"
  - id: R2
    must: "the deterministic sweep is backend-owned: af backlog sweep rewrites ## Queue dropping only stale entries (byte-identical elsewhere, no-op exit 0 when nothing is stale; any dead or malformed Queue line refused exit 1, file untouched) and is the only sanctioned AUTOMATED Queue writer; ALL BACKLOG.md writes — backend sweep/intake or judgment-shaped direct edits (ordering, removing promoted/resolved Ideas lines) — ride only groom commits, never feature PRs, prose-enforced by the NEVER lines in the command routers — pytest asserts sweep mechanics and the router-tripwire strings, never that sessions obey them (verifier + human own that)"
    test: "python3 -m pytest tests/test_backlog.py::test_stale_entries_and_groom_sweep -q"
  - id: R3
    must: "## Ideas intake entries carry [bug]/[feedback]/[idea] tags (successor to ISSUES.md and FEEDBACK_LOG.md): af backlog idea --tag <bug|feedback|idea> appends one tagged entry byte-identical elsewhere (unknown tag refused exit 1), and the parser reports untagged Ideas lines — pytest asserts append, refusal, and lint on fixtures"
    test: "python3 -m pytest tests/test_backlog.py::test_ideas_intake_tags -q"
  - id: R4
    must: "af backlog next prints the top LIVE Queue entry's feature ID (exit 0), skipping stale entries; any dead entry at or above the answer exits 1 naming it (a typo'd ID is never skipped past); an empty or live-free queue exits 1 with an actionable message — this is the deterministic half /af:build (F-012) consumes with no argument; the /af:build integration is F-012's requirement, deliberately not claimed here"
    test: "python3 -m pytest tests/test_backlog.py::test_next_takes_queue_top -q"
  - id: R5
    must: "grouping/filtering by the optional area: frontmatter field is backend-owned and shared: af status renders an area-grouped portfolio view when any feature carries area: (flat view unchanged when none do), and af backlog supports --area filtering; /af:groom consumes the same backend — pytest asserts grouping/filter/render on fixtures; groom-session usage is checkpoint- and verifier-owned"
    test: "python3 -m pytest tests/test_backlog.py::test_area_grouping -q"
---
## Why

An ordered queue that is conflict-tolerant by design: because feature PRs never touch BACKLOG.md,
the every-PR-conflicts-with-every-PR failure mode is dead. Groom owns ordering, epic breakdown
(parent:), and stale-entry sweeps in its own commits; Ideas is the single intake channel for
bugs and feedback.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-006 + cap 6
  (Ordered Backlog; BACKLOG.json → human-readable markdown, ISSUES/FEEDBACK folded into Ideas).
- 2026-08-25 [Discovered] spec evolved against repo reality (F-008/F-009 precedent): seeded R2/R4/R5 pointed pytest at LLM behavior and R4 at F-012's /af:build (dead reference at F-010 time) — reworded per the honest split: deterministic BACKLOG mechanics (parse, stale classification, sweep, tagged-idea intake, next, area grouping) land in af_lib/backlog.py behind an af backlog subcommand and are pytest-owned; ordering judgment, epic breakdown, and session discipline stay LLM/human-owned (router tripwires + checkpoint + verifier); /af:build consumption is F-012's requirement
- 2026-08-25 [Discovered] commands/groom.md is a session-loaded surface: activation checkpoint required between the docs commit and the shipped flip (F-007..F-009 precedent); per the F-009 ratchet, F-010's plan is the first mandatory in-repo /af:plan use
- 2026-08-25 [Discovered] panel round 1 (C1/C7/C8): R2 reworded — sweep is the only AUTOMATED Queue writer, all BACKLOG.md writes (backend or judgment-shaped direct edits incl. ordering and promoted/resolved-Ideas removal) ride only groom commits; R4 reworded — next skips stale but refuses dead entries at/above the answer exit 1, node renamed test_next_takes_queue_top; full dispositions in product/plans/F-010-plan.md
- 2026-08-28 [Discovered] budget deltas after F-010: commands 4/12, skills 2/8; LOC 1932 -> 2170 of 3000 (+238, over the plan's ~+195 estimate — backlog.py docstrings; the offset is paid from F-011/F-012 headroom, now 830, per plan A7); builder deviations recorded in the plan's spirit: fail-closed feature scan on backend writes (F-008 C7 precedent), add_idea refuses newlines, next refuses dead even when no live answer exists
- 2026-08-28 [Discovered] post-ship debt (plan C5/A3, verifier must record as pending): the first real in-repo groom commit — af backlog sweep over the 9 stale Queue entries + intake the F-009-checkpoint's af-init gap (init scaffolds neither VISION.md nor ANTIPATTERNS.md) as [feedback]
- 2026-08-28 [Discovered] activation checkpoint passed in a fresh session (2026-08-28): /af:groom loaded from the plugin against a scratch repo per the pinned fixture (af init self-verified clean, VISION.md + ANTIPATTERNS.md seeded by hand — init gap re-confirmed live; F-002 backlog + F-003/F-004 shipped; Queue stale/live/stale + one [feedback] Ideas line); sweep fired via the backend and was relayed verbatim ('swept 2 stale: F-003, F-004' — exactly the two, survivor renumbered, byte-identical elsewhere), intake landed one [bug] via af backlog idea, next answered F-002 exit 0 before and after the ordering edit, one ordering edit (queue init-seeded F-001 at #2) proposed and committed as a single groom commit touching only BACKLOG.md, af check --fast --changed relayed verbatim after every write (all ok), pre-commit hook fired on the groom commit — zero artifacts in this repo; --area session path deliberately unexercised (best-effort until first real use, plan A8)

## Acceptance review

(pending — written by the verifier at /af:done)
