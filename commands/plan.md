---
description: Draft an implementation plan for F-NNN, save it to product/plans/ before any review, then run the fresh-context critic + advocate panel as a consensus loop (default 3 rounds) and synthesize under the planning skill's rule
---

Route by argument. Plans are git-tracked artifacts, never conversation state.

1. `F-NNN`/`NFR-NNN` argument → load the `planning` skill and follow it. The
   plan file is `product/plans/F-NNN-plan.md` (`NFR-NNN-plan.md` for NFRs).
   Unknown ID → stop and ask; never invent a feature.
2. Specialist reviewers are the effective set (`./bin/af spec lenses <ID>`:
   project defaults for code-owning features plus the file's additions minus
   its reasoned drops) — one `specialist` per effective lens joins the panel
   alongside critic + advocate (the default panel), never replacing them;
   there is no flag. See the skill.
3. `--rounds N` after the ID (default 3, 1 ≤ N ≤ 5) → same flow with the
   round cap set to N. N missing, non-integer or
   outside 1–5 → stop: `--rounds takes an integer from 1 to 5`. `--rounds 1`:
   any blocker or contest in round 1 escalates, even if applied — clean
   first round or blocked.

Hard lines:
- SAVE the draft plan to product/plans/ BEFORE spawning any reviewer — a plan
  living only in the session is how approved plans got lost (ANTIPATTERNS 6).
- Spawn the critic and advocate subagents IN PARALLEL (one message, all
  calls — the specialists included), each with fresh context and
  exactly five inputs: the plan file, the feature file, product/VISION.md,
  docs/ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, plus
  `docs/domain/<platform>.md` per matched `platforms:` entry — nothing else;
  each specialist additionally receives its own `docs/lenses/<slug>.md`.
- Default 3 rounds, `--rounds N` ≤ 5, never more than 5 rounds; the skill's
  convergence test ends the loop early; a reject/no still standing at the cap
  sets `blocked:` on the feature naming the standing finding IDs — no planner
  override.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- After any write run `./bin/af check --fast --changed`; relay findings
  VERBATIM.
