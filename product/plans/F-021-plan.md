# Plan: F-021 — Kickoff, evolution R7–R8 (kickoff after init; which command comes first)

Feature: `product/features/F-021-kickoff-vision-from-foundation-docs-or-interview-sparred-then-formal-or-discovery-exit.md`
(R1–R8; effective lenses: code-quality, security, simplicity, testing — project defaults;
`platforms:` unset, so no domain doc loads). R1–R6 shipped 2026-09-22 under
`product/plans/F-021-plan-v1-shipped-2026-09-22.md` (renamed aside by this plan's commit, the
F-005/F-023 precedent); this plan changes R1–R6 nowhere. Founding context: the first external
adopter (2026-09-27) installed the plugin, ran `/af:init` as README told them to, then
`/af:kickoff` refused on its not-af-managed precondition and they deleted init's output to get
through — the `[bug][human]` Ideas line, milestone 2 item 1 (LOG 2026-11-05). The 2026-11-05
scratch-repo probe recorded on the feature file is the ground truth this plan pins: a
formal-initialised repo holds `F-001-adopt-af.md` alone and no VISION.md, its `af init` rerun
prints a `skip:` line per scaffold step (then its self-verify report), and `af init --discovery`
refuses it; a discovery-initialised repo holds the skeleton VISION.md with `af.json` phase
discovery, its rerun skips VISION.md, and the formal `af init` refuses it (graduate first).
Refusals in `af_lib.init.run_init` are `RuntimeError`s with nothing written (its docstring);
`bin/af` turns them into `error: …` on stderr and exit 1.

## Goal

`/af:kickoff` works on a repo that `/af:init` has just scaffolded, in either lifecycle, and the
three docs an adopter reads first agree on which command comes first. Nothing new is built: the
command's precondition learns one more legal state ("freshly initialised"), its exit step reads
that state from the same file facts instead of asking, and three docs gain the same one
sentence. Truth ownership is unchanged from v1: the session owns the conversation and the
VISION prose; `af init` owns every scaffold write and already refuses the wrong exit on its own;
pytest pins the instruction text, executes the one check the text delegates to code, and
asserts every init fact the text relies on; the activation checkpoint (one scratch repo per
lifecycle, human-run) proves a fresh session fires the prose; the verifier and the human merge
own content truth.

Why the exit is fixed up front rather than left to init's refusal (simplicity-1): the exit
question comes after the interview and the panel. Without the fixed exit a human on a
formal-initialised repo can pick discovery, spend the whole interview, and meet init's refusal
at step 5 with the vision already written. Two file facts read at step 4 cost nothing and spare
that; the refusal stays as the backstop, never the primary.

## Scope

Covered: R7 (the freshly-initialised precondition and the exit it fixes), R8 (the entry-point
sentence in README.md, docs/adoption.md, docs/kickoff.md).

NOT in scope, with homes:
- Re-kickoff of a product whose VISION.md carries content — still refused (v1 scope line
  stands); only init's untouched skeleton is accepted.
- A graduating-phase repo, a discovery repo whose VISION.md was edited or deleted — "any other
  managed state" still stops naming `./bin/af status`; evolving a vision is `/af:spec`'s or the
  human's.
- Teaching `af init` to detect or run kickoff — init stays a scaffolder (F-005); the fix is on
  kickoff's side and in the docs.
- Making `af init` (formal) accept a discovery repo or vice versa — those refusals are the
  mechanism this plan relies on, not a bug (F-005/F-020 own them).
- A backend predicate (`af kickoff-state` or similar) — refused as the accretion pattern
  (ANTIPATTERNS 9): the state is file facts the session reads directly, and the one
  non-trivial check (skeleton byte-equality) is a one-line `python3 -c` against the vendored
  `af_lib.init.VISION_SKEL`, executed by the test (Surface 5) rather than wrapped in a command.
- /af:kickoff's interview, panel and exit mechanics (R2–R5) — untouched.

## Design

### Surface 0 — spec amendment and Notes lines riding the plan commit (C3, r2C1, r2A2)

R7's clause "its af init rerun prints only skip: lines" was false by one line: the rerun ends
with `did: self-verify (pre-commit hook fired clean)` after an `af check:` line (the 2026-11-05
probe). The plan commit amends R7 to "its af init rerun prints a skip: line for every scaffold
step, then its self-verify report" with a dated Notes line via `af spec evolve` (a shipped
feature's requirement change needs the dated entry in the same diff — gate rule). R7's
"byte-equal" wording stands: Surface 1's check compares bytes (security-3). A second dated
Notes line records that activation evidence moved from "the next adopter's run" (the
2026-11-05 spec line) to the two-leg activation checkpoint of `## Commits` 3, chosen at round 1
(C10) — so the feature file carries one activation policy, the plan's.

### Surface 1 — `commands/kickoff.md` (the router)

Step 1's second and third bullets are replaced by the two bullets below, in this order — the
classification first, from file facts alone (no repo code runs), the VISION rule second. Every
other step-1 bullet and every other step stay byte-identical except the additions named
afterwards.

Bullet "managed" (replaces the `not af-managed` bullet) — a closed list of facts per shape (C5);
"holds no files" means no regular file at any depth, an empty directory being fine, and the
test pins that meaning (r2C2):

> the repo's af state is one of three, read from files: **none** — no `product/features/*.md`,
> no `product/baseline.json`, no `.githooks/`, no `<!-- af -->` block in CLAUDE.md, no
> `product/af.json` (the predicate `af init --discovery` refuses on, plus af.json); **formal,
> freshly initialised** — `product/features/` holds exactly `F-001-adopt-af.md`,
> `product/plans/` is absent or holds no files (an empty directory is fine), `product/af.json`
> is absent, and `product/VISION.md` is absent; **discovery, freshly initialised** —
> `product/af.json` carries `"phase": "discovery"`, `product/features/` is absent or empty,
> `product/plans/` holds no files (an empty directory is fine), and `product/VISION.md` exists.
> Any other state → stop naming `./bin/af status` (a managed repo that is past init's own
> output is not kickoff's).

Bullet "vision" (replaces the `product/VISION.md absent` bullet; an absent VISION.md in the
discovery shape is "any other state" above — r2C3, R7 as written):

> `product/VISION.md`: in state **none** or **formal** it must be absent — present → stop: "a
> vision exists — kickoff is for a product with none; evolve it by hand or via /af:spec". In
> state **discovery** it must be init's untouched skeleton, checked from the repo root with
> `python3 -c 'import sys; from af_lib.init import VISION_SKEL; sys.exit(open("product/VISION.md", "rb").read() != VISION_SKEL.encode())'`
> — exit 0 = the skeleton; any non-zero exit, an import error included, means not the skeleton →
> the same stop. The command runs the repo's own vendored `af_lib`, which in this state is
> init's output (the same code the pre-commit hook init wired already runs), and it is never run
> in any other state.

Step 3 ("Write the draft to `product/VISION.md` (mkdir `product/`)") gains one clause (r2C5,
r2-security-1): "— the only existing file kickoff ever overwrites is the discovery skeleton,
and the check is re-run immediately before the write: in state discovery the same one-liner
must exit 0 again, in state none or formal the file must still be absent; otherwise stop with
step 1's message and write nothing".

Step 4 gains two sentences after "the human chooses through a structured question …"
(r2-code-quality-2: step 4 re-classifies by step 1's lists, it does not restate them):

> Re-read the files and classify them by step 1's lists again (state is derived, never
> recalled): state `discovery` → the discovery exit is the only one offered; state `formal` → the
> formal exit is the only one offered — the recommendation sentence's one reason is then "init
> already ran in this lifecycle", and the structured question carries that exit and stop. The
> other exit is not offered because `af init` itself refuses it (`af init --discovery` on an
> af-managed repo: "already af-managed"; the formal `af init` on a discovery-phase repo:
> "graduate with ./bin/af init --graduate"); should init refuse the offered exit anyway, relay
> the refusal verbatim and stop naming `./bin/af status` — never switch exits on the fly.

Step 5 gains one sentence per exit, at the end of each bullet (A2, C4 — no "only" claims):

- Discovery: "In a discovery-initialised repo nothing changes here: the draft replaced the
  skeleton in step 3, so init prints the same `skip: product/VISION.md (exists)`."
- Formal: "In a formal-initialised repo the rerun prints a `skip:` line per scaffold step —
  `skip: starter feature (feature files exist)` and, when the baseline was written at init,
  `skip: baseline (product/baseline.json exists)` among them — then its self-verify report;
  relay them. Commit A carries the vision, the LOG line and whatever of init's output is still
  uncommitted; a baseline init skipped for want of a HEAD is written by the rerun after commit A
  exactly as the bullet above already says."

Exact strings pinned for the test (each a whole pairing, so swapping exits breaks the pin —
testing-4): `freshly initialised`, `holds exactly \`F-001-adopt-af.md\``, `an empty directory
is fine`, `a vision exists`, `from af_lib.init import VISION_SKEL`, `"rb"`, `an import error
included`, `re-run immediately before the write`, `state \`discovery\` → the discovery exit is
the only one offered`, `state \`formal\` → the formal exit is the only one offered`, `already
af-managed`, `graduate with ./bin/af init --graduate`, `never switch exits on the fly`,
`skip: starter feature (feature files exist)`.

`test_command_wiring`'s needles (C8), checked against the two replaced bullets: `af init
--discovery` and `product/VISION.md` sit in both the old and the new bullets and elsewhere in
the router; none of the other six needles is in the replaced text. No existing needle changes.

### Surface 2 — `skills/kickoff/SKILL.md`

The `## Exit rule — recommend, never decide` section gains one closing paragraph (nothing else
in the skill changes):

> A freshly initialised repo (router step 1's state `formal` or `discovery`) has no choice to
> recommend: the init already run names the exit, and the other exit is refused by `af init`
> itself. State that as the one reason and offer that exit and stop.

Pinned string: `the init already run names the exit`.

### Surface 3 — `docs/kickoff.md` and `docs/workflow.md` (owned docs)

- docs/kickoff.md intro, last sentence becomes: "Re-kickoff of a product that already has a
  vision is out of scope: the command refuses when `product/VISION.md` carries anything but
  init's untouched discovery skeleton."
- A new section right after the intro, `## Which command comes first`, carrying the pinned R8
  sentence (Surface 4) plus: "Kickoff after `/af:init` is the supported order too: a freshly
  initialised repo is accepted and the init already run fixes the exit (preconditions below)."
- Preconditions table (the router owns the definitions — cq-2, r2-code-quality-1; the table
  names the shapes and points, it restates no fact list): the `product/VISION.md exists` row
  becomes "`product/VISION.md` exists and is not init's untouched discovery skeleton (byte-equal
  to `af_lib.init.VISION_SKEL`; checked only in the discovery shape)"; the "already af-managed"
  row becomes "af-managed beyond init's own output (the closed fact lists are
  commands/kickoff.md step 1)"; a new row "freshly initialised by `/af:init`, in either
  lifecycle — shapes defined in commands/kickoff.md step 1" with refusal column "accepted — the
  init already run fixes the exit; the other is not offered (init refuses it)".
- The exit table's two rows each gain the step-5 sentence from Surface 1, shortened.
- The `Tripwires (pytest-asserted TEXT)` bullet (line 134 area) gains the two new nodes by name
  with one clause each (C7).
- docs/workflow.md line 20's precondition summary "(a git repo, no VISION.md, not af-managed)"
  becomes "(a git repo; no VISION.md or init's untouched skeleton; not af-managed, or freshly
  initialised by `/af:init`)" (C7); nothing else in that file changes.

### Surface 4 — README.md (NFR-001's doc) and docs/adoption.md (F-005's doc)

The pinned R8 sentence, verbatim in all three docs (docs/kickoff.md's copy is in Surface 3):

> Which command comes first: a new product with no vision runs `/af:kickoff` first (it runs
> `af init` at its exit); an existing codebase runs `/af:init`.

- README.md: inserted as its own paragraph directly after the install code block and BEFORE
  the paragraph that opens "Then, in the repo you want to adopt it in, run `/af:init`" (C9: a
  linear reader meets the choice before the instruction that misled the adopter).
- docs/adoption.md: inserted as its own paragraph directly after the first body paragraph
  (the one ending "0 means the wiring demonstrably fires."), followed by one pointer sentence:
  "Kickoff is described in [kickoff.md](kickoff.md)."

The sentence then has three homes by R8's requirement — the one duplication this plan carries
on purpose (simplicity-4), pinned identical by `test_entry_point_docs`; docs/kickoff.md's copy
is the one the other two point at (README via its docs links, adoption via the pointer).

Cross-feature etiquette (the 2026-10-20 coordinated-edit precedent recorded on this feature):
the unit records one dated Notes line on NFR-001 and one on F-005 via `./bin/af spec evolve
<ID> --discovered "coordinated F-021 R8 edit (2026-11-05): <file> gains the entry-point
sentence; owned text otherwise untouched"`. The gate's owned-file drift check is satisfied by
those feature files changing in the same range; the verifier of this PR reads both lines.

### Surface 5 — `tests/test_kickoff.py` (two new nodes appended, nothing else edited)

Determinism (testing-5): every tmp repo is `tmp_path`-rooted, made with the file's existing
helpers `git` (identity injected per call) and `commit_all` from `tests/test_init.py`;
`init.run_init(root, …)` takes the root explicitly; the one-liner runs through `subprocess.run`
with `cwd=root`, `capture_output=True` and an `env` copy with `PYTHONPATH` removed
(r2-security-2); output of `run_init` is read through `capsys`.

`test_fresh_init_precondition` (R7) — three parts in one node (cq-4 considered; the spec names
one node, assertion messages name the part and lifecycle):

1. Text tripwires (`ws()`-collapsed): every pinned string of Surface 1 in the router; `the init
   already run names the exit` in the skill; in `docs/kickoff.md` the strings `freshly
   initialised` and `VISION_SKEL`; in `docs/workflow.md` `freshly initialised`. The literal
   filename the router quotes equals `init.STARTER` (cq-2: one owner).
2. The one-liner, executed (C1, A1, cq-1, testing-1, security-2): the test extracts the
   `python3 -c '…'` command from the router text with a regex (never retyped) and runs it with
   `cwd=root`: on a discovery-initialised tmp repo → exit 0; after one byte of VISION.md changes
   → non-zero (the write-time re-check of step 3 is this same run — r2-security-1); after
   VISION.md is rewritten with CRLF line endings → non-zero (bytes, not text); in a plain git
   repo with no `af_lib/` whose VISION.md is exactly `init.VISION_SKEL.encode()` → non-zero AND
   stderr contains `ModuleNotFoundError` (only the import can fail there — r2-security-2). Also
   asserted: `af_lib/init.py` exists in both init-made tmp repos.
3. The init facts in the state kickoff reruns init in (C2, C3), every fact of each shape's
   router list asserted right after the fresh init (r2C2, r2A4, r2-testing-1): formal — a
   committed tmp repo, `run_init(root)` → the feature dir holds exactly `[init.STARTER]`,
   `product/plans/` absent or without regular files (`rglob("*")` yields no file),
   `product/af.json` absent, VISION.md absent; then a non-skeleton VISION.md is written (step
   3's state; the LOG line comes after the rerun in step 5, so none is written here — r2C4) and
   `run_init(root)` runs again → returns 0, every captured line starts with `skip:` except those
   starting with `af check:` or `did: self-verify`, both quoted skip lines present verbatim,
   VISION.md bytes unchanged; `init.run_init(root, discovery=True)` on it raises `RuntimeError`
   matching `already af-managed`. Formal, zero-commit variant (r2C6, C4): a tmp repo with no
   commit, `run_init(root)` → `skip: no HEAD yet` printed, no `product/baseline.json`, the same
   four shape facts hold; after `commit_all` the rerun prints `did: product/baseline.json` —
   the step-5 sentence's claim. Discovery — `run_init(root, discovery=True)` → VISION.md bytes
   equal `init.VISION_SKEL.encode()`, `product/af.json` phase `discovery`, no feature dir or an
   empty one, `product/plans/` without regular files; then the skeleton is replaced by a
   non-skeleton draft and `run_init(root, discovery=True)` runs again → returns 0, prints
   `skip: product/VISION.md (exists)`, VISION.md bytes unchanged; `run_init(root)` on it raises
   `RuntimeError` matching `graduate with`. Should any shape fact fail against init's real
   output, the closed list in Surface 1 is amended, never the assertion (r2C2).

`test_entry_point_docs` (R8): the pinned sentence, `ws()`-collapsed, appears exactly once in
each of README.md, docs/adoption.md, docs/kickoff.md; README: its index is greater than the
install block's "`/plugin install af@agentic-af`" and smaller than the index of "Then, in the
repo you want to adopt it in, run `/af:init`" searched from the install block onward (r2C7) —
the one placement that answers R8's intent, the reason the pin exists (A3/C9); adoption: its
index is greater than that of "0 means the wiring demonstrably fires."; kickoff.md: its index
is greater than that of `## Which command comes first` and smaller than the next `## `
(testing-6). Honest label: a tripwire on text — it proves the sentence is present and placed,
not that an adopter reads it.

Seen-red requirement (testing-3), per part, reported by the implementer in its summary: part 1
red on the untouched router (missing strings) and, on a scratch copy of the edited router, with
the two step-4 pairings swapped (the pairing pins break); part 2 red with the one-liner's
`!=` flipped to `==` on a scratch copy of the router; part 3 red on a scratch copy of
`af_lib/init.py` with the `already af-managed` raise removed, and with the discovery-phase
refusal removed; R8's node red on the untouched README.

### Lens self-report

- code-quality: files whose one-line job changes: none; facts with two homes: the entry-point
  sentence (three, by R8, pinned identical), the starter filename (router prose and
  `init.STARTER`, pinned equal by the test), init's refusal and skip strings (router prose,
  pinned against init's real output by the test's part 3); the docs/kickoff.md table and step 4
  restate no fact list — both point at step 1's lists (r2-code-quality-1/2).
- security: trust-boundary crossings added or changed: two — (1) kickoff overwrites an
  existing file (the skeleton) where it never did, controlled by byte-equality with the vendored
  skeleton checked at step 1 AND re-run immediately before the write (r2-security-1), hostile
  cases executed in the test (one-byte edit, CRLF, missing module); (2) the one-liner executes
  the repo's own `af_lib`, controlled by running it only in the discovery shape, where that
  package is init's output and the pre-commit hook already runs it. Threat accepted without a
  control (security-4): a contributor who edits the vendored `VISION_SKEL` to match a real
  vision — accepted, because whoever edits `af_lib/` controls the gate itself, VISION.md is
  tracked, and the write-time re-check plus commit A's diff show the overwrite.
- simplicity: new moving parts — 0 files, 0 flags, 0 hooks, 0 config keys, 0 backend
  predicates; the largest new text part is the three-shape fact list in step 1, the only
  encoding of "freshly initialised" anywhere (no code duplicates it — r2-simplicity-1); the
  rest: one step-3 clause, two step-4 sentences, two step-5 sentences, one skill paragraph, one
  doc section plus three table rows, one workflow clause, the three-copy sentence, two
  coordinated Notes lines; tests: two nodes; one checkpoint entry. What the plan deletes or
  replaces: the "VISION.md exists → stop" bullet and the "not af-managed" bullet are replaced in
  place (narrowed, not stacked), the exit question loses an option in the fixed cases, and
  round 1's "record the init state" variable is gone (derived at step 4 instead). Refused
  smaller design: dropping the fixed exit and letting init refuse at step 5 — see the Goal's
  last paragraph. Deletion drill (simplicity-5): removing R7–R8 a year out means reverting two
  router bullets and five sentences, one skill paragraph, one doc section, one README and one
  adoption paragraph, and two test nodes — the doc sentence copies are inherent to R8, the rest
  is one unit's diff.
- testing: `must:` lines whose test covers only the happy path: 0 of 2 — R7's node executes
  the skeleton check against three hostile inputs, asserts every shape fact against init's real
  output and both init refusals beside the two accepted shapes; prose-only stop branches with no
  test (testing-2): a second feature file, a plan file, a graduating phase, a deleted skeleton,
  the none/formal "a vision exists" stop beyond its pinned string — owned by the activation
  checkpoint and the verifier, never claimed by pytest.

## Tests

| Req | Node | Genuinely asserts | Cannot assert (owner) |
|---|---|---|---|
| R7 | `tests/test_kickoff.py::test_fresh_init_precondition` | the pinned precondition and exit pairings exist in router, skill and docs; the router's one-liner, extracted and executed, accepts the skeleton and refuses a one-byte edit, CRLF and a missing module; in tmp repos every shape fact holds against init's real output and the init facts hold in the state kickoff reruns init in (formal rerun all-skip plus self-verify with a draft present, the zero-commit baseline rerun, discovery refused on it; skeleton bytes and phase, discovery rerun skips the replaced draft, formal refused on it) | that a session classifies the state, re-checks before the write and offers only the fixed exit (activation checkpoint; verifier) |
| R8 | `tests/test_kickoff.py::test_entry_point_docs` | the identical sentence in README.md, docs/adoption.md, docs/kickoff.md, each at its pinned place | that an adopter reads it (human) |

R1–R6: unchanged, their nodes keep passing (the unit appends to `test_kickoff.py` only;
`test_command_wiring`'s needles all survive the router edit — Surface 1's C8 check).

## Commits

Feature status stays `shipped` throughout (the evolve shape: F-002, F-005, F-010, F-023
precedent — re-verified at `/af:done`, no flip).

1. **Plan commit** (this file, the v1 rename, the R7 amendment and the activation-policy
   Notes line): `plan(F-021): R7–R8 — kickoff after init, the entry-point sentence`.
2. **Unit 1 — the whole evolution, one batch (10 files)**: `commands/kickoff.md`,
   `skills/kickoff/SKILL.md`, `docs/kickoff.md`, `docs/workflow.md`, `README.md`,
   `docs/adoption.md`, `tests/test_kickoff.py` (two nodes appended), the F-021 feature file
   (any `[Discovered]` line the implementer records), `product/features/NFR-001-constitution-docs.md`
   and `product/features/F-005-init-adoption.md` (one coordinated-edit Notes line each, via
   `af spec evolve`). Verify: `./bin/af check --all --strict` — R7 and R8 go from exit 4 to
   green in this unit; the gate preview `./bin/af check --fast --strict --gate <range>` is run
   before the commit is proposed because README.md and docs/adoption.md are foreign owned docs.
   Commit: `feat(F-021): kickoff accepts a freshly initialised repo, the init already run fixes
   the exit; the entry-point sentence in README, adoption and kickoff docs (R7, R8)` with the
   `Lens-Review:` trailer. Sync-Waived trailers for NFR-001 and F-005 are NOT expected: both
   feature files change in the range (the Notes lines), which is the co-change the gate reads.
3. **ACTIVATION CHECKPOINT** (human-run, C10; the F-021 v1 and F-005 R13 shape): in two
   scratch repos, from a plugin install of this branch, each with one commit before init so the
   baseline is written — (a) `/af:init` then IMMEDIATELY `/af:kickoff <pitch.md>`, no commit in
   between (the founding adopter's sequence — r2A3), to the formal exit: the session names the
   state, runs no one-liner, offers the formal exit and stop only, init's rerun relays `skip:`
   lines and commit A carries the vision, the LOG line and init's uncommitted output; (b)
   `/af:init --discovery` then immediately `/af:kickoff <pitch.md>` to the discovery exit: the
   one-liner exits 0 at step 1 and again before the write, the skeleton is overwritten by the
   draft, `af init --discovery` prints `skip: product/VISION.md (exists)`. Each leg's outcome
   lands as a dated `[Discovered]` line on the feature file via `af spec evolve`; `/af:build`
   sets `blocked:` naming this entry when it is unrun, and `/af:done` runs after the lines
   exist. The human's authorization of 2026-11-05 covers commits, not checkpoints — this entry
   is the one human step of the item.
4. `/af:done F-021` — the evolve route: specialist diff panel, verifier re-review of R1–R8 at
   head, review commit, no flip.

## Review

**Round 1** — critic: shippable-once-fixed (C1–C10: 5 major, 5 minor); advocate: qualified yes
(A1–A7; protect set: both freshly-initialised shapes accepted and any other managed state
stops; the exit fixed by the init already run with init's refusals untouched; only the untouched
skeleton ever overwritten; no backend predicate, flag, hook or key; the identical R8 sentence in
all three docs; coordinated-edit Notes lines on NFR-001 and F-005; R7's test asserts both
refusals; the single unit, the evolve shape, no checkpoint — r2A6); code-quality:
shippable-once-fixed (2 major, 3 minor); security: shippable-once-fixed (2 major, 2 minor);
simplicity: shippable-once-fixed (2 major, 3 minor); testing: shippable-once-fixed (3 major, 3
minor). 37 findings, 0 blockers. One contest: C10's suggested fix (a scratch-repo checkpoint
per lifecycle) is the fix A6 forbids — accepted as C10 on ANTIPATTERNS 5 and 13 (the founding
bug was found by exactly such a run; "the next adopter's run" is an untracked event, not
evidence), the checkpoint being a `## Commits` entry and not a `manual: true` requirement, so
the spec's requirement set and A6's substance hold (restated on these grounds per r2A1 — the
round-1 wording leaned on who made the spec decision, which the artifacts cannot show). Result:
**not converged: contest** — round 2 audits.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | the one-liner is never run; vendored-af_lib claim unverified; import error unhandled (major) | accepted — §Surface 5 part 2 executes the extracted command (exit 0 / one-byte / CRLF / no module), asserts `af_lib/init.py` exists; §Surface 1 vision bullet: non-zero incl. import error → stop |
| C2 | init facts tested in the wrong state (major) | accepted — §Surface 5 part 3 writes a non-skeleton draft before each rerun (no LOG line: step 5 appends it after init — r2C4), asserts exit 0, skip lines, VISION bytes unchanged |
| C3 | quoted init strings untied; "only skip: lines" false (major) | accepted — §Surface 0 amends R7 (self-verify report), §Surface 1 step 5 reworded, §Surface 5 part 3 asserts both skip lines, `already af-managed`, `graduate with` verbatim |
| C4 | uncommitted scaffold undecided (major) | accepted — §Surface 1 managed bullet is file facts regardless of commit state; step 5 formal sentence covers both (no "only"); §Surface 5 part 3 zero-commit variant (r2C6) |
| C5 | shapes not a closed list (minor) | accepted — §Surface 1 managed bullet lists every fact per shape (plans without files, af.json absent/phase, VISION present/absent); stop examples dropped |
| C6 | init state recalled, not derived (minor) | accepted (first option) — "Record the init state" bullet and needle deleted; §Surface 1 step 4 re-classifies by step 1's lists; refusal recovery = relay and stop |
| C7 | docs/kickoff.md tripwire list and docs/workflow.md left out (minor) | accepted — §Surface 3 last two bullets |
| C8 | needle survival unverified (minor) | accepted — §Surface 1 last paragraph: grep done, none change |
| C9 | README placement after the misleading paragraph (minor) | accepted — §Surface 4: before the `/af:init` paragraph; §Surface 5 R8 pins install < sentence < that paragraph's opening text |
| C10 | activation deferred to an untracked event (major) | accepted — §Commits 3 ACTIVATION CHECKPOINT, human-run, outcomes as `[Discovered]` lines; contested A6 (round paragraph), upheld by r2C1 and r2A1 |
| A1 | run the router's exact snippet in the test, replace the text pin (major) | accepted — §Surface 5 part 2 (extracted by regex, never retyped); the import-string pin stays as part 1's cheapest early signal, the executed run is the proof |
| A2 | formal step-5 "only skip: lines" / "commit A … only" may be false (major) | accepted — §Surface 1 step 5 formal sentence; §Surface 0 amends R7 |
| A3 | README ordering pin over-specified (minor) | accepted (second option) — §Surface 5 R8 states the reason in one clause; the pin is the one C9 asked for |
| A4 | accept the init-state record; never grow it (note) | superseded — the record is deleted under C6/simplicity-2, a deletion A4 does not forbid; the backend-predicate refusal A4 protects stands (§Scope) |
| A5 | "byte-equal" overstated by text-mode open (minor) | accepted — §Surface 1 one-liner opens `"rb"` and compares to `.encode()`; wording stays byte-equal, now true (with security-3) |
| A6 | no checkpoint or scratch leg as a fix (note) | rejected on ANTIPATTERNS 5/13 grounds (round paragraph) — C10 accepted; no `manual: true` node is added, R7 keeps its pytest node, so A6's substance holds; §Surface 0's second Notes line replaces the feature file's "next adopter's run" policy (r2A2, r2C1) |
| A7 | scope check passes (note) | noted — no change |
| code-quality-1 | one-liner untested, two-place decision (major) | accepted — §Surface 5 part 2 executes the pinned literal (the test-the-literal route the finding derives from the ANTIPATTERNS 9 refusal) |
| code-quality-2 | definition restated in four places (major) | accepted — §Surface 3 table names the shapes and points at the router (one owner, no lists — r2-code-quality-1); §Surface 5 part 1 pins the router's filename == `init.STARTER`; refusal strings pinned against init output (part 3) |
| code-quality-3 | self-report incomplete (minor) | accepted — §Lens self-report code-quality lists every duplicated fact; the ordering rule is gone with C6 |
| code-quality-4 | one node bundles two halves (minor) | rejected — the spec names one node per requirement; assertion messages name part and lifecycle (§Surface 5 head); a split is a spec edit for a localisation gain |
| code-quality-5 | refusal reporting left to the implementer (minor) | accepted — header paragraph: `RuntimeError`, nothing written; §Surface 5 part 3 uses `pytest.raises` matches |
| security-1 | the one-liner runs repo code before the managed check (major) | accepted — §Surface 1 reorders: classification first from file facts, the one-liner only in the discovery shape; self-report counts two crossings |
| security-2 | byte-equality never tested against hostile input (major) | accepted — §Surface 5 part 2: one-byte edit, CRLF, missing module (isolated per r2-security-2) |
| security-3 | compares text, not bytes (minor) | accepted — `"rb"` + `.encode()` (§Surface 1) |
| security-4 | VISION_SKEL tampering neither controlled nor accepted (minor) | accepted — §Lens self-report security names it accepted with the reason |
| simplicity-1 | no quoted cheaper alternative for the fixed exit (major) | accepted (first option) — §Goal last paragraph states why the fixed exit is carried and names the refused smaller design |
| simplicity-2 | the record bullet is a reminder of a gate (major) | accepted — deleted with C6; step 4 derives |
| simplicity-3 | self-report understates moving parts (minor) | accepted — §Lens self-report simplicity counts every text part, test node and the checkpoint entry |
| simplicity-4 | three-copy sentence heavy (minor) | accepted as the single justified duplication — §Surface 4 last paragraph; R8 requires the sentence in each, so adoption keeps its copy |
| simplicity-5 | deletion drill not run (minor) | accepted — §Lens self-report simplicity names inherent vs removable edits |
| testing-1 | the one-liner never run; absent file; CRLF; vendoring claim (major) | accepted — §Surface 5 part 2; the absent-file branch round 1 added was withdrawn under r2C3/r2A5 (an absent skeleton is "any other state" → stop, R7 as written) |
| testing-2 | "any other managed state → stop" untested; self-report understates (major) | accepted — the edited-skeleton boundary is executed (part 2); the remaining stop shapes are named prose-only in §Lens self-report testing, owned by the checkpoint and verifier |
| testing-3 | seen-red incomplete (major) | accepted — §Surface 5 seen-red paragraph names a mutation per part |
| testing-4 | weak oracle: swappable sentences, negative filter (minor) | accepted — pairing pins are whole sentences (§Surface 1 pinned strings); the rerun check is "every line starts with skip: except af check:/did: self-verify" plus both quoted lines verbatim (a full literal would pin vendoring counts that change with every af_lib edit — rejected that half with reason) |
| testing-5 | determinism unaddressed (minor) | accepted — §Surface 5 determinism paragraph |
| testing-6 | R8 placement half-tested (minor) | accepted — §Surface 5 R8 pins adoption and kickoff.md positions |

**Round 2 (audit)** — critic: shippable-once-fixed (r2C1–r2C7: 2 major, 5 minor; r2C1 upholds
the C10-over-A6 resolution); advocate: qualified yes (r2A1–r2A7, protect set of nine: the fix
stays on kickoff's side with no backend predicate; the exit re-derived at step 4 with init's
refusals as backstop and no switching; three closed shapes from file facts before any repo code
runs; the `"rb"` check only in the discovery shape, executed by the test from the extracted
text; the R8 sentence verbatim in all three docs, before the `/af:init` paragraph in README;
docs/kickoff.md's "supported order too" recovery line; the checkpoint as a `## Commits` entry
with both legs, never a `manual: true` node and never dropped; the coordinated Notes lines
without a Sync-Waived shortcut; zero new moving parts); code-quality: shippable-once-fixed (2
minor); security: shippable-once-fixed (1 major, 1 minor); simplicity: shippable (1 minor);
testing: shippable (2 minor). 17 findings, 0 blockers, every round-1 disposition audited
honest (r2A6, r2C's audit paragraph, each specialist's audit) with one record gap (the protect
set, now written out). No blocker or contest raised. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | upholds the C10-over-A6 resolution; the feature's Notes still carry the old activation policy (minor) | accepted — §Surface 0 second Notes line (plan commit) replaces the "next adopter's run" policy; A6's disposition restated on ANTIPATTERNS 5/13 grounds (round-1 paragraph) |
| r2C2 | C5's added facts never checked against init's real output; "holds no files" undefined (major) | accepted — §Surface 1 managed bullet defines "holds no files (an empty directory is fine)"; §Surface 5 part 3 asserts every shape fact after each fresh init, the list amended rather than the test if init disagrees |
| r2C3 | the discovery shape accepts an absent VISION.md, against R7 (major) | accepted (option a) — §Surface 1: the discovery shape requires VISION.md to exist, an absent one is "any other state" → stop; §Scope names it; testing-1's row corrected |
| r2C4 | C2's disposition overstates; a pre-rerun LOG line is not kickoff's state (minor) | accepted — §Surface 5 part 3 writes no LOG line before the formal rerun; C2's row corrected |
| r2C5 | step 3 overwrites on a remembered check (minor) | accepted — §Surface 1 step 3 re-runs the check immediately before the write (with r2-security-1) |
| r2C6 | the zero-commit probe leaves no record when it agrees (minor) | accepted — §Surface 5 part 3 zero-commit variant, in the test itself |
| r2C7 | README ordering pin anchors on a generic substring (minor) | accepted — §Surface 5 R8 anchors on the paragraph's opening text, searched from the install block onward |
| r2A1 | the checkpoint keeps intent; restate A6's rejection on ANTIPATTERNS 5/13 (ruling) | accepted — round-1 paragraph and A6 row restated |
| r2A2 | the checkpoint contradicts the feature's Notes line (minor) | accepted — §Surface 0 second Notes line |
| r2A3 | leg (a) commits between init and kickoff, not the adopter's sequence (minor) | accepted — §Commits 3: no commit between init and kickoff in either leg; one commit before init so the baseline exists |
| r2A4 | closed fact lists unchecked against init (major) | accepted — with r2C2, §Surface 5 part 3 |
| r2A5 | absent VISION.md accepted beyond R7 (minor) | accepted (preferred option) — with r2C3 |
| r2A6 | dispositions honest; the protect set was not recorded (gap) | accepted — both protect sets written into the round paragraphs |
| r2A7 | scope and budget pass (note) | noted — no change |
| r2-code-quality-1 | the docs/kickoff.md row restates the fact lists (minor) | accepted — §Surface 3 row names the shapes and points at the router, no lists; self-report corrected |
| r2-code-quality-2 | step 4 restates step 1's facts in different words (minor) | accepted — §Surface 1 step 4 re-classifies by step 1's lists, pairing pins on the state terms; self-report names it |
| r2-security-1 | the overwrite is checked long before the write (major) | accepted — §Surface 1 step 3 re-runs the one-liner immediately before the write (none/formal: still absent), pinned string `re-run immediately before the write`; §Surface 5 part 2 names the post-exit-0 edit case as that re-check; self-report names the write-time check as crossing (1)'s control |
| r2-security-2 | the missing-module case can pass for the wrong reason (minor) | accepted — §Surface 5 part 2: VISION.md exactly the skeleton bytes, `PYTHONPATH` removed, `ModuleNotFoundError` asserted on stderr |
| r2-simplicity-1 | self-report does not name the fact lists as the largest text part (minor) | accepted — §Lens self-report simplicity |
| r2-testing-1 | five shape facts never asserted (minor) | accepted — with r2C2, §Surface 5 part 3 |
| r2-testing-2 | the "a vision exists" stop not pinned (minor) | accepted — `a vision exists` added to §Surface 1's pinned strings; the branch named in the testing self-report |

outcome: converged (round 2)
