---
id: "F-022"
title: "Plan-review consensus loop"
status: "in-progress"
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
- 2026-09-23 [Discovered] plan stricter than spec text in three places, kept deliberately (r2C5/r2A4): convergence test has a third clause (c) no blocker is open, beyond R1's two; the no-progress stop is escalate-only (a full ruling panel that accepted nothing new fails the test by construction — R1's 'converged if the verdicts accept' branch is unreachable), and it also requires that no prior disposition changed; /af:build precondition 3 requires the literal outcome: converged, not merely an outcome: line as R3 reads
- 2026-09-23 [Discovered] follow-up for F-008: af spec evolve has only --discovered, no --decision flag — F-009's 2026-09-23 [Decision] Notes line for the coordinated R4 edit was hand-written like F-016's 2026-09-01 precedent (commit 4b3d2b8); a --decision writer would keep such lines backend-written
- 2026-09-24 [Discovered] activation checkpoint (plan Commits 3) passed 2026-09-24 — blocker path by mutation probe in scratch repo af-ckpt-c: F-002 draft plan carried an advisory commit-msg gate (ANTIPATTERNS 1); round 1 critic C1 + advocate A1 blockers, accepted and applied, not converged: blocker; round 2 fresh critic + advocate with the audit sentence, r2C1/r2A1 withdraw C1, r2C2/r2A2 withdraw A1, r2C3/r2A3 rule the C7 contest, closed outcome: converged (round 2); build refusal: /af:build F-023 refused product/plans/F-023-plan.md with its outcome line stripped in an uncommitted edit (precondition 3), edit reverted
- 2026-09-24 [Discovered] checkpoint evidence: the af-ckpt-c scratch repo and its F-002 plan were deleted the same day, before the shipped flip; the surviving firsthand record is the scratch session transcript (Claude Code project transcripts for af-ckpt-c, session 1dd8b850, 2026-09-24 16:46–17:03Z) — F-023's plan path above still resolves

## Acceptance review

(pending — written by the verifier at /af:done)
