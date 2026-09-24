---
id: F-012
title: Build & verify-fix loop (/af:build)
status: shipped
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [commands/build.md, skills/implementing/]
  tests: [tests/test_build_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:build F-NNN assembles per-task context from ONLY the feature file, its plan, its owns files, VISION.md, and ANTIPATTERNS.md — nothing else"
    test: "python3 -m pytest tests/test_build_command.py::test_minimal_context_assembly -q"
  - id: R2
    must: "Implementation runs in a fresh subagent on the feature's own branch, returning results as files, not conversation state"
    test: "python3 -m pytest tests/test_build_command.py::test_fresh_subagent_own_branch -q"
  - id: R3
    must: "The build ends with af check plus the feature's tests; on red it spawns a fix subagent from the failure output, re-runs, and after at most 3 iterations stops and reports"
    test: "python3 -m pytest tests/test_build_command.py::test_verify_fix_loop_max_3 -q"
  - id: R4
    must: "/af:build on a new feature recommends /clear when prior-task context is detected in the session"
    test: "python3 -m pytest tests/test_build_command.py::test_recommends_clear -q"
  - id: R5
    must: "A feature is never marked done while checks or tests are red"
    test: "python3 -m pytest tests/test_build_command.py::test_never_done_on_red -q"
---
## Why

Operationalizes the first-class design rule "LLMs get work in small batches with essential
context": frontmatter-first specs, per-task context assembly, fresh subagent per unit, and a
bounded verify-fix loop with zero custom engine code — the platform's subagents do the looping.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-030 (Autonomous
  Execution Engine / VerifyLoop, reduced to a skill-driven loop with max 3 iterations).
- 2026-08-29 [Discovered] activation checkpoint pinned (plan commit 3): human-started scratch-repo session, four scenarios — green path, deterministic constructed-red fix loop, max-3 stop with zero commits, /clear recommendation
- 2026-08-29 [Discovered] router landed ~90 lines vs the plan's ~34 estimate — plan-pinned preconditions/steps don't fit 34; A9 overflow rule honored in the load-bearing sense (full contract in the skill, no hard line trimmed)
- 2026-08-29 [Discovered] zero-LOC confirmed at build: counter unchanged (~2130/3000); no-arg /af:build (queue top via af backlog next) is best-effort until first real use — no Rn covers it
- 2026-08-29 [Discovered] activation checkpoint PASSED (fresh Sonnet sessions, installed plugin, scratch fixtures): (i) green path with flip riding batch 1, (ii) constructed-red repaired by the fix loop, (ii-b) exactly-3-iteration stop with zero commits and license held, (iii) /clear recommended before any spawn; bonus: full /af:done cycle passed against the fixture
- 2026-09-07 [Discovered] Coordinated F-017 edit: the pinned spawn-prompt template gained a code-quality lens block (heading plus exactly ten indented lens lines, each naming docs/CODE_QUALITY.md, five carrying self-report habits); R1's five-input contract is unchanged and still true -- on-demand reads under a template instruction are not context inputs; R1 governs up-front context assembly only. tests/test_build_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-08 [Discovered] Coordinated F-019 edit: the pinned spawn-prompt template gained a security lens block (heading plus exactly five indented lens lines, each naming docs/SECURITY_PRINCIPLES.md), inserted after the code-quality lenses and before the ambiguity-STOP sentence; R1's five-input contract is unchanged and still true under the recorded F-017 interpretation above. Logged deviation (F-019 plan rA5 principle -- shipped text never reworded to satisfy new text): F-019's plan pinned the heading as "...each names docs/SECURITY_PRINCIPLES.md for depth:", which would have broken F-017's shipped test tests/test_code_quality_doc.py::test_implementing_skill_carries_instructions (exactly ONE template line contains "for depth:"); the heading shipped as "Security lenses -- apply while coding; for depth, each names docs/SECURITY_PRINCIPLES.md:" -- same meaning, F-019 R3's must still satisfied, F-017's shipped test untouched. tests/test_build_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-13 [Discovered] Coordinated F-017 edit (2026-09-13): the one-source-of-truth lens line in the pinned spawn-prompt template gained the code-comment short form ('comments say why, never what, and never change history -- git owns it'); still exactly ten lens lines, heading unchanged, five inputs unchanged; the rule's depth lives in docs/CODE_QUALITY.md (F-017 Notes, same date).
- 2026-09-13 [Discovered] Coordinated F-017 edit (2026-09-13): the functional-core lens line in the pinned spawn-prompt template gained the self-report 'for each new test, name the broken implementation it was seen failing against'; still exactly ten lens lines, heading and five inputs unchanged.
- 2026-09-22 [Discovered] fix(F-012) 2026-09-22, reversing plan-review C10 (spec evolution stays the session's): the implementer records every discovery itself with af spec evolve <ID> --discovered before reporting, cross-feature findings in the grammar 'follow-up for F-NNN: <finding>'; the router's final report names only what is already in the working tree or git. Evidence: in the F-021 build both implementers reported discoveries correctly, the session routed one unit's and dropped one of the other's (docs/plugin.md, F-007's, going stale), and it survived only as conversation prose while the session recommended /clear — the routed handoff is where findings leak, and the skill's own rule is that files are the only result that survives a session. Discovery route unchanged and now stated: no feature file, so the [proto] LOG line stays the record. follow-up for F-010: /af:groom has no step sweeping product/features/*.md Notes for 'follow-up for F-NNN:' lines — the grammar is greppable today, consumed by nothing; groom intake should gain that sweep. Gate note: a Notes-only append to a shipped feature passes the F-003 gate's shipped_requirements rule (parsed requirements/owns compared, Notes ignored) and counts as decisions evidence — F-019's R5 fix entries are the precedent.
- 2026-09-23 [Discovered] Coordinated F-022 edit (2026-09-23, commit 8f73e03): commands/build.md precondition 3 now requires product/plans/<ID>-plan.md's ## Review to end with the literal outcome: converged (round N) — the literal converged, not merely an outcome: line, so an escalated plan is refused even after a human has cleared blocked: — replacing 'with at least one round recorded'; 'no converged plan, no build; route to /af:plan' and the retroactive-planning sentence stay. Nothing else in the file changed — other preconditions, steps and the pinned spawn-prompt template untouched, tests/test_build_command.py unedited (it never pinned the replaced wording); the new precondition text is pinned whitespace-collapsed by tests/test_plan_command.py::test_review_outcome_line (F-022's file). Rationale in LOG 2026-09-23 (F-022 entry).

## Acceptance review

- verdict: match
- reviewed-sha: 4dcbee6
- date: 2026-08-29
- R1: test_minimal_context_assembly genuinely asserts the pinned five-input
  spawn template (exactly five `- ` inputs in pinned order, the nothing-else
  line, read-reality/C8/C10 lines, router routes to the skill) — mutation
  probe: deleting the VISION.md input line turns it red; SKILL.md template
  matches the plan's pinned wording verbatim
- R2: test_fresh_subagent_own_branch pins the literal branch commands
  (`git rev-parse --abbrev-ref HEAD`, `git switch -c f-nnn-<slug>`, the
  other-branch stop), fresh-subagent + results-as-FILES +
  implementer-never-commits in router and skill; all present in
  commands/build.md steps 1/4 and the skill's loop contract
- R3: test_verify_fix_loop_max_3 asserts baseline < spawn < verify ordering
  by index on the router text, the missing-test = plan-bug routing, the
  verbatim-failure fix-prompt rule, and full-line equality (C9) of the three
  load-bearing lines across router and skill — verified byte-identical;
  mutation probe: changing "At most 3" to "At most 5" in the router turns
  it red. Skill's checker-semantics claim chased to af_lib/checks.py
  check_tests: shipped+in-progress `test:` commands run, `manual: true`
  skipped, nonzero exit/timeout = finding — claim holds
- R4: test_recommends_clear pins precondition 4 in the router — the
  prior-work trigger, literal `/clear`, the re-run instruction, and the
  honest label (self-assessed prose, checkpoint-proven, damage bounded by
  fresh assembly); all present verbatim
- R5: test_never_done_on_red pins never-writes-shipped +
  only-status-write-is-backlog→in-progress + red-path consequence in both
  files, the C5 step-7 ordering (checkpoint-before-/af:done by index), and
  budget deltas via the real checks.check_budgets — all present; the
  structural half is honestly attributed to the F-003 gate + CI, not
  claimed by these tripwires
- tests: all 5 nodes pass at 4dcbee6 (0.02s); zero backend code by design,
  so every node is a labeled content tripwire per the shipped F-009/F-011
  pattern — the honest split is stated in the test docstring, the skill,
  and workflow.md, and two mutation probes confirmed the tripwires fire
- activation: existence ≠ activation satisfied — the human-run checkpoint
  (fresh plugin sessions, scratch fixtures) passed all four scenarios:
  green path, deterministic constructed-red fix loop, exactly-3-iteration
  stop with zero commits, /clear recommendation ([Discovered] 2026-08-29;
  relayed in the /af:done spawn context). No-arg mode honestly labeled
  best-effort with no Rn, consistently in router, plan, and docs
- docs: docs/workflow.md /af:build section matches behavior as written —
  preconditions, five-input assembly, max-3 bound, C8 boundary, C5
  enumeration, ratchet extension (F-013 first mandatory use; F-012 built
  manually) all consistent with router/skill; the "what pytest proves"
  split is truthful. `./bin/af check --all --strict` green (15 features)
- notes: minor, non-blocking — R1's five-input count only counts lines
  starting with `- ` inside the template, so a sixth input smuggled in
  without that prefix would evade the count (the nothing-else line and
  full-template pin still cover it); feature file's ~90-line router
  [Discovered] note is accurate (88 lines)
