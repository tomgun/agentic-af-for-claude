---
description: Draft an implementation plan for F-NNN, save it to product/plans/ before any review, then run the fresh-context critic + advocate panel as a consensus loop (default 3 rounds) and synthesize under the planning skill's rule
---

Route by argument. Plans are git-tracked artifacts, never conversation state.

Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

1. `F-NNN`/`NFR-NNN` argument → load the `planning` skill and follow it. The
   plan file is `product/plans/F-NNN-plan.md` (`NFR-NNN-plan.md` for NFRs).
   Unknown ID → stop and ask; never invent a feature.
2. Specialist reviewers are the effective set (`./bin/af spec lenses <ID>`:
   project defaults for code-owning features plus the file's additions minus
   its reasoned drops) — one `specialist` per effective lens joins the panel
   alongside critic + advocate (the default panel), never replacing them;
   there is no flag. See the skill.
3. `--rounds N` after the ID (default 3, 1 ≤ N ≤ 5) → same flow with the
   round cap set to N. N missing, non-integer or
   outside 1–5 → stop: `--rounds takes an integer from 1 to 5`. `--rounds 1`:
   any blocker or contest in round 1 escalates, even if applied — clean
   first round or blocked.

Hard lines:
- SAVE the draft plan to product/plans/ BEFORE spawning any reviewer — a plan
  living only in the session is how approved plans got lost (ANTIPATTERNS 6).
- Spawn the critic and advocate subagents IN PARALLEL (one message, all
  calls — the specialists included), each with fresh context and
  exactly five inputs: the plan file, the feature file, product/VISION.md,
  docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, plus
  `docs/domain/<platform>.md` per matched `platforms:` entry — nothing else;
  each specialist additionally receives its own `docs/lenses/<slug>.md`.
  Model: `models.critic` / `models.advocate` / `models.specialist.<slug>`, then `models.specialist` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
- Default 3 rounds, `--rounds N` ≤ 5, never more than 5 rounds; the skill's
  convergence test ends the loop early; a reject/no still standing at the cap
  sets `blocked:` on the feature naming the standing finding IDs — no planner
  override.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings
  VERBATIM.
