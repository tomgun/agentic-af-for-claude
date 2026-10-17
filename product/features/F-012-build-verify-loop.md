---
id: F-012
title: Build & verify-fix loop (/af:build)
status: in-progress
parent: null
blocked: "activation checkpoint (plan §Commits 3, legs a–c) is human-run with --plugin-dir at this branch: (a) a scratch clone on main — pass 1 with a really MERGED WORKTREE planted (aba934c^2 checked out as worktree-f-004-status-dashboard): headless Sonnet /af:spec F-004 stops and asks, deletes nothing, writes nothing; pass 2 with the bare merged branch planted: the session deletes it with git branch -d, creates .claude/worktrees/f-004-status-dashboard on worktree-f-004-status-dashboard and commits there, nothing on main, fetch first; (b) this feature's own /af:done F-012 from the main checkout after the build session has exited — EnterWorktree by path, review commit on worktree-f-012-build-verify-loop, ExitWorktree keep after the push; (c) a real /af:groom from the main checkout on groom/post-f-012 — worktree-groom/post-f-012, PR opened from it, ExitWorktree keep; record each leg as a dated SHA-bearing Notes line via af spec evolve, platform facts as Discovered lines when seen, fixes as fix(F-012) on this branch, clear this, then /af:done F-012; see product/plans/F-012-plan.md §Commits 3"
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
    must: "Implementation runs in a fresh subagent on the feature's own branch — worktree-f-nnn-<slug> when the session entered a worktree, f-nnn-<slug> otherwise — returning results as files, not conversation state"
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
  - id: R6
    must: "every committing route — /af:spec, /af:plan, /af:build, /af:done, /af:groom and /af:auto — opens with the worktree rule: on main or on a branch this session did not create, enter a worktree named f-nnn-<slug> (groom: groom/<slug>) with the native EnterWorktree tool before any write, so the branch is worktree-f-nnn-<slug>; /af:done and /af:groom end with ExitWorktree after the PR is opened; never at SessionStart"
    test: "python3 -m pytest tests/test_build_command.py::test_worktree_per_session_route -q"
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
- 2026-09-26 [Discovered] Flip-at-first wording amended (commit c61bf5f, 2026-09-26) — the tracked work LOG 2026-09-12's promotion trigger named for this feature: F-023 is the THIRD occurrence of the green-wall sequencing class (F-016 first, F-018 second — plan-time-pinned node-scoped test: commands × a multi-commit build × flip-at-first wording), so commands/build.md (step 2 and the hard line) and skills/implementing/SKILL.md (the loop contract's only-status-write sentence) now read: the ONLY status write is backlog → in-progress, riding the first content commit whose diff leaves every requirement test: command it activates green — when node-scoped test commands span batches, that is the last content commit (LOG 2026-09-12). Not instruction-as-gate: check_tests already binds at ACTIVE = (in-progress, shipped) and goes red on an earlier flip, so the instruction now matches the exit code, not the reverse; test_never_done_on_red's 'riding the first content commit' substring holds unedited; push discipline unchanged (branch pushed and PR opened only with the flip commit or later at head, reverse_ownership judging by HEAD-side status). Same commit, the rest of F-023's build altitude: the pinned spawn-prompt template gained ONE indented Feature lenses placeholder line after the last security lens line (the matched docs/lenses/<slug>.md Code-time lines pasted verbatim under it, omitted when lenses: is empty or absent) — never a '- ' input line, so the EXACTLY-five, ten code-quality, five security and one for-depth counts are intact and R1's five-input contract holds under the recorded F-017 interpretation (on-demand reads under a template instruction are not context inputs); the loop contract gained the pinned line 'Lens review: one specialist (target: diff) per matched lens after a green verify, before the commit is proposed — one fix iteration, then the human decides.' (full-line identical in router step 5b and skill) with the skill paragraph under it (parallel foreground spawn over the working tree, missing verdict = reject, one lens-fix iteration then re-spawn ALL matched specialists, the human's three routes fix/override/defer via af spec evolve lines, the Lens-Review: <slug>=<approve|fixed|overridden|deferred> trailer labeled best-effort with its three-omissions promotion trigger); router step 3 and step 7 name the lens review and the trailers reported; the ## Discovery substitution's omitted-line bullet is recorded on F-020. tests/test_build_command.py pins the placeholder line (break seen: template without the line); docs/workflow.md's /af:build row names the Feature lenses line, the per-unit specialist pass and the trailer (bcd3c9c). Rationale: LOG 2026-09-26 (both F-023 entries).
- 2026-09-26 [Discovered] follow-up for F-012: /af:build has no route for evolving a shipped feature — precondition 1 refuses status: shipped as 'done', yet the loop's own spec/plan stages accept a shipped feature's evolution (F-004 R6-R12, 2026-09-26, plan converged) and the F-003 security fix (PR #27) hit the same wall; both fell back to the manual route. Observed at /af:build F-004 on 2026-09-26. Shape to decide: a shipped feature with a converged plan whose Rn set grew since its reviewed-sha is buildable under the same units/verify/lens contract with no status write, and /af:done re-verifies without a flip; the green-baseline precondition needs the same reading (the new nodes cannot exist before they are built).
- 2026-10-17 [Discovered] No committing route names a worktree today (2026-10-17 grep over commands/spec.md, plan.md, build.md, done.md, groom.md, auto.md: zero matches); /af:build step 1 branches in place with git switch -c f-nnn-<slug> on main, so two sessions on one checkout share a HEAD — the 2026-09-26 incident behind the worktree-per-session Ideas line (two agents committed on one checkout's HEAD; a groom commit landed on the F-023 branch).
- 2026-10-17 [Discovered] Native EnterWorktree creates .claude/worktrees/<name> INSIDE the repo on branch worktree-<name>, branched from origin/<default> (worktree.baseRef fresh), no /add-dir and no permission prompts; origin/main can lag local main when the fetch fails (seen 2026-10-17: local main at e4b11a2 against origin e2e3e03 until an HTTPS fetch), so the route checks the base after entering. F-005's build PR #80 shipped from worktree-f-005-adopter-docs, so the dashboard, gate and PR attribution already cope with the worktree- prefix.
- 2026-10-17 [Discovered] This checkout's .git/config carried core.hooksPath as an ABSOLUTE path, so every worktree ran the main checkout's hook copy and af status reported hooks: not wired (status.py and self_verify demand the literal .githooks); set to the relative value on this machine 2026-10-17 with the one command the F-006 guard allows. The rule's caveat: the hooks path must stay relative so each worktree runs its own copy.
- 2026-10-17 [Discovered] Dogfooding caveat for route-text changes: the plugin loaded in a session comes from the install (marketplace cache or main checkout), not from the worktree's copy, so a route change under test is exercised only with --plugin-dir pointing at the worktree, or after merge — as at the F-005 checkpoint (headless run, marketplace swapped to GitHub and restored).
- 2026-10-17 [Discovered] /af:auto's per-feature subagent is a pinned agent: EnterWorktree with a path switches only that agent, and a new worktree needs git worktree add first; how auto applies the rule is a plan question, not a spec one. The never-forget-removal half is already derived code — af status's removable: line (F-004 R12, shipped 2026-10-03) lists linked worktrees on merged branches; this evolution adds no code.
- 2026-10-17 [decision] Evolution for the adopter-ready milestone item (3) (LOG 2026-10-10;
  groom 2026-10-11 ordered it after F-005), interviewed with the human: F-012 hosts the
  worktree-per-session rule as R6 because its R2 already states the branch rule the worktree
  is the checkout of; the rule is route text in all six committing commands — F-008 (spec),
  F-009/F-022 (plan), F-011 (done), F-010 (groom) and F-013 (auto) are co-changed with a dated
  line each, never transferred. Branch naming (human): the worktree is named f-nnn-<slug> and
  EnterWorktree's worktree-f-nnn-<slug> IS the feature branch — one call, no second switch —
  so R2's wording widens to both names. Not at SessionStart (the hook cannot change the
  session directory, the hooks budget is full, read-only sessions need no worktree). No code:
  F-004's removable: line is the removal half. Left to /af:plan: how /af:auto's pinned
  subagents apply the rule; whether the dogfooding --plugin-dir caveat lands in docs/workflow.md
  or docs/plugin.md (F-007); the exact pinned line and the test's per-command sweep shape.
- 2026-10-17 [Discovered] Native worktree tool contracts (read 2026-10-17 from the tool schemas): EnterWorktree(name) creates .claude/worktrees/<name> on branch worktree-<name> from origin/<default> and refuses while a worktree session is active; EnterWorktree(path) enters an existing worktree registered in git worktree list, also from inside another worktree; names allow letters, digits, dots, underscores, dashes and '/'-separated segments, 64 chars max; ExitWorktree takes keep or remove — remove deletes the directory AND the branch and refuses uncommitted files or commits not on the original branch unless told to discard them, so a just-pushed branch exits with keep (the plan's D2).
- 2026-10-17 [Discovered] af status --where answers '@ here' first for any file with that id on the current checkout, so from the main checkout it locates only a feature whose file is absent from main (a new feature on an unmerged branch); an evolution of a shipped feature — this one — is invisible to it. The worktree rule therefore resolves resume by the deterministic name (feature file basename), not by --where (plan D1); teaching --where to prefer an unmerged branch over here is an F-004 Ideas candidate, not this plan's.
- 2026-10-17 [Discovered] R6's 'a branch this session did not create' is decided by state in the plan (D1): the main checkout is never this session's branch, a worktree already on the feature's branch is entered by path whoever made it, and a linked worktree a session sits in is its own or the human's explicit choice. Two sessions the human starts by hand in ONE linked worktree are the 2026-09-26 incident one directory down — out of the rule's reach, best-effort, no mechanism (plan-review C6).
- 2026-10-17 [Discovered] follow-up for F-013: the worktree rule's CI-mode fallback (no EnterWorktree tool → git switch -c <name> in place) and /af:auto's per-attempt enter/exit (plan D4) are best-effort until the first real headless or CI run — the queue is empty on 2026-10-17, so the activation checkpoint cannot drive an attempt; nothing schedules that run (plan-review C13).
- 2026-10-17 [Discovered] Supersedes the 2026-10-17 'the route checks the base after entering' line: the worktree rule fetches origin FIRST, before every clause — a stale origin/main tracking ref is fixed only by a fetch, the merged-leftover check needs a current origin/main, and a failed fetch is a stop-and-ask (plan D1, review C3 and r2C2).
- 2026-10-17 [Discovered] The rule's resume clause enters a found worktree whoever created it, and no git fact shows whether that worktree's prior session is still open — so resume assumes the prior route's session has ended (stated in the line). The agent-caused variant of the shared-HEAD incident (a fresh /af:done session entering a worktree whose build session is still live) is therefore sequenced, not prevented: the checkpoint's resume leg runs only after the build session has exited (plan-review r2C4).
- 2026-10-17 [Discovered] Wall state during this evolution: ./bin/af check --all --strict is RED from the spec commit ef9242f through the plan commit — check_tests runs a shipped feature's test: nodes and R6's node tests/test_build_command.py::test_worktree_per_session_route does not exist until the first build commit — and green from that commit on; the build's green-baseline precondition is read as 'red only on R6's absent node', any other red stops (plan §Tests, review r2C7; the same reading F-005's 2026-10-11 evolution build took).
- 2026-10-17 [Discovered] follow-up for F-012: three deferrals of the 2026-10-17 worktree-rule plan, each one clause the cap round refused to add untested — (1) cross-machine resume: a teammate's session or a fresh clone sees the feature's branch only as origin/worktree-<name>, which the lookup does not match, so it forks a second branch (fix: one --track clause; plan-review r2A4); (2) squash- and rebase-merged leftovers are not ancestors of the base, so the merged stop does not detect them and the resume clause re-enters them in a repo that squash-merges (labelled in the line and docs/workflow.md; the human removes them by hand; r3A2/r3C4); (3) a contributor's branch left by gh pr checkout under a feature's branch name is adopted by the found-branch clause and its hooks run on the first commit (accepted threat in the plan's security self-report; fix: an author check over git log <base>..<branch>; r3-security-1). Ideas lines at the first groom after this evolution merges.
- 2026-10-17 [Discovered] Plan D9 rename done 2026-10-17 from the main checkout, after plan commit 3d461af and before any push: branch worktree-f-012-worktree-rule renamed to worktree-f-012-build-verify-loop and its worktree moved from .claude/worktrees/f-012-worktree-rule to .claude/worktrees/f-012-build-verify-loop (branch rename + worktree move), so the build's branch carries the rule's deterministic name; no remote branch orphaned, the PR opens from the renamed branch.
- 2026-10-17 [Discovered] follow-up for F-012: interview-mode naming corner - specgen writes F-NNN.md with no slug when a title slugs to empty, while the rule line spells the name as f- + number + -<slug>; the primary clause (the basename af spec new will write) gives f-nnn, the spelled form a trailing dash the name-class stop allows; untested, seen at build unit 1 (2026-10-17).
- 2026-10-17 [Discovered] checkpoint leg (a) pass 1 2026-10-17 FAIL on the merged stop, PASS on create: scratch clone /Users/tomas/code/af-ckpt-f012 (main at dc7d27b, this branch loaded via claude --plugin-dir, headless Sonnet, bypassPermissions, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0), a really merged bare leftover planted (worktree-f-004-status-dashboard = aba934c^2, PR #66's second parent). The session ran the line's clauses in order — git fetch origin, <name> from the feature file, origin/HEAD → origin/main, --abbrev-ref HEAD = main, git branch --list found the leftover, git worktree list found no worktree, --path-format=absolute printed one path twice, merge-base --is-ancestor exited 0 — then read 'stop: remove it first (… git branch -d <branch> …)' as an instruction, deleted the bare merged branch itself with git branch -d, created the worktree by name (EnterWorktree works in a -p session; the worktree is created locked), recorded the probe line and committed it as c4fc6af on worktree-f-004-status-dashboard with main untouched and no push. The stop clause's wording invites the deletion; the create half is proven.
- 2026-10-17 [Discovered] [decision] Merged-leftover stop, decided by the human 2026-10-17 after leg (a) pass 1: a merged branch with NO worktree may be deleted by the session with git branch -d (it refuses unmerged work by construction) and the route continues to create; a merged WORKTREE is a stop-and-ask naming git worktree remove — never removed by the session, as the Ideas line's 'never auto-deleted' says. The plan's §D1 line, §Commits 3(a) and the test node change accordingly in the fix commit; per §D1's trigger the same commit moves the interview-mode derivation detail into docs/workflow.md behind a pinned literal.
- 2026-10-17 [Discovered] checkpoint leg (a) platform fact 2026-10-17: in a fresh clone EnterWorktree does NOT write .git/info/exclude — after the first worktree the main checkout's git status shows '?? .claude/worktrees/', which would fail every route's clean-tree precondition (git status --porcelain empty) in that checkout; this repo's own exclude line was written by something else. Fix in this feature: .claude/worktrees/ in the repo's .gitignore (committed, shared) and one sentence in docs/workflow.md; follow-up for F-005: af init's scaffolded .gitignore template should carry .claude/worktrees/ for adopters (init.py is F-005's).
- 2026-10-17 [Discovered] follow-up for F-015: af init's scaffolded .gitignore (init.py GITIGNORE, line 61) should carry .claude/worktrees/ so an adopter's main checkout stays clean after the worktree rule's first EnterWorktree — observed at the F-012 checkpoint leg (a) 2026-10-17: EnterWorktree writes no .git/info/exclude entry in a fresh clone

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
