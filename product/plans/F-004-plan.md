# Plan: F-004 — Status dashboard, evolution R6–R12 (worktree-aware, `--where`, groom hints)

Feature: `product/features/F-004-status-dashboard.md` (R1–R12; `lenses: [testing, simplicity]`).
R1–R5 shipped 2026-08-23 under the plan this file held before (git `b854902`); the
mechanics that plan pinned are now `docs/status.md`'s contract, which stays the
authority — this plan covers only the evolution and changes R1–R5 nowhere except
where a new fragment lands in a golden test. Founding context: the F-004 Notes entries
of 2026-09-26 (`[Discovered]` lines), the BACKLOG Ideas lines of 2026-09-13/14
(F-004 evolution, DX extras, route text) and the human's 2026-09-26 groom lines on
branch `groom-next-line-ideas` (next: line clauses, worktree-per-session rule), which
say "ships with the F-006/F-004 evolutions".

## Goal

`af status` stops being blind to work that lives on any local ref other than the
current HEAD, and stops hiding parked work behind `queue: empty`. Three truths land,
all derived from git and repository files on the one existing `af status` run,
nothing stored: **where features live** (a `worktrees:` line, a `removable:` line
for merged-branch worktrees, and `af status --where F-NNN` as the locator the
done/build/plan route text will call), **what is parked** (the empty-queue line names
unqueued backlog IDs and the Ideas count), and **what happened last** (HEAD's age and
subject in the header, the discovery render's open-item count and explainer). One
defect is fixed on the way: a PR is attributed to the active feature whose own file it
touches, decided before position precedence, so a shared docs glob can no longer hand
a blocked feature's PR to its neighbour. `af_lib/status.py` owns every render;
`af_lib/cli.py` owns one flag; `docs/status.md` owns the contract; F-004's own
`test:` nodes own the proof. The feature stays `shipped` throughout; the verifier
rewrites its Acceptance review at the build head.

## Scope

Covered: R6 (worktrees line), R7 (`--where`), R8 (empty-queue hint), R9 (header
`last` fragment), R10 (Open-for-you count + explainer), R11 (PR attribution), R12
(removable worktrees). R1–R5 re-verified unchanged; the code-quality follow-up (two
review-citing docstrings in status.py) rides as a no-requirement change.

NOT in scope — and where each lives instead:

- The human-visible mini-dashboard and its `next:` line via the SessionStart hook's
  `systemMessage` — the F-006 evolution (BACKLOG Ideas). It composes from what this PR
  builds; the promotion of any private helper to a public name is that plan's one-line
  change, not this one's guess at its needs.
- "Feature not on this branch" route text in `commands/done.md`, `build.md`, `plan.md`
  — F-011/F-012/F-009 evolutions (BACKLOG Ideas); they shell out to `af status --where`,
  whose output grammar and exit codes (Design §4) this plan declares a **stable
  interface**: shared infrastructure those features depend on, never a coupling to
  this feature's internals.
- The worktree-per-session rule in every committing route — route text of those
  features (groom line 2026-09-26); this plan builds only the `removable:` line it asks for.
- `additionalContext` truncation marker in `hooks/session_start.sh` — F-006. No
  platform limit is documented today; when the marker lands it makes any cut visible,
  which is the right answer to "did the agent see the whole dashboard" (Design §13).
- A groom sweep that queues unqueued backlog features — F-010; the dashboard names them,
  groom judges them.
- The statusLine script — F-005 idea.
- Remote-only branches and detached worktrees — excluded by R6's text.
- A default branch other than `main`/`master` — no worktrees/removable line;
  `--where` reports `location unknown (no main or master branch)` (§4); documented as
  an honest limit.
- Any state file, any BACKLOG.md edit — never.

## Design

### 1. One scanner: `_refs(root)` (private, status.py)

The single git-derived source for R6, R7 and R12. Returns `(records, note)` where
`note` is `None` on a complete scan or a one-line reason otherwise; **`records` empty
with `note` None means "nothing elsewhere", `note` set means "could not say"** — the
two are never collapsed (C2, A3). Pinned mechanics:

- **Base branch**: the first of `main`, `master` that `git rev-parse --verify -q
  refs/heads/<name>` resolves. Neither → `([], "no main or master branch")`. No
  config key: a repo whose default branch is named otherwise is the tactical
  tradeoff, named in `docs/status.md` "Honest limits", revisited when an adopter hits it.
  Build-time resolution of a contradiction between this bullet and §2 (simplicity,
  batch 1): the no-base note is "not applicable", not "could not say", so the render
  skips it (a trunk-default adopter would otherwise carry a permanent `worktrees (0):`
  line it cannot act on without renaming its branch) while `--where` still reports it
  as its `location unknown` reason. One constant, one comparison; the cheaper shape
  (render every note, delete the constant) costs that permanent line.
- **Worktrees**: `git worktree list --porcelain`, parsed into `(path, branch)` records
  from `worktree <path>` / `branch refs/heads/<name>` pairs; a record carrying
  `detached`, `prunable` (directory gone — C13) or no `branch` line is skipped;
  `locked` is ignored (another session's locked worktree on a merged branch is still
  the human's to judge). The **main checkout** is the first record; the **current**
  checkout is the record whose path equals `git rev-parse --show-toplevel` run from
  `root`, compared as recorded — the build deleted the resolve-both-sides guard on
  observed evidence that both sides report the physical path (F-004 Notes, 2026-09-26).
- **Branches**: `git for-each-ref refs/heads/ --sort=-committerdate
  --format=%(refname:short)%09%(committerdate:unix)` once for all local branches, and
  once more with `--no-merged=<base>` for the unmerged set; merged = all − unmerged −
  base. Both lists are already newest-first (1-second resolution; ties break on
  refname, which is why the tests fix commit dates — Tests).
- **Features at a ref**: per unmerged branch other than the current one,
  `git diff --name-only <base>...<branch> -- product/features/`; per path,
  `git show <branch>:<path>` → `spec.parse_frontmatter` (the one parser) → `(id,
  status)` when both are strings. A path whose blob is gone (show fails), whose
  frontmatter parses with an error, or whose parse raises is **skipped, the rest of
  the branch and scan continue** (testing-3: a corrupt file on someone else's branch
  never degrades this checkout's dashboard — R4's posture extended to refs). One
  `git show` per touched feature file is kept over `git cat-file --batch` (≈8 LOC of
  batch parsing to save a handful of processes per branch — not worth it while
  branches touch one or two feature files).
- **Time bound (C4)**: the scan checks `time.monotonic()` after each branch against
  `SCAN_BUDGET = GH_TIMEOUT` (3 s, the bound gh already earned for the same risk).
  On expiry it stops and returns the records so far with
  `note = "scan cut after N of M branches (3s)"` — never a silent truncation, never a
  hang the SessionStart hook's own timeout would kill into no dashboard at all.
  Documented in `docs/status.md` with the number.
- **Record**: `(id, status, branch, worktree_path | None, committerdate, file_name)` — the file name is the R7 file-name locator's key (build-time sixth field); ordering =
  worktree-backed records first, then bare branches, each group newest-first.
- **Fail direction**: any `_git` failure inside the scanner → `(records so far,
  "local branch scan failed")`. R6/R12 render from `records`; the `note` is rendered
  as pinned in §2 and §4. The dashboard never crashes on git; the fail-soft handler in
  `cmd_status` stays the last net for the render path.

### 2. R6 — `worktrees (N):` line

Rendered in `build_status` immediately after the `planned/plan-approved` line and
before the counts line, when at least one record has status `backlog` or
`in-progress` **or** the scanner returned a `note`:

```
worktrees (2): F-020 in-progress @ /Users/t/code/agentic-af-f-020 · F-024 backlog @ branch f-024-x · +1 more: af status -v
worktrees (0): scan cut after 12 of 80 branches (3s)
```

- Fragment grammar: `F-NNN <status> @ <worktree path>` for a worktree-backed record,
  `F-NNN <status> @ branch <name>` for a bare branch; every id, status, path and
  branch name passes through `_line` (ids at a ref are whatever a branch author wrote).
- Cap: three fragments, then ` · +N more: af status -v` (N = records − 3). A `note`,
  when present, is the last fragment: ` · <note>`.
- `--verbose` keeps the capped line (the quiet surface is never rewritten; R5) and
  adds one indented line per record, all of them:
  `  F-020 in-progress @ /Users/t/code/agentic-af-f-020 — 3d` (age via `_age`).
- Excluded by construction: the current branch (its features are the dashboard),
  merged branches, remote-only refs (only `refs/heads/` is read), detached and
  prunable worktrees, shipped/retired features at the ref.

### 3. R12 — `removable (N):` line

Immediately after the R6 line (or where it would be), only when a linked worktree
sits on a branch in the merged set:

```
removable (1): /Users/t/code/agentic-af-f-020 — git worktree remove /Users/t/code/agentic-af-f-020
```

Newest-first by the branch's committerdate; several joined with ` · `. Never the main
checkout (first porcelain record), never the current one (recorded path compared as recorded),
never the base branch, never a prunable record. Nothing is executed or deleted — the
line quotes the command the human runs.

### 4. R7 — `af status --where F-NNN` (stable interface)

- `cli.py`: `st.add_argument("--where", metavar="F-NNN")`; `cmd_status` under
  `--where` calls `status.where(Path.cwd(), args.where)` in its **own** try: the
  located/not-located line is printed with its code, and an exception prints
  `F-NNN: location unknown (<error, one line>)` with exit 1 — the degraded marker +
  exit 0 never applies to the locator (C2, testing-8: exit 0 must mean located).
  `--verbose` and the repo phase are ignored under `--where`.
- `status.where(root, fid) -> (line, code)`, grammar (exact strings; the spec's R7
  quotes the same literals — one authority, C1/A1/testing-1/simplicity-4):
  1. `fid` not matching `^(F|NFR)-\d{3}$` → `<fid>: not a feature id (F-NNN or NFR-NNN)`,
     exit 1 (A2: input validation stays; exit 1 = not located).
  2. `spec.load_features(root)` holds `fid` → `F-NNN @ here [<branch>]`, exit 0
     (`<branch>` = `rev-parse --abbrev-ref HEAD`, through `_line`).
  3. Else the first scanner record with that id (any status): worktree-backed →
     `F-NNN @ <path> [<branch>]`; bare → `F-NNN @ branch <name>`; exit 0.
  4. Else, scanner `note` set → `F-NNN: location unknown (<note>)`, exit 1.
  5. Else `F-NNN: not on this checkout or any unmerged local branch`, exit 1.
- Exit 1 means **not located** (four distinct lines say why); exit 0 means located
  with a parseable line. These are the only non-zero exits `af status` has;
  `docs/status.md` states the grammar as the interface the F-009/F-011/F-012 route
  evolutions may depend on. The CI `wall` consumer is untouched (bare `af status`).

### 5. R9 — header `last` fragment

`_head_line` gains, after `<branch> <sha>`, ` · last <age>: <subject>` from
`git log -1 --format=%ct%x09%s`: age via `_age`, subject through `_line`, cut to 60
characters as 59 + `…` when longer than 60 (60 stays intact). Any failure (unborn
HEAD, no git) → no fragment; the existing `(no git)` header stays as is. The discovery
render and the INVALID-af.json suffix append after the fragment unchanged, so
`endswith(" — DISCOVERY phase")` still holds. Blocked lines still follow the header
directly (R2's pinned order).

`_age(ts, now=None) -> str`: `d = max(0, now − ts)`; `< 3600` → `Nm`; `< 172800` →
`Nh`; else `Nd`. Pure, wall clock only through the default; R6 verbose and R9 share it.

### 6. R8 — empty-queue hint

`_queue_line(doc, kinds, features)`: when the Queue section exists and no entry is
`live`, build parts: `unqueued <ids>` where ids = sorted backlog-status feature ids not
named by any Queue entry, the first three joined by `, ` then ` +N` for the rest;
`ideas <len(doc.ideas)>` when non-zero. Parts present →
`queue: empty · <parts joined ' · '> → /af:groom`; none → today's
`queue: empty (all stale, malformed, or none)` byte-identical. `queue top:` and the
missing-section line are untouched. IDs pass through `_line`.

Why "not named by any Queue entry" cannot hide a parked feature (C8): by
`backlog.classify`'s definition a `stale` entry names a feature that has left
`backlog` and a `dead` entry names no feature at all, so the only Queue entry that can
name a backlog feature is a `live` one — and a live entry means the queue is not
empty. The exclusion matters only for a dead entry that happens to spell a backlog id
that does not exist; stated in `docs/status.md` beside the queue grammar.

### 7. R10 — Open for you count + explainer

`_discovery_status`: the group heading becomes `Open for you (N)`; the group's last
line is `  (answer: strike, check, or remove the line in the commit that resolves it)`.
Items keep their position directly under the heading, so F-020's existing assertions
change only in the heading label. N = 0 → the group vanishes as today. The explainer
is a reminder line and is weighed as one (simplicity-5, A5): it costs one context
line only when N > 0, and the thing it compensates for — a fresh session never
reading `docs/status.md` — cannot be deleted more cheaply. If the strike-to-answer
mechanic is still skipped 3+ times after this ships, the answer is a structural
check, never a longer or second explainer.

### 8. R11 — PR attribution before precedence

`_pr_number` (first-hit loop) is deleted, replaced by `_attribute(features, prs) ->
dict[id, pr number]` computed once in `build_status`. Attribution considers only
**active** features — neither `shipped` nor `retired`, which never render
awaiting-merge (C3, testing-6e; the spec's R11 carries the same clause):

- per PR, `files` = its path set; `own` = active features whose own file
  (`checks._rel`) is in `files` — each is attributed (C9: a PR carrying a
  `[Discovered]` follow-up into another active feature's file renders that feature
  awaiting-merge too — pinned by test and named in `docs/status.md`'s precedence row
  as the honest consequence of "state changes ride inside the PR").
- no `own` → active features whose owns globs hit any file; exactly one → attributed;
  several → none.
- first PR in gh's list wins per feature (`setdefault`).
- `_position(f, pr)` takes the looked-up number instead of the PR list; its
  precedence order is unchanged, so a blocked feature renders awaiting-human while
  its PR stays attributed to it and to nobody else.

### 9. Code-quality ride-along

The `_health_line` and `_hooks_line` docstrings drop their review IDs (`F-010 C4`,
`F-007 R6`, `C6`) and keep the why, per CODE_QUALITY "comments say why, never which
review". `_pr_number`'s deletion removes the third history-shaped comment.

### 10. Design it twice

- **A (chosen)**: scanner + renders inside `status.py`; `--where` as a flag on the
  existing subcommand. Interface: `build_status(root, verbose)` unchanged plus
  `where(root, fid) -> (line, code)`.
- **B**: `af_lib/where.py` + an `af where` subcommand. Interface identical to A's
  `where`, but +1 file, +1 subcommand, and the scanner's truth (what lives at which
  ref) would be split between the dashboard and a second module. Rejected: more
  parts, split truth.
- **C**: parse `git worktree list` only, no bare branches (≈15 LOC cheaper). Rejected:
  the F-020 incident's sibling case — a feature branch checked out nowhere after its
  worktree was removed — is exactly what bare-branch listing catches, and R6 names it.

### 11. Architecture self-report

- Coupling: `status.py` gains one import (`time`, for the scan budget); `cli.py`
  gains one flag and four lines. One-line jobs: `status.py` renders the derived
  dashboard from repository files and git and never writes; `cli.py` routes arguments
  and owns exit codes.
- Feature over layer: the worktree idea touches status.py, cli.py, test_status.py,
  docs/status.md — the four files of this one feature; R10 additionally relabels
  three assertions in F-020's `tests/test_discovery.py` (co-change is keyed on code,
  so no F-020 docs demand; A9 — if the ownership gate fires anyway, the answer is a
  `[Discovered]` line and the gate's documented route, never forking F-020's
  assertions into this file).
- Deep module: `where(root, fid)` — the caller knows an id and gets a line and an exit
  code; nothing about git, worktrees or frontmatter leaks.
- Isolate the volatile: git stays behind `_git`, gh behind `_gh_prs`; no new vendor.
- Deletion drill for R6–R12 as a whole (simplicity-2): six files today —
  `af_lib/status.py`, `af_lib/cli.py`, `tests/test_status.py`,
  `tests/test_discovery.py` (three labels), `docs/status.md`, and the future F-006
  `next:` line; nine once `commands/plan.md`, `build.md`, `done.md` shell out to
  `--where`. Above the lens's five by design: `--where` is declared shared
  infrastructure (Scope), so the load-bearing is chosen, not accreted.
- Tactical vs strategic: the `main`/`master` base guess (§1) is the named tradeoff.
- General vs special: `_age` serves R6 verbose and R9; the "+N" caps of R6 and R8
  have different shapes (fragments vs ids) and stay inline in their callers.

### Lens self-report

- **testing**: `must:` lines whose planned test covers only the happy path: 0 —
  every node in `## Tests` names its error paths and boundaries, including the scan
  failure, the scan cut, a corrupt file at a ref, a hostile id, fixed commit dates,
  and the 60/61 subject boundary. The one remaining boundary with no test: a branch
  name or blob that fails UTF-8 decoding inside the scanner (lands in the
  `"local branch scan failed"` note by construction; not asserted, because git
  refuses to create such a ref portably).
- **simplicity**: new moving parts: 2 (the `--where` flag, and the `-v` alias of
  `--verbose` added at build time because R6's pinned literal `af status -v` named a
  flag that did not exist — F-004 Notes 2026-09-26); files 0, subagents 0,
  hooks 0, checks 0, config keys 0, frontmatter fields 0, budgets 0 (the CI gate
  (`MAX_LOC` in af_lib/checks.py, 3300 since the 2026-09-26 LOG line) is the only LOC
  number; the plan-local stop trigger was deleted — simplicity-1). Deletes/replaces: `_pr_number` and its first-hit loop (replaced by
  `_attribute`); the `(all stale, malformed, or none)` tail whenever parts exist;
  three review-citing comments. Cheaper alternative considered and refused: §10 C.

### 12. Budget

Honest re-estimate after review (C5, A4):

| item | est. LOC |
|---|---|
| `_refs` scanner incl. porcelain parse, two for-each-ref, per-branch diff + show + parse, skip rules, time bound, note | +42 |
| R6 render + verbose block + note fragment | +10 |
| R12 render | +5 |
| `where` (five outcomes) + cli flag with its own try | +20 |
| `_age` + header fragment | +9 |
| R8 parts | +7 |
| R10 | +2 |
| `_attribute` − `_pr_number` | +2 |
| **net** | **≈ +97 against the CI gate (`MAX_LOC` in af_lib/checks.py, 3300 since the 2026-09-26 LOG line)** |

The one enforced number is the CI gate (`MAX_LOC` in af_lib/checks.py, 3300 since the
2026-09-26 LOG line). Should the build head exceed
it, the choice is made now, not under pressure: **first** named deferral by spec
evolution is R6's `--verbose` per-record block (+8; the capped line already carries
the count and the `-v` pointer), **second** R12; R6 bare-branch listing, R7, R8 and
R11 are never the cut; a governed raise (`MAX_LOC` + CLAUDE.md line + ci.yml + LOG
entry) is legitimate and preferable to cutting an incident fix. Post-F-006 arithmetic
is stated for the human's decision, not planned over: F-006's evolution is estimated
at +25 (shell + one promoted helper), landing ≈ 2995 — the pair leaves no post-v1.0
reserve, so a governed raise is likely due at F-006 plan time regardless of how this
PR lands. That decision is the human's; this plan does not pre-authorize it.

### 13. Injection surface

The SessionStart hook injects the whole dashboard; no platform limit is documented
(F-006 Ideas line). Worst-case quiet render growth from this plan: header +≈80
chars, `worktrees` line ≤ 3 × ≈90 + note ≈ 320, `removable` ≈ 150 per worktree, queue
hint ≈ 60 — under 1 KB on top of today's ≈ 600-byte render. Not asserted by a length
test (C6, rejected half): a number nobody enforces upstream would be a budget of our
own invention; the F-006 truncation marker is the mechanism that makes any cut
visible, and until it lands the absence of a marker is honest (nothing truncates).

## Tests

All in `tests/test_status.py` (F-004's `owns.tests`) unless stated; fixtures are
tmp_path git repos built by the existing `repo()` helper plus one new helper
`ref_with_feature(root, name, fid, status, date, worktree=None)` that branches off
`main`, commits a feature file with `GIT_COMMITTER_DATE`/`GIT_AUTHOR_DATE` set to the
given fixed epoch (testing-2: every newest-first assertion rests on a date the
fixture controls), and optionally `git worktree add`s it under tmp_path. Wall-clock
ages in render assertions are matched by `\d+[mhd]`; exact ages are asserted only on
`_age` with a fixed `now`; the golden test monkeypatches `_age` to `0m` and keeps
byte-equality (C12). gh is stubbed by the existing `no_gh(monkeypatch, prs)`. Symbols
this plan leans on were verified present at plan time (`checks._rel`,
`checks.glob_hits`, `backlog.Doc.ideas`, `spec.parse_frontmatter`,
`spec.load_features`, `no_gh`, `run_af`, `repo`, `feat`); the implementer's first
step re-greps each (C14) — a miss is a plan amendment, never an invention.

- **R6 `test_worktree_line`** — fixture refs with fixed dates: (a) worktree branch
  carrying F-110 in-progress (oldest date); (b) bare branch F-111 backlog (newest);
  (c) bare branch F-112 shipped; (d) branch merged into main carrying F-113 backlog;
  (e) detached worktree at main; (f) the current checkout on a branch carrying F-114
  in-progress; (g),(h) two more bare backlog branches with dates between (a) and (b);
  (i) bare branch whose feature file has broken frontmatter (F-115) plus a second,
  valid feature file F-117 backlog on the same branch; (j) bare branch whose id is
  `F-116\x1b[31m` (testing-4). Asserts: exact quiet line = worktree record first
  despite age, then bare records newest-first, exactly three fragments and
  ` · +N more: af status -v` with the right N; F-112, F-113, F-114, F-115 and the
  detached worktree absent; F-117 present (a corrupt sibling never drops the branch);
  the hostile id renders as one clean line with the escape stripped; `--verbose` adds
  one ` — \d+[mhd]` line per listed record below the capped line and the quiet lines
  survive as a subset; a repo `git init -b trunk` renders no `worktrees` line; `_git`
  monkeypatched to raise on `worktree` renders
  `worktrees (0): local branch scan failed` and no Traceback; `SCAN_BUDGET`
  monkeypatched to 0 renders `worktrees (0): scan cut after 0 of M branches (0s)`
  with M asserted. RED against: dropping `--no-merged` (lists F-113); dropping the
  current-branch exclusion (lists F-114); inverting the status filter (lists F-112);
  cap off-by-one (four fragments); worktree-first ordering dropped (F-111 first);
  letting the parse error propagate (dashboard degrades); dropping `_line` on the id.
  Cannot assert: a human reading the path.
- **R7 `test_where_flag`** — its own fixture: the main checkout on `main` holding
  F-100 (shipped) and NFR-001 (backlog), a worktree branch `wt-a` carrying F-110, a
  bare branch `b` carrying F-111. Library-level `status.where` asserts all
  `(line, code)` tuples exactly (testing-5): `F-100 @ here [main]` 0;
  `NFR-001 @ here [main]` 0 (testing-6c); `F-110 @ <path> [wt-a]` 0;
  `F-111 @ branch b` 0; `F-999: not on this checkout or any unmerged local branch` 1;
  `F-4: not a feature id (F-NNN or NFR-NNN)` 1; with `_git` monkeypatched to raise:
  `F-999: location unknown (local branch scan failed)` 1; on a `git init -b trunk`
  repo: `F-999: location unknown (no main or master branch)` 1. Exactly one real CLI
  spawn: `run_af(main_checkout, "status", "--where", "F-999")` asserting exact stdout
  and exit 1; and one spawn with `spec.load_features` monkeypatched to raise is not
  possible across processes, so the exception path is asserted library-side through
  `cli.cmd_status` with a stub `args` (exit 1, line starts `F-999: location unknown (`).
  RED against: step order swapped (a feature on disk AND on a branch reports the
  branch); exit 0 on miss; the scan failure collapsing into the not-found line.
  Cannot assert: route text consuming it (F-011/F-012 evolutions).
- **R8 `test_queue_empty_hint`** — Queue holding one stale entry and one dead entry
  whose id spells an existing backlog feature's id is impossible (dead = no such id),
  so the dead entry names `F-777`; four unqueued backlog features and two Ideas →
  `queue: empty · unqueued F-102, F-103, F-104 +1 · ideas 2 → /af:groom`; ideas only;
  unqueued only; neither → the old line byte-identical; a live entry present with
  ideas → `queue top:` unchanged; no Queue section → unchanged. RED against:
  zero-omission inverted; cap off-by-one; the dead entry's id leaking into `unqueued`.
- **R9 `test_last_line`** — `_age` table: 59 → `0m`, 3599 → `59m`, 3600 → `1h`,
  172799 → `47h`, 172800 → `2d`, negative → `0m`; header regex
  `^af status @ main [0-9a-f]{7,} · last \d+[mhd]: init$`; subjects of 60 (intact), 61
  (59 + `…`) and 70 characters (testing-6a); a subject with `\x1b` renders stripped;
  `git init` without a commit renders `af status @ (no git)` with no `last`; discovery
  header still ends with ` — DISCOVERY phase`. `test_quiet_output` keeps full golden
  byte-equality with `_age` monkeypatched to `0m`; `test_blocked_first` unchanged
  (blocked at index 1). RED against: fragment placed on its own line (blocked index
  shifts); truncation at 60 instead of >60.
- **R10 `test_open_for_you_count_and_explainer`** — inline fixture via `repo()`
  (C10: no import from `tests.test_discovery`): `product/af.json` with
  `"phase": "discovery"`, two proto-plan files `product/plans/2026-09-20-proto-a.md`
  and `…-proto-b.md` each with a `## Open` section (one question each), committed.
  Zero open (both sections emptied) → no heading, no explainer; two open →
  `Open for you (2)`, items directly beneath, explainer as the group's last line
  before the blank. F-020's three `lines.index("Open for you")` assertions in
  `tests/test_discovery.py` become `"Open for you (N)"` with their N. RED against: N
  counts plans instead of items; explainer rendered first.
- **R11 `test_pr_attribution_shared_globs`** — features: F-120 in-progress blocked
  owns `docs/shared.md`; F-121 in-progress owns `docs/shared.md`, `src/b.py`; F-122
  in-progress owns `src/c.py`; F-123 shipped owns `docs/shared.md`; F-124 in-progress
  owns `docs/only.md`. PRs in gh order: #1 [F-120's file, docs/shared.md] → F-120
  awaiting-human, F-121 NOT awaiting-merge; #2 [docs/shared.md] → nobody
  awaiting-merge; #3 [src/c.py] → F-122 (#3); #4 [F-121's file, F-122's file] → F-121
  (#4), F-122 keeps #3 (C9: two active own-file hits both attribute); #5
  [docs/only.md, docs/shared.md] → F-124 (#5) because F-123 shipped does not compete;
  #6 [F-123's own file, docs/only.md] → F-124 (#5 still, first PR wins) and F-123
  renders nothing (testing-6e: a shipped feature's own file never blocks glob
  attribution). RED against: restoring the first-hit loop (#2 attributes F-120 or
  F-121); dropping own-file precedence (#1 attributes F-121 by glob); counting shipped
  competitors (#5 → none); letting a shipped own-file hit win (#6 → none).
  `test_derived_positions`' existing PR>building and shipped-never-merges cases stay
  green.
- **R12 `test_removable_worktrees`** — two worktrees on merged branches with fixed
  dates → `removable (2): <newer path> — git worktree remove <newer path> · <older …>`;
  a worktree on an unmerged branch absent; a **locked** merged worktree listed
  (testing-6d); `build_status(root=<a merged worktree>)` (it is now current) → that
  path absent; a worktree **added through a symlink alias** → listed, and absent when
  it is current, under its physical path (C7); the main checkout never listed; a prunable record (directory removed
  after `worktree add`) absent (C13). RED against: dropping the current/main
  exclusion; comparing any path other than the recorded one; listing unmerged or prunable.
- **Tripwires kept**: `test_fail_soft_corrupt_frontmatter` (degraded marker, exit 0)
  unchanged; the real-repo run in the PR body is the dogfood evidence (this repo has a
  merged-branch worktree today).

Cannot assert anywhere: that a human acts on `removable:`; that route text uses
`--where`; the F-006 mini-dashboard consumer.

## Commits

1. `spec(F-004): evolve — …` (bbd20b6, landed) and
   `spec(F-004): reword R7/R8/R9/R11, add R12 after plan-time collisions and panel` —
   feature file only (R7's five literals and the exit-1 contract; R11's active-only
   clause; the eighth `[Discovered]` line naming the panel findings that moved them).
2. `plan(F-004): dashboard evolution R6–R12 — panel-reviewed` — this file.
3. `feat(F-004): worktree-aware dashboard, --where locator, removable worktrees, header last (R6, R7, R9, R12)`
   — `af_lib/status.py`, `af_lib/cli.py`, `tests/test_status.py`, `docs/status.md` (4 files).
4. `feat(F-004): empty-queue hint, Open-for-you count, PR attribution before precedence (R8, R10, R11)`
   — `af_lib/status.py`, `tests/test_status.py`, `tests/test_discovery.py`,
   `docs/status.md` (4 files); the docstring cleanup rides here.
   Named window (A8): every commit passes the pre-commit `af check --fast --changed`;
   `af check --all` is green only from commit 4 on, because a shipped feature's new
   `test:` nodes exist only once built — the head is already red for that reason since
   the spec commit, and the wall runs at the PR head. A shipped feature's evolution
   cannot avoid this window; splitting the build in two keeps each diff reviewable.
5. `/af:done F-004`: `af check --all --strict` stop-on-red → the verifier rewrites the
   Acceptance review for R1–R12 with `reviewed-sha` = the build head →
   `chore(F-004): acceptance review (verifier: match @ <sha>)` — no flip (already
   shipped), so the gate's freshness check is not triggered; the verifier applies the
   same freshness reading anyway. One LOG.md decision line rides in this commit:
   evolving a shipped feature through the full loop (plan + verifier) rather than the
   fix(F-003) PR #27 manual route, because seven requirements were added; the
   `main`/`master` base tradeoff; and the 3 s scan budget. Then the PR.
6. **Dogfood evidence in the PR body, before merge (C6)**: `./bin/af status` run from
   this repo's main checkout showing the new header fragment and, given the real
   worktrees, a `worktrees:` or `removable:` line; `./bin/af status --where F-004`
   from the main checkout (`here`) and from a checkout where the file is absent. No
   post-merge write to the feature file: the dashboard is F-006's already-activated
   injection surface, so this is evidence that the new lines render on the real repo,
   not a new mechanism's activation checkpoint.

## Review

**Round 1** — critic: shippable-once-fixed (C1–C14: 6 major, 8 minor, 0 blocker);
advocate: qualified yes (A1–A11, protect set of 8); specialist testing:
shippable-once-fixed (testing-1..8: 3 major, 5 minor); specialist simplicity:
shippable-once-fixed (simplicity-1..5: 1 major, 4 minor). 38 findings, 0 blockers, 0
contested (no accepted fix is forbidden by another finding or the protect set; the
protect set's eight items all survive). Convergence test: every verdict in its
accepting set, no blocker disposed rejected or deferred, no blocker open → **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 / A1 / testing-1 / simplicity-4 | R7 not-found literal differs between spec and plan; two authorities (major) | accepted — spec R7 reworded to quote the plan's five literals (Commits §1); §4 and the R7 test carry them verbatim; docs/status.md restates, never re-words |
| C2 / A3 / testing-8 | `--where` fail-open: exception → degraded exit 0 read as located; git failure → false "not found" (major) | accepted — §1 scanner returns `(records, note)`, never collapsing "could not say" into "nothing"; §4 `where` has its own try, five outcomes, exit 1 = not located; spec R7 reworded; RED tests for scan-failed, no-base and exception paths |
| C3 | R11 competitor rule in plan (active only) is not in spec (major) | accepted — spec R11 reworded with the active-only clause (Commits §1); §8 applies it to own-file hits too (testing-6e) |
| C4 | unbounded subprocess fan-out, no time bound (major) | accepted diagnosis; fix judged — §1 adds a 3 s `SCAN_BUDGET` with an explicit `scan cut after N of M branches` note rendered in R6 and `--where` (never silent); `cat-file --batch` refused as 8 LOC for a handful of processes; documented in docs/status.md |
| C5 / A4 / simplicity-1 | LOC estimate optimistic; plan-local 2960 trigger is a second budget (major / minor) | accepted — §12 re-estimated to +97 (≈2970), the 2960 trigger deleted (one number: the CI gate), the deferral order pre-decided (R6 verbose block, then R12; never bare branches/R7/R8/R11), the post-F-006 arithmetic stated as the human's decision, not pre-authorized |
| C6 | activation asserted post-merge; injection truncation unbudgeted (major) | accepted half — Commits §6 moves the evidence into the PR body before merge and drops the post-merge feature-file write; rejected half (length test) with reason in §13: no documented platform limit, the F-006 marker is the visibility mechanism |
| C7 | current-checkout identity by raw path (minor) | accepted — §1 resolves both sides; symlink case in the R12 test — reversed at build time on observed evidence (F-004 Notes 2026-09-26) |
| C8 | stale/dead entry could hide a parked feature (minor) | rejected with reason — §6: by `classify`'s definition a stale entry never names a backlog feature and a dead entry names none; the RED condition is replaced by a dead-entry case (testing-6b) and the rule is documented beside the queue grammar |
| C9 | every own-file hit → bystander awaiting-merge (minor) | accepted — §8 names the consequence; test case #4 pins two active own-file hits; docs/status.md precedence row notes it |
| C10 | R10 test imports F-020's test module (minor) | accepted — Tests: inline discovery fixture via `repo()`; no cross-test import |
| C11 / testing-7 | R7 `here` case contradicts the R6 fixture; self-report count wrong (minor) | accepted — R7 has its own fixture run from the main checkout on `main`; lens self-report rewritten after testing-2/3/4 |
| C12 | R5 golden weakened to a regex (minor) | accepted — `test_quiet_output` monkeypatches `_age`, keeps byte-equality |
| C13 | prunable worktree records (minor) | accepted — §1 skips `prunable` beside `detached`; R12 test case |
| C14 | build-time dead references (minor) | accepted — Tests preamble: symbols verified at plan time, implementer re-greps first |
| A2 | second exit-1 line (malformed id) vs "only non-zero exit" (—) | accepted — §4: exit 1 = not located with distinct lines; spec R7 says so; validation kept |
| A4 | name the deferral order at the STOP (—) | accepted — §12 (merged with C5) |
| A5 | R10 explainer is instruction text; accept as one bounded line (—) | honored — §7 carries the weighing sentence and the 3-skips guard |
| A6 / A7 / A8 / A10 / A11 | protect: R8 names IDs; R11 replaces not adds; split commits with named window; zero state/parts; option C stays rejected (—) | honored — unchanged; protect set items 1–8 intact |
| A9 | F-020 test file touched inside F-004's PR (—) | honored — §11 names the gate route if ownership fires |
| testing-2 | commit dates uncontrolled → ordering by luck (major) | accepted — Tests: `ref_with_feature(..., date)` sets `GIT_COMMITTER_DATE`/`GIT_AUTHOR_DATE`; every ordering assertion names its dates |
| testing-3 | corrupt frontmatter at a ref degrades the dashboard; "by construction" untrue (major) | accepted — §1 skips the path and continues; R6 fixture (i) with a corrupt and a valid sibling on one branch |
| testing-4 | R6 `_line` claim has no hostile fixture (minor) | accepted — R6 fixture (j) hostile id |
| testing-5 | five CLI spawns for one must (minor) | accepted — R7 tuples via `status.where`, one spawn on the miss, exception path via `cli.cmd_status` |
| testing-6 | five untested boundaries a–e (minor) | accepted — 60/61 subjects (R9), dead Queue entry (R8), `NFR-001` (R7), locked merged worktree (R12), PR #6 with a shipped own-file hit (R11) |
| simplicity-2 | deletion drill understated; `--where` becoming shared infrastructure unsaid (minor) | accepted — §11 drill rewritten (six now / nine later); Scope declares `--where` a stable interface |
| simplicity-3 | option B's rejection cites a filter `where` does not use (minor) | accepted — §10 B keeps only the parts/split-truth reasons |
| simplicity-5 | R10 explainer not named as a compensating line (minor) | accepted — §7 (merged with A5) |

outcome: converged (round 1)
