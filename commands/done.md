---
description: Ship a feature — deterministic checks first with stop-on-red, a fresh-context verifier writes the ## Acceptance review the gate consumes, then a guarded shipped flip riding the feature's own PR
---

Route by argument: `F-NNN`/`NFR-NNN` required; unknown ID → stop and ask.
Load the `completing` skill and follow it. Preconditions: the feature's
status is `in-progress` (backlog = not built yet, shipped = already done —
stop and say which), and the working tree is CLEAN (`git status --porcelain`
empty) — a dirty tree makes reviewed-sha a lie.

1. `./bin/af check --all --strict` — the deterministic checks AND the
   feature's requirement tests in one command. ANY finding → relay VERBATIM
   and STOP: no verifier spawn, no flip, no fix loop here — fixing is the
   build workflow's (manual per the founding plan until F-012 ships;
   /af:build thereafter).
2. Re-verify each `manual: true` requirement with the human NOW and collect
   the outcomes verbatim. No human answer = unconfirmed — never invented,
   never skipped, never auto-confirmed.
3. Record `head=$(git rev-parse HEAD)`, then spawn the `verifier` subagent
   (fresh context) with a prompt naming: the feature file, its plan file (if
   `product/plans/<ID>-plan.md` exists), the feature's `owns` globs, the
   head SHA, and the manual-requirement outcomes verbatim.
4. Verifier ABORTED → relay its reason verbatim, no flip, re-run from step 1
   with a fresh head. `verdict: mismatch` → relay the per-requirement notes
   verbatim, commit the review as evidence (`chore(F-NNN): acceptance review
   (mismatch)`), the feature STAYS in-progress; stop.
5. `verdict: match` → freshness guard: `git rev-parse HEAD` must still equal
   the recorded head SHA AND `git status --porcelain` must list exactly ONE
   path — the feature file. Anything else = stale review: discard the flip
   and re-run from step 1 (post-review fixes force a re-run).
6. Flip `status: in-progress → shipped`; commit review + flip TOGETHER as
   ONE commit on the feature's own PR branch (`chore(F-NNN): acceptance
   review (verifier: match @ <sha>) + shipped flip`). Then
   `./bin/af check --fast --changed`; relay findings VERBATIM — any finding
   here means the flip is UNSOUND: amend or revert the flip commit and
   re-run from step 1.

Hard lines:
- The session NEVER writes or edits `verdict:` or `reviewed-sha:` — the
  verifier subagent is their only writer.
- Review + flip ride the feature's own PR — never a separate state commit,
  never a separate PR.
- Every commit in this sequence is proposed to the human for approval; the
  flip commit is never made without it. Shipped ≠ accepted — the human
  accepts by merging.
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
