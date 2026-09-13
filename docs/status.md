---
summary: "af status — the derived fail-soft dashboard: output contract, position precedence, queue grammar + backlog health, area grouping, wiring probe, gh degrade, degraded marker"
---

# af status

`./bin/af status` renders the derived dashboard from the repo root. Zero state:
everything is computed live from feature frontmatter, plan files, git, and
(optionally) open PRs — nothing is written, ever, and there is no STATUS.md or
session log to go stale. Unlike `af check` it is fail-soft: it always exits 0
(degraded marker below). The dashboard reports; it never blocks.

## Output contract (quiet default — structured lines, no prose, no logs)

| Line | Format | When |
|---|---|---|
| header | `af status @ <branch> <short-sha>` (`af status @ (no git)` if git fails) | always |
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
subprocess timeout is the ONLY gh touchpoint (`_gh_prs`). Missing gh, nonzero
exit, or timeout → `prs: unavailable`, and the dashboard is complete minus the
PR-derived positions. Caveat: gh caps `files` at 100 per PR, so a mega-PR's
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
