---
id: F-005
title: Init & adoption
status: shipped
parent: null
blocked: null
personas: [adopter, maintainer]
lenses: ["ux-usability"]
owns:
  code: [af_lib/init.py, .githooks/, af_lib/bar.py]
  tests: [tests/test_init.py, tests/test_bar.py]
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
  - id: "R10"
    must: "af statusline reads Claude Code's statusLine JSON payload on stdin (an empty, non-JSON or non-object payload reads as {}; stdin at a terminal is not read and reads as {}) and prints one line of segments joined by ' | ' in this order: model.display_name; <repo>:<branch> with a trailing '*' when the tree is dirty (repo = basename of the git top-level, so a linked worktree's folder differs from the main checkout's; branch = git symbolic-ref --short -q HEAD, the short sha on a detached HEAD; outside git the bare basename of the directory and no branch; the directory is workspace.current_dir when a non-empty string, else the process cwd); 'ctx: NN%' from context_window.used_percentage rounded to an integer; '5h:NN% 7d:NN% used' from rate_limits.five_hour and rate_limits.seven_day used_percentage, only the windows present, one trailing ' used'; 'af: <segment>' (R11). A segment whose data is absent, null, malformed or non-finite is omitted, never rendered as 'unknown', and a failure inside one segment drops that segment only; the command exits 0 with a non-empty line on every input, never raises, runs no subprocess but git (rev-parse, symbolic-ref, status --porcelain — each as git --no-optional-locks with a 5-second timeout, a failed call degrading its fragment) and emits no ANSI codes"
    test: "python3 -m pytest tests/test_bar.py::test_bar_segments -q"
  - id: "R11"
    must: "the af segment is file reads only: product/af.json's phase, feature frontmatter for the in-progress IDs and the blocked count, product/plans/*-proto-*.md for discovery; never af status, gh, pytest or the checks. Formal: 'af: F-020 in-progress · blocked 1' (several IDs sorted and joined by ', ', more than three rendered as the first three and ' +N'; '· blocked N' only when N > 0; 'af: idle' when nothing is in progress); discovery: 'af: DISCOVERY · proto-plans 2 · open 1'; outside an af repo (neither product/af.json nor a product/features/ directory) the segment is omitted. The counting is shared helpers in status.py, each pinned by pytest from both callers: the in-progress IDs (status.progress, shared with the SessionStart brief, a malformed ID dropped by the helper), the blocked predicate (status.blocked, shared with the dashboard's awaiting-human rows — features whose blocked is not null, any status) and the discovery counts (status.discovery_state, shared with the discovery dashboard's Open ledger)"
    test: "python3 -m pytest tests/test_bar.py::test_af_segment_file_reads_only -q"
  - id: "R12"
    must: "af init --statusline wires statusLine = {type: command, command: ./bin/af statusline} into the project's .claude/settings.json through the plugin-reference entry-level merge (file created when absent, sibling entries preserved, 'did: statusLine (.claude/settings.json)' followed by one 'note: restart the Claude Code session — the bar stays blank until the folder is trusted (docs/adoption.md)' line); an existing statusLine key of any value is never overwritten ('skip: statusLine (exists)' when it is af's own entry, 'skip: statusLine (exists, not af's: <value> — edit .claude/settings.json by hand)' otherwise), an unparseable or non-object file is reported and never overwritten, the flag is honoured on every init path but --upgrade, which refuses the pairing with an error line, and --upgrade never touches the key. Plain af init without the flag prints one 'hint: af init --statusline wires the bar into .claude/settings.json' line when no statusLine is wired and nothing when one is, never a prompt. docs/adoption.md documents the bar format, the flag, the preview at a terminal, the trust gate (the line stays blank until the folder is trusted), that the project key outranks the user's own ~/.claude statusLine, and that the project-relative command runs wherever Claude Code runs, a sandbox or container included"
    test: "python3 -m pytest tests/test_init.py::test_statusline_wiring -q"
  - id: "R13"
    must: "activation checkpoint, recorded as a dated Notes entry: af init --statusline run in this repo with the settings key committed, then a Claude Code session started inside the sandbox (sbx) shows the bar with the model, repo:branch, ctx and af segments, and a session on the host shows the same bar from the same committed key (the project key outranking the human's personal statusLine) — the human confirms each line as seen in the terminal"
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
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19): R7's dead_refs grammar collides with 'af retro' prose in docs/adoption.md, docs/workflow.md and agents/verifier.md, 'af block' wrapping in docs/adoption.md, and bare bin/af in docs/lenses/security.md; reworded to /af:retro and backticked tokens, never allow-listed
- 2026-10-21 [Discovered] Platform facts for the bar (Claude Code docs read 2026-10-21 via the docs subagent: statusline.md, settings.md, plugins/manifest-reference.md): statusLine is a settings key only — a plugin's settings may carry subagentStatusLine but every other key is dropped at load, so af init must write the project's .claude/settings.json; precedence is managed > --settings > .claude/settings.local.json > .claude/settings.json > ~/.claude/settings.json, so the project key outranks the human's personal bar in this repo; the stdin payload carries model.display_name, workspace.current_dir and project_dir, context_window.used_percentage (null early in a session), rate_limits.five_hour and seven_day with used_percentage and resets_at (Pro/Max only, after the first response, each window independently absent), version, session_id, workspace.git_worktree — no branch field, the script computes it; the command runs at session start and on every assistant message, /compact, permission-mode change and resets_at passing, debounced 300 ms, an in-flight run cancelled by the next trigger; output shows only on exit 0 with non-empty stdout (a non-zero exit or empty output leaves the line blank), stderr hidden, ANSI allowed, COLUMNS/LINES env carry the width; the line stays blank until the folder passes the workspace trust dialog; nothing is documented about sandboxes or containers beyond 'runs locally' — the command runs where Claude Code runs, so a project-relative command works inside sbx by construction
- 2026-10-21 [Discovered] The human's sandbox constraint (BACKLOG, 2026-10-21): the bar must work when the session runs inside sbx or docker; a settings command naming the plugin's install path breaks there (CLAUDE_PLUGIN_ROOT is a hook-only variable, the cache path differs per machine), which is why the bar lives in the vendored checker and the settings command is './bin/af statusline' relative to the project — the same reasoning as R3's vendored checker
- 2026-10-21 [Discovered] Reuse points found at the spec interview: af init's plugin-reference step (_plugin_ref, SETTINGS = .claude/settings.json) already does the entry-level merge with skip-on-exists and never-overwrite-unparseable semantics R12 names — the statusLine key rides the same mechanism; status.brief (F-006 R6) counts in-progress features over derive's state, which runs the checks and gh — the bar needs the cheap half only (frontmatter reads), so the shared helper is the in-progress/blocked counting, not derive; gotcha from the F-023 build (memory): Claude Code rewrites .claude/settings.json in this checkout on its own, so the activation run commits the key and re-checks it
- 2026-10-21 [Discovered] Custom LOC stands at 3807 of 3810 at 6aedd84; the bar module (~40 lines), the init flag and hint (~12) and the shared counting helper (~5) need a governed MAX_LOC raise proposed by /af:plan with its LOG line, tightened at /af:done to the measured total (the F-023 2026-10-21 precedent)
- 2026-10-21 [Discovered] Open wording, not blocking, the planner may improve and the human settles at the plan: 'af: idle' when nothing is in progress (the idea line's examples only show an in-progress ID); a warning colour near the context-window end is OUT — R10 forbids ANSI so the bar renders the same in every terminal and inside sbx
- 2026-10-21 [Discovered] Owns skeleton deferred to the build (2026-10-21): the pre-commit hook's refs check refuses an owns glob that matches no file on a shipped feature, so af_lib/bar.py and tests/test_bar.py (R10/R11's module and test file, the plan's choice of names) join owns.code and owns.tests in the build commit that creates them — the test: nodes already name tests/test_bar.py, which is why af check --all --strict stays red until then
- 2026-10-22 [Discovered] Plan-time amendment (plan rounds 1–2, 2026-10-22), proposed by the planner for the human's approval at the PR (the F-023 precedent): R11's af-repo detector widened to product/af.json OR a product/features/ directory — a formal adopter writes no af.json until --mode (step 6 is flag-only), so the spec's literal would have hidden the segment from every plain adopter; the must text itself is amended, the Discovered lines record why (critic C5)
- 2026-10-22 [Discovered] Plan-time amendment: R10 pins what it left unsaid — the branch is git symbolic-ref --short -q HEAD (git branch --show-current needs git 2.22 or newer; an older container git would put a sha in a branched repo's slot, r2C9), the short sha on a detached HEAD, every git call as git --no-optional-locks with a 5-second timeout (a plain git status takes .git/index.lock on every assistant message, exactly while the agent commits — critic C7, security-4), a failed call degrading its fragment, the directory judged = workspace.current_dir else the process cwd, a TTY stdin read as {} (a human typing ./bin/af statusline would otherwise hang, ux-usability-1), a non-finite percentage malformed, and a failure inside one segment dropping that segment only (critic C6)
- 2026-10-22 [Discovered] Plan-time amendment: R11's sharing sentence names each helper's real callers — status.progress (the in-progress ids, with the SessionStart brief; a malformed id dropped inside the helper, since spec.load_features keeps one and only validate flags it — measured 2026-10-22), status.blocked (the dashboard's awaiting-human predicate: blocked not null, any status; measured: status._position tests blocked before status, so a shipped blocked feature is awaiting-human) and status.discovery_state (the discovery dashboard's Open ledger) — and more than three in-progress ids render as the first three and ' +N' (critic C3/C4, r2C4–r2C6, advocate A1/r2A5, ux-usability-6)
- 2026-10-22 [Discovered] Plan-time amendment: R12 — --statusline is honoured on every init path (formal, discovery, graduate, finish) except --upgrade, which refuses the pairing at argparse with an error line naming the command to run (critic C1/C2, advocate A2, testing-2); the existing-key skip has two texts so a planted foreign command is told apart from af's own entry (security-2, ux-usability-3); a did: is followed by one note: line naming the restart and the trust gate (ux-usability-2); the hint stays on --upgrade (advocate A3, upheld r2A3)
- 2026-10-22 [Discovered] Plan converged 2026-10-22 (product/plans/F-005-plan.md, two rounds, 58 + 32 findings, 0 blockers, two round-1 contests withdrawn by their raisers in round 2; the v2 plan archived as product/plans/F-005-plan-v2-shipped-2026-10-17.md): lenses = the four project defaults plus ux-usability; custom LOC budget raised provisionally 3810 → 3960 (LOG 2026-10-22) for an estimated +125; owns gains af_lib/bar.py and tests/test_bar.py at the build's Commit 2; the init._plugin_ref name stays (six test call sites, F-007 R5's node among them); R13's checkpoint runs on the branch before /af:done — the key committed, then a sandbox session and a host session read by the human
- 2026-10-22 [Discovered] Build Commit 2 (R10 + R11): owns.code gains af_lib/bar.py and owns.tests gains tests/test_bar.py in the commit that creates them (amendment (e)); bar.py imports status._line only — the _ok_id filter moved inside status.progress, so the plan's second private import is not needed
- 2026-10-22 [Discovered] Plan literals corrected at build: status._line strips control characters and collapses whitespace but keeps printable text, so the hostile display name x<ESC>[2J<LF>y renders 'x[2J y' and the folder bad<ESC>[2Jname<LF> renders 'bad[2Jname' (not 'xy'/'badname' as Tests R10 wrote) — no ESC and one line, the same shape test_discovery_brief pins; and a symbolic-ref timeout alone falls to the rev-parse --short sha (D1's own fallback), so '<repo>:' is pinned with both branch calls failing
- 2026-10-22 [Discovered] Plan's sharing pin 'status.blocked patched to raise → render raises' is really derive: _position runs inside derive, so the dashboard half is pinned as render(derive(root)) raising; the discovery_state pin also substitutes a planted answer and asserts both the Open ledger and the bar show it, because a raise alone stays green when _discovery_derive keeps discovery_state for the plans but re-reads ## Open inline (mutation seen green, then red)
- 2026-10-22 [Discovered] Custom LOC measured 3935 of 3960 after Commit 2 (+128: bar.py 108 countable against the plan's ~75, cli.py +9, status.py +18 gross) — 25 lines remain for Commit 3's estimated +24 init.py and ~+8 cli.py, so Commit 3 likely measures above the cap: D6's stop-and-ask applies there, never a docstring trim
- 2026-10-22 [Discovered] follow-up for F-002: tests/test_checks.py::test_dead_refs pins cli.subcommands() by literal dict and goes red once statusline registers — the plan's Commit 2 named only a Sync-Waived for F-002 tests; the one-line fix adds 'statusline': {} to that literal, which makes F-002's tests co-change genuine (the 2026-10-11 Commit 0 precedent), but tests/test_checks.py is F-002's file and outside this unit's seven
- 2026-10-22 [Discovered] Gate preview at Commit 2 (2026-10-22, the working tree as a dangling commit-tree object over HEAD, no ref moved): origin/main...HEAD is already red on five co_change findings from Commit 1's MAX_LOC edit to checks.py (F-002 tests, F-020 tests, F-023 tests and docs, F-024 tests — the plan said Commit 1 needed no trailers), and Commit 2 adds four: F-004 tests (status.py; tests/test_status.py untouched, the helpers pinned from both callers in tests/test_bar.py), F-005 docs (docs/adoption.md lands with R12 at Commit 3), F-021 tests and docs (F-021 co-owns cli.py) — nine Sync-Waived trailers, eight if the F-002 test_dead_refs literal gains statusline
- 2026-10-22 [Discovered] Unit 2 session fix (2026-10-22): tests/test_checks.py::test_dead_refs pins cli.subcommands() by literal (F-002 R7, 128eb13), so the plan's expected Sync-Waived for F-002 tests could not clear a red test; the session added the one statusline leaf to the literal in this unit, making the F-002 tests co-change genuine — the implementer refused the file by the never-touch rule, correctly
- 2026-10-22 [Discovered] security-1: plan D1 says ref names carry no control characters, but check-ref-format accepts the C1 CSI U+009B and the bidi override U+202E; format_repo now passes the branch through status._line, pinned by FORMAT case format-repo-hostile-branch
- 2026-10-29 [Discovered] follow-up for F-024: tests/test_graduating.py::refusal_through_the_binary pins every non-blank init stdout line to the prefixes did:/skip:/note:/todo:/af check: — R12's hint: line (printed by every plain init until a statusLine is wired, the finish's formal steps included) reds it, and af check --all --strict with it (F-024 R3); the one-token fix adds "hint:" to that tuple, outside this unit's five files (the Unit 2 test_dead_refs precedent)
- 2026-10-29 [Discovered] Build Commit 3 (R12): custom LOC measured 3959 of 3960 (+24: init.py +18 net — merge_settings pure, _plugin_ref slimmed to read/merge/write, STATUSLINE_ENTRY, the threaded parameter; cli.py +6 — the flag and its argparse refusal), under the cap by 1, so D6's stop-and-ask did not trigger; merge_settings imports status._line locally because the C36 pin keeps init's module-level import set to af_lib.init alone
- 2026-10-29 [Discovered] Correction to the Commit 3 LOC line above: the split is init.py +16 (828 → 844) and cli.py +8 (237 → 245), measured per file with count_loc; the 3959 total stands
- 2026-10-29 [Discovered] Unit 3 session fix (2026-10-29): tests/test_graduating.py::test_graduate_finish[refusal_through_the_binary] pins every init stdout line to the did:/skip:/note:/todo:/af check: prefixes, so R12's hint: line reds F-024 R3; the session added hint: to that tuple in this unit, making the F-024 tests co-change genuine — the implementer refused the file by the never-touch rule, correctly (the unit 2 test_dead_refs shape)
- 2026-11-05 [Discovered] R13 checkpoint attempt 1 (2026-11-05, the build session itself, sandbox): with the key committed at 5921f6f, two process watches (900 samples at 50 ms, 1531 at 20 ms, at least four assistant messages between them) saw no af statusline child of the Claude Code process, and the Oct-18 debug logs carry no status-line entry; the docs say statusLine hot-reloads on save, so the cause is the session's project directory — launched in the main checkout (its .claude/settings.json has no key; ~/.claude.json holds a trust entry for that path and none for the worktree) and moved here by EnterWorktree. R13 needs a session STARTED in this worktree directory (sandbox, then host), as the blocked line says; an EnterWorktree-moved session is not that session
- 2026-11-05 [Discovered] R13 activation checkpoint (2026-11-05, both legs seen by the human in the terminal; session ids not captured). Host, a session started in this worktree, Claude Team: at startup 'Opus 5.5 | f-005-init-adoption:worktree-f-005-init-adoption* | af: idle · blocked 1' (ctx absent before the first response, as designed), after the first response 'Opus 5.5 | f-005-init-adoption:worktree-f-005-init-adoption* | ctx: 4% | 5h:8% 7d:14% used | af: idle · blocked 1' — the committed project key outranking the human's personal statusLine. Sandbox (sbx), a session started in this worktree: 'Sonnet 5.5 | f-005-init-adoption | ctx: 5% | 5h:7% 7d:16% used | af: idle · blocked 1' — the repo fragment degraded to the bare folder with no branch because that sandbox mounts the worktree folder but not the main checkout's worktrees metadata directory the linked worktree's pointer file names (that session's own af status reported the same resolution failure); the af segment rendered regardless, R11's file-reads-only rule proving its worth; the '*' on the host is this feature file's uncommitted Notes lines. Wall time of ./bin/af statusline </dev/null in this repo: 70 ms median of 7 (sandbox). Worth a sentence in docs/adoption.md's sandbox paragraph: a linked worktree whose metadata is unmounted shows the folder name alone
- 2026-11-05 [Discovered] Bar under isolagent (kipinasoftware/isolagent, read 2026-11-05, not run): the project is shared as /work, so the repo fragment would read 'work:<branch>' (R10 names the top-level basename, and that is the mount point there — cosmetic, no amendment proposed; sbx keeps the host path, so sbx is unaffected); a linked worktree's main metadata directory is shared at its own absolute host path (instance/plan.go worktreeMainGit), so the branch resolves there, unlike the sbx run of R13; the example claude-sandbox flavor installs no python3, so ./bin/af exits 127 and the bar stays blank until the flavor's Dockerfile adds python3 (the hooks need it too); CLAUDE_CONFIG_DIR is a per-flavor state share, so the trust answer for /work persists across sandboxes of that flavor; the bar needs no egress; a flavor's managed settings under /etc/claude-code with disableAllHooks or allowManagedHooksOnly would suppress the project statusLine (Claude Code docs), the example flavors ship none

## Acceptance review

- verdict: match
- reviewed-sha: 93a0ed1
- date: 2026-10-17
- model: Fable 5.1 (re-verifying after the Opus runs at 85b59b6/e48ea31/a889436; switch point f7498b2,
  LOG 2026-10-12); scope = the whole feature diff e4b11a2...HEAD (build PR #80 merged + this
  checkpoint-and-flip branch). Tree clean and HEAD == 93a0ed1 re-derived before review. Every probe
  ran on a fresh `git archive HEAD` copy under the session scratchpad, never the worktree; the
  unmutated control was green there (test_init.py 12 passed; full suite 215 passed). Prior reviews
  were treated as history: every probe below was replayed or newly written here, none inherited.
- R1: test_scaffold_and_wiring genuinely asserts the must. Probes RED (9): block grown to six lines;
  marker moved off appended line 1; starter never written; hooksPath under a wrong key; pre-push never
  written; ci.yml never written; `permissions: contents: read` dropped; marker guard removed (second
  run re-appends, snapshot differs); hook exec bit never set. Probe GREEN, outside this must: the hook
  body neutered to `exit 0` (the must says "installs .githooks"; the same mutant is RED on R4's node,
  where activation belongs). Firing evidence: in the scratch adopter the adoption commit went through
  the freshly wired pre-commit (`af check: ok (1 features, fast+changed)`, commit exit 0). untested
  essentials: the adopter template's PR-gate step (only the push-gate string is pinned); _claude on a
  CLAUDE.md with no trailing newline; _hooks_path's RuntimeError branch.
- R2: test_baseline_grandfathering genuinely asserts the must. Probes RED (4): baseline sha reversed;
  _pre_adoption always False; gate footprint without DOC_FOOTPRINT (chased into af_lib/gate.py);
  the gate grandfathering every post-baseline path (`True or p in baseline`). Probe GREEN, outside the
  must: the `feature files exist — not a pre-adoption state` skip removed (plan C8's guard, not the
  must). untested essentials: that skip branch.
- R3: test_vendored_checker genuinely asserts the must. Probes RED (4): first af_lib module dropped;
  bin/af with an extra byte; bin/af exec bit never set; vendoring always skipped. Offline is structural
  (the hook runs under a PATH holding only python3). Spot: the real init copied 11 files (bin/af + 10
  af_lib modules, the repo's own count). untested essentials: the `skip: vendoring (target is the
  checker's own source tree)` self-skip on this node (it is exercised unasserted by the vendored
  rerun in R4/R6).
- R4: test_self_verified_activation genuinely asserts the must, including the hook half that was
  theater at b425566: the node now deletes AND chmods 0644 each of pre-commit and pre-push and asserts
  the named FAIL line each time. Probes RED (17): self_verify's hook loop cut to `("pre-commit",)`;
  the exec-bit probe applied to pre-commit only (a 0644 pre-push would pass silently); lens probe
  list truncated to the first starter; a middle starter dropped from the probe; ANTIPATTERNS dropped
  from the probe; _probe_docs dropped from self_verify; _probe_docs dropped from
  self_verify_discovery; _docs dropped from _run_discovery; crash counted as pass (any exit 1 passes);
  hook never executed; only the first FAIL reported; recovery hint dropped; ci.yml probe removed;
  hooksPath probe neutered; bin/af not-executable probe removed; hook body neutered to `exit 0`.
  Probe GREEN, not breaking the must: the `bin/af missing` branch removed — a missing bin/af is
  still reported as `bin/af not executable` (os.access on an absent path), so it stays loud, under
  the wrong noun; the must's list does not name bin/af. Behavior spot-checked in-process on the
  scratch adopter: deleted pre-push → exit 1 `self-verify: FAIL — .githooks/pre-push missing`; 0644
  pre-push → `… not executable`; missing bin/af → `bin/af missing`; healthy → 0. untested
  essentials: the `bin/af missing` wording; hook timeout (TimeoutExpired propagates raw from
  self_verify, no FAIL line); discovery self-verify's `vendored af check --fast exited N` branch.
- R5: test_upgrade_to_new_files genuinely asserts the must: every target (ci.yml, both hooks, bin/af,
  every af_lib/*.py — oracle = the repo's own listing) is edited, and each `.new`, each diff line and
  each untouched original is asserted. Probes RED (8): pre-push dropped from _upgrade; bin/af
  dropped; only spec.py kept from the checker; ci.yml dropped; _stage writing the original too;
  diff instruction dropped; a stale `.new` never overwritten (C7); the staged `.new` carrying the
  local bytes instead of the source. Probe GREEN, an equivalent mutant on this fixture: ci.yml
  compared against CI_YML instead of expected_ci (identical when no test anchor exists). Spot: in the
  scratch adopter with all 18 targets plus block line 3 edited, `--upgrade` staged exactly 19 `.new`
  files (ci.yml, 2 hooks, bin/af, 10 af_lib, 4 managed docs, CLAUDE.md), every original
  byte-identical to the pre-run snapshot, no seed staged. Security (named, not breaking): Trust-
  boundary validation — _stage/_install write through a symlink planted at the destination (plan
  security-3, accepted with reason). untested essentials: _upgrade against a graduated ci.yml (the
  test-anchor form expected_ci returns).
- R6: test_managed_docs genuinely asserts the must, including the `--upgrade` half that was pinned on
  one doc at b425566: all four MANAGED_DOCS are edited and each `.new == managed_body(source)`, each
  diff line and each untouched original asserted. Probes RED (11): `_managed_pairs(root)[:1]` in
  _upgrade; span strip disabled (byte copy ships F-017); the differ branch overwriting an edited doc;
  --upgrade never staging managed docs; DOC_FOOTPRINT off the gate tuple; _upgrade ignoring the
  self-hosting predicate (stages `.new` into the source tree); the fail-closed marker check removed;
  spec-format dropped from MANAGED_DOCS; identical copies not counted; FRAMEWORK_SPAN keeping the
  span's trailing blank line (`\n\n\n`); _managed_pairs reading the adopter's own copy as source.
  Spot: the four installed copies carry 0 `af:framework` markers and no F-NNN/tests//skills//agents//
  byte-cap text. Code quality (named, not breaking): Fail fast and loud — managed_body's RuntimeError
  does not name which doc failed (the caller loops over four); One source of truth — the
  `af:framework` literal lives in three places in init.py (FRAMEWORK_SPAN, the findall, the `in body`
  check); Naming as compression — SRC_DOCS is used only through `.parent` (the plan's pinned seam
  name; SRC_ROOT would say what it is). untested essentials: an unreadable source doc (raw OSError);
  the SRC_DOCS-missing RuntimeError fires after steps 1–8 have written on a fresh repo, so
  run_init's docstring "refusals raise RuntimeError with nothing written" overclaims for that path
  (adoption.md step 9 states it correctly as an `error:` mid-run, verified verbatim).
- R7: test_seeded_docs genuinely asserts the must (seed-name oracle = the repo's own docs/lenses
  listing). Probes RED (13): last starter never seeded; reset_specifics made the identity; rule 11
  kept; rule 10 dropped; ANTIPATTERNS byte-copied; no ANTIPATTERNS seed; the head dropped; seeds
  routed through _install (edits reported as differing); seeds staged by --upgrade; seeds overwriting
  edits; only the first fact reset; reset dropping the section heading; _docs skipped on --upgrade.
  Spot: the installed security.md's three specifics all read `<fill at the first /af:plan>`; the
  installed ANTIPATTERNS carries exactly `## 8.`, `## 9.`, `## 10.`. Code quality (named, not
  breaking; still open at 93a0ed1, init.py unchanged since PR #80): Fail fast and loud —
  adopter_antipatterns never fails closed, so a source ANTIPATTERNS that loses or renumbers 8–10
  would ship a head-only seed silently (today the framework's own test_seeded_docs pins three
  headings against the real source, so such a change is red here before it ships — the gap is in
  the function, not in what shipped); Illegal states unrepresentable — `^- (.+?): ` needs a space
  after the colon, so `- fact:` with an empty value is dropped, not reset. Both belong to the
  F-005 evolution the Commit-1 notes already name. untested essentials: those two edges.
- R8: test_claude_block_routes_by_intent genuinely asserts the must: each route is pinned as one
  intent→target substring, every `/af:<name>` resolves to commands/, neither /af:init nor
  /af:kickoff is named, and the adoption.md quote == CLAUDE_BLOCK. Probes RED (12): "never a bare
  edit" dropped; "(evolve)" dropped in code AND doc together; the queued route changed to /af:plan in
  code AND doc; the new-capability route changed to /af:build in code AND doc; the block naming
  /af:init in code AND doc; _upgrade_claude writing CLAUDE.md; window end dropped (team notes eaten);
  discovery state check dropped; trailing-blank trim removed; _upgrade_claude never called;
  prose-marker skip line dropped; identical-block compare inverted. Probe GREEN, an edge outside
  the must's single-block case: _replace_block choosing the LAST marker heading (differs only with
  two `## ` marker headings). Spot: CLAUDE.md.new differed from CLAUDE.md in exactly the edited
  block line. Code quality (named, not breaking): Illegal states unrepresentable — _replace_block
  returns None for two outcomes (no block / already current) and _upgrade_claude re-derives which.
  untested essentials: two `## ` marker headings.
- R9 (manual): human confirmed — "Confirmed — legs (a)–(f) PASS". Cross-checked read-only:
  /Users/tomas/code/af-ckpt-f005 is at e64bd49 with CLAUDE.md and docs/CODE_QUALITY.md modified and
  CLAUDE.md.new + docs/CODE_QUALITY.md.new present, as leg (f) records; its log carries the adoption
  commit 90c2b6f and the F-002 spec/plan/build/review commits legs (b)–(e) name. The structural pin
  test_no_plugin_root_doc_reads is green and RED against: a plugin-root docs read added to
  skills/planning/SKILL.md; `ANTIPATTERNS 7` cited in agents/critic.md; a docs/ path outside the
  footprint named in agents/critic.md. The transcript grep is the human's relayed evidence and was
  not re-run.
- docs: docs/adoption.md checked against behavior as implemented, by running it: the 11-step table
  (step 2's hooks and exact config command; step 8's `did: vendored checker (11 copied, 0
  identical)` protocol line; step 9's `did: managed docs (4 copied, 0 identical)`, `did: seeded docs
  (15 written, 0 present)`, the `skip: docs (target is the checker's own source tree)` self-hosting
  line and the `error: <repo>/docs missing — run af init from the plugin's bin/af (its docs/ is the
  source)` line, all observed verbatim from the scratch copy's bin/af; step 10's staging list,
  `CLAUDE.md.new` window and prose-marker skip; step 11's probe set and `pre-commit hook fired
  clean`), the greenfield/brownfield walkthroughs, the vendoring + upgrade contract (19 `.new`
  files, originals untouched, seeds never staged), the "adopter from before the docs step" paragraph
  (both outcomes observed), §Self-verified activation (missing / not-executable hook, bin/af,
  each doc by name), the doc-class table (ls, marker and reference greps, specifics reset, headings
  8–10), the footprint paragraph (gate.FRAMEWORK_FOOTPRINT = the five + DOC_FOOTPRINT; gates.md row
  pinned by R6), the probe's limit, and the quoted block (== CLAUDE_BLOCK, pinned by R8). All true
  as implemented. The discovery/graduation sections are F-020/F-024's and were checked only where
  R4's discovery case reaches them.
- existence ≠ activation: in the worktree `./bin/af status` → `hooks: wired`, `.githooks/pre-commit`
  and `.githooks/pre-push` run directly → `af check: ok (25 features, fast+changed)`, exit 0; in the
  scratch adopter self-verify executed the installed pre-commit (`fired clean`) and the adoption
  commit passed through it. The adopter-side activation from a GitHub-source install is leg (a)'s
  self-verify and leg (e)'s local CI run, relayed as R9. Nothing is credited on file presence alone.
- plan review: `## Review` ends `outcome: converged (round 2)`; round 2's inline verdicts (critic and
  simplicity shippable-once-fixed, advocate qualified yes, code-quality, security and testing
  shippable) are all in their accepting sets; no `## Review`-less plan, no converged-over-reject.
  Named note (unchanged from the Opus reviews, still true at 93a0ed1): the C7/A1/simplicity-3
  acceptance is present in §D8, but §D8 still says deletion (a) was "DELETED in Commit 1" and
  protect-set item 11 says "(a) and (c) really happen", while the `note: ci.yml lacks the
  af-trace-check step` branch is kept in init.py (F-020's test asserts it). LOG 2026-10-11's
  correction line records the kept branch; the plan text itself was never amended.
- lenses (no `lenses:` field; `./bin/af spec lenses F-005` → code-quality, security, simplicity,
  testing, each `project default`, each doc loaded). code-quality Code-time: init.py (1035 lines) and
  tests/test_init.py (713 lines) reviewed whole, not from fragments; the named concepts are in R6,
  R7, R8 above plus Duplication over wrong abstraction — _docs' seeded-write loop repeats _install's
  mkdir/write tail. security (Plan-time only, no Code-time section): subprocess calls use argv
  lists, the adopter CI token is `contents: read`, no secrets touch code or output, the R5 symlink
  note. simplicity (Plan-time only): the deletion-(a) divergence above; LOC 3398/3400. testing
  Code-time: "a test that cannot fail … still passes with the function body replaced" — no owned
  node is in that state at 93a0ed1 (80 of 85 probes RED; the 5 GREEN are outside their must or
  equivalent mutants, each named above); every node is named as the spec line it proves and runs
  on tmp_path repos.
- platforms: no `platforms:` field — no platform doc applies.
- notes: `./bin/af check --all --strict` ok at 93a0ed1 (25 features, all+strict); full suite 215
  passed on the scratch copy. Mutation ledger (own nodes + the R9 pin): 85 probes, 80 RED, 5 GREEN
  (R1 hook-body, R2 skip-branch, R4 bin/af-missing wording, R5 CI_YML-equivalent, R8 last-marker
  edge) — none breaks a must. The three test-only fixes since PR #80 (f7498b2, b425566, 93a0ed1)
  closed every "every X pinned on one element" gap the earlier reviews named; the code itself was
  never wrong. Open, for a later F-005 evolution (not blocking): adopter_antipatterns fail-closed,
  reset_specifics on `- fact:`, the three-home `af:framework` literal, SRC_DOCS's name, the seeded
  loop's duplicated write tail, managed_body's unnamed doc. For F-023: tests/test_lenses.py's
  docstring SyntaxWarning (invalid escape) is still emitted on every run.
- 2026-10-21 [decision] Evolution R10–R13, the statusLine bar — the human's own Ideas line DX (7) (the Ideas head since groom PR #93, with the human's sandbox constraint line beside it) adopted into F-005, the feature that owns af init. The human's four choices at the spec interview (2026-10-21): (1) the bar is an af statusline subcommand of the vendored checker, so the settings command is project-relative ('./bin/af statusline') and travels into any sandbox or container — a departure from the idea line's plugin hooks/ dir, whose install path differs per machine and inside sbx; (2) opt-in by flag, af init --statusline, with a one-line hint from plain af init and never a prompt (af init runs in hooks and CI); (3) the rate-limit segment shows USED percent ('5h:18% 7d:63% used'), the payload's own field, instead of the 2026-09-13 remaining form; (4) ux-usability added to the project default lenses for the bar's readability rules. Status stays shipped through the evolve loop; the verifier re-reviews R1–R13 at /af:done, no flip.
