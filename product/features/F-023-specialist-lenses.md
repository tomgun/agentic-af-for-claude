---
id: "F-023"
title: "Specialist lenses"
status: "in-progress"
parent: null
blocked: "activation checkpoint pending — four legs: plan panel with specialists, JIT lens doc, build lens review + Lens-Review trailer, done diff panel + verifier lens note; runs after this PR merges in-progress; see product/plans/F-023-plan.md Commits 8"
personas: ["maintainer", "product-owner"]
owns:
  code: ["agents/specialist.md", "af_lib/spec.py", "af_lib/specgen.py", "af_lib/checks.py"]
  tests: ["tests/test_lenses.py"]
  docs: ["docs/lenses/"]
requirements:
  - id: "R1"
    must: "docs/lenses/ holds the four seeded lens docs simplicity, ux-usability, resilience and testing, each at most 6144 bytes with frontmatter lens/intent/generated/model/sources, a ## Plan-time section of 3-7 questions ending in a Self-report: line (plus a Depth: line naming the existing docs for simplicity), and an optional ## Code-time section of 3-5 dash lines that is absent for simplicity; every docs/lenses/*.md file carries that shape (directory-wide, so a JIT-generated doc fails pytest from the moment it lands); docs/spec-format.md carries the 13-row lens catalog table with the code-time none rule for simplicity, architecture, product-value and security"
    test: "python3 -m pytest tests/test_lenses.py::test_seeds_and_catalog_shaped -q"
  - id: "R2"
    must: "lenses: is an optional list-of-strings frontmatter field parsed and validated by af_lib/spec.py and rendered by af spec new, and af check --fast fails closed when an in-progress or shipped feature names a lens with no docs/lenses/<slug>.md by exact basename equality (backlog features are exempt because the JIT pass runs at /af:plan) -- tmp-repo fixture: green with the doc, red without it, red on a non-list value"
    test: "python3 -m pytest tests/test_lenses.py::test_lenses_field_resolves_fail_closed -q"
  - id: "R3"
    must: "agents/specialist.md exists as a fresh-context subagent parameterised by lens slug and target: plan target = the five panel inputs plus docs/lenses/<slug>.md plus matched platform docs, self-enforced-discipline label, findings <slug>-1..n with blocker/major/minor severity and a separately labeled suggested fix, verdict shippable | shippable-once-fixed | reject; diff target = feature file, plan file, lens doc and a git range it reads itself, verdict approve | reject with the auto-reviewer's fail-closed clause; never writes; agents/critic.md, agents/advocate.md, agents/auto-reviewer.md and agents/verifier.md each document their lens rule, the verifier additionally carrying a per-requirement Feature lenses bullet (cite any violated concept by name) and an Untested essentials note; docs/ARCHITECTURE_PRINCIPLES.md names lens docs as the second gated exception; five-input wording stays consistent across every agent and router surface -- pytest pins content"
    test: "python3 -m pytest tests/test_lenses.py::test_specialist_and_reviewer_contracts -q"
  - id: "R4"
    must: "the four altitudes are wired in the skills and routers as content: skills/planning/SKILL.md loads matched lens docs at step 1 by pointer to the platform-doc rules, requires a ### Lens self-report in ## Design, spawns one specialist per matched lens in the same parallel message as critic and advocate, names more than three matched lenses a tradeoff line, and carries no --panel wording (nor do CLAUDE.md, commands/, docs/); skills/implementing/SKILL.md's pinned template carries one indented Feature lenses placeholder line and the per-unit specialist diff pass with one fix iteration, human decision on a standing reject, and the Lens-Review: commit trailer; skills/completing/SKILL.md runs the specialist diff panel before the verifier with stop-on-reject; commands/auto.md documents the fail-closed stop; skills/spec-writing/SKILL.md asks the lens question and recommends testing for every feature with owned tests -- pytest pins the strings and the existing pinned counts (five input lines, ten code-quality lines, five security lines, one for-depth heading) stay intact"
    test: "python3 -m pytest tests/test_lenses.py::test_altitudes_wired -q"
  - id: "R5"
    must: "activation checkpoint, four legs, recorded as dated Notes entries: (a) a /af:plan run on a feature with two or three lenses spawns the specialists in the same message as critic and advocate, their <slug>-n findings land in the disposition table, a ### Lens self-report is present and the outcome: line closes -- in a scratch repo or the first in-repo feature planned after F-023's PR merges in-progress with blocked: set, since F-023's own plan predates the field; (b) a feature naming an unseeded lens yields a reviewable docs/lenses/<slug>.md committed alongside the plan; (c) a /af:build run shows the Feature lenses line received by the implementer (transcript evidence), a per-unit diff pass, and a Lens-Review: trailer on the commit; (d) a /af:done run shows the diff panel before the verifier and a verifier note citing a lens concept by name"
    manual: true
---
## Why

Reviewer perspectives exist today at three altitudes but are generic and fixed: eight architecture lenses the planner applies and the panel receives, ten code-quality and five security lens lines riding every implementer spawn, and the verifier citing those docs per requirement. Nothing lets a game, a music visualizer and a web service be planned and reviewed from the perspectives that matter to each (UX, product value, resilience, performance, type safety, data, testing, observability, API compatibility, privacy), nothing reviews a plan or a diff for simplicity as its only job although the material for it exists, nothing reviews test coverage of essentials before /af:done's mutation probe, and the auto-reviewer -- the only commit-stage reviewer -- carries no lens. The --panel personas flag was the nearest thing and never fired. Lenses are project-dependent, so lens knowledge is project-owned docs under docs/lenses/ generated on first use exactly like docs/domain/ platform docs (the F-018 gated exception generalised; the panel's always-on input budget stays five), a feature selects up to three via a lenses: frontmatter field, ONE parameterised specialist agent reviews plans and diffs one lens at a time (the predecessor built a per-role reviewer catalog in 2026-03, never enabled it, and deleted the agent files one day later in a sprawl cleanup -- lens content pushed to planner and implementer is what survived), and matched lenses ride the planner's draft, the implementer's spawn, the per-unit commit review, the /af:done diff panel, the auto-reviewer and the verifier. This repo seeds only the four lenses its own features use (simplicity, ux-usability, resilience, testing); the 13-row catalog is a menu, not a load-out. A feature without lenses: reproduces today's flow at every altitude. Human decisions 2026-09-23: all four commit-stage points; the Plan reviewer's dissent (defer the /af:done panel and per-unit pass until retro evidence) is recorded for the plan panel to weigh.

## Notes / decisions

- 2026-09-23 seeded at /af:spec
- 2026-09-24 [Discovered] R5 leg (a) reworded at /af:plan (panel C12): the in-repo candidate is the first feature planned after F-023's PR MERGES in-progress with blocked: set — 'after F-023 ships' was circular, since shipping waits on this very leg (F-018 pattern); plan converged round 1: product/plans/F-023-plan.md
- 2026-09-25 [Discovered] commit 1 LOC delta is +19 (2854 → 2873), not the plan's ≈16: check_lenses's 4-line docstring counts as code under count_loc; later units' budget arithmetic starts from 2873
- 2026-09-26 [Discovered] follow-up for F-007: docs/plugin.md:34 names the agent roster as 4 (critic, advocate, verifier, auto-reviewer); agents/specialist.md makes it 5 — the plan's Scope said no doc names a count to fix, that row does; F-007's doc, not this PR's
- 2026-09-26 [Discovered] unit 6: the spec-writing lens step is numbered 5b (after Owns skeleton), not the plan's 4b — its testing recommendation keys on owns.tests, which the interview elicits at step 5; R4's wording (asks the lens question, recommends testing) is unaffected
- 2026-09-26 [Discovered] follow-up for F-009: agents/critic.md and agents/advocate.md (F-009's owns.code) gained the Lens docs paragraph in commit 5c9fbdd — the specialist reads docs/lenses/<slug>.md, the fixed pair does not, five inputs stay five — pinned by tests/test_lenses.py's R3 node, but F-009's 2026-09-26 [Decision] line records only the R5/--panel rewrite; the coordinated agent-file edit has no Notes record on its owning feature (F-016-to-F-009 mechanic)

## Acceptance review

(pending — written by the verifier at /af:done)
