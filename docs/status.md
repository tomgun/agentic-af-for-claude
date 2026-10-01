---
summary: "af status — the derived fail-soft dashboard: output contract, position precedence, queue grammar + backlog health, area grouping, wiring probe, gh degrade, degraded marker, the discovery-phase render"
---

# af status

`./bin/af status` renders the derived dashboard from the repo root. Zero state:
everything is computed live from feature frontmatter, plan files, git, and
(optionally) open PRs — nothing is written, ever, and there is no STATUS.md or
session log to go stale. Unlike `af check` it is fail-soft: it always exits 0
(degraded marker below). The dashboard reports; it never blocks.

The render is chosen by the repo's phase (`product/af.json`, one reader:
`af_lib.init.read_phase`): no file or no `phase` key → the formal render below;
`"phase": "discovery"` → the [discovery render](#discovery-phase-render) at the end
of this page; an INVALID file (unparseable, non-object, unknown value) → the formal
render, announced in the header — never a silent switch.

## Output contract (quiet default — structured lines, no prose, no logs)

| Line | Format | When |
|---|---|---|
| header | `af status @ <branch> <short-sha>` (`af status @ (no git)` if git fails), suffixed ` — phase: INVALID af.json` when `product/af.json` is INVALID (the matching `phase` finding also shows under `checks`) | always |
| blocked | `blocked (N):` then one `  F-NNN: <question>` per feature — the question collapsed to one line, control characters stripped (the dashboard is injected into the agent's context by the SessionStart hook; repo text must not be able to imitate its structure) | any `blocked:` set — always first |
| building | `building (N): F-NNN, ...` | any |
| awaiting-merge | `awaiting-merge (N): F-NNN (#PR), ...` | any |
| plans | `planned: F-NNN, ... · plan-approved: F-NNN, ...` (an empty half is omitted) | any |
| counts | `backlog N · in-progress N · shipped N · retired N` | always |
| queue | see queue grammar below | always |
| backlog health | `backlog: N dead (F-XXX, ...), M malformed — groom needed` (a zero count is omitted) | only when `## Queue` holds a dead reference or a malformed line — stale never triggers it |
| checks | `checks: ok`, or `checks: N finding(s)` + first 3 findings indented | always |
| hooks | `hooks: wired` or `hooks: not wired`, + ` (F-006 pending)` while an F-006 feature file exists and isn't shipped (absent F-006 — e.g. adopter repos — no suffix) | always |
| prs | `prs: unavailable` | only when gh degrades |
| unparseable | `unparseable (N):` then one `  <path>: <error>` per file | any parse errors |

## Derived position precedence (pinned total order, nothing stored)

**awaiting-human > awaiting-merge > building > plan-approved > planned > counts-only**

- `blocked:` set → **awaiting-human** (surfaced first, question on one line, any status)
- `shipped` / `retired` → by-status counts only (never awaiting-merge)
- open PR whose changed files include the feature's file or hit its `owns` globs
  → **awaiting-merge** (with the PR number)
- `in-progress` → **building**
- `backlog` with `product/plans/<id>-plan.md` → **plan-approved** only when the
  plan's `## Review` section contains a `verdict:` token — the token's VALUE is
  ignored (a dispositioned `revise` panel record counts as approval; the convention
  is that revise findings are dispositioned into the same Review) — a "(panel pending)"
  placeholder is NOT approval; otherwise **planned**
- `backlog` without a plan file → counts only

## Queue grammar and BACKLOG health

Queue parsing is owned by `af_lib/backlog.py` (F-010) — the ONE parser shared
with `af backlog`; status only renders, it carries no grammar of its own. The
queue top is the first entry under `## Queue` in `product/BACKLOG.md` matching
`N. F-NNN — title` (em dash) whose feature is still `backlog` on disk (stale
and dead entries skipped). Three distinct outputs — drift is visible, never silent:

- `queue top: F-NNN — title` — a live entry found
- `queue: empty (all stale, malformed, or none)` — section exists, no live
  well-formed entry (an entry not matching the grammar counts as malformed)
- `queue: no ## Queue section in BACKLOG.md` — section (or file) missing

Health line (fail-soft): when the parse finds dead references (a Queue entry
naming a feature id that does not exist) or malformed lines (a non-blank,
non-entry line inside `## Queue`), exactly ONE extra line renders after the
queue line — `backlog: N dead (F-XXX, ...), M malformed — groom needed`, with
a zero count omitted. Stale entries never trigger it (stale is designed-normal;
`af backlog sweep` exists for it), and a healthy backlog renders no line —
output byte-identical to pre-F-010. The dashboard only reports; the blocking
exit codes live in `af backlog` itself.

## Checks

`checks:` runs the fast deterministic set in-process (see [checks](checks.md)) —
never requirement tests (that is `af check --all`'s job; the dashboard stays <2s).

## Wiring probe (existence-level; reports, never blocks)

Wired (F-007) = `git config core.hooksPath` is `.githooks` AND `hooks/hooks.json`
parses as JSON **if present** (the framework repo carries it; adopting repos get
their Claude hooks inside the installed plugin, so absence is their correct
state — a present-but-corrupt file still trips) AND `.claude/settings.json`
**enables the plugin**: the specific `enabledPlugins["af@agentic-af"]` entry is
`true` (an explicit `false`, a different plugin, or a pre-F-007 `hooks` block do
not count). While F-006 (Claude hooks) is not shipped, an unwired repo shows
`hooks: not wired (F-006 pending)`; afterwards the bare `hooks: not wired`.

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
complete minus the PR-derived positions. Caveat: gh caps `files` at 100 per PR, so a mega-PR's
changes beyond the first 100 files can miss awaiting-merge attribution.

## Degraded marker (fail-soft is dashboard-only; gates stay fail-closed)

Any internal error renders exactly one line — `status: degraded — <error>` —
and still exits 0: the dashboard must never brick a session. `af status` exits 0
even with findings or unparseable files in the output. CI is the machine
consumer of the marker: the `wall` job runs `./bin/af status` and fails if the
marker appears, so a permanent regression can't hide behind exit 0. `af check`
keeps its fail-closed exit-1 behavior — fail-soft never leaks into gates.

## --verbose (the only escalation)

Adds: one `  F-NNN <status> <position> owns C/T/D` line per feature (`-` =
counts-only, C/T/D = owns glob counts), the full finding list, and the full PR
list (`  #N <headRefName>`). Nothing else ever prints more.

Area grouping (F-010 R5): when at least one feature carries `area:`, the
`features (N):` section groups via the shared `group_by_area` — one
`  <area> (N):` header per area (sorted, `(no area)` last) with the
per-feature lines indented beneath it. With zero areas the flat view stays
byte-identical to pre-F-010.

## Discovery phase render

When `product/af.json` carries `"phase": "discovery"` (F-020) no feature exists, so
the formal contract has nothing to count. `build_status` returns a grouped render
instead — same fail-soft handler, same exit 0, same zero-state rule (nothing is
written). Groups are separated by one blank line; a group with nothing to show
vanishes entirely, header included, so the common quiet state is header, `Recent
work`, the `Trail`/`CI`/`Test`/`Hooks`/`Checks` block, and the graduate line.

| Group | Format | When |
|---|---|---|
| header | `af status @ <branch> <short-sha> — DISCOVERY phase`, then `  no specs, no owns gates · walls: tests-pass CI + the trace check` | always |
| `Recent work` | up to three proto-plans, newest first by filename date then name, `  <date>  <slug>` | any proto-plan |
| `WIP` | `  <date>  <slug>` padded to a column, then `(uncommitted)`, for every proto-plan untracked or modified per `git status --porcelain -- product/plans` — a task commits plan + tests + code together, so an uncommitted plan is a task started and not landed | any |
| `Open for you` | `  <slug>: <line>` for every non-blank line under a proto-plan's `## Open` heading (to the next `## ` or EOF) — lines starting `~~` (struck) or `- [x]` (checked) are answered and skipped, and everything inside a fenced ``` block is skipped, so a STOP's one-line failure summary renders as one item, not its tail. This is the discovery-phase `blocked:`; answering = striking, checking, or removing the line in the commit that resolves it | any |
| `Untested` | `  <slug>: <line>` for every line under a proto-plan's `## Untested` heading, across all proto-plans in `Recent work` order — the ledger of what a task left untested and why (R10). Same parser and same strike-to-answer mechanic as `Open for you` (struck, checked and fenced lines skipped); a plan with no `## Untested` heading, or an empty one, contributes nothing | any |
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
