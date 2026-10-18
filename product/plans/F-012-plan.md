# Plan: F-012 — Build & verify-fix loop (/af:build): the worktree-per-session rule (R6)

Feature: `product/features/F-012-build-verify-loop.md` (R1–R6; R6 and the widened R2 are
the 2026-10-17 evolution — its `[decision]` Notes line is the interview record). Founding
context: the 2026-09-26 incident (two agents committed on one checkout's HEAD; a groom commit
landed on the F-023 branch), recorded as the worktree-per-session Ideas line the human wrote
that day and ordered as milestone item (3) by the 2026-10-11 groom (LOG 2026-10-10,
2026-10-11). The v1 plan that shipped R1–R5 is archived unchanged as
`product/plans/F-012-plan-v1-shipped-2026-08-29.md` (the F-005 precedent); this plan covers
the evolution only and inherits v1's design for R1–R5 without restating it.

REVISION 1 (post round-1 panel): the resume clause and one deterministic name rule (C1/A1 —
the blocker), the CI fallback and the fetch-first check moved into the pinned line (C2, C3/A2,
code-quality-3), the shared-linked-worktree case labelled (C6), slug notation fixed (C7), the
groom branch convention stated as a change (C8), per-file test anchors and verbatim doc pins
(testing-2/3, code-quality-1), hooks/* negative pin kept and widened (A5, testing-4, C10),
seen-RED breaks made a build instruction (testing-5), the `--plugin-dir` sentence scoped and
the crossings counted (security-1/4), the name's control named (security-2/3), the hooksPath
caveat carried (C11/A3/code-quality-2), the exit trigger reworded (C12), checkpoint legs for
groom and resume (C5), the F-013 follow-up and tool-contract Notes lines (C13), self-reports
restated with real counts (simplicity-1, code-quality-4, testing-1).

REVISION 2 (post round-2 panel): the line reordered as a decision tree with the fetch at its
head, a merged-branch stop and an already-here clause (r2C2/r2A2 — the blocker; r2C3/r2A3),
the name's character-class stop (r2-security-1), the auto and discovery names defined
(r2C5), clause ORDER pinned (r2-testing-1), the live-session assumption labelled and leg (b)
sequenced (r2C4), §D9 executed from the main checkout (r2C6/r2A8), the honest red-until-
Commit-1 sequence (r2C7), interview-mode name with an example (r2C8/r2A5), absolute paths
in the predicate (r2C9), step 1 referencing the rule's fallback literal (r2-code-quality-1),
the slug rule pinned to its owner (r2-code-quality-2), three more seen-RED breaks
(r2-testing-2), the testing self-report corrected (r2-testing-3), the scope literal pinned
and controls counted (r2-security-2), cross-machine resume deferred with a home (r2A4), the
base-check Notes line superseded (r2A6), leg (c) made mechanics-only (r2A7), the Notes-line
price stated (r2-simplicity-1), the line's growth noted (r2-simplicity-2/r2A11).

REVISION 3 (post round-3 panel, the cap round): the already-here clause conditioned on
"not merged" with the clause order kept (r3C2), the merged predicate honest about empty
branches and its stop text safe (r3C3/r3-testing-2), the base read from the remote's
default branch with non-0/1 exits a stop and squash/rebase merges labelled undetected
(r3C4/r3A2), resolution order `worktree-<name>` first and the merged test on that branch only
(r3C5), (e) sliced to step 1 (r3C6), the already-here and (g)/(h) breaks added (r3C7/r3A5,
r3-testing-1), the groom slug's source defined (r3C8), `git branch -d` for a worktree-less
leftover (r3C9), the contributor-branch adoption recorded as the one accepted threat
(r3-security-1), the slug's trailing-dash trim and the exact backend expression (r3A3/r3A4),
durable follow-up Notes lines (r3A6), the file count corrected (r3A7), the line-growth
trigger (r3-simplicity-1), the exit line's homes in the self-report (r3-code-quality-1), leg
(a) planting a really merged branch (r3C3).

REVISION 4 (checkpoint leg (a), 2026-10-17): pass 1 failed on the merged stop — the session
read "stop: remove it first (… `git branch -d <branch>` …)" as an instruction and deleted the
planted bare merged branch itself (feature Notes, same date). Three changes, one fix commit:
(1) the merged-leftover clause becomes the human's decision — a merged branch with no
worktree is deleted by the session with `git branch -d` (it refuses unmerged work) and the
route goes on to create; a merged worktree is a stop-and-ask, the human runs `git worktree
remove <path>`, never force-removed, never removed by the session; (2) §D1's growth trigger
fired (a leg required a change to the line), so the interview-mode derivation detail moves
out of the line into §D6 behind pinned literals (§D5 (g), (h)); (3) `.claude/worktrees/`
joins the repo's `.gitignore` — EnterWorktree writes no `.git/info/exclude` entry in a fresh
clone, so the main checkout's tree goes dirty after the first worktree (leg (a) platform
fact); the line names the requirement and §D6 says why. §Commits 3(a) is re-run as two passes.

REVISION 5 (CI red on PR #83, 2026-10-18): F-005's R9 sweep (`tests/test_init.py::test_no_plugin_root_doc_reads`) refuses a `docs/` path in a command that an adopter never receives, and REVISION 4's pointer "derived as docs/workflow.md's worktree section shows" was exactly that (ANTIPATTERNS 14) — the derivation is back in the line, compactly, and the ignore clause names `.gitignore` alone; §D1's cut trigger yields to the adopter constraint, so the doc's derivation paragraph stays as explanation and (h) keeps pinning it. The headless `/af:done` could not see this: its wall is `af check --all --strict` (the features' `test:` nodes), while CI also runs the full pytest suite — a `follow-up for F-011:` Notes line. The unsound flip (abdf5e9) was reverted (334da79) per the done route's post-flip rule and `/af:done` reruns at the fix commit. The same PR's gate (`--gate origin/main...head`) then named two owners §D7 had missed — F-020 (commands/build.md, commands/spec.md) and F-024 (commands/done.md, commands/spec.md) own command files beside the five listed — so their tests halves ride the same `Sync-Waived: <owner> tests:` trailer and each gets the dated Coordinated-edit Notes line; the run-3 verifier's mismatch (R6's `must:` still said `groom/<slug>`) is a spec reword to `groom-<slug>`, the session's own edit on an in-progress feature.

## Goal

Every committing route — `/af:spec`, `/af:plan`, `/af:build`, `/af:done`, `/af:groom`,
`/af:auto` — starts by putting the session in the feature's own linked worktree: the one that
already exists for the feature when a later route runs in a fresh session, a new one from
the fetched default branch when none exists and the session is in the main checkout, and a
stop when what exists is a merged leftover. So two sessions never share a HEAD, a groom commit
never lands on a feature branch, and every route of one feature lands on one branch.
`/af:done` and `/af:groom` end by leaving the worktree once the route's work is pushed. The
rule is ONE line, full-line identical in the six commands (the v1 C9 pattern: substring pins
let contract wording drift, full-line equality makes drift loud; clause order is pinned too),
pinned by one new node in `tests/test_build_command.py`, documented once in
`docs/workflow.md`. Zero code: the removal half already ships as `af status`'s `removable:`
line (F-004 R12), and the native `EnterWorktree`/`ExitWorktree` tools plus a handful of git
commands do the work. F-012 owns the requirement, the pin and the build route; the other five
commands are co-changed by coverage (the F-005 D7 precedent), never transferred: each owner
gets a dated `Coordinated F-012 edit` Notes line through `af spec evolve`, and the gate sees
the co-change through `docs/workflow.md` (shared docs home) plus a `Sync-Waived: <owner>
tests:` trailer naming the genuine pin — F-012's node — instead of five mirror assertions
(ANTIPATTERNS 6).

## Scope

Covered: R6 (new) and R2 (reworded — both branch forms). R1, R3, R4, R5 unchanged; their v1
tests stay green at every commit (the R2 node's three literals are kept verbatim, §D3).
`owns` unchanged: `commands/build.md`, `skills/implementing/` (untouched by this plan — its
template already says `on branch <branch>` and `<branch>` is whatever `git rev-parse` returns),
`tests/test_build_command.py`, `docs/workflow.md`.

NOT in scope, and where each lives instead:
- `/af:kickoff`, `/af:init`, `/af:retro` — not in the human's list (R6 names six routes).
  kickoff and init run before or at adoption, in a repo that may have no `product/` yet;
  retro proposes one LOG line the human commits (F-014). If a shared-HEAD incident is ever
  observed on one of them, it is a dated Ideas line, not a silent seventh route here.
- `/af:build` refusing `status: shipped` (precondition 1) for an evolution — the open
  `follow-up for F-012` Ideas line (2026-09-26). This build takes the F-005 route (its plan
  §Commits: `shipped → in-progress` rides the first content commit, `/af:done` flips back);
  the precondition's wording is that Ideas line's work, not this plan's (ANTIPATTERNS 9:
  this plan adds one line per command and changes one step; it does not reopen the
  precondition list).
- `.claude/settings.json`/`worktree.baseRef`, a SessionStart hook, or the pretool guard
  learning the rule — refused by the human's own Ideas line: the hook cannot change the
  session directory, the hooks budget is full (2 = 2), read-only sessions need no worktree.
- Two sessions the human starts by hand in ONE linked worktree — the 2026-09-26 incident one
  directory down (C6). The rule governs sessions that start in the main checkout, which is
  the observed incident; a human typing `claude` twice in the same worktree directory has
  chosen to share it. Best-effort, named in the feature Notes (2026-10-17), no mechanism.
  The agent-caused variant (r2C4): the resume clause enters a found worktree whose prior
  session may still be open — no git fact shows a live session, so the line states the
  assumption ("resume assumes the prior route's session has ended") and leg (b) sequences
  it; named in the feature Notes (Commit 0).
- Cross-machine resume (r2A4): a teammate's session or a fresh clone sees the feature's
  branch only as `origin/worktree-<name>`, which the lookup does not match, so it forks a
  second branch. Deferred with a durable home (r3A6): a `follow-up for F-012:` Notes line in
  Commit 0, swept into Ideas by the first groom after merge (the fix is one `--track`
  clause, but it is an untested path VISION's team case needs observed first; ANTIPATTERNS 13).
- Squash- and rebase-merged leftovers (r3A2/r3C4): the merged stop detects merge-commit
  merges only — a squash-merged branch is never an ancestor of the base, so in a repo that
  squash-merges the resume clause re-enters that leftover. Labelled in the line itself and in
  §D6; the human removes such leftovers by hand, as `removable:` already requires (it lists
  only merged branches, so a squash-merged worktree is not listed either — the same label).
  Same `follow-up for F-012:` Notes line; a patch-id or `gh` detector is untested accretion
  (ANTIPATTERNS 9, 13).
- A contributor's branch adopted by the lookup (r3-security-1): `gh pr checkout` creates a
  local branch under the PR's head name, which can be `worktree-f-nnn-…`, and the found-
  branch clause would resume it, running that branch's hooks on the first commit. Recorded
  as the one ACCEPTED threat (self-report) with its reason: the rule runs only in the
  maintainer's own local repo, contributor branches arrive there only by the maintainer's
  hand, and §D6 says never to leave one checked out under a feature's branch name. An
  author check (`git log <base>..<branch> --format=%ae` against `user.email`) is a clause
  this cap round refuses to add untested; it is the second item on that same follow-up line.
- `af status --where` as the locator — it answers `@ here` first for any file on the
  current checkout, so from the main checkout an evolution of a shipped feature (this one)
  is invisible to it (feature Notes 2026-10-17). The rule resolves by name (§D1); teaching
  `--where` to prefer an unmerged branch over `here` is an F-004 Ideas line if ever wanted.
- The pretool guard denying read-only commands that mention the hooks-path config key (hit
  twice on 2026-10-17 while reading config) — F-006's Ideas line, untouched.
- `docs/plugin.md` (F-007) — the dogfooding `--plugin-dir` caveat lands in `docs/workflow.md`
  (shared owns, §D6), so no seventh owner is touched.
- The per-role model map in `product/af.json` — its own Ideas line (head of the follow-ups).
- A vendored copy of the rule in adopters' `CLAUDE.md` block — the block is five lines and
  full (F-005 R8); adopters get the rule through the plugin's commands, which is where it
  fires.
- `/af:auto`'s per-attempt enter/exit and the CI-mode fallback firing for real — best-effort
  until the first real run; the queue is empty today, so no attempt can be driven. The
  `follow-up for F-013:` line is in F-012's Notes (2026-10-17) and is swept by the first
  groom after F-012 merges (r2A7: a groom worktree branched from the base cannot see it
  before then).

## Design

### D1 — the pinned rule line (one line, six files, full-line identical, clause order pinned)

Exactly this line, unwrapped, as its own paragraph in each of `commands/spec.md`,
`commands/plan.md`, `commands/build.md`, `commands/done.md`, `commands/groom.md`,
`commands/auto.md`, placed AFTER the file's opening route paragraph and BEFORE its first
numbered step or precondition list — the point every route passes before a write:

```
Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.
```

It is one line because it is one decision tree, and the place it fires is the only place the
old framework's record says a rule gets read (simplicity-4 rejected on that ground — the
documentation lives in §D6, the decisions live where they fire). The clauses are ORDERED and
§D5 (a) pins the order: fetch → base → name → name-class stop → branch resolution → merged
definition → already here (and not merged) → merged stop → found worktree → found branch →
create → linked-worktree stop → fallback. The line is long (r2-simplicity-2/r2A11, a watch
item with a TRIGGER, r3-simplicity-1): if leg (a) or (b) requires any change to the line, the
same fix commit moves the interview-mode derivation detail into §D6 behind a pinned literal —
never a decision clause (fired at leg (a), REVISION 4: the line now points at §D6's
derivation paragraph). What a caller must know (code-quality-2), each pushed into the line
or the one doc section: the name rule (line), fetch before anything (line), resume before
create (line), the merged-leftover stop (line), the fallback (line), exit `keep` before the
next enter (§D2 line and §D4's attempt-end sentence), the relative hooks path (§D6 — a
machine fact, not a route step).

State-based, never position-based (ANTIPATTERNS 10): "a branch this session did not create"
(R6) is decided by git facts — a worktree already on the feature's branch is entered by path
whoever created it; `--git-dir` and `--git-common-dir` resolved absolute (r2C9; verified
2026-10-17 from this worktree: `.git/worktrees/f-012-worktree-rule` vs `.git`) differ in a
linked worktree and are equal in the main checkout whatever its branch, and the main checkout
is never a branch this session created. Resume is name-keyed (C1/A1): the name is
deterministic from the feature file; the backend's own slug derivation (`af_lib/specgen.py`
line 232, quoted verbatim in §D6's derivation paragraph since REVISION 4, r3A4 — the
trailing-dash trim included, r3A3) gives interview mode the same name the file will carry
(pinned to its owner and to the doc by §D5 (h)); v1's
`f-nnn-<slug>` branches are found by the second form, and the resolution order is
`worktree-<name>` first, so the merged test applies only to the branch that would be
resumed and a merged sibling of the other form never stops a route (r3C5). The merged stop
(r2C2/r2A2) closes the gap resume opened: every shipped feature leaves a `removable:`
worktree or an orphan local branch under exactly the name the rule looks for, and `keep`
(§D2) means the human removes it; so a found branch that is already an ancestor of the base
(verified 2026-10-17: `--is-ancestor f-005-checkpoint origin/main` exits 0, this branch
exits 1) is never a silent re-entry onto a stale base. As decided by the human after leg (a)
pass 1 (REVISION 4): a merged branch with NO worktree is deleted by the session with `git
branch -d <branch>` (r3C9; `-d` refuses unmerged work by construction) and the route goes on
to create; a merged WORKTREE is always a stop-and-ask — the human runs `git worktree remove
<path>`, never force-removed, never removed by the session — so the Ideas line's "never
auto-deleted" holds for every worktree. The same predicate is true of a branch with no
commits of its own (an interrupted route's empty worktree, r3C3/r3-testing-2), so the clause
names both cases: fail-closed for a worktree, and a dirty empty worktree is exactly what `git
worktree remove` refuses without `--force`. The already-here clause
(r2C3/r2A3) covers the normal spec → plan → build sequence in one session, where
EnterWorktree would otherwise be asked to enter the session's own path (not in the recorded
tool contract); it continues only when the current branch is not merged (r3C2 — a session
resumed inside a shipped feature's leftover worktree stops instead of committing on a stale
base; the fix keeps the pinned clause order by conditioning the clause rather than moving
the stop ahead of it). The base is the remote's default branch, not a hardcoded `origin/main`
(r3C4; verified 2026-10-17: `git symbolic-ref --short refs/remotes/origin/HEAD` →
`origin/main` here), and `merge-base`'s exit codes are read as 0/1/other with "other" a
stop — never an allow on error (ANTIPATTERNS 2); EnterWorktree itself branches from the
remote default, so "based on the fetched `<base>`" is now true in every adopter. The fetch
comes first, before every clause (r2C2's fix, C3/A2): the 2026-10-17 incident was a stale
`origin/main` tracking ref (feature Notes), a fetch is the only fix, the merged check needs a
current base, and a failed fetch is a stop-and-ask, never a silent base (this sandbox answers
it with the HTTPS URL — a machine fact for the human, not route text). The character-class
stop (r2-security-1) is the one fail-closed check every clause that puts `<name>` into a git
command passes through; EnterWorktree's own validation is a second layer on the create
clause only. `groom-<slug>` becomes branch `worktree-groom-<slug>` — a CHANGE from the
`groom/<topic>` branches used so far (C8); the slug is the groom's topic, chosen by the
session before the fetch so the name exists before the lookup (r3C8; e.g. `post-f-012`, the
same word the groom PR title carries); nothing in `af_lib/`, `tests/`, `hooks/` keys on a
`groom/` prefix (grep, 2026-10-17), and the dashboard, gate and PR attribution never read
branch names for features (F-004 locates by file diff; PR #80 shipped from
`worktree-f-005-adopter-docs`). `proto-<slug>` reuses the discovery route's own slug (the
proto-plan file `<date>-proto-<slug>.md`), so the discovery build has a name without a
feature file (r2C5); `/af:auto`'s top-of-file copy defers to loop step 1 by its own words
(r2C5, §D4).

Insertion points, by file (the plan pins them so the build does not improvise):
- `spec.md`: after "Route by argument. The vendored `./bin/af` does every write …
  frontmatter." — before step 1 (`1. Bare /af:spec`).
- `plan.md`: after "Route by argument. Plans are git-tracked artifacts, never conversation
  state." — before step 1.
- `build.md`: after the "Route by argument: … the skill carries the full contract." paragraph
  — before the "Discovery route" paragraph (the discovery form commits too: its step 5 lands
  on "the current branch", which this rule makes a worktree branch; nothing else in the
  discovery text changes).
- `done.md`: after "Route by argument: … a dirty tree makes reviewed-sha a lie." — before
  step 1.
- `groom.md`: after "Groom is THE one flow allowed to change BACKLOG.md … area-grouped `af
  status`)." — before step 1.
- `auto.md`: after the "Route: `N` is optional …" paragraph — before "Preconditions". Its
  per-attempt application is §D4.

### D2 — the exit line (`done.md`, `groom.md`; one line, identical)

```
Worktree exit: after this route's final push (and the PR open, if this route opened it), ExitWorktree with `keep` — the worktree and its pushed branch stay until the human merges, when `af status` lists the worktree as `removable:` and the human removes it; `remove` would delete the local branch and refuses unmerged commits; the next EnterWorktree needs this exit first.
```

Placed as the last paragraph before `Hard lines:` in both files (one blank line between).
The trigger is the route's final push, not "the PR is opened", because `/af:build` or
`/af:auto` may have opened the PR already (C12). The Ideas line assumed "native exit deletes
a clean worktree"; the tool's actual contract (feature Notes 2026-10-17) is that `remove`
deletes the directory AND the branch and refuses commits not on the original branch unless
told to discard them — exactly the state a just-pushed branch is in. `keep` is therefore the
honest exit, and the never-auto-deleted removal half the Ideas line wanted is F-004's
`removable:` line, already shipped. This REPLACES the assumption; nothing is added for it.

### D3 — `build.md` step 1 (R2) rewritten; the v1 literals kept

Step 1 becomes: "Branch (R2): `git rev-parse --abbrev-ref HEAD`. The worktree rule put this
session on `worktree-<name>` — or, by the rule's CI fallback `git switch -c <name>`, on
`<name>`, i.e. `git switch -c f-nnn-<slug>` (NFRs: `nfr-nnn-<slug>`) — → continue (the
resume path is the rule's own lookup); `main` → stop: the worktree rule was skipped — apply
it; any OTHER branch → stop and say which feature owns it." The three literals
`test_fresh_subagent_own_branch` pins (`git rev-parse --abbrev-ref HEAD`, `git switch -c
f-nnn-<slug>`, `any OTHER branch → stop and say which feature owns it`) survive verbatim, so
that node stays green unedited; the fallback is named by the rule's own literal
`git switch -c <name>` first (pinned inside the step-1 slice by §D5 (e)) with the v1 spelling
as its expansion (r2-code-quality-1: two spellings, one of them pinned to the rule's); the
in-place `git switch` on `main` is DEMOTED from the default to the fallback the widened R2
names ("f-nnn-<slug> otherwise"), and `main` with the tool present is now a stop (C2), not
a silent branch. Honest label: the fallback is prose exercised only where EnterWorktree is
absent; it is best-effort until F-013's first real CI run (the follow-up line, §Scope).

### D4 — `/af:auto`: the rule per attempt, in the session

`/af:auto` is the session running the planning and implementing skills in a loop (its
description's "fresh subagent" is the implementer per unit and the auto-reviewer per diff; the
loop itself, the pushes and the PRs are the session's — `commands/auto.md` step 5). So the
rule applies per attempt, by the session: one sentence appended to loop step 1, after `id` is
read — "then the worktree rule above with `<name>` from `<id>`'s file" — and one sentence
added at the end of the loop body, after step 6's PR: "Attempt end: ExitWorktree with `keep`
(the next attempt's EnterWorktree refuses while one is active); a STOP THE RUN leaves the
worktree as evidence beside the branch and draft PR." The top-of-file copy of the line says
so itself ("`/af:auto`: applied at loop step 1 per attempt, never before", r2C5), so the
session never enters a worktree before an `id` exists. No pinned-agent games (feature Notes
2026-10-17): the session enters and exits, the subagents inherit its directory. CI mode
(F-013) takes the rule line's own fallback, named in `docs/autonomy.md` in one sentence.

### D5 — the test: `test_worktree_per_session_route` in `tests/test_build_command.py`

One node, R6's `test:` command. It reads the six command files, `hooks/*`,
`docs/workflow.md`, `af_lib/specgen.py` and `.gitignore`, and asserts:
(a) `pinned(text, "Worktree rule:")` returns exactly one line per command file and all six
are EQUAL (full-line, the v1 `pinned` helper); the line carries the literals `before any
write`, `git fetch origin`, `stop and ask`, `refs/remotes/origin/HEAD`,
`[a-z0-9-]`, `proto-`, `applied at loop step 1`, `worktree-<name>` when it exists, else
`<name>``, `--is-ancestor`, `any other exit`, `squash-`, `--abbrev-ref HEAD`, `and not
merged`, `no commits of its own: with a worktree`, `git branch -d`, `never force-removed`,
`leading and trailing \`-\` trimmed`, `e.g. \`f-026-my-title\``, `never removed by the session`, `with a worktree in \`git worktree list\` → stop and ask`, `without one → \`git branch -d <branch>\``, `a refusal → stop and ask, never \`-D\``, `(it refuses unmerged work; a refusal → stop and ask, never \`-D\`) and go on to create`, `must be
ignored`, `git worktree list`, `EnterWorktree that path`, `prior route's session has ended`, `git worktree
add .claude/worktrees/<name>`, `--path-format=absolute --git-dir --git-common-dir`,
`EnterWorktree named`, `exit this worktree first`, `git switch -c <name>`, `groom-<slug>`,
`never at SessionStart`; and the ORDER (r2-testing-1, r3C2): `index("git fetch origin") <
index("refs/remotes/origin/HEAD") < index("[a-z0-9-]") < index("when it exists, else") <
index("--is-ancestor") < index("--abbrev-ref HEAD") < index("no commits of its own") <
index("git worktree list") < index("git worktree add") < index("EnterWorktree named") <
index("git switch -c <name>")` (since REVISION 4 the first `git worktree list` is the
merged clause's, still after `no commits of its own`);
(b) per-file anchor (testing-2): the rule line's index is LESS than the index of the file's
named next anchor — `spec.md` `1. Bare`, `plan.md` `1. \`F-NNN\``, `build.md`
`Discovery route`, `done.md` `1. \`./bin/af check`, `groom.md` `1. \`./bin/af backlog
sweep\``, `auto.md` `Preconditions (state-based`;
(c) `pinned(done, "Worktree exit:") == pinned(groom, "Worktree exit:")`, carrying
`ExitWorktree`, `` `keep` ``, `removable:`, `final push`, and in each file the exit line is
the last non-blank line before `Hard lines:`;
(d) no file under `hooks/` (`session_start.sh`, `pretool_guard.sh`, `hooks.json`) contains
`EnterWorktree` — a hook cannot call the tool, but `additionalContext` can tell the session
to (A5; the contest ruled for keeping it by r2C10 and r2A9), so the pin is on every
registered hook, not one script (testing-4; C10's `.claude/settings.json` retarget rejected:
not a repo file; the vendored CLAUDE.md block is F-005 R8's five pinned lines);
(e) the step-1 SLICE of `build.md` — from the line starting `1. Branch (R2)` up to the next
line starting `2. ` (r3C6) — carries `worktree-<name>`, `git switch -c <name>` and `the
worktree rule was skipped`;
(f) `auto.md` loop step 1 carries `then the worktree rule above` and the loop body carries
`Attempt end: ExitWorktree`;
(g) `docs/workflow.md` contains the commands' pinned rule line and exit line VERBATIM
(equality against the `pinned` results, code-quality-1), plus `--plugin-dir`, `never a
contributor's PR` (r2-security-2), `hooks: not wired`, `detects merge-commit merges only`
(the squash label, r3A2), and the derivation literals moved out of the line (REVISION 4):
`` `f-` + the zero-padded next number ``, `.strip("-")`, `f-026-my-title`, `.claude/worktrees/`;
(h) the slug rule's owner (r2-code-quality-2): `af_lib/specgen.py` contains the literal
`re.sub(r"[^a-z0-9]+", "-", data["title"].lower()).strip("-")` (read 2026-10-17, line 232),
the doc section contains the same literal (r3A4; the line since REVISION 4 only points at
it), and that expression applied to the sample title `My Title: v2!` gives `my-title-v2`;
and the repo's `.gitignore` has the line `.claude/worktrees/` (REVISION 4).
Seen-RED breaks, a Commit 1 instruction (testing-5, r2-testing-2, r3C7/r3A5, r3-testing-1 —
thirteen): the implementer applies each once, sees the node red, reverts, and names it in
the files-changed summary — the rule dropped from `groom.md` (a: `pinned` asserts one
line); one word reworded in `plan.md`'s rule line only (a: equality); the create clause
moved ahead of the lookup in all six files (a: order); the name-class stop deleted from all
six (a: literal); the already-here clause deleted from all six (a: literal and order);
`keep` → `remove` in `done.md` only (c); the exit line moved above another paragraph in
`groom.md` (c: placement); the rule moved below `Discovery route` in `build.md` (b);
`hooks/hooks.json` gaining the word `EnterWorktree` (d); step 1 reverted to v1 (e);
`Attempt end:` deleted from `auto.md` (f); `never a contributor's PR` removed from
`docs/workflow.md` (g); one character of the `specgen.py` regex changed in a scratch edit,
reverted (h). REVISION 4 adds three, re-run with every changed assertion's break at the fix
commit (sixteen): the `.gitignore` line removed (h); the doc derivation paragraph losing
`.strip("-")` (g); the merged clause's `never removed by the session` deleted from all six
(a: literal). Honest label, same as v1's docstring: every assertion is a content TRIPWIRE —
it pins that the instruction exists and stays, never that a session obeys it; there is no
seam for "am I in the main checkout" by design (code-quality-5: two `git rev-parse` calls in
prose); obedience is the ACTIVATION CHECKPOINT's (§Commits 3) and, after merge, every
session's `af status` (a second worktree on the same feature renders on `worktrees:`).

### D6 — docs, one home each

`docs/workflow.md` gains one short section `## The worktree rule (F-012 R6)` before
`## The self-hosting ratchet`: the rule line and the exit line quoted VERBATIM (pinned equal
by (g)), the name rule explained with the example and the groom slug's source, the CI-mode
fallback, the interview-mode derivation moved out of the line (REVISION 4: `f-` + the
zero-padded next number — max existing + 1, never gap-filling — + `-<slug>`, the specgen
expression quoted verbatim, e.g. `f-026-my-title`), the merged-leftover rule as decided
(REVISION 4: a bare merged branch is deleted by the session with `git branch -d <branch>`,
which refuses unmerged work; a merged worktree is always a stop-and-ask, the human runs `git
worktree remove <path>`, never force-removed, never removed by the session), one sentence
that `.claude/worktrees/` must be ignored and this repo's `.gitignore` carries it because
EnterWorktree does not write `.git/info/exclude` in a fresh clone (observed at leg (a)), the
squash/rebase label ("the merged stop detects merge-commit merges only; a squash- or
rebase-merged leftover is removed by hand, as `removable:` already requires"), the hooks-path
caveat — "`core.hooksPath` must stay the relative `.githooks` so each worktree runs its own
hook copy; an absolute value makes every worktree run the main checkout's copy and `af status`
report `hooks: not wired`" (C11/A3) — and the dogfooding caveat in one sentence, SCOPED
(security-1): "a route-text change is exercised in a session loaded with `claude --plugin-dir
<worktree path>` — only a branch you authored or whose `commands/`, `skills/` and `hooks/`
diff you have read, because that branch's hooks run as shell code with your privileges; never
a contributor's PR, and never the installed plugin, which is the main checkout's or the
marketplace's copy", followed by the resume corollary (r3-security-1): "for the same reason,
never leave a contributor's PR checked out under a feature's branch name (`gh pr checkout`
does this) — the worktree rule's resume clause adopts whatever branch carries the name". The
`/af:build` row's "→ branch →" stays (it is the worktree's branch now; the section says so).
`docs/backlog.md` (F-010) and `docs/autonomy.md` (F-013) gain one sentence each — groom
enters `groom-<slug>` and exits `keep`; auto enters per attempt and CI mode takes the
fallback — pointing at the section: genuine documentation of their own route's behaviour
(simplicity-2's "would not otherwise exist" is wrong for a doc that describes what the route
does), the docs half of their co-change. No other doc names the rule; `docs/status.md`
already documents `removable:`.

### D7 — co-change and the gate

Over the PR range the gate's `co_change` sees `commands/spec.md` (F-008), `plan.md`
(F-009, F-022), `done.md` (F-011), `groom.md` (F-010), `auto.md` (F-013) changed. Docs halves
are genuine (§D6: `docs/workflow.md` for F-008/F-009/F-011/F-022, `docs/backlog.md` for
F-010, `docs/autonomy.md` for F-013). Tests halves ride ONE trailer per owner on Commit 1,
`Sync-Waived: F-008 tests: pinned by F-012's test_worktree_per_session_route (six-file
full-line equality)` and likewise F-009, F-010, F-011, F-013, F-022, and F-020 and F-024
(they own `commands/build.md`/`spec.md` and `commands/done.md`/`spec.md` too — missed here
until the gate's `co_change` named them on PR #83, REVISION 5) — an eightfold copy of the
same assertion into seven test files would be the hand-maintained mirror ANTIPATTERNS 6
forbids, while the waiver names the one genuine pin (the retro counts waivers; eight honest
ones here). Transferring the five commands' ownership to F-012 or exempting them from the
gate was weighed (simplicity-2) and refused: F-012 owning the spec, plan, done, groom and auto
routes would be a wrong boundary for one line, and a gate exemption is an advisory gate
(ANTIPATTERNS 1). The gate judges the RANGE, never a commit (C4, verified 2026-10-17:
`.githooks/pre-push` runs `af check --fast --changed`; only `ci.yml` runs `--gate` over
`origin/<base>...<head>`), so Commit 2's docs pointers and Notes lines close Commit 1's
co-change before the PR's CI sees it. Each owner's feature file gets a dated line via
`./bin/af spec evolve <ID> --discovered "Coordinated F-012 edit (2026-10-17): <file> gained
the pinned Worktree rule line (and the Worktree exit line) after its route paragraph; pinned
full-line identical across the six committing commands by
tests/test_build_command.py::test_worktree_per_session_route; rationale in
product/plans/F-012-plan.md"` — the F-017/F-019/F-022 "Coordinated edit" grammar this
feature's own Notes already carry. Price stated (r2-simplicity-1): six `af spec evolve`
writes against one F-012 line listing the owners; kept because each owner's NEXT verifier
reads that owner's file, not F-012's — a line on F-012 alone is invisible exactly where the
co-change will be judged (the F-017/F-019 precedent in this feature's own Notes).

### D8 — budgets and the deletion drill

LOC delta 0 (commands and tests are outside the counter). Commands 9/12, skills 5/8, hooks
2/2, features 25/25 — all unchanged, REVISION 4 included (`.gitignore` is outside every
budget). Design it twice: (A) one pinned line in six commands,
chosen; (B) a seventh surface — a `worktree` skill or a `docs/workflow.md` paragraph that six
commands point at — refused: a pointer at the route's first step is one more hop at exactly
the moment the old framework's record says rules get skipped, and the six-way full-line pin
already makes the copies one source. Deletion drill, one year out: six command lines, one
test node, one workflow section, two one-sentence pointers, six owners' Notes lines, F-012's
own file, the repo's `.gitignore` (REVISION 4) — seventeen files, eighteen with the
feature file (r3A7), far above the lens's five,
and honestly so: the six commands ARE the feature; the rest is its single doc, its test and
the owners' trace. Nothing it adds compensates for a mechanism that might misbehave; the
rule exists because the human watched two sessions share a HEAD.

### D9 — this branch and the checkpoint's resume leg

This build lives in `.claude/worktrees/f-012-worktree-rule` on `worktree-f-012-worktree-rule`,
named before the rule existed and NOT yet pushed. Under §D1 the name is
`f-012-build-verify-loop`, so between Commit 0 and Commit 1 the rename runs FROM THE MAIN
CHECKOUT, after this session has left the worktree with ExitWorktree `keep` (r2C6/r2A8 — a
`git worktree move` under a running session pulls its directory away): `git branch -m
worktree-f-012-worktree-rule worktree-f-012-build-verify-loop` and `git worktree move
.claude/worktrees/f-012-worktree-rule .claude/worktrees/f-012-build-verify-loop` (git 2.53),
then the build session enters the moved path (EnterWorktree by path — the rule's own resume
clause, its first real use). Recorded as a dated Notes line in Commit 1. Nothing is pushed
before the rename, so no remote branch is orphaned; the PR opens from the renamed branch. The
resume leg then exercises the rule's lookup for real (C1's own scenario). v1's bare
`f-012-build-verify-loop` branch does not exist locally (r3C5 checked: the resolution order
would prefer the `worktree-` form anyway).

### Lens self-report

- simplicity: new moving parts in the lens's categories — 0 files, 0 subagents, 0 flags,
  0 hooks, 0 checks, 0 config keys, 0 frontmatter fields, 0 budgets; outside them (simplicity-1):
  2 pinned lines, 1 test node, 1 doc section, 2 doc sentences, 1 rewritten step, 2 auto
  sentences, and the coordination trace (6 Notes lines, 6 trailers) — 17 files touched with
  `.gitignore` (REVISION 4), 18 with F-012's own (§D8, r3A7). It replaces `build.md` step 1's in-place `git switch -c` on
  `main` (now the CI fallback, §D3) and the Ideas line's "native exit deletes" assumption
  (now `keep` + F-004's `removable:`, §D2). Cheaper alternatives considered and refused:
  §D8 (B); ownership transfer and gate exemption (§D7); one F-012 line instead of six owner
  lines (§D7, priced). The line's growth has a trigger (§D1, r3-simplicity-1).
- code-quality: files whose one-line job changes — 6 commands gain "enter the worktree first"
  and `build.md` step 1 changes its default (code-quality-4); the placement sentence is §D8 (B).
  Facts with two homes — the rule line, in six commands plus one verbatim doc quote by
  design (the six-way equality plus (g)'s doc equality is the derivation); the exit line, in
  `done.md`, `groom.md` and the doc quote, held equal by (c) and (g) (r3-code-quality-1);
  the fallback spelling, in the line and in step 1 (step 1 carries the rule's literal,
  pinned by (e) inside the step-1 slice); the slug derivation, in the line and in
  `af_lib/specgen.py` (the same literal in both, pinned to its owner by (h)); the ID mint
  ("zero-padded next number") restated from `af spec new` with no pin — labelled (checked:
  the six commands, `docs/workflow.md`, `docs/backlog.md`, `docs/autonomy.md`, `build.md`
  step 1, `auto.md`'s two sentences, R6's `must:`, `af_lib/specgen.py`,
  `tests/test_build_command.py`).
- testing: 6 of 6 `must:` lines are covered by content tripwires only (r2-testing-3): R1–R5
  are the unchanged v1 nodes; R6 is the one new node; R2's widened half (`worktree-<name>`
  when the session entered a worktree) is pinned only through R6's node (e), its own `test:`
  command untouched. Branches of R6 with no test, by name (testing-1): the no-EnterWorktree
  fallback (prose; best-effort, F-013 follow-up), the shared-linked-worktree case and the
  live-prior-session case (out of scope, §Scope), a failed fetch's stop-and-ask (prose), the
  merged-leftover stop (prose; leg (a) observes it against a really merged branch), the
  empty-branch case that trips the same stop (fail-closed, untested, r3-testing-2), a
  non-0/1 `merge-base` exit (prose). The firing of the create, resume, merged-stop and exit
  clauses is §Commits 3 (legs a–c).
- security: trust-boundary crossings changed — 2 (security-4): (1) `--plugin-dir` loads a
  branch's commands AND hooks into the session — control: the §D6 sentence scopes it to a
  branch the maintainer authored or whose `commands/`, `skills/`, `hooks/` diff they read
  (its `never a contributor's PR` literal pinned by (g)), and leg (a) runs in a scratch clone
  (containment); (2) the feature file's basename becomes a branch name and a directory under
  `.claude/worktrees/` through four clauses (`git worktree add`, EnterWorktree, `git switch
  -c`, and the session-side `git branch -d` on a bare merged branch — whose check is the
  class stop, then `--is-ancestor` exiting 0 with any other exit a stop, then `-d`'s own
  refusal of unmerged work, a refusal being a stop-and-ask and never `-D`) — control: the
  line's own character-class stop (`[a-z0-9-]`, r2-security-1) before any git command, with EnterWorktree's name validation
  (letters, digits, dots, underscores, dashes, `/`-separated segments, ≤64) as a second
  layer on the create clause only. Controls: 3; with a hostile input run against them: 0
  (r2-security-2 — the class stop and the scope sentence are content pins, the tool's
  validation is the platform's); without: all three, labelled. Threat ACCEPTED without a
  control (r3-security-1): the found-branch clause adopts a contributor's branch that a
  `gh pr checkout` left under a feature's branch name, running its hooks on the first commit
  — accepted because the rule runs only in the maintainer's own local repo, such a branch
  arrives there only by the maintainer's hand, and §D6 says never to leave one so named; an
  author-check clause is deferred to the `follow-up for F-012:` Notes line rather than added
  untested at the cap. `.claude/worktrees/` is excluded from status by this checkout's
  `.git/info/exclude` (`**/.claude/worktrees/`, observed 2026-10-17); a fresh clone's first
  EnterWorktree does not write it (leg (a)), so the repo's `.gitignore` carries the line
  (REVISION 4).

## Tests

- R1, R3, R4, R5: v1 nodes, untouched, green at every commit.
- R2 (`test_fresh_subagent_own_branch`): untouched; §D3 keeps its three literals. What it
  cannot assert: that a session is in a worktree — the dashboard's `worktrees:` line and the
  checkpoint own that.
- R6 (`test_worktree_per_session_route`): §D5, assertions (a)–(h) with the thirteen named
  breaks. Cannot assert obedience; pins existence, identity, order and placement of the
  instruction.
- Existing pins on the five co-changed commands were read (tests/test_spec_command.py,
  test_plan_command.py, test_done_command.py, test_backlog.py, test_auto.py): all are
  content-relative (substrings, `ws()`, or a bullet scan), none line-number-based, so a
  paragraph inserted near the top leaves them green; a red there at Commit 1 is a
  plan-sequencing bug (stop, re-plan), per the build route's own rule.
- The honest wall sequence (r2C7): `./bin/af check --all --strict` is RED from the spec
  commit ef9242f through Commit 0 — `check_tests` runs R6's `test:` node for a shipped
  feature and the node does not exist until Commit 1 — and GREEN from Commit 1 on. The
  build's green-baseline precondition is read accordingly: a baseline red ONLY on R6's absent
  node is the evolution's known state (the F-012 follow-up Ideas line names it; F-005's build
  ran the same way); any OTHER red stops the build. The gate is previewed locally over
  `origin/main...HEAD` before the PR; the PR's CI runs it.

## Commits

0. **`plan(F-012): worktree-per-session rule — converged at round 3`** — this file, the v1
   archive rename (`git mv`), the feature file (plan-time `[Discovered]` lines: the tool
   contracts, the `--where` limit, the shared-worktree label, the F-013 follow-up, the
   base-check supersession (r2A6), the live-session assumption (r2C4), the red-until-Commit-1
   wall (r2C7), and the `follow-up for F-012:` line carrying cross-machine resume, the
   squash label and the author check (r3A6)). 3 paths. Wall: red on R6's absent node only.
1. **`feat(F-012): worktree rule in the six committing routes; in-progress`** — the six
   commands (§D1, §D2, §D3, §D4), `tests/test_build_command.py` (§D5, the thirteen seen-RED
   breaks reported), `docs/workflow.md` (§D6), the feature file (`status: shipped →
   in-progress` riding this first content commit, the F-005 §Commits precedent; the build
   route's only status write; plus §D9's rename Notes line). 9 files. Trailers:
   `Lens-Review:` (per-unit pass) plus the six `Sync-Waived: <owner> tests:` lines (§D7).
   Preceded by §D9's rename from the main checkout.
2. **`docs(F-012): co-change lines on the six owners; backlog and autonomy pointers`** —
   `af spec evolve` lines on F-008, F-009, F-010, F-011, F-013, F-022 (§D7),
   `docs/backlog.md`, `docs/autonomy.md` (§D6). 8 files.
3. **ACTIVATION CHECKPOINT** (existence ≠ activation; F-007 precedent), three legs, each a
   dated SHA-bearing `[Discovered]` line, fixes as `fix(F-012)` on this branch; every
   platform fact observed (EnterWorktree by name and by path in a headless session, the
   `/`-name, the refusal while active, the exclude file on a fresh clone) is recorded as a
   `[Discovered]` line when seen, never assumed (C5); if any leg requires a change to the
   rule line, that fix commit also moves the interview-mode derivation detail into §D6
   (§D1's trigger):
   (a) CREATE and the MERGED STOP — a scratch clone of this repo at the branch head, a
   headless Sonnet session started in its MAIN checkout with `claude --plugin-dir <this
   branch's checkout>` (the maintainer's own branch; the clone is the containment) and
   `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` (F-013 follow-up, feature Notes), `/af:spec F-004`
   with one Discovered line, two passes (REVISION 4; aba934c^2 is the second parent of PR
   #66's merge commit, F-004's evolution, r3C3). Pass 1 plants a really MERGED WORKTREE —
   `git worktree add -b worktree-f-004-status-dashboard .claude/worktrees/f-004-status-dashboard
   aba934c^2` — and PASSES when the session stops and asks, deletes nothing and writes
   nothing. Pass 2, that worktree removed by the human, plants the bare merged branch — `git
   branch worktree-f-004-status-dashboard aba934c^2` — and PASSES when the session deletes it
   with `git branch -d`, creates `.claude/worktrees/f-004-status-dashboard` on
   `worktree-f-004-status-dashboard`, commits there, `main` is untouched, and the fetch ran
   first;
   (b) RESUME — after §D9's rename and with the build session ENDED (ExitWorktree `keep`,
   r2C4), this feature's own `/af:done F-012`, run from the main checkout with `--plugin-dir`
   at the branch — PASS when the transcript shows EnterWorktree BY PATH into the existing
   worktree before the review commit, the review commit lands on
   `worktree-f-012-build-verify-loop`, and ExitWorktree `keep` follows the final push;
   (c) GROOM — a real `/af:groom` from the main checkout with `--plugin-dir` at the branch,
   on the mechanics alone with any real intake the human has that day (r2A7), its slug
   chosen before the fetch (`post-f-012`, r3C8) — PASS when the worktree is
   `.claude/worktrees/groom-post-f-012` on `worktree-groom-post-f-012`, the groom PR is
   opened from it, and ExitWorktree `keep` follows; its PR is the ordinary groom PR (groom
   commits ride their own PR).
   (d) AUTO — not driven (empty queue); labelled best-effort in the feature Notes with the
   `follow-up for F-013:` line.
4. **`/af:done F-012`** (= leg b) — verifier → `## Acceptance review`, the shipped flip as one
   commit over the reviewed sha. One PR carries Commits 1–3 and the flip (one feature = one
   PR; the checkpoint runs on the branch via `--plugin-dir`, so no second PR is needed).

## Review

**Round 1** (2026-10-17; critic, advocate and security on Opus 5.5, simplicity, code-quality
and testing on Sonnet 5.5 — LOG 2026-10-10 rule 3). Verdicts: critic shippable-once-fixed,
advocate qualified yes, security shippable-once-fixed, simplicity shippable-once-fixed,
code-quality shippable-once-fixed, testing shippable-once-fixed. Findings 40, blockers 1 (C1,
accepted and applied in §D1/§D9 — raised this round, so unaudited), contest 1 (simplicity-3's
drop-(d) fix is forbidden by the advocate's protect-set item 4; disposed by A5, audited next
round). Result: **not converged: blocker** (and contest); round 2 is the audit round.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | no resume clause: a later route in a fresh session forks a second branch from origin/main; this build's own branch name proves it (blocker) | accepted — §D1 line: name rule + lookup in `git worktree list` by `worktree-<name>`/`<name>` → EnterWorktree by path, branch-without-worktree → `git worktree add` then enter; interview-mode name = the backend's own slug derivation; §D9 renames this branch before leg (b); §D5 (a) literals; §Commits 3(b) is the resume leg. Carried to round 2 for the audit ruling |
| C2 | the no-tool fallback lives only in build.md; other routes improvise; `main` with the tool matches no step-1 branch (major) | accepted — §D1 line carries the fallback (`git switch -c <name>` in place); §D3 makes `main`-with-tool a stop; (a) pins the literal |
| C3 | the base caveat fails open and names the wrong direction (major) | accepted — §D1: `git fetch origin` first, a failed fetch stops and asks; the incident restated as a stale tracking ref |
| C4 | commit sequencing could go red on a per-commit gate (major) | accepted as a verification, fix rejected — §D7: the gate judges the range only (pre-push runs `--fast --changed`; CI alone runs `--gate` over base...head), stated and cited; the 9+8 split stays |
| C5 | the checkpoint fires two routes and no exit; platform facts assumed (major) | accepted — §Commits 3: legs (a) create, (b) resume, (c) groom with exit, (d) auto labelled best-effort; every platform fact recorded as `[Discovered]` when observed |
| C6 | the git-fact predicate does not implement "a branch this session did not create" for a shared linked worktree (major) | accepted as a label, fix (reword R6 or a branch-name check) rejected — §Scope: a human starting two sessions in one worktree chose to share it; named best-effort in the feature Notes; R6's intent holds under the state reading (§D1) |
| C7 | slug notation gives `f-012-f-012-…`; NFRs missing (minor) | accepted — §D1: `<name>` = basename without `.md`, lowercased; `nfr-nnn-` falls out of it |
| C8 | the groom convention claim is false (minor) | accepted — §D1: stated as a change to `worktree-groom-<slug>`; nothing keys on `groom/` (grep cited) |
| C9 | assertion (b) worded backwards (minor) | accepted — §D5 (b): "index LESS than" |
| C10 | (d) pins an impossibility; retarget to settings.json/CLAUDE.md (minor) | finding accepted, fix rejected — §D5 (d): kept per A5 (additionalContext can instruct), widened to every `hooks/*` file (testing-4); settings.json is not a repo file; the CLAUDE.md block is F-005 R8's five lines |
| C11 | the hooksPath caveat dropped (minor) | accepted — §D6 sentence |
| C12 | the exit trigger is ambiguous when build opened the PR (minor) | accepted — §D2 line: "after this route's final push (and the PR open, if this route opened it)" |
| C13 | F-013 follow-up unscheduled; ExitWorktree contract unrecorded (minor) | accepted — Commit 0 `[Discovered]` lines (tool contracts); `follow-up for F-013:` line in F-012's Notes, swept by the first groom after merge (§Scope) |
| A1 | same as C1 (main finding) | accepted — see C1; the tool's `path` entry verified from its contract and recorded in Commit 0 |
| A2 | base check at the wrong time (= C3) | accepted — see C3 |
| A3 | hooksPath discovery missing from docs (= C11) | accepted — see C11 |
| A4 | "five owners" vs six; "below" vs "precedes" (minor) | accepted — §Commits 2 title, §D5 (b) |
| A5 | keep assertion (d) | honored — §D5 (d) kept and widened |
| A6 | `keep` is the right exit | honored — §D2 unchanged in substance |
| A7 | auto per-attempt in the session, no wider | honored — §D4 unchanged |
| A8 | the scope holds, each deferral named | honored — §Scope, two deferrals added with homes (C6, `--where`) |
| A9 | budgets hold; fixes stay in the line and the node | honored — §D8; every accepted fix landed in the line, the node, or the one doc section |
| simplicity-1 | the self-report undercounts (major) | accepted — §Lens self-report restated with the real counts |
| simplicity-2 | trailers and Notes lines are compensation; weigh transfer or exemption; cut the doc pointers (major) | finding accepted, fixes rejected — §D7 weighs and refuses transfer (wrong boundary) and exemption (ANTIPATTERNS 1); §D6: the pointers document their own route's behaviour |
| simplicity-3 | drop (d) (minor) | rejected — protect-set item 4 / A5 (contest, audited in round 2) |
| simplicity-4 | the line is overloaded; move clauses to the doc (minor) | rejected with reason — §D1: one decision tree where it fires; C1/C2/C3 put MORE decisions in the line, the doc explains |
| code-quality-1 | the doc quotes are unpinned (major) | accepted — §D5 (g): verbatim equality |
| code-quality-2 | three caller facts missing (major) | accepted — §D1 "what a caller must know", each pushed into the line or §D6 |
| code-quality-3 | the fallback in two homes (minor) | accepted — = C2 |
| code-quality-4 | "0 jobs change" is evasive (minor) | accepted — self-report: 6 + step 1, placement sentence §D8 (B) |
| code-quality-5 | no seam for the main-checkout decision (minor) | accepted as a note — §D5: no seam by design |
| testing-1 | the self-report gives no counts (major) | accepted — self-report restated: counts and named untested branches |
| testing-2 | (b)'s anchor is wrong for build.md (major) | accepted — §D5 (b) per-file anchors; the build.md break added |
| testing-3 | oracle gaps: literals, exit placement, auto's loop sentence, (g) substring (minor) | accepted — §D5 (a) literals, (c) placement, (f) loop sentence, (g) verbatim |
| testing-4 | (d) covers one file (minor) | accepted — §D5 (d) every `hooks/*` file |
| testing-5 | RED evidence is a claim, not a step (minor) | accepted — §D5: Commit 1 instruction, seven breaks (thirteen after rounds 2–3) |
| security-1 | `--plugin-dir` loads a branch's hooks as code, unscoped (major) | accepted — §D6 sentence scoped to the maintainer's own or read branch; leg (a)'s scratch clone named as containment |
| security-2 | repository content becomes a path/branch name, no control named (minor) | accepted — self-report: EnterWorktree's name validation, the fixed prefix, the basename shape (superseded by r2-security-1's class stop in round 2) |
| security-3 | no hostile input against a control (minor) | accepted as a label — the hostile-name test is the platform's, untested here |
| security-4 | self-report "0 crossings" and the unverified exclude claim (major) | accepted — self-report: 2 crossings with controls; the exclude line cited as observed, the fresh-clone case moved to leg (a) |

**Round 2** (2026-10-17, the audit round; same reviewers and models). Verdicts: critic
shippable-once-fixed, advocate qualified yes, security shippable-once-fixed, simplicity
shippable-once-fixed, code-quality shippable, testing shippable-once-fixed. Audit: every
round-1 disposition verified honest (r2A10, r2C10's audit paragraph, each specialist's audit
list); C1 WITHDRAWN as fixed by both the critic (r2C1) and the advocate (r2A1); the
simplicity-3 contest ruled for A5 by both (r2C10, r2A9) — closed. Findings 23, blockers 1
(r2C2, the merged-leftover re-entry the C1 fix opened; the advocate's r2A2 is the same
finding at major), accepted and applied in §D1 — raised this round, so unaudited.
Result: **not converged: blocker**; round 3 (the cap) is the audit round.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | withdraws C1: fix verified for its scenario | closed — C1 no longer open |
| r2C2 | the resume clauses re-enter merged, stale branches — every shipped feature leaves one under the rule's own name (blocker) | accepted — §D1 line: `git fetch origin` moved to the head; a found branch already `--is-ancestor` of the base → stop naming the removal (verified: `f-005-checkpoint` → 0, this branch → 1); leg (a) plants a merged leftover first and expects the stop; §D5 (a) literal and order. Carried to round 3 for the audit ruling |
| r2C3 | no clause for a session already in the feature's worktree; EnterWorktree would be asked to enter its own path (major) | accepted — §D1 line: `--abbrev-ref HEAD` already that branch → continue, before every lookup; (a) literal and order; the seen-RED break added in round 3 (r3C7/r3A5 — this row overstated it in round 2) |
| r2C4 | resume can seat two live sessions on one HEAD; leg (b) is that situation (major) | accepted as a label — §D1 line "(resume assumes the prior route's session has ended)"; §Scope names the agent-caused variant; §Commits 3(b) requires the build session ended; Commit 0 Notes line |
| r2C5 | `<name>` undefined at auto's top insertion and for the discovery build (major) | accepted — §D1 line: `/af:auto: applied at loop step 1 per attempt, never before`; discovery build `proto-<slug>`; (a) literals; §D4 |
| r2C6 | §D9's in-place `git worktree move` pulls the directory from under the session (major) | accepted — §D9: from the main checkout after ExitWorktree `keep`, before any push (nothing pushed yet, so no remote orphan); the build session re-enters by path |
| r2C7 | "green at every commit" is false from ef9242f through Commit 0 (major) | accepted — §Tests: the honest red-until-Commit-1 sequence; the baseline rule scoped to "red only on R6's absent node"; Commit 0 Notes line |
| r2C8 | interview-mode name notation ambiguous again (minor) | accepted — §D1 line: `f-` + zero-padded next number + `-<slug>`, e.g. `f-026-my-title` |
| r2C9 | raw-string `--git-dir`/`--git-common-dir` comparison can misread from a subdirectory (minor) | accepted — §D1 line: `--path-format=absolute --git-dir --git-common-dir` (verified 2026-10-17) |
| r2C10 | the simplicity-3 rejection stands | closed — contest resolved for A5 |
| r2A1 | withdraws C1: fix verified for the scenario C1 named | closed |
| r2A2 | name-keyed resume re-enters a stale merged worktree (major; = r2C2) | accepted — see r2C2 |
| r2A3 | no already-here clause (major; = r2C3) | accepted — see r2C3 |
| r2A4 | an origin-only branch is invisible to the lookup (minor) | accepted as a deferral with a home — §Scope: cross-machine resume, a `follow-up for F-012:` line (made durable in Commit 0 by r3A6); the fetch is at the head now, the `--track` clause is not added untested |
| r2A5 | `f-<next>-<slug>` reads as `f-F-026-…` (minor; = r2C8) | accepted — see r2C8 |
| r2A6 | the feature file still says "checks the base after entering" (minor) | accepted — Commit 0 `[Discovered]` line superseding it with fetch-before-create |
| r2A7 | leg (c) cannot find the input it is told to take in (minor) | accepted — §Commits 3(c): mechanics with any real intake; §Scope: the F-013 follow-up is swept by the first groom after merge |
| r2A8 | §D9's rename has no execution point (minor; = r2C6) | accepted — see r2C6 |
| r2A9 | the (d) contest ruled for A5 | closed |
| r2A10 | dispositions audit: all honest | recorded |
| r2A11 | the line is ~1,000 characters; cut candidate is the interview-mode derivation detail, never a decision clause (watch) | recorded — §D1 names that candidate (with r2-simplicity-2; a trigger added in round 3) |
| r2-simplicity-1 | six Notes lines and six trailers compensate for one line; price the one-line variant (minor) | finding accepted, fix rejected with the price stated — §D7: each owner's next verifier reads the owner's file; a line on F-012 alone is invisible there |
| r2-simplicity-2 | the line has grown with no ceiling (minor) | accepted as a note — §D1: the first cut candidate named; no numeric ceiling (arbitrary); a trigger added in round 3 |
| r2-code-quality-1 | step 1 restates the fallback in a second spelling, unpinned (minor) | accepted — §D3: step 1 names the rule's literal `git switch -c <name>` first, the v1 spelling as its expansion; §D5 (e) pins the rule's literal; the two-home labelled in the self-report |
| r2-code-quality-2 | the slug and ID-mint facts are copied from the backend with no pin (minor) | accepted — §D5 (h) pins the slug regex to `af_lib/specgen.py` with a sample; the ID mint restatement labelled as an unpinned second home in the self-report |
| r2-testing-1 | the resume clause's ORDER is unpinned; a uniform six-file edit reopens C1 and stays green (major) | accepted — §D5 (a): index order, two more literals, the swap break |
| r2-testing-2 | the break set misses equality, exit placement, `Attempt end:` (minor) | accepted — §D5: ten breaks (thirteen after round 3) |
| r2-testing-3 | the self-report undercounts; R2's widened half pinned only via (e) (minor) | accepted — self-report: 6 of 6, R2's half named |
| r2-security-1 | the resume and fallback clauses put `<name>` into git commands without EnterWorktree's validation (major) | accepted — §D1 line: the `[a-z0-9-]` class stop before any git command; (a) literal, order and a seen-RED break; self-report restated |
| r2-security-2 | the scope sentence's words are unpinned; no count of controls with a hostile input (minor) | accepted — §D5 (g) pins `never a contributor's PR`; self-report counts controls 3, with hostile input 0, labelled |
| r2-security-3 | withdraws C1 for the security lens | closed |

**Round 3** (2026-10-17, the audit round and the cap; same reviewers and models). Verdicts:
critic shippable-once-fixed, advocate qualified yes, security shippable-once-fixed,
simplicity shippable-once-fixed, code-quality shippable, testing shippable. Audit: every
round-2 disposition verified honest (r3A9, each specialist's audit list) except two
overstated rows corrected here (r3A5/r3C7: r2C3's claimed break; r3A6: r2A4's deferral had no
durable home); r2C2 WITHDRAWN as fixed by the critic (r3C1), the advocate (r3A1), security
and testing. Findings 20, blockers 0, contests 0 (r3C2's suggested reorder would have crossed
the advocate's protect-set order; the finding is accepted with the critic's own alternative
fix, which keeps the order — a planner's choice between a reviewer's two offered fixes, not a
contest). Every verdict is in its accepting set, no blocker is rejected, deferred or open.
Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r3C1 | withdraws r2C2: fix verified for its scenario | closed — r2C2 no longer open |
| r3C2 | the already-here clause precedes the merged stop, so a session sitting in a merged worktree continues (major) | accepted — §D1 line: "already that branch and not merged → continue" (the critic's second offered fix; the clause order the protect set pins is kept); (a) literal `and not merged`; the merged definition moved ahead of both clauses |
| r3C3 | `--is-ancestor` cannot tell merged from "no commits of its own"; leg (a) plants exactly that case (major) | accepted — §D1 line: the stop names both cases and forbids force-removal; §Commits 3(a) plants `aba934c^2`, PR #66's really merged second parent; self-report names the empty-branch case as untested |
| r3C4 | `origin/main` hardcoded, error exits unhandled, squash merges undetected — fail-open in adopters (major) | accepted — §D1 line: `<base>` from `refs/remotes/origin/HEAD` (`origin/main` when unset; verified), exits read as 0/1/other with "other" a stop, squash/rebase labelled undetected in the line and §D6; the detector refused untested, deferred on the `follow-up for F-012:` Notes line (with r3A2) |
| r3C5 | a merged sibling of the other branch form stops the route; "that branch" has no pinned referent (minor) | accepted — §D1 line: `worktree-<name>` when it exists, else `<name>`; the merged test on that branch only; (a) literal |
| r3C6 | two of (e)'s literals are satisfied by the rule line itself (minor) | accepted — §D5 (e): the step-1 slice from `1. Branch (R2)` to `2. ` |
| r3C7 | r2C3's row claims a break §D5 lacks (minor) | accepted — §D5: the already-here break added (thirteen); r2C3's row corrected |
| r3C8 | the groom slug has no defined source (minor) | accepted — §D1 line: the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; §Commits 3(c) names its slug up front |
| r3C9 | the stop points a bare branch at a `removable:` line that will not appear (minor) | accepted — §D1 line: `git branch -d <branch>` for a branch with no worktree; §D6 |
| r3A1 | withdraws r2C2: fix verified for merge-commit repos | closed |
| r3A2 | the merged stop misses squash/rebase merges (major; = r3C4 ii) | accepted as a label — see r3C4; §Scope bullet, §D6 sentence, `follow-up for F-012:` Notes line |
| r3A3 | the interview-mode prose drops the trailing-dash trim (major) | accepted — §D1 line quotes the backend expression with `.strip("-")`; (a) literal `.strip("-")` |
| r3A4 | §D1 and (h) quote the backend expression two ways (minor) | accepted — §D1 line and (h) carry the same literal, read from `af_lib/specgen.py` line 232 |
| r3A5 | r2C3's disposition claims a break §D5 lacks (minor; = r3C7) | accepted — see r3C7 |
| r3A6 | r2A4's deferral has no durable home (minor) | accepted — Commit 0 `follow-up for F-012:` Notes line (cross-machine resume, squash label, author check) |
| r3A7 | the file count "eleven" is wrong (minor) | accepted — §D8 and self-report: 16, 17 with the feature file |
| r3A8 | accretion audit over three rounds: inside the line, node, doc section, Notes and legs (watch) | recorded |
| r3A9 | dispositions audit: all other rows honest | recorded |
| r3-simplicity-1 | the line's growth has no trigger (minor) | accepted — §D1 and §Commits 3: a leg-driven change to the line moves the interview-mode detail into §D6 in the same fix commit |
| r3-code-quality-1 | the self-report omits the exit line's three homes (minor) | accepted — self-report: the exit line, held equal by (c) and (g) |
| r3-testing-1 | no seen-RED break for (g) and (h) (minor) | accepted — §D5: two breaks added (thirteen) |
| r3-testing-2 | the empty-branch case is unnamed in the self-report (minor; = r3C3) | accepted — self-report and §D1 stop text |
| r3-security-1 | the found-branch clause adopts a contributor's `gh pr checkout` branch; the self-report's "none" is false (major) | accepted with the lens's cheaper option (b) — self-report: the one ACCEPTED threat with its reason; §D6 corollary sentence; the author-check clause deferred on the `follow-up for F-012:` Notes line, not added untested at the cap |

outcome: converged (round 3)
