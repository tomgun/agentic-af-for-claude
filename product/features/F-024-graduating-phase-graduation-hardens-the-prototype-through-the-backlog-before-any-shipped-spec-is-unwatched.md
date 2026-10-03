---
id: "F-024"
title: "Graduating phase: graduation hardens the prototype through the backlog before any shipped spec is unwatched"
status: "in-progress"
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

## Acceptance review

(pending — written by the verifier at /af:done)
