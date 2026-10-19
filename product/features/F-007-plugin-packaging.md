---
id: F-007
title: Plugin packaging
status: shipped
parent: null
blocked: null
personas: [adopter, maintainer]
owns:
  code: [.claude-plugin/, commands/init.md]
  tests: [tests/test_plugin.py]
  docs: [docs/plugin.md]
requirements:
  - id: R1
    must: "The plugin is installable from the GitHub repo with no external marketplace: the repo carries .claude-plugin/plugin.json plus a self-referencing .claude-plugin/marketplace.json (source ./), so /plugin marketplace add <owner>/<repo> + /plugin install af@agentic-af is the whole install; manifests are structurally valid and cross-consistent (names, referenced paths exist)"
    test: "python3 -m pytest tests/test_plugin.py::test_installable_from_repo -q"
  - id: R2
    must: "Everything the plugin bundles is discovered from the committed tree and counted within CI budgets — commands <=12, skills <=8, hook command entries ==2; agents are census-reported only (no CI cap exists until agent files land with F-009/F-011 — asserting one would be theater); at F-007 ship time the bundle is /af:init + the 2 hooks, and the full complement (8 commands, 3 agents) lands via F-008..F-014 as the Phase-3 exit criterion, not here"
    test: "python3 -m pytest tests/test_plugin.py::test_bundle_budgets -q"
  - id: R3
    must: "/context in a fresh session shows near-zero framework overhead (skill descriptions only; command files stay thin routers)"
    manual: true
  - id: R4
    must: "A teammate cloning an adopting repo is onboarded via the checked-in .claude/settings.json (extraKnownMarketplaces + enabledPlugins): on clone + trust the marketplace registers automatically and Claude Code surfaces the one-step install of the declared plugin (platform does not silently auto-install; the honest claim is registered intent + one confirmation)"
    manual: true
  - id: R5
    must: "Adoption wiring deferred from F-005 lands here: af init writes the plugin reference (extraKnownMarketplaces + enabledPlugins) into the adopting repo's .claude/settings.json idempotently and merge-safely (existing entries preserved; an unparseable settings file is reported, never overwritten), and af init --mode <tech-lead|visionary|autonomous> records the involvement-mode preset (ADR-002 spectrum) where later consumers (F-013) read it; default tech-lead"
    test: "python3 -m pytest tests/test_plugin.py::test_init_plugin_reference_and_mode -q"
  - id: R6
    must: "This repo dogfoods its own plugin: .claude/settings.json loads the plugin from the local path (source ./), the 2 hooks are declared in exactly one place (no double-firing), and the af status wiring probe still reports hooks: wired"
    test: "python3 -m pytest tests/test_plugin.py::test_dogfood_single_hook_registration -q"
---
## Why

The framework IS a Claude Code plugin: one source of truth for commands, skills, agents, and
hooks — team-visible on every machine, nothing to keep in sync (the old 11-location instruction
drift problem is deleted, not solved). Token economics is an acceptance criterion, not a hope:
a fresh session must carry near-zero framework overhead.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-025 (Agent System &
  Instructions; Cursor/Copilot/Codex parity dropped by fixed user decision).
- 2026-08-23 R5 added by F-005's plan (findings A4/A1): the .claude/settings.json adoption
  wiring and the involvement-mode init presets are deferred from F-005 and tracked here —
  a deferral must be tracked work, not a LOG line.
- 2026-08-24 [decision] spec evolved at /af:spec against platform reality (claude-code-guide
  report): (1) there is NO direct `claude plugin install <repo>` — install requires the repo
  to be added as a marketplace, so a self-referencing .claude-plugin/marketplace.json is part
  of v1 packaging (an external/public marketplace remains deferred); R1 reworded. (2) R2's
  "bundles 8 commands, 3 agents" demanded files owned by F-008..F-014 — F-007 ships the
  container (structure, discovery, budget counting, /af:init as the only command whose backend
  exists) and the full complement is the Phase-3 exit proof; the original count lives there.
  (3) R4 reworded to what the platform actually does: settings.json registers the marketplace
  on trust but never silently auto-installs — claiming "automatic" would be wiring theater.
  (4) R5 made testable (settings-write + --mode preset recorded for F-013). (5) R6 added:
  dogfooding demands single-registration hooks (plugin hooks.json XOR settings.json — platform
  fires both if both declare them) with the wiring probe kept truthful.
- 2026-08-24 [watch] platform docs mark flat commands/*.md as legacy, preferring skills/ for
  new surface; v1 keeps the founding-plan commands/ layout (still supported) — revisit at
  /af:retro if deprecation hardens.
- 2026-08-24 [decision] panel round 1 (C1-C10/A1-A8, dispositions in the plan's ## Review):
  R2 reworded — agents census-reported, no invented CI cap (C7). "hooks: wired" is accepted
  as a knowingly weaker claim after the move (registration intent recorded; enabledPlugins
  needs one install confirmation where a settings hooks block fired on bare trust) — the
  honest limit is stated in docs/status.md, and actual firing in THIS repo is proven by the
  R6 fresh-session checkpoint BEFORE the acceptance review, never after merge (C5, C2).
- 2026-08-24 owns.code drops `skills/` (gate: in-progress features may not hold dead globs,
  and a placeholder would be a sentinel): skills ship with F-008..F-012, each owning its own
  skills/<name>/ dir; the container needs no owner until it has content.
- 2026-08-29 [Discovered] R1's "explicit hooks path, never default-location magic" is
  invalidated by current platform behavior: Claude Code auto-loads `hooks/hooks.json` from its
  default location and rejects a `manifest.hooks` entry naming that same file as a duplicate
  load ("manifest.hooks should only reference additional hook files"), observed live in this
  repo's own `/plugin` output. `.claude-plugin/plugin.json` no longer carries a `hooks` key;
  `test_installable_from_repo` now asserts its absence instead of resolving it to a file. See
  product/decisions/LOG.md 2026-08-29 for the full rationale. R1's "manifests are structurally
  valid and cross-consistent" still holds; only the explicit-path sub-claim is retired.
- 2026-08-31 [Discovered] /af:retro's first real run (2026-08-30) found two things: (1) owns.code listed the whole commands/ directory, but 7 of 8 command files are now individually owned by later features (F-008-F-014) — the resulting F-007 co-change waiver had already fired 6 times across this repo's history, the exact 'promote or demote' threshold /af:retro exists to surface; narrowed owns.code to commands/init.md, the one file F-007 actually built. (2) docs/plugin.md's bundle table was stale (missing auto.md/retro.md/agents/auto-reviewer.md, still framed as a Phase-3 projection past Phase 5) — corrected to reflect current reality.
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19, F-002 R9): docs/plugin.md's bundle table is now a names-only roster (Commands, Agents, Skills, Hooks as event → script pairs) with the 'As of' header, every count and every 'at budget (≤N)' literal removed, the Budgets prose sentence pointing at af_lib/checks.py's MAX_* constants and CLAUDE.md's pinned Budgets line, and line 75's 'The 2 hooks' unnumbered; tests/test_plugin.py gains test_bundle_roster_derived (each row pinned to commands/*.md, agents/*.md, skills/*/SKILL.md and hooks.json's command entries; a drifted row is named) and the module helper _hook_commands(), lifted from test_dogfood_single_hook_registration's walk and called by both tests

## Acceptance review

verdict: match
reviewed-sha: 6dcc41481083813f070aef74af4c4b19e571371c
date: 2026-08-24

- **R1 — pass.** Ran `python3 -m pytest tests/test_plugin.py::test_installable_from_repo -q` (passed; full suite 36 passed, `./bin/af check --all --strict` ok). Read the test and both manifests: `.claude-plugin/plugin.json` (name `af`, explicit `hooks: ./hooks/hooks.json`) and `.claude-plugin/marketplace.json` (name `agentic-af`, single plugin entry `af` with `source: "./"`). The test genuinely asserts cross-consistency, not existence theater: names match across manifests, the marketplace lists exactly this plugin, every path plugin.json names exists (hooks.json, plus `bin/af` and `af_lib/init.py` as /af:init's vendoring source), and the dogfood settings use the same `af@agentic-af` identifier — no drifted alias possible. docs/plugin.md documents exactly the two-command install and correctly states why the self-referencing marketplace exists (no direct repo install on the platform). One gap noted, non-blocking: the test pins the dogfood `extraKnownMarketplaces` key but not the directory-source object shape (`{"source": "directory", "path": "./"}`, fixed at head commit); its truth is instead carried by the R6 activation evidence below and documented in docs/plugin.md.
- **R2 — pass.** Ran `python3 -m pytest tests/test_plugin.py::test_bundle_budgets -q` (passed). The counting is real, not a mirror: the test calls `checks.check_budgets(REPO) == []` — the same function CI runs (MAX_COMMANDS=12, MAX_SKILLS=8, MAX_HOOKS=2 over a recursive `_hook_entries` walk of hooks.json, plus CLAUDE.md/LOC/features caps) — and then asserts only the deltas the counter doesn't cover: `commands/init.md` present, agents census-reported with structural nonempty-file checks and NO cap asserted (no agents budget exists in CI; none invented — matching the C7 disposition). The exact-2 hooks claim is held by `test_hooks.py::test_exactly_two_hooks` (==2) and R6's exact-set assertion, while the CI budget itself is ≤2 — consistent with the spec's framing. At ship time the bundle is /af:init + 2 hooks; docs/plugin.md's now-vs-Phase-3-exit table states this without overclaiming.
- **R3 — manual, human-verified.** Checkpoint evidence (2026-08-24, at head 6dcc414): fresh-session framework injection was ~193 chars of SessionStart context plus skill descriptions only; command files are thin routers (commands/init.md is a 15-line router with no inlined knowledge). docs/plugin.md's "Context economics" section claims exactly this and names the audit command. Not machine-reproducible; recorded as given.
- **R4 — manual, human-verified.** Checkpoint evidence: the maintainer machine's fresh session loaded the plugin via the checked-in `.claude/settings.json` (extraKnownMarketplaces + enabledPlugins) after one install confirmation; the platform did not silently auto-install. This matches the reworded honest claim — docs/plugin.md states "registered intent + one confirmation, not 'automatic'" and explicitly disclaims silent auto-install. No overclaim found in any doc. Recorded as given.
- **R5 — pass.** Ran `python3 -m pytest tests/test_plugin.py::test_init_plugin_reference_and_mode -q` (passed). Read both the test and `af_lib/init.py::_plugin_ref/_mode`: the test asserts every spec clause behaviorally — fresh write of both entries, idempotent rerun (skip, not rewrite), entry-level merge preserving sibling entries of BOTH maps plus unrelated keys, explicit `"af@agentic-af": false` respected and never flipped back, unparseable and non-object settings reported ("fix by hand") and left byte-for-byte untouched, `--mode` merges into product/af.json preserving an existing wip_limit, rerun-same-mode skips, no flag → no file written (absent = tech-lead, documented in docs/plugin.md's preset table), invalid preset rejected at argparse. Implementation matches. Co-changes verified: `af_lib/gate.py` widened af.json to optional `{"wip_limit","mode"}` with mode validated against the three presets (validation only, nothing consumes it — as planned); self_verify probes the specific enabledPlugins entry.
- **R6 — pass.** Ran `python3 -m pytest tests/test_plugin.py::test_dogfood_single_hook_registration -q` (passed). Read the test, `.claude/settings.json`, and `hooks/hooks.json`: settings carry NO hooks block (the double-fire vector the test guards from the settings direction), enable `af@agentic-af` from the local directory-source marketplace, and hooks.json declares exactly the set {session_start.sh, pretool_guard.sh}, every command via `${CLAUDE_PLUGIN_ROOT}`. `af_lib/status.py::_hooks_line` matches the plan: leg 2 conditional on hooks.json existing (adopters correctly read wired without it), leg 3 requires the specific enabledPlugins entry true. Activation (the part existence can't prove) is human-verified at head 6dcc414: fresh session showed the dashboard injected by the PLUGIN-registered SessionStart (debug log: `Hook SessionStart ("${CLAUDE_PLUGIN_ROOT}"/hooks/session_start.sh) provided additionalContext (193 chars)`), the guard labeled `["${CLAUDE_PLUGIN_ROOT}"/hooks/pretool_guard.sh]` denied `git commit --no-verify`, and the C9 probe confirmed `${CLAUDE_PLUGIN_ROOT}` expansion from a command file with a clean scratch-repo `af init` — the checkpoint ran BEFORE this review, as the plan's ordering gate demands. Honest-limits wording verified verbatim in docs/status.md ("the probe proves **registration intent**, never that the plugin loader actually ran … a knowingly weaker claim than the old settings `hooks` block") and docs/hooks.md (single-registration invariant, three-layer exactly-two enforcement). No doc overclaims "wired = firing".

R3/R4 (and R6's activation half) remain human-verified checkpoint evidence, not machine-reproduced. Final acceptance is the human merge — this verdict makes F-007 shipped, not accepted.
