# Agentic AF for Claude

A product-management-for-agents framework, Claude Code–first: plan and track features with
detailed, machine-checkable requirements, and keep tests, code, and documentation in sync with
the specs. Packaged as a Claude Code plugin plus one small deterministic checker (`af`).

**Shipped means code, tests, and docs all match the spec** — a gate enforces the mechanical
half (linkage, co-change, requirement tests), a verifier subagent and the human merge own
content truth.

Status: **Phase 5 (hardening) underway — 16 features shipped**: checker, gates, status,
init/adoption, plugin packaging, the loop commands `/af:spec` → `/af:plan` → `/af:build` →
`/af:done` plus `/af:groom`, autonomy (`/af:auto` + CI mode), and the learning loop
(`/af:retro`), each activation-proven in fresh plugin sessions. Remaining Phase 5 items
(budget audit, v1.0 tag at ≤20 features) are not yet spec'd. See
`product/plans/2026-08-founding-plan.md` for the
full architecture, the multi-agent review record, and the build phases; `product/VISION.md`
for values; `docs/ANTIPATTERNS.md` for the empirically earned hard rules; `docs/workflow.md`
for the loop commands' user-facing doc; `product/BACKLOG.md` for what's next.

## Install

In any Claude Code session (the repo is its own marketplace — no external
infrastructure):

```
/plugin marketplace add tomgun/agentic-af-for-claude
/plugin install af@agentic-af
```

Then, in the repo you want to adopt it in, run `/af:init` — it scaffolds
`product/`, vendors the `af` checker into `./bin/af`, and wires the gates.
From there the loop is `/af:spec` → `/af:plan` → `/af:build` → `/af:done`,
with `/af:groom` for the backlog. Details: [docs/plugin.md](docs/plugin.md)
(install, what the plugin bundles) and [docs/adoption.md](docs/adoption.md)
(what `af init` does to your repo).

Predecessor: [`agentic-framework`](https://github.com/tomgun/agentic-framework) (multitool;
paused — see its `CONTINUATION.md` for how development there resumes) — this rebuild distills
its specs and lessons; see the founding plan for why.
