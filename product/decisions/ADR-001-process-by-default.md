# ADR-001 — Process by default: the plugin carries the loop, the developer just talks

- Status: accepted 2026-09-26 (human decision in conversation; work items are `[idea]` intake,
  each an evolution of a shipped feature — features stand at 25/25)
- Supersedes: LOG 2026-08-23 "No Stop hook in v1" (re-entry was the promotion rule; this ADR
  is the human pre-empting it, recorded as such)
- Amends: ANTIPATTERNS rule 4 (the hook budget), VISION Values and Out of Scope
- Amended 2026-10-03 (Fable re-verification; LOG 2026-10-03), decision text left as accepted:
  decision 5 names `ci.yml` among the budget-raise files — a dead reference, the hook budget
  lives in `MAX_HOOKS` (af_lib/checks.py), CLAUDE.md and `test_exactly_two_hooks`; the F-004
  work item's "untraced source commits" count was dropped 2026-10-01 (LOG) and its Untested
  count shipped as F-020 R10; decision 8's per-session token-cost sentence is a consequence
  applied PR by PR (the F-017 Ideas line carries it), not a standing rule — no ANTIPATTERNS
  clause enforces it
- First ADR in this repo. `ADR-002` in older plans refers to the predecessor framework's
  involvement-mode ADR, not to a file here.

## Context

A developer who installs the plugin expects it to make Claude work better than plain Claude:
smaller, deliberate contexts; the repo's quality goals applied while coding; light
documentation produced as a side effect; a review before anything lands. Today every one of
those lives behind a command. The fifteen code-quality and security lenses are lines inside
the implementer prompt that only `/af:build` spawns; the verifier reads the quality docs only
at `/af:done`; the specialists and the auto-reviewer spawn only from loop commands; the
quality docs themselves exist only in the framework repo, so a plain session in an adopter
cannot even read them. Off the loop, an active plugin guarantees the session-start dashboard
and the git-tamper guard, nothing else.

In the discovery phase this bites hardest. The phase was built for speed, and its route
(`/af:build "<task>"`: proto-plan → fresh implementer with every lens → test-first → LOG line)
is the whole loop in light form — minus a review step. But it is a command a prototyping
developer must remember per task, which they will not; the honest description of discovery
today is "on and off": the plugin helps when invoked and is silent otherwise, and every task
done "off" is a capability the graduation harvest must reverse-engineer blind.

The 2026-08-23 decisions (no Stop hook, in-session hook budget = 2) rest on the predecessor's
history. What has aged: the premise that models ignore prose — current models follow a clear
CLAUDE.md reliably, which weakens the case for blocking hooks, not strengthens it. What has
not aged: position-based hooks get gamed; false positives push sessions toward workarounds
(observed 2026-09-14 and 2026-09-23 with the current guard, on Fable); accretion was an
organizational failure, not a model one. The number two was never the principle.

## Decision

1. **Principle (VISION Values).** The plugin takes care of the process. A developer never has
   to remember a command to get the framework's quality, context discipline or documentation;
   commands are the explicit spelling of what any session in an af repo does by default.
   Stated in the adopter CLAUDE.md block, which is the one text every session reads.

2. **Discovery runs the light loop by default.** In a discovery repo, any coding turn follows,
   without being asked: a short proto-plan (Task, Approach, Tests to write, Touches, Open —
   five lines is enough) → implementation with the code-quality and security lenses applied
   inline → a test wherever the code is testable, otherwise one `## Untested` line in the
   proto-plan (a visible ledger, never a refusal) → a fresh-context review of the diff before
   the commit is proposed → one `[proto]` LOG line → commit carrying plan + tests + code +
   LOG. `/af:build "<task>"` stays as the heavy form (fresh implementer subagent, max-3 fix
   loop) which the session itself recommends for tasks touching auth, data, security or
   anything hard to undo. The discovery test-first refusal is replaced by the Untested ledger;
   the dashboard counts Untested lines beside Open ones and the graduation harvest reads them
   as F-024's hardening list.

3. **Discovery gains the review step.** A fresh-context reviewer (the existing `auto-reviewer`
   with a discovery target, or a specialist over the diff) runs before every discovery commit
   is proposed; its findings are relayed verbatim and the human decides. Prose-tier, watched by
   the promotion rule, exactly like the formal route's context minimalism.

4. **Discovery guarantees the trace, not the route.** "Landed = tests green + a trace." One
   deterministic check, ~30 LOC, fail-closed: a commit range that touches source files must
   also touch a proto-plan or `product/decisions/LOG.md`. It runs in the discovery CI job, in a
   discovery pre-commit git hook (revising F-020 R1, which deliberately wired none — a solo
   developer committing to main has no other wall on this GitHub plan), and in-session as the
   Stop hook below. A stub proto-plan satisfies it; a stub is a trace, and that is the point.

5. **Hook budget 2 → 3; the number yields to the rule.** ANTIPATTERNS rule 4 now reads: every
   in-session hook is state-based (never position-based), readable, fail-closed, names the
   observed failure it answers, and enters by the promotion rule or an ADR; the budget is 3 and
   a fourth deletes one first. The third hook is a **Stop hook**: when the session stops with
   source files changed in the working tree and no proto-plan or LOG change beside them, it
   blocks the stop naming what is missing. It reads git state, not session position, so the
   2026-08-23 objection ("sessions are not work units") does not apply: the unit it guards is
   the working tree. Formal repos get the same hook with the formal trace (an in-progress
   feature file in the diff). Raising the budget is a `checks.py`, CLAUDE.md, ci.yml and
   `test_exactly_two_hooks` change in the hook's own PR, with this ADR as the LOG entry.

6. **The quality goals travel with the plugin.** `af init` vendors `docs/CODE_QUALITY.md`,
   `docs/SECURITY_PRINCIPLES.md` and the seeded `docs/lenses/*.md` into the adopter (`.new`
   on upgrade, like every managed file), and one always-on **lens skill** (skills 5 → 6 of 8)
   whose description says to load it whenever writing or reviewing code carries the fifteen
   lens lines and points at the vendored docs. The implementer template then references the
   skill instead of restating the lines — one source of truth, no second home.

7. **Formal repos route by intent.** A session asked to change code in a formal repo names the
   loop step itself: an existing in-progress feature → continue its build; a queued feature →
   `/af:build F-NNN`; a new capability → `/af:spec` first; a one-line fix to a shipped
   feature's owns → the smallest legal route (evolve + build), never a bare edit. The adopter
   CLAUDE.md block says this in one line; the gate remains the wall.

8. **Context discipline stays the default, not a feature.** The session-start dashboard, the
   five-line CLAUDE.md block, per-task inputs (proto-plan + Touches in discovery; the five
   inputs in formal) and minimal skill descriptions are how the plugin keeps a session's
   context small without the developer asking. Any addition to what a session loads by
   default must state its per-session token cost (the ECC review's measure: ours ≈1.1k tokens
   of descriptions per session).

## Consequences

- Discovery becomes honest about its promise: artifacts always exist (plan, trace, review
  record, tests where testable); their quality is judgment, owned at graduation by F-024's
  hardening and the verifier. "Off" mode disappears — the light loop is what every turn does.
- Adopters see one more hook, one more skill and three more vendored docs; the per-session
  context cost of the skill description must be measured and stated in its PR.
- The route's ceremony drops: no fresh subagent for ordinary tasks, no refusal for untestable
  spikes. The fresh subagent is recommended, not required, in discovery.
- F-020's checkpoint evidence for the test-first refusal becomes historical; the Untested
  ledger needs its own checkpoint leg.

## Rejected

- **A PreToolUse hook blocking source edits until a proto-plan exists.** Position-based,
  circumventable by a stub written to unblock rather than to plan, fires on every edit, and
  fights the model instead of helping it. The Stop hook checks the same fact once, at the end.
- **Heavy ceremony on every edit** (fresh subagent, test-first refusal, commit proposal per
  task). The human rejected it for spikes; a process that is skipped is not a process.
- **Guaranteeing review by hook.** A reviewer is a subagent spawn; no hook can make one
  happen. Prose plus the promotion rule, as for every other spawn in the framework.
- **Keeping "hooks = 2" as a value.** It was a number standing in for a principle; the
  principle is now written down and the number follows it.

## Work items (Ideas, tagged "ADR-001")

F-020 evolution (light loop by default, Untested ledger, review step, discovery pre-commit +
trace check in CI) · F-006 evolution (Stop hook, budget 3, ANTIPATTERNS/CLAUDE/checks edits) ·
F-005 evolution (vendor the quality docs and lenses) · F-017 evolution (always-on lens skill;
implementer template points at it) · F-004 evolution (dashboard counts Untested lines and
untraced source commits) · adopter CLAUDE.md block rewrite (both phases: process-by-default
line, route-by-intent line) riding F-005.
