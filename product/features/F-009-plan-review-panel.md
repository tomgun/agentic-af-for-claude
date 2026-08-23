---
id: F-009
title: Plan review panel (/af:plan)
status: backlog
parent: null
blocked: null
personas: [maintainer, product-owner]
owns:
  code: [commands/plan.md, agents/critic.md, agents/advocate.md, skills/planning/]
  tests: [tests/test_plan_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:plan saves the draft plan to product/plans/ before any review runs — plans are git-tracked artifacts, not conversation state"
    test: "python3 -m pytest tests/test_plan_command.py::test_plan_saved_before_review -q"
  - id: R2
    must: "Critic and advocate subagents are spawned in parallel with fresh context, given the plan, the feature file, VISION.md, and ANTIPATTERNS.md"
    test: "python3 -m pytest tests/test_plan_command.py::test_panel_fresh_context_inputs -q"
  - id: R3
    must: "Synthesis follows the rule 'accept findings, judge fixes, preserve intent': every revision states which findings were accepted and what each accepted fix replaces or defers"
    test: "python3 -m pytest tests/test_plan_command.py::test_synthesis_rule -q"
  - id: R4
    must: "The reviewed plan gains a ## Review section with a findings-disposition table; review is capped at 2 rounds"
    test: "python3 -m pytest tests/test_plan_command.py::test_review_section_and_round_cap -q"
  - id: R5
    must: "--panel <personas> optionally extends the panel with additional reviewer personas"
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

## Acceptance review

(pending — written by the verifier at /af:done)
