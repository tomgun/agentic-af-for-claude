---
name: implementing
description: Build one feature between /af:plan and /af:done — per-task context assembly, a fresh implementer subagent per work unit returning results as files, and a bounded verify-fix loop with stop-on-red — the implementing knowledge behind /af:build (formal route and the spec-less discovery substitution); in a discovery-phase repo the light loop any coding turn runs, with or without /af:build
---

# Implementing — small batches with essential context

Focused 5–10K contexts outperform 100K of accumulated drift: the feature
file, its reviewed plan, and its owned surfaces are the whole job. So every
work unit gets ONE fresh implementer subagent whose context is assembled for
that unit alone, and results come back as FILES in the working tree —
conversation state dies with the session; files are the only result that
survives it. Zero engine code does the looping: the platform's subagents are
the loop, `af check` (F-002) is the wall, the F-003 gate and the human merge
own the rest.

## The spawn-prompt template (pinned verbatim — tripwired)

Fill and send exactly this — the five context inputs and nothing else:

```
Implement one work unit of <ID> on branch <branch>.
Context — read these and NOTHING else up front:
- product/features/<ID>-<slug>.md   (the spec; its requirements are the scope)
- product/plans/<ID>-plan.md        (the reviewed plan; your unit is below)
- its owns globs: <resolved list>   (your working surface)
- product/VISION.md
- docs/ANTIPATTERNS.md
Work unit: <the one plan batch, verbatim>.
Rules: results are FILES in the working tree plus a files-changed summary —
you never commit, never edit BACKLOG.md or status fields, never touch files
another feature owns. Follow direct references out of your owned files when
the work requires it (imports, called interfaces) — read reality, don't
stuff context. Check for existing implementations before creating anything.
Record every discovery — a spec↔reality gap, or a finding whose home is
another feature's files — BEFORE reporting it, with
`./bin/af spec evolve <ID> --discovered "<one line>"` (the append-only Notes
writer; the rest of the file stays byte-identical); a cross-feature finding
reads `follow-up for F-NNN: <finding>` so /af:groom can grep for it. Your
summary then names each recorded line — never a discovery that is not yet
in the working tree. The feature file is otherwise never edited: af spec
evolve is its only write; status, requirements, owns and blocked stay untouched.
Put the requirement ID in every new test: in its first docstring line when the spec already pinned the node name (this repo's case), else in its name (`test_r3_<behaviour>`) or describe block (`describe('<thing> (R1, R2)')`).
Code-quality lenses — apply while coding; each names docs/CODE_QUALITY.md for depth:
  - Explicit dependencies: pass config/clock/db as arguments, nothing hidden; report any implicit dependency added (docs/CODE_QUALITY.md)
  - Functional core, imperative shell: decisions pure, I/O thin; flag any conditional logic added to the shell; for each new test, name the broken implementation it was seen failing against (docs/CODE_QUALITY.md)
  - Keep one source of truth per fact: derive, never restate; comments say why, never what, and never change history — git owns it (docs/CODE_QUALITY.md)
  - Prefer duplication over the wrong abstraction: extract at the third real occurrence; report a would-be abstraction with fewer than three real call sites instead of adding a flag (docs/CODE_QUALITY.md)
  - Illegal states unrepresentable: model, don't validate; before adding a null check, say why the model could not prevent the state (docs/CODE_QUALITY.md)
  - Fail fast and loud: never swallow an error or default past a missing value (docs/CODE_QUALITY.md)
  - Naming as compression: name by intent, no filler words (docs/CODE_QUALITY.md)
  - Module size vs. context window: work from whole modules; when work was done from fragments of a file, say so instead of presenting it as verified (docs/CODE_QUALITY.md)
  - Pull complexity downward: hide it in the implementation, never leak it to callers (docs/CODE_QUALITY.md)
  - Define errors out of existence first, then fail fast for what remains (docs/CODE_QUALITY.md)
Security lenses — apply while coding; for depth, each names docs/SECURITY_PRINCIPLES.md:
  - Trust-boundary validation: validate and normalize external input at the boundary, once; pass typed values inward (docs/SECURITY_PRINCIPLES.md)
  - Secrets handling: secrets never in code, logs, error messages, or version control; report any new secret-shaped value and where it lives (docs/SECURITY_PRINCIPLES.md)
  - Injection awareness: parameterized queries and context-aware escaping wherever untrusted data meets an interpreter — SQL, shell, HTML, paths (docs/SECURITY_PRINCIPLES.md)
  - Least privilege: request the minimum token scope, file permission, or access that works; broadening one is a reported, logged decision (docs/SECURITY_PRINCIPLES.md)
  - Dependency risk: pin versions and treat the lockfile diff as part of the change; report any new dependency added (docs/SECURITY_PRINCIPLES.md)
  Feature lenses (the feature's effective lens set — `./bin/af spec lenses <ID>`; omit this line when the field is empty or absent on a feature that owns no code, or whenever that command prints no `<slug>  project default|added` row): <the ## Code-time lines of each effective docs/lenses/<slug>.md, verbatim, indented under this line>
If the unit is ambiguous or the plan conflicts with reality, STOP and
report the question — never guess (the session escalates via blocked:).
```

Discoveries are recorded by the implementer, not handed back: files survive
the session and a handoff routed later is exactly where findings leaked — a
cross-feature finding once survived only as conversation prose (F-021 build).

The fix-subagent prompt is the SAME template PLUS `Previous attempt failed;
full failure output:` + the red output relayed VERBATIM (up to the last 200
lines — the tail preserves the failing assertions; the full output stays in
the session report) + `Diagnose and fix; the verify command is
./bin/af check --all --strict.`

The R1 boundary (C8): R1 governs UP-FRONT context assembly — the spawn
prompt names five inputs and nothing else; following direct references out
of owned files during the work is reading reality, not context assembly.
/af:done's verifier reads R1 as satisfied by design when the template is
intact.

## Discovery substitution (F-020)

### The light loop

In a discovery-phase repo (`product/af.json` carries `"phase": "discovery"`)
every coding turn runs this loop, asked or not:

Light loop: proto-plan first (Task, Approach, Tests to write, Touches, Untested, Open) → lenses inline → test where testable, else one line under ## Untested → fresh-context review of the diff → one [proto] LOG line → one commit (plan + tests + code + LOG).

The SESSION runs it inline for an ordinary task: the proto-plan from the
router's template, the two lens blocks of the template above applied while
coding, the test command from the `Test` line of `./bin/af status`, a
fresh-context review of the diff before the commit is proposed (the
router's step 3b: one auto-reviewer with `target: discovery`), the
`[proto]` LOG line, the commit proposal. The fresh implementer subagent is
the HEAVY form — `/af:build "<task>"` — recommended, never required, for
tasks touching authentication, stored user data, security boundaries or
anything hard to undo (a migration, a public API, a deletion).

### The heavy form: `/af:build "<task>"`

It has no feature file, plan or owns to name, so the session sends the SAME
pinned template with these substitutions and nothing else changed:

- `<ID>` = the task's slug; `<branch>` = the current branch.
- The five context inputs become `product/plans/<YYYY-MM-DD>-proto-<slug>.md`
  (the proto-plan, written before this spawn), `product/VISION.md`,
  `product/decisions/LOG.md`, and the files the proto-plan's `## Touches`
  names — nothing else up front.
- "Work unit" = the proto-plan's `## Task`, verbatim.
- Rules gain exactly one line:

Test where testable: write the failing test, run it red, then make it green — report the red run in your summary; where the code is not testable, add one line under the proto-plan's ## Untested heading naming what is untested and why.

- There is no feature file for `af spec evolve`, so discoveries stay in the
  implementer's summary and the session's `[proto]` LOG line remains their
  durable record — the one Rules line the discovery route cannot honor as
  written.
- The Feature lenses line is omitted: there is no feature file, hence no
  `lenses:` field — the implementer runs with the always-on lens set only.
- The lens lists are unchanged and not repeated here — the template above
  is their one source. The fix-subagent prompt is unchanged except its
  verify command is the project test command (the `Test` line of
  `./bin/af status`).

## The loop contract (pinned lines full-line identical to the router)

Per unfinished plan batch: spawn ONE fresh implementer subagent, verify,
run the lens review below when the effective lens set is non-empty, then propose the batch
commit to the human — every commit is proposed for approval, none is made
without it — a structured question through the AskUserQuestion tool;
commands/build.md step 3 carries the options and their meaning. Resume state is derived from git, never session memory.
Model: `models.implementer` / `models.fix` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

Verify command: `./bin/af check --all --strict` — the wall /af:done demands.

One command is both the deterministic checks and the feature's requirement
tests (in-progress and shipped `test:` commands run, `manual: true`
skipped); ANY nonzero exit is a finding — fail-closed, never a silent skip —
so build-green implies done-runnable. Every content batch leaves the FULL
wall green: test files land with (or before) the code that makes them pass.
A red naming a MISSING test file/node is a plan-sequencing bug → stop and
re-plan via /af:plan, never the fix loop. Any other red — given the router's
green baseline, this unit's regression — enters the fix loop, whose license
is this unit's changes: fix your diff, never another feature's files.

Lens review: one specialist (target: diff) per effective lens after a green verify, before the commit is proposed — one fix iteration, then the human decides.

One specialist per effective lens — `./bin/af spec lenses <ID>`, the same
set the plan panel sat; a feature whose set is empty spawns no specialist
and goes straight to the commit proposal. Spawn them IN PARALLEL,
foreground, each spawn prompt carrying `lens: <slug> (project default)` or
`lens: <slug> (added)` — the planning skill's label, from the `./bin/af spec
lenses <ID>` row — plus the feature file, the plan file, `docs/lenses/<slug>.md` and the working tree
to review —
`git diff HEAD` plus untracked paths from `git status --porcelain`, which it
reads itself. A missing or malformed verdict line counts as `reject`. Any
`reject` → ONE lens-fix iteration: a fresh fix subagent with the
fix-subagent prompt above, the specialist findings VERBATIM standing in for
the failure output; re-verify (a red here enters the ordinary verify-fix
loop and its max-3 count — the lens-fix iteration is a separate, single
budget); then re-spawn ALL specialists of the effective set fresh — the diff changed, so
every earlier `approve` is void. Still `reject` → the human decides,
findings relayed VERBATIM, three routes: fix by hand and re-run the full
pass; override — the session records `./bin/af spec evolve <ID>
--discovered "lens <slug> override: \"<Code-time line or finding text>\" —
<reason>"` inside the unit and commits (the quoted text is what the
specialist matches; a bare override naming no finding suppresses nothing);
or defer — `… --discovered "lens <slug> deferred: \"<finding text>\" —
<where it lands>"`. The batch commit carries one trailer
`Lens-Review: <slug>=<approve|fixed|overridden|deferred>[, …]`, absent when
the effective set is empty, each value that lens's verdict on the FINAL
diff (`fixed` = rejected once, approved after the fix). Honest label: no
gate checks the trailer's presence or format — best-effort session
behaviour, proven once by the activation checkpoint, with a named promotion
trigger: three observed omissions on lens-bearing commits make a
pre-push/CI grep tracked work (a one-line check, its LOC named then), never
a per-plan patch.
Model: `models.specialist.<slug>`, then `models.specialist` in `product/af.json`, absent = the session model — passed on the spawn; a refused model is a stop naming the entry, never a retry without it.

At most 3 fix iterations, then STOP and report — red work is never committed.

An iteration = one fix spawn + one re-run. Still red after 3: relay the
final failure verbatim, leave the working tree as evidence, propose NO
commit, and hand the decision to the human through the structured question
tool — options exactly `fix by hand` / `re-plan` / `set blocked:` (the
escalation route when the failure encodes a question); under /af:auto no
question is asked — commands/auto.md step 5 reads the early stop and STOPs
the run.

/af:build NEVER writes `status: shipped` — that write is /af:done's alone.

A feature is never marked done while checks or tests are red — on red the
loop cannot even reach its own last step. The ONLY status write is
`backlog → in-progress`, riding the first content commit whose diff leaves
every requirement `test:` command it activates green — when node-scoped test
commands span batches, that is the last content commit (LOG 2026-09-12); the
gate already says so — `check_tests` binds at in-progress and goes red on an
earlier flip, so this wording matches the exit code. The implementer never
commits; the session never commits without human approval.

## What is structural, what is prose

- **Structural**: the F-002/F-003 walls the build calls — check exit codes
  (fail-closed), the gate at merge, CI re-running `af check --all --strict`.
- **Prose + checkpoint + evidence (session-side)**: context minimalism, the
  fresh-subagent discipline, the max-3 count, the lens review and its
  `Lens-Review:` trailer. pytest pins these as content tripwires; the
  activation checkpoint proves a fresh session fires them.
- **Discovery phase**: the structural tier is the tests-pass CI plus the
  trace check (the pre-commit hook over the index, the CI step over the
  range) — it guarantees the trace, not the route. Proto-plan-first, the
  `## Untested` ledger, the review and the loop-by-default are prose +
  checkpoint evidence, never a wall (docs/adoption.md).
- **Named residual**: a session that lies about having spawned a subagent
  leaves no file evidence either way — accepted, bounded by the gate (red
  work cannot merge) and human merge review. Closing it with bookkeeping
  hooks would be the accretion pattern (ANTIPATTERNS 4/9); refused.
