---
id: F-002
title: af check core + CI wall
status: shipped
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [af_lib/checks.py, af_lib/cli.py, bin/af, .github/workflows/ci.yml]
  tests: [tests/test_checks.py, tests/test_cli.py]
  docs: [docs/checks.md]
requirements:
  - id: R1
    must: "af check validates the frontmatter of every product/features/**/*.md against the spec-format schema and exits nonzero on any violation, printing the failing path and field"
    test: "python3 -m pytest tests/test_checks.py::test_schema_validation_all_files -q"
  - id: R2
    must: "Reference checks are scoped by status: a backlog feature referencing a not-yet-written test file stays green, while a shipped feature's requirement tests are executed and must pass on every CI run"
    test: "python3 -m pytest tests/test_checks.py::test_status_scoped_refs -q"
  - id: R3
    must: "A duplicate feature ID anywhere under product/features/ is a blocking failure, and any internal exception in af check exits nonzero (fail-closed, never fail-open)"
    test: "python3 -m pytest tests/test_checks.py::test_duplicate_id_and_fail_closed -q"
  - id: R4
    must: "Budget checks block when CLAUDE.md's line or byte count, custom LOC counted by af's built-in counter over bin/ af_lib/ .githooks/ hooks/ (tests excluded; non-blank non-comment lines), or the hooks / skills / commands / features counts exceed the MAX_* constants of af_lib/checks.py — the one home of every budget value, restated by CLAUDE.md's Budgets line under R9's pin and raised only as R8 gates"
    test: "python3 -m pytest tests/test_checks.py::test_budget_checks -q"
  - id: R5
    must: "af check supports --fast, --changed, and --all modes, and .github/workflows/ci.yml runs af check --all --strict with fetch-depth: 0 as the required status check"
    test: "python3 -m pytest tests/test_cli.py::test_modes_and_ci_workflow -q"
  - id: R6
    must: "The CI wall runs on every PR to main and every push to main, with activation evidence recorded in the acceptance review (a real green run and a lying-spec run gone red). Merge-blocking branch protection is deferred by decision — re-entry: repo goes public or plan upgrades"
    manual: true
  - id: R7
    must: "af check --fast runs a dead_refs check, unscoped like budgets, over every tracked file outside product/ and tests/ (a file that does not decode as UTF-8 is a finding): each /af:<name> token (name = the maximal [a-z0-9-] run after /af:) must name an existing commands/<name>.md, and each af <word> reference — af at line start or after a backtick, quote or slash, then one space and a [a-z][a-z-]* word, plus the next such word when the first names a subcommand that has subparsers — must be registered in af_lib/cli.py's parser tree, read from the built parser, never a hand list; a finding names path, line and token; the only exemption is F-005's managed-span marker pair (<!-- af:framework --> and <!-- /af:framework -->) by exact literal — a prose collision is reworded, never allow-listed; like budgets the check stands down in adopter mode (a schema-valid product/baseline.json), both halves: the /af:<name> half cannot resolve where the plugin's commands/ is not beside the vendored checker, and the af <word> half would scan an adopter's whole tree for prose the framework cannot reword — a false positive the no-allow-list rule leaves no route to fix"
    test: "python3 -m pytest tests/test_checks.py::test_dead_refs -q"
  - id: R8
    must: "af check --gate BASE...HEAD reports a budget_raise finding when the range changes the value of any MAX_* constant line in af_lib/checks.py (changed, added or removed) or touches .github/workflows/ci.yml (edited, renamed or deleted) while product/decisions/LOG.md does not grow by non-whitespace in the same range (the gate's existing _log_grew); growth of a feature's Notes alone does not satisfy it — budgets and the wall are repo-level decisions; the finding names the constant or the file; in adopter mode (the gate's existing boolean: a valid baseline that existed at the base, or a genuine adoption) the MAX_* leg stands down with budgets while the ci.yml leg still runs — the wall is every repo's wall; CLAUDE.md's Budgets line states the same rule in one clause"
    test: "python3 -m pytest tests/test_gate.py::test_budget_raise_co_change -q"
  - id: R9
    must: "No agent-read doc carries a hand-maintained surface count: docs/plugin.md's bundle table lists names only (no '9, at budget (≤12)' literals) and a test pins each row's name set to the repo — commands/*.md basenames, skills/*/SKILL.md directories, agents/*.md basenames, hooks.json's entry count — while a second test pins every number of CLAUDE.md's Budgets line to the MAX_* constant it restates; either pin going red names the row or number that drifted"
    test: "python3 -m pytest tests/test_plugin.py::test_bundle_roster_derived tests/test_checks.py::test_claude_budgets_line_pinned -q"
---
## Why

The deterministic checker is the framework's primary wall: out-of-session, un-bypassable,
fail-closed. CI is the source of enforcement truth — local hooks and Claude hooks only mirror it.
Phase 1's proof is that CI goes red when F-001's own spec lies.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 1) / old-repo capability F-009 + DEV-002 + cap 12
  (Quality Gates); shipped-requirement protection (cap 8) folds into this checker + F-003.
- 2026-08-23 [decision] R4 reworded cloc → built-in counter (a gate must not depend on an
  optional external tool) and count budgets folded in; R6 (manual) added for wall-activation
  evidence. Plan review findings C1/C2/A1/A4.
- 2026-08-23 [decision] Shipped flip deferred, status set in-progress with blocked: —
  branch protection is unavailable on the private free-plan repo (per-plan escalation,
  finding C2). Phase-1 red-CI proof ran and passed (see Acceptance review R6).
- 2026-08-23 [decision] Human resolution of blocked:: unprotected main accepted while the
  repo is private (Tomas). R6 amended accordingly — wall-on-every-PR/push + activation
  evidence is the requirement; merge-blocking protection has a named re-entry path
  (repo public or plan upgrade). Status flipped to shipped; humans accept by merging.
- 2026-08-30 [Discovered] /af:retro's first real run (2026-08-30) found R4's must: text listed only bin/ af_lib/ .githooks/ for the LOC-counted dirs, but F-006 added hooks/ to LOC_DIRS (af_lib/checks.py) and docs/checks.md already documented it — the must: text was never updated to match. Corrected here; code/tests/docs were already right.
- 2026-09-13 [Discovered] Fix from the first security scan (F-019 R5 checkpoint, 2026-09-13): check_tests runs each test: as an argument vector -- punctuation-aware shlex, no shell, operators (; | && || & redirects parentheses backticks) refused as a tests finding before anything runs, unrunnable commands a finding -- and ci.yml declares permissions: contents: read. Re-assessment recorded in LOG.md: the scan's RCE premise is moot since CI runs pytest on PR content by design; the argv change is argument-array-rule compliance and the read-only token is the real blast-radius control. Plan carries a dated Design amendment; R2's and R5's test nodes pin the new behavior.
- 2026-09-26 [Discovered] Coordinated F-023 edit (2026-09-25, commit ea7efe8): af_lib/checks.py gained check_lenses, placed after check_refs and status-scoped like it — every `lenses:` entry of an in-progress/shipped feature must resolve to docs/lenses/<slug>.md by exact basename equality (a slug carrying a separator or `..` is the same finding); backlog/retired exempt because /af:plan mints a missing lens doc JIT; a non-list value stays check_schema's finding, never silently skipped. run_checks adds it to the --fast set directly after refs, --changed-scoped. docs/checks.md gained the `lenses` row and names it in the --fast mode list; tests/test_checks.py pins the pipeline surfacing a `lenses` finding (break seen: the run_checks line absent). Custom LOC +19, 2854 to 2873 of 3000 — the 4-line docstring counts under count_loc, so the plan's ≈16 undercounted. Resolution was deliberately NOT folded into check_refs: a lens doc is not an owns glob and must not look owned by every feature naming it. Rationale: LOG 2026-09-26 (F-023 entry).
- 2026-10-18 [Discovered] Coordinated F-006 edit (2026-10-18): af_lib/checks.py MAX_LOC 3400 → 3600 provisional for the F-006 mini-dashboard evolution (plan §10, LOG 2026-10-18), to be tightened to the measured build total at its /af:done; no check logic changed.
- 2026-10-19 [Discovered] Spec evolution for the adopter-ready milestone item (5) (LOG 2026-10-10, 2026-10-19; the 2026-09-23 Ideas line from the ECC review, promotion of ANTIPATTERNS 14). Token survey at 222e1cd over every tracked file outside product/ and tests/: every /af:<name> token resolves to one of the nine commands/*.md except /af:framework (x6, F-005's managed-span marker pair) and /af:auto-driven (x1, docs/plugin.md's mode table, prose meaning '/af:auto-driven'); 'af <word>' spellings beyond the six registered subcommands are prose collisions ('af block' x14, 'bin/af exited' x2, 'af checker' x2, five singletons) — R7's grammar counts only the line-start, backtick, quote and path-preceded forms, and a remaining collision is reworded, never allow-listed
- 2026-10-19 [Discovered] R4's must: text was stale again: it said custom LOC 3000 and features 20 while af_lib/checks.py carries MAX_LOC 3610 and MAX_FEATURES 25 (raised 2026-09-26, 2026-10-18 and 2026-10-19, each with a LOG entry); tests/test_checks.py::test_budget_checks reads the constants, so only the prose lied. CLAUDE.md's Budgets line restates every number by hand and no test pins it — the same hand-maintained-count class as docs/plugin.md's '9 / 5' (R9)
- 2026-10-19 [Discovered] docs/checks.md's lenses row still says '/af:plan copies the plugin's starter and fills its specifics' — stale since F-005 Commit 2 (2026-10-11) deleted the copy clause (Ideas feedback line for F-002): af init seeds every starter and a missing one is restored by rerunning the plugin's af init. Docs-truth fix rides this evolution's build
- 2026-10-19 [Discovered] The budget-raise rule has three spellings: LOG 2026-08-23 'ci.yml edit + an entry here', CLAUDE.md 'MAX_* constant in af_lib/checks.py + LOG entry', and ADR-001's 2026-10-03 amendment calling ci.yml a dead reference for the hook budget. af_lib/gate.py (F-003) already derives decisions evidence as LOG-or-Notes growth (_log_grew) and lists ci.yml in FRAMEWORK_FOOTPRINT, so R8 is one more finding over the diff the gate already computes — co-changed with F-003
- 2026-10-19 [Discovered] Custom LOC stands at 3608 of 3610 at 222e1cd; R7 (~40) and R8 (~15) need a governed MAX_LOC raise proposed by the plan with the tracked deletion list (Ideas 2026-10-19: F-004 R6's --verbose block, the pretool guard's category (e)) — that raise commit is R8's first live firing, on its own PR
- 2026-10-19 [Discovered] follow-up for F-006 (wiring-probe recurrence, 2026-10-19): af status read 'hooks: wired' in the main checkout, 'hooks: not wired' in the worktree EnterWorktree had just created on the same shared .git/config, and 'wired' again after the one allowed install command run from the worktree — EnterWorktree is the likely rewriter the Ideas line asks to name; observed once, not reproduced
- 2026-10-19 [decision] Evolution for the adopter-ready milestone item (5) (LOG 2026-10-10; the 2026-09-23 Ideas line of the ECC review, promotion of ANTIPATTERNS 14): R7 dead-reference check, R8 budget-raise co-change gate, R9 derived counts, and R4 reworded to name the MAX_* constants instead of restating values that drift. Session decisions the Ideas line left open, each for the human to confirm or amend at the PR: scope = every tracked file outside product/ and tests/ rather than the line's six paths (history and red fixtures excluded by design; rendered strings in af_lib/ and hooks/ included); the token grammar as R7 states, prose collisions reworded, one literal exemption (F-005's span markers); R8 counts LOG growth only and keeps ci.yml in scope per the Ideas line although ADR-001 calls ci.yml a dead reference for the hook budget — a change to the wall is a repo-level decision; R9 extends the line's docs/plugin.md counts to CLAUDE.md's Budgets numbers (same class). Co-changed owners, each with a dated line in the build PR: F-003 (af_lib/gate.py, tests/test_gate.py), F-007 (docs/plugin.md, tests/test_plugin.py), plus one-line prose rewrites where R7's grammar collides (F-005, F-006, F-021, F-023 docs). Status stays shipped; /af:done re-verifies without a flip (F-006 precedent 2026-10-18). Not folded: the F-011 follow-up on af check running CI's full suite keeps its own Ideas line. Next: /af:plan F-002.
- 2026-10-19 [Discovered] Plan-time amendments (plan round 1, 2026-10-19), proposed by the planner for the human's approval at the PR (F-006 precedent: a planner's spec edit is never itself a human decision): R7 stands down in adopter mode like budgets, both halves with their reasons (the /af:<name> half cannot resolve without the plugin's commands/ beside the vendored checker; the af <word> half would scan an adopter's tree for prose the framework cannot reword and R7 forbids an allow-list); R8 counts a MAX_* value changed, added or removed and a ci.yml edited, renamed or deleted (a removed budget is a decision; a renamed-away ci.yml is R6's named neutering), and its MAX_* leg stands down in adopter mode while the ci.yml leg runs everywhere — the wall is every repo's wall
- 2026-10-19 [Discovered] R7 build (Commit 3, 2026-10-19): no test pins status.derive's verbs=cli.subcommands() pass-through — dropping it from both run_checks calls leaves the whole suite green (228 passed) while the real tree's af status would then list every af <word> token as a dead_refs finding; the plan's Tests section names no node for it and tests/test_status.py is F-004's — follow-up for F-004: a status test asserting a tracked registered af <word> token yields no dead_refs finding in derive().findings
- 2026-10-19 [Discovered] lens testing at the Commit 3 per-unit pass (approve, 2026-10-19), two observations routed to Commit 5 (same file, tests/test_checks.py): (1) nothing pins that dead_refs is skipped in the discovery phase — a discovery-phase fixture with a staged /af:nope must yield no dead_refs finding; (2) the commands set derived from root.glob('commands/*.md') is never exercised — a staged non-exempt file carrying /af:plan beside the staged commands/plan.md must not be flagged
- 2026-10-19 [Discovered] lens security at the Commit 3 per-unit pass (approve, 2026-10-19), two observations for the human at the PR, both fail-closed today: (1) check_dead_refs's path test rejects only bytes below 0x20 and 0x7f while status._CTRL also strips C1 controls and bidi overrides — a tracked name carrying U+202E prints unescaped on the af check terminal/CI line (the SessionStart route is covered by status._line); suggested: one shared character class; (2) a tracked name that is not UTF-8 reaches cli's print as a lone surrogate and ends as 'af: internal error: utf-8 codec…' exit 1 naming neither check nor path; suggested: treat a surrogate-carrying name like a control-character name (own finding via repr, file unread)
- 2026-10-19 [Discovered] R8 build (Commit 4, 2026-10-19): the plan's §2 and lens self-report said gate.py already imports init.CI_PATH for its footprint line; reality was a second ci.yml literal inside FRAMEWORK_FOOTPRINT — the build imports CI_PATH and the footprint names it, so the wall's path has one home (init.py) for both the footprint and the budget_raise leg
- 2026-10-19 [Discovered] lens security at the Commit 4 per-unit pass (approve both passes, 2026-10-19): the plan's _MAX_RE backtracked quadratically (measured 4.8 s on a MAX_ line with 20 000 spaces — any PR author could add one to checks.py and every gate run would pay it) — fixed in the unit with a linear regex, values stripped by the caller, a 20 000-space case pinned; and the self-adopt case added (a range introducing a valid baseline.json does not stand the MAX_* leg down). Remaining observation for the human, same class as the Commit 3 line: budget_changes echoes the head's raw MAX_* value text into the budget_raise message unbounded and unstripped (terminal and CI log only; gate findings never reach the SessionStart hook)
- 2026-10-19 [Discovered] R9 build (Commit 5, 2026-10-19): plan §3 has _hook_commands() return (event, basename) pairs, but test_dogfood_single_hook_registration also asserts ${CLAUDE_PLUGIN_ROOT} in each full command — the helper returns (event, command) and the roster takes the basename, so F-007 R6's root assertion survives the lift; and the Budgets pin asserts MAX_CLAUDE_BYTES % 1024 == 0 rather than the plan's == 6 * 1024, which would restate the value the pair (≤NKB) already pins

## Acceptance review

- verdict: match
- reviewed-sha: f2a60d4 (history rewritten 2026-08-23 to scrub attribution trailers;
  tree byte-identical to the originally reviewed 9d890e2)
- date: 2026-08-23
- R1: test node passed; genuine — real-repo clean, bogus status → finding naming path +
  `status` field, ParseError and zero-features-vacuous-pass are findings, run_checks wiring
  asserted; finding→exit-1 mapping asserted in test_cli.
- R2: test node passed; genuine — backlog/retired stay green with dead refs AND failing
  test commands; shipped/in-progress tests execute (fail → finding with req id + command);
  manual skipped; empty-owns finding; trailing-`/` subtree vs bare-dir; `--fast` never
  executes tests; timeout = failure. The "every CI run" half is closed by ci.yml running
  `--all` (asserted under R5).
- R3: test node passed; genuine — duplicate ID across a subdirectory reaches run_checks;
  fail-closed truly tested (run_checks monkeypatched to raise → cli.main returns 1,
  error on stderr, never 0).
- R4: test node passed; genuine and boundary-exact — 61 lines, 6144 vs 6145 bytes,
  3000 vs 3001 LOC, counter semantics, hooks 3>2 + unparseable JSON, skills 9>8,
  commands 13>12, features 21>20; green mini-repo clean.
- R5: test node passed; genuine — four flag combos green; red fixture: `--fast` 0 /
  `--all` 1; `--changed` scopes in and out while unscoped `--all` still fails; ci.yml
  asserted to contain `af check --all --strict`, `fetch-depth: 0`, job `wall`;
  `./bin/af check --all --strict` at repo root: ok (14 features), exit 0.
- R6: verified (manual, amended 2026-08-23) — the wall demonstrably runs on PRs and
  main pushes (PR #2 green: actions/runs/32637753629; lying-spec PR #3 red with
  duplicate_id + ghost-file refs + dead pytest node, `af check: 3 finding(s)`:
  actions/runs/32637820105, closed unmerged; post-merge main push green:
  actions/runs/32641976646). Branch protection returned 403 on the private free plan;
  the human resolved blocked: by accepting an unprotected main (decision in Notes),
  and R6 was amended to match — the human decision IS the manual verification.
- docs: docs/checks.md truthful — scoping, modes, `--changed` set, exact budget
  definitions, exit semantics, honest-limit all match the implementation; only
  unverified claim is the cosmetic "<2s" for `--fast`.
- notes: verdict `match` covers R1–R5 content truth; R6 (manual) verified per its
  amended text after the human resolved blocked:. Reviewed the working tree at the
  implementation head (f2a60d4, identical tree to 9d890e2) with the review/flip commits
  on top per the C13 convention. R5's test proves workflow content; the "required"
  designation is deferred with R6's protection half (named re-entry path).
