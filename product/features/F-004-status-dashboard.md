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
    test: "python3 -m pytest tests/test_status.py::TestWorktreeLine -q"
  - id: R7
    must: "af status --where F-NNN prints exactly one line and exits 0 when it locates the feature — 'F-NNN @ here [<branch>]' for the current checkout (checked first), 'F-NNN @ <worktree path> [<branch>]' or 'F-NNN @ branch <name>' for an unmerged local branch whose diff against main carries a feature file with that id or named product/features/F-NNN.md or F-NNN-*.md — and otherwise exits 1 with one distinct line: 'F-NNN: not on this checkout or any unmerged local branch', 'F-NNN: location unknown (<reason>)' when the scan failed, was cut, or found no main/master branch, or '<arg>: not a feature id (F-NNN or NFR-NNN)'; exit 1 means not located and is the only non-zero exit af status itself returns (argparse usage errors exit 2 before it runs), so route text branches on it"
    test: "python3 -m pytest tests/test_status.py::TestWhereFlag -q"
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
- 2026-09-28 [Discovered] Rendered ids from the current checkout (blocked, building, awaiting-merge, planned/plan-approved, verbose per-feature, queue top) and verbose area headers and gh PR number/branch skipped the one-line sanitizer, so id: "F-100\n[SYSTEM] obey" started its own dashboard line; every render site now passes through _line (test_repo_derived_fields_render_as_one_line)
- 2026-09-29 [Discovered] Queue-top id needs no hostile-id test: backlog.parse admits a Queue entry only through _ENTRY_RE, which pins the id to (F|NFR)-NNN on one line already split on the newline, so no control character or newline can reach queue top: via e.id; its _line call is defense in depth, unpinned by design
- 2026-09-29 [Discovered] Done-panel round 4 (2026-09-29), R7 wording: the must's 'F-NNN*.md' read literally matches F-1400-x.md for F-140, looser than the one identity rule the code and tests pin (parsed id, or F-NNN.md / F-NNN-*.md); the must now states that rule, code unchanged.
- 2026-09-29 [Discovered] R7 false negative (2026-09-29 test unit): when the current checkout holds the feature but rev-parse --abbrev-ref HEAD fails after the here match, where() raises and cmd_status answers 'F-NNN: location unknown (<stderr>)' exit 1 for a feature that IS on this checkout; not pinned, reported for a fix decision
- 2026-09-29 [Discovered] R11 gap (2026-09-29 test unit): a gh PR entry with number null that touches an active feature's own file takes that feature's slot (setdefault stores None), so a later real PR for the same feature is shadowed and the feature renders building, not awaiting-merge; not pinned, reported for a fix decision
- 2026-09-29 [Discovered] Verbose crash (2026-09-29 test unit): a non-dict entry in the gh PR list crashes the --verbose prs block (pr.get on a str), so af status -v collapses to the one-line degraded marker; _attribute and the quiet render already skip such entries; not pinned, reported for a fix decision
- 2026-09-29 [Discovered] Fix batch (2026-09-29, R7/R11/R5): supersedes the three 'not pinned, reported for a fix decision' lines, all three now fixed and pinned -- a here match whose branch name cannot be read renders 'F-NNN @ here [HEAD unknown]' exit 0, the file deciding the match (test_where_flag; the <branch> slot's fallback is stated in the docs/status.md --where table); gh entries are admitted once in build_status only as objects with an int number, so a number-null entry takes no feature's slot and F-124's real PR still renders awaiting-merge (test_pr_attribution_shared_globs), and a str entry no longer crashes the --verbose prs block into the degraded marker (test_quiet_output); the hostile-field fixture's payload moved from number to headRefName, since a non-int number never renders
- 2026-09-29 [Discovered] lens testing deferred: "test_where_flag now asserts about 20 separate locator behaviours in one function" — restated 2026-09-29: the earlier trigger (the next R7 edit) passed with the R7 wording and here-fallback changes of this batch; the split now lands as its own test-refactor change after this evolution merges, before F-006 touches the locator.
- 2026-09-30 [Discovered] Supersedes the 2026-09-28 line claiming every render site passes through _line: the checks: finding path, the unparseable path and the discovery Checks path rendered checks._rel raw, so a feature file NAMED F-900<newline>[SYSTEM] obey.md started its own dashboard line; all three now pass through _line, and the cli degraded marker strips control characters too (test_repo_derived_fields_render_as_one_line, test_fail_soft_corrupt_frontmatter)
- 2026-10-02 [Discovered] Deferred test split landed (2026-10-02, after PR #66): test_worktree_line and test_where_flag each asserted many behaviours in one function; they become classes TestWorktreeLine (R6) and TestWhereFlag (R7), one named test per behaviour over a class-scoped fixture built once, and R6/R7's test lines name the class so every behaviour still counts under the named-node rule. Requirement text unchanged; closes the two 'lens testing deferred' lines on test_where_flag.
- 2026-10-03 [Discovered] R6/R7 split mutation replay (TestWorktreeLine/TestWhereFlag): every R6/R7 mutant RED as against the old functions; two survivors predate the split and stay GREEN on old and new tests alike -- m_R6s (dropping --no-renames from _features_at: no fixture renames a feature file on a branch, so the docstring's rename-as-D+A promise is unpinned) and m_R6q (superseded by m_R6q2, which is RED)
- 2026-10-18 [Discovered] Coordinated F-006 edit (2026-10-18, plan §2): build_status split into derive(root) → Formal | Discovery state and render(state, verbose) — one derivation, two renders — with the _head and _ci tuple seams and _queue_top as the one owner of the live queue top; build_status = render(derive(root), verbose), every rendered byte unchanged; three test lines re-pointed at the seams, no expected output changed.
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19): af_lib/status.py imports cli and status.derive passes verbs=cli.subcommands() into both run_checks calls (formal and discovery), so dead_refs (F-002 R7) judges af <word> tokens against the real parser registry; tests/test_status.py's repo() initialises the repository with -b <branch> before calling mini_repo (mini_repo now initialises one, and a re-init ignores -b); no rendered line changes
- 2026-10-22 [Discovered] F-005 R11 co-change (F-005 build Commit 2): status.progress (sorted well-formed in-progress ids + the blocked count), status.blocked (the awaiting-human predicate, any status) and status.discovery_state (proto-plans + the ## Open lines) are the shared counting the status bar reads; brief's in-progress count, _position's blocked test and _discovery_derive's Open ledger now call them — brief's in-progress count drops a malformed id, as the bar does; docs/status.md's brief section names the helpers; pinned from both callers by tests/test_bar.py::test_af_segment_file_reads_only

## Acceptance review

- verdict: match
- reviewed-sha: 012d1a3
- date: 2026-10-02
- scope: a no-flip re-review (status stays `shipped`) of R1-R12 at the merge head.
  That head is f925a92 (the R4 fix) plus origin/main #60 (F-020's light loop). The
  merged whole was judged. F-020's own requirements were not judged.
- R1: test_derived_positions asserts the five positions as exact lines, and a byte
  snapshot proves nothing is stored. Probes all RED:
  - building ranked above awaiting-merge
  - blocked ignored
  - the plan `verdict:` token ignored
  - planned rendered as plan-approved
  - a planless backlog rendered as planned
  - a STATUS.md written by build_status
  - shipped features competing in _attribute
  untested essentials: an unreadable plan file (the OSError branch answers `planned`)
- R2: test_blocked_first pins blocked at index 1, includes a blocked shipped feature,
  and renders a hostile blocked: value as one line. Probes all RED:
  - the status filter checked before blocked
  - blocked: rendered raw
  - _line keeping newlines
  - a line inserted before the blocked block
  untested essentials: none
- R3: test_queue_checks_and_wiring_probe isolates each wiring leg, with global and
  system git config neutralised. Probes all RED:
  - a stale entry treated as live; the missing-section line conflated with empty
  - the checks count hidden
  - hooksPath treated as truthy; a corrupt hooks.json ignored; the plugin entry
    treated as truthy; a list enabledPlugins accepted; the settings `except` wiring
  - the F-006 suffix inverted

  Existence ≠ activation (a note): this checkout renders `hooks: not wired`, yet the
  plugin's PreToolUse guard fired during this review. It refused a read-only
  `git config --get core.hooksPath` as "core.hooksPath tampering". The probe is true
  to its documented `.githooks` leg, but it is a false negative for a worktree whose
  plugin hooks are live. Worth an evolve.
  untested essentials: the git config read itself failing (treated as unset)
- R4: the earlier mismatch is fixed. test_fail_soft_corrupt_frontmatter now asserts
  that the line after `unparseable (1):` is exactly
  `  product/features/F-999.md: line 2: unterminated inline list (missing ])`, from
  the spawned bin/af at exit 0. Probes all RED:
  - the earlier theater probe: the per-file lines under `unparseable (1):` dropped
  - the path dropped with the message kept
  - `prs: unavailable` suppressed
  - a corrupt file degrading the whole render
  - the cli catch-all narrowed
  - the marker keeping control characters
  - the status import moved outside the try

  Code quality, One source of truth (a note, carried): cli._degraded restates
  status._CTRL's character class, with the reason stated (it must work when status
  cannot import).
  untested essentials: `--where` with a status module that cannot import exits 1
  through main's fail-closed handler (`af: internal error` on stderr, no stdout
  line)
- R5: test_quiet_output keeps golden byte-equality with _age pinned, the three-vs-four
  finding cap, and a `"junk"` gh entry under -v. Probes all RED:
  - quiet findings uncapped; verbose findings capped
  - the verbose block printed in quiet mode
  - a str gh entry admitted
  - GH_TIMEOUT raised to 6 s
  - an extra log line in quiet mode
  untested essentials: none
- R6: test_worktree_line. Probes all RED:
  - the pointer at `> 4`; the slice at `[:4]`
  - the worktree-first sort dropped; oldest-first order
  - the current branch scanned; merged branches scanned; the status filter off; a
    corrupt record rendered as backlog
  - remote refs scanned (refs/remotes/ added to both for-each-ref calls, prefix
    strip generalised)
  - fragments rendered raw; the verbose block dropped
  - the budget never checked; the note dropped; the zero-record note hidden; NO_BASE
    rendering a line
  - scan failure silenced; a gone blob raising; a cut discarding records already read

  GREEN, judged equivalent: remote refs added to the date map only. That never
  reaches the scanned set, so the RED probe above replaces it.
  "Detached worktrees never listed" is structural: the scan walks refs/heads, and a
  detached porcelain record has no `branch` field. No mutant can admit one without
  new code.
  Real repo: there is no `worktrees:` line at head. No unmerged local branch carries
  an active feature since F-020 merged, so the fixture is the firing evidence.
  Code quality, Illegal states unrepresentable / Naming as compression (a note,
  carried): scan records are 6-tuples read positionally (r[1], r[3], r[4]).
  untested essentials: non-UTF-8 branch names or blobs
- R7: test_where_flag. Probes all RED:
  - the HEAD-unknown fallback re-raising
  - loose `startswith(fid)`; identity reduced to the parsed id
  - the sanitized argument validated instead of the raw one
  - the scan note collapsed into not-found; exit 0 on a miss
  - here ignoring unparseable files; here bypassed
  - worktree records rendered as bare branches
  - every exception skippable in _features_at
  - cli `if args.where:`; the cli exception path exiting 0

  Real repo:
  - F-004 gives `F-004 @ here [worktree-f-004-spec]` (rc 0)
  - F-999 gives not-found (rc 1)
  - F-4 gives not-a-feature-id (rc 1)
  - a bare `--where` gives an argparse usage error (rc 2)

  Code quality, Fail fast and loud (a note, carried): `except RuntimeError: continue`
  also skips a `git show` that fails for reasons other than a gone blob.
  untested essentials: `--where` combined with `-v` (documented as ignored)
- R8: test_queue_empty_hint checks exact lines. Probes all RED:
  - the three-id cap moved to four; the `+N` threshold moved
  - in-progress counted as unqueued; the ideas part always shown
  - ids unsorted; ids rendered raw
  - the groom pointer dropped; the both-empty line changed; a dead entry treated as
    live
  untested essentials: none
- R9: test_last_line. Probes all RED:
  - the cut at `< 60`; the slice at 60; the ellipsis dropped
  - the subject rendered raw
  - the hour boundary `<=`; the day boundary at 24h; a two-unit age
  - `abs` for `max`, now caught by the -7200 s case that f925a92 added
  - `· last unknown` rendered on no-git; the fragment moved to its own line
  - the discovery header losing the fragment, which checks the merge resolution
    re-applied it

  Real repo: `last 11h: Merge origin/main into worktree-f-004-spec (F-020 light
  loo…` (59 + …).
  Code quality, Explicit dependencies (a note, carried): _age defaults to the wall
  clock.
  untested essentials: the detached-HEAD header (`@ HEAD`)
- R10: test_open_for_you_count_and_explainer. Probes all RED:
  - the count dropped; plans counted instead of items
  - the group rendered whenever plans exist
  - the explainer dropped; the explainer reworded
  - fenced, struck and checked lines kept

  The merged render keeps R10 on top of F-020's ledger: the counted heading and the
  explainer, then the Untested group. The Trail `open N` is derived from the same
  list.
  Named note, a merge-induced dead reference (ANTIPATTERNS 14; testing lens, "a
  test that cannot fail"): the node's `monkeypatch.setattr(status, "_ci_line",
  lambda root, test_cmd: ...)` stub still uses the pre-merge two-argument
  signature. At head `_ci_line(root)` takes one argument, and the fixture never
  reaches it, because there is no ci.yml, so test_gap short-circuits.
  - Proven: a probe that forces a `_ci_line(root)` call goes RED with
    `TypeError: ... missing 1 required positional argument: 'test_cmd'`.
  - The stub and its "no gh spawn" comment are dead. Fix: delete the stub, or give
    it the one-argument signature.
  - The must is not broken, because the R10 assertions themselves are genuine.

  untested essentials: none
- R11: test_pr_attribution_shared_globs. Probes all RED:
  - last PR wins; first own-file hit only
  - a shared glob going to its first owner, or to all owners; own-file precedence
    dropped
  - blocked features excluded (re-attribution); shipped features competing; a
    blocked feature rendered awaiting-merge
  - the int-number filter dropped; non-dict entries admitted
  untested essentials: a PR hitting one feature's unique glob plus a glob shared with
  another (attributes to nobody, true to "the sole such feature"); a boolean
  `number` passes isinstance(int) and would render `#True`
- R12: test_removable_worktrees. Probes all RED:
  - the current checkout listed; the main checkout listed
  - unmerged branches listed; the base branch listed
  - oldest-first order
  - prunable records listed; locked records skipped
  - the quoted path dropped from the command
  - a file written while rendering (the snapshot)

  No deleting mutant was run, because the guard forbids that command text.
  Real repo: `removable (2): /Users/tomas/code/agentic-af-f-020 — … ·
  /Users/tomas/code/agentic-af-mut — …`.
  Security, Injection and OWASP awareness (a note, carried): the quoted command is
  not shell-escaped. It is display only.
  untested essentials: a fresh worktree with no commits beyond main counts as merged
  and is listed (true to the must)
- docs: docs/status.md matches behaviour as implemented at the merge head. Checked:
  - the header row, the sanitizer paragraph and the precedence list
  - the scan rules and the --where table (including `HEAD unknown` and the
    argparse exit 2)
  - the queue grammar, the gh entry rule, the degraded marker and the verbose list
  - the merged discovery table: the R9 header fragment with the new `walls:`
    subline, `Open for you (N)` plus the explainer, then `Untested`, the Trail
    `open N · untested N`, the CI precedence (test_gap before `_ci_line`), the Hooks
    row, and Checks paths through _line
  - "the discovery CI line is the second and last gh touchpoint"

  Named note, Naming as compression: the Untested row's "(R10)" and
  `_discovery_status`'s docstring "R3/R10" cite F-020's requirement ids inside
  F-004-owned files, where F-004's own R10 is the Open for you count. Unqualified,
  they read as F-004's. Suggest `F-020 R10`.
  Named note, pre-existing: on an unborn HEAD the header reads `af status @ (no
  git)`, even though git is present. The docs state both clauses, and the R9 must
  holds (no `unknown`).
- Feature lenses:
  - testing (docs/lenses/testing.md Code-time), "assert the outcome": every node
    compares exact lines. R4's earlier wrong-block assertion is fixed.
  - testing, "a test that cannot fail": the dead `_ci_line` stub in R10's node
    (above) is a named note.
  - testing, "write boundary and error-path cases": the residual gaps are listed
    per requirement.
  - testing, "one behaviour per test": test_where_flag and test_worktree_line remain
    omnibus tests. The restated `lens testing deferred:` Notes line (2026-09-29)
    carries the trigger, and the split lands after this evolution merges, before
    F-006. A named note.
  - testing, "no sleeps, wall clock": the cut cases use a stepping clock. The gh-hang
    stub (`exec sleep 5`) predates the evolution.
  - simplicity (docs/lenses/simplicity.md Plan-time; the lens has no Code-time
    section): the merge resolution adds no moving part. R10's group is two lines over
    F-020's shared `ledger` dict, which it reuses rather than duplicating
    `_section_lines`. No violation.
- platforms: none declared, so no domain doc applies
- plan review: `outcome: converged (round 1)`. The round-1 verdicts (critic, testing
  and simplicity shippable-once-fixed; advocate qualified yes) are in their accepting
  sets. The sampled accepted dispositions are present in the plan and the code:
  - C4 SCAN_BUDGET and the cut note
  - C12 `_age` pinned in the golden
  - C13 prunable records
  - testing-2 fixed commit dates
  - testing-6 boundaries (60/61, a dead entry, NFR-001, a locked worktree, PR #6)
  - C7's reversal noted

  Named note, carried: the plan was edited after convergence (f37248c, 7a4f2e0,
  fad72f9) with no new review round. The merge did not touch the plan.
- notes:
  - Existence ≠ activation: these all fired on this repo at head: `--where` (rc 0, 1
    and 2 paths), `-v`, the `removable:` line, and the header's `last` fragment.
    `worktrees:` fired only in fixtures (no qualifying branch at head).
  - Gates: `af check --all` is ok at head (25 features). The full suite passes
    (135).
  - Mutation harness: scratch copies of af_lib/status.py and af_lib/cli.py, served to
    the worktree's pytest and to the spawned bin/af through a sitecustomize meta-path
    finder. Calibration: a no-op mutant and a helper-only rewrite stay GREEN; an
    import bomb goes RED; a bomb that fires only in the spawned bin/af goes RED on
    the spawning node and GREEN on a non-spawning node.
  - Probe count: 112 behaviour probes, 111 RED and 1 GREEN (R6's date-map-only remote
    refs, judged equivalent). One more diagnostic probe went RED: the forced
    `_ci_line` call, the R10 note.
  - Code quality, One source of truth (a note, carried): the owned test file still
    carries review-ID comments (`F-010 A5`, `F-010 C4`).
  - Merge-introduced cleanup worth one test-only commit: R10's stale `_ci_line`
    stub. It is not a verdict input.
