---
description: Interview an idea into a schema-valid feature file, or evolve an existing F-NNN in place with dated [Discovered] entries — the deterministic `af spec` backend writes everything git-visible
---

Route by argument. The vendored `./bin/af` does every write (in this repo it IS
the source); NEVER hand-write a feature file's frontmatter.

Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

1. Bare `/af:spec` or a free-text idea → interview mode: load the `spec-writing`
   skill and follow it — its lens step presents the effective set
   (`./bin/af spec lenses`: the project defaults every code-owning feature
   gets; the interview asks only for additions and reasoned drops) — ending
   with `./bin/af spec new --json -` on the handoff. Then propose ONE
   commit — the minted feature file, `spec(F-NNN): <title> — seeded at
   /af:spec` — as the structured question the hard line below names.
2. `F-NNN`/`NFR-NNN` argument → evolve mode: per finding run
   `./bin/af spec evolve F-NNN --discovered "<one line>"`; requirement rewording
   is your own edit to the same file (see the skill's evolve etiquette).
   Then propose ONE commit — the evolved file, `spec(F-NNN): <what
   changed> (evolve)` — as the structured question the hard line below
   names.
3. `--harvest` argument → harvest mode (F-020, the graduation PR): one feature
   file per capability the prototype already has, proposed by a fresh subagent
   and gated by the human before any write. Preconditions, all state-based:
   `product/af.json` carries `"phase": "graduating"` (`./bin/af status`
   renders the GRADUATING header), `product/baseline.json` exists, and every
   feature file other than the starter `F-001-adopt-af.md` is `backlog`
   (graduated, nothing shipped yet — a session that minted three proposals
   and died resumes here; nothing is single-shot). Any other state → stop and
   say which. Sequence:
   - Spawn ONE fresh subagent whose ONLY write is
     `product/plans/harvest-<YYYY-MM-DD>.json` — results as a file, committed
     with the PR as evidence. Its inputs: `git ls-files`, `product/VISION.md`,
     `product/decisions/LOG.md`, every `product/plans/*-proto-*.md` and
     its non-struck `## Untested` lines (discovery's declared test gaps),
     `product/BACKLOG.md` (Ideas), the IDs + titles of the feature files
     already present (nothing is re-proposed), and the code the proto-plans'
     `## Touches` name. Its output: a JSON array of `af spec new` handoffs
     (the skill's JSON shape, no `id`), one per observed capability, under the
     skill's harvest content bar, sorted by evidence — each proposal `tested`
     or `untested` as that bar defines them (read off its `test:` nodes, never
     a handoff key).
     Model: `models.harvest` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
   - Present each proposal with its tag; the human confirms, edits, or
     strikes it. Per confirmed entry `<i>`:
     `python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[int(sys.argv[2])]))' product/plans/harvest-<YYYY-MM-DD>.json <i> | ./bin/af spec new --harvest --json -`
     (status pinned `backlog` by the backend). After the last mint
     `./bin/af check --fast --changed`; relay findings VERBATIM.
   - Propose ONE commit — the minted feature files plus the harvest JSON —
     to the human, as the structured question the hard line below names
     (`spec(harvest): <N> features from the prototype`); nothing
     is committed without approval.
   - Then propose ONE separate `groom:` commit — the same structured
     question — /af:kickoff's precedent:
     `./bin/af backlog queue <ID> [<ID> ...]` over the untested IDs in ID
     order (the starter stays unqueued), `./bin/af check --fast --changed`,
     `groom(harvest): queue <N> features for hardening`. Next:
     `/af:done --harvest`.

Hard lines:
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings VERBATIM.
- Unresolved interview questions land in `blocked:` — never in guesses.
- Every commit this route proposes is /af:build's structured question through the
  AskUserQuestion tool (commands/build.md step 3 owns it: the commit message and the
  files-changed summary in the question, `approve` / `amend` / `drop`) — approval is its
  `approve` option, never a typed word; here `drop` commits nothing, leaves the written
  file in the tree, names its uncommitted path to the human and stops — a dropped
  harvest spec commit skips the groom commit too; /af:auto never runs this route
  (commands/auto.md loop step 3 refuses an unspecced feature), so no stand-in applies.
- If `./bin/af spec` fails with an unknown-subcommand/invalid-choice error, the
  vendored checker predates F-008: STOP and instruct `af init --upgrade` — never
  hand-write the file instead.
