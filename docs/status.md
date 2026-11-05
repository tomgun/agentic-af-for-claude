---
summary: "af status — the derived fail-soft dashboard: output contract, position precedence, worktrees/removable lines and the local-branch scan, --where locator (stable interface), queue grammar + backlog health, area grouping, wiring probe, gh degrade, degraded marker, the graduating-phase render (hardened line + finish line), the discovery-phase render, the next: line and its push hint, the SessionStart brief's three lines"
---

# af status

`./bin/af status` renders the derived dashboard from the repo root. Zero state:
everything is computed live from feature frontmatter, plan files, git, and
(optionally) open PRs — nothing is written, ever, and there is no STATUS.md or
session log to go stale. Unlike `af check` it is fail-soft: the dashboard always
exits 0 (degraded marker below); the one exception is [`--where`](#--where-f-nnn-the-locator),
whose exit code is its answer. The dashboard reports; it never blocks.

The render is chosen by the repo's phase (`product/af.json`, one reader:
`af_lib.init.read_phase`) — three renders: no file or no `phase` key → the formal
render below; `"phase": "graduating"` → the formal render with three insertions,
the [graduating render](#graduating-phase-render); `"phase": "discovery"` → the
[discovery render](#discovery-phase-render) at the end of this page; an INVALID
file (unparseable, non-object, unknown value) → the formal render, announced in
the header — never a silent switch.

## Output contract (quiet default — structured lines, no prose, no logs)

| Line | Format | When |
|---|---|---|
| header | `af status @ <branch> <short-sha> · last <age>: <subject>` — age of HEAD's commit as one coarse unit (`Nm` under an hour, `Nh` under two days, else `Nd`), subject on one line and cut to 60 characters as 59 + `…`; the header is `af status @ (no git)` (never `unknown`) when HEAD is unborn or git fails. Suffixed ` — phase: INVALID af.json` when `product/af.json` is INVALID (the matching `phase` finding also shows under `checks`), or with the graduating suffix pinned [below](#graduating-phase-render) | always |
| blocked | `blocked (N):` then one `  F-NNN: <question>` per feature — the question collapsed to one line, control characters stripped (the dashboard is injected into the agent's context by the SessionStart hook; repo text must not be able to imitate its structure) | any `blocked:` set — always first, directly after the header (after the `hardened` line in the graduating phase) |
| building | `building (N): F-NNN, ...` | any |
| awaiting-merge | `awaiting-merge (N): F-NNN (#PR), ...` | any |
| plans | `planned: F-NNN, ... · plan-approved: F-NNN, ...` (an empty half is omitted) | any |
| worktrees | `worktrees (N): <fragment> · <fragment> · <fragment> · +M more: af status -v` — N = features elsewhere; fragments `F-NNN <status> @ <worktree path>` (worktree-backed, first) then `F-NNN <status> @ branch <name>` (bare), each group newest-first, capped at three, a scan note last; every fragment passes the one-line sanitizer | see [the local-branch scan](#worktrees-and-removable-the-local-branch-scan) |
| removable | `removable (N): <path> — git worktree remove <path> · ...` — linked worktrees whose branch is already merged into main, newest-first by the branch's commit date; the command is quoted, never run | any — never the main checkout, the current checkout, or a prunable record |
| counts | `backlog N · in-progress N · shipped N · retired N` | always |
| queue | see queue grammar below | always |
| backlog health | `backlog: N dead (F-XXX, ...), M malformed — groom needed` (a zero count is omitted) | only when `## Queue` holds a dead reference or a malformed line — stale never triggers it |
| checks | `checks: ok`, or `checks: N finding(s)` + first 3 findings indented | always |
| hooks | `hooks: wired` or `hooks: not wired` | always |
| prs | `prs: unavailable` | only when gh degrades |
| unparseable | `unparseable (N):` then one `  <path>: <error>` per file | any parse errors |

Every repository- or gh-derived fragment on these lines and under `--verbose` —
feature id, status, area, `blocked:` question, queue title, PR number and branch,
finding message, path — passes through the one-line sanitizer, so a frontmatter
`id:` carrying a newline cannot start a dashboard line of its own. The header's branch
name is the one fragment that does not: git refuses control characters and whitespace
in ref names, so there is nothing to strip.

## Derived position precedence (pinned total order, nothing stored)

**awaiting-human > awaiting-merge > building > plan-approved > planned > counts-only**

- `blocked:` set → **awaiting-human** (surfaced first, question on one line, any status)
- `shipped` / `retired` → by-status counts only (never awaiting-merge)
- open PR attributed to the feature → **awaiting-merge** (with the PR number).
  Attribution is decided once per PR, before precedence, among features that are
  neither shipped nor retired: every such feature whose own file the PR touches is
  attributed — so a PR carrying a `[Discovered]` follow-up into another feature's
  file renders that feature awaiting-merge too, the honest consequence of status
  changes riding inside the PR; with no own-file hit, the sole such feature whose
  `owns` globs hit any changed file; a PR hitting only globs shared by several such
  features attributes to none of them. gh's first PR wins per feature. A blocked
  feature keeps its PR (awaiting-human wins the render) and the PR is never
  re-attributed to another feature
- `in-progress` → **building**
- `backlog` with `product/plans/<id>-plan.md` → **plan-approved** only when the
  plan's `## Review` section contains a `verdict:` token — the token's VALUE is
  ignored (a dispositioned `revise` panel record counts as approval; the convention
  is that revise findings are dispositioned into the same Review) — a "(panel pending)"
  placeholder is NOT approval; otherwise **planned**
- `backlog` without a plan file → counts only

## Worktrees and removable: the local-branch scan

Work on any local ref other than HEAD is invisible to a file-derived dashboard
(the F-020 incident: a cleared session on main read `in-progress 0, queue empty`
while the feature lived in another worktree). One git scan per render feeds
`worktrees:`, `removable:` and `--where`; nothing is stored and nothing is deleted.

- **Base branch**: `main`, else `master`, as local refs. Neither present → no
  `worktrees:` or `removable:` line at all, and `--where` answers
  `location unknown (no main or master branch)`. Honest limit: there is no config
  key for another default branch; revisited when an adopter hits it.
- **Refs read**: local branches only (`refs/heads/`), never remote-only refs. The
  unmerged set is `--no-merged=<base>`; the current checkout's own branch is skipped
  (its features are the dashboard), merged branches are skipped for `worktrees:` and
  are exactly what `removable:` lists.
- **Worktrees**: `git worktree list --porcelain`. A `detached` or `prunable` record
  (directory gone) is never listed anywhere; a `locked` one is listed as usual —
  another session's lock on a merged branch is still the human's to judge. The main
  checkout (first porcelain record) is never `removable`, nor is the current one.
- **Features at a ref**: per unmerged branch, `git diff --name-only <base>...<branch>
  -- product/features/`, each file read at the ref through the one frontmatter parser.
  A file whose blob is gone at the ref (the branch deleted it) is skipped — it is not
  there to render or locate. A file whose frontmatter does not parse never renders — the
  rest of the branch and the scan continue (R4's posture extended to refs: a corrupt file
  on someone else's branch never degrades this checkout's dashboard). Only `backlog` and
  `in-progress` features render on `worktrees:`; `--where` locates any status, by
  parsed id or by file name (`F-NNN.md`, `F-NNN-*.md`), so a corrupt or misnamed file
  is still found — the same rule on the current checkout and on a branch. Any other
  failure reading a file (a timeout, a corrupt object) fails the scan instead of being skipped.
  The plan reads the `next:` line's row 6 needs (below) are part of the same scan.
- **Time bound**: the 3 s budget (the same bound gh has) is checked between branches,
  and each git call has its own 10 s subprocess timeout, so one slow branch can run
  past the budget. A cut says so —
  `worktrees (N): … · scan cut after N of M branches (3s)`, never a silent truncation.
  Any git failure inside the scan renders `local branch scan failed` the same way.
  "Nothing elsewhere" (no line) and "could not say" (a note) are never collapsed.

## --where F-NNN (the locator)

`af status --where F-NNN` prints exactly one line; the exit code is the answer, so
the route text `/af:done`, `/af:build` and `/af:plan` will carry on "feature not on
this branch" branches on it (their evolutions; no command calls `--where` yet). This grammar is a **stable interface** — restated here from the
feature's R7, never re-worded:

| Line | Exit | Meaning |
|---|---|---|
| `F-NNN @ here [<branch>]` | 0 | a file with that id or file name is on the current checkout (checked first); `<branch>` is `HEAD unknown` when the branch name cannot be read — the file decides the match, so it stays located |
| `F-NNN @ <worktree path> [<branch>]` | 0 | on an unmerged local branch checked out in that worktree |
| `F-NNN @ branch <name>` | 0 | on an unmerged local branch with no worktree |
| `F-NNN: not on this checkout or any unmerged local branch` | 1 | complete scan, no file with that id or file name anywhere |
| `F-NNN: location unknown (<reason>)` | 1 | the scan failed, was cut, found no main/master branch, or raised — the reason is one line |
| `<arg>: not a feature id (F-NNN or NFR-NNN)` | 1 | the raw argument is not exactly `F-NNN` or `NFR-NNN` (an empty value and one carrying a control character included); `<arg>` is printed sanitized |

Exit 1 always means *not located*; exit 0 always means located with a parseable
line. Exit 1 is the only non-zero exit `af status` itself returns; argparse usage
errors (`--where` with no value, an unknown flag) exit 2 before it runs. The
degraded marker and its exit 0 never apply to the locator, so a failure can never
read as "located".
`--verbose` is ignored under `--where`.

## Queue grammar and BACKLOG health

Queue parsing is owned by `af_lib/backlog.py` (F-010) — the ONE parser shared
with `af backlog`; status only renders, it carries no grammar of its own. The
queue top is the first entry under `## Queue` in `product/BACKLOG.md` matching
`N. F-NNN — title` (em dash) whose feature is still `backlog` on disk (stale
and dead entries skipped). Four distinct outputs — drift is visible, never silent:

- `queue top: F-NNN — title · ideas N` — a live entry found; the Ideas count appended
  when `## Ideas` is non-empty (`N = 0` omits the fragment)
- `queue: empty · unqueued F-NNN, F-NNN, F-NNN +N · ideas N → /af:groom` — section
  exists, no live well-formed entry, and there is something to groom: `unqueued` =
  every `backlog`-status feature, sorted, three ids then ` +N`; `ideas` = the `## Ideas`
  entry count; an empty part is omitted. No live entry means no Queue entry names a
  backlog feature (by `classify`'s definition a stale entry names a feature that has
  left backlog and a dead entry names no feature at all), so every backlog feature is
  unqueued — nothing parked can hide behind a stale or dead entry
- `queue: empty (all stale, malformed, or none)` — section exists, no live
  well-formed entry (an entry not matching the grammar counts as malformed), no
  backlog feature and no idea
- `queue: no ## Queue section in BACKLOG.md` — section (or file) missing

Health line (fail-soft): when the parse finds dead references (a Queue entry
naming a feature id that does not exist) or malformed lines (a non-blank,
non-entry line inside `## Queue`), exactly ONE extra line renders after the
queue line — `backlog: N dead (F-XXX, ...), M malformed — groom needed`, with
a zero count omitted. Stale entries never trigger it (stale is designed-normal;
`af backlog sweep` exists for it), and a healthy backlog renders no health line at
all. The dashboard only reports; the blocking
exit codes live in `af backlog` itself.

## Checks

`checks:` runs the fast deterministic set in-process (see [checks](checks.md)) —
never requirement tests (that is `af check --all`'s job; the dashboard stays <2s
plus the bounded 3 s local-branch scan above).

## Wiring probe (existence-level; reports, never blocks)

Wired (F-007) = `git config core.hooksPath` is `.githooks` AND `hooks/hooks.json`
parses as JSON **if present** (the framework repo carries it; adopting repos get
their Claude hooks inside the installed plugin, so absence is their correct
state — a present-but-corrupt file still trips) AND `.claude/settings.json`
**enables the plugin**: the specific `enabledPlugins["af@agentic-af"]` entry is
`true` (an explicit `false`, a different plugin, or a pre-F-007 `hooks` block do
not count). Any failing leg renders the bare `hooks: not wired`.

Honest limits (stated, not hidden): the probe proves **registration intent**,
never that the plugin loader actually ran — and since the F-007 move this is a
knowingly weaker claim than the old settings `hooks` block (which armed on bare
folder trust): one `/plugin install` confirmation stands between intent and
firing on a fresh clone. Actual firing is proven only by a session start that
injects the dashboard (that check gated F-007's own acceptance).

## PRs (gh, optional-degrade)

`gh pr list --json number,headRefName,files --limit 20` with a 3-second
subprocess timeout is the formal render's ONLY gh touchpoint (`_gh_prs`; the
discovery render's `CI` line is the second and last one, sharing the timeout).
Missing gh, nonzero exit, or timeout → `prs: unavailable`, and the dashboard is
complete minus the PR-derived positions. An entry that is not an object with an
integer `number` is not a PR: it attributes nothing and never lists under
`--verbose`. Caveat: gh caps `files` at 100 per PR, so a mega-PR's
changes beyond the first 100 files can miss awaiting-merge attribution.

## Degraded marker (fail-soft is dashboard-only; gates stay fail-closed)

Any internal error renders exactly one line — `status: degraded — <error>`, the
error text sanitized like every other fragment, even when the status module
itself fails to import — and still exits 0: the dashboard must never brick a session. `af status` exits 0
even with findings or unparseable files in the output (`--where` is one
exception: its exit code is its answer, above; `--hook` is the other: its render
failures degrade inside the payload, and anything escaping it exits 1 — hooks.md). CI is the machine
consumer of the marker: the `wall` job runs `./bin/af status` and fails if the
marker appears, so a permanent regression can't hide behind exit 0. `af check`
keeps its fail-closed exit-1 behavior — fail-soft never leaks into gates.

## --verbose / -v (the only escalation)

Adds: one `  F-NNN <status> <position> owns C/T/D` line per feature (`-` =
counts-only, C/T/D = owns glob counts), the full finding list, the full PR
list (`  #N <headRefName>`), and one `  <fragment> — <age>` line per feature
elsewhere under the capped `worktrees:` line. Nothing else ever prints more.

Area grouping (F-010 R5): when at least one feature carries `area:`, the
`features (N):` section groups via the shared `group_by_area` — one
`  <area> (N):` header per area (sorted, `(no area)` last) with the
per-feature lines indented beneath it. With zero areas the section stays one flat
per-feature list with no area headers.

## Graduating phase render

When `product/af.json` carries `"phase": "graduating"` (F-024) the repo is formal
with a debt to pay, so the render is the formal one above with exactly three
insertions, and it never renders the discovery dashboard (no groups, no `Graduate
when ready` line). Everything else of the formal render stays: `blocked`, building,
awaiting-merge, plans, worktrees, removable, counts, queue, backlog health,
checks, hooks, prs, unparseable and `--verbose` — a hardening feature's `blocked:`
stays visible.

| Line | Format | When |
|---|---|---|
| header | the formal header suffixed ` — GRADUATING phase` — the INVALID suffix's slot; the two are exclusive, INVALID is never graduating | always, first |
| hardened | `hardened N of M · open K: F-001 (backlog), F-004 (in-progress), F-003 (shipped, unwatched)` — M = parsed feature files whose basename is not the starter `F-001-adopt-af.md` (`af_lib.init.STARTER`; a retired non-starter feature counts in M and never in open); N = those `shipped` with non-empty `owns.tests`; the list is every feature not `shipped` or `retired` as `F-NNN (<status>)` in file-path order — so the starter appears as `F-001 (backlog)` until the harvest retires it — followed by every shipped feature with empty `owns.tests` as `F-NNN (shipped, unwatched)`, sorted; K = the list's length; with nothing open the line is exactly `hardened N of M · open 0`. Every fragment passes the one-line sanitizer. The list is NOT capped: the features budget (≤25) bounds it, so every ID is on the line. With an unparseable feature file the line is exactly `hardened — unparseable feature file(s), see unparseable below` — no counts, no list — and the formal `unparseable (N):` block names each file as always; no degraded marker, because the predicate never raises | always, second — before `blocked`, so the finish debt is the first thing read |
| finish | `finish: ./bin/af init --graduate` | always, last — after `unparseable` and every `--verbose` block |

The `hardened` line reads `af_lib.init.finish_debt`, the predicate the finish
refuses with ([adoption](adoption.md), "Finishing").

## Discovery phase render

When `product/af.json` carries `"phase": "discovery"` (F-020) no feature exists, so
the formal contract has nothing to count. `build_status` returns a grouped render
instead — same fail-soft handler, same exit 0, same zero-state rule (nothing is
written). Groups are separated by one blank line; a group with nothing to show
vanishes entirely, header included, so the common quiet state is header, `Recent
work`, the `Trail`/`CI`/`Test`/`Hooks`/`Checks` block, and the graduate line.

| Group | Format | When |
|---|---|---|
| header | `af status @ <branch> <short-sha> · last <age>: <subject> — DISCOVERY phase` (the formal header's ` · last …` fragment, same rules), then `  no specs, no owns gates · walls: tests-pass CI + the trace check` | always |
| `Recent work` | up to three proto-plans, newest first by filename date then name, `  <date>  <slug>` | any proto-plan |
| `WIP` | `  <date>  <slug>` padded to a column, then `(uncommitted)`, for every proto-plan untracked or modified per `git status --porcelain -- product/plans` — a task commits plan + tests + code together, so an uncommitted plan is a task started and not landed | any |
| `Open for you (N)` | N = open items, then `  <slug>: <line>` for every non-blank line under a proto-plan's `## Open` heading (to the next `## ` or EOF) — lines starting `~~` (struck) or `- [x]` (checked) are answered and skipped, and everything inside a fenced ``` block is skipped, so a STOP's one-line failure summary renders as one item, not its tail — and last the one explainer `  (answer: strike, check, or remove the line in the commit that resolves it)`. This is the discovery-phase `blocked:`; the explainer is the mechanic's only in-session reminder, one line, rendered only when N > 0 | any |
| `Untested` | `  <slug>: <line>` for every line under a proto-plan's `## Untested` heading, across all proto-plans in `Recent work` order — the ledger of what a task left untested and why (F-020 R10). Same parser and same strike-to-answer mechanic as `Open for you` (struck, checked and fenced lines skipped); a plan with no `## Untested` heading, or an empty one, contributes nothing | any |
| `Trail` | `Trail   proto-plans N · decisions N · ideas N · open N · untested N` — proto-plan count, `product/decisions/LOG.md` lines matching `- YYYY-MM-DD `, `## Ideas` entries via the shared `af_lib/backlog.py` parser, and the row counts of `Open for you` and `Untested` (`0` is rendered) | always |
| `CI` | the session-start pull check on the one wall, render-only (never an exit code, never a build-route input). Precedence: `CI      test command marker missing — see docs/adoption.md` (the `# af-test-command` anchor is gone from ci.yml); `CI      test command unset → ./bin/af init --discovery --test CMD` (the placeholder still stands); `CI      unknown (no commits yet)` on an unborn HEAD; otherwise `gh run list --branch <branch> --limit 1` (3 s timeout) → `CI      last run on <branch>: <conclusion or status> (HEAD\|behind: not HEAD) → <url>` — `behind` means the run's head is not the local HEAD, so a green run over unpushed commits never reads as current; an empty list → `CI      no runs for <branch> (workflow runs on main pushes/PRs)`; gh degrading is one returncode switch, three renders: `CI      unknown (gh not installed)`, `CI      unknown (gh exit N — run gh auth status)`, `CI      unknown (gh timed out)` | always |
| `Test` | `Test    <command>` — the test command CI runs, resolved by `af_lib.init.discovery_test_command` from the marker line in ci.yml (the one grammar; nothing re-parses ci.yml by eye), or `Test    unset → ./bin/af init --discovery --test CMD`, or `Test    marker missing — see docs/adoption.md` | always |
| `Hooks` | the session-start pull check on the trace hook — `core.hooksPath` is local git config, so a clone, a second machine or a worktree has the file and no wiring. `Hooks   trace hook armed` when `.githooks/pre-commit` is byte-identical to the hook `af init --discovery` writes, is executable, AND `git config --local core.hooksPath` is `.githooks`; `Hooks   trace hook NOT armed: .githooks/pre-commit is not af's (docs/adoption.md)` when the file exists with other bytes (a rerun would refuse, so the row does not send you there); otherwise `Hooks   trace hook NOT armed → ./bin/af init --discovery` (missing, not executable, or hooksPath not `.githooks` — the rerun rewires; a foreign hooksPath makes the rerun refuse with its own message) | always |
| `Checks` | `Checks  ok`, or `Checks  N finding(s)` + first 3 findings indented — the same phase-aware fast set as `checks:` under a different label (in discovery any feature file is a finding, see [checks](checks.md)) | always |
| graduate | `Graduate when ready: ./bin/af init --graduate` | always, last |

Never rendered in discovery: the status-counts line, `queue:`, `prs:`, the formal
`hooks:` wiring probe (the `Hooks` row above checks the discovery trace hook instead),
blocked/building/awaiting-merge — no `gh pr list` call is made, and `--verbose` adds
nothing. A proto-plan is exactly a file matching
`product/plans/YYYY-MM-DD-proto-<slug>.md` (slug = filename minus date, `-proto-`,
`.md`; the one glob is `af_lib.checks.PROTO_GLOB`, shared with the trace check);
nothing else in `product/plans/` counts for `Recent work`, `WIP`, `Open for you` or
`Untested`.

Every repo- or gh-derived fragment in this render — slug, `Open` and `Untested` line, `Test` command,
CI conclusion and url, finding message — passes through the same one-line sanitizer
as the formal render's `blocked:` questions: collapsed to one line, control
characters stripped, because the SessionStart hook injects the dashboard as agent
context and file content must not be able to imitate its structure.

The formal render is byte-identical whether or not `product/af.json` exists, as long
as it carries no `phase` key (a `mode`-only file changes nothing).

## The `next:` line (the SessionStart brief's second line)

`status.next_line(state)` (F-006 R7) names ONE exact paste-able command over the same
`derive(root)` state the dashboard renders from; it reads nothing itself. Its reader is
the SessionStart brief ([below](#the-sessionstart-brief-af-status---hook)), which
prefixes `next: ` and appends the push hint below. Nothing in the plain `af status`
output changes.

Formal phase — first matching row wins; within a row the lowest id wins, ids compared as
strings (`F-NNN` in order, `NFR-` after `F-`):

| # | State | `next:` text (exact) |
|---|---|---|
| 1 | a feature with `blocked:` set (position awaiting-human) | `F-NNN blocked: <text>` — the text collapsed to one line, uncapped |
| 2 | position awaiting-merge | `merge PR #N (F-NNN)` |
| 3 | status `in-progress` (position building) | `/af:build F-NNN · /af:done F-NNN when built` |
| 4 | position plan-approved | `/af:build F-NNN` |
| 5 | position planned | `/af:plan F-NNN` |
| 6 | a feature elsewhere — the first [local-branch scan](#worktrees-and-removable-the-local-branch-scan) record, in the `worktrees:` order (worktree-backed first, each group newest-first), that is `in-progress`, or `backlog` with a plan at the ref (`git show refs/heads/<branch>:product/plans/<id>-plan.md`, approval judged by the same `## Review` `verdict:` rule as here, read inside the scan — under its 3 s budget, and a read failing other than a gone blob fails the scan with its `local branch scan failed` note; only an id passing the guard below is ever read), and that passes the guard below; a failing record is skipped and the next one tried | worktree-backed: `/add-dir <path> · then <cmd>`; bare branch: `git worktree add .claude/worktrees/<name> <branch>` |
| 7 | a live queue top | `/af:plan F-NNN` |
| 8 | no live queue entry, `## Ideas` non-empty | `/af:groom   (N ideas waiting)` (three spaces), plus ` · /af:spec F-NNN` when an Ideas entry names an evolution |
| 9 | otherwise | `queue empty` |

`<cmd>` is row 3's text for an `in-progress` record, row 4's or row 5's for a backlog
record by its plan at the ref; `<name>` is the record's feature file name minus `.md`,
lowercased — the worktree rule's own name, so the route commands find the checkout. A
backlog record with no plan at the ref is in none of these states and is skipped (the
`worktrees:` line still lists it). Row 8's `/af:spec` target is the first Ideas entry, in
file order, that contains a whole-token id matching `^(F|NFR)-\d{3}$` naming a feature
present on this checkout AND, case-insensitively, the whole word `evolution` or
`follow-up` (`F-20` and `evolutionary` do not match).

Guard (security): every id the line composes — local (rows 1–5, 7, 8) or at a ref
(row 6) — must fully match `^(F|NFR)-\d{3}$` with ASCII digits only, or that feature is skipped for `next:`
(the dashboard's own lines still show it, sanitized); for row 6 the branch and `<name>`
must fully match `^[A-Za-z0-9][A-Za-z0-9._/-]*$` and the worktree path
`^/?[A-Za-z0-9][A-Za-z0-9._/-]*$` — no leading `-`, no whitespace, no shell
metacharacter (git ref names allow `;`, `$`, backticks and quotes; a feature file name
in a PR is not limited by git at all).

Discovery phase: the newest uncommitted proto-plan (the `WIP` group's first entry) →
`/af:build "<task>"   (resume)` (three spaces), the task being the first non-blank line
under its `## Task` heading (struck, checked and fenced lines skipped, as for `Open for
you`), else its slug, collapsed to one line with every `"` turned into
`'` so the command stays one quoted argument; no uncommitted proto-plan → the literal
`/af:build "<task>"`.

Push hint (F-006 R10), appended after the command in both phases:
` · git push to run CI on <short sha>`, from git alone (never gh, never `unknown`):

1. no git facts (git fails, HEAD unborn) or a detached HEAD → no hint;
2. the branch's upstream (`@{u}`), else its counterpart (the first
   `refs/remotes/*/<branch>`), is the ref compared against;
3. with a ref, the hint iff HEAD is ahead of it (`rev-list --count <ref>..HEAD` > 0) —
   behind-only is no hint;
4. with no ref, the hint iff the repository has a remote.

The hint says CI has not seen HEAD; the discovery `CI` row says what it last saw.

Honest limits: `blocked:` and an open PR are not read at a ref (the scan record carries
id, status, branch and path), so a feature blocked on another branch renders its status's
command; a branch named neither `<name>` nor `worktree-<name>` is listed by `worktrees:`,
but the worktree the row-6 command creates is not the one the route derives; the guard
is a named limit, not a sanitiser — a record failing it is skipped, never rewritten; and
an evolution of a `shipped` feature living elsewhere (status `shipped`, a plan at the
ref) never fires row 6, because R7's states do not include it — a cleared session on
main falls through to the queue top. `/add-dir` is the command the human pastes into the
running session (the plugin cannot run it and never writes
`permissions.additionalDirectories`); the launch form `claude --add-dir <path>` does the
same for a new session and is documented here, never rendered.

## The SessionStart brief (`af status --hook`)

`status.brief(state, version, behind)` (F-006 R6) renders three lines for the human over
the same `derive(root)` state as the dashboard; it reads nothing itself. `af status --hook
<plugin-root>` prints it as the SessionStart hook's `systemMessage`, beside the dashboard
as `additionalContext` — one run, both fields (the JSON, the plugin version and the
`checker behind` flag: [hooks.md](hooks.md)).

| Phase | Line | Exact format |
|---|---|---|
| formal | 1 | `af <version> · <branch> <sha> · in-progress <N> · shipped <N> · queue <F-NNN\|empty>` |
| formal | 2 | `next: <next: text><push hint>` |
| formal | 3 | `help: /af:spec · /af:plan F-NNN · /af:build F-NNN · /af:done F-NNN · ./bin/af status` |
| discovery | 1 | `af <version> · DISCOVERY · proto-plans <N> · open <N> · CI <verdict>` |
| discovery | 2 | `next: <next: text><push hint>` |
| discovery | 3 | `graduate when ready: ./bin/af init --graduate → /af:spec --harvest → /af:done --harvest` |

- `af <version>`: the loaded plugin's `plugin.json` version; with none, the line starts
  `af · …`. Line 1 ends with ` · checker behind plugin → af init --upgrade` when the
  vendored checker differs from the plugin's (hooks.md says when).
- `<branch> <sha>`: HEAD's branch and short sha, the one fragment `(no git)` without a
  commit; the counts are features by `status:`, the in-progress one over well-formed ids
  only; `queue` is the live queue top's id, or
  `empty` when there is none or its id is not a well-formed `F-NNN`/`NFR-NNN`.
- `proto-plans` counts every proto-plan, `open` the `Open for you` lines (the Trail's
  numbers); `<verdict>` is the CI row's word: the last run's conclusion, else its status
  (`success`, `failure`, `in_progress`, …) with ` (behind)` appended when that run is not
  HEAD's; `no runs`; `unknown` when gh is missing, fails, times out or HEAD is unborn;
  `no test command` when the CI test command is unset or its marker is missing.
- `<next: text>` and `<push hint>` are the [`next:` line](#the-next-line-the-sessionstart-briefs-second-line)
  and its push hint, unchanged.
- in-progress, blocked and the discovery counts are `status.progress`, `status.blocked`
  and `status.discovery_state`, the helpers the status bar shares (F-005 R11): the brief's
  `in-progress`, the dashboard's `blocked (N):` rows, the `Open for you` ledger and the
  bar's `af:` segment cannot drift apart.

Every repository-derived fragment (branch, sha, version, ids, the CI verdict, and every
fragment inside the `next:` text) is collapsed to one line with control characters
stripped, each on its own — the literals are never passed through it, so the three
spaces in `/af:groom   (` survive. The only newlines in the message are the two between
the lines.
