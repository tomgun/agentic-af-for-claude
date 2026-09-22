---
id: "F-021"
title: "Kickoff (vision from foundation docs or interview, sparred, then formal or discovery exit)"
status: "in-progress"
parent: null
blocked: null
personas: ["developer or small team starting a new product from nothing", "product owner arriving with foundation documents (pitch, notes, research) to be turned into a vision and a plan"]
owns:
  code: ["commands/kickoff.md", "skills/kickoff/SKILL.md", "af_lib/backlog.py", "af_lib/cli.py"]
  tests: ["tests/test_kickoff.py"]
  docs: ["docs/kickoff.md", "docs/workflow.md", "docs/backlog.md"]
requirements:
  - id: "R1"
    must: "af backlog queue F-A F-B ... rewrites the ## Queue section to exactly the given order, one line per ID; it exits 1 with the file untouched on an unknown ID, a feature whose status is not backlog, or a duplicate ID; the file is byte-identical outside ## Queue and a rerun with the same list changes nothing"
    test: "python3 -m pytest tests/test_kickoff.py::test_backlog_queue_writer -q"
  - id: "R2"
    must: "/af:kickoff [paths...] reads the given foundation documents and interviews only the gaps (a full interview when none are given), and the resulting VISION draft is confirmed by the human before any file is written"
    manual: true
  - id: "R3"
    must: "the confirmed draft goes through one critic + advocate round in fresh context, synthesized under the planning skill's rule (accept findings, judge fixes, preserve intent), and the accepted and rejected findings land as one dated entry in product/decisions/LOG.md"
    manual: true
  - id: "R4"
    must: "kickoff recommends the formal or discovery exit with a stated reason and the human chooses; the discovery exit writes the sparred vision as product/VISION.md and then runs af init --discovery (which skips the existing file), appends each open question and each agreed first task (as 'first task: <task>') to BACKLOG Ideas via af backlog idea, and prints the exact /af:build \"<task>\" command for the first task"
    manual: true
  - id: "R5"
    must: "the formal exit runs af init, mints epics as parent features and the two or three clearest leaf features via af spec new --json (rough: two or three requirement bullets each), records everything else as Ideas, writes the order via af backlog queue, and commits nothing without the human's approval"
    manual: true
  - id: "R6"
    must: "commands/kickoff.md and skills/kickoff/SKILL.md exist, name the critic and advocate agents and both af init exits, and the plugin stays within the commands <=12 and skills <=8 budgets"
    test: "python3 -m pytest tests/test_kickoff.py::test_command_wiring -q"
---
## Why

Agentic AF is product management for agents, yet its loop starts at /af:spec — one feature at a time — with no step that forms the product vision the specs descend from. product/VISION.md is a required input of the /af:plan panel, and today every adopter writes it by hand or not at all (the [feedback] entry in BACKLOG Ideas: neither VISION.md nor ANTIPATTERNS.md is scaffolded, observed in two scratch repos). Kickoff is the front door: it reads whatever foundation documents the developer already has and interviews only the gaps, or interviews from scratch; the draft vision is sparred by the existing critic + advocate panel in fresh context so the human's intent is challenged before it hardens; then the repo exits into one of the two lifecycles that already exist — the formal loop (epics as parent features, the clearest first specs, an ordered Queue) or the F-020 discovery phase (sparred VISION, open questions and first tasks as Ideas) — because not everything can be specced before a prototype has taught the team what the product is. Kickoff recommends the exit with a stated reason; the human chooses. Everything git-visible goes through existing deterministic backends (af init, af init --discovery, af spec new --json, af backlog idea) plus one new writer, af backlog queue, since only groom-class commits may write BACKLOG.md and no ordered-Queue writer exists. First specs stay rough (2–3 bullets; /af:spec F-NNN deepens later) — depth follows certainty. Re-kickoff of an existing product is out of scope. Design history, structure only: the old framework's ag kickoff --review/--approve had the right review-before-write shape. Budget note: this is the 21st feature; the v1.0 ceiling of 20 is raised to 25 for the v1.1 line in this feature's own PR (MAX_FEATURES + LOG entry), by the human's decision of 2026-09-14.

## Notes / decisions

- 2026-09-14 seeded at /af:spec
- 2026-09-14 [Discovered] R4 as specced (one proto-plan stub per first task) collides with the F-020 build route: a committed proto-plan is a landed task (same-slug resume only applies to an UNCOMMITTED plan) and an uncommitted one fails the clean-tree precondition — so kickoff stubs would be skipped or block. Amended: the discovery exit records each agreed first task as a '- [idea] first task: <task>' Ideas line via af backlog idea and prints the exact /af:build "<task>" command for the first one; /af:build writes the proto-plan itself.
- 2026-09-21 [Discovered] Built 2026-09-21 (plan Commits entry 1, two implementer units). Tactical tradeoff recorded: the vision is sparred by the REUSED F-009 critic + advocate agents, reframed through the kickoff spawn prompt only (agents' files untouched); a dedicated vision-sparring agent is the strategic shape, deferred until first-use evidence shows the reframed panel misjudging visions (LOG 2026-09-21). Unit A deviations from plan prose, docs quote the implementation: unknown ids refused one at a time (singular message), all-blank Queue span written in add_idea's shape, parse-back guard refuses an unrenderable entry. Custom LOC 2814 -> 2854, exactly the plan's +40 ceiling.
- 2026-09-22 [Discovered] Activation checkpoint leg (a) run 2026-09-22 in /Users/tomas/code/af-ckpt-c: every structural leg passed (confirm before write, two fresh panel subagents with both verdict lines verbatim, disposition shown, skip: product/VISION.md (exists), LOG line after init, kickoff: then groom: commits, ten Ideas via the backend, next: /af:build printed, discovery dashboard). Content finding: the no-documents interview took a four-word seed, asked three batched multiple-choice rounds with session-invented options, and drafted; the human's core mechanic (crowd-sourced price observations, anonymous or logged-in, points against paid marketing) was never asked for and is absent from the VISION. Human's rule: the interview should be dynamic based on what is being discussed. R2's 'a full interview when none are given' now means: one free-text opener treated as the foundation document, then only the gaps, each question chosen from what was just said, one per turn, reflect-back before drafting; the vision bar is the session's private checklist and gains the core-mechanic item. Fixed as fix(F-021) route text before leg (b).
- 2026-09-22 [Discovered] Activation checkpoint leg (b) run 2026-09-22 in /Users/tomas/code/af-ckpt/af-ckpt-d on the first fixed text (9939109): one foundation document (pitch.md; the plan said two), zero commits. Every plan-named signature passed: pitch read in full, four gap questions one per turn, all free text, zero structured questions before the reflect-back; reflect-back confirmed, full draft shown, product/VISION.md written only after the human's confirmation; critic and advocate spawned in parallel as fresh subagents with absolute input paths, both verdict lines verbatim (shippable-once-fixed / qualified yes); disposition table and exit question in the SAME message (first fix confirmed firing); discovery recommended with a reason, human chose FORMAL; af init first with skip: no HEAD yet, LOG line after init, commit A kickoff: (proposed with an exclude-pitch option), init rerun wrote baseline.json; three epics minted before three leaves via af spec new --json - (leaves carry parent:, three requirements each; epics one manual requirement), eight Ideas and the Queue via af backlog idea / af backlog queue F-005 F-006 F-007 (leaves only, starter F-001 unqueued); af check --fast --changed ok in-session and af check --all --strict ok (7 features) run by the session in the scratch repo; commit B groom:. Two wobbles, fixed as the second fix(F-021): the pre-write confirm was a prose prompt answered 'ok' (hard line held, structured form skipped); Not-now and success suggestions were prose bullet lists where a multi-select fits. Human's rule recorded: checkboxes are handy but must not appear before the session understands the idea, or the options are invented; R2's 'confirmed by the human' means the structured confirm/amend question, never a prose prompt. Checkpoint complete; blocked: cleared in this commit.

## Acceptance review

(pending — written by the verifier at /af:done)
