# Plan: F-004 — Status dashboard (Phase 2)

Feature: `product/features/F-004-status-dashboard.md` (R1–R5).
Founding context: `product/plans/2026-08-founding-plan.md` (Phase 2). Builds on F-001
(parser), F-002 (checks), F-003 (gate) — all shipped.

## Goal

`af status`: the derived, zero-state dashboard that replaces STATUS.md/session-log
churn. Computed live from frontmatter + plan files + git + (optionally) open PRs;
blocked-on-human first; fail-SOFT — a corrupted file is reported, the dashboard always
renders. This is the fresh-clone / interrupted-session safety net and the future
SessionStart injection payload (F-006).

## Scope (= F-004 requirements)

R1 features by status + derived workflow position (nothing stored) · R2 blocked
first · R3 Queue top + failing checks + wiring probe · R4 fail-soft on corrupt
frontmatter · R5 quiet default, `--verbose` the only escalation.

NOT in scope: SessionStart injection + Claude hooks (F-006), `.githooks` install
(F-006), `af init` (F-005), any state file (never).

## Delivery shape (C3)

One PR, `backlog → shipped` in one PR (F-003 precedent): implementation commits →
verifier at the implementation head → flip + acceptance-review commit. The gate will
demand exactly this (new files owned by a backlog feature don't satisfy reverse
ownership — the F-003 self-catch repeats by design); wip count at head stays 0.
Dogfood evidence in the PR body: real-repo `af status` output showing F-004 itself.

## Design

### `af_lib/status.py` (~220 LOC estimate) — pure derivation, no writes

`build_status(root, verbose=False) -> str` plus small pure helpers. Sources, all
read-only:
- **Features**: `spec.load_features` — ParseErrors become a `unparseable:` section
  (path + error), never an exception (R4). Any internal exception in `af status` is
  caught in the CLI and rendered as a one-line degraded dashboard + exit 0 with a
  `status: degraded` marker — the dashboard is NOT a gate; it must never brick
  (constitution: fail-soft is dashboard-only, gates stay fail-closed).
- **Derived position per feature** (R1, nothing stored). Total precedence, pinned
  (C2): **awaiting-human > awaiting-merge > building > plan-approved > planned >
  (counts only)**. Rules:
  - `blocked:` set → **awaiting-human** (R2 surfaces these first, question verbatim)
  - open PR whose changed files include the feature's file or hit its owns →
    **awaiting-merge** — scoped to non-shipped/non-retired features only; from
    `gh pr list --json number,headRefName,files` via a single seam function
    `_gh_prs(root)` (monkeypatchable in tests — A2), `--limit 20`, **subprocess
    timeout 3s** (C4); nonzero exit, missing gh, OR timeout → `prs: unavailable`.
    gh caps `files` at 100/PR — noted in docs/status.md (C4).
  - `in-progress` → **building**
  - `backlog` + `product/plans/<id>-plan.md` exists → **planned**; **plan-approved
    only when the `## Review` section contains a `verdict:` token** (C1 — a
    "(panel pending)" placeholder is NOT approval; this very plan is the fixture).
  - `shipped`/`retired` → by-status counts only
- **Queue top** (R3): first `## Queue` entry in BACKLOG.md whose feature id is still
  `backlog` on disk (stale entries skipped — conflict-tolerance by design). Entry
  grammar pinned in docs/status.md: `N. F-NNN — title` (C7). Output distinguishes
  `queue top: <entry>` / `queue: empty (all stale or none)` / `queue: no ## Queue
  section in BACKLOG.md` — format drift is visible, never silent.
- **Failing checks** (R3): run `checks.run_checks(root, mode="fast")` in-process and
  show the finding COUNT + first 3 findings (terse); zero → `checks: ok`. Never runs
  requirement tests (that's `--all`'s job; the dashboard must stay <2s).
- **Wiring probe** (R3): `git config core.hooksPath` (expected `.githooks`) and
  existence + registration string-match of `hooks/hooks.json` in
  `.claude/settings.json` — existence-level only, no schema parsing of F-006's
  artifacts (A7). The "(F-006 pending)" suffix is **derived from F-006's actual
  status in the already-loaded features** (C6 — shown only while F-006 isn't
  shipped; afterwards an unwired repo reads a bare `hooks: NOT wired`). The probe
  REPORTS; it never blocks.

### Output shape (R5 — structured lines, no prose, no logs)

```
af status @ <branch> <short-sha>
blocked (1):
  F-005: <question verbatim>
building (1): F-006
awaiting-merge (1): F-007 (#12)
planned: F-008 · plan-approved: F-009
backlog 9 · in-progress 1 · shipped 4 · retired 0
queue top: F-005 — Init & adoption
checks: ok
hooks: not wired (F-006 pending)
unparseable (1): product/features/F-999.md: line 3: ...   [only if any]
```
`--verbose` adds: one line per feature (id, status, position, owns counts), full
finding list, full PR list. Nothing else ever prints more.

### CLI + docs wiring

`af status [--verbose]` subcommand in `af_lib/cli.py` (F-002-owned — genuine
co-change: `tests/test_cli.py` gains an af-status-subcommand smoke test through
`bin/af`, `docs/checks.md` gains a one-line cross-reference to docs/status.md).
`status` exits 0 even with findings/degraded output (dashboard ≠ gate); **the
fail-soft try/except lives in the status command handler, NOT in `main()`** — the
existing `main()` handler exits 1 and must keep doing so for `check` (C9). A
`status: degraded — <error>` one-liner is the catch-all output. **ci.yml gains one
step: run `./bin/af status` on the real repo and fail CI if the degraded marker
appears** (C5 — the dashboard stays fail-soft for humans/sessions; CI is the consumer
that machine-reads the marker, so a permanent regression can't hide behind exit 0).
`--verbose` re-enters the CLI here because verbose content now exists (named
re-entry, F-002 plan A7). CLAUDE.md's session-start line updates to "Run `af status`
first" (NFR-001-owned docs; no owns.code → no co-change trigger; accuracy is exactly
NFR-001's R1). `docs/status.md` is a full deliverable (C10): output contract
line-by-line, position precedence, queue grammar, probe semantics, gh degrade +
100-file cap, degraded-marker contract.

### Tests — the five nodes as named in the spec

tmp fixture repos (reuse test_checks/test_gate factories): R1 fixture with one
feature per position — awaiting-merge exercised deterministically by monkeypatching
`_gh_prs` (A2), plan-file variants: no plan / plan with "(panel pending)" Review
(NOT approved — C1) / plan with `verdict:` (approved); precedence asserted (blocked
in-progress feature shows awaiting-human, in-progress feature with PR shows
awaiting-merge); assert the fixture tree is byte-unchanged after the run (nothing
stored); R2 blocked lines print before everything; R3 queue-top skips a stale entry,
distinguishes empty vs missing-section, failing fast-check surfaces with count,
hooksPath probe unwired vs wired (`git config core.hooksPath .githooks` in fixture),
pending-suffix derived from F-006 fixture status (C6); R4 corrupt file → path
reported AND valid features still listed AND exit 0; degraded path: monkeypatch
build_status to raise → one degraded line, exit 0, AND `af check` still exits 1 on
findings (fail-soft never leaks into gates); R5 **golden-output comparison on a
fixed fixture** (C8) + no-traceback + `--verbose` strictly adds; gh paths: stub gh
that exits 1, stub gh that sleeps past the 3s timeout (C4) → both `prs: unavailable`,
exit 0.

## What this deletes / defers

- Deletes: nothing (this feature IS the deletion of STATUS.md-style state, by design).
- Defers: SessionStart injection + wiring enforcement (F-006); `af status --json`
  (no consumer yet; re-entry when the plugin's commands want structured input);
  area grouping in status output (re-entry: first monorepo adopter or Phase 3
  brownfield proof).

## Risks

1. **gh dependency creep** → gh is optional-degrade only; no output parsing beyond
   `--json`; a repo without gh gets a complete dashboard minus the PR section.
2. **Dashboard slowness** (runs at every SessionStart later) → no subprocess test
   runs, single load_features pass, PR query capped with `--limit 20`; target <2s.
3. **Fail-soft leaking into gates** → status.py is imported by cli.py only for the
   `status` command; checks/gate paths untouched (structural separation, one test
   asserts `af check` still exits 1 on findings).

## Verification

Five R-nodes green locally + in CI; the PR passes the gate on its own range
(co-change on F-002 for the cli.py touch is genuine: test_cli.py + docs/checks.md);
real-repo `af status` output eyeballed in the PR body (dogfood evidence: it must
correctly show this very feature as building/awaiting-merge during its own PR).

## Review

Panel: critic + advocate, fresh contexts, round 1 of max 2. Critic verdict: **revise**
(10 findings, C1–C10). Advocate verdict: **qualified-yes** (8 findings, A1–A8).
Synthesis: accept findings, judge fixes. One round sufficed — fixes are rule
pinnings and test-seam additions, all specified above.

| # | Finding (condensed) | Disposition |
|---|---|---|
| C1 (blocker) | "## Review with content" counts a "(panel pending)" placeholder as plan-approved | **Accepted.** Approval requires a `verdict:` token; this plan is the negative fixture |
| C2 (major) | Position precedence unordered — derivation undecidable | **Accepted.** Total chain pinned: awaiting-human > awaiting-merge > building > plan-approved > planned > counts-only; PR rule scoped to non-shipped/retired |
| C3 (major) | Gate passage unplanned — F-004 must flip to satisfy reverse ownership | **Accepted.** Delivery-shape section added: backlog→shipped in one PR, F-003 pattern |
| C4 (major) | gh subprocess can hang; `files` capped at 100 | **Accepted.** 3s timeout → unavailable, slow-gh test, cap documented |
| C5 (major) | Degraded marker has no machine consumer — permanent degradation invisible | **Accepted.** ci.yml step runs real-repo `af status` and fails on the marker; dashboard stays fail-soft locally |
| C6 (major) | Hardcoded "(F-006 pending)" becomes a lie post-F-006 | **Accepted.** Suffix derived from F-006's loaded status |
| C7 (minor) | Queue grammar unpinned; drift indistinguishable from empty | **Accepted.** Grammar pinned in docs/status.md; empty vs missing-section distinguished |
| C8 (minor) | Line-count bound near-vacuous | **Accepted.** Golden-output test on fixed fixture |
| C9 (minor) | Catch-all must live in the status handler, not main() | **Accepted.** Pinned; `check`'s exit-1 handler untouched + regression-asserted |
| C10 (minor) | docs/status.md never specified as a deliverable | **Accepted.** Full contract doc specified |
| A1 | gh integration: keep, don't gold-plate | Endorsement — no retries/caching/auth |
| A2 (gap) | awaiting-merge untestable without a seam | **Accepted.** `_gh_prs` seam, monkeypatched in R1's node |
| A4 | ~220 LOC optimistic | **Accepted.** ~280 estimate, headroom real |
| A7 | Probe must stay existence-level | **Accepted.** No schema parsing of F-006 artifacts |
| A3/A5/A6/A8 | Output shape, deferrals, CLAUDE.md edit, load-bearing list | Endorsements recorded; load-bearing set protected (degraded one-liner + exit 0; blocked-first verbatim; nothing-stored assertion; fail-soft/gate separation test; fast-only <2s; tested gh degrade; dogfood PR evidence) |
