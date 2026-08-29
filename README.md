# Agentic AF for Claude

A product-management-for-agents framework, Claude Code–first: plan and track features with
detailed, machine-checkable requirements, and keep tests, code, and documentation in sync with
the specs. Packaged as a Claude Code plugin plus one small deterministic checker (`af`).

**Shipped means code, tests, and docs all match the spec** — a gate enforces the mechanical
half (linkage, co-change, requirement tests), a verifier subagent and the human merge own
content truth.

Status: **Phase 3 complete — the full loop shipped** (13 features: checker, gates, status,
init/adoption, plugin packaging, and the loop commands `/af:spec` → `/af:plan` → `/af:build` →
`/af:done` plus `/af:groom`, each activation-proven in fresh plugin sessions). Phase 4
(autonomy: `/af:auto` + CI mode) is next. See `product/plans/2026-08-founding-plan.md` for the
full architecture, the multi-agent review record, and the build phases; `product/VISION.md`
for values; `docs/ANTIPATTERNS.md` for the empirically earned hard rules; `docs/workflow.md`
for the loop commands' user-facing doc; `product/BACKLOG.md` for what's next.

Predecessor: [`agentic-framework`](https://github.com/tomgun/agentic-framework) (multitool;
paused — see its `CONTINUATION.md` for how development there resumes) — this rebuild distills
its specs and lessons; see the founding plan for why.
