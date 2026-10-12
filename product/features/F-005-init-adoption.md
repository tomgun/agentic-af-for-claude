---
id: F-005
title: Init & adoption
status: in-progress
parent: null
blocked: null
personas: [adopter, maintainer]
owns:
  code: [af_lib/init.py, .githooks/]
  tests: [tests/test_init.py]
  docs: [docs/adoption.md]
requirements:
  - id: R1
    must: "af init scaffolds product/ (including a starter feature file), installs .githooks and sets core.hooksPath, drops .github/workflows/ci.yml, and appends at most 5 marker-guarded lines to the project's CLAUDE.md"
    test: "python3 -m pytest tests/test_init.py::test_scaffold_and_wiring -q"
  - id: R2
    must: "af init records the adoption commit as a baseline in product/baseline.json, and ownership checks apply only to files added or modified after the baseline (pre-existing unowned files are grandfathered)"
    test: "python3 -m pytest tests/test_init.py::test_baseline_grandfathering -q"
  - id: R3
    must: "af init vendors the pinned checker into the adopting repo so hooks and CI run it with no network or package manager"
    test: "python3 -m pytest tests/test_init.py::test_vendored_checker -q"
  - id: R4
    must: "af init self-verifies activation — probes that the git hooks actually fire, the CI workflow file exists and every managed and seeded doc is present — and fails loudly naming each missing piece on a partial install (existence is not activation)"
    test: "python3 -m pytest tests/test_init.py::test_self_verified_activation -q"
  - id: R5
    must: "af init --upgrade regenerates ci.yml, .githooks, and the vendored checker to *.new files and prints a diff instruction; it never overwrites existing files"
    test: "python3 -m pytest tests/test_init.py::test_upgrade_to_new_files -q"
  - id: R6
    must: "af init vendors docs/CODE_QUALITY.md, docs/SECURITY_PRINCIPLES.md, docs/ARCHITECTURE_PRINCIPLES.md and docs/spec-format.md as managed files — the generic body copied, skipped when identical, staged as .new by --upgrade when it differs, and no framework-only governance (F-NNN evolution clauses, framework test or budget references) in any copy — and the adopter-mode gate exempts them from reverse ownership like the rest of the installed footprint"
    test: "python3 -m pytest tests/test_init.py::test_managed_docs -q"
  - id: R7
    must: "af init seeds project-owned starters, skipped when present and never staged by --upgrade: docs/ANTIPATTERNS.md carrying only the framework's review-loop rules 8–10, and every lens starter the framework carries under docs/lenses/ with each ## Project specifics value reset to <fill at the first /af:plan>; no file it writes is byte-equal to the framework's docs/ANTIPATTERNS.md or carries the framework's filled specifics"
    test: "python3 -m pytest tests/test_init.py::test_seeded_docs -q"
  - id: R8
    must: "the formal CLAUDE.md block routes by intent within its 5 lines — in-progress feature → continue its build, queued → /af:build F-NNN, new capability → /af:spec first, fix to a shipped feature's owns → evolve + build, never a bare edit — and when the marker block on disk differs --upgrade stages CLAUDE.md.new with only that block replaced, plus the diff instruction, never writing CLAUDE.md itself"
    test: "python3 -m pytest tests/test_init.py::test_claude_block_routes_by_intent -q"
  - id: R9
    must: "an activation checkpoint in a fresh repo from a GitHub-source plugin install runs /af:init, /af:spec, /af:plan, /af:build and /af:done with no agent input read from the plugin install path or found missing"
    manual: true
---
## Why

Adoption — greenfield and brownfield — must be one command that leaves the walls actually
standing, not merely present. The baseline makes brownfield adoption honest (only post-adoption
code needs an owner), vendoring makes enforcement work offline and pinned, and self-verified
activation kills the old repo's wiring-theater failure mode.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-001 (Project
  Initialization) + T-0088 init-verifies-wiring lesson; upgrade path carries UPGRADING.md intent.
- 2026-08-23 plan amendments (review panel C1–C8 / A1–A7, one round; full record in
  product/plans/F-005-plan.md): (1) R1's `.claude/settings.json` plugin reference deferred to
  F-007 as a tracked requirement there — the plugin doesn't exist yet, and naming a dead
  mechanism is forbidden; R1 reworded to the real deliverables. (2) owns.code gains
  `.githooks/` — committed hook scripts are budget-counted code needing an owner.
  (3) ADOPTER MODE = `product/baseline.json` present: the gate exempts the installed framework
  footprint (bin/af, af_lib/, .githooks/, .github/workflows/ci.yml, CLAUDE.md) from reverse
  ownership, and check_budgets is skipped — the framework repo (no baseline) keeps full
  strictness on both. Also pinned: the CLAUDE.md marker `<!-- af -->` rides inline in appended
  line 1 (append == 5 lines, C6); the baseline condition is state-based — baseline absent AND
  no feature files beyond the scaffolded starter AND HEAD exists (C8/A2); self-verify executes
  the pre-commit hook and passes only on exit 0 or a recognized `af check: N finding(s)`
  summary — internal errors are wiring failures (C4); R5's "never overwrites" means the
  originals — `.new` files are staging artifacts a later --upgrade may overwrite (C7).
- 2026-08-23 [decision] Diff-critic round (D1–D5): adopter mode made NOT self-grantable —
  the footprint exemption needs the baseline at the gated base or a genuine adoption range
  (zero features at base); introducing baseline.json into an af-managed repo is a blocking
  finding; check_budgets requires a schema-valid baseline (garbage never disables budgets);
  early not-a-git-repo guard before any writes; status flipped to in-progress in the
  implementation commit (the gate demanded it).
- 2026-09-13 [Discovered] Adopter CI template gains permissions: contents: read (first security scan, F-019 R5 checkpoint 2026-09-13, Medium: the template declared no permissions block while the framework's own workflows do, so adopters' PR branches ran with the inherited default token). Same change as the framework's ci.yml in fix(F-002); af init --upgrade stages the new template as ci.yml.new for existing adopters by the designed path. R1's test node pins the block.
- 2026-10-11 [Discovered] Adopters lack every doc the agents read by repo path: af init vendors none of docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, docs/CODE_QUALITY.md, docs/SECURITY_PRINCIPLES.md, docs/lenses/ or docs/spec-format.md — the lens starters and the catalog are read via ${CLAUDE_PLUGIN_ROOT}, verified for directory-source installs only; docs/domain/ is NOT affected: platform docs are JIT-researched into the adopter repo and never read from the plugin (LOG 2026-10-10 milestone item 2; ADR-001 decisions 6–7).
- 2026-10-11 [Discovered] Framework development and adopter usage are distinct (human, 2026-10-11): this repo's docs/ANTIPATTERNS.md is the framework's own failure record (rules 1–7 and 11–14 govern building enforcement) and never ships; an adopter gets its own docs/ANTIPATTERNS.md seeded with the review-loop rules 8–10, project-owned from then on.
- 2026-10-11 [Discovered] Five of the 14 docs/lenses/*.md carry a ## Project specifics section and one (security.md) is filled with this repo's assets, trust boundaries and threat actors; vendored lens starters are reset to <fill at the first /af:plan> in code at copy time (a committed reset copy would be a hand-maintained mirror), and once filled they are project-owned, so --upgrade staging them would be noise for every filled lens.
- 2026-10-11 [Discovered] gate.py FRAMEWORK_FOOTPRINT exempts only bin/af, af_lib/, .githooks/, .github/workflows/ci.yml and CLAUDE.md in adopter mode; managed docs need the same exemption or they read as unowned (F-003 owns gate.py; ownership is coverage, not exclusivity).
- 2026-10-11 [Discovered] af init --upgrade never touches CLAUDE.md, so an existing adopter never receives a rewritten block.
- 2026-10-11 [decision] Evolution for the adopter-ready milestone (LOG 2026-10-10 item 2; ADR-001
  decisions 6–7), interviewed with the human: framework development and adopter usage stay
  distinct, in three doc classes — MANAGED (generic body, framework-maintained, .new on
  --upgrade: CODE_QUALITY, SECURITY_PRINCIPLES, ARCHITECTURE_PRINCIPLES, spec-format), SEEDED
  once then project-owned (an adopter ANTIPATTERNS with rules 8–10, lens starters with
  specifics reset), NOT SHIPPED (the framework's own ANTIPATTERNS as written, the governance
  preambles, docs/domain/ — platform docs stay JIT in the adopter). R4 amended to probe the
  docs; R6–R9 added. The discovery block already carries the light-loop line (F-020), so R8
  rewrites the formal block only. Fable re-review the same day corrected two findings (lens
  specifics count; docs/domain/ was never plugin-read) and chose CLAUDE.md.new over printing
  the block, keeping one staging convention. Left to /af:plan: lens choice; owns.code gaining
  af_lib/gate.py (footprint) and the route-text co-change in skills/planning (F-009/F-022) and
  skills/spec-writing (F-008) that R9 needs; where the adopter starter sources live; the LOC
  budget (3115/3300 before this work).
- 2026-10-11 [Discovered] The three principle docs open with framework governance — CODE_QUALITY 'an eleventh concept is a deliberate F-017 spec evolution', SECURITY_PRINCIPLES 'F-019', ARCHITECTURE_PRINCIPLES 'F-016 … asserted by its test … the panel's always-on input budget is five (F-018, F-023)' — so a byte copy ships dead F-NNN references into an adopter whose F-016 is its own feature (ANTIPATTERNS 14); only the generic body is managed.
- 2026-10-11 [Discovered] R9 cannot hold on init.py alone: skills/planning/SKILL.md (lens starter copy, catalog) and skills/spec-writing/SKILL.md (catalog) still point at ${CLAUDE_PLUGIN_ROOT}; those are F-009/F-022 and F-008 owns, so the build is a co-change across owners, not a vendoring change.
- 2026-10-11 [Discovered] Plan converged 2026-10-11 (product/plans/F-005-plan.md, two rounds, 46 + 22 findings, 0 blockers; the v1 plan archived as product/plans/F-005-plan-v1-shipped-2026-08-23.md). Lenses: the four project defaults (simplicity, code-quality, security, testing) — no additions, no drops; owns unchanged (gate.py stays F-003's, the skills F-009/F-022's and F-008's — co-change, not transfer). Custom LOC re-measured at 3296/3300 (the 3115 above predates the F-023 and F-004 merges); the plan's D8 asks the human for a governed raise to 3400 at Commit 0 — declined → blocked. Status flips in-progress at Commit 1 (the gate forbids a drive-by flip in the plan commit); the wall is red on exactly R6–R8 until then.
- 2026-10-11 [Discovered] Commit 0 (2026-10-11) touched a ninth file beyond the plan's eight: tests/test_checks.py (F-002's) pinned the LOC cap by literal (3294/3295 — precedent 8a0827f moved it with the 2026-09-26 raise) and goes red at MAX_LOC 3400; it now derives from checks.MAX_LOC, so F-002's co-change for the raise is genuine (checks.py + its test, docs/checks.md), not the Sync-Waived trailer the plan's Commit 2 expects — the waiver there covers the placeholder import only
- 2026-10-11 [Discovered] docs/SECURITY_PRINCIPLES.md purpose: names 'the dispatchable security scan (fired by hand, on GitHub or locally)' — the GitHub half is this repo's security-scan.yml, which af init never installs; left unchanged under D2's path-or-budget rule (R6's regex does not flag it) and /security-review does run locally in any session, so the sentence is half-true for an adopter — reword candidate for Commit 1 or the verifier, not a span
- 2026-10-11 [Discovered] Commit 0 security lens (approve) forward note for Commit 1: once managed_body strips spans at copy time, a missing closing marker or a span planted in a PR could silently remove normative rules from every adopter's copy — Commit 1 fails closed on an unbalanced or nested marker and its R6 test pins at least one Trust-boundary or Secrets-handling heading surviving in the managed body
- 2026-10-11 [Discovered] Commit 1 (2026-10-11): af init installs the docs the agents read — custom LOC measured 3296 before and 3398 after (init.py 726 → 828: the plan's +~90 estimate undercounted docstrings, which count_loc counts; D8 (c) folded, _vendor's dead is_file guard dropped, docstrings cut to one line to fit); the weak-probe debt is accepted as D4 states (from the vendored copy the lens half of the docs probe proves only that what exists exists; exit = a vendored lens manifest, unscheduled); no span wrapped beyond D2's four; two Ideas proposals for the groom PR as the plan defers them — formal af init scaffolds no VISION while the critic and advocate name it among their inputs (F-020 evolution: VISION_SKEL skip-on-exists), and _run_test_once plus its ran_test plumbing (~20 LOC, F-020 R1) is the deletion candidate; docs/SECURITY_PRINCIPLES.md purpose: reworded adopter-true ('by any security scan fired by hand' — the GitHub half was the framework's own security-scan.yml; no test pinned the sentence), a ninth file touched by this unit
- 2026-10-11 [Discovered] follow-up for F-020: the plan's D8 deletion (a) — init.py's 'note: ci.yml lacks the af-trace-check step' branch (3 LOC) — is NOT untested: tests/test_discovery.py line 640 asserts the note and docs/adoption.md's 'Repos initialised before the trace wall' section documents it, both F-020's; Commit 1 keeps the branch (deleting it reds pytest and the test is not this unit's file) — the deletion is an F-020 evolution alongside _run_test_once, or the human waives it; LOC stays 3398/3400 with the branch in
- 2026-10-11 [Discovered] lens code-quality deferred: "SRC_DOCS is really the plugin root (every use goes through .parent) — name it SRC_ROOT; the seeded-write loop repeats _install's write tail; af:framework appears in three regex/literals — one constant; checks now imports init for LENS_PLACEHOLDER (acyclic, a new edge)" — observations under approve on Commit 1; SRC_DOCS is D1's pinned seam name; lands with the verifier's notes at /af:done or a later F-005 evolution, never a per-plan patch
- 2026-10-11 [Discovered] lens testing deferred: "test_seeded_docs compares the specifics count of seeds and sources through the same parser, so both losing the section passes; the R4 probe loop names only the first lens starter, so a probe list truncated to one lens goes unnoticed" — observations under approve on Commit 1; lands with the verifier's R4/R7 re-verification at /af:done
- 2026-10-11 [Discovered] lens code-quality deferred: "adopter_antipatterns never fails — a source ANTIPATTERNS that loses or renumbers rules 8–10 ships a head-only seed silently while managed_body beside it fails closed (raise when len(kept) != 3); reset_specifics requires a trailing space after the colon, so '- a:' with an empty value is dropped instead of reset" — observations under approve on Commit 1's final diff; the first is a fail-closed gap worth closing in the checkpoint PR's fix commits or at /af:done
- 2026-10-11 [Discovered] follow-up for F-002: docs/checks.md's lenses row still says '/af:plan copies the plugin's starter and fills its specifics' — stale once Commit 2 (2026-10-11) deleted the copy clause (af init seeds every starter; a missing one is restored by rerunning the plugin's af init); docs/checks.md is F-002's and outside this unit's eight files, and the R9 pin sweeps skills/, agents/, commands/ and hooks/ only, so docs/ prose is not caught by it
- 2026-10-11 [Discovered] follow-up for F-023: tests/test_lenses.py line 705's docstring carries a backslash-backtick escape that Python 3.12 reports as a SyntaxWarning (invalid escape sequence) — pre-existing, seen on every pytest run of Commit 2; a raw docstring or a doubled backslash fixes it, F-023's file
- 2026-10-11 [Discovered] lens code-quality/testing deferred on Commit 2 (all approve): "the plugin-root regex is stated in three tests (sweep + two per-skill halves — kept independent on purpose); the kept rule numbers 8–10 live in adopter_antipatterns and again in the R9 pin (an init.ADOPTER_RULES would be one home); DOC_PATH_EXEMPT/RULE_EXEMPT never flag a stale entry (assert each is a subset of what the sweep found); the ANTIPATTERNS audit captures only the first number of a list like '9/7'; the sweep reads every file as utf-8 text" — test hardenings for the checkpoint PR's fix commits or a later F-005 evolution
- 2026-10-11 [Discovered] checkpoint leg (a) 2026-10-11 PASS: scratch repo /Users/tomas/code/af-ckpt-f005, plugin installed from the GitHub-source marketplace tomgun/agentic-af-for-claude at e2e3e03 (installed_plugins.json gitCommitSha), hand-written product/VISION.md committed first (c240b23); headless Sonnet session ran /af:init → exit 0, 'managed docs (4 copied, 0 identical)', 'seeded docs (15 written, 0 present)', self-verify 'pre-commit hook fired clean'; adoption commit 90c2b6f passed its own pre-commit hook (af check: ok); ls docs docs/lenses = the four managed docs, ANTIPATTERNS and 14 starters; grep -c af:framework is 0 in every docs/*.md; docs/lenses/security.md's three specifics carry <fill at the first /af:plan>; ANTIPATTERNS headings are exactly ## 8/9/10; no F-NNN, tests/, skills/, agents/ or byte-cap text in any managed copy; the CLAUDE.md block is the five-line route-by-intent block; driven from the framework sandbox with a user-scope marketplace swap (folder → GitHub), to be restored after leg (f)
- 2026-10-11 [Discovered] checkpoint leg (b) 2026-10-11 PASS: headless Sonnet /af:spec in the scratch repo wrote product/features/F-002-notes-add.md (one requirement R1 with a pytest test command, owns code notes.py / tests tests/test_notes.py / docs docs/notes.md) through the vendored 'af spec new --json -' and committed it as bb05d1e (pre-commit af check ok); './bin/af spec lenses F-002' printed the seven defaults — code-quality, performance, resilience, security, simplicity, testing, type-safety — each 'project default' (no af.json override in the adopter); af status: backlog 2, hooks wired, checks ok
- 2026-10-11 [Discovered] checkpoint leg (c) 2026-10-11 PASS: headless Sonnet /af:plan F-002 in the scratch repo converged at round 2 and committed plan + filled docs/lenses/security.md specifics as 3ae4bfa; 19 subagents (critic, advocate, seven specialists × two rounds, two round-2 re-spawns), every one on sonnet; transcript grep over every JSONL under ~/.claude/projects/-Users-tomas-code-af-ckpt-f005/ recursively (22 files incl. 18 subagent transcripts; leg (a)'s session excluded since /af:init legitimately runs the plugin's bin/af): plugin-path TOOL INPUTS matching CLAUDE_PLUGIN_ROOT|.claude/plugins/ = 0; positive control = 9 tool_use records naming docs/lenses/security.md incl. three specialists' Read; the only platform mentions of the plugin path are the SessionStart hook attachment and the Skill tool's own 'Base directory for this skill' line, not agent inputs; missing-path TOOL RESULTS = 1, verbatim "ls: cannot access 'docs/domain': No such file or directory" — the planning skill's instructed listing of the optional platform-docs dir (SKILL.md 'first list the existing docs/domain/ basenames'), absent by design in a fresh adopter (NOT SHIPPED class), no agent input was found missing; grep script kept at the session scratchpad ckpt_grep.py
- 2026-10-11 [Discovered] follow-up for F-013: headless claude -p stops background subagents after 10 minutes of waiting ('Background tasks still running 10m after the last turn … stopping them. Set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait indefinitely') — leg (c)'s first run lost its round-2 critic and security audits that way and had to be resumed with the variable set; any headless /af:plan, /af:build or /af:auto run (CI mode included) needs CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 in its environment, or the panel is silently truncated; a harness limit, not a plugin bug — name it in docs/adoption.md's headless notes and auto.yml
- 2026-10-11 [Discovered] checkpoint leg (d) 2026-10-11 PASS: headless Sonnet /af:build F-002 in the scratch repo branched f-002-notes-add, ran one implementer plus the seven project-default specialists (all sonnet, all approve), and committed the unit as 14fe0a0 with the Lens-Review trailer and the in-progress flip; './bin/af check --all --strict' exit 0 (2 features) and pytest green (34 tests) before the commit; the plan's step-0 spec evolution was recorded through the vendored af spec evolve, no requirement added; no plugin path read (grep below)
- 2026-10-11 [Discovered] checkpoint leg (e) 2026-10-11 PASS: headless Sonnet /af:done F-002 in the scratch repo — './bin/af check --all --strict' exit 0 first, seven project-default specialists on the main...HEAD diff all approve, af:verifier (sonnet) wrote '## Acceptance review' with 'verdict: match' and 'reviewed-sha: 14fe0a0' (mutation probes rerun red), the review + shipped flip landed as one commit e64bd49, './bin/af check --fast --changed' clean after the flip; CI stand-in (the scratch repo has no remote, so nothing pushed): every step of the adopter's own .github/workflows/ci.yml run locally in order — dependency install exit 0, './bin/af check --all --strict --gate main...HEAD' printed 'af check: ok (2 features, all+gate+strict)' exit 0, './bin/af status' not degraded exit 0; the adopter's F-002 is shipped (af status: shipped 1)
- 2026-10-11 [Discovered] checkpoint leg (f) 2026-10-11 PASS: in the scratch repo at e64bd49, line 3 of the CLAUDE.md block edited and a line appended to docs/CODE_QUALITY.md, then the PLUGIN's bin/af init --upgrade (plugin cache at e2e3e03) → exit 0, 'skip: docs/CODE_QUALITY.md (differs from source — af init --upgrade stages docs/CODE_QUALITY.md.new)', 'did: staged docs/CODE_QUALITY.md.new', 'did: staged CLAUDE.md.new — review with: diff CLAUDE.md CLAUDE.md.new'; find shows exactly those two .new files; CLAUDE.md, docs/CODE_QUALITY.md, docs/lenses/security.md and docs/ANTIPATTERNS.md byte-identical before and after (cmp); no docs/lenses/*.new and no docs/ANTIPATTERNS.md.new; diff CLAUDE.md CLAUDE.md.new is the one edited line; CODE_QUALITY.md.new has 0 af:framework markers. Final transcript grep over legs (b)–(e), 40 JSONL files incl. 36 subagent transcripts: plugin-path TOOL INPUTS 0, positive control 13, missing-path TOOL RESULTS 5 — all benign probes verbatim: 'ls: cannot access docs/domain' (planning skill's instructed listing), 'ls: cannot access tests' ×2 before the build created it, 'ls: cannot access pyproject.toml/mypy.ini/setup.cfg' and '*.toml' (type-checker config probes); no plugin-installed input was found missing. Procedure files kept in the session scratchpad (leg-f.sh, ckpt_grep.py); scratch repo kept at /Users/tomas/code/af-ckpt-f005 with its .new files uncommitted

## Acceptance review

- verdict: mismatch
- reviewed-sha: 066d77d
- date: 2026-10-12
- model: Opus 5.5 (switch point f7498b2, LOG 2026-10-12); scope = whole feature diff e4b11a2...HEAD
  (build PR #80 merged + this checkpoint-and-flip branch). Mutation probes ran on `git archive HEAD`
  copies under the session scratchpad; the unmutated control run of all eight nodes was green there.
- R1: test_scaffold_and_wiring genuinely asserts the must. Probes RED: CLAUDE_BLOCK grown to six
  lines; marker dropped from line 1; hooksPath written under a wrong key (self-verify exits 1);
  starter feature never written; `permissions: contents: read` dropped from CI_HEAD; hook exec bit
  never set. Behavior read whole in af_lib/init.py (_scaffold, _githooks, _hooks_path, the CI write,
  _claude) matches. Firing evidence: `af status` here says `hooks: wired` and the committed
  .githooks/pre-commit run directly prints `af check: ok (25 features, fast+changed)`, exit 0.
  untested essentials: _hooks_path's RuntimeError branch (git config fails); _claude on a CLAUDE.md
  with no trailing newline.
- R2: test_baseline_grandfathering genuinely asserts the must. Probes RED: _baseline writes a
  reversed sha; _pre_adoption always False (no baseline); gate.FRAMEWORK_FOOTPRINT without
  DOC_FOOTPRINT (the adoption range X...A goes red under strict). Behavior matches: baseline = HEAD at
  init, an edit to a grandfathered file passes, a post-baseline rogue.py blocks, and budgets are
  skipped only when the baseline is schema-valid. untested essentials: the `skip: baseline (feature
  files exist — not a pre-adoption state)` branch.
- R3: test_vendored_checker genuinely asserts the must. Probes RED: _vendor_pairs drops the first
  af_lib module; bin/af gets an extra byte; bin/af exec bit never set. Offline is structural (PATH
  holds only python3). untested essentials: _vendor's self-hosting skip on this node; _exec_bit on a
  skip.
- R4: the previous mismatch is fixed. test_self_verified_activation now takes its oracle from the
  repo's docs/lenses/ listing, so it no longer depends on the helper _probe_docs uses. Probes RED (11): the lens
  list truncated to `_lens_starters()[:1]` (the probe that stayed GREEN at 5643848 is now RED);
  the last starter dropped; a middle starter (index 5) dropped; no lens probed; ANTIPATTERNS left out of
  the probe; a crashed checker's exit 1 counted as a pass (C4); the hook's exit always treated as a pass; the ci.yml
  probe removed; only the first FAIL line reported; the recovery hint dropped; _docs dropped from
  _run_discovery. Behavior matches: self_verify probes hooksPath, both hooks (+x), ci.yml, the plugin
  entry, bin/af, every doc by name with the hint and the leftover discovery block, then runs the hook.
  Lens testing (Code-time "boundary cases assert the specific message"): the N>1 boundary is now
  met. untested essentials: the discovery self-verify's `vendored af check --fast exited N` branch;
  the hook-timeout path (subprocess.TimeoutExpired is not caught, so it propagates raw).
- R5: MISMATCH. The `.githooks` half of the must is theater on this node. Probes RED: _stage writes
  the original path; _upgrade drops the vendored pairs; _upgrade drops ci.yml; the diff line
  dropped. Probes GREEN (2): (e) both hook entries removed from _upgrade's managed list; (f) _upgrade
  OVERWRITES a differing .githooks/* in place instead of staging it. test_upgrade_to_new_files never
  edits a hook. It only asserts that `pre-commit.new` is absent for an untouched hook, so a hook
  upgrade that never stages, or that clobbers the adopter's edited hook, passes green. That breaks both
  "regenerates … .githooks … to *.new" and "never overwrites existing files". test_discovery.py:698
  covers graduation's _handoff, not --upgrade. The behavior itself is correct today (the hooks sit in
  _upgrade's managed list and go through _stage). Fix, inside tests/test_init.py: also edit
  `.githooks/pre-commit` in the fixture and assert that `pre-commit.new` == HOOK_T.format(name="pre-commit"),
  the original is byte-unchanged and the `diff .githooks/pre-commit .githooks/pre-commit.new` line is
  printed. Security (named, does not break the must): Trust-boundary validation — _stage and _install
  write through a symlink planted at the destination; the plan accepted this with a reason
  (security-3). untested essentials: the hooks half above; _upgrade against a graduated ci.yml (the
  test-anchor form of expected_ci).
- R6: test_managed_docs genuinely asserts the must. Probes RED: span stripping and its fail-closed
  check both disabled; a differing managed doc overwritten; --upgrade not staging managed docs; the
  gate tuple without DOC_FOOTPRINT; _upgrade ignoring the self-hosting predicate; spec-format
  dropped from MANAGED_DOCS. The FRAMEWORK_REF regex runs over every whole copy. Code quality (named,
  does not break the must): Fail fast and loud — managed_body's RuntimeError names the operation
  but not which doc; One source of truth — the `af:framework` literal lives in three places
  (FRAMEWORK_SPAN, the kinds regex, the body check), as deferred at Commit 1. untested essentials:
  an unreadable source doc (OSError propagates raw); a fail-closed raise mid-run leaves earlier
  steps' writes in place.
- R7: MISMATCH. The must's "every lens starter the framework carries under docs/lenses/" clause is
  theater on this node. Probes RED: reset_specifics made an identity (filled values ship);
  adopter_antipatterns keeps `## 11.`; ANTIPATTERNS byte-copied; seeds routed through _install;
  seeds staged by --upgrade; seeds rewritten over existing files; the seed loop drops the last
  starter; reset_specifics drops the section heading. Probe GREEN (1): `_lens_starters()` truncated
  to `[:-1]`. test_seeded_docs takes its starter oracle from that same helper
  (`starters = init._lens_starters()`; its only pin to the repo is `starters[0].parent == REPO/docs/lenses`),
  so an adopter silently never seeded with ux-usability.md passes this node. This is the same weakness
  R4 was mismatched for. The suite does catch it: the same mutation is RED on R4's node, because
  that node's REPO-listing oracle read_bytes a seed that was never written. But the contract judges
  each requirement's own node. Fix, inside tests/test_init.py: assert that the seed names ==
  `sorted(p.name for p in (REPO / "docs" / "lenses").glob("*.md"))`. Code quality (named, does not
  break the must): Fail fast and loud — adopter_antipatterns never fails closed, so a source that
  loses or renumbers rules 8–10 ships a seed with only the head. STATUS of the Commit-1 `lens
  code-quality deferred` line: NOT closed at 066d77d. It said this would land "in the checkpoint
  PR's fix commits or at /af:done", and neither fix commit (f7498b2, 066d77d) touches init.py. The
  fix stays open: raise when len(kept) != 3, or an F-005 evolution. Illegal states unrepresentable —
  the `^- (.+?): ` grammar needs a space after the colon, so `- fact:` with an empty value is
  dropped instead of reset. untested essentials: those two edges; a starter without a `## Project specifics`
  heading staying byte-identical is checked only on a literal.
- R8: MISMATCH. The intent-to-target routes are not pinned. test_claude_block_routes_by_intent pins
  bare substrings ("in-progress", "/af:build F-NNN", "/af:spec first", "(evolve)", "never a bare
  edit"), plus adoption.md's quoted block == CLAUDE_BLOCK. So a route edited in both places (the
  realistic way to edit, since the node forces the doc and the code to agree) passes. Probes GREEN
  (4), each edited in init.py and docs/adoption.md together: (g) the queued route removed; (h)
  queued → /af:spec first; (j) in-progress → /af:spec first; (k) the fix route's "then /af:build"
  removed. In every case "/af:build F-NNN" and the other pins are still satisfied by another
  clause. Probes RED: "never a bare edit" dropped; "(evolve)" dropped; new capability →
  /af:build; the queued route removed in init.py only (caught only by the doc-quote equality);
  _upgrade_claude writing CLAUDE.md; the window end dropped; the discovery-state check dropped. The
  block text itself routes correctly today. Fix, inside tests/test_init.py: pin each pair as one
  substring — "in-progress feature → continue its build with /af:build F-NNN", "queued feature →
  /af:build F-NNN", "new capability → /af:spec first", "/af:spec F-NNN (evolve) then /af:build".
  Code quality (named, does not break the must): Illegal states unrepresentable — _replace_block
  returns None for two outcomes, and _upgrade_claude re-derives which one by `CLAUDE_BLOCK not in
  text`. untested essentials: two `## ` marker headings (first wins by construction, not asserted).
- R9 (manual): human confirmed — "Confirmed — legs (a)–(f) PASS". Cross-checked read-only:
  /Users/tomas/code/af-ckpt-f005 exists at e64bd49 (F-002 acceptance review + shipped flip) with
  CLAUDE.md.new present, as leg (f) records. The structural pin test_no_plugin_root_doc_reads is
  green. The transcript-grep criterion is the human's relayed evidence and was not re-run here.
- docs: docs/adoption.md spot-checked against init.py — step 9's error and skip lines, the
  managed/seeded summary lines, step 10's staging list (ci.yml, the hooks, the vendored checker,
  the four managed docs, CLAUDE.md.new) and its prose-marker skip, step 11's probe lines, the
  footprint list (== DOC_FOOTPRINT, read by gate.py), the probe's-limit paragraph and the quoted
  block (== CLAUDE_BLOCK). All match behavior as implemented. Step 10's hook staging is true in code
  but unproven by R5's node (above).
- existence ≠ activation: the owned .githooks/ fire here (hooks: wired; pre-commit exit 0 above).
  The adopter install's activation is leg (a)'s self-verify (`pre-commit hook fired clean`) and leg
  (e)'s local CI run, the human's evidence relayed as R9. Nothing is credited on file presence alone.
- plan review: product/plans/F-005-plan.md `## Review` ends `outcome: converged (round 2)`. Round 2's
  inline verdicts (critic shippable-once-fixed, advocate qualified yes, simplicity
  shippable-once-fixed, code-quality/security/testing shippable) are all in their accepting sets. One
  accepted disposition is NOT applied as written: C7/A1/simplicity-3 → §D8 "(a) … DELETED in Commit 1"
  and protect-set item 11 "deletions (a) and (c) really happen". Deletion (a), the
  `note: ci.yml lacks the af-trace-check step` branch, is still at init.py:849–851 because F-020's
  test_discovery.py asserts it. Notes (2026-10-11) and the f7498b2 LOG correction record this
  honestly, but plan §D8 itself still says DELETED. That is a named note on the feature, not a
  verdict input. LOC 3398/3400.
- lenses (no `lenses:` field; `./bin/af spec lenses F-005` → code-quality, security, simplicity,
  testing, each loaded): code-quality — Code-time lines applied per requirement (R6, R7, R8);
  init.py reviewed whole (1035 lines), not from fragments; the deferred SRC_DOCS → SRC_ROOT name
  (Naming as compression) and the seeded-write loop repeating _install's tail (Duplication over
  wrong abstraction) remain open, as the Notes say. Security — subprocess calls use argv lists; the
  adopter CI token is read-only; no secrets; the R5 symlink note. Simplicity — the plan-vs-reality
  divergence on deletion (a) above. Testing — "a test that cannot fail … is deleted": the green
  probes on R5, R7 and R8 are this concept's violations, and they are the verdict.
- platforms: no `platforms:` field — no platform doc applies.
- notes: full suite 215 passed and `./bin/af check --all --strict` ok at 066d77d. Mutation ledger
  (own nodes): 55 probes, 48 RED, 7 GREEN (R5e, R5f, R7g, R8g, R8h, R8j, R8k). There were 2 more
  cross-node checks of R7g: RED on R4's node, GREEN on R6's. All three mismatches are test
  weaknesses fixable inside tests/test_init.py with no code change; the behavior matches the must
  in every requirement. The previous review (85b59b6) marked R5, R7 and R8 clean, and these probes
  were not in its ledger. Rerun /af:done after the fix commit.
