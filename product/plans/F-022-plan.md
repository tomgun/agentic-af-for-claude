# Plan: F-022 — Plan-review consensus loop

Feature: `product/features/F-022-plan-review-consensus-loop.md`. Founding context: F-009's
two-step panel (round 2 only on a blocker or contested finding, "max 2 rounds — never a
round 3" as prose pinned by pytest) and the 2026-09-23 design brief
(`~/.claude-kipinateam/plans/now-that-our-plan-review-zazzy-toucan.md`, F-022 half), whose
user decisions are: rounds default 3, `--rounds N` up to 5, a stated convergence test, a
no-progress stop, a fail-closed rule for a missing verdict, and one closing line `/af:build`
can check. Predecessor evidence (era-bound, weigh don't obey): all-of convergence rule,
parse failure = not converged, max 3 then ESCALATED, "proceed with caveats" banned.

## Goal

Turn the panel's two hand-written steps into a bounded consensus loop with zero backend
code: `skills/planning/SKILL.md` defines CONVERGED, the audit-round rule, the no-progress
stop, the fail-closed panel, the `r<N>` finding prefix and the closing `outcome:` line;
`commands/plan.md` documents `--rounds N` (default 3, ceiling 5); `commands/build.md`
precondition 3 requires the literal `outcome: converged`. F-009's R4 is evolved in place
(coordinated cross-feature edit, F-016 precedent); every "max 2 rounds / never a round 3 /
round 2" cap wording is swept from CLAUDE.md, commands/, skills/ and docs/. Truth
ownership is the F-009 split, unchanged: pytest pins the instructions as content tripwires
and never claims a session obeys them; the activation checkpoint (R4) proves the loop
fires; the verifier — told, by one new bullet in its agent file, to check the plan's
`## Review` — and the human merge own whether a real synthesis converged honestly.

## Scope

Covered: R1 (consensus loop contract), R2 (`--rounds`, fresh re-spawn with audit, cap
escalation, wording sweep), R3 (`outcome:` line + build precondition 3), R4 (manual
activation checkpoint).

NOT in scope, and where each lives instead:

- Specialist lens reviewers joining the convergence test — F-023 (its verdicts enter the
  accepting sets this feature defines; the skill names "critic, persona reviewers and any
  later specialist reviewer" as the users of the critic's vocabulary — the reviewer class
  that exists today is `--panel` personas).
- A deterministic `af check` parse of the `outcome:` line — VISION's promotion rule:
  promoted only on observed abuse (a plan built without the line, or a hand-written
  `converged` over a standing reject). Text-tier now; the LOG entry names the trigger.
- Round-count statistics for `/af:retro` (`grep -h "^outcome:" product/plans/*-plan.md`) —
  BACKLOG Ideas intake via `/af:groom`, not this PR (NEVER edit BACKLOG.md here).
- Changes to `agents/critic.md` / `agents/advocate.md` — their verdict vocabularies are
  the accepting sets' source; the R1 test asserts the skill's tokens against the agent
  files so the two cannot drift apart silently (C5). Blocker rulings in audit rounds are
  expressed as ordinary findings (C6), so the agents' "findings then one verdict line"
  output contract is untouched.
- `/af:kickoff`'s "one round, never a round 2" — a different rule (a vision spar has one
  round by design); it stays and the wording sweep is scoped so it does not match.
- Grandfathering old plans: every plan in `product/plans/` today belongs to a shipped
  feature (`af status`: in-progress 0), and `/af:build` refuses shipped features at
  precondition 1 before reaching precondition 3. The ONLY plan built under the new
  precondition before any other is this one — see Design §6.

## Design

Architecture lenses, self-report: one idea (the loop) touches two owned files plus six
cross-feature surfaces (build router, auto router, verifier agent, CLAUDE.md, workflow
doc, F-009's R4) because the round cap is currently restated on each; after this change
the numbers (3, 5) live in the skill and are repeated only where a user types or reads
them (the router, the workflow doc) — CLAUDE.md names the loop without a number, so the
next cap change touches the skill plus the two user-facing surfaces. New dependencies:
none — no file gains an import or a reader; `commands/build.md` and `agents/verifier.md`
each gain a dependency on one literal (`outcome: converged`) that the skill owns.
Deletion drill: reverting this PR restores the two-step panel intact; nothing else depends
on `outcome:` yet. Design it twice — Sketch A (chosen): the loop as a prose contract in the
skill plus content tripwires, zero LOC; Sketch B: `af check` parses `## Review` for the
outcome line and standing verdicts. B is the strategic shape if the text tier is abused,
but today it would spend LOC (2854/3000) to enforce a rule never yet skipped, against
VISION's promotion rule; recorded as the named tradeoff, not a silent default. Isolate the
volatile: every literal string lives in the skill; the router repeats only what a user
must type. Platforms: F-022 has no `platforms:` field — no domain doc loads, no staleness
check.

### 1. `skills/planning/SKILL.md` — the loop replaces steps 3 and 6

Steps 1 (load), 2 (draft, lenses, platform docs), 4 (synthesize, pinned rule untouched)
and 5 (record) keep their text. The platform-docs "Panel input" bullet's parenthetical
"(round 2 re-spawns carry the same set)" becomes "(every later round's re-spawns carry the
same set)". Step 3 becomes **Panel, round r** and step 6 becomes **Converge or loop**.
Exact content (wrapping free; pytest matches whitespace-collapsed):

**Step 3 — Panel, round r (r ≥ 1).** Spawn EVERY reviewer fresh, IN PARALLEL, in the
foreground (one message, all calls): the `critic` and `advocate` subagents, plus one
persona reviewer per `--panel` name (contract unchanged: same inputs plus a one-line
persona lens, P1..Pn). Inputs per reviewer: the plan file, the feature file,
product/VISION.md, docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, plus
`docs/domain/<slug>.md` per matched platform — the five inputs. From round 2 on the plan
file carries the revision plus all prior `## Review` rounds, and the spawn prompt adds this
pinned audit sentence (three clauses — a closed set; a fourth needs a checkpoint-observed
failure, not a review):

> Audit round r: (1) verify the prior rounds' dispositions were honest — an "accepted"
> disposition names the section it was applied in and that section carries it, a
> "deferred" one names where it lands; (2) rule on every blocker carried to you as an
> ordinary finding that names the carried ID — `r<N>C<k> — upholds <ID> (blocker): …` or
> `r<N>C<k> — withdraws <ID>: …`; (3) a new finding against a section no accepted
> disposition names (the disposition table is the authority on what changed) must say
> why the prior round missed it.

Finding IDs: round 1 `C1..Cn`, `A1..An`, `P1..Pn`; from round 2 on the prefix `r<N>` —
`r2C1`, `r3A2`, `r2P1` — so every ID in the disposition table names its round.

**Fail-closed panel.** Synthesis never starts on a partial panel: wait for every
reviewer's return. A reviewer output lacking its literal verdict line, or carrying a
verdict outside its vocabulary (crash, timeout, truncation, a background spawn that never
reported, `verdict: approve`), counts as reject — recorded in the round paragraph as
`<reviewer>: no verdict line → reject`. A single miss is retried: the round is labelled
`not converged: verdict` and loops while r < cap (step 6.4 never fires on a partial
panel). Two misses in one run, any reviewers, end the run through the ordinary exit:
`outcome: escalated (round N)` and `blocked: "panel could not report — <reviewer(s)>;
see product/plans/F-NNN-plan.md"` — no new path, so `/af:auto` step 4 and `/af:build`
precondition 3 handle it unchanged. Fail-closed means retry-then-escalate, never
escalate-on-first-miss (a transient timeout must not block a clean plan).

**Step 6 — Converge or loop.** Evaluated IN THIS ORDER after recording round r:

1. Substitute `no verdict line → reject` for every missing or off-vocabulary verdict.
2. If this round RAISED a blocker or a contested finding → `not converged: blocker` /
   `not converged: contest`. Raised = any blocker-severity finding output by this
   round's reviewers, new or `upholds` — an upheld blocker re-applied in the same round
   is as unaudited as a new one. A round that raised one is never the converging round:
   if r < cap, one fresh audit round follows and its verdicts settle it — the planner
   never judges its own contest; if r = cap, escalate (step 6). This holds even when the
   planner accepted and applied the blocker in the same round. Contested = a finding
   whose suggested fix another reviewer's finding or PROTECT SET forbids. A rejected
   major or minor with a stated reason is planner judgment, not a contest.
3. Else, if the convergence test holds → `converged`. CONVERGED holds when all three
   hold: (a) every reviewer verdict is in its accepting set — critic, persona reviewers
   and any later specialist reviewer `shippable | shippable-once-fixed`, advocate
   `yes | qualified yes`; (b) no blocker-severity finding is disposed as rejected or
   deferred; (c) no blocker is open. Open means: raised (new or `upholds`) in this
   round; `carried` to a round that has not run; `upheld` but not applied; or raised or
   upheld in round r−1 and not named by a round-r `withdraws` finding — silence never
   closes a blocker (ANTIPATTERNS 7). A blocker's only planner dispositions are
   `accepted (applied in §…)` or `carried to round r+1`; the audit round's fresh
   reviewer rules `upheld` (then it is accepted and applied, or the plan has not
   converged) or `withdraws <ID>: fix verified | not a blocker` — the reviewer's
   declaration that it is no longer open; the planner never rejects or defers a blocker
   alone. This is the "proceed with caveats" ban. The blocker disposition vocabulary is
   a closed set of four: accepted, carried, upheld, withdrawn.
4. Else, if every reviewer reported this round (no substituted reject), every blocker
   from round r−1 received a `withdraws`/`upholds` ruling, and the round made no
   progress — the planner accepted zero new findings and changed no prior disposition
   (stricter than R1's "accepted zero new findings", declared in F-022's Notes) →
   `no-progress stop` → escalate (step 6). A no-progress round from a full, ruling panel
   is by construction one whose verdicts fail the test; a clean round (zero findings)
   converges at step 3 and is never labelled no-progress; a partial or silent panel
   loops at step 5 instead, bounded by the cap.
5. Else, if r < cap → apply dispositions to the plan's sections, then round r+1. Label:
   `not converged: verdict` when (a) failed, `not converged: blocker` when (c) failed.
6. Else → `outcome: escalated (round r)`; set `blocked:` on the feature naming the
   standing finding IDs and the plan path — `blocked: "plan review escalated at round N
   — standing: <IDs / reviewer: verdict>; see product/plans/F-NNN-plan.md"` — no planner
   override. Softer disagreement (accepting verdicts, minor/major findings the planner
   rejected with a stated reason) is planner judgment, self-attested like the rest of
   `## Review` (residual trust: verifier cross-check — the verifier's `## Review` bullet,
   §3b — plus human merge review).

Cap: default 3 rounds; `--rounds N` sets it, 1 ≤ N ≤ 5, never more than 5 rounds.
`--rounds 1` is the forced happy path: a round-1 blocker or contest has no audit round and
escalates, even if applied.

Outcome line: `## Review` ends with exactly one line — `outcome: converged (round N)` or
`outcome: escalated (round N)` — N being the last round run. It is the last line of the
plan file (`## Review` is the last section). `/af:build` precondition 3 requires the
literal `outcome: converged`.

**Re-entry after escalation (C4).** `/af:plan F-NNN` on a plan whose `## Review` already
ends with `outcome: escalated` starts a NEW RUN: precondition — the feature's `blocked:`
has been cleared by a human and the answer recorded as a dated Notes line (a re-run with
`blocked:` still set is refused: blocked is answered by humans, never planned over). The
prior run's paragraphs and table stay under a bold `**Run 1 — escalated at round N**`
heading, its outcome line demoted to plain text `(run 1 outcome: escalated (round N))`;
the new run's rounds follow as `**Run 2, Round 1**`…, the cap counts rounds within a run,
and the file still ends with exactly one `outcome:` line — the current run's. Audit
history is never discarded.

**Step 5 round-paragraph format** (added to the existing step 5 text, one sentence): each
round paragraph names every reviewer's verdict inline, counts findings and blockers, and
ends with that round's result — `converged`, `not converged: blocker | contest |
verdict`, or `no-progress stop`. Every `accepted` disposition names the section it was
applied in (`accepted — §1 step 6`), which is what makes the audit sentence's clause (3)
decidable.

The `## Review` bullet of the plan template gains: "…then the contract above, closing with
the `outcome:` line."

### 2. `commands/plan.md` — `--rounds N`

Route 3 is inserted after route 2: "`--rounds N` after the ID (default 3, 1 ≤ N ≤ 5) →
same flow with the round cap set to N; combinable with `--panel`. N missing, non-integer or
outside 1–5 → stop: `--rounds takes an integer from 1 to 5`. `--rounds 1`: any blocker or
contest in round 1 escalates, even if applied — clean first round or blocked." The hard
line "Max 2 rounds; … never a round 3, never a planner override" becomes: "Default 3
rounds, `--rounds N` ≤ 5, never more than 5 rounds; the skill's convergence test ends the
loop early; a reject/no still standing at the cap sets `blocked:` on the feature naming
the standing finding IDs — no planner override." The description line's "critic +
advocate panel" gains "consensus loop (default 3 rounds)". The spawn hard line keeps its
exact text "Spawn the critic and advocate subagents IN PARALLEL"
(test_plan_saved_before_review indexes it).

### 3. `commands/build.md` precondition 3 (F-012's file, coordinated)

Current: "…contains a `## Review` section with at least one round recorded — no reviewed
plan, no build; route to /af:plan." New: "…contains a `## Review` section whose last line
is `outcome: converged (round N)` — the literal `outcome: converged`, not merely an
`outcome:` line: an `escalated` plan is refused here even when a human has cleared
`blocked:` (C2) — no converged plan, no build; route to /af:plan." Nothing else in the
file changes. F-012's feature file gets one dated `[Discovered]` Notes line via
`af spec evolve F-012 --discovered "…"`.

### 3b. `agents/verifier.md` — one bullet (F-011's file, coordinated; C7)

Appended to the "Per requirement" list's end as a whole-feature check: "Plan review: the
plan's `## Review` ends with `outcome: converged`, the last round paragraph's inline
verdicts are all in their accepting sets (a `converged` over a `reject`/`no` is the
hand-written abuse that promotes the outcome line to `af check`), and every disposition
marked `accepted` is present in the plan section it names — an unapplied acceptance, an
inline verdict outside its set, or a missing/escalated outcome line is a named note on
the feature; a plan with no `## Review` at all is a mismatch (retroactive planning,
ANTIPATTERNS 10)." This bullet is the observer of the promotion trigger named in Scope
(r2C3). The sentence avoids the
phrase "cite any violated concept by name" (test_done_command.py pins its count at
exactly two). F-011's feature file gets one dated `[Discovered]` Notes line.

### 4. `commands/auto.md` step 4 (F-013's file, coordinated)

"If round 2 still ends in a standing reject/no verdict, the planning skill ITSELF sets
`blocked:`…" → "If the loop escalates (`outcome: escalated` — a reject/no still standing
at the round cap, an unaudited blocker or contest in the cap round, a no-progress stop, or
a panel that could not report), the planning skill ITSELF sets `blocked:` (its own
contract); for THIS run: skip, surfaced, STOP THE RUN." `tests/test_auto.py` pins nothing
on this line (grep verified). F-013 Notes line via `af spec evolve F-013 --discovered`.

### 5. `CLAUDE.md` line 13 and `docs/workflow.md`

CLAUDE.md: "(critic + advocate panel, max 2 rounds)" → "(critic + advocate consensus
loop)". No number (the skill owns it; A5) and no specialists (F-023 does not exist yet,
ANTIPATTERNS 14). Budget after: 42 lines, fewer bytes than today's 2835 of 6144.

docs/workflow.md `/af:plan` section (F-022 owns this doc): heading "plan review panel
(F-009)" → "plan review consensus loop (F-009, F-022)"; the table gains a `/af:plan F-NNN
--rounds N` row (default 3, ceiling 5, `--rounds 1` = clean first round or blocked,
combinable with `--panel`); the "Round 2 runs only… Max 2 rounds…" paragraph is replaced
by a plain-language statement of the loop: the ordered evaluation, the audit round after
a blocker/contest, the no-progress stop, cap and escalation, re-entry after escalation,
the `outcome:` line and what `/af:build` and the verifier do with it. The "What pytest
proves here" paragraph adds: the outcome line is a text-tier check read by a session and
by the verifier, promoted to `af check` only on observed abuse. The `summary:`
frontmatter's "/af:plan (F-009): the dialectical review panel, synthesis rule, round cap"
gains ", the consensus loop (F-022)".

### 6. F-009 R4 in place, and this plan's own grandfathering

F-009 R4 `must:` → "the ## Review section contract (findings-disposition table,
per-reviewer verdicts inline, fresh re-spawn each round with prior dispositions audited,
no planner override) is pinned in skills/planning/ and pytest-asserted as content; the
round cap and convergence test are F-022's (test_round_cap_and_escalation,
test_consensus_loop_contract); round-cap compliance in real plans is verifier-owned". Its
test node is RENAMED `test_review_section_contract` (C10 — the old name would lie about
its body) and F-009 R4's `test:` updated in the same commit; nothing in `af check
--strict` forbids changing a shipped feature's `test:` — it runs whatever the field names.
The body keeps the contract parts that stay: table header, "per-reviewer verdicts recorded
inline", "Spawn EVERY reviewer fresh", "no planner override", "blocker or contested
finding". A `[Decision]` Notes line dated 2026-09-23 records the coordinated edit, written
by `af spec evolve`.

Self-application: this plan's `## Review` ends with an `outcome:` line under the new
format even though it is reviewed under the current two-round skill — because commit 1
lands the new build precondition, and `/af:build F-022`'s resume before commit 2 would
otherwise refuse its own plan. The round vocabulary is otherwise today's.

### 7. Wording sweep (R2)

Forbidden after commit 1, over `CLAUDE.md`, `commands/*.md`, `skills/**/*.md`,
`docs/**/*.md` (case-insensitive): `max 2 rounds`, `never a round 3`, `after round 2`,
`round 2 still`, `round 2 runs only`, `round 2 — only`, `round-2 cap`. Deliberately NOT
in the set: bare `round 2` (kickoff's "never a round 2" is a different, correct rule) and
`r2C1`-style IDs. Known hits to edit: CLAUDE.md:13, commands/plan.md:22–23,
commands/auto.md:37, skills/planning/SKILL.md:86,112–119, docs/workflow.md:126–129.

## Tests

All nodes live in `tests/test_plan_command.py` (F-022's owned test file, shared with
F-009). Every node is a labeled content tripwire: it pins that the instructions exist and
stay, never that a session obeys them.

- **R1 `test_consensus_loop_contract`** — asserts the skill (whitespace-collapsed) carries:
  `Evaluated IN THIS ORDER`, `CONVERGED holds when all three hold`, `shippable |
  shippable-once-fixed`, `yes | qualified yes`, `no blocker-severity finding is disposed
  as rejected or deferred`, `no blocker is open`, `never the converging round`, `one
  fresh audit round follows`, `no-progress stop`, `accepted zero new findings`, `lacking
  its literal verdict line`, `counts as reject`, `Synthesis never starts on a partial
  panel`, `new or `upholds``, `upholds <ID> (blocker)`, `withdraws <ID>`, `silence never
  closes a blocker`, `every reviewer reported this round`; AND (C5, r2C6 iii) set
  equality: the alternatives parsed from `agents/critic.md`'s `verdict:` line minus
  `reject` equal the skill's critic accepting set, and `agents/advocate.md`'s minus `no`
  equal the advocate's — an added, removed or renamed verdict in either place goes red.
  Cannot assert: that a run evaluates in order, waits for a partial panel, or treats a
  missing verdict as reject — R4's checkpoint and the verifier.
- **R2 `test_round_cap_and_escalation`** — router carries `--rounds N`, `default 3`,
  `never more than 5 rounds`, `integer from 1 to 5`, `--rounds 1`, `no planner override`;
  skill carries `Spawn EVERY reviewer fresh`, "all prior `## Review` rounds" (backticks
  included — the pin matches the skill's markdown as written, r2C6 i), `verify the
  prior rounds' dispositions were honest`, `r<N>`, `r2C1`, `never more than 5 rounds`,
  `naming the standing finding IDs`, `starts a NEW RUN`, `cap counts rounds within a run`;
  then the sweep: for each file under the four surfaces, none of the forbidden patterns of
  Design §7 appears (assertion message names file and pattern). Cannot assert: that a run
  stops at N, or that `--rounds 7` is refused.
- **R3 `test_review_outcome_line`** — skill carries `ends with exactly one line`,
  `outcome: converged (round N)`, `outcome: escalated (round N)`; build router
  (whitespace-collapsed, r2C6 ii — the precondition wraps across physical lines): the
  precondition-3 paragraph carries the literal `outcome: converged` and `no converged
  plan, no build`, and the router no longer contains `at least one round recorded`;
  verifier agent carries `outcome: converged`, `inline verdicts` and `every disposition
  marked \`accepted\`` (C7/r2C3 co-change tripwire — the verifier is told what to check).
  Cannot assert a real refusal or a real verifier note — R4 and /af:done.
- **F-009 R4 `test_review_section_contract`** — reduced as Design §6; F-009 `test:`
  renamed in the same commit; green at the commit.
- **R5 delta** (`test_optional_panel_personas`) — unchanged; the budget-delta assertion
  keeps proving commands/skills/CLAUDE.md/LOC raise no finding after the edits.
- **R4** — manual. The activation checkpoint (Commits, entry 3) records a dated Notes
  entry with the plan path.

## Commits

1. **The loop and its tripwires** (10 files, green at the commit): `skills/planning/SKILL.md`,
   `commands/plan.md`, `commands/build.md`, `commands/auto.md`, `agents/verifier.md`,
   `CLAUDE.md`, `docs/workflow.md`, `tests/test_plan_command.py`,
   `product/features/F-022-…md` (status `backlog → in-progress` riding this commit, plus
   one dated `[Discovered]` Notes line via `af spec evolve` recording the three places
   the plan is stricter than the spec text — convergence clause (c), escalate-only
   no-progress stop, `converged`-only build precondition — r2C5/r2A4),
   `product/features/F-009-…md` (R4 `must:` + `test:` + `[Decision]` Notes line). All
   sweep edits and every surface a test reads land here because the R2 grep and the R3
   pins run over these files; the atomic 10-file batch is preferred over a cosmetically
   smaller split that leaves an intermediate red commit (A7).
2. **Decision and cross-feature Notes** (5 files): `product/decisions/LOG.md` (one entry:
   convergence defined as an ordered evaluation, audit round, no-progress stop, default 3
   / ceiling 5, fail-closed retry-then-escalate, re-entry as a new run, outcome line as
   text tier whose promotion trigger is "observed as a verifier `## Review` note" (r2A6);
   four closed vocabularies under one trigger — checkpoint-observed failure, never a
   review (r2A5): the three audit clauses, the six evaluation steps, the four blocker
   dispositions, the five round-result labels; cites the predecessor's rule and round
   counts); `product/features/F-011-…md`, `F-012-…md`, `F-013-…md` each gain a dated
   `[Discovered]` line via `af spec evolve` naming the verifier.md / build.md / auto.md
   edit; `product/features/F-022-…md` gets `blocked:` set to the checkpoint text below
   (r2C8 ii — the write belongs to a commit, this one). Same PR as the work it belongs to.
3. **ACTIVATION CHECKPOINT** (human-run, fresh session; `/af:build` skips this entry by its
   literal marker): a real `/af:plan` run in which round 1 raises a blocker or contested
   finding shows round-2 reviewers spawned fresh with the audit sentence, the round-1
   dispositions audited, `r2`-prefixed IDs and blocker rulings as findings, and the plan
   closing with an `outcome:` line; plus `/af:build` refusing a plan whose `outcome:` line
   is stripped — target: F-023's plan (F-023 is `backlog`, which precondition 1 accepts)
   with its last line removed in an uncommitted edit, reverted after; fallback for both
   halves: the scratch repo used by earlier checkpoints. F-023's `/af:plan` is the natural
   candidate; if it converges in round 1 the blocker path stays unproven and the scratch
   repo supplies it by the mutation-probe method (r2C8 i): a scratch feature whose draft
   plan deliberately carries an advisory gate (ANTIPATTERNS 1) the critic must flag as a
   blocker; the probe is named in the Notes entry like a verifier probe. R4 is not
   satisfied by a round-1 convergence. Outcome lands as a dated Notes entry (`af spec
   evolve F-022 --discovered`) naming the plan path. `blocked:` is set in commit 2 —
   `"activation checkpoint pending — human-run /af:plan with a round-1 blocker + /af:build
   refusal; see product/plans/F-022-plan.md Commits 3"` — and cleared by the checkpoint's
   Notes commit.
4. `/af:done F-022` — shipped flip, verifier-owned.

## Review

**Round 1** (2026-09-23) — critic: `shippable-once-fixed` (12 findings: C1 blocker, C2–C7
major, C8–C12 minor); advocate: `qualified yes` (11 findings, A1 a blocker for intent;
PROTECT SET of 12 — zero-LOC text tier with the promotion trigger in LOG, the audit round
no other rule may skip while r < cap, the proceed-with-caveats ban, fail-closed verdict,
default 3 / ceiling 5 / `--rounds 1` allowed with no minimum-round rule, `outcome:` as last
line and build precondition, fresh re-spawn with `r<N>` IDs, the sweep as a pytest grep
excluding kickoff, F-009 R4 in place with `--strict` resolving, §6 self-grandfathering, R4
not satisfied by round-1 convergence, commit 1 atomic — all honored; the F-009 test node
is renamed, not dropped, and its `test:` follows, so `--strict` still resolves). A blocker
was raised (C1 = A1) → round 1 is not the converging round; round 2 required. Synthesis
rule applied: accept findings, judge fixes, preserve intent — every accepted fix below
names what it replaces or defers and the section it was applied in.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | No-progress stop can converge over a carried blocker; bullets unordered; clean round mislabelled no-progress (blocker) | Accepted — §1 step 6 rewritten as an ordered six-step evaluation; convergence test gains clause (c) "no blocker is open"; `not converged: blocker` pinned as a round-paragraph value; the "changed no prior disposition" strictness declared. Replaces the unordered bullet list. |
| C2 | build.md precondition 3 fail-open by delegation to `blocked:` (major) | Accepted — §3 requires the literal `outcome: converged`; R3 test pins that literal in build.md, not merely `outcome:`. Replaces the "an escalated plan has blocked: set" reliance. |
| C3 | Contest definition vs. "rejected majors are planner judgment" contradict; "blocker the planner rejects" dead by construction (major) | Accepted, with A2's treatment — contest = a fix another reviewer's finding or PROTECT SET forbids; "major-or-blocker … the planner rejects" deleted from the definition (§1 step 6.2). Rejected majors stay planner judgment. |
| C4 | Re-entry after escalation undefined; ceiling could be exceeded across runs (major) | Accepted — §1 "Re-entry after escalation": new run, `blocked:` cleared by a human as precondition, prior run demoted under a `**Run 1 — escalated**` heading with its outcome line made plain text, cap counts within a run, exactly one `outcome:` line. R2 test pins `starts a NEW RUN` and `cap counts rounds within a run`. Adds a section; replaces nothing (the gap was silence). |
| C5 | Accepting sets are a hand-maintained mirror of the agent files (major) | Accepted — R1 test asserts each token against the agent file's `verdict:` line (Tests, R1). Zero LOC; replaces the one-time "verified by grep" claim. |
| C6 | Audit sentence asks for output the critic's contract forbids (major) | Accepted — rulings are ordinary findings naming the carried ID (`r<N>C<k> — upholds <ID> (blocker)` / `withdraws <ID>`), pattern in the audit sentence clause (2) and pinned by the R1 test; agent files untouched. Replaces the free-form "rule on every blocker" wording. |
| C7 | "Verifier-owned" with nothing pointing the verifier at `## Review` (major) | Accepted — §3b adds one bullet to `agents/verifier.md` (F-011 coordinated edit, Notes line, commit 2) and the R3 test pins it; the verifier already reads the plan file (its input list, verified), so no new input. Replaces an unfunded claim; moves LOG.md to commit 2 to keep commit 1 at 10 files. |
| C8 | Fail-closed edge cases unpinned: double-miss path, off-vocabulary verdict (minor) | Accepted, with A4's routing — off-vocabulary verdict = reject; double-miss exits through `outcome: escalated` + `blocked: "panel could not report — …"` (§1 Fail-closed panel). Replaces "hand the run to the human". |
| C9 | "Unchanged section" undecidable for a fresh reviewer (minor) | Accepted — the disposition table is the authority: accepted dispositions name the section applied in (step 5 format), audit clause (3) says so. Replaces the bare clause. |
| C10 | Kept test name lies about its body (minor) | Accepted — renamed `test_review_section_contract`, F-009 R4 `test:` updated in the same commit; `--strict` runs whatever the field names, nothing forbids the change (§6). Replaces "name KEPT". |
| C11 | Checkpoint refusal target unnamed (minor) | Accepted — Commits 3 names F-023's plan (backlog passes precondition 1) with the line stripped in an uncommitted edit, scratch repo as fallback. |
| C12 | `--rounds 1` semantics not told to the user (minor) | Accepted — router route 3 and workflow row gain "`--rounds 1`: any blocker or contest in round 1 escalates, even if applied"; R2 test pins `--rounds 1`. |
| A1 | No-progress stop pre-empts the audit round (blocker for intent) | Accepted — same fix as C1: the ordered evaluation puts the audit-round rule (step 2) before the no-progress check (step 4). |
| A2 | Contested vs. softer disagreement contradict at the cap | Accepted — the chosen treatment for C3 (drop "major" and "or blocker" from the contest clause). |
| A3 | Escalation list misses "upheld blocker not applied" | Accepted — folded into convergence clause (c) "no blocker is open — carried … or upheld but not applied"; step 6.6 escalates whatever fails the test at the cap. |
| A4 | Double-miss "hand to the human" is a new path with no mechanism | Accepted — same fix as C8 (routed through `outcome: escalated` + `blocked:`). |
| A5 | Self-report claims "stated once" while three surfaces repeat the number | Accepted — CLAUDE.md line 13 carries no number (§5); self-report reworded to "repeated only where a user types or reads it" (Design preamble). |
| A6 | Audit-sentence clauses are where accretion starts; LOG names the closed set | Accepted — §1 audit sentence labelled a closed three-clause set; commit 2's LOG entry states a fourth requires a checkpoint-observed failure. |
| A7 | Commit 1 at the 10-file ceiling — do not split | Accepted — kept atomic; verifier.md joins it and LOG.md moves to commit 2 so the count stays 10 (Commits). |
| A8 | "critic and specialists" while F-023 does not exist | Accepted — worded "critic, persona reviewers and any later specialist reviewer" (the reviewer class that exists today is `--panel` personas); the pinned token stays `shippable | shippable-once-fixed`. |
| A9 | Nothing cut; no minimum-round rule adopted | Accepted as-is — no change; the predecessor's "at least two iterations" stays refused (happy-path economics). |
| A10 | §6 self-grandfathering must survive | Accepted as-is — kept; this section closes with the outcome line. |
| A11 | Sketch B correctly refused; any LOC spend must name observed abuse | Accepted as-is — Design preamble and LOG entry unchanged in substance. |

**Round 2** (2026-09-23) — reviewers re-spawned fresh with the same five inputs and
asked to audit round 1. critic: `shippable-once-fixed` (8 findings: r2C1–r2C3 major,
r2C4–r2C8 minor; no blocker; ruled the round-1 blocker C1 CLOSED — the hole it named is
shut, the residual on the upheld path filed as r2C1); advocate: `qualified yes` (7
findings: r2A3 major, rest audit results and minors; r2A1 audited all 23 round-1
dispositions honest, r2A2 found the round-1 PROTECT SET intact 12/12; PROTECT SET of 13,
all honored — the r2A3 fix edits step 6.4's condition, never its position). Round 2
raised no blocker and no contest, every verdict is in its accepting set, no blocker is
open → under the contract this plan defines: converged (round 2); under today's skill:
both verdicts stand after round 2, no `blocked:`. Every fix below names what it replaces
and the section it was applied in.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | Upheld blocker re-applied in the same round converges unaudited (major) | Accepted — step 6.2 defines raised as "new or `upholds`"; clause (c) counts a blocker raised or upheld in this round as open; R1 test pins `new or `upholds``. Replaces the implicit reading. |
| r2C2 | A blocker with no ruling is closed by silence (major) | Accepted — clause (c): a blocker raised/upheld in round r−1 not named by a round-r `withdraws` finding is open, "silence never closes a blocker"; `withdraws <ID>: fix verified \| not a blocker` defined. Combined with r2A3: a silent panel loops at step 5, never a no-progress stop. Replaces the accepted-equals-closed reading. |
| r2C3 | Promotion trigger has no observer (major) | Accepted — §3b bullet extended: the last round paragraph's inline verdicts must be in their accepting sets, a `converged` over `reject`/`no` is a named note; R3 test pins `inline verdicts`; LOG trigger reads "observed as a verifier note" (with r2A6). Replaces the unobserved trigger. |
| r2C4 | Single miss + clean round hits no-progress; the ×2 rule dead in that path (minor) | Accepted — same fix as r2A3 (step 6.4 requires a full panel). |
| r2C5 | Spec/plan drift on R1 and R3 with no F-022 Notes line (minor) | Accepted — Commits 1: dated `[Discovered]` line on F-022 recording clause (c), escalate-only no-progress, `converged`-only precondition (with r2A4). Replaces silence; no new file. |
| r2C6 | Three test literals will not match: backticks, wrapped precondition, add-only token check (minor) | Accepted, all three — R2 pins the backticked form; R3 asserts on the collapsed precondition paragraph (the one-physical-line claim dropped); R1 asserts set equality of agent verdict alternatives minus the rejecting token (Tests). Replaces the three broken pins. |
| r2C7 | Round-result labels not produced by the evaluation (minor) | Accepted — step 6.5 assigns `not converged: verdict` when (a) failed, `not converged: blocker` when (c) failed. Adds one sentence; replaces an orphan label list. |
| r2C8 | Checkpoint mechanics unpinned: scratch method, `blocked:` write homeless (minor) | Accepted — Commits 3 names the mutation-probe method (a scratch plan carrying an advisory gate the critic must flag); the `blocked:` write rides commit 2 (now 5 files) with its exact text. Replaces two improvisation points. |
| r2A1 | Round-1 dispositions audited honest, 23/23 | Accepted as-is — no change. |
| r2A2 | Round-1 PROTECT SET intact 12/12; double-miss exit must remain the only audit bypass | Accepted as-is — the Fail-closed paragraph keeps it the only bypass. |
| r2A3 | No-progress stop pre-empts the fail-closed retry; first miss blocks a clean plan (major) | Accepted — step 6.4 fires only when every reviewer reported and every prior blocker was ruled on; a substituted reject labels `not converged: verdict` and loops via 6.5; Fail-closed paragraph states retry-then-escalate. Position of step 4 unchanged (PROTECT SET 3). Replaces the "by construction" sentence's scope. |
| r2A4 | R1 `must:` and step 6.4 disagree in the strict direction (minor) | Accepted — same fix as r2C5 (F-022 Notes line, commit 1). |
| r2A5 | Close all four vocabularies, not just the audit sentence (minor) | Accepted — step 6.3 names the blocker dispositions a closed set of four; commit 2's LOG entry names the four closed sets under one trigger. Wording inside planned text. |
| r2A6 | Name the promotion trigger's detection channel (minor) | Accepted — LOG trigger "observed as a verifier `## Review` note"; §3b says it is the observer. |
| r2A7 | "Second miss" vs "<reviewer> ×2" are two readings (minor) | Accepted — the fail-closed reading: any two misses in a run, any reviewers; message `<reviewer(s)>`. Replaces the ×2 wording. |

outcome: converged (round 2)
