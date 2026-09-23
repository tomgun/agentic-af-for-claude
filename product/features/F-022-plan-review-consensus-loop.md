---
id: "F-022"
title: "Plan-review consensus loop"
status: "backlog"
parent: null
blocked: null
personas: ["maintainer"]
owns:
  code: ["commands/plan.md", "skills/planning/SKILL.md"]
  tests: ["tests/test_plan_command.py"]
  docs: ["docs/workflow.md"]
requirements:
  - id: "R1"
    must: "skills/planning/SKILL.md defines the consensus loop: CONVERGED holds when every reviewer verdict is in its accepting set (critic and specialists shippable or shippable-once-fixed, advocate yes or qualified yes) AND no blocker-severity finding is disposed as rejected or deferred; a round that raised a blocker or a contested finding is never the converging round (one fresh audit round follows and its verdicts settle the contest); a round in which the planner accepted zero new findings ends the loop (no-progress stop: converged if the verdicts accept, escalated otherwise); a reviewer output lacking its literal verdict line counts as reject -- pytest pins the strings; whether a real run obeys them is checkpoint and verifier territory"
    test: "python3 -m pytest tests/test_plan_command.py::test_consensus_loop_contract -q"
  - id: "R2"
    must: "commands/plan.md documents --rounds N with default 3 and a hard ceiling of 5, skills/planning/SKILL.md re-spawns every reviewer fresh each round with all prior ## Review rounds carried in the plan file and audited for honest dispositions (finding IDs from round 2 on prefixed r<N>), and a reject or no verdict still standing at the cap sets blocked: naming the standing finding IDs with no planner override; no max-2-rounds, never-a-round-3 or round-2 cap wording remains in CLAUDE.md, commands/, skills/ or docs/ -- pytest greps the surfaces"
    test: "python3 -m pytest tests/test_plan_command.py::test_round_cap_and_escalation -q"
  - id: "R3"
    must: "the ## Review contract in skills/planning/SKILL.md ends with exactly one line, outcome: converged (round N) or outcome: escalated (round N), and commands/build.md precondition 3 requires that line in place of at-least-one-round-recorded -- pytest pins both surfaces as content; a real refusal is checkpoint territory"
    test: "python3 -m pytest tests/test_plan_command.py::test_review_outcome_line -q"
  - id: "R4"
    must: "a real /af:plan run whose round 1 raises a blocker or contested finding shows round-2 reviewers re-spawned fresh and auditing the round-1 dispositions, the plan closing with an outcome: line, and /af:build refusing a plan file that lacks the line -- recorded as a dated Notes entry with the plan path"
    manual: true
---
## Why

The /af:plan panel is two hand-written steps, not a loop: round 2 fires only on a blocker or contested finding, the cap is prose (max 2 rounds, never a round 3) and nothing defines agreement, so termination is by cap rather than consensus. A plan that still divides the reviewers after two rounds is either forced into blocked: or settled by planner judgment, and a plan whose round 2 raised a fresh blocker has no audit round at all. The loop needs a stated convergence test, a bounded number of rounds, a stop when a round makes no progress, a fail-closed rule for a reviewer that returns no verdict, and one closing line the build step can check. Predecessor evidence (era-bound, v0.5x-v0.7): its autonomous convergence rule was all-of (critic zero high-confidence concerns, no expert high-severity finding, at least two iterations), parse failure = not converged, max 3 iterations then ESCALATED; typical plans took 1-3 rounds, 4-5 in ping-pong cases; proceed-with-caveats was banned as a soft approval. This feature generalises F-009 R4 in place (coordinated cross-feature edit, F-016 precedent) and prepares the panel for F-023's specialist reviewers, whose verdicts join the same convergence test.

## Notes / decisions

- 2026-09-23 seeded at /af:spec

## Acceptance review

(pending — written by the verifier at /af:done)
