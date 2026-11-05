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
    must: "every committing route — /af:spec, /af:plan, /af:build, /af:done, /af:groom and /af:auto — opens with the worktree rule: on main or on a branch this session did not create, enter a worktree named f-nnn-<slug> (groom: groom-<slug>) with the native EnterWorktree tool before any write, so the branch is worktree-f-nnn-<slug>; /af:done and /af:groom end with ExitWorktree after the PR is opened; never at SessionStart"
    test: "python3 -m pytest tests/test_build_command.py::test_worktree_per_session_route -q"
  - id: R7
    must: "/af:build proposes every commit — each batch commit of the work-unit loop and the discovery route's one commit — through the structured question tool (AskUserQuestion in Claude Code) whose question text carries the proposed commit message and the files-changed summary and whose options are exactly approve / amend / drop, never a prose prompt answered by a typed commit: approve commits as proposed, amend takes the human's change and re-proposes, drop leaves the working tree uncommitted as evidence; the max-3 STOP hands its three routes (fix by hand / re-plan / set blocked:) through the same tool; under /af:auto the auto-reviewer stands in and no question is asked"
    test: "python3 -m pytest tests/test_build_command.py::test_structured_commit_proposal -q"
  - id: R8
    must: "the pinned spawn-prompt template carries one Rules line asking the implementer to put the requirement ID in every new test's name (test_r3_<behaviour>) or describe block (describe('<thing> (R1, R2)')) — or, when the spec already pinned the node name, in the test's first docstring line — so a review reads which must a test asserts without opening the feature file; the five context inputs and every lens line stay unchanged"
    test: "python3 -m pytest tests/test_build_command.py::test_requirement_id_in_test_names -q"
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
- 2026-10-17 [Discovered] checkpoint leg (a) pass 1 (rerun at 2e4cc23) 2026-10-17 PASS — the merged stop: scratch clone /Users/tomas/code/af-ckpt-f012 (main at dc7d27b, this branch via claude --plugin-dir, headless Sonnet, bypassPermissions, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0) with a really MERGED WORKTREE planted (aba934c^2 checked out at .claude/worktrees/f-004-status-dashboard on worktree-f-004-status-dashboard). /af:spec F-004 ran the clauses in order (fetch; <name> from the feature file; origin/HEAD → origin/main; git worktree list found the worktree; --abbrev-ref HEAD = main; --path-format=absolute printed one path twice; --is-ancestor exited 0; origin/main..branch empty), then STOPPED AND ASKED naming `git worktree remove <path>` for the human — no EnterWorktree, no deletion, no write, no commit; main at dc7d27b untouched.
- 2026-10-17 [Discovered] checkpoint leg (a) pass 2 (at 2e4cc23) 2026-10-17 PASS — the bare-branch path and create: the same clone reset with the bare merged branch planted (worktree-f-004-status-dashboard = aba934c^2, no worktree). /af:spec F-004 fetched first, resolved the same clauses, deleted the bare merged branch with git branch -d (exit 0), created the worktree by name (EnterWorktree(name=f-004-status-dashboard) → .claude/worktrees/f-004-status-dashboard on worktree-f-004-status-dashboard, from the fetched origin/main), recorded the probe line and committed it as 7474d8b on that branch, main untouched, nothing pushed. Platform facts observed across the three runs: EnterWorktree works in a -p session by name (the session loaded it via ToolSearch); the worktree it creates is registered locked; it writes no .git/info/exclude entry in a fresh clone (the clone's main checkout showed '?? .claude/worktrees/' — the fix's .gitignore line is on this branch, not on the clone's main); the session never called ExitWorktree on the spec route, as designed.
- 2026-10-17 [Discovered] blocked cleared 2026-10-17 after leg (a): legs (b) and (c) are not separate probes but the feature's own /af:done F-012 and a real /af:groom, run headless from the main checkout with --plugin-dir at this branch (b on Opus — it writes the real verdict; c on Sonnet), their commits, pushes and PRs pre-approved by the human on 2026-10-17 in conversation; a set blocked: would read to the verifier as an open human question, so it is cleared here and each leg's observation lands as a dated Notes line after its run — (b)'s after the flip commit (the gate's freshness check excludes the feature file), (c)'s beside the groom PR.
- 2026-10-17 [Discovered] checkpoint leg (b) run 1 2026-10-17 — the worktree rule's RESUME half PASS, the /af:done verdict mismatch: a headless Opus /af:done F-012 started in the MAIN checkout (this branch loaded via claude --plugin-dir, bypassPermissions, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0, origin fetch over HTTPS via a per-process url.insteadOf) ran the line's clauses in order — git fetch origin; origin/HEAD → origin/main; <name> f-012-build-verify-loop; git branch --list found worktree-f-012-build-verify-loop; --is-ancestor exited 1 (not merged); HEAD main; six commits of its own; git worktree list showed the existing worktree — and entered it with EnterWorktree(path) (works in a -p session, also by path), landing on this branch at 7286875 with a clean tree; the four lenses approved over origin/main...HEAD; the verifier (Opus) wrote mismatch @ 7286875 on R2 — test_fresh_subagent_own_branch pinned its three branch literals over the whole router, so step 1 reverted to v1 stayed green and the rev-parse pin was met by the rule line itself — committed as evidence aec646a; no push, no PR, and no ExitWorktree: the exit line fires after the route's final push, which a mismatch never reaches, so the session ended inside the worktree (the next route's already-here clause covers that state). Fix: the R2 node now asserts over the step-1 slice (between '1. Branch (R2)' and '2. ') and the two probes the verifier saw green on R6 ((a failed fetch: stop and ask); the human runs) are pinned; leg (b) reruns at the fix commit.
- 2026-10-18 [Discovered] CI red on PR #83 at abdf5e9 (2026-10-18): tests/test_init.py::test_no_plugin_root_doc_reads (F-005's R9 sweep) flagged all six commands — REVISION 4's rule line pointed at docs/workflow.md ('derived as docs/workflow.md's worktree section shows'), a framework doc no adopter receives, a dead reference in every adopter (ANTIPATTERNS 14). The flip was unsound by the done route's own post-flip rule, so it was reverted (334da79); the derivation is back in the line compactly and the ignore clause names .gitignore alone (REVISION 5); /af:done reruns at the fix commit.
- 2026-10-18 [Discovered] follow-up for F-011: /af:done's wall is ./bin/af check --all --strict — the deterministic checks plus the features' test: nodes — while CI also runs the FULL pytest suite (python3 -m pytest tests/), so a change that trips another feature's content tripwire (here F-005's R9 sweep over commands/) passes /af:done, flips shipped, and goes red only on the PR; observed 2026-10-18 at F-012's leg (b). Candidate: the completing route's step 1 (or the gate preview) runs the full suite as CI does, or af check gains the suite as one node; F-011 owns the route, F-002 the checker.
- 2026-10-18 [Discovered] checkpoint leg (b) run 2 (at e19bf04) 2026-10-18 PASS — resume by path and the exit: a headless Opus /af:done F-012 started in the MAIN checkout (this branch via claude --plugin-dir, bypassPermissions, origin over HTTPS via a per-process url.insteadOf) ran the line's clauses in order (git fetch origin; origin/HEAD → origin/main; <name> f-012-build-verify-loop; the branch resolved by git rev-parse --verify to worktree-f-012-build-verify-loop; --is-ancestor exit 1; HEAD main; eight commits of its own; git worktree list found the existing worktree) and entered it with EnterWorktree(path); clean tree, af check --all --strict ok; the four lenses approved over origin/main...HEAD (code-quality, simplicity, testing on Sonnet; security on Opus); the verifier (Opus) wrote match @ e19bf04 (the R2 mismatch at 7286875 closed by the step-1 slice); the freshness guard held; the review + shipped flip landed as abdf5e9; git push -u origin created the remote branch and gh pr create opened PR #83; then ExitWorktree(keep) returned the session to the main checkout — the exit line's first real firing. The flip preceded this line, so the verifier could not record its own leg; the gate's freshness check excludes the feature file.
- 2026-10-18 [Discovered] checkpoint leg (c) 2026-10-18 PASS — create by name and the exit, on a real groom: a headless Sonnet /af:groom started in the MAIN checkout (this branch via claude --plugin-dir, bypassPermissions, origin over HTTPS via a per-process url.insteadOf), topic post-f-012 chosen first, ran the line's clauses in order (git fetch origin; origin/HEAD → origin/main; git branch --list found no groom branch; HEAD main; git worktree list showed only the F-012 worktree; --path-format=absolute printed one path twice) and created the worktree with EnterWorktree(name=groom/post-f-012) from the fetched origin/main (89ecf17, ahead of the local main at dc7d27b); swept, took in the five follow-up lines (the guard refused three as command arguments, so the session used the backend's stdin form), placed them, appended the LOG entry, committed 342e408 (BACKLOG.md and LOG.md only), pushed, opened PR #84, and ExitWorktree(keep) returned to the main checkout. Platform fact: EnterWorktree maps the '/' in a name to '+' — the worktree landed at .claude/worktrees/groom+post-f-012 on branch worktree-groom+post-f-012, not the groom/<slug> form the line promised, so the line now names `groom-<slug>` (branch worktree-groom-<slug>) and the class stop needs no groom/ exception; the groom PR's branch keeps its observed name.
- 2026-10-18 [Discovered] checkpoint leg (b) run 3 (at 4e02c63) 2026-10-18 — resume by path PASS again, verdict mismatch on R6's own text: the headless Opus /af:done ran the clauses in order (fetch updated the branch ref; origin/HEAD → origin/main; branch resolved by rev-parse --verify; git worktree list showed the F-012 and groom+post-f-012 worktrees; HEAD main; --is-ancestor exit 1; eleven commits of its own), entered by path, found a clean tree, af check --all --strict ok and the FULL pytest suite green (216), four lenses approve (security on Opus), then the verifier (Opus) wrote mismatch @ 4e02c63: R6's must still said '(groom: groom/<slug>)' while the line, the docs and the R6 node say groom-<slug> since 4e02c63 — a uniform groom-<slug> → groom/<slug> probe goes RED on the must's own form; all 21 probes red otherwise, R1–R5 genuine. Evidence commit 91e69c1, no push, no exit (a mismatch never reaches the final push). Fix: R6's must reworded to groom-<slug> here (an in-progress feature's spec edit, the session's own), /af:done reruns.
- 2026-10-18 [Discovered] checkpoint leg (b) run 4 (at 96025c0) 2026-10-18 PASS — the feature's own /af:done to match: the headless Opus session started in the MAIN checkout ran the line's clauses in order (git fetch origin updated the branch ref; origin/HEAD → origin/main; <name> f-012-build-verify-loop; the branch by rev-parse --verify; HEAD main; --path-format=absolute printed one path twice; git worktree list showed the F-012 and groom+post-f-012 worktrees; --is-ancestor exit 1; thirteen commits of its own) and entered the existing worktree with EnterWorktree(path); clean tree at 96025c0; af check --all --strict ok, the FULL pytest suite 216 passed, the gate preview over origin/main...HEAD ok; four lenses approve (security on Opus); the verifier (Opus) wrote match @ 96025c0 with all 28 probes red (R6 reverted to groom/<slug> now red too); the freshness guard held; the review + shipped flip landed as b67025c, git push origin updated PR #83 (no second PR), and ExitWorktree(keep) returned the session to the main checkout. Labelled, not proven: the renamed groom-<slug> form has not run in a real /af:groom (leg (c) ran the groom/ form, which EnterWorktree mapped to groom+post-f-012); the create-by-name call is the same shape leg (a) proved for f-004-status-dashboard, so the next real groom after merge is its first run. This line lands after the flip because the verifier cannot record its own leg; the gate's freshness check excludes the feature file.
- 2026-11-05 [Discovered] R7–R8 added at /af:spec (evolve, 2026-11-05; milestone 2 item 2, LOG 2026-11-05, grouped by owning feature — one feature one PR): R7 the human's DX (5) line (BACKLOG 2026-09-13/14: the structured question tool worked well for the API-pin decision, manual re-verification and both flip approvals), scoped here to /af:build's commit proposals and the max-3 STOP; /af:done's and /af:spec's halves of DX (5) are F-011's and F-008's evolutions. R8 the F-012 test-name line (septelligence review 2026-09-26), extended for a node name the spec already pinned (the ID then goes in the test's first docstring line — this repo's specs name their nodes at /af:spec, so a pure naming rule would be unmeetable). Text-only; the kickoff route already asks its confirm and exit through the same tool (F-021 R2/R4), the precedent this follows
- 2026-11-05 [Discovered] boundary clause (the F-011/F-012 Ideas line, milestone 2 item 3), implementer half checked 2026-11-05: the pinned template already carries it — 'The feature file is otherwise never edited: af spec evolve is its only write; status, requirements, owns and blocked stay untouched' — so no F-012 text changes for it; the other half (the verifier and the auto-reviewer list every [Discovered] entry added in the reviewed range as a scope change) is F-011's and F-013's

## Acceptance review

- verdict: match
- reviewed-sha: 96025c0
- date: 2026-10-18
- R1: test_minimal_context_assembly genuinely asserts the five-input
  spawn template: exactly five `- ` inputs in pinned order, the
  nothing-else line, the lens blocks inside the template and the C8
  boundary. Mutation probes (scratch /tmp/f012v5 → /tmp/f012v5run, a
  `git archive` of 96025c0), all RED: the `- product/VISION.md` input
  renamed; a sixth `- docs/workflow.md` input added; "NOTHING else up
  front" reworded. Behaviour: skills/implementing/SKILL.md's template
  matches the must. Lenses: code-quality, security, simplicity and
  testing found no violation. untested essentials: a sixth input written
  without a `- ` prefix would get past the count (the v1 note stands)
- R2: test_fresh_subagent_own_branch asserts the branch literals inside
  the step-1 slice (`1. Branch (R2)` to `2. `), not the rule line above
  it. Mutation probes, all RED: `worktree-<name>` dropped inside step 1
  only; "ONE fresh implementer subagent" → "an implementer subagent" in
  the router; "FILES" → "messages" in the skill. Behaviour as read: step
  1 continues on `worktree-<name>` (or on `<name>` via the CI fallback),
  stops on `main` ("the worktree rule was skipped") and stops on any
  other branch. That matches the must's two branch forms. Code-quality,
  One source of truth: the fallback is spelled twice in step 1 (labelled
  in the plan; the must holds). untested essentials: none beyond R6's
  list (a session obeying the stop is checkpoint territory)
- R3: test_verify_fix_loop_max_3 genuinely asserts the
  baseline < spawn < verify order, the max-3 line, the verbatim
  failure-output rule and full-line equality between router and skill.
  Mutation probes, all RED: "At most 3" → "At most 5" in the router only;
  the same change in both files (the literal pin catches it); "failure
  output relayed VERBATIM" → "failure summary". Re-derived at 96025c0:
  `./bin/af check --all --strict` gives ok (25 features), and
  `python3 -m pytest tests/` gives 216 passed. untested essentials: none
  new
- R4: test_recommends_clear genuinely asserts the precondition-4
  literals. Mutation probe: "RECOMMEND `/clear`" → "consider clearing" →
  RED. Behaviour unchanged. untested essentials: none new
- R5: test_never_done_on_red genuinely asserts never-writes-shipped, the
  only-status-write rule in both files and the step-7 ordering. Mutation
  probes, all RED: "NEVER writes `status: shipped`" → "writes `status:
  shipped`" in the router; the never-done line reworded in the skill.
  Behaviour: the unsound abdf5e9 flip stays reverted (334da79), and the
  status is still in-progress at this head, so nothing is marked done
  over red. untested essentials: none new
- R6: the run-3 mismatch is closed. 96025c0 rewords the must to
  "(groom: groom-<slug>)", and now the must, the pinned rule line in all
  six commands, docs/workflow.md and the R6 node all agree. Re-read
  against the must: every committing route (spec, plan, build, done,
  groom, auto) carries the identical `Worktree rule:` line before its
  first step. The line calls EnterWorktree before any write, so the
  branch is `worktree-<name>`. The `Worktree exit:` line (ExitWorktree
  `keep`, after the final push and PR open) is the last line before
  "Hard lines:" in done.md and groom.md. No hook names EnterWorktree.
  Mutation probes, all RED: rule dropped from groom.md; rule dropped from
  auto.md; one word reworded in plan.md's copy; the create clause turned
  into an in-place `git switch -c` uniformly; `groom-<slug>` →
  `groom/<slug>` uniformly (the must's old form now fails the node);
  "never at SessionStart" dropped uniformly; exit line dropped from
  groom.md; `keep` → `remove` in done.md; hooks/session_start.sh naming
  EnterWorktree; the rule moved below Discovery route in build.md; "(a
  failed fetch: stop and ask)" → "continue" uniformly; auto's "then the
  worktree rule above" dropped; auto's "Attempt end: ExitWorktree"
  dropped; the name-class stop deleted uniformly; the `.gitignore` line
  removed; "never removed by the session" dropped uniformly.
  Activation (Notes): leg (a) fired create, the merged-worktree stop and
  the bare-branch `git branch -d` path; leg (b) runs 1–3 fired resume by
  path; run 2 fired ExitWorktree `keep`; leg (c) fired the groom create
  and exit. Existence ≠ activation (named note, not a verdict input): leg
  (c) ran the old `groom/post-f-012` text, so the `groom-<slug>` form has
  not fired yet. Dash-only names via EnterWorktree(name) are proven by
  leg (a). Code-quality, Module size vs. context window: the rule line is
  about 2KB, and the plan records the D1 cut trigger yielding to the
  adopter constraint. Code-quality, One source of truth: the line has
  seven copies by design, held as one by full-line equality. Security,
  Trust-boundary validation: the `[a-z0-9-]` class stop comes before
  every git command. Security, Least privilege: `git branch -d` only,
  never `-D`, and worktrees are never removed by the session. Accepted
  threat (labelled in the plan): a `gh pr checkout` branch gets adopted.
  Testing, One behaviour per test: one node covers the whole R6 must
  (the tripwire pattern, labelled in the module docstring). untested
  essentials: the failed-fetch stop at runtime; `merge-base` exits other
  than 0/1; the empty-branch "no commits of its own" case; the CI
  fallback with no EnterWorktree tool (follow-up for F-013); squash- and
  rebase-merged leftovers (labelled undetected); cross-machine resume
  through origin/worktree-<name>; the interview-mode empty-slug name; the
  renamed groom-<slug> form unfired
- plan review: product/plans/F-012-plan.md `## Review` ends with
  `outcome: converged (round 3)`. Round 3's inline verdicts: critic,
  security and simplicity shippable-once-fixed; code-quality and testing
  shippable; advocate qualified yes. All are in their accepting sets.
  Accepted dispositions spot-checked against the plan body, all present:
  r3C2 "and not merged", r3C4 `refs/remotes/origin/HEAD`, r3C8
  `groom-post-f-012`, r3A3 `.strip("-")`, r3-security-1 `gh pr checkout`,
  r3-testing-1 "thirteen". Named note (carried from run 3): 4e02c63
  rewrote r3C8's and C8's disposition text in the round tables from
  `groom/` to `groom-` after convergence. 96025c0's REVISION 5 addition
  names the must reword but not the rename's cause (EnterWorktree maps
  `/` to `+`), which lives only in the feature Notes
- docs: docs/workflow.md "The worktree rule (F-012 R6)" quotes the rule
  and exit lines verbatim (pinned equal). Its groom example, derivation
  paragraph, slug expression (equal to af_lib/specgen.py's),
  `.claude/worktrees/` ignore and --plugin-dir caveat match the line as
  implemented. No command or doc still names `groom/<slug>`; the
  remaining `groom/` mentions are dated history in Notes and the plan
- platforms: none named in the frontmatter, so no docs/domain doc applies
- lenses: `./bin/af spec lenses F-012` resolves to code-quality,
  security, simplicity and testing (project defaults). Each
  docs/lenses/<slug>.md exists. Security and simplicity have no
  Code-time lines, so their Plan-time questions were used. Citations are
  under each requirement above
- notes: the gate preconditions were re-derived (`git status
  --porcelain` empty, HEAD 96025c0). 96025c0 also adds F-020 and F-024
  co-change Notes lines with `Sync-Waived` trailers naming this
  feature's R6 node as the one pin. Specialist diff panel (relayed): all
  four approve. Probes ran in /tmp/f012v5run, copied from a `git archive`
  of 96025c0; the worktree was never mutated
