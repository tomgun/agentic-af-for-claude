---
id: F-011
title: Done workflow (/af:done)
status: shipped
parent: null
blocked: "ACTIVATION CHECKPOINT unrun (product/plans/F-011-plan.md ## Commits 3): human-run — real-work legs (a)-(d) on the first interactive /af:done of milestone 2 with the plugin loaded from this worktree (claude --plugin-dir), F-021 after its own legs or any milestone-2 feature with a manual requirement, never F-011 itself; scratch-fixture legs (e)-(i) on a throwaway GitHub repository (cannot-verify-now and free-text 'confirmed' both unconfirmed, an open PR filled under ## Evidence with its marker kept, drop ends the route, a narrowed must: mismatches, the commit-pinned screenshot link renders); record each outcome as a dated Notes line via af spec evolve, clear this field, then /af:done F-011"
personas: [maintainer]
owns:
  code: [commands/done.md, agents/verifier.md, skills/completing/]
  tests: [tests/test_done_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:done runs af check plus the feature's requirement tests before anything else, and stops on red"
    test: "python3 -m pytest tests/test_done_command.py::test_runs_check_and_tests_first -q"
  - id: R2
    must: "A fresh-context verifier subagent diffs the spec against actual behavior, tests, and docs, and writes an ## Acceptance review section with verdict: match|mismatch, reviewed-sha (PR head), and per-requirement notes"
    test: "python3 -m pytest tests/test_done_command.py::test_verifier_writes_acceptance_review -q"
  - id: R3
    must: "/af:done refuses the shipped flip on verdict: mismatch or when reviewed-sha is stale relative to the PR head (post-review fixes force a re-run)"
    test: "python3 -m pytest tests/test_done_command.py::test_refuses_mismatch_or_stale_sha -q"
  - id: R4
    must: "Requirements marked manual: true are re-verified with the human at /af:done and the outcome recorded in the Acceptance review"
    test: "python3 -m pytest tests/test_done_command.py::test_manual_requirements_recorded -q"
  - id: R5
    must: "The status flip to shipped rides inside the feature's own PR — no separate state commit ever"
    test: "python3 -m pytest tests/test_done_command.py::test_flip_rides_in_feature_pr -q"
  - id: R6
    must: "/af:done asks every human decision through the structured question tool (AskUserQuestion in Claude Code), never a prose prompt: each manual: true re-verification is one question whose text quotes the requirement and whose options are exactly confirmed / not confirmed / cannot verify now (the last two record as unconfirmed, so the verifier writes mismatch), and every commit the route proposes — the review-plus-flip commit, a mismatch evidence commit, an evolve-route review commit — is one question carrying the commit message and the files-changed summary with options exactly approve / amend / drop (amend changes the message only; drop commits nothing and stops); free text is never approval or confirmation; under /af:auto the auto-reviewer stands in for the commit questions and a manual requirement stays unconfirmed"
    test: "python3 -m pytest tests/test_done_command.py::test_structured_done_questions -q"
  - id: R7
    must: "/af:done pushes the branch and opens the PR after the review commit (the worktree exit line already assumes it), and the PR body it writes carries the evidence the merging human needs: a Verified by line (the verify command and its result tail), the verifier verdict and reviewed-sha, each manual: true outcome verbatim, and for a feature whose effective lens set includes ux-usability the screenshot images (files committed under docs/screenshots/ — a raw-blob link on a branch dies with the branch); a body missing any of these is a route error the human sees before merging"
    test: "python3 -m pytest tests/test_done_command.py::test_pr_body_evidence -q"
  - id: R8
    must: "the verifier lists every [Discovered] Notes line the reviewed range added to the feature file (BASE...HEAD, BASE = origin/main when it exists, else main) under a scope changes: bullet of the acceptance review, and names every requirement whose must: text differs between BASE and HEAD — a changed must: without a dated Notes line in the same range that explains it is a mismatch, because the implementer may evolve the spec mid-unit and a narrowed requirement would otherwise pass unseen; none when the range added no line and changed no must:"
    test: "python3 -m pytest tests/test_done_command.py::test_verifier_scope_changes -q"
---
## Why

Mechanics prove linkage and co-change; they cannot prove a test genuinely asserts its must: or
that docs are truthful. The verifier pass owns that content-truth boundary, and the gate consumes
its verdict + head SHA — no shipped flip without a current match. Shipped ≠ accepted: agents mark
shipped, humans accept by merging.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability cap 2 + cap 8
  (Spec-Driven Development "done = requirements verified"; Spec Contracts & Migration
  verdict + SHA consumption).
- 2026-08-28 [Discovered] 2026-08-28 plan panel round 1 (C1-C8/A1-A10, no round 2): zero backend LOC — gate verdict+freshness consumption shipped in F-003; two compatibility round-trips through the real gate parser added to tests (pinned verifier format parses; in-progress mismatch review is gate-inert)
- 2026-08-28 [Discovered] 2026-08-28 activation checkpoint contract: scratch repo via af init (vendors ./bin/af — verified); scenarios red (stop before verifier), green+manual (match review + one-commit flip), stale (post-review edit refuses flip); human-started, zero artifacts here
- 2026-08-28 [Discovered] 2026-08-28 ratchet extension: from F-011-shipped, shipped flips ride /af:done; F-011's own flip is the first mandatory in-repo use
- 2026-08-28 [Discovered] activation checkpoint passed in a fresh session (2026-08-28): /af:done loaded from the plugin against an af-init scratch repo per the pinned fixture (init vendored ./bin/af, re-verified live; ./bin/af check --all --strict asserted running BEFORE scenario (i); fixture: one in-progress feature with pytest R1 + manual R2 owning a code+test+doc triple, plan file present). (i) RED — committed regression → stopped at step 1 with the finding relayed verbatim, no verifier spawn, no flip; (ii) GREEN — fix committed, human confirmed R2 verbatim ('yes. greet() produced a natural sentence with the given name'), fresh verifier wrote match @ scratch head 3eaa415, review + shipped flip landed as ONE approved commit touching only the feature file, post-flip af check --fast --changed ok relayed verbatim; (iii) STALE — fresh verifier review then a post-review owned-file amend → freshness guard saw two porcelain paths at an unchanged head, flip refused, stale review discarded, re-run demanded. Zero artifacts in this repo
- 2026-08-31 [Discovered] /af:retro's first real run (2026-08-30) found stale 'manual per the founding plan until F-012 ships; /af:build thereafter' phrasing in commands/done.md, skills/completing/SKILL.md, and docs/workflow.md — F-012 shipped long ago, so this future-tense hedge was inaccurate content drift, not a requirements/owns change. Corrected all three to plain present-tense text naming /af:build as the fix-loop's home; tests/test_done_command.py's F-012-substring tripwire updated to assert on /af:build instead, since the wording it was pinning no longer exists.
- 2026-09-07 [Discovered] Coordinated F-017 edit: agents/verifier.md gained the pinned per-requirement Code-quality bullet (check implementation against docs/CODE_QUALITY.md's concepts; violations cited by name; must-breaking violation = mismatch, otherwise a named note never silently dropped); tests/test_done_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-08 [Discovered] Coordinated F-019 edit: agents/verifier.md gained the pinned per-requirement Security bullet (check implementation against docs/SECURITY_PRINCIPLES.md's concepts; violations cited by name; must-breaking violation = mismatch, otherwise a named note never silently dropped) — deliberately parallel to the Code-quality bullet's shape; nothing else in the file changed, one-writer contract and example block untouched. tests/test_done_command.py updated in the same diff (F-016-to-F-009 mechanic).
- 2026-09-13 [Discovered] Coordinated F-017 edit (2026-09-13): the verifier's Per requirement theater bullet now requires at least one mutation probe per test node (scratch copy, break the must's behavior, rerun, require red, name probe and result in the note; a green probe is theater -> mismatch). Positional pin in tests/test_code_quality_doc.py; test_done_command.py's own pins unchanged.
- 2026-09-23 [Discovered] Coordinated F-022 edit (2026-09-23, commit 8f73e03): agents/verifier.md gained one whole-feature Plan review bullet at the end of the Per requirement list — the plan's ## Review must end with outcome: converged, the last round paragraph's inline verdicts must all be in their accepting sets (a converged over a reject/no is the hand-written abuse that promotes the outcome line to af check), and every disposition marked accepted must be present in the plan section it names; an unapplied acceptance, an off-set inline verdict or a missing/escalated outcome line is a named note on the feature, a plan with no ## Review at all is a mismatch (ANTIPATTERNS 10). Nothing else in the file changed — one-writer contract, example block and the two 'cite any violated concept by name' bullets untouched, so tests/test_done_command.py's pins hold unedited; the new bullet is pinned by tests/test_plan_command.py::test_review_outcome_line (F-022's file). Rationale in LOG 2026-09-23 (F-022 entry).
- 2026-09-26 [Discovered] Coordinated F-023 edit (commits 5c9fbdd and bcd3c9c, 2026-09-26): agents/verifier.md gained (i) the per-requirement Feature lenses bullet directly after Platform fit, its siblings' shape — resolve each lenses: entry to docs/lenses/<slug>.md yourself, check the implementation against its ## Code-time lines (Plan-time questions when it has none), cite the lens and concept by name; must-breaking violation = mismatch, otherwise a named note never silently dropped; a named lens with no doc is a named note and an af check red the flip cannot pass — and (ii) an always-on sentence in the mutation-probe bullet: record `untested essentials:` per requirement (`none` when none), a note never a verdict input, the retro evidence a later coverage decision reads; the pinned example block's R1 line gained `; untested essentials: none` and still round-trips through gate._review (the C1 test). tests/test_done_command.py's `cite any violated concept by name` count is 3 (was 2), same commit as the agent edit; every other pin unedited. skills/completing/SKILL.md gained step 2b Specialist diff panel between checks and manual re-verification (one specialist per lens, target: diff, over BASE...HEAD, missing verdict = reject, any reject → relay VERBATIM and STOP, two human routes then re-run /af:done; the panel GATES, the verifier bullet RECORDS) plus the harvest paragraph's per-feature 2b over the graduation PR's never-empty range; commands/done.md gained step 1b and the harvest route's (1b); docs/workflow.md's /af:done row and exit-paths paragraph name the panel and the verifier's lens note. One-writer contract, freshness guard and stop-on-red unchanged; the new content is pinned by tests/test_lenses.py (F-023's R3/R4 nodes). Rationale: LOG 2026-09-26 (F-023 entry).
- 2026-10-17 [Discovered] Coordinated F-012 edit (2026-10-17): commands/done.md gained the pinned Worktree rule line and the Worktree exit line after its route paragraph; pinned full-line identical across the six committing commands by tests/test_build_command.py::test_worktree_per_session_route; rationale in product/plans/F-012-plan.md
- 2026-11-06 [Discovered] R6–R8 added at /af:spec (evolve, 2026-11-06; milestone 2 items 2 and 3, LOG 2026-11-05, grouped by owning feature): R6 the human's DX (5) line on /af:done's side — the manual re-verification questions and every commit proposal through the structured question tool (the /af:done F-020 session of 2026-09-14 is the precedent the human named); R7 the F-011 Verified-by line (septelligence review 2026-09-26) — the route today never says it opens the PR beyond the worktree exit line, so R7 also pins the push-and-PR step it assumes; R8 the F-011/F-012 boundary clause's verifier half — [Discovered] lines and must: changes in the reviewed range listed as scope changes, a changed must: without an explaining Notes line a mismatch. The auto-reviewer half is F-013's; the implementer half is already in F-012's template (F-012 Notes 2026-11-05). Text only, no code
- 2026-11-06 [Discovered] follow-up for F-013: the draft PR /af:auto opens is filled with R7's evidence block at its step 7 (gh pr ready), and the auto-reviewer lists the range's [Discovered] lines as scope changes at commit-approval time — the boundary clause's auto half
- 2026-11-06 [Discovered] platform fact behind R7's link form: a repo-relative image path does not render in a GitHub PR body — GitHub's documented rule is that relative links resolve only inside a committed markdown file, so commands/done.md step 7 links each screenshot by an absolute URL pinned to the full commit SHA; no PR is opened on this repo to test it — the positive half (the commit-pinned link renders after the branch is deleted) is checkpoint leg (i)
- 2026-11-06 [Discovered] deferred: must-diff helper over af_lib.spec (the pure function behind the verifier's scope-changes comparison), on the LOC budget; re-enters at the next groom's intake
- 2026-11-06 [Discovered] unit 1 build: two plan-text slips resolved by the plan's own surface text — the Surface 3 pin 'names that RN is a mismatch' is not contiguous in the bullet the plan pins (its ID-range parenthesis sits between), so the test pins the whole clause with the parenthesis; Surface 4's 'every commit clause that says proposed' matched no clause in the /af:done row, so the flip clause gained 'proposed (as /af:build's structured question)'
- 2026-11-06 [Discovered] follow-up for F-005: unit 1's R7 text (commands/done.md step 7 and skills/completing/SKILL.md step 8, the plan's pinned docs/screenshots/<ID>/ strings and R7's own must:) turns tests/test_init.py::test_no_plugin_root_doc_reads red — the sweep reads docs/screenshots/<ID>/ and docs/screenshots/<ID>/<file> as framework doc reads outside init.DOC_FOOTPRINT; they name an adopter's committed images, not a doc the plugin reads, so the likely landing is three DOC_PATH_EXEMPT entries in F-005's test (or a docs/screenshots/ prefix rule beside docs/domain/) — F-005's call, the build stopped before editing it

## Acceptance review

- verdict: match
- reviewed-sha: 7f33033
- date: 2026-08-28
- R1: test_runs_check_and_tests_first genuinely tripwires the ordering — an
  index compare on router text fails if the verifier spawn ever precedes
  `./bin/af check --all --strict`; stop-on-red, no-fix-loop (F-012 named,
  no dead reference), and both preconditions (in-progress status, clean
  tree) pinned in router and skill. Ran the command live: green at this SHA.
  Firing evidence beyond text: checkpoint scenario (i) RED — stop at step 1,
  no verifier spawn, no flip (recorded in Notes, commit 7f33033)
- R2: agents/verifier.md carries the full pinned contract (fresh context,
  mismatch-by-default, single-Edit-target license with honest label,
  wholesale replace, writes-NOTHING abort on dirty tree / SHA mismatch,
  verdict grammar + reviewed-sha). The C1 round-trip is real, not theater:
  the exact example block is fed through af_lib/gate.py's `_review` and I
  re-ran the parse independently — ('match', '3f2a9c1'); the pending stub
  parses to (None, None), confirming inertness before review. One-writer
  rule pinned on both session surfaces. Live firing evidence: this review
  is being written by that verifier, spawned via /af:done in this repo
- R3: mismatch path (relay verbatim, evidence commit, STAYS in-progress) and
  the staleness mechanic as two LITERAL commands (head-SHA equality +
  porcelain listing exactly the feature file) pinned verbatim in router and
  skill; the C7 round-trip drives the REAL gate with an in-progress feature
  carrying a mismatch review on a non-flipping range and asserts zero
  findings — inertness verified, not assumed. Structural half confirmed
  present in af_lib/gate.py (verdict: match required, sha resolution,
  ancestry, feature-file-at-sha checks) — owned by test_gate.py, not
  re-claimed. Checkpoint scenario (iii) STALE exercised the refusal live
- R4: manual protocol pinned — router index compare puts manual
  re-verification before the verifier spawn; unconfirmed → mismatch and
  never-auto-confirmed pinned in router, skill (with the F-013 headless
  consequence), and verifier (`RN (manual): human confirmed — <outcome>`).
  Checkpoint scenario (ii) exercised it with a verbatim human outcome.
  F-011 itself carries no manual: true requirements — spawn prompt and
  frontmatter agree (all five R's have pytest nodes)
- R5: one-commit review+flip rule, never-a-separate-state-commit, the commit
  message shape, post-flip-red = flip UNSOUND (C4), no-auto-commit (C8),
  and shipped ≠ accepted all pinned in router and skill; budget assertions
  are deltas (no budgets finding names commands/skills/CLAUDE.md/LOC —
  confirmed green via check_budgets on the real repo) plus existence of the
  three new files. This very flip is the requirement's first in-repo
  execution: review + flip ride F-011's own PR branch as one commit
- docs: docs/workflow.md /af:done section matches behavior as implemented —
  the sequence table mirrors the skill step-for-step; the "what pytest
  proves" split is truthful (I verified both round-trips call the real
  parser); the gate claims (verdict: match, reviewed-sha ancestry, two-part
  freshness) match gate.py; "CI re-runs the requirement tests" matches
  ci.yml (`af check --all --strict --gate` on PR range and main); ratchet
  extension and named residual (post-review must-softening → human merge)
  both stated; frontmatter summary updated to include /af:done
- notes: existence ≠ activation satisfied twice over — the human-attested
  three-scenario checkpoint (blocked at 74f0ddb, pass recorded + unblocked
  at 7f33033, scratch head 3eaa415) and this review itself as live firing
  of router + verifier. Honest residual, by design and labeled everywhere:
  the pytest nodes are content tripwires that cannot prove session
  obedience — that stays with the checkpoint, the F-003 gate at merge, and
  the human. test_refuses_mismatch_or_stale_sha's C7 leg asserts a
  zero-findings claim (inertness), so it would not catch a gate that flags
  nothing — the positive-direction gate assertions live in test_gate.py,
  which owns them. No unnamed debts found
