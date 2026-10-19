---
summary: "The af Claude Code plugin (F-007): install from the repo, what it bundles, teammate onboarding truth, dogfooding, involvement-mode presets"
---

# The `af` plugin

The framework IS a Claude Code plugin: this repo's root is the plugin source.
`.claude-plugin/plugin.json` is the manifest; hooks are picked up by the
plugin loader's own default-location convention (`hooks/hooks.json` at the
plugin root) — `plugin.json` does NOT also declare a `hooks` key, since the
platform now rejects that as a duplicate load of the same file (2026-08-29
LOG; `manifest.hooks` is for *additional* hook files only).
`.claude-plugin/marketplace.json` is a self-referencing
marketplace (`agentic-af`) listing this repo as its single plugin — so the
install needs no external infrastructure.

## Install (from the GitHub repo — the whole procedure)

```
/plugin marketplace add tomgun/agentic-af-for-claude
/plugin install af@agentic-af
```

There is no direct `claude plugin install <repo>`; a repo installs only as a
marketplace, which is why the self-referencing manifest exists. A public
marketplace listing is deferred (re-entry: alongside PyPI when a second external
adopter exists — `product/BACKLOG.md` Ideas).

## What the plugin bundles

| Surface | Roster (pinned to the repo by tests/test_plugin.py::test_bundle_roster_derived) |
|---|---|
| Commands | `/af:auto`, `/af:build`, `/af:done`, `/af:groom`, `/af:init`, `/af:kickoff`, `/af:plan`, `/af:retro`, `/af:spec` |
| Agents | `advocate`, `auto-reviewer`, `critic`, `specialist`, `verifier` |
| Skills | `completing`, `implementing`, `kickoff`, `planning`, `spec-writing` |
| Hooks | `SessionStart` → `session_start.sh`, `PreToolUse` → `pretool_guard.sh` |

Only commands whose backend exists ship (dead references are forbidden):
`/af:init` wraps the F-005 `af init`, run from the installed plugin as
`"${CLAUDE_PLUGIN_ROOT}"/bin/af init` — the plugin ships `bin/af` + `af_lib/`,
and init vendors them into the adopting repo. `/af:spec` wraps the F-008
`af spec` backend via the adopting repo's vendored `bin/af`. `/af:plan` is
pure orchestration knowledge — zero backend by design (F-009's zero-backend
decision; see docs/workflow.md — the loop commands' user-facing doc). Budgets
are CI-enforced by `af check`; the limits live in `af_lib/checks.py`'s `MAX_*`
constants and are restated only on CLAUDE.md's pinned Budgets line;
agents are census-reported only — no agents cap exists in CI (census lives in
tests; a cap was deliberately never invented — F-007 C7 precedent).

## Teammate onboarding — the honest claim

An adopting repo's checked-in `.claude/settings.json` carries:

```json
{
  "extraKnownMarketplaces": { "agentic-af": { "source": { "source": "github", "repo": "tomgun/agentic-af-for-claude" } } },
  "enabledPlugins": { "af@agentic-af": true }
}
```

(`af init` writes both entries — merge-safe, entry-level, never overwriting an
unparseable file, and never re-enabling an explicit `"af@agentic-af": false`.)

On clone + trust, Claude Code registers the marketplace automatically and
surfaces the one-step install of the declared plugin. It does **not** silently
auto-install — the truthful description is *registered intent + one
confirmation*, not "automatic". Claiming more would be wiring theater.

## Dogfooding (this repo)

This repo enables its own working copy as the plugin: `.claude/settings.json`
uses the local-directory marketplace source
(`{"source": {"source": "directory", "path": "./"}}` — the source value must be
an object; a bare path string is rejected by the settings schema and the
marketplace silently skipped) and enables `af@agentic-af`.
Plugin-file edits are picked up with `/reload-plugins`. The hooks are
registered ONLY through the plugin (`hooks/hooks.json`,
`"${CLAUDE_PLUGIN_ROOT}"/hooks/<script>`) — see docs/hooks.md for the
single-registration invariant, and docs/status.md for what the `hooks:`
dashboard line can and cannot prove after this move.

GitHub-source installs copy the whole repo as the plugin (product/, tests/ ride
along) — accepted for v1; slimming the source is a concern for the deferred
public marketplace listing.

## Involvement-mode presets (ADR-002 spectrum)

`af init --mode <preset>` records the preset in `product/af.json`
(`{"mode": …}`; absent = tech-lead; the gate validates the key, F-013 consumes it):

| Preset | Human involvement |
|---|---|
| `tech-lead` | default — human reviews plans and merges; agent builds |
| `visionary` | human sets direction and accepts; agent plans/builds within the loop |
| `autonomous` | `/af:auto`-driven queue work; human merges (shipped ≠ accepted always holds) |

## Context economics (R3)

A fresh session should show near-zero framework overhead in `/context`: skill
descriptions only once skills exist, one thin command body, hook metadata.
Audit with `/plugin details af`. Command bodies stay thin routers by design —
knowledge lives in files loaded just-in-time, never inlined into every session.
