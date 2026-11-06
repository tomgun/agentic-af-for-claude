---
id: F-013
title: Autonomy (/af:auto + CI mode)
status: shipped
parent: null
blocked: "ACTIVATION CHECKPOINT unrun (product/plans/F-013-plan.md ## Commits 3): human-run on a throwaway GitHub repository af-initialised with four backlog features queued F1, F3, F2, F4 (F3's owns overlap F1's on an uncreated file, F2 disjoint, F4 with a shell-metacharacter owns entry, plus two planted malformed Queue lines), the plugin loaded from this worktree (claude --plugin-dir) — (a) /af:auto 3 --parallel starts F1 and F2 at once, F3 waits naming F1's PR, F4 and the planted lines are refused and surfaced, the main checkout stays clean, each PR's diff stays within its owns, each plan carries a real panel review; (b) each undrafted PR's body carries ## Evidence for its own head SHA; (c) a narrowed must: with no Notes line → scope changes names it, reject, the attempt stops and (d) no new attempt starts; (e) an explained narrowing → approve; (f) the Agent tool withheld → STOP nesting unavailable. Record each outcome as a dated Notes line via af spec evolve, clear this field, then /af:done F-013"
personas: [maintainer]
owns:
  code: [commands/auto.md, .github/workflows/auto.yml, agents/auto-reviewer.md]
  tests: [tests/test_auto.py]
  docs: [docs/autonomy.md]
requirements:
  - id: R1
    must: "/af:auto N loops over the Queue running spec-check → plan → panel → build → verify → PR per feature, each implementation in a fresh subagent on its own branch"
    test: "python3 -m pytest tests/test_auto.py::test_local_queue_loop -q"
  - id: R2
    must: "Features with blocked: set are skipped and surfaced; the human merges every PR — autonomy never merges to main"
    test: "python3 -m pytest tests/test_auto.py::test_skips_blocked_human_merges -q"
  - id: R3
    must: "CI mode runs via claude-code-action with an explicit runner permission allowlist — never a blanket permission skip"
    test: "python3 -m pytest tests/test_auto.py::test_ci_permission_allowlist -q"
  - id: R4
    must: "CI mode enforces max-turns, a real USD-cost budget, and a wall-clock timeout, and a failed run is reported as a PR comment, not a silent red job"
    test: "python3 -m pytest tests/test_auto.py::test_budgets_and_failure_comment -q"
  - id: R5
    must: "the auto-reviewer, when it stands in for the human at a commit proposal, lists under a scope changes: line every [Discovered] Notes line the pending diff adds to the feature file and every requirement whose must: text the diff changes or removes, and rejects a changed or removed must: that no dated Notes line in the same diff explains — the boundary clause's autonomous half, mirroring the verifier's (F-011 R8); none when the diff touches neither"
    test: "python3 -m pytest tests/test_auto.py::test_auto_reviewer_scope_changes -q"
  - id: R6
    must: "the draft PR /af:auto opens at the first content commit is filled at its step 7 (gh pr ready) with /af:done's evidence block (F-011 R7: Verified by, Verifier verdict and reviewed-sha, each manual outcome — always unconfirmed here — and the screenshots element), written under a ## Evidence heading with the draft body kept; the one-line summary comment follows"
    test: "python3 -m pytest tests/test_auto.py::test_draft_pr_evidence_body -q"
  - id: R7
    must: "/af:auto N --parallel runs up to wip_limit (product/af.json; the gate's default is 2) attempts at once, each a fresh per-feature subagent in a worktree the session makes per the worktree rule (zero engine code; the subagent invokes the planning, implementing and completing skills itself and spawns its own panels and implementers — nesting the platform allows three layers deep — and, having no AskUserQuestion, takes the auto-reviewer stand-in and the unconfirmed-manual rule exactly as the sequential loop does) running the unchanged sequence spec-check → plan → build → verify → PR; the feature is the unit of parallelism — one branch, one PR, one owns set — and the loop takes the queue in order, starting a feature only when its owns globs are pairwise disjoint from every running attempt's (an overlapping feature waits until the earlier PR merges and the queue is re-read); the human merges every PR; without --parallel and in CI mode the loop stays sequential, and interactive /af:build stays serial"
    test: "python3 -m pytest tests/test_auto.py::test_parallel_mode_route -q"
---
## Why

Phase 4 — autonomy on top of the same gates, not around them: the bot ships one real backlog
feature end-to-end, passing the identical walls, merged by a human. This feature gets its own
mini-plan before build (parallel-PR semantics, runner permissions, and budgets are designed
there, not here).

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 4) / old-repo capability F-029 + cap 9
  (Autonomous Workflows / Autonomous Formal Profile; profile → command, human still merges).
- 2026-08-29 [Discovered] R4's 'token budgets' is satisfied by --max-turns + --max-budget-usd (a real USD-cost cap) + timeout-minutes wall-clock; no separate token-count flag exists in the claude CLI, and this plan doesn't fabricate one (ANTIPATTERNS #14)
- 2026-08-29 [Discovered] owns.code gains agents/auto-reviewer.md — VISION's autonomous-commit-review rule needs a dedicated fresh-context reviewer, kept separate from agents/critic.md (plan-review only, contract stays intact)
- 2026-08-29 [Discovered] CI mode auth switched from a raw anthropic_api_key to claude_code_oauth_token (secrets.CLAUDE_CODE_OAUTH_TOKEN, minted via 'claude setup-token' against the maintainer's Claude subscription) — no separate API billing needed; verified real against claude-code-action's own action.yml, not fabricated. See LOG 2026-08-29.
- 2026-08-30 [Discovered] Checkpoint scenario (iii) real-fire caught a CI-mode bug: claude-code-action needs an explicit github_token input (mapped to OVERRIDE_GITHUB_TOKEN in its own source) or it falls back to an OIDC-based GitHub-App token exchange requiring id-token: write, which this workflow's least-privilege permissions block never granted. Fixed by passing github_token: ${{ secrets.GITHUB_TOKEN }} — no new permission needed. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Checkpoint scenario (iv), real-fire, third finding: after the github_token fix, /af:plan's parallel critic+advocate spawn defaulted to background execution (Claude Code v2.1.198+ default) and the session gave up trying to wait for them (wrong wait tool reached for), producing a silent no-op success (0 commits, 0 PR, num_turns:23) rather than a real build. Candidate fix: force run_in_background:false via a CI-mode-only prompt preface in .github/workflows/auto.yml, layered on top of the unmodified planning skill, not yet verified live. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Checkpoint scenario (iv) fully closed, real-fire: (1) foreground-subagent fix confirmed working live; (2) claude-code-action needs explicit plugin_marketplaces/plugins inputs to load the plugin at all in headless mode (settings.json alone doesn't do it) — auto.yml gains plugin_marketplaces: './' + plugins: 'af@agentic-af'; (3) a dead-glob-rule analog for requirement tests found via a test fixture, not this feature's own scope, recorded for reuse; (4) CI mode needs the repo's 'Allow GitHub Actions to create and approve pull requests' Actions setting enabled — a documented prerequisite, not a code fix. See LOG 2026-08-30.
- 2026-08-30 [Discovered] Default --max-turns raised 40 -> 80 — empirically, a tiny 2-work-unit checkpoint fixture needed 71 turns for the full plan/build/done cycle, meaning 40 would misclassify genuinely successful real runs as failed. No universally-correct number exists (feature complexity varies per project); docs/autonomy.md states this as a tunable starting point, not a precise calibration. See LOG 2026-08-30.
- 2026-08-31 [Discovered] /af:retro's first real run (2026-08-30) found R4's must: text still said 'token budgets' even though this was already disclosed as inaccurate in a 2026-08-29 Notes entry (no token-count flag exists in the claude CLI) — the must: text itself was never corrected. Reworded to name the three real, verified knobs directly (max-turns, USD-cost budget, wall-clock timeout); code/tests/docs already matched this.
- 2026-08-31 [Discovered] Sonnet 5 re-review (2026-08-31, post-hoc, informational; intended as a Fable pass but the subagent inherited the session's then-active Sonnet 5 default -- a true Fable rerun follows as its own entry. F-013 was built entirely during the silent Fable->Sonnet model-default-reset window, see LOG.md 2026-08-31 correction): all load-bearing external-API claims independently re-verified against real upstream source (claude-code-action pin resolves to v1.0.210; oauth/github_token/plugin_marketplaces/plugins inputs all real; isLocalPath accepts a bare ./; af@agentic-af resolves via this repo's own marketplace.json); tests re-run 4/4 pass, af check --all --strict green. One factual error found and fixed in the same diff: docs/autonomy.md and the LOG's 2026-08-30 entry both misstated the max-turns 80 comparison as roughly double the 71-turn checkpoint data point (only ~13% more); the actual doubling is 80 vs. the old default of 40 -- corrected in docs/autonomy.md, LOG.md left append-only with a dated correction line.
- 2026-08-31 [Discovered] Fable 5 re-review rerun (2026-08-31; model verified as claude-fable-5 from the subagent transcript this time): every prior Sonnet-pass finding independently confirmed against reality -- the action pin re-resolved to v1.0.210 via gh api, all four action inputs present in action.yml at the pinned commit, isLocalPath and af@agentic-af re-verified, tests 4/4 and af check all+strict green, the max-turns arithmetic fix correct, and the prior pass's Sonnet attribution itself confirmed from the 6e90b8b6 session transcript. Two substantive NEW findings: (1) the branch-protection backstop both commands/auto.md and docs/autonomy.md cite for the never-merges guarantee does not exist on this repo and cannot be enabled (private repo, GitHub returns 403 Upgrade-to-Pro; a known plan limit) -- so the documented enforcement is text-tier only in reality, an ANTIPATTERNS #5 existence-vs-activation drift in the docs' claim, not the code; (2) CI mode's --allowedTools grants unscoped Bash(gh *), permitting gh pr merge at the permission tier -- narrowing to the subcommands the router actually uses (pr create/comment/ready/list, auth status) would enforce never-merges structurally for free. Cosmetic: commands/auto.md step 2 duplicates 'skip, surfaced' in one sentence and test_skips_blocked_human_merges pins that wording verbatim, tripwiring the wart until both are edited together.
- 2026-09-23 [Discovered] Coordinated F-022 edit (2026-09-23, commit 8f73e03): commands/auto.md step 4's escalation clause reworded — 'If round 2 still ends in a standing reject/no verdict, the planning skill ITSELF sets blocked: (its own existing contract)' became 'If the loop escalates (outcome: escalated — a reject/no still standing at the round cap, an unaudited blocker or contest in the cap round, a no-progress stop, or a panel that could not report), the planning skill ITSELF sets blocked: (its own contract)'; the run still skips, surfaces and STOPS, and the planning skill stays unmodified by /af:auto. Nothing else in the file changed; tests/test_auto.py pins nothing on this line and was not edited. Part of F-022's R2 sweep of round-2 cap wording (pinned by tests/test_plan_command.py::test_round_cap_and_escalation). Rationale in LOG 2026-09-23 (F-022 entry).
- 2026-09-26 [Discovered] Coordinated F-023 edit (commits 5c9fbdd and c61bf5f, 2026-09-26): agents/auto-reviewer.md's Hunt-for list gained one bullet — resolve each lenses: entry to docs/lenses/<slug>.md yourself (read on demand, never pasted), check the diff against its ## Code-time lines, a violation a numbered finding and a reject when it breaks a must: or an ANTIPATTERNS rule; its fail-closed verdict clause is unchanged and is the clause the specialist's diff target reuses. commands/auto.md step 5 now layers THREE additions (was TWO): the new Lens review bullet inherits the implementing skill's per-unit specialist pass unmodified and, with no human present, treats a reject still standing after its one fix iteration exactly like an auto-reviewer rejection — gh pr comment with the findings verbatim, skip, surfaced, STOP THE RUN (the human decision point has no human); step 5's closing stops-early sentence is deliberately unchanged, the STOP living in the bullet itself. docs/autonomy.md names the standing lens-review reject in its stop-the-run list and beside the auto-reviewer paragraph. tests/test_auto.py pins the bullet (break seen: bullet absent); never-merges grep and the auto.yml pins untouched. Rationale: LOG 2026-09-26 (F-023 entry).
- 2026-10-17 [Discovered] Coordinated F-012 edit (2026-10-17): commands/auto.md gained the pinned Worktree rule line (applied at loop step 1 per attempt) plus the two plan §D4 sentences after its route paragraph; the rule line is pinned full-line identical across the six committing commands by tests/test_build_command.py::test_worktree_per_session_route; rationale in product/plans/F-012-plan.md
- 2026-11-06 [Discovered] R5–R7 added at /af:spec (evolve, 2026-11-06; milestone 2 items 3 and 4, LOG 2026-11-05, grouped by owning feature): R5 the boundary clause's autonomous half (the auto-reviewer lists a pending diff's [Discovered] lines and must: changes and rejects an unexplained narrowing — the mirror of F-011 R8's verifier bullet); R6 the draft PR's evidence body (F-011's follow-up for F-013: the completing route's push-and-PR step, F-011 R7, finds the draft by its head commit and fills it under ## Evidence; /af:auto only undrafts after); R7 the human's parallel-mode line. Platform facts checked 2026-11-06 against code.claude.com/docs (sub-agents, worktrees): a subagent may spawn subagents three layers deep; a subagent never has AskUserQuestion and invokes plugin skills through the Skill tool; the Agent tool's isolation option makes a work tree whose path and branch naming the docs do not pin — so the plan has the session make each attempt's tree with the rule's own command and the per-feature subagent enter it by path. Gate facts: wip_limit in product/af.json, DEFAULT_WIP = 2 in af_lib/gate.py, counted per gated range's head tree. Text only, no code
- 2026-11-06 [Discovered] R7 reworded at /af:plan 2026-11-06 (round-1 finding C11, R5's own rule applied to this plan): 'in its own worktree (the platform's worktree isolation, zero engine code; …)' became 'in a worktree the session makes per the worktree rule (zero engine code; …)' — the plan refuses the Agent tool's isolation option because the docs pin neither its path nor its branch name, and the rule's names keep af status's removable listing and the branch grammar true. Planner-made, riding the plan commit
- 2026-11-06 [Discovered] plan Surface 3's pinned owns-overlap one-liner calls spec.load, which af_lib/spec.py does not define (it has load_features(root) and parse_frontmatter(text) only): run 2026-11-06 it raises AttributeError and exits 1 for every pair (F-005/F-013 included), so a crash reads as overlap; unit 1 stopped before any edit pending a plan amendment
- 2026-11-06 [Discovered] plan amended 2026-11-06 after the implementer's stop (its line above): the one-liner now calls spec.load_features (plan ff21752) and exits 3 for overlap, 0 for disjoint, so a traceback's exit 1 is read as a STOP never a verdict; Surface 4 rewritten to docs/autonomy.md's real structure — the parallel section before ## CI mode, the R6 clause in the never-merges section, the 'one feature in flight' and 'Parallel-PR semantics are out of scope' sentences reworded
- 2026-11-06 [Discovered] platform facts behind R7's route (code.claude.com/docs sub-agents, checked 2026-11-06): a background subagent's permission prompts surface in the main session, named by subagent, and the human approves or denies each (auto-denial only under permissionMode: dontAsk), so parallel mode keeps the human at the permission point and needs no allow rule beyond the sequential loop's; a nested background child that outlasts its spawner reports to the main conversation instead of its spawner, so every spawn inside a parallel attempt runs in the foreground
- 2026-11-06 [Discovered] the overlap one-liner's 'or x == y' clause (plan Surface 3, pinned) is redundant: checks.glob_hits(p, p) is always true (equal path, or a trailing-/ prefix of itself), so the plan's seen-red mutation deleting it goes red only on the test's string pin, never behaviourally; kept as pinned, harmless
## Acceptance review

- verdict: match
- reviewed-sha: 700963c55ab716f5091663d57cb4125ca4b53816
- date: 2026-08-30
- R1: `test_local_queue_loop` genuinely asserts step ordering (blocked-check
  < spec-check < `/af:plan` < `/af:build` < `/af:done` via index compares),
  the PR-open-at-first-content-commit pin, STOP-on-every-step presence,
  unmodified-skill-invocation (absence of restated implementer-spawn
  prose), `agents/auto-reviewer.md`'s frontmatter/verdict grammar, and the
  fail-closed default verbatim — each assertion would break if the
  corresponding text were removed or reordered, a real tripwire, not
  theater. Actual `commands/auto.md` and `agents/auto-reviewer.md` content
  matches the plan's Design section line for line (autonomous-commit-
  approval subsection, fail-closed rule, git-state-poll wording). Genuine
  firing evidence beyond the tripwire: LOG's 2026-08-30 "activation
  checkpoint PASSED" entry documents scenario (i) — a real disposable-repo
  `/af:plan → /af:build (auto-reviewer-approved) → /af:done` cycle ending
  in an open, unmerged PR — consistent with the committed router text.
  pytest: 4/4 pass.
- R2: blocked-check ordered before spec-check, confirmed in text and by
  independent `grep` (outside the test) across all three files
  (`commands/auto.md`, `agents/auto-reviewer.md`,
  `.github/workflows/auto.yml`) for `gh pr merge`/`--auto`/`--admin` —
  zero matches, literal absence verified directly, not just via the test's
  own assertion. Checkpoint scenario (ii) (blocked-skip, zero commits/gh
  calls) documented in LOG as real-fired. Human-merges guarantee stated
  consistently in router, doc, and LOG.
- R3: `.github/workflows/auto.yml`'s `permissions:` block is exactly
  `contents: write` + `pull-requests: write`, no `write-all`/`issues`/
  `actions`/`packages` — confirmed by direct read, not just the test.
  `claude-code-action@a874e9ecd7bb36efdad65429c6b35815f5a08f10 # v1.0.210`
  independently verified against the real upstream repo (`gh api
  repos/anthropics/claude-code-action/git/tags/v1.0.210` →
  `git/tags/<sha>` → object sha `a874e9ec...` — an exact match, not a
  fabricated pin). `claude_code_oauth_token`, `github_token`,
  `plugin_marketplaces`, `plugins`, `claude_args` all confirmed as real
  inputs by reading that exact commit's `action.yml` and
  `base-action/src/install-plugins.ts` (the `isLocalPath()` function
  explicitly accepts `"./"`, matching this repo's self-hosting usage, and
  the local marketplace's `.claude-plugin/marketplace.json` really
  resolves to `af@agentic-af`). `--allowedTools` allowlist present, no
  `--dangerously-skip-permissions`. These are exactly the build-time
  corrections LOG's 2026-08-29/2026-08-30 entries describe (OAuth-token
  auth, `github_token` to dodge the OIDC/`id-token: write` path,
  `plugin_marketplaces`/`plugins` for headless plugin loading) — verified
  present in the actual committed file, not just asserted in prose.
- R4: `--max-turns 80`, `--max-budget-usd 5`, `timeout-minutes: 30` all
  present with numeric values (the 40→80 raise is the committed value,
  matching LOG's stated empirical rationale — 71 turns observed on the
  checkpoint's own 2-work-unit fixture). `if: failure()` backstop step
  present, calls `gh pr list`/`gh pr comment`; the honest pre-branch gap
  ("nothing to attach a comment to") stated as documented text, not
  hidden. Checkpoint scenario (iv) (turn-capped run posting a real PR
  comment via the backstop) documented in LOG as real-fired, with an
  additional honest note about a benign double-comment edge case observed
  live (not a defect).
- docs: `docs/autonomy.md`'s claims (auth mechanism, plugin-loading
  prerequisite, `run_in_background: false` fix, max-turns rationale,
  never-merges guarantee, honest gaps) all checked line-by-line against
  the actual committed `commands/auto.md`/`.github/workflows/auto.yml` and
  match; no claim found that overstates what's proven vs. what the
  ACTIVATION CHECKPOINT alone establishes.
- existence ≠ activation: `af check --all --strict` green (15 features).
  All four mandatory checkpoint scenarios are documented in
  `product/decisions/LOG.md`'s 2026-08-30 entries as real-fired against a
  disposable GitHub repo (`tomgun/af-checkpoint-i-scratch`), each finding
  ported into and now present in this repo's own committed
  `.github/workflows/auto.yml` (verified above, not merely asserted): the
  OAuth-token switch, the `github_token` OIDC-avoidance fix, the
  `plugin_marketplaces`/`plugins` headless-loading fix, the
  foreground-subagent (`run_in_background: false`) fix, and the
  `--max-turns` 40→80 raise are all present in the file I read, matching
  what LOG says was fixed and confirmed live. The disposable repo itself
  is gone (per plan, deleted regardless of outcome) so its raw run logs
  aren't independently re-inspectable by this review, but every fix it is
  credited with is cross-checked here against the real upstream
  `claude-code-action` source (action.yml, install-plugins.ts) and found
  consistent, not fabricated — the strongest verification available
  without re-running the disposable-repo scenarios myself.
- notes: `blocked:` is `null` and `status: in-progress` at this SHA, per
  plan Commits step 6 (the shipped flip is a separate, subsequent commit
  in the normal `/af:done` flow — this review precedes it, as expected).
  `owns` frontmatter (5 files) matches the five files reviewed here
  exactly. No `manual: true` requirements on this feature; nothing to
  relay from a human per the spawn prompt.
