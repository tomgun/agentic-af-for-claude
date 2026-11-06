---
name: completing
description: Ship a feature through /af:done — deterministic checks first, manual re-verification with the human, a fresh-context verifier as the only writer of verdict + reviewed-sha, then a guarded one-commit shipped flip — the completing knowledge behind /af:done
---

# Completing — the acceptance contract

Mechanics prove linkage and co-change (F-002/F-003); they cannot prove a
test genuinely asserts its `must:` or that docs are truthful. The verifier
pass owns that content-truth boundary; the gate consumes its verdict +
reviewed-sha at merge; the human owns acceptance. Shipped ≠ accepted — the
human accepts by merging.

## Sequence

1. **Preconditions**: the feature's status is `in-progress`; the working
   tree is CLEAN (`git status --porcelain` empty) — a dirty tree makes
   reviewed-sha a lie.
2. **Checks first**: `./bin/af check --all --strict` runs the deterministic
   checks and executes the feature's requirement tests (`manual: true`
   skipped) before anything else. ANY finding → relay VERBATIM and STOP —
   no verifier spawn, no flip. Red is a build problem; /af:done is not
   where building happens (no fix loop — that is `/af:build`'s job, the
   bounded verify-fix loop lives there, not here).
2b. **Specialist diff panel** (F-023): over the feature's effective lens
   set — `./bin/af spec lenses <ID>`, the same set the plan panel and the
   per-unit pass ran; a feature whose set is empty goes straight to step 3.
   Spawn one `specialist` subagent per effective lens (`lens: <slug>
   (project default)` or `lens: <slug> (added)` — the planning skill's label,
   from that command's row — and `target: diff`) IN PARALLEL, foreground, each with the
   feature file, the plan file, `docs/lenses/<slug>.md` and the range
   `BASE...HEAD` (`BASE` =
   `origin/main` when an `origin` remote exists, else `main`), which it
   reads itself. A missing or malformed verdict line counts as `reject`.
   Any `reject` → relay the findings VERBATIM and STOP: no manual
   re-verification, no verifier spawn, no flip, and no fix loop here (the
   kept rule — fixing is `/af:build`'s job). The panel sits before step 3
   so the human's manual re-verification is never spent on a build a
   `reject` sends back. The landing, two human routes: (i) fix by hand on
   the feature branch, `./bin/af check --all --strict` green, commit with a
   `Lens-Review:` trailer, re-run `/af:done`; (ii) record the decision —
   `./bin/af spec evolve <ID> --discovered "lens <slug> override:
   \"<Code-time line or finding text>\" — <reason>"` or `… --discovered
   "lens <slug> deferred: \"<finding text>\" — <where it lands>"` —
   committed, then re-run `/af:done`; the specialist honors the recorded
   line, so the re-run passes on that finding. A fix large enough to need
   an implementer is a re-plan item: `/af:plan` adds a `## Commits` entry,
   which gives `/af:build` a unit, and the `implementing` skill's per-unit
   lens review runs there. This panel GATES; the verifier's `Feature
   lenses:` bullet (step 4) RECORDS — the fourth commit-stage lens point.
   Model: `models.specialist.<slug>`, then `models.specialist` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
3. **Manual re-verification**: each `manual: true` requirement is re-verified
   with the human BEFORE the verifier spawn; outcomes are collected verbatim
   and passed in the spawn prompt. No human answer = unconfirmed → the
   verifier writes mismatch. Never auto-confirmed — a headless session
   (F-013 territory) without a human therefore cannot flip a feature with
   manual requirements, by design. Each requirement is one AskUserQuestion
   with options exactly `confirmed` / `not confirmed` / `cannot verify now`
   (commands/done.md step 2 carries the contract); anything but `confirmed`
   is unconfirmed.
4. **Verifier**: record `head=$(git rev-parse HEAD)`, spawn the `verifier`
   subagent fresh-context. It is the ONLY writer of `verdict:` and
   `reviewed-sha:` — the session NEVER writes or edits those lines
   (self-attestation shrunk to one writer; residual trust is the gate's
   freshness check + human merge review, the F-009 ## Review precedent).
   The verifier replaces the `## Acceptance review` section wholesale;
   on a dirty tree or SHA mismatch it writes NOTHING and aborts.
   Model: `models.verifier` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.
5. **Route by outcome**: ABORT → relay the reason verbatim, no flip, re-run
   from step 2 with a fresh head. `mismatch` → relay the per-requirement
   notes verbatim, commit the review as evidence (`chore(F-NNN): acceptance
   review (mismatch)` — a skipped or unfavorable verifier must be detectable
   in git history), the feature STAYS in-progress, stop. `match` → step 6.
6. **Freshness guard** (state-based, order-independent): `git rev-parse
   HEAD` must still equal the recorded head SHA, AND `git status
   --porcelain` must list exactly ONE path — the feature file. Anything
   else = stale review: discard the flip and re-run from step 2 (post-review
   fixes force a re-run). Honest label: the exclusion is the WHOLE feature
   file (porcelain has no section-level precision), mirroring the gate's R5
   feature-file exclusion.
7. **Flip**: `status: in-progress → shipped`, committed TOGETHER with the
   review as ONE commit on the feature's own PR branch (`chore(F-NNN):
   acceptance review (verifier: match @ <sha>) + shipped flip`) — never a
   separate state commit, never a separate PR. Then `./bin/af check --fast
   --changed`; relay findings VERBATIM — any finding after the flip commit
   means the flip is UNSOUND: amend or revert it and re-run from step 2.
8. **Push and PR**: after the human's `approve` on the review commit —
   re-run the wall at this head, push, fill the open PR for the branch
   (never a second PR) — only a same-repo PR whose head is the pushed
   commit, never one matched by branch name alone — or create one; the
   evidence block, under
   `## Evidence`, carries only: `Verified by:` (the wall's last line and the
   short SHA it ran at), `Verifier:` (verdict and reviewed-sha), manual
   outcomes verbatim, screenshots under `docs/screenshots/<ID>/` linked to
   the reviewed commit for a ux-usability feature; the evolve shape runs
   this step after its review commit; commands/done.md step 7 is the owner
   of this contract.

Every commit in this sequence is proposed to the human for approval per the
constitution; the flip commit is never made without it — as /af:build's
structured question (commands/build.md step 3: `approve` / `amend` /
`drop`); `drop` ends the route.

## What is structural, what is prose

- **Structural (F-003 gate, at merge)**: `verdict: match` required for the
  shipped flip, reviewed-sha ancestry, two-part freshness (requirements/owns
  parsed-identical + zero owned-file drift, feature file excluded),
  flip-own-features, wip limit. CI re-runs the requirement tests
  (`af check --all --strict`).
- **Prose + checkpoint + evidence (session-side)**: everything above — the
  ordering, the stop-on-red, the specialist diff panel and its stop, the
  one-writer rule, the manual protocol, the push-and-PR body. pytest pins these as content
  tripwires; the activation checkpoint proves a fresh session fires them;
  the committed review is the file evidence that the verifier actually ran
  (a skipped invocation is detectable).
- **Named residual**: post-review edits to the feature file ITSELF (e.g.
  softening a `must:`) escape both the session staleness check and the
  gate's mirror of it — accepted residual, owned by human merge review.
  Closing it with enforcement code would be the accretion pattern
  (ANTIPATTERNS 9); refused.

## Harvest variant (F-020)

`/af:done --harvest` runs the sequence above once per harvested `backlog`
feature of a graduating repo, in ID order, with ONE relaxation: the
flip is `backlog → shipped` directly — nothing passes through in-progress,
so WIP is untouched. Its license is the gate's, not this text's: the flip is
permitted only in a genuine-adoption range (zero feature files at the gated
base — `af init --graduate` as the first commit of a branch off main), where
gate check 6 (`new-at-shipped`) demands the verifier's full freshness
evidence per feature — `verdict: match`, a `reviewed-sha` that resolves, is
an ancestor of the head, holds the feature file with identical requirements
and owns, and has zero owned-file drift since — AND the PR's CI runs that
gate (router precondition (a): `--gate` in ci.yml, no `ci.yml.new`). A range
the gate never sees has no license. Every harvested feature's review+flip
is its own commit inside the one graduation PR — this repo's logged
exception to one-feature-one-PR (product/decisions/LOG.md).

What differs per feature, honestly labelled: the reviewed-sha is that
feature's own head recorded before its review+flip commit (the graduation
base cannot be it — no harvested file exists there, and the gate refuses a
reviewed-sha at which the feature file is absent); no plan file exists and
the verifier is told so, as is the specialist — step 2b runs per feature
whose effective set is non-empty over the graduation PR's `BASE...HEAD`, a range that is
never empty (the harvest route runs on a branch off `main` by router
precondition (c); an empty diff is the specialist's `reject` regardless);
`check_tests` runs only in-progress/shipped nodes, so step 2's `af check
--all --strict` does not execute a backlog feature's own `test:` nodes —
they ran at harvest time, run as the verifier's mutation probes, and
execute under the wall from the flip commit on, which is why the post-flip
check is the full `./bin/af check --all --strict`. A
`mismatch` leaves the feature `backlog`, its review committed as evidence,
and the run continues with the next ID. After the last feature the starter
is retired (a dated Notes line satisfies the gate's retire rule) and the
gate is previewed locally over `BASE...HEAD`.

The harvest sorts by evidence (F-024), so the router's step (0) skips a
feature by name as queued for hardening instead of running this sequence on
it. That is not a mismatch — a `test:` node naming a file the hardening plan
will create is the hardening contract, not a claim about today's code, and a
mismatch verdict would record as broken what was never asserted. The
verifier's unwatched bullet never rides a harvest review, because a feature
with empty `owns.tests` never reaches the verifier here.
