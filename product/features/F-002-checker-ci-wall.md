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
- reviewed-sha: 60d4dd4
- date: 2026-10-20
- scope: evolution re-verification R1–R9 at the R7–R9 head (status stays `shipped`, the
  F-006 precedent). Working tree clean, HEAD = 60d4dd4; full suite 231 passed;
  `./bin/af check --all --strict` ok (25 features); `./bin/af check --gate
  origin/main...HEAD --strict` ok — the 60d4dd4 `MAX_LOC` tighten is R8's first live
  firing over a real change, satisfied by its own LOG line (2026-10-20). Mutation probes
  ran on a scratch clone of this head (never the worktree); every probe below was red
  with the node green unmutated beside it. Effective lenses (`af spec lenses F-002`):
  code-quality, security, simplicity, testing — all four docs present and loaded;
  `platforms:` unset, no domain doc applies. No attribution trailers in the ten commits.
- R1: test_schema_validation_all_files genuinely asserts the must — probe: check_schema
  dropping the validate loop → red (path + `status` field, ParseError, vacuous-zero all
  asserted); behavior and docs match; untested essentials: none
- R2: test_status_scoped_refs genuine — probes: check_refs losing the ACTIVE scoping →
  red; check_tests skipping every feature → red; the "every CI run" half is ci.yml's
  `--all` (R5); untested essentials: none
- R3: test_duplicate_id_and_fail_closed genuine — probes: check_duplicate_id returning []
  → red; cli.main's handler returning 0 (fail-open) → red; untested essentials: none
- R4: test_budget_checks genuine and boundary-exact against the constants (not values) —
  probes: `loc > MAX_LOC + 1` → red; `MAX_CLAUDE_BYTES + 1` → red; hooks/ dropped from
  LOC_DIRS → red. Live: total_loc = 3707 ≤ MAX_LOC 3710 at this head, the one home;
  CLAUDE.md restates it under R9's pin and the raise path is R8-gated (both verified
  below). Untested essentials: a `MAX_*` rebinding in a shape R8's line regex does not
  read (`MAX_LOC: int = …`, indented reassignment) — named accepted threat, pinned as a
  string case in R8's node, the merging human reads the diff
- R5: test_modes_and_ci_workflow genuine — probes: `fetch-depth: 0` removed → red; `--fast`
  help without `dead refs` → red; `--strict` dropped from both ci.yml steps → red. Named
  weakness (not a mismatch — the must as written is still asserted): dropping `--strict`
  from the PR step ALONE stays green, because the push step's line still satisfies the
  `af check --all --strict` substring; the node pins the PR step by its `--gate "origin/…"`
  fragment, not by its `--strict`. Untested essentials: PR-step `--strict` specifically;
  the push step's `HEAD^` fallback is pinned as text only
- R6 (manual): human confirmed — "Confirmed — holds as stated" (2026-10-20): the 2026-08-23
  evidence stands (PR #2 green run actions/runs/32637753629; lying-spec PR #3 red with
  duplicate_id + ghost-file refs + dead pytest node, `af check: 3 finding(s)`, run
  actions/runs/32637820105, closed unmerged; post-merge main push green run
  actions/runs/32641976646); every merged PR since has run the wall; merge-blocking
  branch protection remains deferred by decision (private free-plan repo; named
  re-entry: repo public or plan upgrade). This branch is not yet pushed, so it has no CI
  run of its own yet — R7–R9 add no session-loaded surface; their CI activation is the
  `--all --strict --gate` steps R5's node pins, exercised by this PR's run once pushed
- R7: test_dead_refs genuinely asserts the must — ten probes, all red: span exemption
  dropped; product//tests/ exemption dropped; symlink followed; second-word test
  inverted; decode error swallowed; control-character name read and echoed; adopter
  stand-down dropped; run_checks wiring dropped; tracked() returning [] on a git error
  (fail-open); cli.subcommands replaced by a stale hand list. Live (existence ≠
  activation): on the scratch clone `/af:nope`, `` `af retro` `` and `` `af spec nope` ``
  staged in README.md turn `./bin/af check --fast` red, exit 1, with exactly the three
  pinned texts (`line 42: /af:nope names no commands/nope.md`, `` `af retro` is not a
  registered subcommand``, `` `af spec nope` is not a registered `af spec` subcommand``),
  and `./bin/af status` surfaces the same three under `checks: 3 finding(s)` (the
  verbs pass-through is wired); the real tree is clean; .githooks/pre-commit and
  pre-push run `af check --fast --changed`, so the check runs at every commit and push.
  Code quality (docs/CODE_QUALITY.md): Functional core, imperative shell holds —
  scan_file is pure over bytes, tracked() the one git read, check_dead_refs a ~12-line
  shell; One source of truth: `SPAN_CLOSE` is a second home for F-005's marker literal
  (init.py's FRAMEWORK_SPAN regex) — named in the plan's self-report, deferred to the
  F-005 evolution Ideas line; Fail fast and loud: `verbs=None → {}` is a default, but a
  loud one (every `af <word>` token becomes a finding, never a silent pass) — noted, not a
  violation; `cli.subcommands` reads argparse's private `_actions` — named tactical
  tradeoff over the hand list R7 forbids. Security (docs/SECURITY_PRINCIPLES.md,
  Trust-boundary validation): symlinks never followed, argument-array git call, strict
  decode, C0/DEL names repr'd — but the class stops there: probe on a fresh repo showed a
  tracked name carrying U+202E prints the bidi override raw on the `af check` terminal
  line, and a non-UTF-8 name printed with a replacement character under this sandbox's
  stdout handler (exit 1 both; under a strict stdout the latter is the `af: internal
  error: utf-8 codec…` exit the 2026-10-19 Notes line describes) — fail-closed either way,
  observations for the human as Notes already record. Untested essentials:
  status.derive's `verbs=cli.subcommands()` pass-through has no test (Notes 2026-10-19,
  F-004 follow-up — dropping it keeps the suite green while the real tree's `af status`
  would list every registered `af <word>` as dead); the SessionStart route's rendering of
  a dead_refs line is F-006's `status._line`, not probed here
- R8: tests/test_gate.py::test_budget_raise_co_change genuinely asserts the must — five
  probes, all red: `decisions` (Notes growth) substituted for `log_grew`; adopter guard
  applied to the wall leg; renames dropped from wall_touched; a removed constant
  ignored; the comment stop removed from `_MAX_RE`. Live on the scratch clone: a commit
  raising `MAX_LOC` 3710 → 3800 without a LOG line → `./bin/af check --gate HEAD~1...HEAD`
  exit 1 with `budget_raise: af_lib/checks.py: MAX_LOC changed (3710 -> 3800) without a
  product/decisions/LOG.md addition in the same range`; the same range plus one LOG
  line → zero `budget_raise` lines; a ci.yml comment touch without LOG →
  `budget_raise: .github/workflows/ci.yml: the CI wall changed without a
  product/decisions/LOG.md addition in the same range`. Code quality: Functional core
  holds (budget_changes and _budget_raise pure over texts and booleans; run_gate does
  the two `git show` reads); One source of truth: the wall's path is `init.CI_PATH` for
  both the footprint and the leg (the build removed a second literal, Notes 2026-10-19).
  Security: `_MAX_RE` is linear (20 000-space case pinned); the head's raw `MAX_*` value
  text is echoed unbounded into the finding (terminal/CI log only — Notes 2026-10-19).
  CLAUDE.md's heading states the rule in one clause with both triggers (tripwire in R9's
  node). Untested essentials: a `MAX_*` rebinding outside the line regex's shape (named
  accepted threat, string-pinned); checks.py absent at base in a non-adoption range is
  covered only by the string case `budget_changes("", …)`, not a repo case
- R9: test_bundle_roster_derived and test_claude_budgets_line_pinned genuinely assert the
  must — seven probes, all red: `/af:groom` dropped from the roster; a `5, at budget
  (≤8)` literal reintroduced; a hook event swapped; CLAUDE.md `≤3710` → `≤3610`;
  `hooks = 2` → `= 3`; the heading losing `ci.yml`; `MAX_SKILLS` raised in checks.py
  with CLAUDE.md unchanged. docs/plugin.md's four rows match the repo census today
  (9 commands, 5 agents, 5 skills, 2 hook entries) and carry no count literal; every
  number on CLAUDE.md's Budgets body is one of the seven constants (multiset-exact).
  Untested essentials: none
- docs: docs/checks.md claims match behavior as implemented — the dead_refs row (five
  finding texts, index source, symlink and control-character rules, non-repo exit 1, the
  one literal exemption, adopter and discovery stand-down), the `--fast` and `--gate`
  rows, the budgets lead sentence, the `Limit` column naming constants, the custom LOC
  history (3707 measured by `af_lib.checks.total_loc`; LOG 2026-10-19 and 2026-10-20
  lines present), the lenses row's rewritten clause (init.py seeds every starter:
  `_lens_starters`, self-verify names them), the honest limit; `<2s` for `--fast`
  measured 0.27 s. docs/gates.md's `budget_raise` row and docs/plugin.md's roster (F-003
  and F-007 co-changes) match the code and the repo
- plan: `## Review` round 1 — critic `shippable-once-fixed`, advocate `qualified yes`,
  code-quality/security/simplicity/testing `shippable-once-fixed`, 0 blockers, ends
  `outcome: converged (round 1)`. Accepted dispositions spot-checked present in their
  named sections and in the build (C2 merge-base + moved-base case, C3 both halves, C5
  ci.yml steps quoted, C6/C7 heading tripwire and seven pairs, C9 Kind column, C10
  GIT_CEILING_DIRECTORIES, A2 adopter MAX_* leg only, A5 Limit column, code-quality-1..5,
  security-1/-6, testing-2/-3/-4/-6). One letter-vs-spirit note: C11 accepted "the
  custom LOC history prose carries date and reason, no number" — held at Commits 1–5
  (2f2d25e, e5d05ec rows are number-free for this raise), but the /af:done tighten commit
  60d4dd4 wrote the final numbers (3720 / 3710 / 3707) into docs/checks.md's row as
  history, the row's pre-existing style; nothing provisional is left to go stale (the
  disposition's reason), the "no number" letter is not held
- notes: unwatched — not applicable (owns.tests non-empty). Verdict `match` covers R1–R5
  and R7–R9 by test, probe and reading; R6 by the human's relayed outcome. Named items
  for the human at the PR, none breaking a must: R5's PR-step `--strict` not individually
  pinned; R7's control-character class (C0/DEL only; C1 and bidi overrides print raw on
  the terminal line) and the non-UTF-8 name path (fail-closed, text varies with the
  stdout handler); R7's status.derive verbs pass-through untested (F-004 follow-up); R8's
  unbounded value echo; the SPAN_CLOSE second home (F-005 Ideas line); C11's letter in
  docs/checks.md's history prose; no CI run of this branch yet (unpushed)
