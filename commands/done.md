---
description: Ship a feature — deterministic checks first with stop-on-red, a fresh-context verifier writes the ## Acceptance review the gate consumes, then a guarded shipped flip riding the feature's own PR; `--harvest` ships the tested harvested features of a graduating repo, one review+flip commit each in the graduation PR
---

Route by argument: `F-NNN`/`NFR-NNN` required; unknown ID → stop and ask.
Load the `completing` skill and follow it. Preconditions: the feature's
status is `in-progress` (backlog = not built yet, shipped = already done —
stop and say which), and the working tree is CLEAN (`git status --porcelain`
empty) — a dirty tree makes reviewed-sha a lie.

Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

1. `./bin/af check --all --strict` — the deterministic checks AND the
   feature's requirement tests in one command. ANY finding → relay VERBATIM
   and STOP: no verifier spawn, no flip, no fix loop here — fixing is
   `/af:build`'s job (the bounded verify-fix loop lives there, not here).
1b. Effective lens set non-empty (`./bin/af spec lenses <ID>`) → the
   specialist diff panel (the skill's step 2b): one `specialist` subagent
   (`lens: <slug> (project default|added)`, `target: diff`) per effective
   lens, in parallel, over `BASE...HEAD` (`BASE` = `origin/main` when an
   `origin` remote exists, else `main`), before any human step or verifier
   spawn; a missing verdict counts as `reject`; any `reject` → relay the
   findings VERBATIM and STOP — fix by hand or record the override/deferral
   line (the skill names both), then re-run `/af:done`.
   Model: `models.specialist.<slug>`, then `models.specialist` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
2. Re-verify each `manual: true` requirement with the human NOW and collect
   the outcomes verbatim. No human answer = unconfirmed — never invented,
   never skipped, never auto-confirmed.
3. Record `head=$(git rev-parse HEAD)`, then spawn the `verifier` subagent
   (fresh context) with a prompt naming: the feature file, its plan file (if
   `product/plans/<ID>-plan.md` exists), the feature's `owns` globs, the
   head SHA, and the manual-requirement outcomes verbatim.
   Model: `models.verifier` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
4. Verifier ABORTED → relay its reason verbatim, no flip, re-run from step 1
   with a fresh head. `verdict: mismatch` → relay the per-requirement notes
   verbatim, commit the review as evidence (`chore(F-NNN): acceptance review
   (mismatch)`), the feature STAYS in-progress; stop.
5. `verdict: match` → freshness guard: `git rev-parse HEAD` must still equal
   the recorded head SHA AND `git status --porcelain` must list exactly ONE
   path — the feature file. Anything else = stale review: discard the flip
   and re-run from step 1 (post-review fixes force a re-run).
6. Flip `status: in-progress → shipped`; commit review + flip TOGETHER as
   ONE commit on the feature's own PR branch (`chore(F-NNN): acceptance
   review (verifier: match @ <sha>) + shipped flip`). Then
   `./bin/af check --fast --changed`; relay findings VERBATIM — any finding
   here means the flip is UNSOUND: amend or revert the flip commit and
   re-run from step 1.

Harvest route — `/af:done --harvest` (F-020, the graduation PR): every
harvested `backlog` feature lands `shipped` with its own verifier review,
ONE review+flip commit per feature — the logged exception to
one-feature-one-PR (product/decisions/LOG.md), licensed by the gate's
genuine-adoption check running in the PR's CI; the `completing` skill's
`## Harvest variant` carries the license. Preconditions, all state-based:
(a) the wall is gate-bearing — `.github/workflows/ci.yml` contains
`af check --all --strict --gate` AND no `.github/workflows/ci.yml.new`
exists, else stop: "apply ci.yml.new first — the graduation PR must run the
gate"; (b) `product/baseline.json` exists; (c) `BASE` = `origin/main` when
an `origin` remote exists, else `main`, and the range is a genuine adoption:
`git ls-tree -r --name-only "$(git merge-base BASE HEAD)" -- product/features`
prints nothing (the gate's own adopter test, checked up front so a mid-PR
surprise cannot happen); (d) the working tree is CLEAN (`git status
--porcelain` empty); (e) every feature other than the starter
`F-001-adopt-af.md` is `backlog` or `shipped` — shipped ones are skipped
(re-entry after a partial run), any `in-progress` → stop naming it; (f)
`product/af.json` carries `"phase": "graduating"`, else stop: "not in the
graduating phase — the harvest route needs an opened graduation".

Per `backlog` feature in ID order: (0) a feature whose `owns.tests` is
empty or any of whose `owns.tests` globs matches no file (`git ls-files --
<glob>` prints nothing) is SKIPPED by name — `skipped F-00N: queued for
hardening (owns.tests <empty|names tests/… which does not exist yet>)` —
never a mismatch, never a verifier spawn; continue with the next ID.
(1) `./bin/af check --all --strict`, ANY
finding → relay VERBATIM and STOP (this feature's own `test:` nodes ran at
harvest time; `check_tests` skips backlog features, so they run again as
the verifier's probes and after the flip). (1b) The specialist diff panel
when the feature's effective lens set is non-empty, over the graduation
PR's `BASE...HEAD` (never empty by precondition (c)), the specialist told
no plan file exists; any `reject` → relay VERBATIM and STOP. (2) Re-verify
its `manual: true` requirements with the human, outcomes verbatim. (3) Record
`head=$(git rev-parse HEAD)`, spawn the `verifier` (fresh context; no plan
file exists — the prompt says so) — this per-feature head IS the
reviewed-sha: the graduation base cannot be, because the gate refuses a
reviewed-sha at which the feature file is absent. (4) ABORTED → relay, re-run
that feature from (1); `verdict: mismatch` → commit the review as evidence
(`chore(F-00N): harvest acceptance review (mismatch)`), the feature STAYS
backlog, continue with the next ID; `verdict: match` → the step-5 freshness
guard, then flip `backlog → shipped` + review as ONE commit
`chore(F-00N): harvest acceptance review (verifier: match @ <sha>) + shipped
flip`, then `./bin/af check --all --strict` (the newly shipped feature's
`test:` nodes now execute) — any finding means the flip is UNSOUND: amend or
revert it and re-run from (1). After the last feature: retire the starter —
`status: retired` plus a dated `## Notes / decisions` line — as
`chore(F-001): retire starter — harvest shipped`. Finally
`./bin/af check --all --strict --gate BASE...HEAD`, relayed VERBATIM — a local
preview; the wall is the PR's CI run, which precondition (a) guarantees
carries the gate. Close with `next: /af:build <top of queue> or /af:auto N
over the hardening queue (N = how many features to run — commands/auto.md);
finish with ./bin/af init --graduate when af status shows open 0`.

Worktree exit: after this route's final push (and the PR open, if this route opened it), ExitWorktree with `keep` — the worktree and its pushed branch stay until the human merges, when `af status` lists the worktree as `removable:` and the human removes it; `remove` would delete the local branch and refuses unmerged commits; the next EnterWorktree needs this exit first.

Hard lines:
- The session NEVER writes or edits `verdict:` or `reviewed-sha:` — the
  verifier subagent is their only writer.
- Review + flip ride the feature's own PR — never a separate state commit,
  never a separate PR.
- Every commit in this sequence is proposed to the human for approval; the
  flip commit is never made without it. Shipped ≠ accepted — the human
  accepts by merging.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
