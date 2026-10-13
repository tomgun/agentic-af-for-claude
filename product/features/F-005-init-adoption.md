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
- reviewed-sha: b425566
- date: 2026-10-13
- model: Opus 5.5 (switch point f7498b2, LOG 2026-10-12); scope = whole feature diff e4b11a2...HEAD
  (build PR #80 merged + this checkpoint-and-flip branch). Tree clean and HEAD == b425566 re-derived
  before review. Mutation probes ran on a fresh `git archive HEAD` copy under the session
  scratchpad; the unmutated control was green there (all eight nodes; full suite 215 passed).
- R1: test_scaffold_and_wiring genuinely asserts the must. Probes RED (replayed): block grown to six
  lines; marker dropped from line 1; hooksPath under a wrong key; starter never written;
  `permissions: contents: read` dropped; hook exec bit never set. New probes RED: marker guard
  removed (second run re-appends); pre-push never written; ci.yml never written. New probes GREEN,
  none breaking this must: (g) HOOK_T neutered to `exit 0  # ./bin/af check --fast --changed`. The
  hook is still installed, and the neutering is RED on R4's node (the crashed-checker case), which is
  where activation belongs. (h) the adopter CI's PR gate step deleted: the must says "drops ci.yml",
  not its steps. (l) the trailing-newline fix in _claude removed. Firing evidence here:
  `af status` → `hooks: wired`, and .githooks/pre-commit run directly → `af check: ok (25 features,
  fast+changed)`, exit 0. untested essentials: the PR-gate step's presence in the adopter template
  (only the push-gate string is pinned); _claude on a CLAUDE.md with no trailing newline;
  _hooks_path's RuntimeError branch.
- R2: test_baseline_grandfathering genuinely asserts the must. Probes RED: reversed baseline sha;
  _pre_adoption always False; gate footprint without DOC_FOOTPRINT; the gate grandfathering every
  post-baseline path (`True or p in baseline`, chased into gate.py); a baseline with an extra key.
  Probe GREEN (2f): the `feature files exist — not a pre-adoption state` skip removed. That guard is
  plan C8, not the must. untested essentials: that skip branch.
- R3: test_vendored_checker genuinely asserts the must. Probes RED: first af_lib module dropped;
  bin/af with an extra byte; bin/af exec bit never set; vendoring always skipped. Offline is
  structural (PATH holds only python3). untested essentials: the self-hosting skip on this node.
- R4: MISMATCH. The hook half of "fails loudly naming each missing piece on a partial install" is
  theater for pre-push and for the exec bit. Probes RED (replayed, 11): lens list truncated, last or
  middle starter dropped, no lens, no ANTIPATTERNS, crash counted as pass, hook always passes, ci.yml
  probe removed, first FAIL only, hint dropped, _docs dropped from _run_discovery. New RED: the hook
  never executed. New GREEN, verdict-breaking: (l) self_verify's hook loop cut to
  `("pre-commit",)`, so a deleted .githooks/pre-push passes self-verify with exit 0; (m) the
  `not executable` hook probe removed, so a 0644 pre-push passes silently and a 0644 pre-commit
  crashes with a raw PermissionError. Both stay GREEN across the whole 215-test suite. The test
  deletes pre-commit only and never chmods a hook. This is the same truncated-set class R4 was
  mismatched for at 5643848. Behavior is correct at HEAD: a spot probe showed a deleted pre-push →
  exit 1 with `self-verify: FAIL — .githooks/pre-push missing`, and 0644 → `… not executable`. Fix,
  inside tests/test_init.py: for each of pre-commit and pre-push, (i) delete it and assert exit 1 plus
  `.githooks/<name> missing`, and (ii) chmod it 0o644 and assert exit 1 plus `.githooks/<name> not
  executable`. Also GREEN, not verdict inputs: (n) the `bin/af missing` probe removed. The hook's
  `exec ./bin/af` still fails loudly as a wiring failure, and the must does not list bin/af. (p) the
  discovery-block probe removed: that probe is F-020's, outside this must. untested essentials: a
  missing bin/af; the discovery self-verify's `af check --fast exited N` branch; hook timeout
  (TimeoutExpired propagates raw).
- R5: MISMATCH. "Regenerates … .githooks, and the vendored checker to *.new" is pinned for only one
  file of each: pre-commit and af_lib/spec.py. Replayed probes all RED, including the two that were
  GREEN at 066d77d: (e) the hook entries removed and (f) a hook overwritten in place. The b425566 fix
  closes those. Also RED: _stage writing the original; vendored pairs dropped; ci.yml dropped; the diff
  line dropped. New GREEN, verdict-breaking, all GREEN across the whole suite: (g) pre-push dropped
  from _upgrade's list; (h) bin/af dropped (`_vendor_pairs(root)[1:]`); (i) only spec.py kept from
  the vendored checker. So an upgrade that never stages bin/af or 14 of the 15 checker files passes.
  Behavior is correct at HEAD: a spot probe edited pre-push, bin/af, every af_lib/*.py and the four
  managed docs (16 targets), and all 16 `.new` files were staged. Fix, inside tests/test_init.py: edit
  both hooks, bin/af and every `af_lib/*.py` (oracle = REPO's own listing, as R4/R7 now do), then
  assert each `<path>.new` == source, each `diff` line, and each original byte-unchanged. Security
  (named, not breaking): Trust-boundary validation — _stage/_install write through a symlink planted
  at the destination (accepted in plan, security-3). untested essentials: _upgrade against a
  graduated ci.yml (expected_ci's test-anchor form).
- R6: MISMATCH. "staged as .new by --upgrade when it differs" is pinned for CODE_QUALITY.md only.
  Probes RED (replayed): span strip and its fail-closed check disabled; a differing doc overwritten;
  --upgrade not staging managed docs; gate tuple without DOC_FOOTPRINT; self-hosting predicate
  ignored by _upgrade; spec-format dropped. New GREEN, verdict-breaking: (g)
  `_managed_pairs(root)[:1]` in _upgrade. Three of the four managed docs are never staged, and it
  stays GREEN across the whole suite. Fix: edit all four MANAGED_DOCS and assert each `.new` ==
  managed_body(source) plus each diff line. New GREEN, an equivalent mutant (not theater): (h)
  _install rewrites identical bytes. It cannot be observed, since "skipped" and "rewritten
  identically" leave the same bytes. Code quality (named, not breaking): Fail fast and loud —
  managed_body's RuntimeError does not name the doc; One source of truth — the `af:framework`
  literal lives in three places (deferred at Commit 1, still open). untested essentials: an
  unreadable source doc (raw OSError); a fail-closed raise mid-run leaves earlier steps' writes.
- R7: test_seeded_docs genuinely asserts the must. The 066d77d mismatch is fixed: the seed-name oracle
  is now REPO's docs/lenses listing, and (g) `_lens_starters()[:-1]` is RED. Other probes RED: reset
  made an identity; `## 11.` kept; ANTIPATTERNS byte-copied; seeds through _install; seeds staged by
  --upgrade; seeds overwrite edits; the seed loop drops the last starter; reset drops the heading;
  only the first fact reset; rule 10 dropped; no ANTIPATTERNS seed. Code quality (named, not
  breaking): Fail fast and loud — adopter_antipatterns never fails closed. The Commit-1 `lens
  code-quality deferred` line said it would land "in the checkpoint PR's fix commits or at /af:done".
  Its landing point has passed, it is STILL OPEN at b425566 (init.py untouched since PR #80), and it
  needs an F-005 evolution or a fix here. Illegal states unrepresentable — `^- (.+?): ` needs a space
  after the colon, so `- fact:` with an empty value is dropped, not reset. untested essentials: those
  two edges.
- R8: test_claude_block_routes_by_intent genuinely asserts the must. The 066d77d mismatch is fixed:
  each route is pinned as one intent→target substring. Replayed (g)(h)(j)(k), with the doc and the code
  edited together, are now RED. Also RED: "never a bare edit" dropped; "(evolve)" dropped; new
  capability → /af:build; _upgrade_claude writes CLAUDE.md; window end dropped; state check dropped;
  queued route removed in code only; trailing-blank trim removed; _upgrade_claude skipped. Probe
  GREEN (l): _replace_block takes the LAST marker heading. That is an edge with two marker headings,
  which the must's single-block case does not reach. Code quality (named, not breaking): Illegal
  states unrepresentable — _replace_block returns None for two outcomes, and _upgrade_claude
  re-derives which one. untested essentials: two `## ` marker headings.
- R9 (manual): human confirmed — "Confirmed — legs (a)–(f) PASS". Cross-checked read-only:
  /Users/tomas/code/af-ckpt-f005 is at e64bd49 with CLAUDE.md.new present, as leg (f) records.
  test_no_plugin_root_doc_reads is green. The transcript grep is the human's relayed evidence and
  was not re-run.
- docs: docs/adoption.md checked against init.py: step 2's hooks, step 8's vendoring protocol, step
  10's staging list and its CLAUDE.md.new window and prose-marker skip, step 11 and §Self-verified
  activation ("a hook file is missing or not executable"), the doc-class table, the footprint
  paragraph, the probe's limit, and the quoted block (== CLAUDE_BLOCK). All are true as implemented;
  the spot probes above confirm the pre-push, exec-bit and 16-target claims. But the hook, vendored
  and managed-doc staging and pre-push/exec-bit probe claims are unproven by the R4/R5/R6 nodes.
- existence ≠ activation: the owned .githooks fire here (pre-commit run directly, exit 0). The
  adopter's activation is leg (a)'s self-verify (`pre-commit hook fired clean`) and leg (e)'s local CI
  run, relayed as R9. Nothing is credited on file presence alone.
- plan review: `## Review` ends `outcome: converged (round 2)`. Round 2's verdicts (critic and
  simplicity shippable-once-fixed, advocate qualified yes, code-quality, security and testing
  shippable) are all in their accepting sets. Named note: one accepted disposition is unapplied as
  written. C7/A1/simplicity-3 → §D8 still says deletion (a) was "DELETED in Commit 1", and protect-set
  item 11 says "(a) and (c) really happen". The `note: ci.yml lacks the af-trace-check step` branch is
  still in init.py (F-020's test asserts it). Notes and the f7498b2 LOG correction say it was kept;
  the plan text was never amended.
- lenses (no `lenses:` field; `./bin/af spec lenses F-005` → code-quality, security, simplicity,
  testing — project defaults, each loaded). code-quality Code-time: init.py reviewed whole (1035
  lines); the open deferred notes are named above, plus SRC_DOCS → SRC_ROOT (Naming as compression)
  and the seeded-write loop repeating _install's tail (Duplication over wrong abstraction). security
  (Plan-time; no Code-time section): subprocess calls use argv lists, the adopter CI token is
  read-only, no secrets, the R5 symlink note. simplicity (Plan-time): the deletion-(a) divergence
  above; LOC 3398/3400. testing Code-time: "a test that cannot fail … still passes with the function
  body replaced" — R4l/m, R5g/h/i and R6g are this concept's violations, and they are the verdict.
- platforms: no `platforms:` field — no platform doc applies.
- notes: `./bin/af check --all --strict` ok at b425566; full suite 215 passed. Mutation ledger (own
  nodes): 81 probes. 55 replayed from 066d77d, all RED. 26 new: 12 RED, 14 GREEN. Of the 14 GREEN, 6
  break a must (R4l, R4m, R5g, R5h, R5i, R6g; each also GREEN on the full suite), 1 is an equivalent
  mutant (R6h), and 7 are edges or outside the must (R1g — RED on R4's node, R1h, R1l, R2f, R4n, R4p,
  R8l). All three mismatches are test weaknesses fixable inside tests/test_init.py with no code
  change; the behavior matches every must at HEAD. They share one class with the earlier R4 and R7
  mismatches: an "every X" claim pinned on one element, so a fix that pins each set against the
  repo's own listing closes them together. Rerun /af:done after the fix commit.
