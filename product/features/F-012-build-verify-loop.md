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
- 2026-10-17 [Discovered] checkpoint leg (a) pass 1 (rerun at 2e4cc23) 2026-10-17 PASS — the merged stop: scratch clone /Users/tomas/code/af-ckpt-f012 (main at dc7d27b, this branch via claude --plugin-dir, headless Sonnet, bypassPermissions, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0) with a really MERGED WORKTREE planted (aba934c^2 checked out at .claude/worktrees/f-004-status-dashboard on worktree-f-004-status-dashboard). /af:spec F-004 ran the clauses in order (fetch; <name> from the feature file; origin/HEAD → origin/main; git worktree list found the worktree; --abbrev-ref HEAD = main; --path-format=absolute printed one path twice; --is-ancestor exited 0; origin/main..branch empty), then STOPPED AND ASKED naming `git worktree remove <path>` for the human — no EnterWorktree, no deletion, no write, no commit; main at dc7d27b untouched.
- 2026-10-17 [Discovered] checkpoint leg (a) pass 2 (at 2e4cc23) 2026-10-17 PASS — the bare-branch path and create: the same clone reset with the bare merged branch planted (worktree-f-004-status-dashboard = aba934c^2, no worktree). /af:spec F-004 fetched first, resolved the same clauses, deleted the bare merged branch with git branch -d (exit 0), created the worktree by name (EnterWorktree(name=f-004-status-dashboard) → .claude/worktrees/f-004-status-dashboard on worktree-f-004-status-dashboard, from the fetched origin/main), recorded the probe line and committed it as 7474d8b on that branch, main untouched, nothing pushed. Platform facts observed across the three runs: EnterWorktree works in a -p session by name (the session loaded it via ToolSearch); the worktree it creates is registered locked; it writes no .git/info/exclude entry in a fresh clone (the clone's main checkout showed '?? .claude/worktrees/' — the fix's .gitignore line is on this branch, not on the clone's main); the session never called ExitWorktree on the spec route, as designed.
- 2026-10-17 [Discovered] blocked cleared 2026-10-17 after leg (a): legs (b) and (c) are not separate probes but the feature's own /af:done F-012 and a real /af:groom, run headless from the main checkout with --plugin-dir at this branch (b on Opus — it writes the real verdict; c on Sonnet), their commits, pushes and PRs pre-approved by the human on 2026-10-17 in conversation; a set blocked: would read to the verifier as an open human question, so it is cleared here and each leg's observation lands as a dated Notes line after its run — (b)'s after the flip commit (the gate's freshness check excludes the feature file), (c)'s beside the groom PR.
- 2026-10-17 [Discovered] checkpoint leg (b) run 1 2026-10-17 — the worktree rule's RESUME half PASS, the /af:done verdict mismatch: a headless Opus /af:done F-012 started in the MAIN checkout (this branch loaded via claude --plugin-dir, bypassPermissions, CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0, origin fetch over HTTPS via a per-process url.insteadOf) ran the line's clauses in order — git fetch origin; origin/HEAD → origin/main; <name> f-012-build-verify-loop; git branch --list found worktree-f-012-build-verify-loop; --is-ancestor exited 1 (not merged); HEAD main; six commits of its own; git worktree list showed the existing worktree — and entered it with EnterWorktree(path) (works in a -p session, also by path), landing on this branch at 7286875 with a clean tree; the four lenses approved over origin/main...HEAD; the verifier (Opus) wrote mismatch @ 7286875 on R2 — test_fresh_subagent_own_branch pinned its three branch literals over the whole router, so step 1 reverted to v1 stayed green and the rev-parse pin was met by the rule line itself — committed as evidence aec646a; no push, no PR, and no ExitWorktree: the exit line fires after the route's final push, which a mismatch never reaches, so the session ended inside the worktree (the next route's already-here clause covers that state). Fix: the R2 node now asserts over the step-1 slice (between '1. Branch (R2)' and '2. ') and the two probes the verifier saw green on R6 ((a failed fetch: stop and ask); the human runs) are pinned; leg (b) reruns at the fix commit.

## Acceptance review

- verdict: match
- reviewed-sha: e19bf04
- date: 2026-10-18
- R1: test_minimal_context_assembly genuinely asserts the five-input
  spawn template: exactly five `- ` inputs in pinned order, the
  nothing-else line, the lens blocks inside the template and the C8
  boundary. Mutation probe (scratch copy /tmp/f012v2probe): renaming the
  VISION.md input in SKILL.md → RED. Behaviour: skills/implementing/ is
  untouched by this evolution and the template matches. Code-quality,
  security, simplicity and testing lenses: no new violation. untested
  essentials: none new (the v1 note stands: a sixth input without a `- `
  prefix would get past the count)
- R2: the prior mismatch is fixed. test_fresh_subagent_own_branch now
  asserts its branch literals over the step-1 slice
  (`between(ROUTER, "1. Branch (R2)", "2. ")`), so the Worktree rule line
  can no longer satisfy them. Mutation probes on R2's own node, all RED:
  (1) step 1 reverted to the v1 text from origin/main; (2) "on
  `worktree-<name>`" changed to "on the feature branch" in step 1; (3) the
  `git rev-parse --abbrev-ref HEAD` literal dropped from step 1 (this was
  GREEN at 7286875 and is RED now); (4) `main` → stop changed to
  `main` → continue; (5) "ONE fresh implementer subagent" dropped from the
  router; (6) "FILES" lowercased in the skill. One probe stayed GREEN, and
  it is named rather than verdict-breaking: rewriting the `main` clause as
  "`git switch -c <name>` in place (the worktree rule was skipped)" keeps
  every pinned literal. That is the content-tripwire ceiling the file's
  docstring states; every natural break goes red. Behaviour as read: step 1
  matches the widened must. The worktree branch is the default,
  `git switch -c <name>` is the CI fallback, `main` → stop with the
  skipped-rule message, and any other branch → stop. Code-quality: One
  source of truth (the CI fallback is spelled in both the rule line and
  step 1; the plan labels this). untested essentials: the `main` clause's
  stop-vs-continue semantics are pinned only through the literal "the
  worktree rule was skipped", so a rewrite that keeps that literal passes
- R3: test_verify_fix_loop_max_3 genuinely asserts the ordering, the max-3
  line and full-line equality between router and skill. Mutation probe:
  "At most 3" → "At most 5" in the router → RED. Behaviour: steps 5 and 6
  and the skill are unchanged by this evolution.
  `./bin/af check --all --strict` is green at e19bf04 (25 features,
  all+strict). All 7 nodes of tests/test_build_command.py pass. untested
  essentials: none new
- R4: test_recommends_clear genuinely asserts the precondition-4 literals.
  Mutation probes: "RECOMMEND `/clear` and re-run" → "consider clearing
  and re-run" in precondition 4 → RED; the trigger line "Prior work
  visible in this session" reworded → RED. (A first probe that replaced
  only the first occurrence hit the discovery bullet on line 57 and
  stayed GREEN. That is correct, because that bullet is not the pinned
  text; I retargeted the probe.) Behaviour unchanged. untested essentials:
  none new
- R5: test_never_done_on_red genuinely asserts never-writes-shipped, the
  only-status-write rule in both files and the step-7 ordering. Mutation
  probe: "/af:build NEVER writes `status: shipped`" → "MAY write" → RED.
  The shipped → in-progress flip rode the first content commit f9d766c,
  which is the evolution route the plan pinned (the F-005 precedent). It
  is outside precondition 1 by the plan's own Scope, and the 2026-09-26
  follow-up line tracks it. untested essentials: none new
- R6: test_worktree_per_session_route genuinely asserts:
  - the rule line is identical across all six routes and the doc;
  - its clause order and its placement before each route's anchor;
  - the exit line and its last-paragraph placement in done/groom;
  - auto's per-attempt sentences, and that no hook names EnterWorktree;
  - the doc literals, the specgen slug expression and the .gitignore line.

  Mutation probes, all RED:
  - the rule line dropped from groom.md;
  - `keep` → `remove` in done.md's exit line;
  - hooks/session_start.sh naming EnterWorktree;
  - "; never at SessionStart" dropped uniformly from all six and the doc;
  - "EnterWorktree named" turned into a `git switch` uniformly;
  - "(a failed fetch: stop and ask)" → "(a failed fetch: continue)" uniformly;
  - "(the human runs" → "(the session runs" uniformly.

  The last two were GREEN at 7286875 and are now pinned by e19bf04.
  Behaviour as read: the line sits after each route paragraph and before
  the first step in all six files; .gitignore carries `.claude/worktrees/`.

  Activation (existence ≠ activation):
  - Leg (a) fired the create clause, the merged-worktree stop-and-ask and
    the bare-branch `git branch -d` path in a scratch clone at 2e4cc23
    (Notes 2026-10-17).
  - Leg (b) run 1 fired the resume clause, EnterWorktree by path from the
    main checkout (Notes 2026-10-17).
  - Not yet fired at this sha: the ExitWorktree `keep` exit line and the
    `groom/<slug>` route (leg c). The exit line fires only after the
    route's final push, which comes after this verdict, so it cannot have
    fired yet. The Notes commit both to dated lines after their runs. That
    is a named note for the human merge, not a firing claim I can make.

  Code-quality:
  - One source of truth: the rule line has 7 copies, held equal by the
    six-way plus doc pin, by design.
  - Module size vs. context window: the rule line is 2,103 bytes on one
    line, and the plan's growth trigger has already fired once.

  Security:
  - Trust-boundary validation: the `[a-z0-9-]` name-class stop runs
    before any git command uses the name.
  - Least privilege: the session may run only `git branch -d` on a bare
    merged branch, never `-D`, and never removes a worktree.
  - One threat is accepted with its reason: adopting a contributor's
    `gh pr checkout` branch (follow-up line).
  - Injection and OWASP awareness: the test's `eval(SLUG_EXPR, ...)` runs
    a constant defined in the test, not file content (observation only).

  Testing lens: "One behaviour per test" is stretched (one node for the
  whole R6 must, the v1 tripwire pattern). "No real cwd": it reads real
  repo files by design, as a content tripwire.

  untested essentials:
  - `merge-base` exit codes other than 0/1;
  - the empty-branch "no commits of its own" case;
  - the CI fallback with no EnterWorktree tool (follow-up for F-013);
  - squash- and rebase-merged leftovers (labelled as undetected);
  - cross-machine resume through origin/worktree-<name>;
  - the interview-mode empty-slug name (follow-up for F-012).

  All are behavioural; only their wording is pinned.
- plan review: product/plans/F-012-plan.md is unchanged since 7286875. Its
  `## Review` ends with `outcome: converged (round 3)`. Round 3's inline
  verdicts are in their accepting sets: critic, security and simplicity
  shippable-once-fixed; code-quality and testing shippable; advocate
  qualified yes. Blockers 0. Accepted dispositions re-spot-checked in the
  sections they name, all present:
  - r3C2: "and not merged" in the §D1 line;
  - r3C4: the base from `refs/remotes/origin/HEAD`;
  - r3C6: the step-1 slice in §D5 (e), which the R2 node now uses too;
  - r3C9: `git branch -d <branch>` (REVISION 4);
  - r3-security-1: the ACCEPTED threat in the self-report.
- docs: docs/workflow.md is unchanged since 7286875. Its "The worktree rule
  (F-012 R6)" section quotes the rule and exit lines verbatim (pinned
  equal). Re-checked against the backend:
  - the ID mint matches af_lib/specgen.py `_next_id`, which takes the max
    of `_local_max` and `_gh_max`, plus 1;
  - the slug expression matches specgen.py exactly (pinned);
  - the `removable:` line is real (af_lib/status.py);
  - `.claude/worktrees/` is in .gitignore.

  The /af:build workflow row is unchanged and still true.
- platforms: none named in the frontmatter, so no docs/domain doc applies
- lenses: `./bin/af spec lenses F-012` resolves to code-quality, security,
  simplicity and testing (project defaults). Each docs/lenses/<slug>.md
  exists; citations are under each requirement above
- notes:
  - Every requirement is individually clean at e19bf04. The 7286875 R2
    mismatch is fixed by test-only scoping in e19bf04 (the route text is
    unchanged), and both R6 probes left green last time are now pinned.
  - Before merge: the activation legs still open (the exit line under
    leg (b), and leg (c)'s groom route) must land as dated Notes lines.
    The human merge owns that check.
  - Specialist diff panel (relayed): code-quality, security, simplicity
    and testing all approve. Simplicity-1..4 are non-blocking: the rule
    duplicated across six command files, the rule as chained prose, the
    archived v1 plan copy, and the one-line edits across other feature
    files.
  - Probes ran in /tmp/f012v2probe, copied from a `git archive` of
    e19bf04; the worktree was never mutated.
