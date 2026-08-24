---
id: F-007
title: Plugin packaging
status: backlog
parent: null
blocked: null
personas: [adopter, maintainer]
owns:
  code: [.claude-plugin/plugin.json, commands/, skills/]
  tests: [tests/test_plugin.py]
  docs: [docs/plugin.md]
requirements:
  - id: R1
    must: "The plugin is installable directly from the GitHub repo via claude plugin install (marketplace deferred)"
    test: "python3 -m pytest tests/test_plugin.py::test_installable_from_repo -q"
  - id: R2
    must: "The plugin bundles 8 commands, at most 8 skills, 3 agents (critic, advocate, verifier), and 2 hooks — budget counts are checked"
    test: "python3 -m pytest tests/test_plugin.py::test_bundle_budgets -q"
  - id: R3
    must: "/context in a fresh session shows near-zero framework overhead (skill descriptions only)"
    manual: true
  - id: R4
    must: "A teammate cloning an adopting repo is onboarded automatically via the repo's .claude/settings.json plugin reference on clone + trust"
    manual: true
  - id: R5
    must: "Adoption wiring deferred from F-005 lands here: af init references the plugin in .claude/settings.json, and involvement-mode presets are init presets"
    manual: true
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

## Acceptance review

(pending — written by the verifier at /af:done)
