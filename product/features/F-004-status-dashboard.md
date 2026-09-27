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

## Acceptance review

- verdict: mismatch
- reviewed-sha: 1321909
- date: 2026-09-27
- R1: test_derived_positions asserts all five positions with exact lines plus a
  byte-level snapshot proving nothing is stored. Probes all RED: awaiting-merge
  turned into building, blocked check dropped, plan verdict token ignored. The
  behaviour matches; R11's _attribute now feeds _position without changing its
  precedence order. untested essentials: a verdict: value other than approve
  (behaviour is documented, carried over from the 84cede4 review)
- R2: test_blocked_first pins blocked at index 1 now that the R9 fragment sits in
  the header, and a hostile blocked: value renders as one line. Probes RED: _line
  dropped on blocked, blocked block suppressed, header fragment moved to its own
  line. untested essentials: none
- R3: test_queue_checks_and_wiring_probe covers queue top with stale-skip, the
  missing-section line, a failing fast check and every wiring-probe leg. Its
  stale-only case now asserts the R8 hint. Probes RED: stale counted as live, hooks
  always wired. Code quality, One source of truth (code history never in a
  comment): the _hooks_line docstring still says "the pre-F-007 settings hooks
  block". untested essentials: none new
- R4: test_fail_soft_corrupt_frontmatter spawns the real CLI (exit 0, unparseable
  path, valid features render, no Traceback) and asserts the handler catch-all.
  Probes RED with the mutant loaded into the spawned bin/af through an import hook:
  unparseable block suppressed, prs: unavailable suppressed. A corrupt file at
  another ref is skipped (R6 fixture i). untested essentials: none
- R5: test_quiet_output keeps golden byte-equality with _age pinned to 0m. Probes
  RED: feature lines printed in quiet mode, last fragment moved to its own line.
  test_worktree_line spawns `af status -v` once to prove the alias exists.
  untested essentials: none new
- R6 (mismatch, spec against behaviour): the must says the line prints "only when
  at least one local branch ... has" active features, yet the code prints
  `worktrees (0): local branch scan failed` and `worktrees (0): scan cut after N of M
  branches (3s)` when zero such branches were found. test_worktree_line asserts both
  lines. docs/status.md and plan §1/§2 (C2, C4) choose this on purpose and it is the
  honest "could not say" signal, but the must's exclusive condition is broken as
  written. Fix: reword R6 to name the note case (a spec edit, no code change).
  Otherwise the test is strong: 14 probes all RED (--no-merged dropped, current
  branch kept, status filter off, cap 4, worktree-first sort dropped, oldest-first
  order, _line dropped on id, corrupt-blob exception propagating, detached listed,
  non-heads refs read, verbose block dropped, note silenced, no-base note rendered,
  budget never checked). Fixed commit dates make the ordering deterministic. The
  real-repo run shows `worktrees (1): F-020 backlog @ …/f-020-light-loop` and its -v
  age line. Code quality, Naming as compression: the scan's records are positional
  tuples read as r[1]/r[3]/r[4] in build_status. untested essentials: the 3 s budget
  is checked only between branches, so one branch with many feature files, or a
  hung git call (each _git has a 10 s timeout), can run past it; branch names or
  blobs that are not valid UTF-8
- R7 (mismatch, behaviour): (a) `af status --where ""` renders the full dashboard
  and exits 0, because cmd_status tests `if args.where:` for truthiness. That is not
  one line, and exit 0 reads as "located", the fail-open that C2 and the must
  forbid (reproduced on this repo, rc=0). (b) When a branch's diff carries
  product/features/F-115-bad.md with broken frontmatter, `where(root, "F-115")`
  returns `F-115: not on this checkout or any unmerged local branch`, exit 1. That
  is a false complete-scan not-found, though the must locates on the diff carrying
  product/features/F-NNN*.md. _features_at skips the path under a bare `except
  Exception` and the scan still counts as complete; a file whose name and id
  disagree shows the same divergence (scratch probe). What passes: test_where_flag
  asserts every (line, code) tuple exactly, plus one real spawn and the cmd_status
  exception path. Probes RED: branch checked before here, exit 0 on miss, scan note
  collapsed into not-found, id validation dropped, active-only filter, bare branch
  rendered as a path. Real repo: `--where F-004` gives `@ here` rc 0, F-999 gives
  not-found rc 1, `bogus` gives not-a-feature-id rc 1. Code quality, Fail fast and
  loud (never swallow an exception): the per-path catch-all in _features_at also
  swallows git timeouts and turns "could not say" into "nothing". Security,
  Trust-boundary validation: the argument goes through _line before validation,
  so `F-1<ESC>00` is normalised to F-100 and located instead of refused (minor).
  untested essentials: empty argument; corrupt or misnamed feature file at a ref or
  on the current checkout; argparse usage errors exit 2 (for example `--where` with
  no value), outside the must's "only non-zero exit"
- R8: test_queue_empty_hint asserts the exact line for both parts, for the three-id
  boundary with and without +N, for ideas only, for neither (old line
  byte-identical), for a live entry beside a dead one, and for a missing section.
  The building F-201 stays excluded. Probes RED: cap 4, ideas part always shown,
  in-progress counted as unqueued, hint dropped. The build note on the plan's no-op
  exclusion holds, because classify defines live as "names a backlog feature".
  Note: with no ## Queue section the missing-section line wins even when Ideas
  exist. The docs and plan scope it that way; the must's "no live entry" wording is
  broader. untested essentials: none
- R9: test_last_line tabulates _age at every unit boundary including negative, and
  checks the header regex, subjects of 60, 61 and 70 characters, an ESC in the
  subject, the discovery suffix and an unborn HEAD rendering `af status @ (no git)`
  with no fragment. Probes RED: cut at 60 instead of >60, _line dropped, hours
  boundary moved, `unknown` rendered on failure; the own-line fragment probe goes
  RED in test_blocked_first. Real header: `… · last 19m: feat(F-004): empty-queue
  hint, Open-for-you count, PR attri…`. Code quality, Explicit dependencies: _age
  reads the wall clock through its default, which is acceptable because the
  decision takes `now`. untested essentials: "repository unavailable" (not a git
  repo) as distinct from unborn; a detached-HEAD header
- R10: test_open_for_you_count_and_explainer checks that zero open items render no
  group and no explainer, and that 3 items across 2 plans give `Open for you (3)`
  with the items directly beneath and the explainer last. F-020's three labels
  are relabelled in tests/test_discovery.py (seen passing). Probes RED: plans
  counted instead of items, explainer dropped, group always rendered.
  untested essentials: none
- R11 (mismatch, theater on one clause): the must says "every such feature whose own
  file the PR touches is attributed". The only multi-own-file PR in the fixture is
  #4 (F-121 and F-122 own files), and F-122 already holds #3 through setdefault. So
  mutating _attribute to attribute only the FIRST own-file hit (`for f in hits[:1]`)
  leaves the test GREEN, and the C9 "every" rule has no test that can fail. Fix:
  give the second own-file feature no earlier PR in the fixture (or add a third
  own-file hit) so each attribution of #4 is observable. Other probes all RED:
  shared glob attributed to the first owner, own-file precedence dropped, shipped
  competing, last PR wins, blocked feature excluded (its PR re-attributed). The
  behaviour, read in code, matches every clause. untested essentials: malformed gh
  entries (non-dict PR, files missing or non-list, number null); a PR whose unique
  glob hit comes alongside a shared glob hit (attributes to nobody by the "sole"
  reading, unasserted)
- R12: test_removable_worktrees checks two and then four merged worktrees
  newest-first with the exact quoted command, an unmerged worktree absent, a locked
  one listed, a prunable one absent, the current worktree excluded, a symlink-alias
  worktree listed by its physical path, the main checkout on a merged branch never
  listed, a linked worktree on main never listed, and a before/after snapshot
  (nothing deleted). Probes RED: current listed, main listed, unmerged listed, base
  listed, oldest-first order, prunable listed, locked skipped, a deleting mutant,
  command dropped. The C7 reversal holds: a scratch probe through /tmp on macOS shows
  that worktree porcelain and --show-toplevel both report /private/tmp. Real repo:
  `removable (2): /Users/tomas/code/agentic-af-f-020 — git worktree remove …`.
  Security, Injection and OWASP awareness: the quoted `git worktree remove <path>`
  is not shell-escaped, so a path with spaces or metacharacters yields a
  copy-paste command that misbehaves (display only, never executed). untested
  essentials: removable after a scan failure (no line, by construction); two
  worktrees on one branch (the wt_of dict keeps one)
- docs: docs/status.md matches behaviour except where noted. (1) The --where table
  says a malformed argument gives `<arg>: not a feature id` with exit 1, and that
  these are "the only non-zero exits". False for an empty argument (dashboard,
  exit 0) and for argparse usage errors (exit 2). (2) "not on this checkout or any
  unmerged local branch | complete scan, nowhere" is false for a corrupt or
  misnamed feature file at a ref. (3) "the scan stops after 3 s" holds between
  branches only (see R6). (4) af_lib/cli.py's status help still says "always exit
  0", contradicting --where. The same help omits the worktree lines from -v's list.
  docs/checks.md, CLAUDE.md and LOG record the 3300 budget raise consistently
  (MAX_LOC 3300; af check --all green at head).
- Feature lenses: testing (docs/lenses/testing.md Code-time) is violated on "A
  test that cannot fail … is deleted, not kept": R11's #4 assertion cannot fail
  under the first-hit mutation. "One behaviour per test" is stretched: each
  requirement node bundles 6–14 behaviours, named by spec line rather than per
  behaviour, which is a note and not a verdict input. "No sleeps, wall clock":
  fixed commit dates, _age pinned, and the SCAN_BUDGET monkeypatch keep the new
  tests deterministic. The only sleep is the pre-existing R5 gh-hang stub.
  simplicity (docs/lenses/simplicity.md, Plan-time; it has no Code-time section):
  it deletes/replaces _pr_number; 2 new moving parts (--where, -v) plus the NO_BASE
  special case; cheaper alternatives are quoted (§10 C, reword -v); the deletion
  drill is 6 files, above five and acknowledged (--where declared shared
  infrastructure); the R10 explainer is a weighed compensating line. No violation.
- platforms: none declared in F-004's frontmatter, so no domain doc applies
- plan review: `outcome: converged (round 1)`, and all round-1 verdicts are in
  their accepting sets (critic and specialists shippable-once-fixed, advocate
  qualified yes). Accepted dispositions are present in the sections they name. But
  C7's "§1 resolves both sides" still stands in plan §1 although the build removed
  the resolve on evidence (feature Notes 2026-09-26), so plan text and code now
  disagree. §1, the lens self-report and §12 were edited after convergence with no
  review round. Both are named notes, not verdict inputs.
- notes: existence ≠ activation. --where, -v, and the worktrees:, removable: and
  header lines fired on this repo at head (outputs quoted above). Mutation
  harness: a scratch copy of af_lib/status.py, served to pytest and to the spawned
  bin/af through a sitecustomize import hook; a no-op baseline stays GREEN and an
  import bomb goes RED. Code quality, One source of truth: history-shaped comments
  remain in status.py outside this evolution's ride-along ("byte-identical to
  pre-F-010", "(F-010 R5)", "pre-F-007 settings hooks block"). Targeted fixes for
  a match: reword R6's condition; make `--where ""` refuse with exit 1; make
  --where locate (or answer "location unknown") for an F-NNN*.md path at a ref
  whose frontmatter fails to parse, and update the docs table to match; make R11's
  fixture observe every own-file attribution.
