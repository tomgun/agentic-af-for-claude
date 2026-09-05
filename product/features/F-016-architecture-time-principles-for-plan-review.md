---
id: "F-016"
title: "Architecture-time principles for plan review"
status: "in-progress"
parent: null
blocked: null
owns:
  code: []
  tests: ["tests/test_architecture_principles.py"]
  docs: ["docs/ARCHITECTURE_PRINCIPLES.md"]
requirements:
  - id: "R1"
    must: "docs/ARCHITECTURE_PRINCIPLES.md exists, is nonempty, and covers all eight concepts -- coupling/cohesion, feature-vs-layer organization, deep modules with narrow interfaces, isolate-the-volatile, optimize-for-deletion, tactical-vs-strategic stance, design-it-twice, and general-purpose-vs-special-purpose separation -- each heading paired with the concrete rules recorded in this file's Notes, verified by pinned rule substrings per section, not just headings"
    test: "python3 -m pytest tests/test_architecture_principles.py::test_doc_covers_eight_concepts -q"
  - id: "R2"
    must: "agents/critic.md, agents/advocate.md, commands/plan.md, and docs/workflow.md all name docs/ARCHITECTURE_PRINCIPLES.md as the fifth required panel input and say five inputs, with no stray four-input wording left in any of the four"
    test: "python3 -m pytest tests/test_architecture_principles.py::test_five_input_wording_consistent -q"
  - id: "R3"
    must: "skills/planning/SKILL.md carries eight short standing-instruction lines, one per concept, each naming docs/ARCHITECTURE_PRINCIPLES.md for depth and carrying the concept's self-report habit where the source pairs one"
    test: "python3 -m pytest tests/test_architecture_principles.py::test_planning_skill_carries_instructions -q"
  - id: "R4"
    must: "a real /af:plan run against a feature with a deliberate coupling problem shows a panel reviewer citing an ARCHITECTURE_PRINCIPLES.md concept by name -- the review-time wiring specifically; a draft-plan citation is supplementary evidence for R3, never a substitute -- and the demonstration feature is never committed as a numbered feature file in this repo"
    manual: true
---
## Why

Neither the planner drafting a plan nor the critic/advocate panel reviewing it has any lens on architectural shape today: coupling and cohesion, feature-vs-layer organization, module depth, volatile-dependency isolation, deletability, or the tactical-vs-strategic stance. These properties are cheapest to get right at plan time and expensive to unwind once code exists -- exactly the altitude the panel already reviews at, so the principles wire in twice: write-time (planning-skill standing instructions, so the planner applies them while drafting) and review-time (a fifth required panel input). Content is distilled in our own words from an external AI-code-shipping course (five of its thirteen clean-code principles are architecture-time) and John Ousterhout's A Philosophy of Software Design (three further concepts; the book is also the course's most-cited influence); never quoted. The distilled rules live in this file's Notes as the git-tracked carrier a fresh build session writes docs/ARCHITECTURE_PRINCIPLES.md from. In the user's a-f quality expectations this covers the plan-time half of a) maintainable and d) easy to understand; code-time is F-017, platform fit is F-018, security is F-019. Known cross-feature consequence: F-009's R2 says the panel takes exactly four inputs; widening to five rewords F-009's shipped requirement text -- dated Notes entry on F-009 in the same diff, co-change touching F-009's owns.tests (tests/test_plan_command.py) and owns.docs (docs/workflow.md), plus a product/decisions/LOG.md line for the repo-wide protocol change.

## Notes / decisions

- 2026-08-31 seeded at /af:spec
- 2026-08-31 [Discovered] Distilled 2026-08-31 in one pass by a Fable session holding the full course text: five architecture-time concepts from the external AI-code-shipping course plus three from Ousterhout's A Philosophy of Software Design (also the course's most-cited influence); paraphrased in our own voice, never quoted. These Notes are the durable git carrier the build session writes docs/ARCHITECTURE_PRINCIPLES.md from.
- 2026-08-31 [Discovered] Per-concept rules, 1 of 2: coupling/cohesion -- a module has one clear job and can change its internals without others being touched; ask the blast-radius question before approving any diff (if I rewrote this module's internals completely, what else would break -- 'I'd have to check' already means trouble); more than ~10 imports in a business-logic file is a red flag; give every file one job written as one line at its top with no 'and'; never let convenience pick a dependency -- the moment an agent reaches for an already-imported module because the data happens to be there is the moment coupling is born; review diffs by asking what the change now depends on that it did not before. feature-vs-layer -- organize directories by feature, not by kind; things that change together live together; genuinely cross-cutting infrastructure (logging, auth middleware, db client) stays shared, test: does it change when a feature changes; one idea touching four-plus files earns a thirty-second why; co-locate the scattered pieces of one feature rather than reorganizing heroically; migrate a layered legacy one feature at a time. deep modules/narrow interfaces -- small interface hiding real complexity; write the interface first, before the implementation; count what the caller must know -- if calling it correctly requires reading its source, the interface is not real; delete pass-through methods whose body is one call with the same arguments; one 400-line module with a five-function interface beats four 100-line modules with twenty; a big file is not automatically a problem, a big interface almost always is. isolate-the-volatile -- one boundary module per vendor, speaking our domain language; nothing else imports the vendor and no vendor types leak out.
- 2026-08-31 [Discovered] Per-concept rules, 2 of 2: optimize-for-deletion -- before building, run the deletion drill: name exactly the directories, routes, tables, columns, config, and cron jobs removing the feature would touch; features depend on shared infrastructure, never on each other; cross-feature data goes through a defined interface, never into another feature's tables; delete dead code for real, never commented out or behind a dead flag. tactical-vs-strategic -- complexity arrives incrementally and no alarm ever fires, so any shortcut trading future understandability for today's speed is a named, logged tradeoff, never a silent default, and the remedy is incremental too: leave each touched area slightly better than found. design-it-twice -- sketch at least two genuinely different module boundaries before committing, and compare their interfaces, not their implementations. general-vs-special-purpose -- a module mixing general logic with one caller's special case is a red flag; push the special case up into the caller.
- 2026-08-31 [Discovered] Self-report habits (the course pairs most design rules with a disclosure habit -- what makes a standing instruction checkable during review instead of aspirational; these belong in the R3 lines in skills/planning/SKILL.md): after each change, name any new dependency the touched files gained and the single one-line job of each file touched (coupling/cohesion); report how many files one idea touched and why (feature-vs-layer); after a refactor, state what each new module now hides (deep modules).

## Acceptance review

(pending — written by the verifier at /af:done)
