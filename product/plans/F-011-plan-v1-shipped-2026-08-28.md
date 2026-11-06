# Plan: F-011 — Done workflow (/af:done)

Feature: `product/features/F-011-done-workflow.md` (R1–R5). Founding context:
Phase 3 §"Content review (subagent + human)" — mechanics cannot prove a test
genuinely asserts its `must:` or that docs are truthful; the verifier pass
owns that content-truth boundary, and the F-003 gate (shipped) consumes its
verdict + reviewed-sha. Made via /af:plan per the F-009 self-hosting ratchet.

REVISION 1 (post round-1 panel): gate round-trip + inert-mismatch
compatibility tripwires added (C1/C7), staleness mechanic pinned as two
literal commands (C2/A4), `./bin/af` verified as af-init's vendored path and
asserted in the checkpoint (C3), post-flip red consequence pinned (C4),
verifier-abort consequence pinned (C5), census numbers labeled plan-time
facts (C6), no-auto-commit line added (C8), dead /af:build reference
rephrased (A3), feature-file residual named in the skill (A5), router
overflow rule stated (A9).

## Goal

/af:done becomes the ship path: deterministic checks first, then a
fresh-context verifier subagent that diffs the spec against actual behavior,
tests, and docs and writes the `## Acceptance review` section the gate
already consumes, then a guarded status flip riding the feature's own PR.
Zero backend code ships — the deterministic halves (test execution in
`af check --all`, verdict + two-part freshness enforcement in `af_lib/gate.py`)
shipped in F-002/F-003; this feature is the session workflow that produces
what they consume. pytest owns content tripwires; the activation checkpoint
owns firing; the gate and the human merge own the rest.

## Scope (= F-011 requirements)

R1 checks-first with stop-on-red · R2 fresh-context verifier writes the
Acceptance review (verdict, reviewed-sha, per-requirement notes) · R3 flip
refused on mismatch or stale reviewed-sha · R4 manual requirements re-verified
with the human and recorded · R5 flip rides the feature's own PR, never a
separate state commit.

NOT in scope, and where each lives instead:

- Fix loop on red: /af:done STOPS and reports; the verify-and-fix loop
  (fix subagent, max 3 iterations) is /af:build's, F-012 (founding plan §"The
  loop").
- Gate mechanics: verdict parsing, reviewed-sha ancestry, two-part freshness,
  flip-own-features, wip limit — all shipped in F-003 (`af_lib/gate.py`);
  this plan changes zero gate lines and adds zero af_lib code.
- Requirement-test execution machinery: `af check --all` (F-002) already runs
  in-progress features' requirement tests and skips `manual: true`.
- Shipped-feature drift audits on a cadence: /af:retro (F-014).
- Headless/autonomous done: F-013. Consequence pinned here: a manual
  requirement with no human available is UNCONFIRMED → verdict mismatch →
  no flip. Never auto-confirmed.
- Multi-feature done batching: one /af:done = one feature (small batches).

## Design

### commands/done.md — thin router (~32 lines, session surface)

Overflow rule (A9): if the router outgrows the estimate, the overflow moves
to the skill (the router points there) — growth is never paid for by
trimming stop-on-red, the preconditions, or the one-writer rule.

Route by argument; `F-NNN`/`NFR-NNN` required; unknown ID → stop and ask.
Preconditions pinned: the feature's `status:` is `in-progress` (a backlog
feature has not been built; a shipped one is done — stop and say which), and
the working tree is CLEAN (`git status --porcelain` empty) — a dirty tree
makes reviewed-sha a lie. Sequence:

1. `./bin/af check --all --strict` — the one command that is both halves of
   R1 (fast set + executes requirement tests of shipped and in-progress
   features, `manual: true` skipped). ANY finding → relay verbatim, STOP.
   No verifier spawn, no flip, no fix loop (F-012's). Red is a build
   problem; /af:done is not where building happens.
2. Manual re-verification (R4): for each requirement with `manual: true`,
   ask the human to re-verify NOW and collect the outcome verbatim. No human
   answer = unconfirmed; unconfirmed is never invented and never skipped.
3. Record `head=$(git rev-parse HEAD)`, then spawn the `verifier` subagent —
   fresh context — with a prompt naming: the feature file path, the plan file
   path (if `product/plans/<ID>-plan.md` exists; absent = say so, review
   proceeds spec-vs-reality), the feature's `owns` globs, the head SHA, and
   the manual-requirement outcomes verbatim. The verifier writes the
   `## Acceptance review` section; the SESSION NEVER writes or edits
   `verdict:` or `reviewed-sha:` — the only writer of those lines is the
   verifier subagent. (Self-attestation shrunk to one writer; residual trust
   is the gate's freshness check + human merge, same as F-009's ## Review.)
4. Read back the outcome. Verifier ABORTED (its own re-derivation failed) →
   relay its reason verbatim, no flip, re-run from step 1 with a fresh head
   recorded (C5 — never re-spawn against the same stale head). `mismatch` →
   relay the per-requirement notes verbatim, commit the review as file
   evidence (`chore(F-NNN): acceptance review (mismatch)` — a skipped or
   unfavorable verifier must be detectable in git history), feature STAYS
   in-progress, stop; follow-up work routes to the build workflow (manual
   per the founding plan until F-012 ships; /af:build thereafter — A3, no
   dead reference). `match` → step 5.
5. Freshness guard (R3, session half — the gate re-enforces at merge),
   pinned as two literal commands, state-based not position-based (C2/A4):
   `git rev-parse HEAD` must still equal the recorded head SHA, AND
   `git status --porcelain` must list exactly ONE path — the feature file.
   Any other output = stale (post-review fixes force a re-run): discard the
   flip and re-run from step 1. Honest label: the exclusion is the WHOLE
   feature file (porcelain has no section-level precision), wider than the
   review section — mirroring gate R5's feature-file exclusion.
6. Flip `status: in-progress → shipped` and commit review + flip TOGETHER as
   ONE commit on the feature's own PR branch (`chore(F-NNN): acceptance
   review (verifier: match @ <sha>) + shipped flip` — F-003/F-010 precedent).
   Never a separate state-flush commit, never a separate PR. Then
   `./bin/af check --fast --changed`; relay findings VERBATIM — and any
   finding here means the flip is UNSOUND: amend or revert the flip commit
   and re-run from step 1 (C4 — relaying without consequence is silence-is-
   permission).

Hard lines block: NEVER edit BACKLOG.md (groom commits only); NEVER
hand-write verdict/reviewed-sha; every commit in this sequence is proposed
to the human for approval per the constitution — the flip commit is never
made without it (C8); shipped ≠ accepted — the human accepts by merging.

### agents/verifier.md — the content-truth subagent

- `name: verifier`, `tools: Read, Grep, Glob, Bash, Edit`. Honest label in
  the file: the tool list is wider than the critic's because verification
  reads reality (owned files, git state) — but Edit is licensed for EXACTLY
  ONE target: the named feature file's `## Acceptance review` section
  (heading to next `## ` heading or EOF, replaced wholesale — one review per
  feature, latest wins). Writing anywhere else voids the review.
  Self-enforced discipline, same honest label as the critic's four-input
  rule.
- Stance: skeptical, mismatch by default. The verifier re-derives, never
  trusts the spawn prompt: `git status --porcelain` must be empty and
  `git rev-parse HEAD` must equal the prompt's SHA — on either failure it
  writes NOTHING and reports why.
- Job, per requirement: (a) does the `test:` command genuinely assert the
  `must:` — read the test, hunt theater (a test that passes when the
  behavior is broken is a mismatch even when green); (b) does actual
  behavior match the must — read the owned code, run a requirement test or
  a spot probe via Bash where reading is not enough; (c) `manual: true`
  requirements: record the human outcome RELAYED VERBATIM from the spawn
  prompt as `RN (manual): human confirmed — <outcome>`; no outcome in the
  prompt → that requirement is unconfirmed → verdict mismatch. Then:
  (d) docs truthfulness — every owned doc's claims checked against
  behavior; (e) existence ≠ activation — anything the feature installs must
  show firing evidence, not files-on-disk.
- Output format, pinned (the gate parses the first two; F-003/F-010
  precedent for the rest):

  ```
  ## Acceptance review

  - verdict: match|mismatch
  - reviewed-sha: <head sha>
  - date: YYYY-MM-DD
  - R1..Rn: one note each — what the test genuinely asserts / where
    behavior or docs diverge; manual ones as pinned above
  - docs: the docs-truthfulness note
  - notes: residual debts, pending follow-through, self-catch evidence
  ```

  `verdict: match` requires every requirement individually clean — one
  mismatched or unconfirmed requirement makes the whole verdict mismatch
  (per-requirement notes still written so the fix is targeted).

### skills/completing/SKILL.md — the completing knowledge

The sequence above as the durable contract (the router points here), plus
the why: mechanics prove linkage/co-change, the verifier owns content truth,
the human owns acceptance. Carries verbatim-pinned lines the tests tripwire:
checks-first ordering, stop-on-red, the one-writer rule for
verdict/reviewed-sha, the unconfirmed-manual → mismatch rule, the
staleness/re-run rule with the feature-file exclusion, the
one-commit-review-plus-flip rule, shipped ≠ accepted. States plainly which
enforcement is structural (gate at merge: verdict, ancestry, two-part
freshness, flip-own-features — F-003) and which is prose + checkpoint +
verifier evidence (everything session-side). Named residual (A5): post-review
edits to the feature file ITSELF (e.g. softening a `must:`) escape both the
session staleness check and the gate's mirror of it — accepted residual,
owned by human merge review; closing it with enforcement code is the
accretion pattern, refused.

### docs/workflow.md — the /af:done section (shared ownership, F-010 pattern)

`## /af:done — acceptance & shipped flip (F-011)`: the you-type/what-happens
table, the honest split (pytest = content tripwires; firing = activation
checkpoint; verdict/freshness at merge = the F-003 gate, structural; content
truth = verifier + human merge), the mismatch and stale paths, the manual-
requirement protocol, and the ratchet extension: from F-011-shipped onward,
shipped flips ride /af:done — hand-running the verifier ceremony the way
F-003..F-010 did becomes a skipped-rule candidate under the promotion rule.
F-011's own flip is the first mandatory in-repo use.

## Tests — tests/test_done_command.py (5 nodes, all labeled tripwires)

The F-009 pattern verbatim: /af:done ships zero backend code, so every node
is a labeled content TRIPWIRE — it pins that the instructions exist and
stay, never that a session obeys them. Firing is the activation checkpoint's;
the merge-time verdict/freshness enforcement is F-003's gate and is NOT
re-claimed here (test_gate.py owns it); content truth is verifier + human.
Real-repo budget assertions are DELTAS, never a global == [] (F-007 C10).
One deliberate exception to prose-only (C1/C7): two COMPATIBILITY round-trips
that call the real F-003 parser, because "the format the verifier writes is
the format the gate reads" is a testable claim, not a behavioral one.

- `test_runs_check_and_tests_first` (R1): router text orders
  `af check --all --strict` before the verifier spawn (index comparison,
  F-009 save-before-review pattern); the stop-on-red line and the no-fix-loop
  defer to F-012 are present; the clean-tree and in-progress preconditions
  pinned; skill carries the same ordering.
- `test_verifier_writes_acceptance_review` (R2): agents/verifier.md exists
  with `name: verifier`, the pinned tools line, fresh-context language, the
  single-Edit-target license + honest label, the wholesale-replace rule, the
  skeptical re-derive stance (empty porcelain + SHA equality, else writes
  nothing), and the pinned output format (verdict grammar `match|mismatch`,
  `reviewed-sha:`, per-requirement notes); router + skill both carry the
  one-writer rule (the session never writes verdict/reviewed-sha). PLUS the
  C1 round-trip: the exact sample block pinned in agents/verifier.md is fed
  through `af_lib/gate.py`'s actual review parser and must yield
  verdict `match` + the sample SHA — format drift on either side goes red
  here, not at commit 4's CI run.
- `test_refuses_mismatch_or_stale_sha` (R3): the mismatch path pinned (relay
  notes, commit review as evidence, stays in-progress, no flip) and the
  staleness mechanic pinned as the two LITERAL commands (C2: `git rev-parse
  HEAD` equality + porcelain listing exactly the feature file — the commands
  are tripwired verbatim, not the sentiment) in router + skill; in-test
  comment names the gate as the structural half so nobody mistakes the
  tripwire for enforcement. PLUS the C7 round-trip: a fixture feature file
  with `status: in-progress` carrying a `verdict: mismatch` review produces
  zero gate findings on a range that doesn't flip it — committed mismatch
  evidence is verified inert, not assumed.
- `test_manual_requirements_recorded` (R4): the manual protocol pinned —
  human asked at /af:done before the verifier spawn, outcomes passed and
  recorded verbatim (`(manual): human confirmed`), unconfirmed → mismatch,
  never auto-confirmed (the F-013 headless consequence stated).
- `test_flip_rides_in_feature_pr` (R5): the one-commit review+flip rule, the
  never-a-separate-state-commit line, the commit-message shape, and
  shipped ≠ accepted pinned in router + skill; budget deltas on the real
  repo (no budgets finding naming commands/skills/CLAUDE.md/LOC; agents
  censused with no cap, F-007 C7 precedent) and existence of the three new
  files — the counts 5/12 commands, 3/8 skills, zero counter-LOC are
  PLAN-TIME FACTS, never test assertions (C6: exact-count assertions would
  make F-012's build.md break F-011's shipped test — a hand-maintained
  mirror of repo state).

Full suite + `af check --all --strict` green at every commit. LOC delta = 0
(no bin/ af_lib/ .githooks/ hooks/ lines change), leaving F-012's headroom
untouched at ~2130/3000. Any post-review addition names its offset.

## Commits (small batches, 5–10 files)

Gate-scope note (F-010 C9 precedent): the linkage gate runs on the PR range
(ci.yml `--gate origin/main...HEAD`); per-commit greenness is suite
discipline. By PR end every owns leg intersects the range.

1. feat(F-011): commands/done.md + agents/verifier.md +
   skills/completing/SKILL.md + tests/test_done_command.py + status flip
   `backlog → in-progress` (5 files; every owns glob matches — docs/
   workflow.md already exists from F-008).
2. docs(F-011): workflow.md /af:done section + [Discovered] entries via
   `af spec evolve` (checkpoint contract, ratchet extension, zero-LOC
   budget note).
3. ACTIVATION CHECKPOINT (ordering gate, F-007..F-010 precedent): a fresh
   session runs /af:done from the dogfooded plugin against a scratch repo.
   Fixture pinned: `af init`; one feature `in-progress` with one pytest-able
   requirement and one `manual: true` requirement, owning a tiny
   code+test+doc triple; a plan file present. `af init` vendors the checker
   to `./bin/af` in the target repo (verified pre-plan: init.py `_vendor` +
   its CLAUDE.md append reference `./bin/af` — C3), and the fixture setup
   asserts `./bin/af check --all --strict` actually runs there BEFORE
   scenario (i) begins. Three scenarios, in order:
   (i) RED — the requirement test failing → /af:done stops after
   `af check --all --strict`, no verifier spawned, no flip; (ii) GREEN —
   test fixed, human confirms the manual requirement → verifier writes
   `## Acceptance review` with verdict: match + the scratch head SHA +
   manual outcome recorded, review + flip land as ONE commit; (iii) STALE —
   amend an owned file after a fresh review, attempt the flip → refused,
   re-run demanded. Zero artifacts in this repo. Only the human starts that
   session: set `blocked:` and stop.
4. chore(F-011): acceptance review + shipped flip — run VIA /af:done itself,
   the first mandatory in-repo use (self-hosting ratchet: the feature ships
   through the door it just built). Its verifier reviews F-011's own
   surfaces; manual requirements: none (all five R's carry pytest nodes).

## Review

Round 1, 2026-08-28 — critic (C1–C8, verdict: shippable-once-fixed) ∥
advocate (A1–A10, verdict: qualified yes; protect set: zero backend/gate
LOC, the one-writer rule, the verifier's tool grant with the single-Edit-
target license and writes-nothing abort stance, checks-first with stop-on-red
and no fix loop, the committed mismatch evidence, unconfirmed-manual →
mismatch, staleness → discard-and-re-run with the feature-file exclusion,
one-commit review+flip, the three-scenario human-started checkpoint, the
self-hosting ratchet). Findings converged — no blocker, no contested finding
(C2 and A4 are the same fix; no critic fix touches the protect set) — no
round 2. All dispositions applied to the sections above (REVISION 1).

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Verifier output format pinned against a parser never round-tripped (major) | Accepted — the R2 test node feeds the exact pinned sample through `af_lib/gate.py`'s real review parser and asserts verdict + SHA extraction; labeled a compatibility round-trip, the one deliberate exception to prose-only tripwires. Replaces the asserted-not-tested compatibility claim |
| C2 | Step-5 staleness check unpinned — improvised at build time (major) | Accepted (= A4) — pinned as two literal commands: head-SHA equality + porcelain listing exactly the feature file; the commands are tripwired verbatim in the R3 node. Honest label added: the exclusion is the whole feature file, not the review section. Replaces the prose sentiment |
| C3 | `./bin/af` in the router vs the af-init scratch repo — unverified platform assumption (major) | Accepted, resolved by verification — af init vendors the checker to `./bin/af` (init.py `_vendor`; its CLAUDE.md append says `./bin/af status`); checkpoint fixture now asserts the pinned command runs before scenario (i). No router change needed — the path is real everywhere af init ran |
| C4 | Post-flip check red has no pinned consequence — silence is permission (minor) | Accepted — pinned in step 6: any finding after the flip commit = flip unsound; amend/revert and re-run from step 1. Replaces the relay-and-drift gap |
| C5 | Verifier abort path has no session-side consequence (minor) | Accepted — pinned in step 4: relay reason verbatim, no flip, re-run from step 1 with a FRESH head; re-spawning against the same stale head named as the refused improvisation |
| C6 | Census absolutes in a test = cross-feature coupling (minor) | Accepted — counts labeled plan-time facts; tests assert budget deltas + file existence only, never exact counts. Replaces the mirror-shaped assertion risk |
| C7 | Committed mismatch review assumed inert for in-progress features (minor) | Accepted — folded into the round-trip pair: fixture with in-progress status + mismatch review yields zero gate findings on a non-flipping range. Verified, not assumed |
| C8 | Commit steps read as unconditional — no-auto-commit rule unstated (minor) | Accepted — hard line added: every commit in the sequence is proposed to the human; the flip commit is never made without approval |
| A1 | Zero-LOC is the spine; hardening fixes would be accretion | Honored — no accepted fix adds af_lib/gate code; C1/C7 are test-only |
| A2 | Verifier tool grant is load-bearing; resist narrowing | Honored — grant unchanged; no reviewer proposed narrowing |
| A3 | Router routes mismatch to /af:build, which doesn't exist (ANTIPATTERNS 14) | Accepted — rephrased: "the build workflow (manual per the founding plan until F-012 ships; /af:build thereafter)" |
| A4 | Staleness guard should be the two mechanical commands, not prose | Accepted — same fix as C2 |
| A5 | Feature-file exclusion leaves an honest hole (post-review must-softening); name it, don't code it closed | Accepted — one sentence in the skill's honest split names the residual and its owner (human merge review); enforcement-code closure explicitly refused |
| A6 | Router/skill verbatim co-presence is mirror-adjacent but test-enforced — keep both copies | Honored — no dedupe; the tripwires make drift loud |
| A7 | Mismatch-evidence commit is the anti-skip mechanism; don't simplify away | Honored — kept, rationale strengthened in step 4 |
| A8 | Unconfirmed-manual → mismatch is F-013's boundary pinned early; protect verbatim | Honored — pinned in router, skill, and verifier output rules; R4 node tripwires it |
| A9 | Router estimate is tight; growth must offload to skill, never trim hard lines | Accepted — overflow rule stated at the top of the router design (estimate ~32 lines) |
| A10 | Scope integrity confirmed — capability present, exclusions homed, checkpoint proves firing, budgets named | Honored — unchanged |
