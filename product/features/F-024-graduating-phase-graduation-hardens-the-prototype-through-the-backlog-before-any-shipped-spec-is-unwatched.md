---
id: "F-024"
title: "Graduating phase: graduation hardens the prototype through the backlog before any shipped spec is unwatched"
status: "shipped"
parent: null
blocked: null
personas: ["solo developer or small team whose tested idea is now a product and who wants every shipped spec backed by executing tests", "the same team later reading a shipped feature file and trusting that CI would have caught the behaviour breaking"]
platforms: ["cli-tool"]
lenses: ["testing", "simplicity"]
owns:
  code: ["af_lib/init.py", "af_lib/checks.py", "af_lib/status.py", "af_lib/specgen.py", "af_lib/cli.py", "commands/spec.md", "commands/done.md", "skills/spec-writing/SKILL.md", "skills/completing/SKILL.md"]
  tests: ["tests/test_graduating.py", "tests/test_discovery.py"]
  docs: ["docs/adoption.md", "docs/workflow.md", "docs/status.md", "docs/checks.md"]
requirements:
  - id: "R1"
    must: "af init --graduate in a discovery-phase repo writes phase = graduating to product/af.json (a mode key survives) instead of dropping the phase, and otherwise performs today's graduation unchanged (baseline = HEAD, hooks, CLAUDE block swap, both ci.yml paths, the formal steps, one [graduate] LOG line that now names the finish command); af_lib.init.phase_valid accepts graduating, and af check, the gate's af.json schema check, af status and the budgets rule treat graduating exactly as the formal phase for every existing check (a feature file is never a finding, the wall and gate run)"
    test: "python3 -m pytest tests/test_graduating.py::test_graduate_opens_phase -q"
  - id: "R2"
    must: "In the graduating phase af spec new exits 1 and writes nothing unless --harvest is passed, the refusal naming the finish command and the hardening queue; --harvest outside the graduating phase is refused the same way (no phase licenses it); af spec evolve is unaffected"
    test: "python3 -m pytest tests/test_graduating.py::test_spec_new_refused_while_graduating -q"
  - id: "R3"
    must: "af init --graduate in a graduating-phase repo is the finish: it first re-runs the idempotent formal steps (so an interrupted graduation completes on rerun), then drops the phase key (removing an empty af.json) and appends one [graduated] LOG line only when every feature file is shipped or retired and af_lib.retro.unwatched is empty; otherwise it exits 1 with nothing written, naming each feature that is not shipped or retired and each shipped feature with empty owns.tests"
    test: "python3 -m pytest tests/test_graduating.py::test_graduate_finish -q"
  - id: "R4"
    must: "af status in a graduating-phase repo renders a GRADUATING header, a hardened N of M line (M = feature files other than the starter, N = those shipped with non-empty owns.tests), the IDs still open with their status, the formal queue and checks lines, and the finish command as the last line; it never renders the discovery dashboard"
    test: "python3 -m pytest tests/test_graduating.py::test_status_graduating -q"
  - id: "R5"
    must: "/af:spec --harvest in a graduating-phase repo (its preconditions now read the graduating phase, not the absent key) sorts every proposal by evidence: a capability with a passing test node keeps today's content bar; one without gets test: nodes naming the file and node the hardening plan will create in a path under the project's test directory (never manual: true for behaviour a test could assert, never a node claimed to pass); confirmed proposals are minted via af spec new --harvest --json -; after the mint the session proposes a separate groom: commit that runs af backlog queue over the untested IDs, following /af:kickoff's precedent"
    manual: true
  - id: "R6"
    must: "/af:done --harvest ships only harvested backlog features whose owns.tests is non-empty and whose test: nodes pass; a harvested feature with empty owns.tests or a test: node that does not yet exist is skipped by name as queued for hardening, not treated as a mismatch, so the verifier's unwatched bullet never rides a harvest review; the starter is retired as today and the route's next line names /af:build or /af:auto over the queue"
    manual: true
  - id: "R7"
    must: "docs/adoption.md's Graduating section, docs/workflow.md's harvest rows, docs/status.md and docs/checks.md describe the graduating phase, its refusals, the hardened line and the finish verbatim to the emitted text, and state plainly which rules are deterministic (R1-R4) and which are session prose observed at the activation checkpoint (R5-R6)"
    manual: true
---
## Why

Graduation today converts the prototype as it is: the harvest turns observed behaviour into shipped feature files, but a capability without tests ships with an honest manual requirement and an empty owns.tests, so its spec is a snapshot of graduation day, not a contract — the code can break and CI stays green, and af retro's unwatched list is a warning nobody is forced to act on. The framework promises shipped = code + tests + docs matching the spec; a graduated prototype is the one place that promise is knowingly skipped, and it is exactly the exit a team takes when the idea proved good and the code is worth keeping. This feature makes graduation do the hardening work through the machinery that already exists: af init --graduate opens a committed graduating phase instead of finishing in one commit; the harvest ships the capabilities that already have passing tests and mints the rest as backlog features whose test nodes name what the hardening plan will write; those features go through the ordinary plan, build and done (or /af:auto over the queue), so a fresh verifier confirms the new tests genuinely assert each must before the flip; new product specs are refused until the debt is paid, which also makes the finish condition derivable from feature status alone; and the finish drops the phase only when every feature is shipped or retired and no shipped feature is unwatched. Decision trail: conversation 2026-09-26 (graduation must do the work, through the backlog, under a phase that stays on while it is not done). Evolves F-020 R5-R7; F-020's discovery route and one-way rule are unchanged.

## Notes / decisions

- 2026-09-26 seeded at /af:spec
- 2026-10-03 [Discovered] Fable review at d51bcd8: R1 reverses F-020 R5 (graduation drops the phase today; tests/test_discovery.py::test_init_graduate pins it) and R6 contradicts F-020 R7 (the unwatched note), so the plan must rewrite F-020 R5–R7 with a dated Notes entry (shipped_requirements rule) and this feature must own tests/test_discovery.py, whose graduation tests change — added to owns.tests now. The owns overlap with F-020 on init/checks/status/cli is information, acknowledged in F-020's Notes.
- 2026-10-03 [Discovered] Plan 2026-10-03: R2's backend is af_lib/specgen.py (cmd_new), not af_lib/spec.py (the frontmatter parser, untouched) — owns.code swaps spec.py for specgen.py
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 1): R3's "nothing written" is scoped to the finish's own writes (phase key, af.json removal, the [graduated] LOG line); the idempotent formal steps run first and print did:/skip: as always — they are R3's own rerun recovery and cannot make the predicate pass vacuously, because an empty product/features/ gets the backlog starter back and F-001 (backlog) is then refused by name
- 2026-10-03 [Discovered] follow-up for F-003: tests/test_gate.py's comment above the w6p/w6q rows still says the only valid phase value is "discovery" — the literal beneath it now reads (discovery|graduating); the comment is F-003's to reword
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 3): D6 named two spec-writing bullets to replace but the harvest `test` bullet above them still sent a red or argv-refused command to "manual": true, contradicting the evidence sort — reworded in the same file (refused command → one argv; red command → untested; manual only for behaviour no test could assert), the pinned literals kept
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 3): D7's named deletion (the done route's sentence pair tying a harvested feature's empty owns.tests to an unwatched note in its review) was not present at HEAD — the done route never carried it; nothing to delete, the verifier's own unwatched bullet stays as D7 says
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 4): the finish's stdout is the formal steps' output in full — did:/skip:/note: lines plus the self-verify's relayed hook line (af check: ok (…)) — not only did:/skip: as D3 step 3 paraphrases; the refusal itself is stderr-only (run and verified); docs/adoption.md Finishing states the real shape
- 2026-10-03 [Discovered] follow-up for F-007: commands/init.md's graduate bullet still says --graduate is refused 'outside the discovery phase' — in a graduating repo it is the finish; Commit 4 added the one permitted sentence saying so, the refusal clause itself should read 'outside the discovery or graduating phase' (F-007's route file)
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 4, simplicity lens fix): the F-007 follow-up above is resolved in this unit — commands/init.md's graduate bullet was edited in place to 'outside the discovery or graduating phase' with 'in a graduating repo it is the finish' as its one sentence, replacing the four-line addition; no F-007 action remains
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 5): F-020 R5's refusal clause could not stay 'not in the discovery phase' as the unit brief paraphrased — in a graduating repo --graduate is the finish (R3), so R5 now reads 'refused in a repo with no phase (in a graduating repo the same command is the finish, F-024 R3)'; init.py's five refusals (unparseable or unknown phase; no phase; feature files; edited CLAUDE block; no commits) are otherwise unchanged
- 2026-10-03 [Discovered] Build 2026-10-03 (Commit 5): the shipped_requirements rule accepts F-020's R5–R7 rewrite — replayed as a commit in a scratch clone, af check --fast --gate main...HEAD names no shipped_requirements or F-020 finding; the range's 8 co_change findings (F-004, F-005, F-007, F-015, F-021, F-023 tests/docs) are the human-waiver set the plan's gate paragraph anticipates for Commits 1–4
- 2026-10-03 [Discovered] 2026-10-03 checkpoint leg (a) PASS on Fable 5.1 (scratch repo scratchpad/ckpt, graduated at 75e179f → commit 444ddb3): ./bin/af init --graduate opened the phase (af.json {"phase": "graduating"}, one [graduate] LOG line naming the finish); af status rendered '— GRADUATING phase', 'hardened 0 of 0 · open 1: F-001 (backlog)' and 'finish: ./bin/af init --graduate' last; echo '{}' | af spec new --json - exited 1 with the R2 text; a second --graduate exited 1 on stderr naming exactly F-001 (backlog) with the phase intact — dashboard and finish named the same debt. Observation: the vendoring step printed 'skip: vendoring (target is the checker's own source tree)' because the scratch repo's bin/af resolves af_lib from the plugin checkout (sandbox layout), not an F-024 behaviour
- 2026-10-03 [Discovered] 2026-10-03 checkpoint leg (b) PASS with one fix-forward on Fable 5.1 (scratch repo scratchpad/ckpt, e1bfd28 spec(harvest) + f430110 groom(harvest)): a fresh session following commands/spec.md harvest route spawned one proposal subagent whose harvest-2026-10-03.json tagged F-002 guess-scoring tested (both nodes exit 0) and F-003 player-greeting untested (test: names tests/test_greet.py, absent from git ls-files; why quotes the Untested ledger line); minted both via af spec new --harvest --json -, proposed and made the separate groom commit (af backlog queue F-003 → 'queued 1: F-003', starter unqueued); final status 'hardened 0 of 2 · open 3: F-001 (backlog), F-002 (backlog), F-003 (backlog)', queue top F-003. BUG found and fixed forward in this unit: the subagent stored the tag as a top-level JSON key and the route's exact mint command was refused ('af spec: unknown key(s): tag') — the skill and route now say the tag is read off the test: nodes (a node naming a file absent from git ls-files), never a handoff key; the leg's session worked around it by dropping the key. Observations: the groom template yields 'queue 1 features' (plural literal, cosmetic); lenses: [testing] minted with no docs/lenses/testing.md in the scratch repo (backlog is exempt; /af:plan JIT-seeds it, F-023 behaviour)
- 2026-10-03 [Discovered] 2026-10-03 checkpoint, before leg (c): the harvest minted lenses: [testing] on both scratch features while the scratch repo has no docs/lenses/testing.md — check_lenses would make the harvest flip red ('the flip is UNSOUND') and the step-1b specialist would have no lens doc; fix-forward in skills/spec-writing/SKILL.md harvest bar: lenses names only slugs whose docs/lenses/<slug>.md exists in the repo (an adopter gets lens docs from /af:plan's JIT step, which a harvested feature never runs); the scratch features were amended to lenses: [] in a named commit on the graduate branch as the fixed skill would have minted them
- 2026-10-03 [Discovered] 2026-10-03 checkpoint leg (c) PASS on Fable 5.1 (scratch repo scratchpad/ckpt, branch graduate off main: 4520dff → ff3725b flip F-002, a00d66c retire starter): a fresh session following commands/done.md harvest route verified preconditions (a)–(f) by command (gate-bearing ci.yml, no .new, baseline, BASE=main with zero feature files at the merge-base, clean tree, no in-progress, phase graduating); F-002 went through steps (1)–(4) — af check --all --strict ok, af:verifier spawned with 'no plan file exists', verdict: match @ 4520dff with mutation probes red/green, freshness guard, one review+flip commit, post-flip check ok; F-003 hit step (0) and printed 'skipped F-003: queued for hardening (owns.tests names tests/test_greet.py which does not exist yet)' with no check and no verifier spawn; starter retired with a dated Notes line; final 'af check --all --strict --gate main...HEAD' ok (3 features, all+gate+strict); closing next: line named /af:build F-003 or /af:auto 1 and the finish 'when af status shows open 0'; af status: 'hardened 1 of 2 · open 1: F-003 (backlog)', queue top F-003. No human present: the session self-approved both commits (flagged, not the route's intent). Observations: the session's first flip attempt was blocked by the PreToolUse guard on a 'git -c core.hooksPath=.githooks commit' spelling and its retry briefly committed the review without the flip (amended into one commit before the gate saw it) — the guard false positive is the recorded F-006 Ideas line; the harvest JSON still lists lenses: [testing] for F-002 after the lens amendment (recorded fact, not a verdict input)
- 2026-10-03 [Discovered] follow-up for F-011: agents/verifier.md says a plan with no ## Review is a mismatch (ANTIPATTERNS 10) and carries no harvest exception — leg (c)'s verifier resolved it correctly only because the spawn prompt said no plan file exists and the harvest variant licenses it; one sentence in the agent file naming the harvest variant would make the exception the file's own
- 2026-10-03 [Discovered] 2026-10-03 checkpoint leg (d) part 1 PASS on Fable 5.1 (scratch repo scratchpad/ckpt, branch graduate: 5c2ee6c plan(F-003), 4dd92ce feat(F-003)): ./bin/af init --graduate exited 1 with stderr 'error: graduation unfinished — not shipped or retired: F-003 (backlog) — harden through the queue (/af:build or /af:auto), then rerun ./bin/af init --graduate' and the tree unchanged; a fresh session ran /af:plan F-003 (critic shippable-once-fixed, advocate yes, converged round 1, 16 dispositions applied) and /af:build F-003 (green baseline, one fresh implementer wrote tests/test_greet.py seen red on a wrong expected string then green, af check --all --strict ok, flip to in-progress riding the content commit); status then read 'hardened 1 of 2 · open 1: F-003 (in-progress)' with 'building (1): F-003'. Session overrides flagged by the leg: build.md's branch step (on 'graduate', not a feature branch) and precondition 4 (/clear) were overridden by the brief; both commits self-approved — not the route's intent
- 2026-10-03 [Discovered] follow-up for F-012: commands/build.md step 1 has no graduating-phase branch rule — leg (d) ran /af:build F-003 on the graduation PR's branch 'graduate' because the harvest route leaves the session there; the honest flow is probably: merge the graduation PR, then each hardening feature on its own branch off main (one feature = one PR), and build.md should say so or name the exception
- 2026-10-03 [Discovered] follow-up for F-009 and F-012: the plan and implementer routes name docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, docs/CODE_QUALITY.md and docs/SECURITY_PRINCIPLES.md repo-relative, but an adopter repo carries none of them (leg (d) substituted the plugin's absolute paths for the panel and the implementer applied the lens one-liners without the depth docs); the planning skill already says so for docs/spec-format.md only — the ADR-001 F-005 Ideas line (af init vendors the quality docs) is the structural fix, the route text should name the plugin path meanwhile
- 2026-10-03 [Discovered] 2026-10-03 checkpoint leg (d) part 2 PASS on Fable 5.1 (scratch repo scratchpad/ckpt, branch graduate: 5663b94 F-003 review+flip, 74cb0e1 graduated): a fresh session ran the ordinary /af:done F-003 — af check --all --strict ok, af:verifier verdict: match @ 4dd92ce with five mutation probes red (noting a stale __pycache__ masked one same-size mutant until purged — future verifiers purge it or run python3 -B), freshness guard, one review+flip commit, --fast --changed ok; af status read 'hardened 2 of 2 · open 0'; ./bin/af init --graduate then exited 0 with stderr empty, the formal steps' skip:/self-verify lines, 'did: product/af.json (phase dropped — file removed, no keys left)' and 'did: product/decisions/LOG.md (+1 [graduated] line)'; af.json absent, the [graduated] LOG line verbatim to docs/adoption.md Finishing, the formal af status render with no GRADUATING suffix, hardened or finish line and byte-identical to docs/status.md's contract; a further --graduate exited 1 with 'error: not in the discovery or graduating phase — nothing to graduate or finish; af init wrote nothing' and nothing written. Every emitted string matched the four owned docs. Stand-in human approved both commits (no human present)
- 2026-10-18 [Discovered] Coordinated F-012 edit (2026-10-18): commands/done.md and commands/spec.md gained the pinned Worktree rule line (and, in done.md, the Worktree exit line) after the route paragraph; pinned full-line identical across the six committing commands by tests/test_build_command.py::test_worktree_per_session_route; the owner was missed by the F-012 plan's §D7 and surfaced by the gate's co_change on PR #83; rationale in product/plans/F-012-plan.md
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19): tests/test_discovery.py's hand-built formal-phase 'empty' fixture in test_check_discovery_phase is now initialised as a repository (one -q init line), because check_dead_refs (F-002 R7) reads the index fail-closed and a non-repo fixture would exit through the ls-files error; no assertion changed

## Acceptance review

- verdict: match
- reviewed-sha: 3c0627f
- date: 2026-10-03
- R1: test_graduate_opens_phase (7 named rows) genuinely asserts the must — the opening
  leaves `{"phase": "graduating"}` (a mode key beside it), baseline/hooks/CLAUDE swap/ci.yml
  pinned, the `[graduate]` LOG line matched by a full regex ending in the finish command,
  `phase_valid("graduating")`, `run_checks` with no phase finding and `check_nonempty`
  running, budgets running, the gate's schema message `(discovery|graduating)`, and
  `--graduate` refused in formal and INVALID repos with the tree unchanged. Mutation probes
  in a scratch copy, node rerun after each: P1 `PHASES = ("discovery",)` → RED; P1b finish
  command dropped from the LOG line → RED; P1c opening writes `phase = discovery` → RED.
  Behaviour read in af_lib/init.py (`run_init` dispatches on one `read_phase`; INVALID and
  None refuse before any write), af_lib/checks.py (`discovery = phase == "discovery"`,
  budgets skipped only in discovery), af_lib/gate.py (message built from `PHASES`).
  Testing lens: outcome literals, error paths each with the exact message, no network
  (`_gh_prs` stubbed), tmp_path repos — the one clock read is `date.today()` in `run_init`
  (the shell; `_run_graduate(root, today)` takes it as an argument, F-020's shape), tolerated
  by the `\d{4}-\d{2}-\d{2}` regex. CODE_QUALITY: One source of truth upheld (`GRADUATE_CMD`,
  `PHASES`, one `_phase_key` setter). cli-tool.md Correctness: `error:` on stderr + exit 1,
  bad config refuses to run — met. untested essentials: `_phase_key`'s `skip: (phase already
  graduating)` branch is unreachable from the opening (a graduating repo dispatches to the
  finish) — dead for this phase, no test needed; R1's black-box row is test_discovery.py's
  `run_af(root, "check", "--fast")` after the opening, not a subprocess `--graduate`
- R2: test_spec_new_refused_while_graduating (6 rows) asserts exit 1 + the exact stderr text
  naming `hardening queue` and `finish: ./bin/af init --graduate`, stdin unread
  (`stdin.tell() == 0`) and the tree snapshot unchanged; `--harvest` mints while graduating;
  `--harvest` refused in all three non-graduating shapes (no af.json, mode-only, discovery);
  INVALID af.json refused with and without the flag (fail-closed in the enforcement path);
  `spec evolve` unaffected; one subprocess row through the vendored binary with
  `(rc, stdout, stderr) == (1, "", NEW_REFUSED)`. Probes: P2 `and not args.harvest` dropped
  → RED; P2b graduating arm disabled → RED; P2c `--harvest` outside graduating allowed → RED;
  P2d INVALID arm dropped → RED. Behaviour read in af_lib/specgen.py `cmd_new` (phase read
  before `_load_doc`; `_Fail` → exit 1 via cli) and af_lib/cli.py (`--harvest` registered on
  `spec new`; test_cli.py asserts it on `--help`). SECURITY_PRINCIPLES trust-boundary: the
  phase is judged once by `read_phase` and consumed typed — met. Testing lens: in-process via
  the real parser plus one black-box row — met. untested essentials: the INVALID refusal is
  asserted in-process only, not through the binary (same `_Fail` path as the pinned row)
- R3: test_graduate_finish (12 rows) asserts the finish order and both halves: formal steps
  first (`did: <starter>` and `did: .githooks/pre-push` printed before the refusal on an
  interrupted opening; a red self-verify returns 1 with the phase intact and no
  `graduation unfinished`), then exact refusal strings for open-only (starter included, path
  order), unwatched-only, both halves `; `-joined, sorted unwatched (monkeypatched reversed
  list), unparseable feature naming the path; the success rows drop the key (file removed
  when `phase` was the only key, `mode` survives alone), append exactly one `[graduated]`
  line matched by full regex, and the rerun is refused as formal; `check_refs` asserted on
  both sides (shipped + missing test file red, backlog + planned test file green at wall and
  gate); one subprocess row with the refusal on stderr behind `error:` and stdout only
  `did:/skip:/note:/todo:/af check:` lines. `refused()` snapshots the whole tree so
  "nothing written" is the oracle. Probes: P3 `retro.unwatched` half dropped → RED; P3b
  `_run_formal` rc not propagated → RED; P3c backlog counted as paid → RED; P3d queue hint
  dropped from the refusal → RED. Behaviour read in af_lib/init.py `finish_debt` (never
  raises, returns errors) and `_run_finish`. CODE_QUALITY Explicit dependencies: the local
  `from af_lib import retro, spec` inside `finish_debt` is a hidden import-time dependency
  avoided for the retro → gate → init cycle — a named tactical tradeoff (plan A2) with its
  one-line why; Functional core / imperative shell: `_run_finish` carries three refusal
  branches around the one predicate — the decision is in `finish_debt`, the shell is ~20
  lines; both notes, neither breaks the must. untested essentials: a shipped feature whose
  `id` is not a string with empty `owns.tests` slips `retro.unwatched`'s `isinstance` filter
  and the finish would not name it (schema's finding, not the finish's; no test on the finish
  path); `_run_finish` on an af.json removed between the phase read and the drop (not a real
  path, no test)
- R4: test_status_graduating (7 rows) asserts header suffix ` — GRADUATING phase`,
  `hardened 1 of 4 · open 3: F-001 (backlog), F-004 (in-progress), F-003 (shipped,
  unwatched)` (M excludes the starter, retired counts in M not open, open_ before unwatched),
  `hardened 2 of 2 · open 0` with no trailing colon, `blocked` directly after the hardened
  line, every ID on one line at `checks.MAX_FEATURES` features, finish line last in both
  verbose modes, the unparseable fallback line via `cli.main(["status"])` with the formal
  `unparseable (1):` block and no `status: degraded`, and formal/INVALID renders carrying
  neither insertion; `DISCOVERY`/`Graduate when ready` absent. Probes: P4 finish line not
  appended → RED; P4b M counts the starter → RED; P4c open list capped at three → RED; P4d
  hardened line omitted → RED. Behaviour read in af_lib/status.py (`_hardened_line` reads
  `init.finish_debt`, every fragment through `_line`; both guards `== "graduating"`).
  cli-tool.md Performance "agent-context render budget: never a full dump": the open-ID list
  is deliberately uncapped — bounded by the features budget (≤25) and ruled in plan review
  (C10 withdrawn by three reviewers; R4 mandates the IDs) — a named note, not a violation
  that breaks the must; cli-tool.md Testing "test the binary as a black box": R4's closest
  row is `cli.main` in-process, no subprocess row (test_graduating.py's module docstring
  claims one black-box row per requirement — R1 and R4 have none in this file) — note.
  untested essentials: `hardened 0 of 0 · open 0` with zero feature files (the formal
  `no features found` state); a non-starter file whose basename equals `F-001-adopt-af.md`
  in a subdirectory is excluded from M by the basename compare
- R5 (manual): human confirmed — "Confirmed as observed": R5 as observed at
  activation-checkpoint leg (b) in the scratch repo (F-002 tested with both nodes exit 0,
  F-003 untested with its test: naming the absent tests/test_greet.py, both minted via
  `af spec new --harvest --json -`, the separate groom commit queued F-003), with the tag
  fix-forward (tag stored as a JSON key refused by the backend; now derived from the test:
  nodes) recorded in the Notes. Route text read: commands/spec.md names the graduating
  precondition, `--harvest --json -`, `af backlog queue <ID> [<ID> ...]` (cli.py `nargs="+"`)
  and the groom commit; skills/spec-writing/SKILL.md's harvest bar defines tested/untested
  off the nodes, `lenses` `[]`, manual only for behaviour no test could assert
- R6 (manual): human confirmed — "Confirmed as observed": R6 as observed at leg (c) (F-002
  shipped via af:verifier match @ 4520dff; F-003 printed `skipped F-003: queued for hardening
  (owns.tests names tests/test_greet.py which does not exist yet)`; starter retired; gate
  preview green; next line naming /af:build or /af:auto and the finish). Route text read:
  commands/done.md precondition (f) and step (0) skip-by-name, the closing `next:` line built
  on the finish command; skills/completing/SKILL.md's harvest variant says the skip is never a
  mismatch and the unwatched bullet never rides a harvest review (test_done_command.py pins
  both)
- R7 (manual): human confirmed — "Confirmed as observed": R7 as verified by two
  testing-lens passes checking every quoted string against live runs and by leg (d) part
  2's comparison of the finish output and the formal dashboard against the docs. Verifier's
  own check below under docs
- docs: docs/adoption.md Graduating/Finishing — all five opening refusals, the interruption
  note, `did: product/af.json phase = graduating`, the `[graduate]` and `[graduated]` LOG
  lines, both `phase dropped` did-lines, the unparseable and two-half refusal shapes, the
  stderr/stdout split and the `check_refs` exemption claim (checks.py `ACTIVE`) match the code
  verbatim; the deterministic-vs-session paragraph names R1–R4 and R5–R6 as the spec asks.
  docs/workflow.md — the three `af spec new` refusals, `--harvest --json -`, the groom
  commit grammar, the done route's precondition (f), skip line and `next:` line match
  specgen.py, spec.md and done.md verbatim. docs/status.md — header suffix, hardened line
  grammar (M/N/K, order, uncapped, exact `open 0`, unparseable fallback), finish line last,
  blocked after hardened match status.py. docs/checks.md — `af_lib.init.PHASES`, the gate
  message `(discovery|graduating)`, graduating runs every formal check, the four readers
  match the code. Existence ≠ activation: nothing new is installed; the phase gate fires at
  gate.py via the `PHASES` import (gate row red on `beta`), `--harvest` is wired on the
  parser (mints in the row), Lens-Review trailers `testing`/`simplicity` on every content
  commit of the range
- plan: product/plans/F-024-plan.md `## Review` ends `outcome: converged (round 2)`; round-2
  inline verdicts (critic shippable-once-fixed, advocate qualified yes, specialists
  shippable-once-fixed) are in their accepting sets, no blocker, C10 closed by three
  withdrawals; accepted dispositions spot-checked present in their named sections
  (`finish_debt` ×12, `NOT capped`, D5 message carrying the finish command, `MAX_FEATURES`,
  `never raises`, monkeypatched ordering row, `both sides`, twelve moving parts, speed bump,
  owns.code not shrunk, +70–90 LOC range, `not in discovery phase` moving literal). One stale
  detail: r2C5/§D4 cite `STARTER` at af_lib/init.py line 20 — it is line 22 at HEAD (the
  module docstring grew two lines in Commit 1); the constant and basename compare are as
  described
- lenses: docs/lenses/testing.md Code-time — every row asserts exact outcome (strings, exit
  codes, tree snapshots), error paths precede the happy path, rows are named for the spec
  line, no sleeps/network, 15 of 15 probes red (no test that cannot fail); the one
  wall-clock read is in the shell, noted under R1. docs/lenses/simplicity.md (Plan-time
  only): the plan deletes the opening's one-commit phase drop and counts twelve moving
  parts; the implementation computes the finish condition once (`finish_debt`) for two
  readers. docs/domain/cli-tool.md loaded; concerns cited under R1, R2 and R4
- unwatched: not applicable — owns.tests is non-empty (tests/test_graduating.py,
  tests/test_discovery.py)
- notes: `git status --porcelain` listed one line, the untracked `.claude/settings.local.json`
  (Claude Code's local permission cache, not tracked at HEAD, outside every owns glob);
  the tracked tree equals 3c0627f so the review proceeded — recorded, not waived silently.
  `./bin/af check --fast` at HEAD: ok (25 features). `--gate origin/main...HEAD` preview:
  8 `co_change` findings on co-owners F-004, F-005, F-007, F-015, F-021, F-023 (owns.code
  touched without their tests/docs) — the human-waiver set the plan's gate paragraph and the
  Notes (Commit 5) anticipate; not F-024's own. Branch `tests/test_discovery.py` (owned)
  passes (16) and its graduation rows now pin the opening's shape. Follow-ups recorded in
  Notes for F-003, F-009, F-011, F-012 are outside this feature's owns and were not acted on
