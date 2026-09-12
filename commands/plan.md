---
description: Draft an implementation plan for F-NNN, save it to product/plans/ before any review, then run the fresh-context critic + advocate panel and synthesize under the planning skill's rule
---

Route by argument. Plans are git-tracked artifacts, never conversation state.

1. `F-NNN`/`NFR-NNN` argument → load the `planning` skill and follow it. The
   plan file is `product/plans/F-NNN-plan.md` (`NFR-NNN-plan.md` for NFRs).
   Unknown ID → stop and ask; never invent a feature.
2. `--panel <personas>` after the ID → same flow; each named persona joins the
   panel as an additional reviewer alongside critic + advocate (the default
   panel), never replacing them. See the skill's persona-reviewer contract.

Hard lines:
- SAVE the draft plan to product/plans/ BEFORE spawning any reviewer — a plan
  living only in the session is how approved plans got lost (ANTIPATTERNS 6).
- Spawn the critic and advocate subagents IN PARALLEL (one message, both
  calls), each with fresh context and exactly five inputs: the plan file, the
  feature file, product/VISION.md, docs/ANTIPATTERNS.md,
  docs/ARCHITECTURE_PRINCIPLES.md, plus `docs/domain/<platform>.md` per
  matched `platforms:` entry — nothing else.
- Max 2 rounds; a standing reject/no verdict after round 2 sets `blocked:` on
  the feature — never a round 3, never a planner override.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings
  VERBATIM.
