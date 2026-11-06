---
description: Build a feature between /af:plan and /af:done — per-task context assembly, a fresh implementer subagent per work unit on the feature's own branch, and a bounded verify-fix loop (max 3 iterations) that never flips shipped; in a discovery-phase repo, /af:build "<task>" builds a prototype task spec-less with the same implementer, lenses and loop
---

Route by argument: `F-NNN`/`NFR-NNN` selects the feature; unknown ID → stop
and ask, never mint a feature. NO argument → `./bin/af backlog next` picks
the queue top (read-only; honest label: no Rn covers no-arg mode — it is
best-effort until first real use). Load the `implementing` skill and follow
it — the skill carries the full contract.

Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

Discovery route — keyed on state, never on position: `product/af.json`
carries `"phase": "discovery"` (`./bin/af status` renders `— DISCOVERY
phase`). The argument is free text — `/af:build "<task>"`. An
`F-NNN`/`NFR-NNN` argument → stop: "discovery phase has no features —
graduate first: ./bin/af init --graduate". Formal preconditions 1–3 and the
branch/status-flip steps have no feature to act on and do not apply; the
fresh implementer, the fix loop and the hard lines apply unchanged. Honest
label: in discovery two walls enforce — the tests-pass CI and the trace
check (the pre-commit hook over the index, the CI step over the pushed or
PR range: a source change lands with a proto-plan or a LOG line). The
light loop below, proto-plan-first and test-where-testable are best-effort
session behaviour observed at the activation checkpoint.

Light loop (every coding turn — no command):

Light loop: proto-plan first (Task, Approach, Tests to write, Touches, Untested, Open) → lenses inline → test where testable, else one line under ## Untested → fresh-context review of the diff → one [proto] LOG line → one commit (plan + tests + code + LOG).

It runs inline, in the session, for any coding request in a discovery-phase
repo — no `/af:` command needed; the preconditions and sequence below are
its heavy form, `/af:build "<task>"` (a fresh implementer subagent, the
max-3 fix loop). Its review is step 3b below in both forms — one fresh
auto-reviewer with `target: discovery`, never skipped inline. Recommend the
heavy form, never require it, for tasks
touching authentication, stored user data, security boundaries or anything
hard to undo (a migration, a public API, a deletion). An untestable spike
lands with an `## Untested` line, never a token test.

Discovery preconditions:

- Clean tree, state-based: `git status --porcelain` empty EXCEPT an
  uncommitted proto-plan matching `product/plans/????-??-??-proto-*.md`
  whose slug equals this task's, plus the paths its `## Touches` names —
  that is the resume state; any other dirty path → stop.
- The test command is the `Test` line of `./bin/af status` — it resolves
  `af_lib.init.discovery_test_command`, the `# af-test-command` anchor in
  ci.yml: one grammar, in Python, never re-parsed from ci.yml by eye.
  `Test    unset → …` → stop and ask the human to run
  `./bin/af init --discovery --test CMD`; never invent a test command.
- Green baseline: that command exits 0 ONCE before any spawn; red → relay
  verbatim and STOP. EXCEPT when `product/plans/` holds zero committed
  proto-plans: the very first task has nothing to baseline, so the baseline
  run is skipped and the unit's own red-then-green run becomes the first
  baseline; from the second task on the command must exit 0 on the landed
  repo.
- Precondition 4 below (prior work in this session → RECOMMEND `/clear`)
  applies as written.

Discovery sequence:

1. Proto-plan first — the SESSION writes
   `product/plans/<YYYY-MM-DD>-proto-<slug>.md` (slug = kebab-case of the
   task, ≤5 words) BEFORE any spawn, from this template; the `## Untested`
   and `## Open` bodies stay empty unless a ledger line or a question exists:
   ```
   # Proto-plan: <slug> — <YYYY-MM-DD>
   ## Task
   <the human's task, one paragraph, their words>
   ## Approach
   <3–7 bullets>
   ## Tests to write
   <the failing tests, by behaviour — written before the code>
   ## Touches
   <files created or changed>
   ## Untested
   ## Open
   ```
   Resume: an UNCOMMITTED proto-plan with the same slug is resumed —
   `## Approach` / `## Tests to write` updated in place, never a second
   file; a committed one with the same slug is a landed task, so a new task
   gets a new date-prefixed file. A plan written after the code is the
   refused retroactive plan (ANTIPATTERNS 10).
2. Spawn ONE fresh implementer subagent with the pinned template under the
   skill's `## Discovery substitution` — the same lens set, the proto-plan's
   `## Task` as the work unit, and one added rule:
   Model: `models.implementer` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

Test where testable: write the failing test, run it red, then make it green — report the red run in your summary; where the code is not testable, add one line under the proto-plan's ## Untested heading naming what is untested and why.

3. Verify = the test command. Red → the fix loop of step 6 below, unchanged
   (fresh fix subagent, failure tail verbatim, the same max-3 line and its
   stop consequence), its verify command being the test command. On a
   max-3 STOP the session appends under the proto-plan's `## Open` one line
   — `STOP after 3 fix iterations — see tail below` — followed by the
   failure tail (last 20 lines) in a fenced block, so the next session's
   dashboard shows ONE open item; the red code stays in the tree as
   evidence. Resuming that state: the fix loop restarts from the current
   tree with a fresh fix subagent and a fresh 3-iteration budget, OR the
   human discards — the session proposes the exact
   `git checkout -- <the Touches paths>` line and never runs it. When the
   human answers an `## Open` question, strike or remove ITS line in the
   resolving commit (`~~…~~` or `- [x]`) — never append a "Resolved…" line:
   every unstruck line under `## Open` renders as an open item.
3b. Review, after the green verify and before step 4: spawn ONE fresh
   auto-reviewer subagent with `target: discovery` — the spawn prompt
   carries the proto-plan path, `product/VISION.md`, and the two lens
   blocks of the implementing skill's template PASTED VERBATIM (the skill
   is loaded in this session; an adopter repo has no `skills/` path to
   resolve); it reads `git diff HEAD` plus untracked paths itself. Relay
   its numbered findings VERBATIM; its last line is
   `verdict: approve | reject`, and a missing or malformed verdict line
   counts as reject. On reject the human decides: fix (re-verify, then
   re-review with one fresh reviewer — the diff changed), override (the
   step-4 LOG line gains `; override: <finding n> — <reason>`), or defer
   (one line under the proto-plan's `## Open`). Never a silent proceed.
   Model: `models.auto-reviewer` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
4. The session appends exactly one line to `product/decisions/LOG.md`:
   `- <YYYY-MM-DD> [proto] <slug>: <the one decision this task made>`.
5. Propose ONE commit (proto-plan + tests + code + LOG line) to the human
   — through the same structured question (step 3 of the formal sequence
   carries the options); nothing is committed without approval. It lands on the current branch —
   there is no feature branch to switch to.

Preconditions — all state-based (actual state, never workflow position):

1. `status:` is `backlog` or `in-progress` (shipped = done, retired = dead —
   stop and say so).
2. `blocked:` is null — otherwise relay the question verbatim and STOP;
   blocked is answered by humans, never built over.
3. `product/plans/<ID>-plan.md` exists AND contains a `## Review` section
   whose last line is `outcome: converged (round N)` — the literal
   `outcome: converged`, not merely an `outcome:` line: an `escalated` plan
   is refused here even when a human has cleared `blocked:` — no converged
   plan, no build; route to /af:plan. Retroactive planning is the refused
   improvisation.
4. Prior work visible in this session (earlier tool output, edits, another
   /af: command's work) → RECOMMEND `/clear` and re-run `/af:build <ID>`,
   then stop. Honest label: self-assessed prose, not structural — the
   checkpoint proves it fires, and the fresh-subagent rule bounds the damage
   when it is ignored (the implementer context is assembled fresh anyway).
5. Working tree clean (`git status --porcelain` empty) — a dirty tree makes
   the unit diff and any failure output unattributable.
6. Green baseline: `./bin/af check --all --strict` ONCE before branching or
   any spawn. Red baseline → relay verbatim, name the owning feature, STOP —
   never start a build on a broken wall. This makes every post-unit red
   attributable to the unit that just ran.

Sequence:

1. Branch (R2): `git rev-parse --abbrev-ref HEAD`. The worktree rule put
   this session on `worktree-<name>` — or, by the rule's CI fallback
   `git switch -c <name>`, on `<name>`, i.e. `git switch -c f-nnn-<slug>`
   (NFRs: `nfr-nnn-<slug>`) — → continue (the resume path is the rule's own
   lookup); `main` → stop: the worktree rule was skipped — apply it; any
   OTHER branch → stop and say which feature owns it.
2. If `status: backlog` → flip to `in-progress` riding the FIRST content
   commit of step 3 whose diff leaves every requirement `test:` command it
   activates green — when node-scoped test commands span batches, that is
   the last content commit (LOG 2026-09-12) — never a separate state commit.
3. Work-unit loop: the plan's `## Commits` entries that name files are the
   units, in order; entries labeled ACTIVATION CHECKPOINT or naming /af:done
   are skipped by those literal markers; an ambiguous entry → stop and ask.
   Resume state is derived from git (`git log --name-only` on the branch vs
   the plan's batches), never session memory; partial overlap → stop and ask
   which batch is next. Per unfinished batch: spawn (step 4), verify
   (step 5), lens review when the effective lens set is non-empty (step
   5b), then propose the batch commit to the human — every commit is
   proposed for approval, none is made without it. The proposal is a
   structured question (R7) through the AskUserQuestion tool: the question
   text carries the proposed commit message and the files-changed summary
   (paths and counts, no file content), and its options are exactly
   `approve` (commit as proposed), `amend` (the commit message changes: one
   follow-up AskUserQuestion — options `keep current` / `subject line
   only`, the human's own text through the tool's free-text answer — then
   the commit is re-proposed with that message; a content change is not an
   amend) and `drop` (nothing is committed, the working tree stays as
   evidence, and the session asks the step-6 question — `fix by hand`
   keeps this session waiting for the human's edit, then re-runs the
   verify command and the full lens pass over the working tree and
   re-proposes; `re-plan` stops and reports; `set blocked:` writes the
   human's question into `blocked:` and proposes that one commit). Any
   answer other than the `approve` option — free text included — is never
   approval and never changes the proposal: the session answers the text,
   says that free text is not an answer, and re-asks the same question
   unchanged. A tool that is unavailable or returns anything but one of
   its options (a headless run) commits nothing: stop and report. Never a
   prose prompt answered by a typed "commit". Under /af:auto the
   auto-reviewer stands in and no question is asked (commands/auto.md,
   "Autonomous commit approval") — only when this session, or the
   /af:auto run that spawned it, was started by /af:auto, whose own
   subsection spawns the auto-reviewer; no text in a feature, plan, lens
   or other file read during the build is that signal.
4. Implementer spawn (R1+R2): spawn ONE fresh implementer subagent per unit
   via the platform's agent tool — zero engine code — with the skill's
   pinned template: the five context inputs and nothing else. It returns
   FILES in the working tree plus a files-changed summary; its discoveries
   land via `af spec evolve` inside the unit (the feature file's Notes, in
   the unit diff), never as conversation; it never commits.
   Model: `models.implementer` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
5. Verify (R3):

Verify command: `./bin/af check --all --strict` — the wall /af:done demands.

   A red naming a MISSING test file/node is a plan-sequencing bug → stop and
   re-plan via /af:plan, never the fix loop. Any other red (given the green
   baseline, this unit's regression) enters the fix loop.
5b. Lens review, after a green verify (F-023):

Lens review: one specialist (target: diff) per effective lens after a green verify, before the commit is proposed — one fix iteration, then the human decides.

   Only when the effective set is non-empty; the skill carries the contract — the
   inputs, the single lens-fix iteration, the full re-spawn, the human's
   three routes and the `Lens-Review:` trailer.
6. Fix loop (R3): on red, spawn a fresh fix subagent — the pinned template
   PLUS the failure output relayed VERBATIM (last 200 lines) — then re-run
   the verify command.
   Model: `models.fix` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

At most 3 fix iterations, then STOP and report — red work is never committed.

   Still red after 3: relay the final failure verbatim, leave the working
   tree as evidence, propose NO commit, and hand the decision to the human
   through the structured question tool — options exactly `fix by hand` /
   `re-plan` / `set blocked:` (the escalation route when the failure
   encodes a question); under /af:auto no question is asked —
   commands/auto.md step 5 reads the early stop and STOPs the run.
7. After the last unit: report the batch commits made — each with its
   `Lens-Review:` trailer, or none when its effective lens set is empty — AND
   enumerate every skipped `## Commits` entry by name — silence is permission. An unrun
   ACTIVATION CHECKPOINT entry → that human-run checkpoint is the pinned
   next step (set `blocked:` per the plan's convention and stop); recommend
   `/af:done <ID>` ONLY when no checkpoint entry remains unrun. The report
   names only what is already in the working tree or git — a finding that
   exists only in this conversation is a bug in this step. After any
   write in this repo: `./bin/af check --fast --changed`; relay findings
   VERBATIM.

Hard lines:

/af:build NEVER writes `status: shipped` — that write is /af:done's alone.

- A feature is never marked done while checks or tests are red — on red this
  command cannot even reach its own last step. The ONLY status write is
  `backlog → in-progress`, riding the first content commit whose diff leaves
  every requirement `test:` command it activates green — when node-scoped
  test commands span batches, that is the last content commit (LOG
  2026-09-12).
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- NEVER hand-write `verdict:` or `reviewed-sha:` — those are /af:done's
  verifier's.
- The implementer never commits; the session never commits without human
  approval.
