---
description: Autonomous loop over the Queue — /af:auto N runs spec-check → plan → build → verify → PR per feature, each in a fresh subagent on its own branch, and never merges; the human merges every PR
---

Route: `N` is optional, defaults to `1`, and must be a positive integer when
given — the budget of SEQUENTIAL attempts this run makes (an attempt that
stops early still consumes one of the N; N counts iterations, not
successes). Honest label: no `Rn` covers the default specifically — this is
best-effort until first real use, the same label `/af:build`'s no-arg mode
carries. `--parallel` after `N` selects the parallel mode below.

Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

Preconditions (state-based, before the loop starts):

1. `gh --version` succeeds AND `gh auth status` succeeds — PR creation is
   load-bearing here. Missing or unauthenticated `gh` → STOP immediately,
   name the fix (`gh auth login`), never silently skip the PR step.
2. `git status --porcelain` empty — a dirty tree makes every later
   attribution a lie.
3. `./bin/af check --all --strict` green ONCE before the loop starts — never
   start an autonomous run on a broken wall.

Loop, for `i` in `1..N` (stop the moment any step below says STOP; the run
report always names how many features shipped-and-PR'd and why it stopped
if early). Steps 2–7 are the per-feature attempt; parallel mode runs them
inside a subagent:

1. `id = ./bin/af backlog next` — empty queue or a dead entry at/above the
   answer → STOP, relay the backend's message verbatim, done. An `id` read
   → then the worktree rule above with `<name>` from `<id>`'s file.
2. Read `product/features/<id>-*.md` frontmatter. `blocked` is not null →
   skip, surfaced: print `id` and the `blocked` text verbatim to the run
   report, skip, surfaced, STOP THE RUN (never reorder past it to reach a
   later Queue entry — queue order is `/af:groom`'s to change, never
   auto's to route around).
3. Spec-check: `requirements` is a non-empty list. Empty → this is a spec
   problem, not a build problem: skip, surfaced ("`id` has no requirements
   yet — needs `/af:spec`, not `/af:build`"), STOP THE RUN.
4. `/af:plan <id>` — the `planning` skill, unmodified: draft, save, spawn
   critic + advocate. If the loop escalates (`outcome: escalated` — a
   reject/no still standing at the round cap, an unaudited blocker or
   contest in the cap round, a no-progress stop, or a panel that could not
   report), the planning skill ITSELF sets `blocked:` (its own contract);
   for THIS run: skip, surfaced, STOP THE RUN.
5. `/af:build <id>` — the `implementing` skill, unmodified, with THREE
   additions that are /af:auto's own responsibility layered on top, never
   an edit to the skill itself:
   - The moment /af:auto's own git-state poll (a plain `git log`/`git
     status` check run BETWEEN implementer-spawn steps — never a callback
     injected into the invoked skill) shows the feature's branch carrying
     its first content commit (the backlog→in-progress flip), /af:auto
     runs `git push -u origin <branch>` then
     `gh pr create --draft --title "<id>: <title>" --body "Opened by
     /af:auto — do not merge before the shipped flip; see the PR's own
     commits for the acceptance review."` — the PR is the target every
     later comment in this run lands on.
   - **Autonomous commit approval** (see subsection below): every time the
     skill's own text would have the interactive session propose the
     commit to the human, /af:auto instead spawns the `auto-reviewer`
     subagent over that pending diff. `reject` → do not commit; treat
     exactly like any other build failure below.
     Model: `models.auto-reviewer` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
   - **Lens review** — the `implementing` skill's per-unit specialist pass
     is inherited unmodified; with no human present, a `reject` still
     standing after its one fix iteration is treated exactly like an
     `auto-reviewer` rejection — `gh pr comment` with the findings
     verbatim, skip, surfaced, STOP THE RUN (fail-closed: the human
     decision point has no human).
   If /af:build stops early (max-3 fix iterations exhausted, an unrun
   ACTIVATION CHECKPOINT entry in the feature's own plan, or an
   `auto-reviewer` rejection): `gh pr comment` with the verbatim
   failure/entry/rejection reason, skip, surfaced, STOP THE RUN — the
   branch and draft PR stay as evidence, the feature stays `in-progress`
   (never `blocked:` — a build failure is a human's-to-fix problem, not a
   spec ambiguity).
6. `/af:done <id>` — the `completing` skill, unmodified. `manual: true`
   requirements are always unconfirmed with no human present, which makes
   `verdict: mismatch` the guaranteed (and correct) outcome for any feature
   carrying one — nothing new is added to detect this. The shipped-flip
   commit ALSO goes through autonomous commit approval (the `auto-reviewer`
   subagent, same as step 5) before /af:auto makes it — a `reject` here is
   treated the same as `mismatch`. `mismatch` (for this, an `auto-reviewer`
   rejection, or any other reason) → `gh pr comment` with the
   per-requirement notes / rejection reason verbatim, skip, surfaced,
   STOP THE RUN (draft PR stays open as evidence).
7. Shipped flip committed → `/af:done`'s push-and-PR step (commands/done.md
   step 7) has pushed, found this attempt's draft PR by its head commit and
   filled it under `## Evidence` with the evidence block, the draft body
   kept — /af:auto adds nothing to the body (R6); then `gh pr ready <PR>`
   (undraft) and `gh pr comment` a one-line summary ("`/af:auto` shipped
   `<id>`; human review + merge next"). This attempt counts as a success; continue the
   loop — `af backlog next` now returns a different id since `<id>` left
   `backlog`.

Attempt end: ExitWorktree with `keep` (the next attempt's EnterWorktree
refuses while one is active); a STOP THE RUN leaves the worktree as evidence
beside the branch and draft PR.

### Parallel mode — `/af:auto N --parallel`

The same preconditions, plus `wip_limit` read from `product/af.json` (absent
→ the gate's `DEFAULT_WIP`, 2 today). The feature is the unit of
parallelism: one branch, one PR, one owns set. The session keeps up to
`wip_limit` attempts live at once and never runs a skill itself:

1. Admission: the session reads `## Queue` of `product/BACKLOG.md` once
   (read-only, the backend's order) and walks it in order, skipping entries
   this run already attempted; `af backlog next` is unchanged. An entry is
   admitted only when its id matches the backend's grammar `(F|NFR)-\d{3}`
   and a `product/features/<id>-*.md` file exists — checked before the id
   reaches any command line; anything else is skipped and surfaced
   (`queue entry refused: <line>`). A candidate
   starts only when its `owns` do not overlap any OCCUPIED set — the owns of
   every attempt this run started whose PR is not yet merged, live or ended
   (`gh pr view <PR> --json state`; R7's "waits until the earlier PR
   merges"). Overlap is decided by one `python3 -c` line over the vendored
   matcher, never a shell-interpolated glob:
   `python3 -c 'import sys; from af_lib import checks, spec; by = {f.id: f for f in spec.load_features(".")[0]}; a, b = (checks._owns_globs(by[i]) for i in sys.argv[1:3]); hit = any(checks.glob_hits(x, y) or checks.glob_hits(y, x) or x == y for _, x in a for _, y in b); sys.exit(3 if hit else 0)' <id A> <id B>`
   — exit 3 = overlap (a glob of one matching an entry of the other, or an
   equal entry, so a file neither has created yet still collides), exit 0 =
   disjoint, any other exit (a traceback exits 1) = STOP the run naming the
   output — a crash is never read as a verdict; an `owns` entry outside
   `[A-Za-z0-9_./*-]` is refused: skip, surfaced (`owns entry refused:
   <entry>`). A waiting candidate does not block later disjoint entries and
   keeps its queue position; it is re-checked when a live attempt ends or a
   PR of this run merges. The report names each wait as `waiting: capacity`
   or `waiting: overlaps <id> (PR #n unmerged)`. `blocked:` and spec-check
   refusals apply as in the sequential loop (skip, surfaced). A candidate
   whose branch `worktree-<name>` or worktree already exists is skipped and
   surfaced as `prior attempt evidence present` — never reused, never
   removed.
2. Worktree: the session applies the worktree rule above for `<name>` (its
   `git worktree add` branch; `<name>` is the feature file's basename,
   `[a-z0-9-]` by the rule) — never `isolation: worktree` (the platform's
   own naming is unpinned; the rule's names keep `af status`'s `removable:`
   listing and the branch grammar true).
3. Attempt: spawn ONE fresh per-feature subagent through the platform's
   agent tool, in the background, whose prompt names `<id>`, that
   worktree's absolute path and the per-feature attempt (steps 2–7 above)
   by reference; its first act is EnterWorktree with that path, its second
   a check that the Agent and Skill tools are present — otherwise it STOPs
   the attempt with reason `nesting unavailable`; it runs the per-feature
   attempt through the Skill tool, every spawn it makes (panels,
   implementers, the auto-reviewer, the verifier) in the foreground and
   naming that worktree's absolute path in its prompt; the autonomous
   commit approval and the unconfirmed-manual rule apply inside it as the
   per-feature attempt already says (it has no AskUserQuestion; its
   permission prompts surface in the main session for the human); it ends
   with ExitWorktree `keep` and a report that names its PR or its STOP
   reason — an attempt that ends with neither is reported as STOP `silent
   end`.
4. Run end: `N` counts attempts started; the run ends when no attempt is
   live and either `N` is reached or no candidate can start (every
   remaining entry attempted or waiting). After any attempt STOPs, no new
   attempt starts and live attempts finish (the sequential loop's
   stop-for-a-human property kept). The report lists every attempt:
   shipped-and-PR'd (PR #n), stopped (why), and every entry left waiting
   (on whom); a `.lock` error from two worktrees touching the shared `.git`
   at once is retried once, then a STOP with that reason.
5. Merging stays the human's, in any order: each PR's head tree carries
   only its own in-progress flip, so the gate's `wip_limit` count holds per
   PR; two attempts that both append `product/decisions/LOG.md` conflict at
   the second merge — the report says so, and the human resolves at merge
   (never a rebase by the run). The run needs no allow rule beyond the
   sequential loop's; a merge subcommand of `gh pr`, an auto-merge flag and
   an admin-override flag are never allowed.

Without `--parallel`, and always in CI mode (one runner, one session), the
loop above is sequential; interactive `/af:build` stays serial.

### Autonomous commit approval

VISION's own rule: interactive sessions get human approval on every commit;
autonomous runs get an adversarial critic reviewing every diff before
commit instead. /af:auto IS that autonomous-run case, and every skill it
invokes (`implementing`, `completing`) is written assuming an interactive
human sits at the approval point — under /af:auto there is none. Neither
skill is edited (unmodified-invocation is a protected design property);
instead, /af:auto's OWN instructions intercept every "propose the commit to
the human" moment and answer it with a fresh `auto-reviewer` subagent
instead of a human, never a silent auto-approve.

Which entity executes the commit-proposal step: the `implementing` skill's
own contract already answers this — the implementer never commits — so the
commit is proposed and made by the ORCHESTRATING SESSION running
`/af:build` itself, one level up from the implementer subagent. Since
/af:auto invokes `/af:build` INLINE (same continuous session, never a
separately spawned session), that orchestrating session IS the /af:auto
session, with /af:auto's own instructions already loaded. `completing`'s
shipped-flip commit follows the identical shape — proposed by the
orchestrating `/af:done` session, likewise /af:auto's own.

`agents/auto-reviewer.md`: fresh context, tools `Read, Grep, Glob, Bash`
(it reads the diff itself via `git diff`/`git show`, never a diff pasted
into its prompt and trusted uninspected). Spawn inputs: the feature file,
`docs/ANTIPATTERNS.md`, and which pending change to review (a work-unit's
diff, or the acceptance-review + shipped flip). It hunts for correctness
bugs, ANTIPATTERNS violations, scope creep beyond the feature file's own
requirements, and secrets/credentials — never re-runs `af check` (that
already ran; this is the content-truth pass a mechanical check can't do).
Output: numbered findings (if any), its `scope changes:` line, then exactly
one line, `verdict: approve | reject`.

The plan-file commit (`plan(F-NNN): ...`) needs NO additional
`auto-reviewer` pass at either the step-5 or the step-6 commit point — it
is already adversarially reviewed by the critic + advocate panel that just
ran; only CODE/test/doc content commits and the acceptance-review +
shipped-flip commit go through `auto-reviewer`.

**Fail-closed default**: /af:auto treats ANYTHING other than a literal
`verdict: approve` line — a crash, a timeout, truncated or malformed
output, or a missing verdict line entirely — as `reject`, and so is a
report without its `scope changes:` line (F-013 R5: a review that skipped
the check is a non-review). This is stated
here explicitly, not left to be inferred: `auto-reviewer` is now the sole
substitute for human commit-approval on autonomous runs, so an unhandled
"anything else" path here would be the exact fail-open failure
ANTIPATTERNS #2 documents — an enforcement error path defaulting to allow
instead of deny.

Honest limit: this is enforcement at the ROUTER-text tier only — it stops
/af:auto's OWN instructions from proposing an unreviewed commit; it cannot
stop a session that decided, independent of these instructions, to commit
some other way. The structural backstop is a repo setting outside this
feature's `owns` (e.g. branch protection requiring review before merge on
`main`, enforced regardless of how a branch got its commits) — never a
runtime hook, which would blow the 2-hook budget.

**Never merges**: no command anywhere in this router, in
`.github/workflows/auto.yml`, or in `agents/auto-reviewer.md` merges a pull
request — no merge subcommand of `gh pr`, no auto-merge flag, no
admin-override flag. Literal absence is the enforcement, checked directly
across all three files.

Hard lines:
- /af:auto never merges a PR — the human merges every PR by hand; shipped
  ≠ accepted, the same rule `/af:done` already states.
- STOP THE RUN, never skip-to-next-queue-entry, on any early stop — queue
  reordering is `/af:groom`'s alone.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- Every commit `/af:auto` makes passes through `auto-reviewer` first,
  except the plan-file commit (already panel-reviewed).
