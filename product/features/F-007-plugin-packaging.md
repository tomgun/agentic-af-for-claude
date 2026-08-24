---
id: F-007
title: Plugin packaging
status: in-progress
parent: null
blocked: null
personas: [adopter, maintainer]
owns:
  code: [.claude-plugin/, commands/]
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

## Acceptance review

(pending — written by the verifier at /af:done)
