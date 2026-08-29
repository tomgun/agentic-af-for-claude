---
description: Build a feature between /af:plan and /af:done — per-task context assembly, a fresh implementer subagent per work unit on the feature's own branch, and a bounded verify-fix loop (max 3 iterations) that never flips shipped
---

Route by argument: `F-NNN`/`NFR-NNN` selects the feature; unknown ID → stop
and ask, never mint a feature. NO argument → `./bin/af backlog next` picks
the queue top (read-only; honest label: no Rn covers no-arg mode — it is
best-effort until first real use). Load the `implementing` skill and follow
it — the skill carries the full contract.

Preconditions — all state-based (actual state, never workflow position):

1. `status:` is `backlog` or `in-progress` (shipped = done, retired = dead —
   stop and say so).
2. `blocked:` is null — otherwise relay the question verbatim and STOP;
   blocked is answered by humans, never built over.
3. `product/plans/<ID>-plan.md` exists AND contains a `## Review` section
   with at least one round recorded — no reviewed plan, no build; route to
   /af:plan. Retroactive planning is the refused improvisation.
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

1. Branch (R2): `git rev-parse --abbrev-ref HEAD`. On `main` →
   `git switch -c f-nnn-<slug>` (NFRs: `nfr-nnn-<slug>`); already on the
   feature's own branch → continue (resume path); any OTHER branch → stop
   and say which feature owns it.
2. If `status: backlog` → flip to `in-progress` riding the FIRST content
   commit of step 3, never a separate state commit.
3. Work-unit loop: the plan's `## Commits` entries that name files are the
   units, in order; entries labeled ACTIVATION CHECKPOINT or naming /af:done
   are skipped by those literal markers; an ambiguous entry → stop and ask.
   Resume state is derived from git (`git log --name-only` on the branch vs
   the plan's batches), never session memory; partial overlap → stop and ask
   which batch is next. Per unfinished batch: spawn (step 4), verify
   (step 5), then propose the batch commit to the human — every commit is
   proposed for approval, none is made without it.
4. Implementer spawn (R1+R2): spawn ONE fresh implementer subagent per unit
   via the platform's agent tool — zero engine code — with the skill's
   pinned template: the five context inputs and nothing else. It returns
   FILES in the working tree plus a files-changed summary; it never commits.
5. Verify (R3):

Verify command: `./bin/af check --all --strict` — the wall /af:done demands.

   A red naming a MISSING test file/node is a plan-sequencing bug → stop and
   re-plan via /af:plan, never the fix loop. Any other red (given the green
   baseline, this unit's regression) enters the fix loop.
6. Fix loop (R3): on red, spawn a fresh fix subagent — the pinned template
   PLUS the failure output relayed VERBATIM (last 200 lines) — then re-run
   the verify command.

At most 3 fix iterations, then STOP and report — red work is never committed.

   Still red after 3: relay the final failure verbatim, leave the working
   tree as evidence, propose NO commit, and hand the decision to the human
   (fix by hand, re-plan, or set `blocked:`).
7. After the last unit: report the batch commits made AND enumerate every
   skipped `## Commits` entry by name — silence is permission. An unrun
   ACTIVATION CHECKPOINT entry → that human-run checkpoint is the pinned
   next step (set `blocked:` per the plan's convention and stop); recommend
   `/af:done <ID>` ONLY when no checkpoint entry remains unrun. After any
   write in this repo: `./bin/af check --fast --changed`; relay findings
   VERBATIM.

Hard lines:

/af:build NEVER writes `status: shipped` — that write is /af:done's alone.

- A feature is never marked done while checks or tests are red — on red this
  command cannot even reach its own last step. The ONLY status write is
  `backlog → in-progress`, riding the first content commit.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- NEVER hand-write `verdict:` or `reviewed-sha:` — those are /af:done's
  verifier's.
- The implementer never commits; the session never commits without human
  approval.
