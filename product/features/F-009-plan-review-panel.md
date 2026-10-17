---
id: F-009
title: Plan review panel (/af:plan)
status: shipped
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
    must: "agents/critic.md and agents/advocate.md exist as fresh-context subagent definitions whose stated required inputs are exactly the plan, the feature file, VISION.md, ANTIPATTERNS.md, and ARCHITECTURE_PRINCIPLES.md, and the router instructs spawning both in parallel — content-asserted by pytest; actual fresh-parallel spawning is activation-checkpoint evidence"
    test: "python3 -m pytest tests/test_plan_command.py::test_panel_fresh_context_inputs -q"
  - id: R3
    must: "the synthesis rule — accept findings, judge fixes, preserve intent; every accepted fix states what it replaces or defers — is carried verbatim in skills/planning/ and required of every revision; pytest pins the rule text, and whether a real synthesis followed it is owned by the verifier and human merge review"
    test: "python3 -m pytest tests/test_plan_command.py::test_synthesis_rule -q"
  - id: R4
    must: "the ## Review section contract (findings-disposition table, per-reviewer verdicts inline, fresh re-spawn each round with prior dispositions audited, no planner override) is pinned in skills/planning/ and pytest-asserted as content; the round cap and convergence test are F-022's (test_round_cap_and_escalation, test_consensus_loop_contract); round-cap compliance in real plans is verifier-owned"
    test: "python3 -m pytest tests/test_plan_command.py::test_review_section_contract -q"
  - id: R5
    must: "specialist reviewers selected by the feature file's `lenses:` field join the panel alongside critic + advocate, never replacing them; no `--panel` flag exists on the router (retired 2026-09-24, never fired) — pytest asserts the router states it; both surfaces stay within CI budgets (commands <=12, skills <=8, asserted as deltas never a global pass)"
    test: "python3 -m pytest tests/test_plan_command.py::test_specialists_join_default_panel -q"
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
- 2026-09-01 [Decision] R2 widened from four to five required panel inputs — docs/ARCHITECTURE_PRINCIPLES.md added by F-016, coordinated cross-feature edit, tests updated in the same diff.
- 2026-09-23 [Decision] R4 generalised in place — the two-round cap became F-022's consensus loop (default 3 rounds, ceiling 5, convergence test, outcome line); R4 keeps the ## Review contract, its test node renamed test_review_section_contract, coordinated cross-feature edit (F-016 precedent), tests updated in the same diff.
- 2026-09-26 [Decision] R5 rewritten in place — `--panel <personas>` retired (decided at F-023's plan, 2026-09-24; it never fired, so its 2026-08-24 activation proof never came due) in favour of specialist reviewers selected by the feature file's `lenses:` field (F-023); the router, skill and docs/workflow.md are swept of the flag, the test node renamed test_specialists_join_default_panel with its persona pins removed and the budget-delta assertion kept; coordinated cross-feature edit (F-016/F-022 precedent), tests updated in the same diff.
- 2026-10-17 [Discovered] Coordinated F-012 edit (2026-10-17): commands/plan.md gained the pinned Worktree rule line after its route paragraph; pinned full-line identical across the six committing commands by tests/test_build_command.py::test_worktree_per_session_route; rationale in product/plans/F-012-plan.md

## Acceptance review

verdict: match
reviewed-sha: 8677a4a89243624f0a23fa7bd51754fa216f7d03
date: 2026-08-25

- **R1 — pass.** Ran `python3 -m pytest tests/test_plan_command.py::test_plan_saved_before_review -q` → 1 passed. The test asserts real ordering on the router text (`.index` of the SAVE line strictly before the spawn line — an empty or gutted commands/plan.md raises, so no vacuous pass), pins `product/plans/F-NNN-plan.md` and the C4 `NFR-NNN-plan.md` filename, and pins all six template sections plus "SAVE BEFORE REVIEW" in SKILL.md. Honestly scoped: it pins the instruction's existence and ordering only — that a session actually saves first is claimed nowhere in pytest, exactly as the `must` demands; the checkpoint entry supplies that evidence.
- **R2 — pass.** Ran the node → 1 passed. Both agent files exist nonempty with `name:` matching the filename, `tools: Read, Grep, Glob` pinned by anchored regex (C3 — no Bash, no write tools), all four inputs named in each body, the C8 "self-enforced discipline" honest label in both, C-numbering + `blocker | major | minor` + separately-labeled "suggested fix:" in critic, A-numbering + PROTECT SET in advocate, verdict lines in both, and "IN PARALLEL" / "fresh context" / "exactly four inputs" in the router. Cannot assert (and does not claim) actual fresh-parallel spawning. One cosmetic nit: the "the plan" needle is a loose substring, but the surrounding pins make the test non-vacuous.
- **R3 — pass.** Ran the node → 1 passed. The exact canonical sentence — "accept findings, judge fixes, preserve intent — every accepted fix states what it replaces or defers" — is quoted verbatim from SKILL.md (whitespace-collapsed to survive wrapping, case preserved), plus "covering EVERY finding". A5 holds: SKILL.md carries the one pin; router description and workflow.md paraphrase (semicolon variant). Whether a real synthesis followed the rule is left to this verifier and the human, as specced.
- **R4 — pass.** Ran the node → 1 passed. Pins the disposition-table header row, "per-reviewer verdicts recorded inline" (C5), "max 2 rounds" + "never a round 3", the C1 round-2 re-spawn contract ("Re-spawn the reviewers as fresh instances" + "verify the round-1 dispositions"), the round-2 trigger ("blocker or contested finding"), and the C9 concrete escalation ("reject/no still standing after round 2" + "no planner override") — all present in SKILL.md. Round-cap compliance in real plans is correctly not a pytest claim.
- **R5 — pass.** Ran the node → 1 passed. Router documents `--panel <personas>`, "alongside critic + advocate", "never replacing them"; skill pins the persona contract (P1..Pn, one-line lens). Budget assertion is the scoped-not-global form (no budgets finding naming commands/skills/CLAUDE.md/LOC), byte-identical to the F-008 precedent in test_spec_command.py — a fair reading of "deltas never a global pass", though it is not a numeric count delta, and its CLAUDE.md filter would miss a line-overage message ("N lines > 60" contains no "CLAUDE.md"); `af check --all --strict` covers budgets globally, so non-blocking. Census asserts plan.md and SKILL.md present; agents are censused nonempty in R2 with no cap asserted — verified against reality: neither ci.yml nor `check_budgets` (af_lib/checks.py:178–230) knows any agents budget (F-007 C7 precedent honored).

Each R-node also ran individually via its frontmatter command (5 × "1 passed"). Full suite: 46 passed in 48.61s. `./bin/af check --all --strict` → "af check: ok (15 features, all+strict)". Disposition cross-check against the artifacts: C1 (round-2 re-spawn pinned in SKILL.md §6), C2 (persona contract in SKILL.md; best-effort label in workflow.md AND as the 2026-08-24 [Discovered] entry), C3 (Read/Grep/Glob only, both agents), C4 (NFR-001 exists; NFR filename pinned in router and skill), C5 (inline-verdicts pin present and tested), C7 (product/BACKLOG.md exists; hard line kept), C8 (honest label verbatim in both agent bodies), C9 (escalation pinned in both SKILL.md and router), C10 (ratchet as a dated 2026-08-24 [Discovered] entry on the feature, spec-visible) — all real in the artifacts, none merely claimed. Budgets confirmed on disk: commands 3/12 (init, plan, spec), skills 2/8 (planning, spec-writing), agents/ = 2 files with no invented cap. docs/workflow.md tells the truth: the pytest/checkpoint/verifier split stated plainly ("It never claims a session obeys them"), `## Review` self-attestation named as accepted residual trust with the promotion-rule escalation, the `--panel` best-effort label present, and the ratchet extension (F-010's plan = first mandatory in-repo use) recorded in both docs and feature Notes. No overclaims found.

The claim that /af:plan actually fires — router routes, `af:critic`/`af:advocate` resolve as real subagent types and spawn fresh + parallel with exactly four inputs, the planning skill loads, save-before-review ordering holds in practice, round 2 triggers legitimately and the cap holds — rests on the 2026-08-25 [Discovered] activation-checkpoint entry (fresh session, scratch repo, full C1–C13/A1–A13 disposition table, contested finding resolved in a legitimate round 2, no round 3, `--panel` excluded per contract), recorded as given (not machine-reproducible by this verifier); corroborating but not substituting, af:critic and af:advocate resolve as registered subagent types in this session's own environment. The checkpoint's observed adoption gap — `af init` scaffolds neither VISION.md nor ANTIPATTERNS.md, both required panel inputs — is honestly recorded in the feature Notes and belongs to the init surface, not F-009. The `--panel` runtime half remains unproven by design, labeled everywhere it is claimed. Final acceptance is the human merge — shipped ≠ accepted.
