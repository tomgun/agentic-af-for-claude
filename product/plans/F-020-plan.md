# Plan: F-020 — Prototype-first lifecycle: the discovery light loop (re-open, ADR-001)

Feature: `product/features/F-020-prototype-first-lifecycle-discovery-phase-and-graduation.md`
(re-opened 2026-09-26, `status: backlog`; R1/R4 reworded, R9–R15 added; R9, R12 and R13
amended by the round-1 and round-2 Notes entries). Founding context: ADR-001 "Process by
default" (`product/decisions/ADR-001-process-by-default.md`), LOG 2026-09-26 (ADR-001 and
groom entries), the dated Notes entries on the feature. The shipped scope's converged plan
is `product/plans/F-020-plan-v1-shipped-2026-09-14.md` — history for R1–R8's mechanics,
never the plan under review here. Platform doc loaded: `docs/domain/cli-tool.md` (last
commit 2026-09-13, not stale). Lens docs loaded: `docs/lenses/testing.md`,
`docs/lenses/simplicity.md`.

## Goal

A developer in a discovery-phase repo just talks to Claude and gets the loop anyway: a
short proto-plan before code, the code-quality and security lenses applied inline, a test
where the code is testable and an honest `## Untested` line where it is not, a
fresh-context review of the diff before the commit is proposed, one `[proto]` LOG line,
one commit. What the repo GUARANTEES is the trace, not the route: a fail-closed check
that a range touching source also touches a proto-plan or the LOG, run by a discovery
pre-commit git hook, by the discovery CI job over the pushed or PR range, and (F-006's
evolution, out of scope here) a Stop hook. Truth ownership: `af_lib/checks.py` owns the
pure classifier (what is source, what is a trace); `af_lib/gate.py` owns the range and
index plumbing behind `--gate`; `af_lib/init.py` owns the hook and CI templates and the
graduate hand-off; `af_lib/status.py` owns the ledger and the hook-armed render;
`commands/build.md` + `skills/implementing/SKILL.md` own the pinned loop line (two homes,
tripwired identical) and the CLAUDE.md discovery block points at it with its step tokens
tripwired; `agents/auto-reviewer.md` owns the discovery review target; the activation
checkpoint and the verifier own whether a session actually does it.

## Scope

Covered: R1 (reworded: one discovery hook, CI trace step), R4 (reworded: heavy form of
the loop), R9 (amended: pointer in the block), R10, R11, R12 (amended: renames/deletes,
nonzero on unreadable), R13 (amended: the probe accepts a trace refusal as firing proof),
R14, R15. R2, R5, R6, R7, R8 are unchanged in behaviour and re-verified by the existing
tests; R3's render gains the ledger rows of R10 and the `Hooks` row of D2; R5 gains the
hook hand-off of R13.

NOT in scope, and where each lives instead:
- The Stop hook and the hook budget 2 → 3 — F-006 evolution (Ideas, ADR-001 decision 5).
  A failed checkpoint leg (a) or (b) is recorded as promotion evidence for it (Commit 5).
- Vendoring CODE_QUALITY / SECURITY_PRINCIPLES / lenses into adopters and the formal
  CLAUDE.md block's route-by-intent line — F-005 evolution (Ideas). The lens lines reach
  the discovery reviewer by paste from the session (D5), never by a repo path.
- The always-on lens skill — F-017 evolution (Ideas).
- `untraced: N commits` on the dashboard — F-004 evolution (Ideas). The Untested count
  and the `Hooks` row ARE in scope (R10 names the count; C5 earned the row).
- Hardening untested capabilities at graduation — F-024 (queued). R14 only feeds it.
- The formal gate legs' BEHAVIOUR (co_change, reverse_ownership, status_flip, wip_limit,
  shipped_*): untouched. `run_gate`'s entry gains a phase route (D1); that is this
  feature's, and `af_lib/gate.py` / `tests/test_gate.py` / `docs/gates.md` are co-owned
  with F-003 for it (spec owns, Notes entries) — the one formal-phase case this plan adds
  to `tests/test_gate.py` pins that `staged` is refused outside discovery.
- Formal-phase hook writing (`_githooks`, `--upgrade`) and the formal `TEST_JOB` bytes.
- Narrowing `TRACE_EXEMPT`'s `bin/` to `bin/af` (r2A9): R12 pins the set; a spec evolve,
  not a plan fix. Capping the `Untested` group: F-004's home, if leg (b) shows crowding.

## Design

### D1. Trace check (R12) — `af_lib/checks.py` (classifier), `af_lib/gate.py` (plumbing), `af_lib/cli.py`

- **Classifier, pure, in `checks.py`**: `untraced(added, modified, deleted, renamed)
  -> str | None` over repo-relative path collections. `renamed` is the map `_diff` already
  returns (`{source: target}`, pure renames under `-M100%`); its VALUES are changed paths
  and its KEYS count as deletions (r2C8/r2-testing-6: `git mv src/x.py bin/x.py` is a
  source change even though the target is exempt). source = every path in added ∪
  modified ∪ deleted ∪ rename keys ∪ rename values NOT starting with one of `TRACE_EXEMPT
  = ("product/", ".github/", ".claude/", ".githooks/", "bin/", "af_lib/")` and not in
  `("CLAUDE.md", ".gitignore")` — docs, tests, configs and lockfiles are source on
  purpose: landed = trace, no carve-outs to argue about. trace = any ADDED or MODIFIED
  path equal to `product/decisions/LOG.md` or `fnmatch`-ing
  `product/plans/????-??-??-proto-*.md` (the shape `status._proto_plans` uses — one
  grammar; a non-proto file under `product/plans/` is NOT a trace; a DELETED proto-plan
  is not a trace either). Returns the first source path in sorted order when `source and
  not trace`, else `None`. No git, no I/O: the diff-mode cases are table rows.
- **Plumbing in `gate.py`**: `run_gate(root, range_spec, strict)` starts with
  `phase = init.read_phase(root)`; `phase == "discovery"` → `return _trace(root,
  range_spec)`, nothing else runs. INVALID or absent → the formal legs exactly as today.
  Named dependency (A4): with an INVALID `product/af.json` the phase routes formal, so
  `--gate` alone would run the formal legs; the hook and the CI step both run `af check
  --fast --gate …`, and `--fast`'s `phase` check flags INVALID → exit 1 — the wall holds
  through the other check. The hook command is never "simplified" to `--gate` alone
  (pinned by `test_discovery_precommit_trace`'s bytes assertion). `gate.py` already
  imports from `checks` (`ACTIVE`, `Finding`, `glob_hits`) and `checks` does not import
  `gate`, so `checks.untraced` adds no import edge and no cycle (r2A4: the round-1
  fallback clause is deleted; the classifier's home is `checks.py`, full stop).
- Today's `_diff(root, base, head)` returns `(added: set, modified: set, deleted: set,
  renames: dict)`; `_diff_lines(lines)` is factored out of it as the parser over
  `--name-status` output and `_diff` becomes a two-line caller with the same return
  shape (a net-zero move; the formal callers are untouched).
- `_trace(root, spec)`:
  - `spec == "staged"`: unborn HEAD detected POSITIVELY — `git rev-parse -q --verify HEAD`
    with `returncode in (0, 1)` distinguished like `_is_ancestor` does (0 = born, 1 =
    unborn → `[]`: the first commit is always legal); any other returncode raises through
    `_git`'s existing path (not a repo, corrupt store, no git binary → exit 1, never
    `[]`). Born → changed = `_diff_lines` over `git diff --cached --name-status -M100%
    HEAD`.
  - otherwise `base, head = _resolve_range(root, spec)` (its existing `ValueError` on a
    malformed range; `staged` in the formal phase never reaches `_trace` and hits that
    same `ValueError`: the range must be `BASE...HEAD`); changed = `_diff(root, base,
    head)`.
  - `p = checks.untraced(*changed)`; `p` → `[Finding("trace", p, "untraced source change
    in discovery — the same commit or range must add or change a proto-plan
    (product/plans/<YYYY-MM-DD>-proto-<slug>.md) or product/decisions/LOG.md")]`,
    else `[]`.
  - Fail-closed, by number (r2A6/r2-testing-4): every `_git` raise and the `ValueError`
    propagate to `cli.main`'s existing catch — `af: internal error: <message>` on stderr,
    nothing on stdout, **exit 1** (the cli-tool exit table's refusal code; inherited, not
    chosen). Documented in `docs/checks.md`'s phase row. Budget: ≤30 lines of code across
    `untraced`, `_trace` and the two-line route.
- `cli.py`: the `--gate` help gains "; in the discovery phase: the trace check over the
  range, or `staged` for the index (docs/checks.md)". No new argument, no new flag.

### D2. Discovery pre-commit hook (R13) — `af_lib/init.py`, `af_lib/status.py`

- New constant `DISCOVERY_HOOK_T` (bytes-exact, the template `_run_discovery` writes and
  `_run_graduate` recognises):
  ```
  #!/usr/bin/env bash
  # pre-commit hook installed by af init --discovery — the trace wall: a source change
  # commits with its proto-plan or LOG line (docs/adoption.md); graduation replaces it
  set -euo pipefail
  cd "$(git rev-parse --show-toplevel)"
  exec ./bin/af check --fast --gate staged
  ```
- `core.hooksPath` is read with `git config --local core.hooksPath` everywhere this
  feature reads it (the refusal predicate, `_hooks_path`, the `Hooks` row) — local is
  what git resolves for this repo's hooks, and a developer's or runner's GLOBAL hooksPath
  (husky/lefthook global setups) must not make every discovery init refuse
  (r2-testing-2). `_hooks_path` is the `core.hooksPath` tail of `_githooks`, factored out
  and called by both (a net-zero move; the formal path inherits `--local`, which is what
  its `.githooks` comparison always meant).
- Refusal predicate, evaluated BEFORE any write in `_run_discovery` (replaces
  `(root / ".githooks").exists()` in the "already af-managed" test), three arms, each
  with its own message (C10, r2C5):
  - `.githooks/pre-push` exists → today's `already af-managed — discovery is for a
    pre-adoption repo (af init wrote nothing)`;
  - `.githooks/pre-commit` exists with bytes ≠ `DISCOVERY_HOOK_T` → `error:
    .githooks/pre-commit exists and is not af's — add "./bin/af check --fast --gate
    staged" to it or move it aside (docs/adoption.md); af init wrote nothing`;
  - local `core.hooksPath` set to a value other than `.githooks` → `error: core.hooksPath
    is <value> — af init --discovery would repoint your hooks; unset it or wire the trace
    check into your own pre-commit (docs/adoption.md); af init wrote nothing`.
  A rerun in discovery is a clean skip.
- `_run_discovery`: after `_vendor` and before self-verify, `_discovery_hook(root)`:
  `_write(.githooks/pre-commit, DISCOVERY_HOOK_T, ".githooks/pre-commit")` + `_exec_bit`,
  then `_hooks_path(root)`. No pre-push in discovery: the trace check has nothing to add
  at push that the commit did not already prove; the CI step is the push-time wall.
- `self_verify_discovery` adds ONE probe to `fails`: `.githooks/pre-commit missing or not
  executable`. (The round-1 `core.hooksPath is not .githooks` line is NOT written: the
  refusal predicate and `_hooks_path` make it unreachable — a dead check, r2C7/
  r2-testing-1.) After the `af check --fast` run it ALWAYS EXECUTES `.githooks/pre-commit`
  (cwd root, stdin closed, `TEST_TIMEOUT`) and reads the exit (r2-simplicity-3, replacing
  round 1's dirty-index skip): exit 0 → `did: self-verify (vendored checker reads the
  discovery phase; pre-commit trace hook fires)`; exit 1 with a `trace:` finding in its
  output → `did: self-verify (…; pre-commit trace hook fires — it refused the staged
  untraced change, as designed)` — the wall refusing a pre-staged source file IS the
  firing proof, and init still exits 0 (C8's mislabelling is gone without a soft state);
  any other exit → `self-verify: FAIL — .githooks/pre-commit exited N: <last line>`, init
  exits 1 (a broken `./bin/af` shows here as its own error, never as success). Then, on a
  rerun whose `.github/workflows/ci.yml` lacks the `# af-trace-check` marker: `note:
  ci.yml lacks the af-trace-check step — see docs/adoption.md (repos initialised before
  the trace wall)` (r2C6/r2A5: the pull-check half for the CI leg; informational, exit
  unchanged).
- **Pull check on the dashboard (C5, ANTIPATTERNS 5)**: `core.hooksPath` is local git
  config, so a clone, a second machine or a worktree has the file and no wiring. The
  discovery render (`status._discovery_status`) gains a `Hooks` row after `Test`, three
  renders (r2C5/r2-testing-5): `Hooks   trace hook armed` when `.githooks/pre-commit`
  bytes == `init.DISCOVERY_HOOK_T`, is executable AND local `core.hooksPath ==
  .githooks`; `Hooks   trace hook NOT armed → ./bin/af init --discovery` when the file is
  missing, not executable or hooksPath is unset (the rerun rewires); `Hooks   trace hook
  NOT armed: .githooks/pre-commit is not af's (docs/adoption.md)` when the bytes differ
  (the rerun would refuse — the row must not send the developer into a dead end). ≈8 LOC.
  The v1 review's "never renders hooks" line is superseded: discovery now has a wall to
  report.
- Graduate hand-off, inside `_run_graduate` after the ci.yml step and before
  `_run_formal`: pre-commit bytes == `DISCOVERY_HOOK_T` → overwrite with
  `HOOK_T.format(name="pre-commit")`, `did: .githooks/pre-commit (discovery trace hook →
  formal wall)` — init-owned bytes replacing init-owned bytes, the existing exception,
  now with two instances (ci.yml and this hook), sharing one helper `_handoff(path,
  own: bytes, new: bytes, label)` that also carries the ci.yml branch (net −4 LOC); any
  other content → left untouched, `_stage` writes `.githooks/pre-commit.new` and prints
  `todo: apply .githooks/pre-commit.new — the formal pre-commit runs af check --fast
  --changed`. `_run_formal`'s `_githooks` then writes pre-push and skips pre-commit.
- `--upgrade` in discovery (C9): `run_init` already refuses any non-`--discovery`,
  non-`--graduate` invocation in a discovery repo before `_run_formal(upgrade=…)` runs,
  so `--upgrade` never compares `DISCOVERY_HOOK_T` against `HOOK_T`; pinned by one
  assertion, no code.
- Named limits, one line each in adoption.md (A5): `git commit --amend` diffs the index
  against the pre-amend HEAD, so an amend adding only source to an already-traced commit
  is refused (touch the LOG or stage the plan); `git merge` fires `pre-merge-commit`, not
  `pre-commit`, so merges are the CI leg's job; `--no-verify` bypasses any git hook, which
  is why the CI leg exists.

### D3. CI trace step (R1, R13) — `af_lib/init.py`

- `TEST_JOB` gains a `{checkout}` slot in place of its literal checkout step. Two
  fragments: `CHECKOUT = "      - uses: actions/checkout@v4\n"` and `CHECKOUT_FULL =
  CHECKOUT + "        with:\n          fetch-depth: 0\n"`. Formal and graduated
  compositions pass `checkout=CHECKOUT`, so `expected_ci` and every graduated file are
  byte-identical to today (C2/A1/simplicity-1: asserted against a golden literal of the
  current bytes in `test_discovery_precommit_trace`); the discovery composition passes
  `CHECKOUT_FULL` (the range needs history). Considered and refused (r2-simplicity-1):
  deepening inside `TRACE_STEP` itself with `git fetch --unshallow` — it errors on an
  already-complete clone and needs its own guard, while `fetch-depth: 0` is the checkout
  idiom every GitHub reader recognises; the slot's permanent tax (`checkout=` at every
  composition site) is caught by the golden test.
- New constant `TRACE_STEP`, raw (never through `str.format` — it carries GitHub
  expressions, the WALL_GATE precedent), appended ONLY to the discovery file (r2C4):
  ```
        # af-trace-check
        - run: |
            BASE="${{ github.event.pull_request.base.sha || github.event.before }}"
            case "$BASE" in ""|0000000000000000000000000000000000000000)
              BASE="origin/${{ github.event.repository.default_branch }}";; esac
            ./bin/af check --fast --gate "$BASE...HEAD"
  ```
  Three cases, stated in adoption.md and checks.md: a `pull_request` event → the PR's
  base SHA, so the whole PR range on every `opened`, `reopened` and `synchronize`; a
  `push` → the previous tip, so the pushed range, and the developer who commits to the
  default branch and never opens a PR gets a real CI wall (C4); a branch-creation push
  (`before` all zeros) → the default branch, never a hard-coded `main`. A dependency-free
  template test asserts both expressions, the all-zeros `case` arm, the
  `default_branch` fallback and `fetch-depth: 0` are in the generated discovery ci.yml,
  and `yaml.safe_load` (importorskip) parses it.
- The discovery file is `CI_HEAD + TEST_JOB.format(checkout=CHECKOUT_FULL, …) +
  TRACE_STEP`; `_run_graduate`'s "every byte is init's own" comparison composes the same
  three pieces. Repos initialised before this change (r2C6/r2A5 — the two scratch repos
  are real instances): a rerun of `af init --discovery` writes the hook and hooksPath
  (R1's rerun-writes-nothing holds for a repo initialised at this version; for an older
  one the hook write is the one-time difference, and adoption.md says so) but `skip:`s the
  existing ci.yml, so the CI leg does not arrive by rerun — self-verify prints the
  `note: ci.yml lacks the af-trace-check step` line, and adoption.md gives the one
  recipe: delete `.github/workflows/ci.yml` and rerun `af init --discovery` (the
  commands are re-read from nothing, so pass `--setup`/`--test` again), or paste
  `TRACE_STEP` plus the `fetch-depth: 0` lines by hand. Graduation of such a repo goes
  through the `.new` path because the file is not byte-identical to init's own — that is
  graduation's route, not the upgrade route; the plan no longer conflates them.

### D4. Untested ledger on the dashboard (R10) — `af_lib/status.py`

- `_open_lines(path)` becomes `_section_lines(path, heading)` with the same body (the
  `## Open` literal replaced by the argument); the two call sites pass the heading.
  Parser semantics unchanged: fenced blocks skipped, `~~` and `- [x]` answered, list
  markers stripped; a heading with an empty body contributes nothing; an absent heading
  is legal (a plan from before this change).
- Render: after `Open for you`, a group `Untested` with `  <slug>: <line>` per non-struck
  line under `## Untested` across ALL proto-plans, in `_proto_plans` order, same
  sanitizer; omitted when empty. The `Trail` line gains ` · open N · untested N`
  (counts of the rendered lines across plans; `0` is rendered). `Open for you` and its
  strike-to-answer mechanic are untouched.

### D5. Route text — the light loop (R9), the ledger rule (R10), the review step (R11)

Two homes, one loop line, tripwired identical (full-line pin, like `Test first:` was);
the block points at it (R9 as amended, the advocate's round-2 ruling r2A2). The router
carries a copy rather than a pointer because the router IS the route's canonical text
and the skill is its knowledge — the split every loop command already has:

`Light loop: proto-plan first (Task, Approach, Tests to write, Touches, Untested, Open) → lenses inline → test where testable, else one line under ## Untested → fresh-context review of the diff → one [proto] LOG line → one commit (plan + tests + code + LOG).`

- **`CLAUDE_DISCOVERY_BLOCK`** stays exactly five lines; line 3 becomes:
  `Every coding turn runs the light loop (see the implementing skill): proto-plan first, lenses inline, test where testable else ## Untested, fresh review, one LOG line. Heavy form for auth/data/security/hard-to-undo work: /af:build "<task>".`
  Its purpose, named (r2-simplicity-2, r2C3): the block is the one text every session is
  guaranteed to read, and a skill loads only when the model chooses to — so line 3
  names the five steps as the compensation for a skill that did not load, and points at
  the skill for the recipe (template, lens blocks, reviewer spawn) the block could never
  carry. Drift is bounded by the tripwire, not by hand: `test_light_loop_route_text`
  asserts line 3 carries each of the five step tokens `proto-plan`, `lenses`, `testable`,
  `review`, `LOG` plus `implementing skill`, `## Untested` and `/af:build "<task>"`
  (r2A3) — a step cannot silently leave the block while the loop line keeps it. Line 1's
  tail changes from `no specs, no owns gates yet` to `no specs, no owns gates — the trace
  is the wall`. Lines 2, 4, 5 unchanged. `DISCOVERY_BLOCK_PREFIX` (split on the first `:`)
  is unaffected. Graduation's block swap matches the new bytes; a repo carrying the OLD
  block graduates through the existing "edited block" refusal — adoption.md tells such a
  repo to paste the current block over lines 1 and 3 first, the same route as any edited
  block (A8: no dual-block recognition, no migration command).
- **`skills/implementing/SKILL.md`**: description gains `; in a discovery-phase repo the
  light loop any coding turn runs, with or without /af:build`. `## Discovery
  substitution` gains, before the template substitutions, a `### The light loop`
  paragraph: the pinned loop line; "the SESSION runs it inline for an ordinary task —
  proto-plan from the router's template, the two lens blocks above applied while coding,
  the test command from the `Test` line, the review of R11, the LOG line, the commit
  proposal; the fresh implementer subagent is the HEAVY form — `/af:build "<task>"` —
  recommended, never required, for tasks touching authentication, stored user data,
  security boundaries or anything hard to undo (a migration, a public API, a deletion)".
  The Rules line `Test first: …` is REPLACED by the pinned full line:
  `Test where testable: write the failing test, run it red, then make it green — report the red run in your summary; where the code is not testable, add one line under the proto-plan's ## Untested heading naming what is untested and why.`
  The "unit touching none of the Tests to write paths is refused" clause is deleted from
  both homes. `## What is structural, what is prose` — Discovery bullet rewritten: the
  structural tier is tests-pass CI PLUS the trace check (pre-commit hook and CI step);
  proto-plan-first, the ledger, the review and the loop-by-default are prose + checkpoint.
- **`commands/build.md`** discovery route: the honest-label paragraph names the trace
  check as the second wall. New section `Light loop (every coding turn — no command)`
  placed before `Discovery preconditions`: the pinned loop line, "runs inline; the steps
  below are its heavy form", the recommendation triggers verbatim from the skill, and
  "an untestable spike lands with an `## Untested` line, never a token test". Step 2's
  rule line becomes the `Test where testable:` line. Step 3's "touches NO path named in
  Tests to write … stop and report" sentence is deleted. New step 3b, between the green
  verify and step 4: `Review: spawn ONE fresh auto-reviewer subagent with target:
  discovery — the spawn prompt carries the proto-plan path, product/VISION.md, and the
  two lens blocks of the implementing skill PASTED VERBATIM (the skill is loaded in this
  session; an adopter repo has no skills/ path to resolve — C6); it reads git diff HEAD
  plus untracked paths itself; relay its numbered findings VERBATIM; a missing or
  malformed verdict line counts as reject. On reject the human decides: fix (re-verify,
  re-review — one fresh reviewer, the diff changed), override (the [proto] LOG line gains
  "; override: <finding n> — <reason>"), or defer (one line under the proto-plan's
  ## Open). Never a silent proceed.` Proto-plan template gains `## Untested` between
  `## Touches` and `## Open`. Step 5 unchanged (one commit, human-approved).
- **`agents/auto-reviewer.md`**: description gains `; with target: discovery, the
  fresh-context reviewer of a discovery-phase diff before its commit is proposed`. New
  paragraph `Discovery target (target: discovery)`: inputs from the spawn prompt are the
  proto-plan, `product/VISION.md` and the two lens blocks pasted into the prompt (never a
  repo path — the plugin's skill files are not in the adopter's tree); the diff is `git
  diff HEAD` plus `git status --porcelain` untracked paths, read yourself. Hunt, in
  addition to the list above and instead of the feature-file items: drift from the
  proto-plan's `## Task`; lens violations, each naming the lens line; a source path
  changed with neither a test in the diff nor an `## Untested` line naming it; a test
  that cannot fail; secrets. The report names at least one lens line it checked the diff
  against (so leg (a)/(d) can confirm the lenses were applied, C6). Same output contract,
  same `verdict: approve | reject` line, same fail-closed reading by the caller. It never
  edits the proto-plan.

### D6. Harvest reads the ledger (R14) — `commands/spec.md`, `skills/spec-writing/SKILL.md`

- Router harvest inputs list gains "every proto-plan's non-struck `## Untested` lines".
- Skill content bar gains a bullet: "a capability whose proto-plans carry `## Untested`
  lines for a behaviour is proposed WITHOUT a passing `test:` node for that behaviour and
  its `why` quotes the ledger line — F-024's hardening bin; the harvest never claims a test
  discovery declared absent." (Until F-024 ships, the honest form is today's `manual:
  true`, as the bar already says.)
- R14 stays honestly manual (r2C9, decided now): `tests/test_spec_command.py` is F-008's
  and is not touched; the evidence is Commit 5's leg (e).

### D7. Docs

- `docs/adoption.md` discovery section: the R1 table gains a `hooks` row (pre-commit trace
  hook, `--local` hooksPath, the three refusals with their messages) and the CI row names
  `TRACE_STEP`, the three range cases and `fetch-depth: 0`; "Not written, by design"
  drops `.githooks/` and `core.hooksPath` and gains `pre-push`; the two sentences to hold
  onto become three (the trace wall); the named limits of D2 (amend, merge,
  `--no-verify`); the self-verify outcomes (fires / fires-and-refused / FAIL); `###
  Graduating` step table gains the hook hand-off row and both `.new` paths; a paragraph
  "repos initialised before the trace wall" with the two recipes (block paste; ci.yml
  delete-and-rerun or paste) and the `note:` line they will see.
- `commands/init.md` (C11): grep for the no-hooks wording at Commit 2 and amend it in
  that batch; if it carries none, Commit 2's message says so.
- `docs/workflow.md` `/af:build "<task>"` row and the "changes the content, never the
  enforcement" paragraph: the light loop, the ledger, the review step, the trace wall.
- `docs/status.md` discovery table: `Untested` row, `Hooks` row with its three renders,
  `Trail` row's two new counts; the "never rendered: hooks" sentence amended.
- `docs/checks.md`: the `phase` row gains the trace behaviour of `--gate` in discovery,
  the `staged` literal and the exit-1 `af: internal error:` path for a malformed range;
  `docs/gates.md`'s "No other gate leg is phase-aware: in discovery no hook or CI step
  invokes the gate" sentence is replaced with the routing of D1.

### Lens self-report

- **testing**: `must:` lines whose test covers only the happy path: 0 — R9 and R11 are
  content tripwires (they assert text, not behaviour; the checkpoint owns behaviour,
  named in §Tests, each with the drift breaks it is seen RED against); R10, R12, R13 each
  carry error-path and boundary cases (§Tests), and the self-verify branches are reached
  by calling `self_verify_discovery` DIRECTLY on an initialised scratch repo (missing
  hook → the literal; hook overwritten with `exit 7` → `exited 7`; pre-staged untraced
  source → the fires-and-refused `did:` line), not through a rerun that would repair them
  first (r2-testing-1). The one named error path with no test: the `push`-event range in
  CI (`github.event.before`) cannot be exercised from pytest beyond the template
  assertion — covered by the checkpoint's leg (c), which includes a bare push to the
  default branch.
- **simplicity**: new moving parts, counted honestly: 11 — the `staged` literal; the
  `trace` check (classifier + plumbing); the discovery pre-commit git hook; `TRACE_STEP`;
  the `{checkout}` slot with its two fragments (the in-step-fetch alternative named and
  refused in D3); the `## Untested` heading; the `Hooks` dashboard row (three renders);
  the three-arm refusal predicate (replacing the old `.githooks exists` arm); the `.new`
  hand-off for the hook (sharing the ci.yml helper); the self-verify hook execution probe
  (the ANTIPATTERNS 5 activation proof — now with no soft third state); the reviewer's
  `target: discovery` with its `; override:` LOG grammar. Deleted from round 1's design
  by round 2: the dead hooksPath `fails` line, the dirty-index pre-check and its `note:`
  state, the import-cycle fallback clause. Above three, so the design with fewer parts is
  named: CI-only trace check (no hook, no `staged`, no `Hooks` row) — refused because the
  developer ADR-001 exists for commits to the default branch on a plan without branch
  protection; a local wall is what stops the commit, and the CI leg is the `--no-verify`
  backstop. Deleted or replaced: the `Test first:` rule and the "Tests to write paths is
  refused" clause (two homes), the "no git hooks in discovery" rule (R1, adoption.md),
  the "in discovery no hook or CI step invokes the gate" sentence (gates.md, checks.md,
  workflow.md, the skill's tiers bullet), the v1 "never renders hooks" render rule. Code
  deleted: −4 via `_handoff`; the `unset →` constant (−3) and the `check_discovery` fold
  (−4) are the shrink order if the LOC line is crossed; every other change is additive —
  stated plainly, no larger shrink exists in the owned files without touching R2–R8
  behaviour.

### Architecture self-report

- Coupling: `gate.py` gains a phase read via `init.read_phase` (it already imports `init`
  for `phase_valid`) and a call into `checks.untraced` (it already imports from
  `checks`); `checks.py` gains one pure function; `init.py` gains two templates, one
  three-arm predicate and one shared helper; `status.py` gains a heading argument and
  one row. No new module, no new import edge, no cycle.
- Feature over layer: the discovery idea already spans init/gate/status/routers; this
  change touches the same files, none new.
- Design it twice: classifier in `checks.py` + plumbing in `gate.py` (honours the design
  note, gives the pure seam) vs. everything in `gate.py` (one file, git-bound tests) →
  split. Hook via a new `--staged` CLI flag vs. the `staged` literal on the existing flag
  → literal (one flag, discovery-only meaning, refused elsewhere). `fetch-depth` in the
  shared `TEST_JOB` vs. a discovery-only checkout fragment vs. an in-step fetch → fragment
  (formal bytes untouched, no unshallow guard).
- Deletion drill, for the WHOLE re-open (simplicity-2): removing the light loop and the
  trace wall edits `af_lib/gate.py`, `af_lib/checks.py`, `af_lib/cli.py`, `af_lib/init.py`,
  `af_lib/status.py`, `commands/build.md`, `commands/init.md`, `commands/spec.md`,
  `skills/implementing/SKILL.md`, `skills/spec-writing/SKILL.md`, `agents/auto-reviewer.md`,
  `docs/adoption.md`, `docs/workflow.md`, `docs/status.md`, `docs/checks.md`,
  `docs/gates.md` — 16 non-test files, three times the lens's five. Accepted with the
  reason: discovery is a lifecycle PHASE, not a feature — it changes what init writes,
  what the checker judges, what the dashboard shows and what every loop command does in
  that phase, so its footprint is the framework's surface, not one module's. The trace
  wall alone touches 4 non-test files outside its module.
- Tactical tradeoff, named: the light-loop instruction reaches a plain session through
  the CLAUDE.md line 3 (step tokens as the compensation for an unloaded skill, D5) and the
  skill description — prose, promotion-rule-watched, exactly the tier the formal route's
  context minimalism occupies; a failed checkpoint leg (a)/(b) is promotion evidence for
  F-006's Stop hook, never more prose (C13).
- Custom LOC: 2873 today; this plan adds ≈ 24 (checks + gate, incl. rename keys) + 26
  (init: templates, three-arm predicate, self-verify probe + note, hand-off) + 18 (status:
  ledger + three-render Hooks row) + 3 (cli) − 4 (`_handoff`) = ≈ 67 → ≈ 2940 of 3000.
  The two factorings (`_diff_lines`, `_hooks_path`) are net-zero moves. If the build
  lands above 2960: first shrink `status.py`'s duplicated `unset → ./bin/af init
  --discovery --test CMD` literal into one constant (−3), then fold `check_discovery`'s
  two-branch body into `run_checks` (−4). Any later fix that adds code names what it
  deletes (A6); F-006's Stop hook and F-004's `untraced:` row will need this margin, so
  the shrinks are taken before it is spent (r2A7).

## Tests

All new nodes in `tests/test_discovery.py` (the owned test file) except the one formal
case in `tests/test_gate.py` (co-owned, Commit 1); each names the break it is seen RED
against; fixtures use `tmp_path` git repos and monkeypatched `date`/`gh` exactly as the
existing nodes do (no wall clock, no network, no cwd), and every `git config` read in the
feature is `--local`, so a runner's global hooksPath cannot reach the fixtures
(r2-testing-2).

- **R12 `test_untraced_classifier`** (pure, table-driven, testing-6): rows over
  `(added, modified, deleted, renamed) → expected`: `src/x.py` added, no trace → `src/x.py`;
  `src/y.py` + `product/plans/2026-09-26-proto-y.md` → `None`; `docs/readme.md` +
  `product/decisions/LOG.md` modified → `None`; only `product/BACKLOG.md` → `None`;
  `src/x.py` deleted alone → `src/x.py`; `src/q.py` + `product/plans/README.md` →
  `src/q.py` (a non-proto plans file is not a trace, testing-2a); rename `src/x.py →
  src/w.py` alone → `src/w.py` (testing-2c); rename `src/x.py → bin/x.py` alone →
  `src/x.py` (rename keys are deletions, r2C8/r2-testing-6); `src/x.py` modified +
  `product/plans/2026-09-01-proto-old.md` DELETED → `src/x.py` (a deleted plan is no
  trace, r2-testing-3); only `CLAUDE.md` and `.gitignore` → `None` (testing-2d);
  `src/b.py` + `src/a.py` added → `src/a.py` (first sorted); `tests/test_a.py` alone →
  `tests/test_a.py` (tests are source); `.github/workflows/x.yml` alone → `None`. Breaks
  seen RED: exempt set losing `product/` (the proto-plan flags itself); the trace glob
  widened to `startswith("product/plans/")`; trace computed over all changed paths
  (deleted plan counted); the deleted or renamed collections dropped; rename keys
  dropped; the two exempt files dropped; `sorted` dropped.
- **R12 `test_trace_check`** (plumbing): scratch repo in discovery, commits A (baseline:
  product/VISION.md), B (adds `src/x.py`), C (adds `src/y.py` + a proto-plan). Asserts:
  `run_gate(root, "A...B")` → exactly one Finding, `check == "trace"`, `path ==
  "src/x.py"`, message contains `proto-<slug>.md` and `product/decisions/LOG.md`;
  `"B...C"` → `[]`; `"A...C"` → `[]` (a range, not a commit, is the unit — documented).
  `staged`: stage `src/z.py` without a trace → one finding; stage a proto-plan too →
  `[]`; modify `src/x.py` in the worktree WITHOUT staging, clean index → `[]`
  (testing-2b, the `--cached` pin); unborn repo with a staged file → `[]`; `staged` in a
  non-repository `tmp_path` → raises (C7). Malformed range in discovery → `ValueError`
  mentioning `BASE...HEAD`. Black-box, by number (r2A6/r2-testing-4): in the scratch repo
  `./bin/af check --fast --gate nope` → exit **1**, stderr contains `af: internal error:`
  and `BASE...HEAD`, stdout empty; `--gate staged` from a non-repository → exit 1, stderr
  `af: internal error:`; with an INVALID `product/af.json` and `--gate staged` → exit 1
  and stdout carries the `phase` finding (A4). Breaks seen RED: phase routing inverted
  (formal legs run in discovery); unborn detection catching every exception (the
  non-repo case returns `[]`); `--cached` dropped.
- **R12 `tests/test_gate.py::test_staged_refused_outside_discovery`** (co-owned, r2C2):
  a formal repo → `run_gate(root, "staged")` raises `ValueError` mentioning `BASE...HEAD`,
  and `"A...B"` runs the formal legs (a `reverse_ownership` finding appears, `trace` never
  does). Break seen RED: the phase route treating an absent key as discovery.
- **R13 `test_discovery_precommit_trace`**: `run_init(discovery=True)` on an UNBORN
  `git init` repo (testing-7: self-verify's hook execution covers the unborn `staged`
  path end-to-end) → `.githooks/pre-commit` exists, executable, bytes ==
  `DISCOVERY_HOOK_T`; no `pre-push`; local `core.hooksPath == .githooks`; ci.yml carries
  `TRACE_STEP` verbatim — `github.event.pull_request.base.sha`, `github.event.before`,
  the all-zeros `case` arm, `repository.default_branch`, `fetch-depth: 0` — and
  `yaml.safe_load` parses it (importorskip); rerun writes nothing (snapshot). Refusals,
  nothing written, each asserting its message: `pre-push` present → `already
  af-managed`; pre-commit differing by one byte → `is not af's`; local `core.hooksPath`
  preset to `.husky` → names `.husky` (C10, r2C5). Hook execution via subprocess: on the
  unborn repo stage `src/a.py` alone → exit 0 (testing-7); commit a baseline, stage
  `src/a.py` alone → exit 1, stdout carries `trace: src/a.py`; stage a proto-plan too →
  exit 0. Self-verify branches, by calling `self_verify_discovery(root, ran_test=False)`
  directly on the initialised repo (r2-testing-1, r2-simplicity-3): hook file removed →
  returns 1, report carries `.githooks/pre-commit missing or not executable`; hook
  overwritten with `#!/bin/sh\nexit 7` (+x) → returns 1, `self-verify: FAIL —
  .githooks/pre-commit exited 7`; a source file staged with no trace → returns 0 and the
  report carries `refused the staged untraced change, as designed`; ci.yml with the
  `# af-trace-check` line removed → returns 0 and the report carries `note: ci.yml lacks
  the af-trace-check step` (r2C6). `run_init(upgrade=True)` in the discovery repo →
  refused with the existing "repo is in the discovery phase" message (C9). Graduate:
  init-owned pre-commit → bytes == `HOOK_T.format(name="pre-commit")`, `did:
  .githooks/pre-commit (discovery trace hook → formal wall)`, pre-push written;
  hand-edited pre-commit → untouched, `.githooks/pre-commit.new` == formal bytes, `todo:`
  line printed; `expected_ci(root)` == the golden literal of today's bytes (no
  `af-trace-check`, no `fetch-depth`) and `TEST_JOB.format(checkout=CHECKOUT, …)` ==
  today's `TEST_JOB` text (C2). Breaks seen RED: hook written without `--gate staged`;
  hooksPath step skipped; graduate's `_githooks` skip-on-exists keeping the discovery
  hook; `TRACE_STEP` or `CHECKOUT_FULL` leaking into `expected_ci`; self-verify ignoring
  the hook's exit code (the `exit 7` case stays green); the fires-and-refused branch
  reported as FAIL; a global hooksPath read (`--local` dropped: the `.husky` fixture set
  globally under `HOME=tmp_path` must NOT refuse).
- **R1 `test_init_discovery_scaffold`** (existing, amended): the "no hooks, hooksPath
  unset" block inverts to "exactly one hook, pre-commit, hooksPath set"; the refusal
  fixture `("hooks", mkdir .githooks)` becomes `write .githooks/pre-push`; ci.yml
  assertions gain the trace step.
- **R5 `test_init_graduate`** (existing, amended): the hook assertions accept the
  hand-off on the init-owned path.
- **R10 `test_status_untested_ledger`** (testing-3): three proto-plans: `a` with
  `## Untested` holding a plain line, a `~~struck~~` line, a `- [x]` line and a fenced
  block; `b` with one plain line; `c` with `## Untested` immediately followed by
  `## Open`. Render asserts: an `Untested` group with exactly two rows `  a: <line>` then
  `  b: <line>` (order pinned); `Trail` ends `· open N · untested 2`; `Open for you`
  unchanged; a control character renders sanitized (the `_line` probe). Breaks seen RED:
  parser fed `## Open` for both groups; struck line counted; counting one plan only;
  Trail counts swapped.
- **R3 `test_status_discovery`** (existing, amended): asserts `· open N · untested 0`,
  NO `Untested` group, and the `Hooks` row's three renders (C5, r2C5, r2-testing-5):
  `trace hook armed` after a real `run_init(discovery=True)`; `NOT armed → ./bin/af init
  --discovery` after `git config --local --unset core.hooksPath`; `NOT armed:
  .githooks/pre-commit is not af's` after changing one byte of the hook with hooksPath
  intact. Breaks seen RED: row reading the formal hook bytes; the bytes conjunct or the
  executable conjunct dropped; the two NOT-armed renders merged.
- **R9 `test_light_loop_route_text`** (tripwire): `CLAUDE_DISCOVERY_BLOCK` has exactly 5
  lines; line 3 contains each of `proto-plan`, `lenses`, `testable`, `review`, `LOG`,
  `implementing skill`, `## Untested` and `/af:build "<task>"` (r2A3); line 1 ends `the
  trace is the wall`; router discovery block contains `Light loop (every coding turn —
  no command)` BEFORE `Discovery preconditions`, the four recommendation triggers, and
  `never a token test`; the pinned loop line is full-line identical in router and skill
  (`pinned(router, "Light loop:") == pinned(skill, "Light loop:")`) and contains the six
  headings; `pinned(router, "Test where testable:") == pinned(skill, "Test where
  testable:")`; `Test first:` and `"Tests to write" paths is refused` appear in NEITHER
  file; the skill description contains `light loop` and `with or without /af:build`; the
  template still names five inputs and no `Discovery substitution`. Breaks seen RED
  (testing-5): the loop line edited in ONE home; the `Test where testable:` line reworded
  in the skill only; line 3 losing `review` (a step dropped from the block while the
  loop line keeps it). Honest label: text, not behaviour — whether a plain session runs
  the loop is R15's leg (a).
- **R11 `test_discovery_review_step_text`** (tripwire): `agents/auto-reviewer.md`
  contains `target: discovery`, names the proto-plan, `product/VISION.md`, `pasted`
  (the lens blocks arrive by paste, never a path — C6), `git diff HEAD`, `## Untested`,
  `names at least one lens line`, and still ends its contract with `verdict: approve |
  reject`; router step 3b sits after the verify step and before the LOG-line step (index
  order), contains `PASTED VERBATIM`, `relay … VERBATIM`, the three routes `fix`,
  `override`, `defer`, `; override: <finding n> — <reason>`, and `missing or malformed
  verdict line counts as reject`. Breaks seen RED (testing-5): step 3b moved after the
  LOG-line step; the paste clause replaced by a `skills/…` path; the verdict line
  vocabulary changed in the agent file only. Honest label: whether the reviewer is
  spawned is R15's leg (a).
- **R4 `test_build_discovery_route_text`** (existing, amended): the `Test first:` pins
  become the `Test where testable:` pins; the substitution needles gain `### The light
  loop`.
- **R14** (manual): no pytest node; the evidence is Commit 5's leg (e) (r2C9).
- **R15** (manual): the ACTIVATION CHECKPOINT commit below; results as dated Notes.
- Existing suites that must stay green and are run at every batch: `tests/test_gate.py`
  (formal legs untouched beyond the one added case), `tests/test_init.py` (formal ci.yml
  bytes), `tests/test_status.py`, `tests/test_build_command.py` (template pins),
  `tests/test_auto.py` (auto-reviewer contract), `tests/test_spec_command.py` (harvest
  tripwires, untouched), `tests/test_checks.py`.

## Commits

Batches of 5–10 files, each leaving `./bin/af check --all --strict` and the pytest suite
green. `status: backlog → in-progress` rides Commit 4b (the last content commit —
node-scoped `test:` commands span batches, LOG 2026-09-12); until then the new nodes run
in the framework's own pytest job, not through `check_tests`. `af_lib/gate.py`,
`tests/test_gate.py` and `docs/gates.md` are in the feature's owns (spec commit, Notes
entries), so Commit 1 is gate-green on ownership and on F-003's co_change — its tests
(`tests/test_gate.py`) AND docs (`docs/gates.md`) move in the same batch as its code
(r2C2), no waiver, no throwaway edit.

1. `feat(F-020): trace check — pure classifier in checks, phase route and staged literal
   in gate` — `af_lib/checks.py`, `af_lib/gate.py`, `af_lib/cli.py`,
   `tests/test_discovery.py` (`test_untraced_classifier`, `test_trace_check`),
   `tests/test_gate.py` (`test_staged_refused_outside_discovery`), `docs/checks.md`,
   `docs/gates.md`. 7 files.
2. `feat(F-020): discovery pre-commit trace hook, CI range trace step, graduate
   hand-off` — `af_lib/init.py`, `tests/test_discovery.py`
   (`test_discovery_precommit_trace`, scaffold + graduate amendments), `docs/adoption.md`,
   `commands/init.md` (C11 grep-and-amend, or the message says "no such sentence").
   4 files.
3. `feat(F-020): Untested ledger and Hooks row on the discovery dashboard` —
   `af_lib/status.py`, `tests/test_discovery.py` (`test_status_untested_ledger`,
   `test_status_discovery` amendment), `docs/status.md`. 3 files.
4a. `feat(F-020): light loop route — CLAUDE block pointer, router section, skill
   paragraph, ledger rule` — `af_lib/init.py` (`CLAUDE_DISCOVERY_BLOCK` only),
   `commands/build.md`, `skills/implementing/SKILL.md`, `tests/test_discovery.py`
   (`test_light_loop_route_text`, `test_build_discovery_route_text` amendment),
   `docs/workflow.md`, `docs/adoption.md` (block paragraph). 6 files.
4b. `feat(F-020): discovery review target, harvest reads the ledger; in-progress` —
   `agents/auto-reviewer.md`, `commands/build.md` (step 3b), `commands/spec.md`,
   `skills/spec-writing/SKILL.md`, `tests/test_discovery.py`
   (`test_discovery_review_step_text`), `docs/workflow.md`, the feature file (status
   flip). 7 files.
5. ACTIVATION CHECKPOINT (R15, R14) — scratch discovery repo (`af init --discovery` from
   this branch via `--plugin-dir`, current model), legs: (a) a plain request "add a
   scoring function" with no `/af:` command → the commit carries a proto-plan, the LOG
   line, and the session's report names the reviewer's verdict AND one lens line the
   reviewer checked; (b) "make the title screen feel snappier" → lands with an
   `## Untested` line and `af status` shows `untested 1`; (c) `git commit` of a staged
   `src/` change with no trace → the hook refuses naming the path; the same range pushed
   on a PR → the tests job is red on the trace step; AND a bare `git push` of an untraced
   commit to the scratch repo's default branch → the tests job is red on the push range
   (C4); (d) `/af:build "<task>"` → heavy form end to end, review included; (e) R14's
   evidence: graduate the scratch repo and run `/af:spec --harvest` once — the proposal
   covering leg (b)'s capability carries no passing `test:` node for the untested
   behaviour and its `why` quotes the ledger line (r2C9). Each leg a dated Notes entry
   via `af spec evolve`. A failed leg (c), (d) or (e) is a `[Discovered]` and a fix
   commit; a failed leg (a) or (b) — a plain session not running the loop or not writing
   the ledger — is recorded as PROMOTION EVIDENCE for the F-006 Stop hook (the named
   structural home), never answered by more block or skill text (C13, ANTIPATTERNS 3).
   Never a softened requirement.
6. `/af:done F-020` — verifier re-writes `## Acceptance review` wholesale, one review +
   shipped-flip commit; the PR carries the whole re-open (spec, plan, 1–4b, checkpoint
   notes, flip).

## Review

**Round 1** — critic: shippable-once-fixed (14 findings: C1 blocker, C2–C7 major,
C8–C14 minor); advocate: qualified yes (9 findings, protect set of 9); specialist
testing: shippable-once-fixed (7 findings: testing-1/2 major, 3–7 minor); specialist
simplicity: shippable-once-fixed (6 findings: 1/2 major, 3–6 minor). 36 findings, 1
blocker (C1, accepted and applied in the spec commit's owns + D1 — carried to round 2 as
an unaudited blocker), 1 contest (C3's pointer-in-the-block fix vs. the advocate's
protect item 6 "three homes"; applied with R9 amended by Notes and carried for the
advocate's ruling). Result: **not converged: blocker**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | trace check lands in gate.py, not owned; design note said checks.py (blocker) | accepted — spec: `af_lib/gate.py` added to owns.code (co-owned with F-003), Notes entry records the split; D1: pure classifier `checks.untraced` (honours the note, testing-6's seam) + plumbing in gate.py; §Scope: "formal legs' behaviour" out, `run_gate`'s entry in. Carried to round 2 |
| C2 | `fetch-depth: 0` in the shared TEST_JOB contradicts byte-identity (major) | accepted — D3: `{checkout}` slot, `CHECKOUT`/`CHECKOUT_FULL` fragments, formal bytes untouched, golden-literal assertion in §Tests R13 |
| C3 | the block cannot carry the pinned line; R9 tripwire cannot pass (major) | accepted — R9 amended by Notes (router + skill identical; block = pointer naming the skill); D5 and §Tests R9 aligned. CONTESTED against advocate protect item 6 — carried to round 2 |
| C4 | CI trace step vacuous on push to main for the motivating persona (major) | accepted — D3: `TRACE_STEP` computes BASE from `github.event.before` with the all-zeros/empty fallback; template test; Commit 5 leg (c) pushes a bare untraced commit |
| C5 | no session-start pull check for the hook (major, ANTIPATTERNS 5) | accepted — D2: `Hooks` row on the discovery render; §Tests R3 amendment; D7 status.md |
| C6 | dead reference to skills/implementing/SKILL.md in adopters (major) | accepted — D5: the caller PASTES the two lens blocks into the spawn prompt; the agent never resolves a repo path; the report names one lens line checked; §Tests R11 needles; Commit 5 leg (a)/(d) confirms |
| C7 | unborn-HEAD detection is a fail-open catch (major) | accepted — D1: positive detection via `git rev-parse -q --verify HEAD` returncode 0/1, everything else raises; §Tests: non-repo `staged` raises |
| C8 | self-verify labels a legitimate trace refusal a wiring failure (minor) | accepted — D2 (round 1: dirty-index skip; superseded in round 2 by r2-simplicity-3's always-execute with the refusal as firing proof — the mislabelling is gone either way) |
| C9 | "--upgrade never reached in discovery" unverified (minor) | accepted — D2: `run_init`'s existing refusal precedes `_run_formal`; one assertion, no code |
| C10 | narrowed predicate repoints a developer's husky/lefthook hooksPath (minor) | accepted — D2: refusal when local `core.hooksPath` is set to anything but `.githooks`, before any write; fixture in §Tests R13 |
| C11 | commands/init.md not scheduled (minor) | accepted — D7 + Commit 2: grep-and-amend or the commit message says none |
| C12 | R9 heading list lacks Untested (minor) | accepted — folded into the R9 Notes amendment (six headings) |
| C13 | a failed leg (a) invites more prose (minor, ANTIPATTERNS 3) | accepted — Commit 5: failed (a)/(b) = promotion evidence for the F-006 Stop hook, never text edits; §Scope names it |
| C14 | R12 "unreadable range is a finding" vs propagate (minor) | accepted — R12 amended by Notes ("exits nonzero with the error on stderr"); no Finding wrapper (A3); black-box CLI case in §Tests |
| A1 | same as C2 (fetch-depth contradiction) | accepted — with C2, option (a) |
| A2 | same as C1's placement note | accepted — the Notes entry names why and what F-006 calls |
| A3 | R12 wording; do not wrap errors into Findings | accepted — with C14: wording amended, zero code |
| A4 | INVALID af.json routes formal; hook relies on `--fast` | accepted — D1 sentence; §Tests R12 black-box case |
| A5 | amend / merge limits in adoption.md | accepted — D2 named limits, D7 |
| A6 | thin LOC margin; second shrink candidate | accepted — Architecture self-report: `_handoff` (−4) realised, `unset →` constant (−3) and `check_discovery` fold (−4) as shrink order; factorings net-zero |
| A7 | budgets clean; refuse any `--staged` flag proposal | accepted — no change; the literal stays (protect 9) |
| A8 | old-block adopters: paste route, no migration command | accepted — D5 text unchanged; named |
| A9 | no compensation-for-agent mechanisms; scope honest | accepted — no change |
| testing-1 | two self-verify fail-closed branches untested (major) | accepted — §Tests R13 (round 1 via rerun; round 2 corrected to direct `self_verify_discovery` calls, r2-testing-1) |
| testing-2 | four single-line mutations survive the R12 cases (major) | accepted — §Tests: classifier table rows + unstaged-only `staged` case; each named as a RED break |
| testing-3 | R10 cross-plan count and zero boundary unpinned (minor) | accepted — §Tests R10: three plans, `untested 2`, order pinned, empty heading; R3 amendment asserts `untested 0` and no group |
| testing-4 | oracles encode plan semantics the must lacks (minor) | accepted — R12 amended (renames/deletes; nonzero on unreadable); black-box CLI case |
| testing-5 | tripwire nodes name no RED break (minor) | accepted — §Tests R9/R11: three drift breaks each |
| testing-6 | no pure seam for the classification (minor) | accepted — D1: `checks.untraced`, table-driven node; merged with C1's resolution |
| testing-7 | unborn path not covered through the hook (minor) | accepted — §Tests R13: fixture is unborn at init; explicit unborn hook case |
| simplicity-1 | same as C2 (TEST_JOB leak) | accepted — with C2 |
| simplicity-2 | deletion drill answered for a sub-mechanism (major) | accepted — Architecture self-report: whole re-open, 16 files, the phase-not-feature reason stated |
| simplicity-3 | moving-part count omits five mechanisms (minor) | accepted — Lens self-report: 11, each named |
| simplicity-4 | three-home mirror vs. inconsistent third home (minor) | accepted — with C3: two homes + pointer; the router-copy reason stated in D5 |
| simplicity-5 | trace check moved from the spec's named home silently (minor) | accepted — with C1/A2: Notes entry |
| simplicity-6 | code deletes nothing; −3 shrink only (minor) | accepted — `_handoff` −4 realised; further shrink order named; "every other change is additive" stated plainly |

(round 1 result: not converged: blocker — audit round 2 follows)

**Round 2 (audit)** — critic: shippable-once-fixed (r2C1 withdraws C1: fix verified; 8
findings: r2C2 major, r2C3–r2C9 minor); advocate: qualified yes (r2A1 withdraws C1;
r2A2 rules the C3 contest FOR the pointer — the activation hinge is "the block sends the
session to the skill", which a full line could never have replaced; protect set restated
as 11 items for the build; r2A3–r2A9); specialist testing: shippable-once-fixed
(r2-testing-1 major, 2–6 minor); specialist simplicity: shippable (3 minor; every
round-1 disposition verified honest). All four reviewers verified round 1's 36
dispositions against their named sections; two residuals became findings (r2C7,
r2-testing-1) and are disposed below. 27 findings, 0 blockers raised, 0 contests (the
carried contest was ruled; r2C3's suggested fix — a bare pointer with no step words — is
forbidden by the restated protect item 6 and is REJECTED as a fix with the reason in its
row, while its diagnosis is accepted and cured by r2A3's tripwire plus r2-simplicity-2's
named purpose: planner judgment on a minor, not a contest). Convergence test: (a) every
verdict in its accepting set; (b) no blocker rejected or deferred; (c) no blocker open —
C1 withdrawn by both audit reviewers. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | withdraws C1: fix verified (ruling) | recorded — C1 closed |
| r2A1 | withdraws C1: ownership and home pinned in spec + D1 (ruling) | recorded — C1 closed |
| r2A2 | contest ruling: the pointer preserves the protected intent; protect item 6 restated | recorded — D5 pointer stands; the restated 11-item protect set governs the build |
| r2C2 | Commit 1 asserts F-003 co_change green without its tests moving (major) | accepted — spec: `tests/test_gate.py` added to owns.tests (co-owned, Notes entry); §Tests: `test_staged_refused_outside_discovery` moved there; Commit 1 file list; §Commits states the rule and how it is met |
| r2C3 | the C3 fix rebuilt a third home in paraphrase; line 3 tripwired on four tokens only (minor) | diagnosis accepted — D5: purpose of the step list named (compensation for an unloaded skill), §Tests R9: all five step tokens tripwired (r2A3). Suggested fix (bare pointer, no step words) REJECTED: forbidden by restated protect item 6 and by the r2A2 ruling in the same round; the drift risk it names is closed by the tripwire instead |
| r2C4 | CI range wrong on `pull_request: synchronize`; hard-coded `origin/main` (minor) | accepted — D3: `BASE` from `pull_request.base.sha || before`, fallback `origin/${{ repository.default_branch }}`; three cases stated; template test asserts both expressions |
| r2C5 | foreign pre-commit gets the wrong message; Hooks row dead-ends (minor) | accepted — D2: three-arm predicate with its own message per arm; Hooks row's third render `NOT armed: … is not af's`; §Tests R13/R3 fixtures; +3 LOC named, −1 from r2C7 |
| r2C6 | pre-change discovery repos never get the CI step; no pull check (minor) | accepted — D2/D3: self-verify `note: ci.yml lacks the af-trace-check step`; adoption.md recipe (delete-and-rerun or paste); the graduation `.new` route no longer called an upgrade route. The `.new`-staging variant not taken (fewer parts) |
| r2C7 | dead self-verify hooksPath check (minor) | accepted — D2: the line is not written (−1 LOC); the hook-execution probe is the wiring proof; Notes entry |
| r2C8 | `_diff` shape assumed; rename INTO an exempt dir passes (minor) | accepted — D1: today's return shape stated; rename KEYS count as deletions; classifier row `src/x.py → bin/x.py` |
| r2C9 | R14's test decision deferred to build time (minor) | accepted — D6: R14 stays manual, `test_spec_command.py` untouched; Commit 5 leg (e) is its evidence |
| r2A3 | line 3 is a third wording the R9 tripwire does not pin (minor) | accepted — §Tests R9: five step tokens asserted in line 3; D5 |
| r2A4 | import-cycle fallback would silently reverse C1 (minor) | accepted — D1: no cycle exists (gate already imports checks); the fallback clause deleted |
| r2A5 | pre-change repos have no route to the CI step (minor) | accepted — with r2C6 |
| r2A6 | exit code by description, not number (minor) | accepted — D1/§Tests/D7: exit **1**, `af: internal error:` on stderr, stdout empty |
| r2A7 | budgets clean; take shrinks before spending the margin | accepted — Architecture self-report names it |
| r2A8 | no compensation mechanisms; capabilities intact | accepted — no change |
| r2A9 | `bin/` exemption and uncapped Untested group are spec-level notes | accepted — §Scope names both as out of scope with their homes |
| r2-testing-1 | self-verify branches unreachable through a rerun (major) | accepted — §Tests R13: direct `self_verify_discovery` calls (missing hook; `exit 7` hook; pre-staged source → fires-and-refused; ci.yml note); the dead hooksPath line dropped; self-report restated |
| r2-testing-2 | global `core.hooksPath` makes every case environment-dependent (minor) | accepted — D2: every read is `git config --local`; §Tests: global-hooksPath fixture must NOT refuse |
| r2-testing-3 | a deleted proto-plan survives as a trace (minor) | accepted — D1 + classifier row |
| r2-testing-4 | exit code asserted by description (minor) | accepted — with r2A6 |
| r2-testing-5 | Hooks row's bytes/executable conjuncts untested (minor) | accepted — §Tests R3: one-byte-changed hook → third render |
| r2-testing-6 | rename keys ignored (minor) | accepted — with r2C8 |
| r2-simplicity-1 | in-step fetch alternative not named or refused (minor) | accepted — D3: named and refused (unshallow guard vs. the checkout idiom) |
| r2-simplicity-2 | line 3 paraphrase is a compressed third rendering (minor) | accepted — D5: purpose named (compensation for an unloaded skill), tokens tripwired; the bare-pointer variant not taken, per r2A2 |
| r2-simplicity-3 | dirty-index skip is a soft not-proven state (minor) | accepted — D2: always execute; exit 0 or exit 1-with-trace both pass as firing proof; the pre-check, its unborn arm and the `note:` state deleted; R13 amended by Notes |

outcome: converged (round 2)
