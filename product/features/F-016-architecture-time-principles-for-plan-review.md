---
id: "F-016"
title: "Architecture-time principles for plan review"
status: "shipped"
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
- 2026-09-06 [Discovered] R4 activation checkpoint PASSED. Scratch repo ~/code/af-f016-checkpoint (never a feature file in this repo): af init adoption, VISION/ANTIPATTERNS/ARCHITECTURE_PRINCIPLES seeded manually (the known F-009 adoption gap), demo feature F-002 with deliberately coupled requirements; /af:plan F-002 run 2026-09-05/06 in a fresh session. Plugin source recorded: directory marketplace at /Users/tomas/code/agentic-af-for-claude, branch f-016-architecture-principles @ 4b3d2b8 (five-input wiring exists only there, and the spawn listed all five inputs -- diagnostic evidence). PASS evidence, verified firsthand in the scratch session transcript (reviewer-authored findings, not the planner's paraphrase): critic C5 cites general-purpose-vs-special-purpose and the deletion drill by name; reviewer text names ARCHITECTURE_PRINCIPLES as normative and applies Feature over layer's does-it-change-when-a-feature-changes test and calls the Design-it-twice comparison real work; advocate A3 independently invokes the deletion drill. Supplementary R3 evidence: the draft plan carried Design-it-twice sketches plus blast-radius and deletion-drill self-reports. Observed beyond the pass criterion: the panel caught the planner's first-draft attempt to override the deliberately-coupled spec on its own authority (critic C1, blocker) and the loop escalated via blocked: for a human ruling instead -- the intended behavior on bait requirements.
- 2026-09-26 [Discovered] Coordinated F-023 edit (2026-09-26, commit 5c9fbdd): docs/ARCHITECTURE_PRINCIPLES.md's preamble budget sentence now names matched lens docs (docs/lenses/, F-023) as the SECOND gated exception to the panel's five-input budget after platform docs — loaded only on a `lenses:` match, a 6144-byte per-doc cap, read by that lens's specialist reviewer alone, never by the critic or advocate. Preamble only: no ninth lens, `gated exception` and `never stack` kept as substrings, the doc at 5421 bytes under the 8192 cap. tests/test_architecture_principles.py is untouched — test_five_input_wording_consistent still iterates its fixed four-file tuple; the specialist's five-input wording and the no-`six inputs` sweep across every agent and router surface are pinned by F-023's own R3 node (one owner per pin, a named deferral). Rationale: LOG 2026-09-26 (F-023 entry).

## Acceptance review

- verdict: match
- reviewed-sha: db0bf22
- date: 2026-09-06
- R1: test_doc_covers_eight_concepts genuinely asserts the must — all eight
  pinned headings plus two Notes-drawn rule substrings scoped PER SECTION
  (not merely anywhere in the file), nonempty, and the 8192-byte ceiling; not
  headings-only theater. Read the doc against the Notes rules line by line:
  every recorded rule survives in each section, self-report habits ride the
  three paired concepts, attribution and closed-list preamble match the plan.
  Test passes.
- R2: test_five_input_wording_consistent asserts doc-name + "five inputs" +
  no "four inputs"/"four-input" on all four surfaces, plus the labeled
  verifier.md prose check. Read each surface: critic/advocate Inputs
  sentences list all five files explicitly, commands/plan.md line 18-20 and
  docs/workflow.md rows 91/92 + tripwire line 105-106 name the doc as fifth
  input; independent grep found no residual four-wording repo-side on those
  surfaces. Test passes and would fail if any surface regressed.
- R3: test_planning_skill_carries_instructions asserts the exact subsection
  heading, exactly eight bullet lines, each pinned keyword paired with the
  doc path, Self-report on the first three, and no stray four-input wording.
  Read the subsection: eight genuine standing-instruction lines matching the
  Notes rules, self-report habits on coupling/cohesion, feature-vs-layer,
  deep modules — exactly where the source pairs one. Test passes.
- R4 (manual): human confirmed — activation checkpoint PASSED in scratch
  repo ~/code/af-f016-checkpoint (2026-09-05/06): reviewer-AUTHORED findings
  cite ARCHITECTURE_PRINCIPLES concepts by name (critic C5:
  general-purpose-vs-special-purpose + deletion drill; advocate A3:
  deletion drill; reviewer text names the doc as normative), satisfying the
  review-time-specific pass criterion; draft-plan citations recorded only as
  supplementary R3 evidence. Freshness verified here: plugin ran from
  4b3d2b8 and `git diff 4b3d2b8..HEAD` is empty on all eight
  doc/wiring/test surfaces, so the checkpoint tested exactly what HEAD
  ships. Demo feature never committed here — product/features/ holds only
  the twenty known files. Dated Notes entry exists (commit 0c9bb35).
- docs: docs/ARCHITECTURE_PRINCIPLES.md claims match behavior — the byte cap
  is genuinely asserted by R1's test, the fifth-input role is real on all
  four wiring surfaces, and the closed-list/always-on rationale matches the
  shipped wiring. Existence ≠ activation satisfied by R4's firing evidence.
- notes: all three pytest nodes pass at HEAD (3 passed); blocked: cleared
  after the checkpoint record per the plan's sequencing; frontmatter status
  still "in-progress" — the post-review flip is the gate/router's business,
  not this review's.
