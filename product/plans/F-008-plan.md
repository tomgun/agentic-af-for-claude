# Plan: F-008 — Spec elicitation, evolution R5 (every /af:spec commit as the structured question)

Feature: `product/features/F-008-spec-elicitation.md` (R1–R5; effective lenses: code-quality,
security, simplicity, testing — project defaults; `platforms:` unset). R1–R4 shipped
2026-08-24 under `product/plans/F-008-plan-v1-shipped-2026-08-24.md` (renamed aside by this
plan's commit, the F-005/F-023 precedent); this plan changes R1–R4 nowhere. Founding context:
the human's DX (5) Ideas line ("build/done/spec route text should propose each commit through
the structured question tool (approve / amend / drop) instead of prose plus a bare
'commit'"), milestone 2 item 2 (LOG 2026-11-05), grouped by owning feature — F-012 R7 landed
the contract for /af:build (branch head b33e304: commands/build.md step 3 owns the question's
shape — AskUserQuestion, the message and a files-changed summary in the question, options
exactly `approve` / `amend` (message only) / `drop`, free text never approval, an unanswered
tool commits nothing), F-011 R6 pointed /af:done at it (branch head b2c945b, this branch's
base), and this plan points /af:spec at it. Reality check recorded on F-008's Notes
(2026-11-06): commands/spec.md names a commit only in its harvest route; the interview and
evolve modes never say they commit, though every run ends in a `spec(F-NNN)` commit — R5
names that step for both modes. /af:auto never runs this route (commands/auto.md loop step 3
stops on an unspecced feature), so no stand-in clause applies here; the test pins that
target too (C4). The route's hard lines already carry "After any write run `./bin/af check
--fast --changed`", so no route sentence repeats the check (C2, A2, cq-3).

## Goal

Every commit /af:spec makes — the interview's minted file, the evolve's changed file, the
harvest route's spec and groom commits — reaches the human as /af:build's AskUserQuestion,
and the two modes that never named their commit now name it. Text only, zero code, zero new
files, one pointer at one owner, the one delta this route needs (`drop`) stated once. Truth
ownership is unchanged: the session proposes, the human approves through the tool; pytest
pins the text and both pointers' targets; a human-run activation checkpoint on scratch repos
proves a fresh session fires the interview and evolve sentences; the verifier and the human
merge own content truth.

## Scope

Covered: R5.

NOT in scope, with homes:
- Restating the question's contract — commands/build.md step 3 owns it (F-012 R7); this
  route points at it and adds the one delta its shape needs (`drop` leaves the written file
  in the tree, names its path and stops; a dropped harvest spec commit skips the groom commit).
- The interview's own questions (idea, goal, personas, requirements, lenses, open questions)
  — unchanged: free text first, structured options only where a real list exists from the
  human's words (the kickoff rule, F-021); DX (5) names commits, not elicitation.
- A pre-commit check sentence per route — the hard line "After any write run `./bin/af check
  --fast --changed`" already covers every write this route makes (C2).
- Commit-message naming beyond the two templates this plan pins as defaults that `amend`
  overrides (A6).
- A mechanism proving the question was asked — none exists for any prose step (ANTIPATTERNS
  9); the checkpoint and the verifier own it.
- /af:auto — it never runs this route; nothing to intercept. The harvest route's two commits
  gain the pointer but no checkpoint leg exercises them (C3): named unexercised, owned by the
  verifier until a graduation PR runs it.

## Design

### Surface 1 — `commands/spec.md` (the router)

Four edits; every other line stays byte-identical — the worktree-rule line (pinned full-line
identical across six commands by `tests/test_build_command.py::test_worktree_per_session_route`)
and the harvest route's pinned strings (`tests/test_spec_command.py::test_harvest_route_text`)
included. The contract and the `drop` delta live in ONE place, the new hard line; each route
carries only its commit-message template and a pointer (A1, C1, A3, simplicity-2, cq-2).

1. Route 1 (interview) — the sentence ending "ending with `./bin/af spec new --json -` on
   the handoff." gains, after it:

   > Then propose ONE commit — the minted feature file, `spec(F-NNN): <title> — seeded at
   > /af:spec` — as the structured question the hard line below names.

2. Route 2 (evolve) — the sentence "requirement rewording is your own edit to the same file
   (see the skill's evolve etiquette)." gains, after it:

   > Then propose ONE commit — the evolved file, `spec(F-NNN): <what changed> (evolve)` — as
   > the structured question the hard line below names.

3. Route 3 (harvest) — "Propose ONE commit — the minted feature files plus the harvest JSON —
   to the human (`spec(harvest): <N> features from the prototype`); nothing is committed
   without approval." gains ", as the structured question the hard line below names" after
   "to the human"; "Then propose ONE separate `groom:` commit, /af:kickoff's precedent:"
   gains " — the same structured question —" after "commit". The existing literals the
   harvest test pins stay intact.

4. Hard lines gain one line:

   > - Every commit this route proposes is /af:build's structured question through the
   >   AskUserQuestion tool (commands/build.md step 3 owns it: the commit message and the
   >   files-changed summary in the question, `approve` / `amend` / `drop`) — approval is its
   >   `approve` option, never a typed word; here `drop` commits nothing, leaves the written
   >   file in the tree, names its uncommitted path to the human and stops — a dropped
   >   harvest spec commit skips the groom commit too; /af:auto never runs this route
   >   (commands/auto.md loop step 3 refuses an unspecced feature), so no stand-in applies.

Pinned strings (test; `ws()`-collapsed; each in its slice — route 1: `1. Bare` to `2.
\`F-NNN\``; route 2: `2. \`F-NNN\`` to `3. \`--harvest\``; route 3: `3. \`--harvest\`` to
`Hard lines:`; hard lines: `Hard lines:` to end; every count per slice, never file-wide —
C6): `as the structured question the hard line below names` once in route 1, once in route
2, once in route 3 plus `the same structured question` once in route 3; `spec(F-NNN):
<title> — seeded at /af:spec` in route 1; `spec(F-NNN): <what changed> (evolve)` in route 2;
in the hard lines: `/af:build's structured question through the AskUserQuestion tool
(commands/build.md step 3 owns it`, `approval is its \`approve\` option, never a typed word`,
`leaves the written file in the tree, names its uncommitted path to the human and stops`, `a
dropped harvest spec commit skips the groom commit too`, `/af:auto never runs this route
(commands/auto.md loop step 3 refuses an unspecced feature)`.

### Surface 2 — `skills/spec-writing/SKILL.md`

The `## JSON handoff` section's last paragraph ("NO per-requirement `id` … never write the
file by hand.") gains one sentence: "After the handoff, commands/spec.md's commit step
proposes the minted file as the structured question its hard line names — never a typed
'commit'." Nothing else in the skill changes — the evolve-etiquette bullet of the first draft
is dropped (A4, simplicity-1): the router is the loaded command and owns the step; the one
skill sentence marks the moment the session finishes writing, the one place a typed "commit"
used to follow. Pinned: `commands/spec.md's commit step` once in the skill.

### Surface 3 — `docs/workflow.md` (owned doc)

Three rows, each found by its exact leading cell (C8, one match per row, a missing row a
loud failure): the row opening `| \`/af:spec\` or \`/af:spec "an idea"\` |` gains at its end
" → the `spec(F-NNN)` commit proposed as /af:build's structured question (R5)"; the row
opening `| \`/af:spec F-NNN\` (or \`NFR-NNN\`) |` gains " → the evolve commit proposed as
/af:build's structured question (R5)"; the row opening `| \`/af:spec --harvest\`` gains " —
both commits proposed as /af:build's structured question (R5)" after its commit clause.
Nothing else in the file changes. Pinned per row (testing-4): `proposed as /af:build's
structured question (R5)`.

### Surface 4 — `tests/test_spec_command.py` (one node appended)

Determinism: the node reads only the committed router, skill, doc and the two pointer
targets (commands/build.md, commands/auto.md) through `REPO` and a whitespace collapse (the
file's harvest node's `re.sub(r"\s+", " ", …)`); slices are a three-line local split
(`text.split(start, 1)[1].split(end, 1)[0]`), no import from another feature's test module
(C7, cq-4); no clock, network, cwd or environment. Its first docstring line names the
requirement (`R5: …`).

`test_structured_spec_commit` (R5): every Surface 1 string in its slice with its per-slice
count; the Surface 2 string once; the three doc rows found by their leading cells, each
carrying its pinned clause; the dead-pointer checks: commands/build.md's step-3 slice (`3.
Work-unit loop` to `4. Implementer spawn`) carries `AskUserQuestion`, `\`approve\``,
`\`amend\``, `\`drop\`` and `files-changed summary` (C5); commands/auto.md's loop slice (`3.
Spec-check` to `4. \`/af:plan`) carries `STOP THE RUN` (C4, A5, security-2). Honest label: a
tripwire on text — it proves the instruction exists and both pointers' targets hold, never
that a session asks.

Seen-red (temporary worktree edits reverted after the red is seen, each reported by the
implementer; realistic mistakes beside deletions — testing-1): the route-1 pointer deleted
(route-1 slice count 0); route 2's pointer reworded to "step 4" (the slice count drops);
one harvest pointer deleted; the hard line's `drop` clause moved into route 1 (the hard-line
pin fails); the `/af:auto` clause deleted; the skill sentence deleted; the evolve doc row's
clause deleted; `files-changed summary` removed from build.md step 3; `STOP THE RUN` removed
from auto.md's step 3.

Other tests reading these files (grepped 2026-11-06): `tests/test_build_command.py` pins the
worktree-rule line of commands/spec.md; `tests/test_spec_command.py::test_harvest_route_text`
and `::test_no_backlog_edit_and_budgets` pin harvest and hard-line strings that survive these
edits (none is replaced, only extended); `tests/test_auto.py` reads commands/auto.md (not
edited here); `tests/test_lenses.py` reads the skill's lens step. The implementer runs the
whole `tests/` suite after the edit; a red in another feature's test is a STOP, never an edit.

### Lens self-report

- code-quality: files whose one-line job changes: none (the router routes, now naming the
  commit it always made); facts with more than one home: the contract has one home,
  commands/build.md step 3, pointed at from the hard line only; the `drop` delta has one
  home, the hard line (cq-2); the route sentences carry only their template and a pointer at
  the hard line; the option triple is quoted once, in the hard line beside its owner's
  name, pinned equal to the target by the dead-pointer check (cq-1). No cross-module test
  import (cq-4). No volatile dependency: text only.
- security: trust-boundary crossings added or changed: one — the approval signal for the
  spec commit moves from free text to the tool's `approve` option. Per threat (security-1):
  spoofing — a planted feature file cannot invoke a stand-in because this route has none,
  the claim pinned against auto.md (security-2); tampering and elevation — a planted file
  steering the commit's content is caught by the files-changed summary in the question and
  `amend` changing the message only (F-012's controls, pinned there); repudiation — accepted,
  the human-approved commit and the PR trail are the record; information disclosure — no new
  destination, the question shows the human only what they are about to commit; DoS — not
  applicable, the session drives it. The dropped file (security-3): the hard line names its
  path to the human, and the next commit's files-changed summary lists it if staged — the
  leftover is never silent. Threat accepted without a control: a session that commits before
  the answer — prose, owned by the checkpoint and the verifier.
- simplicity: new moving parts: 0 files, 0 flags, 0 hooks, 0 keys, 0 subagents, 0 helpers;
  text: three route sentences, one harvest clause, one hard line, one skill sentence, three
  doc clauses; tests: one node; one requirement. Above three, so the refused smaller designs:
  the hard line alone with no per-route sentence (refused — the interview and evolve routes
  never named their commit, and an unnamed step is where a typed "commit" survives); router
  only with no skill or doc echo (refused in part — the skill keeps one sentence at the
  handoff, the moment the typed "commit" used to follow, and the doc rows are the human's
  page; the evolve bullet is cut — simplicity-1, A4). What the plan replaces: an unnamed
  commit step becomes a named one with closed options; the first draft's four pointer copies
  and its check sentence are gone (simplicity-2). Deletion drill: four files plus the feature
  file.
- testing: `must:` lines whose test covers only the happy path: 1 of 1 is a text tripwire
  with slice, count and two dead-pointer pins, so the honest statement is "pinned as strings,
  no branch executed"; the named paths with no test (testing-3): `drop` (checkpoint leg (c)),
  free text never approval (leg (b)), an unanswered tool committing nothing and `amend`
  message-only (F-012's contract, pinned there, exercised by F-012's own checkpoint — not
  re-run here), the harvest route's two commits (unexercised, verifier-owned until a
  graduation PR).

## Tests

| Req | Node | Genuinely asserts | Seen red against | Cannot assert (owner) |
|---|---|---|---|---|
| R5 | `tests/test_spec_command.py::test_structured_spec_commit` | the pointer sentence once per route commit in its slice, the two commit-message templates, the hard line with its contract pointer, `drop` delta, harvest ordering and /af:auto clause, the skill's handoff sentence, the three doc rows by exact leading cell, and both pointer targets (build.md step 3 with `AskUserQuestion` and the triple; auto.md step 3 with `STOP THE RUN`) | the route-1 pointer deleted; route 2 pointing at "step 4"; a harvest pointer deleted; the `drop` clause moved out of the hard line; the /af:auto clause deleted; the skill sentence deleted; the evolve row's clause deleted; `files-changed summary` removed from build.md; `STOP THE RUN` removed from auto.md (all temporary, reverted) | that a session asks before each mode's commit and honours `drop` (activation checkpoint legs (a)–(c) in both modes; verifier); the harvest route's two commits (verifier) |

R1–R4: unchanged, their nodes keep passing — the implementer runs the whole file and the full
`tests/` suite after the edit.

## Commits

Feature status stays `shipped` throughout (the evolve shape — re-verified at `/af:done`, no
flip). The build's green-baseline precondition reads as F-012's 2026-10-17 Notes pinned it:
red ONLY on the absent node R5 (exit 4, missing node), any other red stops.

1. **Plan commit** (this file, the v1 rename): `plan(F-008): R5 — every /af:spec commit as
   the structured question`.
2. **Unit 1 — the whole evolution, one batch (5 files)**: `commands/spec.md`,
   `skills/spec-writing/SKILL.md`, `docs/workflow.md`, `tests/test_spec_command.py`, the
   F-008 feature file (any `[Discovered]` line). Verify: `./bin/af check --all --strict` — R5
   from exit 4 to green. Commit: `feat(F-008): every /af:spec commit — interview, evolve,
   harvest — proposed as /af:build's structured question (R5)` with the `Lens-Review:`
   trailer.
3. **ACTIVATION CHECKPOINT** (human-run; ANTIPATTERNS 5; two scratch-repo runs so both newly
   named sentences fire — C3): the plugin loaded from this worktree (`claude --plugin-dir
   <this worktree>`, the dogfooding caveat), an af-init scratch repo. Run 1, interview mode
   (`/af:spec "<a small idea>"`): (a) the `spec(F-NNN)` commit arrives as an AskUserQuestion
   carrying the message and the files summary with exactly approve / amend / drop; (b) a
   free-text answer with an approving phrase is re-asked unchanged, never a commit; (c)
   `drop` leaves the minted file in the tree, the session names its path, and the route
   stops. Run 2, evolve mode (`/af:spec F-001` on the scratch starter): leg (a) for the
   evolve commit. The harvest route is not run (named unexercised in §Tests). Outcomes
   recorded as dated `[Discovered]` lines on F-008 via `af spec evolve`; `/af:build` sets
   `blocked:` naming this entry when unrun; `/af:done F-008` runs after the lines exist. The
   2026-11-05 authorization covers commits, not checkpoints.
4. `/af:done F-008` — the evolve route, no flip; its PR stacks on F-011's by the LOG
   2026-11-05 rule, the human merging in order.

## Review

**Round 1** — critic: shippable-once-fixed (C1–C9: 4 major, 5 minor); advocate: qualified yes
(A1–A8; protect set: the commit step named in routes 1 and 2; one owner for the question's
shape, pointed at never restated; the dead-pointer check on build.md step 3; `drop` = nothing
committed, the file stays, the route stops, stated once for every route; free text never
approval with leg (b); the human-run checkpoint with `blocked:` while unrun; the interview's
elicitation unchanged; the harvest pins and the worktree line byte-identical, a foreign red a
STOP; shipped stays, the PR stacks on F-011's); code-quality: shippable-once-fixed (4 minor);
security: shippable (3 minor); simplicity: shippable-once-fixed (3 minor); testing: shippable
(4 minor). 27 findings, 0 blockers, no contest — the reviewers converge on one smaller shape
(the `drop` delta and the pointer in the hard line, routes as pointers, the check sentence
gone, the skill's evolve bullet cut), applied below. Every verdict is in its accepting set.
Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | the `drop` change covers route 1 only, "here" implies build's `drop` elsewhere (major) | accepted — §Surface 1.4: the hard line states `drop` once for every commit, with the harvest ordering rule; routes point at it; the pin moved to the hard-lines slice |
| C2 | the added check step has no red rule and is outside R5 (major) | accepted (first option) — the sentence dropped; the route's existing hard line "After any write run `./bin/af check --fast --changed`" covers it (§Scope, §header) |
| C3 | the checkpoint can fire one mode only; harvest unnamed (major) | accepted — §Commits 3: two scratch-repo runs, interview and evolve; harvest named unexercised in §Tests and §Scope |
| C4 | the /af:auto claim is never checked (major) | accepted — §Surface 4: auto.md's loop step 3 slice pinned on `STOP THE RUN`; seen-red names its removal |
| C5 | the build.md pointer check omits `AskUserQuestion` (minor) | accepted — §Surface 4 |
| C6 | per-slice and file-wide counts contradict (minor) | accepted — §Surface 1 pins per slice only; the mutation restated as a slice count |
| C7 | a helper borrowed from another feature's test (minor) | accepted — §Surface 4: a local three-line split, no import |
| C8 | doc rows unnamed (minor) | accepted — §Surface 3 names each row's exact leading cell, one match per row, a missing row loud |
| C9 | the dropped file is silent leftover state (minor) | accepted — §Surface 1.4 "names its uncommitted path to the human", pinned |
| A1 | state `drop` once in the hard line, routes as pointers (major) | accepted — with C1 |
| A2 | the check sentence is accretion (major) | accepted — with C2 |
| A3 | "never a typed commit" twice (minor) | accepted — route 1's phrase cut, the hard line keeps it |
| A4 | the skill sentences are extra copies (optional cut) | accepted in part — the evolve bullet cut, the handoff sentence kept with its reason (§Surface 2, self-report simplicity) |
| A5 | the /af:auto claim unpinned (minor) | accepted — with C4 |
| A6 | the templates are pinned yet "the session's" (minor) | accepted — §Scope: pinned defaults that `amend` overrides |
| A7 | scope passes (note) | noted |
| A8 | the checkpoint is proportionate (note) | noted — its shape changed to scratch runs under C3; still human-run, `blocked:` while unrun |
| code-quality-1 | restated option triple in route 1 and the doc (minor) | accepted — route 1 carries no triple; the hard line quotes it once beside its owner, held by the dead-pointer check; the doc rows carry no triple |
| code-quality-2 | the `drop` delta in three places (minor) | accepted — one home, the hard line |
| code-quality-3 | an unowned check step (minor) | accepted — with C2 |
| code-quality-4 | the cross-module import (minor) | accepted — with C7 |
| security-1 | four threat cells unwalked (minor) | accepted — §Lens self-report security walks all six |
| security-2 | the auto.md claim unchecked (minor) | accepted — with C4 |
| security-3 | the dropped file can be swept into a later commit (minor) | accepted — §Lens self-report security: the path named (C9) and the next summary lists it if staged |
| simplicity-1 | the next smaller design unrefused (minor) | accepted — §Lens self-report simplicity refuses router-only in part and cuts the evolve bullet |
| simplicity-2 | four pointer copies plus the hard line (minor) | accepted — one full pointer in the hard line, routes as short pointers at it |
| simplicity-3 | the seen-red list is heavy (minor) | accepted in part — fewer pins, one mutation per pin group; the realistic mutations testing-1 asked for stay |
| testing-1 | four pins without a mutation; all deletions (minor) | accepted — §Surface 4 seen-red: one per remaining pin, two realistic mistakes added |
| testing-2 | the check step and "the same way" unpinned (minor) | superseded — the check step is gone (C2); route 2's pointer sentence is pinned in its slice |
| testing-3 | three error paths unnamed (minor) | accepted — §Lens self-report testing names them with owners |
| testing-4 | the bare `R5` pin (minor) | accepted — §Surface 3 pins the full clause per row |

outcome: converged (round 1)
