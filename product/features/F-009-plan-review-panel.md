---
id: F-009
title: Plan review panel (/af:plan)
status: in-progress
parent: null
blocked: null
personas: [maintainer, product-owner]
owns:
  code: [commands/plan.md, agents/critic.md, agents/advocate.md, skills/planning/]
  tests: [tests/test_plan_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "commands/plan.md instructs saving the draft to product/plans/F-NNN-plan.md BEFORE any panel spawn (plans are git-tracked artifacts, never conversation state), and skills/planning/ carries the plan template with the ## Design / ## Tests / ## Commits / ## Review section set — pytest asserts the save-before-panel ordering in the router text and the template sections; that a session actually saves first is checkpoint-proven and verifier-checked, never a pytest claim"
    test: "python3 -m pytest tests/test_plan_command.py::test_plan_saved_before_review -q"
  - id: R2
    must: "agents/critic.md and agents/advocate.md exist as fresh-context subagent definitions whose stated required inputs are exactly the plan, the feature file, VISION.md, and ANTIPATTERNS.md, and the router instructs spawning both in parallel — content-asserted by pytest; actual fresh-parallel spawning is activation-checkpoint evidence"
    test: "python3 -m pytest tests/test_plan_command.py::test_panel_fresh_context_inputs -q"
  - id: R3
    must: "the synthesis rule — accept findings, judge fixes, preserve intent; every accepted fix states what it replaces or defers — is carried verbatim in skills/planning/ and required of every revision; pytest pins the rule text, and whether a real synthesis followed it is owned by the verifier and human merge review"
    test: "python3 -m pytest tests/test_plan_command.py::test_synthesis_rule -q"
  - id: R4
    must: "the ## Review section contract (findings-disposition table, per-reviewer verdicts, max 2 rounds) is pinned in skills/planning/ and pytest-asserted as content; round-cap compliance in real plans is verifier-owned"
    test: "python3 -m pytest tests/test_plan_command.py::test_review_section_and_round_cap -q"
  - id: R5
    must: "--panel <personas> extends the panel with additional reviewer personas via the router's argument handling, default panel stays critic + advocate — pytest asserts the router documents the flag; no persona-consumption machinery ships (founding decision: optional fields earn machinery via retro evidence), and both surfaces land within CI budgets (commands <=12, skills <=8, asserted as deltas never a global pass)"
    test: "python3 -m pytest tests/test_plan_command.py::test_optional_panel_personas -q"
---
## Why

Dialectical plan review is one of the few things the old repo's empirical record says worked —
kept exactly: fresh-context critic + advocate, synthesized under a rule that guards against
review-fix accretion (the pattern that killed the old framework, caught happening to the founding
plan itself in round 2).

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-004 + cap 7
  (Adversarial Plan Review; DRAFT/APPROVED sentinel files dropped).
- 2026-08-24 [Discovered] spec evolved at /af:spec against repo reality: seeded R1-R5 pointed pytest at LLM behavior (parallel spawning, synthesis quality, round caps) — dishonest tests; reworded per the F-008 split: pytest pins content tripwires and structure, the activation checkpoint proves firing, verifier + human own content truth
- 2026-08-24 [Discovered] zero-backend decision: /af:plan ships as markdown surfaces only (thin router + agents/critic.md + agents/advocate.md + skills/planning/) — no af plan subcommand; save-before-review is inherently LLM-ordered behavior a scaffold cannot enforce, and LOC headroom (1932/3000 before F-009) is preserved for F-011/F-012 backends
- 2026-08-24 [Discovered] budget deltas after F-009: commands 3/12, skills 2/8; agents/ carries no CI cap (F-007 C7 precedent: census in tests, never an invented budget)
- 2026-08-24 [Discovered] self-hosting ratchet extension (panel C10 — spec-visible, not plan-only): from F-009-shipped onward framework plans are made via /af:plan, F-010's plan is the first mandatory in-repo use; NFR-NNN routing widened with plan filename product/plans/NFR-NNN-plan.md (C4, scheme verified real via NFR-001)
- 2026-08-24 [Discovered] --panel runtime half is best-effort until first real use (panel C2): the activation checkpoint proves the default panel fires, not the persona extension — first real --panel use is its activation proof, to be recorded here when it happens
- 2026-08-25 [Discovered] activation checkpoint passed in a fresh session (2026-08-25): /af:plan loaded from the plugin (router -> planning skill) against a scratch repo's own F-001 (af init-seeded); draft saved to the scratch repo's product/plans/ before any spawn, af check relayed verbatim after every write; plugin agents/ resolved as real subagent types (af:critic, af:advocate — general-purpose fallback not needed), spawned in parallel with exactly the four inputs; round 2 legitimately triggered by a contested finding (C5 status flip vs advocate protect set), reviewers re-spawned fresh, round-1 dispositions audited honest, contest resolved (advocate endorsed the override), full disposition table C1-C13/A1-A13, no round 3; verdicts shippable-once-fixed + qualified yes, fixes applied in final synthesis; --panel excluded per contract; one adoption gap observed: af init scaffolds neither product/VISION.md nor docs/ANTIPATTERNS.md, both required panel inputs — seeded manually in the scratch repo

## Acceptance review

(pending — written by the verifier at /af:done)
