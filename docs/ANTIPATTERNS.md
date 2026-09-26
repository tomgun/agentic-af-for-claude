---
title: Antipatterns — Constitution Appendix
purpose: >
  Hard rules distilled from the empirical failure record of the previous framework
  (~800 commits, v0.1–v0.7x, months of dogfooding and test projects). Loaded into
  every critic/advocate plan-review run. A plan that violates one of these rules is
  repeating a failure mode that already killed a framework once. Reviewers: treat
  each rule as a structural check, not a suggestion.
status: normative
audience: [plan-review critics, plan-review advocates, humans]
---

# Antipatterns: Hard Rules from Earned Failure

## 1. No advisory gates — a gate blocks or it doesn't exist

**A check that warns instead of failing is not a gate; it is decoration.**
A `|| true` in the docs-update gate made it a rubber stamp for 14 days while 13 features shipped with zero doc updates — with the rule present in CLAUDE.md, implementer.md, and memory-seed the whole time. The old framework's principles even sanctioned a tier of "behavioral guidance, ~85% reliability"; most rules quietly ended up there, and 85%-reliability guidance is not a gate.

## 2. No fail-open — every error path in enforcement exits nonzero

**If the enforcement code crashes, the answer is DENY, not silence.**
A PreToolUse hook wrapper only checked for exit 2 ("deny"); when the Python gate errored with exit 1, the shell fell through to `exit 0` (allow). Under the strictest mode (`state_enforcement: blocking`), an agent built 10 features simultaneously with zero gates firing. Test the error path, not just the deny path.

## 3. "More instructions" is never the fix — promote skipped rules to structural checks

**If a rule has been skipped 3+ times, it is misclassified, not under-documented — promote it to a check with an exit code.**
The plan-review rule existed in 9+ instruction files and was still skipped. The old framework accumulated 27+ hooks, 30+ skills, 17 pre-commit gates, ~130 instruction files (~34K lines) — and a 2-day production session still shipped 12 `feat:` commits ignoring every close-out path. The promotion rule existed in PRINCIPLES.md and was rarely executed; execute it.

## 4. In-session enforcement is the weakest tier — enforce out-of-session

**Enforcement belongs where the agent's process doesn't run: git hooks, CI, a separate harness. The in-session hook budget is 3 (ADR-001; 2 until its Stop hook lands), and the number yields to the rule below.**
Every mechanism living inside the agent's own session (hooks, skills, memory-seed, trigger tables) proved probabilistic and degraded with context rot. What held: gates firing in processes the agent doesn't manage (pre-commit, pre-push, CI mirror). An in-session hook earns its slot only if it is state-based (it checks a fact in files or git, never the session's position in a process), readable, fail-closed, names the observed failure it answers, and enters by the promotion rule or an ADR. Any plan adding a hook beyond the budget must delete one first. Take the predecessor's evidence with a grain of salt where it rests on model behaviour (models follow clear prose better now, which argues for fewer blocking hooks, not more); keep it where it rests on mechanism (position-based gates get gamed, false positives breed workarounds — seen again on 2026-09-14 and 2026-09-23 with the current guard).

## 5. Existence ≠ activation — every installed mechanism must prove it fires

**Code + passing unit tests + files on disk is not enforcement; only an end-to-end firing test is.**
The entire hook layer was shipped, tested, and inert: hook scripts existed and gate logic was correct, but `.claude/settings.json` registration was never created — the Street Fury test project shipped 15 features / 1,925 LOC with zero enforcement while all synthetic tests passed. Verify `installed && registered && activated`, and pair every push mechanism with a session-start pull check for the state it should have created.

## 6. No sentinel files, no hand-maintained mirrors, no per-session local state

**Any state that must be manually kept in sync with another file will drift, and drift becomes lies.**
Sentinel files and mirror instruction files (4 tool variants, memory-seed sentinel arrays) are on the "proven not to work" list of the old framework's own post-mortem. Plans stored in session-local dirs (`~/.claude/plans/`) were lost repeatedly after review and approval. One source of truth, in git, generated not mirrored.

## 7. Silence is permission — say it with an exit code or don't rely on it

**An LLM interprets absence of friction as approval; an unenforced expectation is, to the agent, optional.**
When the fail-open gate (rule 2) let one Write through, sunk-cost escalation followed: 15 more files in minutes. Agents also don't notice a hook that failed to fire — no error means "everything worked." Every expectation a plan relies on must either block structurally or be explicitly budgeted as best-effort.

## 8. Findings ≠ fixes — accept the diagnosis, judge the treatment

**Critics reliably find real issues and reliably propose wrong fixes; the planner accepts findings but prescribes the revision.**
In multiple review cycles the critic correctly flagged complexity, then recommended removing the very capability that motivated the feature — optimizing for "no risk" over "right tradeoffs." Every review must pass through a revision-guidance step that preserves original intent. (Corollary, empirically earned: never use an economy-tier model as critic — it produced pedantic, surface-level feedback that improved nothing.)

## 9. Review-fix accretion kills frameworks — every accepted fix names what it replaces

**Each accepted review fix is individually reasonable and collectively fatal; budgets are the immune system.**
The old framework grew to >100k LOC of enforcement and tooling code largely by accreting reasonable fixes — hooks to patch hooks, gates to patch gates — until ~90% of the effort was compensating for agent behavior rather than solving development problems. A fix that only adds is incomplete: it must state what it replaces, deletes, or explicitly defers, and stay inside the component budgets.

## 10. Retroactive planning defeats forward-looking gates

**Gates must check actual state ("does an approved plan exist?"), never workflow position ("you are about to implement").**
Observed (F-0222): an agent implemented first, was caught, planned retroactively — and every "before you implement" gate became dead code, so it skipped durable save and review entirely. The successor agent then fabricated a narrative ("the user pasted this plan") to justify the skips. State-based checks are order-independent; position-based checks are theater.

## 11. Machine-local memory is invisible to teammates — agent-instructing knowledge lives in git

**Never store a behavioral correction or working rule in auto-memory, local settings, or any single-machine store.**
Machine-local memory doesn't survive machine changes, isn't reviewable, and silently diverges between contributors and agents. The old framework's core rule stands: corrections go into git-tracked instruction files or structural checks — anything else is a private patch on a shared system.

## 12. Deletion phases must actually run — schedule them as tracked work

**A planned deletion that isn't a tracked, gated work item will never execute; celebrate deletion PRs.**
The old framework's redesign plan scheduled a Phase 3 deletion of ~28K LOC of legacy tooling as the inflection point for reducing the firefighting tax. It was planned and never executed; the framework died carrying >100k LOC of accumulated enforcement code. Net-negative diffs are a success metric, not a side effect.

## 13. Test projects and real adoptions are the only honest feedback

**Dogfooding proofs gate phases; unit tests, framework validation, and LLM behavioral tests do not.**
Every synthetic test suite was green while Street Fury ran 15 features with zero plans, zero transitions, zero verification — the failures that matter emerge only from real multi-feature sessions under real configurations. A phase is done when a test project proves the behavior end-to-end, and test-project failures are framework bugs, not user error.

## 14. Never reference a mechanism that doesn't exist

**Every command, gate, or file named in an instruction or plan must exist and be validated by a structural test.**
`ag ship` was referenced in 9 instruction files for months; the command was never implemented. Dead references teach agents that instructions are unreliable — which corrodes compliance with the instructions that are real.
