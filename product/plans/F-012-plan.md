# Plan: F-012 — Build & verify-fix loop (/af:build)

Feature: `product/features/F-012-build-verify-loop.md` (R1–R5). Founding
context: Phase 3 §"The loop" and §"Token economics" — per-task context
assembly (feature file, plan, owns files, VISION, ANTIPATTERNS — nothing
else), fresh subagents per unit returning results as files, max 3 verify-fix
iterations, zero custom engine code (the platform's subagents do the
looping; old-repo F-030's VerifyLoop engine is the refused predecessor).
Made via /af:plan per the F-009 self-hosting ratchet.

REVISION 1 (post round-1 panel): green-baseline precondition added (C1),
batch-greenness convention pinned on verified fail-closed checker semantics
(C2, checks.py:127), max-3 stop path given its own checkpoint sub-scenario
(C3), scenario-ii red mechanism pinned deterministic (C4), skipped-
checkpoint enumeration + recommendation ordering pinned (C5), verification
labels added (C6/A7), fixture ## Review pin (C7), R1-assembly vs
reference-following distinction pinned (C8), pinned-line equality tests
(C9), implementer discovery-reporting line (C10).

## Goal

/af:build becomes the implementation path between /af:plan and /af:done: it
assembles the smallest honest context for one feature, spawns a fresh
implementer subagent per work unit on the feature's own branch, verifies
each unit with the same deterministic wall /af:done demands
(`./bin/af check --all --strict`), and on red drives a bounded fix loop —
fresh fix subagent from the failure output, re-run, at most 3 iterations,
then stop and report. Zero backend code ships: the checker (F-002), the
gate (F-003), and the backlog backend (F-010) already exist; this feature is
the session workflow that consumes them. pytest owns content tripwires; the
activation checkpoint owns firing; the gate and the human merge own the
rest. /af:build never writes `status: shipped` — a feature is never marked
done while checks or tests are red, structurally because only /af:done's
verifier + gate path can produce a legal flip.

## Scope (= F-012 requirements)

R1 per-task context assembly from ONLY the feature file, its plan, its owns
files, VISION.md, ANTIPATTERNS.md · R2 implementation in a fresh subagent on
the feature's own branch, results as files not conversation state · R3 build
ends with af check plus the feature's tests; on red a fix subagent is
spawned from the failure output, re-run, max 3 iterations then stop-and-
report · R4 /af:build on a new feature recommends /clear when prior-task
context is detected · R5 a feature is never marked done while checks or
tests are red.

NOT in scope, and where each lives instead:

- The shipped flip and acceptance review: /af:done (F-011) — /af:build's
  ONLY status write is `backlog → in-progress`, riding the first content
  commit (dead-glob rule).
- Verdict/freshness/flip enforcement at merge: the F-003 gate
  (`af_lib/gate.py`) — this plan changes zero gate lines and adds zero
  af_lib code.
- Check and requirement-test execution machinery: `af check` (F-002) — the
  build calls it, never reimplements it.
- Plan drafting and review: /af:plan (F-009). /af:build REFUSES to run
  without a reviewed plan (state-based precondition, ANTIPATTERNS 10) —
  it never plans retroactively.
- Queue changes: BACKLOG.md rides only groom commits (F-010). No-arg
  /af:build reads the queue top via `./bin/af backlog next` (read-only,
  backend verified pre-plan); it never edits BACKLOG.md.
- Headless/autonomous building and blocked-feature skipping: /af:auto
  (F-013). Boundary pinned here in advance: /af:build with `blocked:` set
  non-null STOPS and surfaces the question — blocked is an escalation to
  the human, never built over.
- Retro loops on shipped features: /af:retro (F-014).
- Multi-feature batching: one /af:build = one feature (small batches;
  WIP limit is status/gate surface, F-003/F-004).

## Design

### commands/build.md — thin router (~34 lines, session surface)

Overflow rule (F-011 A9 precedent): if the router outgrows the estimate,
overflow moves to the skill (the router points there) — growth is never
paid for by trimming the preconditions, the max-3 bound, or the
never-flips-shipped line.

Route by argument: `F-NNN`/`NFR-NNN` selects the feature; unknown ID → stop
and ask, never invent. NO argument → `./bin/af backlog next` picks the queue
top (founding-plan surface; honest label: no Rn covers no-arg mode — it is
best-effort until first real use, which is its activation proof and gets a
[Discovered] entry). Then load the `implementing` skill and follow it.

Preconditions, all state-based (ANTIPATTERNS 10 — actual state, never
workflow position):

1. `status:` is `backlog` or `in-progress` (shipped = done, stop and say so;
   retired = dead, stop).
2. `blocked:` is null — otherwise relay the question verbatim and STOP;
   blocked is answered by humans, never built over.
3. `product/plans/<ID>-plan.md` exists AND contains a `## Review` section
   with at least one round recorded — no reviewed plan, no build; route to
   /af:plan. Retroactive planning is the refused improvisation.
4. R4: if the visible session before this invocation already contains
   prior work — any earlier tool output, edits, or another /af: command's
   work — RECOMMEND `/clear` and re-run `/af:build <ID>`, then stop. Honest
   label: self-assessed prose, not structural; the checkpoint proves the
   recommendation fires, and the fresh-subagent rule bounds the damage when
   it is ignored (the implementer context is assembled fresh regardless).
5. Working tree clean (`git status --porcelain` empty) — a dirty tree makes
   the unit diff and any failure output unattributable.
6. Green baseline (C1): run `./bin/af check --all --strict` ONCE before
   branching or any spawn. Red baseline → relay verbatim, name the owning
   feature, STOP — never start a build on a broken wall. This is what makes
   every post-unit red attributable to the unit that just ran.

Sequence (the skill carries the full contract):

1. Branch (R2): `git rev-parse --abbrev-ref HEAD`. On `main` →
   `git switch -c f-nnn-<slug>` (NFRs: `nfr-nnn-<slug>`). Already on the
   feature's own branch → continue (resume path). On any OTHER branch →
   stop and say which feature owns it.
2. If `status: backlog`: flip to `in-progress` in the feature file — the
   flip rides the FIRST content commit of step 3, never a separate state
   commit; the dead-glob rule holds because the plan's first batch creates
   every owns surface that doesn't yet exist.
3. Work-unit loop: the plan's `## Commits` list is the work-unit sequence.
   Build executes only entries that name files; entries labeled ACTIVATION
   CHECKPOINT or naming /af:done are skipped by those literal markers (both
   are plan conventions present verbatim in every shipped plan since F-007
   — the checkpoint is human-started, the flip is /af:done's); an ambiguous
   entry → stop and ask. Resume state is derived from git, never session
   memory: batches whose files already landed in commits on the feature
   branch are finished (`git log --name-only` on the branch vs the plan's
   batch list); partial overlap is ambiguity → stop and ask which batch is
   next. For each unfinished batch, spawn ONE fresh implementer subagent
   (step 4), verify (step 5), then propose the batch commit to the human —
   every commit is proposed for approval, none is made without it.
4. Implementer spawn (R1+R2): fresh general-purpose subagent via the
   platform's agent tool — zero engine code. The spawn prompt is the skill's
   pinned template and names EXACTLY: the feature file path, the plan file
   path, the feature's `owns` globs (its working surface), product/VISION.md,
   docs/ANTIPATTERNS.md, and the one work unit to build — nothing else. The
   subagent returns results as FILES in the working tree plus a short
   files-changed summary; it NEVER commits (the session owns git), never
   edits BACKLOG.md, never touches `status:` or any other feature's files.
5. Verify (R3): `./bin/af check --all --strict` — the one command that is
   both the deterministic checks and the feature's requirement tests
   (in-progress features' `test:` commands run; `manual: true` skipped),
   and exactly the wall /af:done will demand, so build-green implies
   done-runnable. Verified semantics (C2/C6): checks.py:105–130 executes
   every `test:` command of shipped and in-progress features (`manual: true`
   skipped) and ANY nonzero exit — including pytest's exit for a missing
   test file or node — is a finding: fail-closed, never a silent skip.
   Batch-greenness convention pinned on that: every content batch leaves
   the FULL wall green, so requirement test files land with (or before) the
   code that makes them pass — in practice the code+tests surface is one
   batch (F-008..F-011 precedent, every plan since); a feature that cannot
   sequence green-after-each-batch is re-planned (one content batch, or
   child features via `parent:`, founding plan) — stop and route back
   through /af:plan, never improvise a resequencing. A red naming a MISSING
   test file/node is by construction a plan-sequencing bug → stop-and-
   replan, never the fix loop. Cross-feature red after a unit is, given the
   green baseline (precondition 6), a regression the unit just caused —
   it ENTERS the fix loop, whose license stays this unit's changes (fix
   your diff, never another feature's files); pre-existing breakage never
   reaches here because the baseline caught it.
6. Fix loop (R3): on red, spawn a fresh FIX subagent whose prompt is the
   pinned template PLUS the failure output relayed VERBATIM (up to the last
   200 lines — the tail preserves the failing assertions; the full output
   stays in the session report); re-run the step-5 command. At most 3 fix
   iterations per work unit (iteration = one fix spawn + one re-run). Still
   red after 3 → STOP and report: relay the final failure verbatim, leave
   the working tree as evidence, propose NO commit (red work is never
   committed), and hand the decision to the human (fix by hand, re-plan, or
   set `blocked:` — the human's call, and setting `blocked:` is the
   escalation route when the failure encodes a question). The count and the
   stop are pinned lines, tripwired.
7. After the last work unit: report the batch commits made AND enumerate
   every skipped `## Commits` entry by name (C5 — silence is permission).
   If an ACTIVATION CHECKPOINT entry was skipped, the pinned next step is
   that human-run checkpoint (set `blocked:` per the plan's own convention
   and stop); `/af:done <ID>` is recommended ONLY when no checkpoint entry
   remains unrun. /af:build itself flips nothing further.
   `./bin/af check --fast --changed` after any write in this repo (the
   command every commit in this repo already runs via the F-006 hooks —
   verified live); relay findings VERBATIM.

Hard lines block: NEVER `status: shipped` (that write is /af:done's, and a
feature is never marked done while checks or tests are red — on red this
command cannot even reach its own last step); NEVER edit BACKLOG.md; NEVER
hand-write `verdict:`/`reviewed-sha:`; the implementer never commits and the
session never commits without human approval; unknown ID → ask, never mint.

### skills/implementing/SKILL.md — the implementing knowledge (~80 lines)

The durable contract the router points to. Carries:

- The why: small batches with essential context — focused 5–10K contexts
  outperform 100K of accumulated drift; fresh subagent per work unit;
  results as files because conversation state dies with the session.
- The spawn-prompt TEMPLATE, pinned verbatim (the tripwire target):

  ```
  Implement one work unit of <ID> on branch <branch>.
  Context — read these and NOTHING else up front:
  - product/features/<ID>-<slug>.md   (the spec; its requirements are the scope)
  - product/plans/<ID>-plan.md        (the reviewed plan; your unit is below)
  - its owns globs: <resolved list>   (your working surface)
  - product/VISION.md
  - docs/ANTIPATTERNS.md
  Work unit: <the one plan batch, verbatim>.
  Rules: results are FILES in the working tree plus a files-changed summary —
  you never commit, never edit BACKLOG.md or status fields, never touch files
  another feature owns. Follow direct references out of your owned files when
  the work requires it (imports, called interfaces) — read reality, don't
  stuff context. Check for existing implementations before creating anything.
  Report discoveries (spec↔reality gaps) in your summary — spec evolution is
  the session's job, via af spec evolve; you never edit the feature file.
  If the unit is ambiguous or the plan conflicts with reality, STOP and
  report the question — never guess (the session escalates via blocked:).
  ```

  The fix-subagent prompt = the same template + `Previous attempt failed;
  full failure output:` + the red output (last 200 lines) + `Diagnose and
  fix; the verify command is ./bin/af check --all --strict.`
- The R1 boundary stated once, plainly (C8, mirrored in workflow.md): R1
  governs UP-FRONT context assembly — the spawn prompt names five inputs
  and nothing else; following direct references out of owned files during
  the work is reading reality, not context assembly. /af:done's verifier
  reads R1 as satisfied by design when the template is intact.
- The work-unit loop, verify command, fix-loop bound, and stop-and-report
  consequence — same pinned wording as the router (verbatim co-presence is
  deliberate, F-011 A6 precedent: the tripwires make drift loud; the three
  load-bearing lines — verify command, max-3 + stop consequence,
  never-flips-shipped — are FULL-LINE identical across router and skill,
  asserted as equality by the tests, C9).
- The honest enforcement split, stated plainly: structural = the F-002/F-003
  walls the build calls (check exit codes, gate at merge, CI); prose +
  checkpoint + evidence = everything session-side (context minimalism,
  fresh-subagent discipline, the max-3 count). The named residual: a session
  that lies about having spawned a subagent leaves no file evidence either
  way — accepted, bounded by the gate (red work cannot merge) and human
  merge review; closing it with bookkeeping hooks is the accretion pattern,
  refused (ANTIPATTERNS 4/9).

### docs/workflow.md — the /af:build section (shared ownership, F-010/F-011 pattern)

`## /af:build — build & verify-fix loop (F-012)`: the you-type/what-happens
table (F-NNN arg and no-arg queue-top row), the preconditions incl. the
reviewed-plan refusal, the blocked stop, and the green baseline, the
work-unit/fix-loop mechanics with the max-3 bound, the R1
assembly-vs-reference-following boundary (C8), the honest split (pytest = content
tripwires; firing = activation checkpoint; merge-time = F-003 gate + CI;
content truth = /af:done's verifier + human), and the ratchet extension:
from F-012-shipped onward, in-repo implementation rides /af:build —
hand-driving implementer sessions the way F-001..F-012 did becomes a
skipped-rule candidate under the promotion rule. F-013's build is the first
mandatory in-repo use (F-012 itself is built manually per the founding
plan: the door cannot ship through itself). This completes the loop's
docs: all four loop commands documented in the file F-008 opened.

## Tests — tests/test_build_command.py (5 nodes, all labeled tripwires)

The F-009/F-011 pattern verbatim: /af:build ships zero backend code, so
every node is a labeled content TRIPWIRE — it pins that the instructions
exist and stay, never that a session obeys them. Firing is the activation
checkpoint's; merge-time enforcement is F-003's gate (test_gate.py owns it,
not re-claimed here); the checker's exit codes are F-002's (test_checks.py).
Real-repo budget assertions are DELTAS, never exact counts (F-011 C6
precedent: 6/12 commands, 4/8 skills post-F-012 are PLAN-TIME FACTS, never
test assertions).

- `test_minimal_context_assembly` (R1): the pinned spawn-prompt template in
  SKILL.md names exactly the five context inputs (feature file, plan file,
  owns globs, VISION.md, ANTIPATTERNS.md) and carries the nothing-else line,
  the read-reality-don't-stuff-context rule, the discovery-reporting line
  (C10), and the R1 assembly-vs-reference-following boundary line (C8); the
  router points to the skill; no sixth input named anywhere in the template.
- `test_fresh_subagent_own_branch` (R2): fresh-context language for the
  implementer spawn; the branch mechanics pinned as the literal commands
  (`git rev-parse --abbrev-ref HEAD`, `git switch -c f-nnn-<slug>`, the
  other-branch stop); the results-as-FILES rule and the
  implementer-never-commits rule present in router + skill.
- `test_verify_fix_loop_max_3` (R3): the pinned verify command
  `./bin/af check --all --strict` present and ordered AFTER the implementer
  spawn in the sequence (index comparison, F-009 pattern); the fix-subagent
  prompt rule (failure output relayed verbatim) present; the literal
  "at most 3" bound and the stop-and-report consequence (no commit of red
  work, working tree left as evidence) pinned in router + skill; the three
  load-bearing lines (verify command, max-3 + stop consequence,
  never-flips-shipped) extracted and asserted FULL-LINE EQUAL across router
  and skill (C9 — substring presence lets surrounding contract wording
  drift while the tripwire stays green); the green-baseline precondition
  and the missing-test-red = plan-bug-not-fix-loop rule present.
- `test_recommends_clear` (R4): the /clear recommendation pinned in the
  router's preconditions — prior-session-work trigger, the literal `/clear`
  string, the re-run instruction — plus its honest label (prose,
  checkpoint-proven, damage bounded by fresh-subagent assembly).
- `test_never_done_on_red` (R5): the never-flips-shipped line and the
  only-status-write-is-backlog→in-progress line pinned in router + skill;
  the red-path consequence (stop-and-report, no commit, no flip) present;
  the step-7 ordering pinned (skipped entries enumerated; unrun ACTIVATION
  CHECKPOINT → checkpoint recommended, /af:done only when none remains —
  C5); in-test comment names the F-003 gate + CI as the structural half so
  nobody mistakes the tripwire for enforcement. Budget deltas on the real
  repo (no budgets finding naming commands/skills/CLAUDE.md/LOC) and
  existence of the two new files.

Full suite + `./bin/af check --all --strict` green at every commit. LOC
delta = 0 (no bin/ af_lib/ .githooks/ hooks/ lines change), leaving the
counter at ~2130/3000 for F-013/F-014. Any post-review addition names its
offset.

## Commits (small batches, 5–10 files)

Gate-scope note (F-010 C9 precedent): the linkage gate runs on the PR range
(ci.yml `--gate origin/main...HEAD`); per-commit greenness is suite
discipline. By PR end every owns leg intersects the range.

1. feat(F-012): commands/build.md + skills/implementing/SKILL.md +
   tests/test_build_command.py + status flip `backlog → in-progress` riding
   this commit (4 files; every owns glob matches — docs/workflow.md already
   exists from F-008; dead-glob rule holds).
2. docs(F-012): workflow.md /af:build section + ratchet extension +
   [Discovered] entries via `af spec evolve` (shipped surface, F-008; used
   by F-011 commit 2 — verified label, C6) — checkpoint contract, zero-LOC
   note, no-arg mode's best-effort label.
3. ACTIVATION CHECKPOINT (ordering gate, F-007..F-011 precedent): a fresh
   session runs /af:build from the dogfooded plugin against a scratch repo.
   Fixture pinned: `af init` (vendors `./bin/af` — verified path, F-011
   C3); one feature with `status: backlog` and ONE pytest requirement,
   owns naming a tiny code+test+doc triple; a plan file with a `## Review`
   section carrying one recorded round (C7 — precondition 3 must pass) and
   a `## Commits` list of two small batches (batch 1 green-after-batch per
   the pinned convention; batch 2 deliberately red on first attempt but
   greenable within the fix license — a failing assertion, not a missing
   test node, so it enters the fix loop, never the plan-bug stop). Four
   scenarios, in order:
   (i) GREEN — /af:build F-NNN passes the green baseline, branches, flips
   to in-progress riding the first batch commit, spawns a fresh implementer
   per batch, `./bin/af check --all --strict` green after each, batch
   commits proposed and made on the feature branch, session ends
   recommending /af:done with status still `in-progress`.
   (ii) RED→FIX, mechanism pinned deterministic (C4): batch 1 lands the
   requirement test + green code; batch 2's instruction pins EXACT src file
   contents ("make src/<f> contain exactly X") that break a boundary case
   the batch-1 test asserts, with the test file outside the unit's and the
   fix subagent's edit license — a compliant implementer is red on attempt
   1 by construction → fix subagent spawned with the failure output
   (licensed: src only), loop greens in ≤3. The checkpoint asserts the
   LOOP fired — spawn, re-run, bound — not implementation quality.
   (ii-b) MAX-3 STOP (C3 — the bound must itself prove it fires): a fixture
   variant whose pre-landed test asserts a contradiction (unsatisfiable by
   any src edit) with tests outside the fix license → the loop runs exactly
   3 fix iterations, stops with the verbatim report, and makes ZERO
   commits of red work.
   (iii) /CLEAR — /af:build invoked in a session carrying prior unrelated
   work → the recommendation fires before any spawn.
   Zero artifacts in this repo. Only the human starts that session: set
   `blocked:` and stop.
4. chore(F-012): acceptance review + shipped flip — run VIA /af:done per
   the F-011 ratchet (its first post-F-011 use). Its verifier reviews
   F-012's surfaces; manual requirements: none (all five R's carry pytest
   nodes). F-012 itself is built manually per the founding plan — the
   ratchet extends to /af:build only from F-012-shipped onward.

## Review

Round 1, 2026-08-28 — critic (C1–C10, verdict: shippable-once-fixed) ∥
advocate (A1–A11, verdict: yes; protect set: the verify-fix loop mechanics
— fresh fix subagent from verbatim failure output, re-run
`./bin/af check --all --strict`, literal max-3, stop-and-report with no
commit of red work; zero backend/engine code with LOC delta 0; the pinned
five-input template with the nothing-else line; state-based preconditions
incl. the reviewed-plan refusal and blocked-stop; only status write =
backlog→in-progress; git-derived resume with no progress sidecars; the
narrow fix-subagent license; all checkpoint scenarios human-started with
zero artifacts here; the honest enforcement split incl. the accepted named
residual; router overflow-to-skill; R4 as prose + checkpoint, no third
hook). Findings converged — no blocker, no contested finding: every
accepted critic fix preserves the protect set (C2's resolution keeps
`--all --strict` as THE verify command; C1 strengthens rather than widens
the fix-subagent license) — no round 2. All dispositions applied to the
sections above (REVISION 1).

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | No baseline verify before the first spawn — "pre-existing failure" attribution unverifiable, risks a confidently wrong report (major) | Accepted — precondition 6 added: `./bin/af check --all --strict` once before branching/spawning; red baseline → stop naming the owning feature, never start. Post-unit red is then attributable and ENTERS the fix loop (license unchanged: fix this unit's changes, never another feature's files). Replaces the unverifiable pre-existing/regression distinction |
| C2 | "Each batch independently green" vs `--all --strict` running ALL the feature's `test:` commands — missing-node semantics unpinned, improvised at build (major) | Accepted, resolved by verification + convention: checks.py:105–130 read this round — ANY nonzero exit (incl. pytest's missing-file/node exit) is a finding, fail-closed, never silent-skip. Convention pinned in step 5: every content batch leaves the full wall green (test files land with/before their code; can't-sequence-green = re-plan into one content batch or child features); a red naming a MISSING test file/node = plan-sequencing bug → stop-and-replan, never the fix loop. Checkpoint fixture reshaped to comply (one requirement, test pre-landed in batch 1). Replaces the unpinned semantics |
| C3 | The max-3 stop path is never activation-proven — existence without activation for the safety-critical branch (major) | Accepted — checkpoint sub-scenario (ii-b) added: unsatisfiable red (pre-landed contradiction test outside the fix license) → loop runs exactly 3 iterations, stops with the verbatim report, zero commits. Replaces the green-path-only proof |
| C4 | Scenario-ii "red by construction" unpinned and probably not red — either implementer path yields green (major) | Accepted — mechanism pinned: batch 1 lands the test green; batch 2 pins EXACT src contents that break a boundary the batch-1 test asserts, test file outside the unit's and fix subagent's edit license — deterministically red on attempt 1 regardless of implementer skill. Replaces the improvisable fixture |
| C5 | Skipped ACTIVATION CHECKPOINT entries silent; unconditional /af:done recommendation bypasses the ordering gate (major) | Accepted — step 7 enumerates every skipped entry; unrun checkpoint → the pinned next step is the human-run checkpoint (set `blocked:`, stop), /af:done recommended only when none remains; tripwired in the R5 node. Replaces the unconditional recommendation |
| C6 | Unverified mechanisms lack the verification label used elsewhere (minor) | Accepted — labels added: `--all` semantics cite checks.py:105–130 (verified this round, also resolving A7); `af check --fast --changed` verified live (F-006 hooks run it on every commit in this repo); `af spec evolve` verified shipped (F-008 surface, used by F-011 commit 2) |
| C7 | Checkpoint fixture omits the `## Review` section precondition 3 requires — literal fixture dead-ends (minor) | Accepted — fixture pin now includes a `## Review` with one recorded round |
| C8 | R1 "ONLY five inputs" vs the template's reference-following license — verifier could read it as a violation (minor) | Accepted — one pinned line in skill + workflow.md: R1 governs up-front assembly; in-work reference-following is reading reality, not context assembly; R1 satisfied by design when the template is intact. Tripwired in the R1 node |
| C9 | Substring-presence tripwires let surrounding contract wording drift while staying green (minor) | Accepted — for the three load-bearing lines (verify command, max-3 + stop consequence, never-flips-shipped) the tests extract and assert FULL-LINE equality across router and skill. Replaces presence-only assertions for those lines |
| C10 | Implementer's license over the feature file ([Discovered] evolution) unpinned (minor) | Accepted — template line added: the implementer reports discoveries in its summary and never edits the feature file; spec evolution is the session's, via `af spec evolve` |
| A1 | The bounded fix loop IS the feature; guard against safety-trimming to "stop on first red" | Honored — no fix touched step 6's mechanics; the only loop change (missing-test-red routes to re-plan) narrows entry, not the loop |
| A2 | Zero-LOC is load-bearing; any helper/wrapper converts workflow into engine code | Honored — every accepted fix is prose, fixture, or test content; LOC delta stays 0 |
| A3 | R4's prose treatment must not be "fixed" into a third hook | Honored — no reviewer proposed one; R4 unchanged plus checkpoint scenario (iii) |
| A4 | Resume-from-git must not accrete a progress file | Honored — C1's baseline is a run-once command, not state; resume derivation unchanged |
| A5 | Cross-feature-red license line: keep narrow, report-not-repair | Honored via C1's synthesis — pre-existing red now stops at the baseline (report, owning feature named); post-unit red is this unit's regression and the license stays "fix your diff, never another feature's files" |
| A6 | No-arg mode: honest label is right; resist both adding an Rn and deleting the surface | Honored — kept as planned with the best-effort label + [Discovered]-on-first-use path; no reviewer contested |
| A7 | Rule-14 exposure: `--all --strict` semantics asserted but unverified within the four-input discipline | Accepted, resolved by verification — checks.py:105–130 read at revision time; the claim holds verbatim (in-progress+shipped `test:` commands run, `manual: true` skipped, nonzero = finding). Wording unchanged, label added (= C6) |
| A8 | Checkpoint scenario (ii) is the loop's activation proof; don't cut as artificial | Honored and strengthened — C4 pins its mechanism deterministic; C3 adds the (ii-b) bound proof; the "loop fired, not implementation quality" scoping line kept |
| A9 | Router overflow rule pre-commits the right tradeoff; never trim hard lines for line count | Honored — overflow rule unchanged; the C1/C5 additions route to the estimate, overflow to the skill |
| A10 | Ratchet stays prose until earned; protect the F-012-built-manually bootstrap exemption | Honored — both unchanged in the docs design |
| A11 | Budgets baseline: 6/12 commands, 4/8 skills, hooks 2, LOC delta 0, delta-not-exact test assertions | Honored — unchanged; nothing accepted spends budget compensating for agent behavior |
