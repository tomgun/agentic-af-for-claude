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
    must: "af status prints one worktrees: line only when at least one local branch not merged into main has a diff against main touching product/features/ whose features are backlog or in-progress at that ref — worktrees first naming the worktree path, then bare branches, most-recent-commit order, capped at three with '+N more: af status -v'; --verbose lists all with age; detached worktrees and remote-only branches are never listed; every fragment passes through _line; a failed or budget-cut scan also prints the line, ending in its note ('local branch scan failed' or 'scan cut after N of M branches (3s)'), even with zero branches listed, so an incomplete scan never reads as nothing elsewhere"
    test: "python3 -m pytest tests/test_status.py::test_worktree_line -q"
  - id: R7
    must: "af status --where F-NNN prints exactly one line and exits 0 when it locates the feature — 'F-NNN @ here [<branch>]' for the current checkout (checked first), 'F-NNN @ <worktree path> [<branch>]' or 'F-NNN @ branch <name>' for an unmerged local branch whose diff against main carries product/features/F-NNN*.md — and otherwise exits 1 with one distinct line: 'F-NNN: not on this checkout or any unmerged local branch', 'F-NNN: location unknown (<reason>)' when the scan failed, was cut, or found no main/master branch, or '<arg>: not a feature id (F-NNN or NFR-NNN)'; exit 1 means not located and is the only non-zero exit af status itself returns (argparse usage errors exit 2 before it runs), so route text branches on it"
    test: "python3 -m pytest tests/test_status.py::test_where_flag -q"
  - id: R8
    must: "When the Queue has no live entry, the queue line names the backlog-status features absent from the Queue (up to three IDs, then '+N') and the count of ## Ideas entries, and points at groom ('queue: empty · unqueued F-024 · ideas 38 → /af:groom'); an empty part is omitted and both empty renders today's line unchanged"
    test: "python3 -m pytest tests/test_status.py::test_queue_empty_hint -q"
  - id: R9
    must: "The header carries ' · last <age>: <subject>' from HEAD's commit — age as one coarse unit (m, h, d), subject through _line and cut to 60 characters with an ellipsis — so blocked lines still follow the header directly (R2); the fragment is omitted, never 'unknown', when HEAD is unborn or the repository is unavailable"
    test: "python3 -m pytest tests/test_status.py::test_last_line -q"
  - id: R10
    must: "The discovery render's Open for you heading carries the open-item count ('Open for you (N)') and, only when N > 0, one explainer line stating that an item is answered by striking, checking, or removing the line in the commit that resolves it; N = 0 renders exactly today's output"
    test: "python3 -m pytest tests/test_status.py::test_open_for_you_count_and_explainer -q"
  - id: R11
    must: "Each open PR is attributed before position precedence, among features that are neither shipped nor retired (those never render awaiting-merge): every such feature whose own file the PR touches is attributed; with none, the sole such feature whose owns globs hit; a PR hitting only globs shared by several such features attributes to none of them; a blocked feature still renders awaiting-human and its PR is never re-attributed to another feature"
    test: "python3 -m pytest tests/test_status.py::test_pr_attribution_shared_globs -q"
  - id: R12
    must: "af status prints one 'removable:' line only when a linked worktree (never the main checkout or the current one) sits on a branch already merged into main — '<path> — git worktree remove <path>' per worktree, newest first; nothing is ever deleted"
    test: "python3 -m pytest tests/test_status.py::test_removable_worktrees -q"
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
- 2026-09-26 [Discovered] Plan-time collisions and a fold (2026-09-26): R9 as first worded (a last: line after the header) collided with R2's pinned blocked-first block (test_blocked_first asserts blocked immediately after the header), so age and subject fold into the header line instead; R11's 'at most one feature' broke on PRs that carry follow-up [Discovered] lines into other features' files (routine since the F-012 2026-09-22 decision), so every own-file hit attributes; R8 names the unqueued IDs instead of a count and R12 lists removable worktrees — both from the human's 2026-09-26 groom lines on branch groom-next-line-ideas (next: line clauses, worktree-per-session rule), folded here as those lines say: ships with the F-006/F-004 evolutions.
- 2026-09-26 [Discovered] Plan panel round 1 (2026-09-26, converged; product/plans/F-004-plan.md): four reviewers independently found the R7 not-found literal split between spec and plan (C1/A1/testing-1/simplicity-4) and the critic found --where fail-open on the axis route text branches on (C2) and R11's active-only competitor rule missing from the spec (C3); R7 now quotes its five output lines and pins exit 1 = not located (scan failure and scan cut are distinct 'location unknown' lines, never a false not-found), R11 carries the neither-shipped-nor-retired clause. Also from the panel: a 3s scan budget with a visible cut note, fixed commit dates in every ordering test, a corrupt feature file at a ref is skipped not degrading, and the plan-local LOC trigger was deleted in favour of the one CI number.
- 2026-09-26 [Discovered] Build-time (2026-09-26, R6): the pointer literal 'af status -v' that R6 and the BACKLOG idea pin named a flag the CLI did not accept — only --verbose existed, so the pointer would have been a dead reference (ANTIPATTERNS 14). The build registers -v as the short alias of --verbose in af_lib/cli.py (one token beside the --where flag) and test_worktree_line spawns 'af status -v' once so the literal stays structurally true.
- 2026-09-26 [Discovered] Build-time budget (2026-09-26, batch 1 of 2): R6/R7/R9/R12 landed at custom LOC 2991 of 3000 (+118 against the plan's +86 estimate for this batch; the scanner's porcelain parse, base detection and skip rules cost the difference). Batch 2 (R8, R10, R11) is estimated at +11, so the build head lands at about 3002 — the plan's section 12 governs: first named deferral is R6's --verbose per-record block (2 LOC here), second R12 (about 12 LOC), or a governed MAX_LOC raise (ci.yml + CLAUDE.md + LOG entry) — the human's decision before batch 2 lands.
- 2026-09-26 [Discovered] Build-time (2026-09-26, lens fix for R6/R7): rename detection pairs a dropped feature file with a similar added one (the near-identical test fixtures score R082), so the name-only diff lists just the new path and the scan never meets the gone blob; the plan's blob-gone skip rule is reached only by a true deletion, which the fixtures now force with a dissimilar added file (BULKY reqs) — in the field a renamed feature file is read at its new path only, no behaviour change.
- 2026-09-26 [Discovered] Build-time (2026-09-26, batch 2 lens fix): the scanner's name-only diff now runs with --no-renames, so a renamed feature file surfaces as a deletion plus an addition — the gone path's blob read fails and is skipped, the new path is read. Supersedes the 2026-09-26 rename-detection line: the dissimilar-fixture trick (BULKY reqs) is unnecessary and deleted; the fixtures delete an ordinary feature file.
- 2026-09-26 [Discovered] Build-time (2026-09-26, batch 2, simplicity): the -v alias registered for R6's pointer literal had a zero-surface alternative — rewording R6's pinned 'af status -v' to 'af status --verbose'. -v kept because the pointer text is a spec must: and a one-letter alias is the conventional spelling of a verbose flag.
- 2026-09-26 [Discovered] Build-time (2026-09-26, R11): the plan's test table expected PR #5 [docs/only.md, docs/shared.md] to attribute to F-124, but docs/shared.md is also owned by the active F-120 and F-121, so the plan's own several-owners rule attributes it to nobody; and #6 could prove nothing because F-124 already held #5. The fixture gives the shipped F-123 a docs/shipped.md glob for #5 and adds F-125 (docs/only2.md) so #6 proves a shipped own-file hit never blocks the glob owner. R11's text is unchanged.
- 2026-09-26 [Discovered] Build-time (2026-09-26, R8): the plan's 'backlog features not named by any Queue entry' exclusion is a no-op by classify's definition (the plan's own C8 reasoning: no live entry means no entry names a backlog feature), so the render lists every backlog feature when nothing is live — one comparison fewer; stated beside the queue grammar in docs/status.md. R3's stale-only case now renders the hint (two parked features), so its assertion carries the new line.
- 2026-09-26 [Discovered] Build-time (2026-09-26, batch 2, simplicity-3): the plan panel's C7 guard (resolve both sides of the current-checkout path comparison) was deleted with its code comment, docs clause and test comment — the version-control tool records a linked checkout at its physical path even when it is added through a symlink alias, and returns the physical top-level, so the two sides never diverge; the removable test's alias fixture now asserts the physical path exactly as the standing proof. Reverses the plan's C7 disposition on observed evidence, not on a review.
- 2026-09-27 [Discovered] Verifier mismatch at 1321909 (2026-09-27), R6: the must said the worktrees line prints only when a qualifying branch exists, while the plan, docs and tests deliberately print it for a failed or cut scan with zero records (never let an incomplete scan read as nothing elsewhere); R6 reworded to name that case, the code unchanged. R7 and R11 fixes ride the same fix batch.
- 2026-09-27 [Discovered] Verifier mismatch at 1321909 (2026-09-27), R7: an empty --where argument fell through to the dashboard with exit 0, a branch carrying a feature file with broken frontmatter or a name/id disagreement answered a false complete-scan not-found, and the must's 'only non-zero exit' ignored argparse's exit 2 for usage errors; the clause now names that exception, and the fix batch makes the locator match on the file name the must already specifies.
- 2026-09-27 [Discovered] Fix batch (2026-09-27, R7): the current-checkout check still matches parsed ids only, so a corrupt or misnamed feature file on this checkout (e.g. product/features/F-NNN-x.md with broken frontmatter) falls through to the branch scan and can answer a false not-found; the branch locator now matches by file name, the here check was left as the unit scoped it -- a decision for the next evolve
- 2026-09-27 [Discovered] Fix batch (2026-09-27, plan text): section 1 now states the current checkout is compared as recorded, but the C7 row of the plan's disposition table still reads 'accepted, section 1 resolves both sides'; left unedited because this unit allowed one plan sentence only
- 2026-09-27 [Discovered] Fix batch 2 (2026-09-27, R7): supersedes the 'here check left as the unit scoped it' line -- the current-checkout check and the branch scan now share one identity rule (_is_file_of: parsed id, or file name F-NNN.md / F-NNN-*.md), so a corrupt or misnamed file here locates as here; a feature file whose blob is gone at the ref is skipped entirely, never located on the branch that deleted it
- 2026-09-27 [Discovered] lens testing deferred: "test_where_flag now asserts about 20 separate locator behaviours in one function" — lands with the next R7 edit: split into named tests over a module-scoped fixture (the shared multi-branch fixture is costly to build, so the split is its own change).
- 2026-09-28 [Discovered] Fix batch 3 (2026-09-28, plan text): supersedes the 2026-09-27 'C7 row left unedited' line -- commit f37248c edited the C7 row to note the build-time reversal, and this batch rewords plan lines 150 and 439 to the as-recorded comparison, so the plan no longer states a resolved-path comparison anywhere

## Acceptance review

- verdict: mismatch
- reviewed-sha: f37248c
- date: 2026-09-28
- R1: test_derived_positions asserts all five positions as exact lines, plus a
  byte snapshot proving nothing is stored. Probes RED: awaiting-merge turned into
  building, and the plan `verdict:` token ignored (any `## Review` counts as
  approval). Behaviour matches: _attribute decides the PR, and _position keeps the
  pinned precedence. untested essentials: a `verdict:` value other than approve
  (the value is ignored by design, as docs/status.md states)
- R2: test_blocked_first pins blocked at index 1, directly after the header that
  now carries the R9 fragment, and checks that a hostile blocked: value renders as
  one line. Probes RED: _line dropped on blocked:, building line inserted before
  blocked. untested essentials: none
- R3 (mismatch, theater on the wiring probe's core.hooksPath clause): the node
  catches a stale entry counted as live (probe RED) and a suppressed checks block
  (RED). But every negative leg of the wiring probe stays GREEN under this node:
  - `hookspath = ".githooks"`, so core.hooksPath is ignored: GREEN
  - a corrupt hooks/hooks.json no longer unwiring: GREEN
  - `enabledPlugins["af@agentic-af"]` accepting any value: GREEN
  The only not-wired fixture (f6ship) has neither hooksPath nor settings, so only
  the settings-absent leg can be observed. The must names core.hooksPath
  explicitly. The same hooksPath mutant goes RED in F-007's
  tests/test_hooks.py::test_wiring_probe_in_status (partials nopath / badjson /
  disabled), but that node is not R3's `test:`. The behaviour itself matches, as
  read in _hooks_line. Fix: add the nopath / badjson / disabled not-wired cases to
  test_queue_checks_and_wiring_probe, or name both nodes in R3's `test:`.
  untested essentials (under R3's node): hooksPath unset, corrupt hooks.json,
  plugin disabled or wrong plugin
- R4: test_fail_soft_corrupt_frontmatter spawns the real bin/af (exit 0, the
  unparseable path listed, valid features rendered, no Traceback) and asserts the
  handler catch-all. Probes RED with the mutant served to the spawned process:
  unparseable block suppressed, `prs: unavailable` suppressed. untested
  essentials: none
- R5: test_quiet_output keeps golden byte-equality with _age pinned. Probe RED:
  the verbose block printed in quiet mode. `af status -v` is spawned once in
  test_worktree_line to prove the alias exists. untested essentials: none
- R6: the reworded must now names the failed or cut scan note case, and the code,
  docs and test agree on it. test_worktree_line survives 14 probes, all RED:
  - cap 4; worktree-first sort dropped; oldest-first branch order
  - current branch kept; --no-merged dropped; status filter off (shipped rendered)
  - _line dropped on the fragment; detached records admitted
  - verbose block dropped; budget never checked
  - failed-scan note silenced; zero-record note hidden; no-base note rendered
  - corrupt frontmatter raising
  On the real repo it renders `worktrees (1): F-020 backlog @ …/f-020-light-loop`.
  Code quality, Naming as compression / Illegal states unrepresentable: scan
  records are 6-tuples read positionally (r[1], r[3], r[4]) in build_status (a
  note). The 3 s budget is checked between branches only, and docs/status.md now
  states that truthfully. untested essentials: non-UTF-8 branch names or blobs
- R7: the previous mismatch is fixed:
  - `--where ""` refuses with exit 1 (cli now tests `is not None`).
  - The raw argument is validated before sanitising, so `F-1<ESC>00` is refused.
  - One identity rule, _is_file_of (parsed id, or file name F-NNN.md /
    F-NNN-*.md), is shared by the here check and the branch scan. A corrupt or
    misnamed file locates, a gone blob is skipped, and only RuntimeError is
    skippable (a timeout fails the scan).
  test_where_flag survives 13 probes, all RED:
  - file-name rule dropped; loose prefix (F-140 matching F-1400-x)
  - here check ignoring unparseable files; here check matching ids only
  - sanitised argument validated; every exception swallowed; gone blob kept
  - branch checked before here; scan note collapsed into not-found
  - exit 0 on a miss; bare branch rendered as a path
  - cli back to `if args.where:`; cli exception path exiting 0
  On the real repo, F-004 gives `@ here` (rc 0), F-999 gives not-found (rc 1),
  `""` and `bogus` give not-a-feature-id (rc 1), and a bare `--where` exits 2
  (argparse).
  Wording note: read literally, the must's `F-NNN*.md` would match F-1400-x.md for
  F-140. The code and docs use the stricter, correct F-NNN.md / F-NNN-*.md rule,
  which the test pins. Rewording the must at the next evolve is recommended.
  Code quality, Fail fast and loud: `except RuntimeError: continue` in
  _features_at also skips a `git show` that fails for a reason other than a
  deleted blob (a note).
  untested essentials: `rev-parse --abbrev-ref HEAD` failing after a here match
  (the answer is location unknown with exit 1, although the file was located)
- R8: test_queue_empty_hint checks exact lines for both parts, the three-id
  boundary with and without +N, ideas only, neither (old line byte-identical), a
  live entry beside a dead one, and a missing section. Probes RED: cap 4,
  in-progress counted as unqueued, ideas part always shown, groom pointer dropped,
  empty line changed. The all-backlog shortcut holds by classify's definition, as
  documented. untested essentials: none
- R9: test_last_line tabulates _age at the unit boundaries including a negative
  value, and checks 60, 61 and 70 character subjects, an ESC in the subject, the
  discovery suffix and an unborn HEAD. Probes RED: cut at `< 60`, _line dropped,
  hour boundary `<=`, day boundary moved to 24h, `unknown` rendered on failure.
  Code quality, Explicit dependencies: _age defaults to the wall clock, but the
  decision takes `now` (acceptable). untested essentials: a non-git directory as
  distinct from unborn; a detached-HEAD header
- R10: test_open_for_you_count_and_explainer checks that zero open items render no
  group and no explainer, and that 3 items across 2 plans give `Open for you (3)`
  with the explainer last. Probes RED: plans counted instead of items, explainer
  dropped, group always rendered. untested essentials: none
- R11: the previous theater is fixed. F-127 now holds #3, so each of the two
  own-file hits of PR #4 is observable only through #4, and #8 pins gh's
  first-PR-wins. Probes all RED:
  - first own-file hit only (the earlier GREEN probe); last PR wins
  - own-file precedence dropped; shared glob attributed to its first owner
  - blocked feature excluded, so its PR is re-attributed; shipped feature competing
  - blocked feature rendered with its PR
  untested essentials: malformed gh entries (non-dict PR, missing files, null
  number); a PR with a unique glob hit plus a shared glob hit
- R12: test_removable_worktrees probes RED: current listed, main checkout listed,
  unmerged listed, base listed, oldest-first order, prunable listed, locked skipped.
  "Nothing is ever deleted" rests on the test's before/after snapshot, as read; a
  deleting-mutant probe was not run because the permission classifier denied its
  command text. Security, Injection and OWASP awareness: the quoted removal
  command is not shell-escaped (display only, never executed; a note). On the real
  repo it renders `removable (2): /Users/tomas/code/agentic-af-f-020 — … ·
  …/agentic-af-mut — …`. untested essentials: a freshly added worktree whose branch
  has no commits beyond main counts as merged and is listed (true to the must,
  possibly surprising)
- docs: docs/status.md matches behaviour as implemented. Checked against code and
  probes: the --where table (identity rule, empty and control-character refusal,
  the exit-2 argparse carve-out), the time-bound paragraph, and the gone-blob and
  corrupt-file rules. af_lib/cli.py's status help now says the dashboard exits 0
  and --where exits 1. Notes:
  - The -v help still omits the worktree detail lines.
  - The history-shaped phrase "byte-identical to pre-F-010" remains in
    docs/status.md and in a test comment.
  MAX_LOC 3300 is consistent across af_lib/checks.py, CLAUDE.md and
  docs/checks.md, and `af check --all` is ok at head.
- Feature lenses:
  - testing (docs/lenses/testing.md Code-time), "write boundary and error-path
    cases": violated for R3 (above).
  - testing, "one behaviour per test": test_where_flag asserts about 20 behaviours.
    Recorded in Notes as `lens testing deferred:`; a named note, not a verdict
    input.
  - testing, "no sleeps, wall clock": holds (fixed commit dates, _age pinned,
    SCAN_BUDGET patched). The only sleep is the pre-existing gh-hang stub.
  - simplicity (docs/lenses/simplicity.md Plan-time; the lens has no Code-time
    section): _pr_number is replaced and the C7 resolve guard deleted; the new
    parts (--where, -v, NO_BASE) are counted and justified in Notes. No violation.
- platforms: none declared, so no domain doc applies
- plan review: `outcome: converged (round 1)`; all round-1 verdicts are in their
  accepting sets, and accepted dispositions are present. Named notes:
  - Plan §1 now says "compared as recorded" and the C7 row notes the reversal, but
    plan line 150 still says "(resolved-path comparison)" and line 439 "comparing
    unresolved paths".
  - The 2026-09-27 Notes line "C7 row … left unedited" is stale, because f37248c
    edited the row.
  - The plan was edited after convergence with no review round.
- notes: existence ≠ activation. --where, -v, the worktrees: and removable: lines
  and the header fired on this repo at head. Mutation harness: scratch copies of
  af_lib/status.py (and af_lib/cli.py for two probes), served to pytest and the
  spawned bin/af through a sitecustomize import hook. A no-op mutant stays GREEN
  and an import bomb goes RED. Targeted fix for a match: make R3's `test:` observe
  the core.hooksPath, hooks.json and plugin-enabled not-wired legs.
