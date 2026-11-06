---
summary: "The loop's user-facing doc — /af:kickoff (F-021): the optional front step, a sparred VISION.md and the formal or discovery exit; /af:spec (F-008): interview + evolve modes, the JSON handoff, honest enforcement splits, the harvest mode of a graduating repo and that phase's `af spec new` refusals (F-020, F-024); /af:plan (F-009): the dialectical review panel, synthesis rule, round cap, the consensus loop (F-022), specialist lenses (F-023); /af:build (F-012): per-task context assembly, fresh implementer subagents, the bounded verify-fix loop, the spec-less discovery route (F-020); /af:done (F-011): checks-first, the verifier as sole verdict writer, the guarded one-commit flip, the harvest route that ships the tested half of a graduating prototype and skips the queued rest by name (F-020, F-024); the self-hosting ratchet"
---

# The workflow loop

The loop is `/af:spec` → `/af:plan` → `/af:build` → `/af:done` (CLAUDE.md),
with `/af:kickoff` as the optional front step for a product that has no
vision yet. This file documents each loop command as it ships (shared docs
ownership is deliberate; the gate checks intersection, not exclusivity). It
now covers the front step, all four loop commands and /af:groom:

## `/af:kickoff` — product kickoff (F-021)

The step before the loop, for a repo with no `product/VISION.md`: form the
vision, spar it, choose a lifecycle. Full contract in [kickoff](kickoff.md).

| You type | What happens |
|---|---|
| `/af:kickoff` | State-based preconditions (a git repo; no VISION.md or init's untouched skeleton; not af-managed, or freshly initialised by `/af:init`) → the `kickoff` skill runs a dynamic interview (documents read first, or one free-text opener; then only the gaps in its vision bar, one question per turn, reflect-back before drafting) → the full draft is confirmed by the human → written to `product/VISION.md` → `critic` + `advocate` spawned in parallel, fresh context, reframed to judge a vision (both verdict lines verbatim or stop; one round, never two) → disposition and revised sections shown → the exit recommended with one reason, the human chooses |
| `/af:kickoff <paths…>` | The same, but the foundation documents are read in full first and the interview asks only about gaps in the bar |
| exit: **discovery** | `af init --discovery` (the sparred vision survives: `skip: product/VISION.md (exists)`) → LOG line → commit A (`kickoff:`) → open questions and `first task: <task>` lines via `af backlog idea` → commit B (`groom:`) → `next: /af:build "<first task>"` |
| exit: **formal** | `af init` FIRST → LOG line → epics and the 2–3 clearest leaf features via `af spec new --json -` (the skill's verbatim payloads, 2–3 bullets each) → the rest as Ideas → `af backlog queue <leaf ids>` → `af check --fast --changed` → commit B (`groom:`) |

### What pytest proves here — and what it doesn't

The one backend addition, `af backlog queue`, is pytest-pinned byte-for-byte
([backlog](backlog.md)); the skill's payloads and the router's `af`
invocations run through the real backend and parser; the surfaces are content
tripwires. Firing is the activation checkpoint's; whether the vision is right
and the panel judged it usefully is the verifier's and the human's. The
reused critic + advocate panel is a named tradeoff — a dedicated
vision-sparring agent is deferred behind first-use evidence (LOG 2026-09-21).

## `/af:spec` — spec elicitation (F-008)

The PM front door: turn a rough idea into an acceptance-shaped feature file, and
flow implementation-time reality back into it. The LLM owns the conversation;
the deterministic `af spec` backend owns everything git-visible. Neither half
pretends to do the other's job.

| You type | Mode | What happens |
|---|---|---|
| `/af:spec` or `/af:spec "an idea"` | interview | The `spec-writing` skill runs the interview (idea → goal → personas → requirements → owns → lenses → open questions; the lens step presents the project default set every code-owning feature gets, lists every other `docs/lenses/*.md` intent and the catalog in `docs/spec-format.md` ([spec-format](spec-format.md), a managed copy `af init` installs — F-005), and asks only for additions and reasoned drops (`<slug>: off — <reason>`) — the effective set, F-023), emits a JSON handoff, and calls `af spec new --json -` — the backend mints the ID, renders the file, and self-validates by re-parsing its own output → the `spec(F-NNN)` commit proposed as /af:build's structured question (R5) |
| `/af:spec F-NNN` (or `NFR-NNN`) | evolve | Findings are appended as dated `[Discovered]` entries via `af spec evolve F-NNN --discovered "<one line>"`; the rest of the file stays byte-identical. Requirement rewording is an LLM edit to the same file, validated by `af check --fast --changed` → the evolve commit proposed as /af:build's structured question (R5) |
| `/af:spec --harvest` (a graduating repo — see [adoption](adoption.md), "Graduating") | harvest | State-based preconditions: `product/af.json` carries `"phase": "graduating"` (`./bin/af status` renders the GRADUATING header), `product/baseline.json` exists, every feature file other than the starter is `backlog` (re-entrant: a partial run resumes; IDs already present are never re-proposed). ONE fresh subagent reads `git ls-files`, VISION.md, LOG.md, every proto-plan with its non-struck `## Untested` lines, the Ideas and the code the proto-plans touch, and writes exactly one file — `product/plans/harvest-<YYYY-MM-DD>.json`, a JSON array of `af spec new` handoffs, one per observed capability, **sorted by evidence**: `tested` = every `test:` node passes NOW the way `check_tests` runs it (argv, no shell — run before it is written; a command `_argv` refuses is rewritten as one argv, never a fabricated node); `untested` = at least one `test:` node names a file absent from `git ls-files` (a proto-plan's non-struck `## Untested` line names the behaviour, or no test exists); the tag is read off the nodes, never a key in the handoff, and a harvested proposal's `lenses` is `[]` — its `test:` nodes name the file and node the hardening plan will create, under the directory the CI test command runs (`tests/` when none exists), e.g. `python3 -m pytest tests/test_<slug>.py::test_<behaviour> -q`, its `owns.tests` names that same not-yet-existing file, and its `why` quotes the ledger line; `"manual": true` only for behaviour no test could assert, never a node claimed to pass. `must` = observed behaviour; `owns.code`/`owns.docs` globs name paths in `git ls-files`; `why` quotes the trail. The human confirms, edits, or strikes each proposal (an empty `owns.tests` is refused here — the finish refuses an unwatched shipped feature); each confirmed entry is piped to `af spec new --harvest --json -`, then `af check --fast --changed`; one proposed commit carries the minted files plus the JSON (`spec(harvest): <N> features from the prototype`). Then ONE separate `groom:` commit, /af:kickoff's precedent: `af backlog queue <ID> [<ID> ...]` over the untested IDs in ID order (the starter stays unqueued), `af check --fast --changed`, `groom(harvest): queue <N> features for hardening` — both commits proposed as /af:build's structured question (R5). Next: `/af:done --harvest` |
| `af spec new` in a graduating repo — whatever route ends in the backend's mint (F-024 R2) | refusal | The backend reads the phase before stdin. Without `--harvest` it exits 1 and writes nothing: `af spec: graduating phase — new specs wait until the hardening queue is paid (./bin/af status shows what is open); harvest proposals pass --harvest; finish: ./bin/af init --graduate`. `--harvest` outside the graduating phase is refused the same way — no phase licenses it: `af spec: --harvest is the graduating phase's flag — this repo is not graduating (./bin/af status shows the phase)`. An INVALID `product/af.json` refuses with or without the flag: `af spec: product/af.json is unparseable or carries an unknown phase — fix it before af spec new (./bin/af check names the error)`. All three on stderr, exit 1, nothing read, nothing written; `af spec evolve` is unaffected. A spec minted without the flag is one more feature the finish refuses to close ([adoption](adoption.md), "Finishing") |

The feature file is never hand-written: the backend refuses schema-invalid
input, existing IDs, existing paths, and injection into gate-trusted body
sections (multi-line `--discovered` text, `#`-leading lines in `why`). An
unknown ID in evolve mode is refused with the known IDs listed — no second file
is ever created for the same ID. Rough starts are valid: 2–3 requirement
bullets are a spec. Open interview questions land verbatim in `blocked:`, never
in guesses.

## What the backend proves — and what it doesn't

The split is the same one /af:init established, and it is worth being blunt
about:

- **Backend (pytest-asserted)**: schema validity, ID minting, rendering,
  evolve-in-place mechanics, refusal paths. `af spec new` re-parses its own
  render and compares deep equality before writing — a mismatch refuses the
  write.
- **Content quality (not pytest-assertable)**: whether the requirements are the
  *right* requirements is owned by plan review (critic + advocate), the
  verifier at /af:done, and the human who merges. No test claims otherwise.
- **Harvest mode (F-020 R6, F-024 R5, manual)**: pytest pins the router's route
  and the skill's content bar as tripwires (the three state preconditions with
  the graduating phase, the single write, the argv rule with its refused
  example, the `tested`/`untested` tags, the `--harvest` mint flag, "confirms,
  edits, or strikes"); the three `af spec new` refusals in the table are backend
  behaviour, pytest-asserted (F-024 R2); whether the proposals are the right
  capabilities, honestly sorted, is the activation checkpoint's and the human's.
- **The no-BACKLOG rule (R4)**: /af:spec never edits `product/BACKLOG.md` —
  queue changes ride only in groom commits. The backend structurally cannot
  touch it, and a pytest tripwire asserts that stays true; the LLM half (a
  command session editing BACKLOG.md by hand) is prose-enforced in the command
  router and verifier-checked. If it recurs, the promotion rule applies: it
  becomes a gate check, not another instruction.

## ID minting — semantics and accepted limits

Next ID = **max existing + 1**, per type (F- vs NFR-), scanning
`product/features/**` frontmatter on the current checkout. Never gap-filling: a
retired or renamed ID stays dead, because resurrecting it collides with
history. An unparseable feature file fails the scan closed (exit 1 naming the
file) — minting never proceeds over an unreadable ID space.

When `gh` is available and authenticated, open PRs' changed files are folded
into the max (`gh pr list --state open --limit 200 --json files`, 10s timeout).
Any `gh` failure — absence, auth, timeout, malformed JSON — degrades silently
to local-only. That silence is safe **only as a pair** with the duplicate-ID
gate check, which stays the fail-closed catch for parallel minting.

Accepted limits, stated plainly:

- `gh`'s `files` field truncates at ~100 files per PR — an ID added deep in a
  huge PR can be missed.
- Beyond 200 open PRs, the rest are unscanned.

In both cases the merge-time duplicate-ID gate still catches the collision;
minting is collision-averse, the gate is collision-proof.

## Minimum checker version

Adopters run /af:spec against their **vendored** `bin/af`. A copy vendored
before F-008 has no `spec` subcommand: /af:spec stops on the
unknown-subcommand error and instructs `af init --upgrade` — it never
hand-writes the file as a workaround. (Honest label: this stop is
prose-enforced in the command router and verifier-checked, not a structural
gate.)

## `/af:plan` — plan review consensus loop (F-009, F-022)

The empirically-kept mechanism: fresh-context critic + advocate over a
git-tracked plan, synthesized under a rule that guards against review-fix
accretion — the pattern that killed the predecessor framework.

| You type | What happens |
|---|---|
| `/af:plan F-NNN` | The `planning` skill drafts the plan and SAVES it to `product/plans/F-NNN-plan.md` before any review (plans are git artifacts, never conversation state), then spawns the `critic` and `advocate` subagents in parallel — fresh context, exactly five inputs each: the plan, the feature file, VISION.md, ANTIPATTERNS.md, docs/ARCHITECTURE_PRINCIPLES.md, plus `docs/domain/<platform>.md` per matched `platforms:` entry — and, in the same message, the specialists of the next row |
| `/af:plan F-NNN` on a feature whose effective lens set is non-empty | One `specialist` per lens in the feature's effective set joins critic + advocate, never replacing them — `./bin/af spec lenses F-NNN` prints that set: the project defaults for a code-owning feature plus the file's `lenses:` additions minus its reasoned drops. Same five inputs plus its lens doc `docs/lenses/<slug>.md` (loaded at the plan's draft too, where `## Design` answers each lens in a `### Lens self-report`; every catalog starter is seeded by `af init` under `docs/lenses/` with its `## Project specifics` reset — a missing one is a deleted seed, restored by rerunning the plugin's `af init`, never a hand copy (F-005) — and its specifics are filled with the human, a lens outside the catalog is generated just-in-time under the platform-doc rules — either way committed with the plan), `<slug>-n` findings, same disposition table, same convergence test. No flag selects reviewers; the effective set does |
| `/af:plan F-NNN --rounds N` | Sets the round cap to N (default 3, ceiling 5; anything else is refused). `--rounds 1` is the forced happy path — a clean first round or `blocked:`, because a round-1 blocker or contest has no audit round |

Synthesis follows the pinned rule — accept findings, judge fixes, preserve
intent; every accepted fix states what it replaces or defers — and lands as a
`## Review` section: per-reviewer verdicts inline plus a findings-disposition
table covering every finding. The panel then runs as a bounded consensus
loop rather than a fixed number of steps. After each round the skill
evaluates, in order: missing or off-vocabulary verdicts count as reject; a
round that raised a blocker or a contested finding is never the converging
round — one fresh audit round follows, its reviewers re-spawned with every
prior `## Review` round in the plan file and asked to verify the earlier
dispositions were honest and to rule on each carried blocker (finding IDs
from round 2 on are prefixed `r<N>`); otherwise the plan converges when
every verdict is in its accepting set, no blocker is disposed as rejected or
deferred, and no blocker is open; a full, ruling round in which the planner
accepted nothing new stops the loop as no progress; otherwise the next round
runs while rounds remain. **Default 3 rounds, `--rounds N` up to 5**; a
reject/no still standing at the cap, an unaudited blocker in the cap round,
a no-progress stop or a panel that could not report all escalate — the skill
sets `blocked:` naming the standing finding IDs, no planner override. A
later `/af:plan` on an escalated plan starts a new run (only after a human
has cleared `blocked:`), keeps the prior run's record and counts rounds
afresh. Every `## Review` ends with exactly one line, `outcome: converged
(round N)` or `outcome: escalated (round N)`: `/af:build` refuses a plan
whose last line is not the literal `outcome: converged`, and the verifier at
/af:done checks that line, the inline verdicts and that every `accepted`
disposition was actually applied.

### What pytest proves here — and what it doesn't

/af:plan ships zero backend code. pytest pins the instructions as content
tripwires (save-before-review ordering in the router text, the five-input
contract in the agent definitions, the synthesis rule verbatim, the Review
contract, the convergence test with its accepting sets asserted against the
agent files' own verdict lines, the round cap and the sweep of the old
two-round wording and of the retired persona flag). It never claims a
session obeys them: firing is proven
by the activation checkpoint, and whether a real synthesis actually followed
the rule is owned by the verifier at /af:done and the human merge. The
`outcome:` line is a text-tier check — read by the /af:build session and by
the verifier, never parsed by `af check` — promoted to a deterministic check
only on observed abuse (a plan built without the line, or a hand-written
`converged` over a standing reject).
`## Review` remains self-attested — accepted residual trust (verifier
cross-check + human merge review), with the promotion rule escalating to a
CI-run panel only on observed abuse.

Honest label for lenses: pytest pins the instructions only; that a
specialist is spawned beside critic + advocate, that its `<slug>-n` findings
land in the disposition table, that the `### Lens self-report` is present
and that a missing lens doc is minted with the plan are the four legs of
F-023's activation checkpoint, recorded as dated Notes entries on that
feature when observed. Cost bound, stated plainly: an empty effective set
— a feature owning no code and adding no lens — is today's flow — zero
specialist spawns anywhere — with exactly one always-on exception: the
verifier's `untested essentials:` note rides every review, lenses or not,
as evidence for a later coverage decision and never a verdict input.
Otherwise every plan round costs 2 + N reviewers, every build unit N diff
reviewers (2N when a lens fix re-spawns the set) and `/af:done` N more, N
the effective set's size — seven for a code-owning feature that adds and
drops nothing; a reasoned drop in the feature file is the lever, and the
spawn and token cost is measured on one real feature before any merged
pass is decided (F-023 R9). The
`Lens-Review:` commit trailer is best-effort session behaviour: no gate
checks its presence or format, and three observed omissions on lens-bearing
commits make a one-line pre-push/CI grep tracked work. `lenses:` replaced
the persona flag it was reaching for (retired 2026-09-24, having never
fired).

## `/af:groom` — backlog grooming (F-010)

The ONLY flow whose commits may change BACKLOG.md (`groom:` prefix, never a
feature PR). Format and semantics truth lives in docs/backlog.md.

| Step | Owner |
|---|---|
| Stale-entry sweep | `af backlog sweep` (deterministic; dead/malformed block exit 1) |
| Idea intake | `af backlog idea --tag <bug\|feedback\|idea> --origin <human\|agent>` (backend-only additions) |
| Ordering, epic breakdown, promoted/resolved-Ideas removal | groom-session judgment, direct edits, human-approved |
| Promotion of an idea to a feature | routed to /af:spec |

The honest split, same shape as /af:spec and /af:plan: pytest pins the
backend mechanics and the router tripwire strings; the activation checkpoint
proves a fresh session's /af:groom actually fires end-to-end against a
scratch repo; whether real groom commits follow the discipline is owned by
the verifier and human merge review, with the promotion rule escalating to a
structural gate if the record shows BACKLOG.md edits riding feature PRs.
`--area` in a live groom session is best-effort until first real use (the
backend area path is pytest-proven); first real use is its activation proof.

## `/af:build` — build & verify-fix loop (F-012)

The implementation path between /af:plan and /af:done: the smallest honest
context per task, a fresh implementer subagent per work unit on the
feature's own branch, and a bounded verify-fix loop — zero custom engine
code; the platform's subagents do the looping.

| You type | What happens |
|---|---|
| `/af:build F-NNN` | The `implementing` skill runs the sequence: state-based preconditions (backlog/in-progress status, `blocked:` null, a reviewed plan whose `## Review` ends with `outcome: converged` — no converged plan, no build — clean tree, and a green baseline `./bin/af check --all --strict`) → branch → per work unit (the plan's file-naming `## Commits` entries, resume derived from git): one fresh implementer subagent spawned with EXACTLY five context inputs (the feature file, its plan, its owns globs, VISION.md, ANTIPATTERNS.md — nothing else), returning results as files (discoveries included: each is recorded in the feature file's Notes via `af spec evolve` before the summary names it); its new tests carry the requirement ID (R8) — the implementer template carries ten code-quality lenses (docs/CODE_QUALITY.md) and five security lenses (docs/SECURITY_PRINCIPLES.md), read on demand, never a sixth input — plus, when the feature's effective lens set is non-empty, one indented Feature lenses line carrying each effective `docs/lenses/<slug>.md`'s Code-time lines verbatim → verify with `./bin/af check --all --strict` → on red, a fresh fix subagent from the verbatim failure output, re-run, at most 3 iterations, then stop and report with red work never committed → after a green verify, one `specialist` (`target: diff`) per effective lens over the working tree, one fix iteration then the human decides (fix, override, defer), the batch commit proposed (an AskUserQuestion carrying the message and the files-changed summary, options approve / amend / drop; free text is never approval — R7) and carrying a `Lens-Review:` trailer (F-023) |
| `/af:build` (no argument) | `./bin/af backlog next` picks the queue top; the rest is identical. Honest label: no requirement covers no-arg mode — best-effort until first real use, which is its activation proof |
| any coding request, no command (discovery phase) | The **light loop**, run inline by the session because the discovery CLAUDE.md block points every coding turn at it (line 3 names its steps and the `implementing` skill): a short proto-plan first (Task, Approach, Tests to write, Touches, Untested, Open) → the code-quality and security lenses applied while coding → a test where the code is testable, else one line under the proto-plan's `## Untested` naming what is untested and why (the dashboard counts it) → a fresh-context review of the diff (the router's step 3b, the same in the heavy form: one `auto-reviewer` with `target: discovery`, see the next row) → one `[proto]` LOG line → one proposed commit (plan + tests + code + LOG). The loop line is pinned full-line identical in `commands/build.md` and `skills/implementing/SKILL.md`. The session recommends the heavy form below — never requires it — for tasks touching authentication, stored user data, security boundaries or anything hard to undo |
| `/af:build "<task>"` (discovery phase — `product/af.json` carries `"phase": "discovery"`, see [adoption](adoption.md)) | The light loop's heavy form, the spec-less route keyed on that state: preconditions are a state-based clean tree (an uncommitted same-slug proto-plan plus its `## Touches` paths is the resume state), the test command read from the `Test` line of `./bin/af status` (`unset` → stop and ask; never invented), and a green baseline of that command — skipped only while zero committed proto-plans exist → the SESSION writes the dated proto-plan `product/plans/YYYY-MM-DD-proto-<slug>.md` (Task, Approach, Tests to write, Touches, Untested, Open) BEFORE any spawn; an uncommitted same-slug plan is resumed in place → one fresh implementer with the same pinned template under the skill's `## Discovery substitution` (inputs: the proto-plan, VISION.md, LOG.md, the Touches files; the always-on lens set; plus the test-where-testable rule — an untestable change gets an `## Untested` line, never a token test) → verify with the test command and the same max-3 fix loop; a max-3 STOP lands one line plus the fenced failure tail under `## Open`, so the dashboard shows one open item → after the green verify, ONE fresh `auto-reviewer` with `target: discovery` reviews the working-tree diff (`git diff HEAD` plus untracked paths, read itself) against the proto-plan, VISION.md and the implementing skill's two lens blocks pasted verbatim into its prompt (an adopter repo has no `skills/` path); its numbered findings are relayed verbatim, a missing or malformed verdict line counts as reject, and on reject the human decides — fix (re-verify, one fresh re-review), override (the LOG line gains `; override: <finding n> — <reason>`) or defer (one line under `## Open`) → exactly one `- <date> [proto] <slug>: <decision>` LOG line → one proposed commit (plan + tests + code + LOG), asked as the same structured question. `/af:build F-NNN` in discovery refuses, naming `./bin/af init --graduate` |

The boundaries, stated plainly: R1's five-input rule governs UP-FRONT
context assembly — following direct references out of owned files during
the work is reading reality, not context assembly. A red naming a MISSING
test file/node is a plan-sequencing bug (stop, re-plan via /af:plan), never
fix-loop fodder; any other post-unit red is, given the green baseline, this
unit's regression and enters the loop. /af:build recommends `/clear` when
the session carries prior-task context. Its ONLY status write is
`backlog → in-progress`, riding the first content commit; it NEVER writes
`status: shipped` — a feature is never marked done while checks or tests
are red, and the shipped flip belongs to /af:done's verifier + gate path.
After the last unit it enumerates every skipped `## Commits` entry; an
unrun ACTIVATION CHECKPOINT is the pinned next step, and /af:done is
recommended only when no checkpoint entry remains.

The discovery route changes the content, never whether the loop runs: in a
discovery-phase repo the tests-pass CI and the trace check enforce — the
pre-commit hook over the index and the CI step over the pushed or PR range
refuse a source change that lands without a proto-plan or a LOG line (no
owns gate, no features for `af check` to judge). The wall guarantees the
trace, not the route: the light loop, proto-plan-first, the `## Untested`
ledger and the review are best-effort session behaviour observed at the
activation checkpoint, exactly the tier the formal route's context
minimalism already occupies. An open question is a line under the
proto-plan's `## Open`, answered by removing or striking it in the commit
that resolves it.

### What pytest proves here — and what it doesn't

Same split as the other loop commands: /af:build ships zero backend code,
so pytest pins the instructions as content tripwires (the five-input spawn
template, the branch literals, the verify command, the max-3 bound and its
stop consequence, the never-flips-shipped line — the load-bearing lines
asserted full-line identical across router and skill; the discovery route's
pins — the F-NNN refusal, proto-plan before spawn, the `[proto]` grammar, the
light-loop line and the test-where-testable rule identical in router and
skill, the CLAUDE.md block's line 3 carrying the loop's step tokens, the
substitution section outside the five-input template, the review step 3b
between the verify and the LOG line with the `auto-reviewer`'s discovery
target — live in
tests/test_discovery.py). It never
claims a session obeys them: firing is the activation checkpoint's (green /
constructed-red fix loop / max-3 stop / /clear scenarios; for discovery, the
plan-before-code diff, the red-then-green run and a constructed refusal), the merge-time
enforcement is structural (F-003 gate + CI re-running requirement tests),
and content truth stays with /af:done's verifier and the human merge. The
named residual: a session that lies about having spawned a subagent leaves
no file evidence either way — accepted, bounded by the gate (red work
cannot merge) and human merge review; closing it with bookkeeping hooks is
the accretion pattern, refused.

## `/af:done` — acceptance & shipped flip (F-011)

The ship path. Mechanics prove linkage and co-change; they cannot prove a
test genuinely asserts its `must:` or that docs are truthful — the verifier
pass owns that content-truth boundary, the F-003 gate consumes its verdict +
reviewed-sha at merge, and the human owns acceptance (shipped ≠ accepted).

| You type | What happens |
|---|---|
| `/af:done F-NNN` | The `completing` skill runs the sequence: preconditions (in-progress status, clean tree) → `af check --all --strict` with stop-on-red (no fix loop here — fixing is `/af:build`'s job, the bounded verify-fix loop lives there) → when the feature's effective lens set is non-empty, one `specialist` (`target: diff`) per effective lens over `BASE...HEAD` before any human step or verifier spawn — any `reject` stops the run: fix by hand or record an override/deferral line, then re-run (F-023) → `manual: true` requirements re-verified with the human, outcomes collected verbatim (one AskUserQuestion each: confirmed / not confirmed / cannot verify now — R6) → the `verifier` subagent (fresh context; the ONLY writer of `verdict:` and `reviewed-sha:`; the verifier reviews against docs/CODE_QUALITY.md and docs/SECURITY_PRINCIPLES.md concepts and, per effective lens, that `docs/lenses/<slug>.md`'s Code-time lines, citing the lens by name in the requirement's note, plus an always-on `untested essentials:` note, and lists the range's `[Discovered]` lines and any `must:` added, changed or removed since the merge-base as `scope changes:` (R8)) replaces the `## Acceptance review` section wholesale → freshness guard (`git rev-parse HEAD` unchanged AND porcelain lists only the feature file) → `status: shipped` + review committed as ONE commit on the feature's own PR, proposed (as /af:build's structured question) → push and PR: the wall re-run at the pushed head, the open PR filled (never a second), the body's `## Evidence` block carrying `Verified by:`, the verifier verdict and sha, the manual outcomes and commit-pinned screenshot links (R7) |
| `/af:done --harvest` (the graduation PR of a graduating repo) | The same sequence once per harvested `backlog` feature, in ID order, with one relaxation whose license is the gate's: `backlog → shipped` directly (WIP untouched), permitted only in a genuine-adoption range where the gate's `new-at-shipped` check demands the verifier's full freshness evidence per feature AND the PR's CI runs that gate. Preconditions, all state-based: ci.yml contains `af check --all --strict --gate` and no `ci.yml.new` exists (a staged graduation CI must be applied first); `product/baseline.json` exists; `BASE` = `origin/main` when an `origin` remote exists, else `main`, and `git ls-tree` at the merge-base shows zero feature files; clean tree; every non-starter feature is `backlog` or `shipped` (shipped skipped, `in-progress` stops naming it); `product/af.json` carries `"phase": "graduating"`, else stop: "not in the graduating phase — the harvest route needs an opened graduation". Per feature, the skip comes first: a feature whose `owns.tests` is empty or any of whose `owns.tests` globs matches no file (`git ls-files -- <glob>` prints nothing) is SKIPPED by name — `skipped F-00N: queued for hardening (owns.tests <empty\|names tests/… which does not exist yet>)` — never a mismatch, never a verifier spawn (a `test:` node naming a file the hardening plan will create is the hardening contract, not a claim), so the verifier's unwatched bullet never rides a harvest review. Otherwise `af check --all --strict` stop-on-red → manual outcomes → the verifier with reviewed-sha = that feature's head before its own review+flip commit (the graduation base is refused by the gate: no harvested file exists there) → `chore(F-00N): harvest acceptance review (verifier: match @ <sha>) + shipped flip` → `af check --all --strict` again, now executing the shipped feature's `test:` nodes. A `mismatch` stays `backlog` with its review committed as evidence. Then the starter is retired (`chore(F-001): retire starter — harvest shipped`) and the gate is previewed locally over `BASE...HEAD`; the wall is the PR's CI run. Closes with `next: /af:build <top of queue> or /af:auto N over the hardening queue (N = how many features to run — commands/auto.md); finish with ./bin/af init --graduate when af status shows open 0` |

The exit paths, stated plainly: a red check stops before the verifier ever
spawns, and so does a specialist's `reject` — before the manual
re-verification too, so a human's time is never spent on a build the panel
sends back; a `mismatch` verdict is relayed per-requirement, committed as file
evidence (a skipped or unfavorable verifier is detectable in git history),
and the feature stays in-progress; a stale review (any post-review change
outside the feature file) discards the flip and forces a re-run; an
unconfirmed manual requirement is a mismatch, never auto-confirmed — which
is F-013's boundary pinned in advance: a headless session cannot flip a
feature that carries manual requirements.
A feature whose `owns.tests` is empty gets one more line in its review —
`- unwatched: owns.tests empty — co-change is silent for this feature` — a
fact, not a verdict input; it is the same condition `/af:retro` lists under
`unwatched` ([retro](retro.md)), so the review and the retro agree. On the
harvest route such a feature is skipped before the verifier (the row above); the
finish refuses while any shipped feature is unwatched ([adoption](adoption.md),
"Finishing").

### What pytest proves here — and what it doesn't

Same split as /af:spec, /af:plan, and /af:groom. pytest pins the
instructions as content tripwires plus two compatibility round-trips through
the real gate parser (the verifier's pinned format yields verdict + SHA; a
committed mismatch review on an in-progress feature is gate-inert); the
harvest route's pins (the gate-bearing-CI precondition, the `BASE` rule, the
merge-base feature check, the graduating-phase precondition, the skip-by-name
line, the per-feature commit grammar, the starter retirement, the verifier's
unwatched bullet) are tripwires in the same
file, and the gate's own harvest round-trip lives in tests/test_gate.py. It
never claims a session obeys them: firing is the activation checkpoint's
(red / green-plus-manual / stale scenarios), and the merge-time enforcement
is structural — the F-003 gate requires `verdict: match`, reviewed-sha
ancestry, and two-part freshness, and CI re-runs the requirement tests.
Content truth stays with the verifier and the human merge. Named residual:
post-review edits to the feature file itself (e.g. softening a `must:`)
escape both the session staleness check and the gate's mirror of it —
accepted, owned by human merge review.

## The worktree rule (F-012 R6)

Two sessions on one checkout share a HEAD: a commit made in one lands on
whatever branch the other switched to (observed 2026-09-26 — a groom commit
landed on a feature branch). So every committing route — `/af:spec`,
`/af:plan`, `/af:build`, `/af:done`, `/af:groom`, `/af:auto` — opens with the
same line, pinned full-line identical across the six commands, and
`/af:done` and `/af:groom` close with the exit line:

```
Worktree rule: before any write — `git fetch origin` first (a failed fetch: stop and ask); `<base>` = the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, `origin/main` when unset); `<name>` = the feature file's basename without `.md`, lowercased (interview-mode `/af:spec`: the basename `af spec new` will write — `f-` + the zero-padded next number + `-<slug>`, the title lowercased, each non-alphanumeric run replaced by `-`, leading and trailing `-` trimmed, e.g. `f-026-my-title`; groom: `groom-<slug>`, the groom's topic chosen before the fetch, e.g. `groom-post-f-012`; discovery-phase `/af:build "<task>"`: `proto-<slug>`; `/af:auto`: applied at loop step 1 per attempt, never before); `<name>` outside `[a-z0-9-]` → stop and ask; the feature's branch is `worktree-<name>` when it exists, else `<name>`; merged = `git merge-base --is-ancestor <branch> <base>` exits 0 (1 = not merged; any other exit → stop and ask; squash- and rebase-merged leftovers are not detected — remove them by hand); `git rev-parse --abbrev-ref HEAD` already that branch and not merged → continue; that branch merged, or with no commits of its own: with a worktree in `git worktree list` → stop and ask (the human runs `git worktree remove <path>`; never force-removed, never removed by the session), without one → `git branch -d <branch>` (it refuses unmerged work; a refusal → stop and ask, never `-D`) and go on to create; a worktree on that branch in `git worktree list` → EnterWorktree that path (resume assumes the prior route's session has ended); that branch with no worktree → `git worktree add .claude/worktrees/<name> <branch>`, then EnterWorktree that path; no such branch, in the main checkout (`git rev-parse --path-format=absolute --git-dir --git-common-dir` prints the same path twice) → EnterWorktree named `<name>` (branch `worktree-<name>`, based on the fetched `<base>`; `.claude/worktrees/` must be ignored — `.gitignore`); no such branch, in a linked worktree → stop: exit this worktree first; no EnterWorktree tool (CI mode, a runner's fresh clone) → `git switch -c <name>` in place; never at SessionStart.

Worktree exit: after this route's final push (and the PR open, if this route opened it), ExitWorktree with `keep` — the worktree and its pushed branch stay until the human merges, when `af status` lists the worktree as `removable:` and the human removes it; `remove` would delete the local branch and refuses unmerged commits; the next EnterWorktree needs this exit first.
```

The name is deterministic, so every route of one feature lands on one
branch: the feature file's basename (`F-012-build-verify-loop.md` →
`f-012-build-verify-loop`, branch `worktree-f-012-build-verify-loop`). A groom names its topic
before the fetch, the same word its PR title carries (`groom-post-f-012` →
branch `worktree-groom-post-f-012`); a discovery-phase build reuses its
proto-plan's slug (`proto-<slug>`); `/af:auto` applies the rule per attempt
at loop step 1, once `<id>` is known, and ends each attempt with ExitWorktree
`keep`. A later route in a fresh session finds the existing worktree by that
name and enters it by path; a branch without a worktree is attached with
`git worktree add` first. The `/af:build` row's "→ branch →" above is this
worktree's branch. With no EnterWorktree tool (CI mode, a runner's fresh
clone) the fallback is `git switch -c <name>` in place.

An interview-mode `/af:spec` has no file yet, so its name is the basename
`af spec new` will write: `f-` + the zero-padded next number (max existing
+ 1 over the local feature files and open PRs' ones, never gap-filling) +
`-<slug>`, with `<slug>` =
`re.sub(r"[^a-z0-9]+", "-", data["title"].lower()).strip("-")` exactly as
`af_lib/specgen.py` derives it — a title `My Title` minted as F-026 is
`f-026-my-title`.

A found branch that is already merged into the base, or has no commits of
its own, is never a silent re-entry onto a stale base. A bare merged branch
(no worktree) is deleted by the session with `git branch -d <branch>`, which
refuses unmerged work, and the route goes on to create. A merged worktree is
always a stop-and-ask: the human runs `git worktree remove <path>` — never
force-removed, never removed by the session. The merged stop detects
merge-commit merges only; a squash- or rebase-merged leftover is removed by
hand, as `removable:` already requires. `.claude/worktrees/` must be
ignored, or the main checkout's `git status --porcelain` lists it after the
first worktree and fails every route's clean-tree precondition; this repo's
`.gitignore` carries it because EnterWorktree does not write
`.git/info/exclude` in a fresh clone. Resume assumes the prior route's
session has ended; two sessions a human starts by hand in one linked
worktree have chosen to share it, out of the rule's reach.

Machine caveat: `core.hooksPath` must stay the relative `.githooks` so each
worktree runs its own hook copy; an absolute value makes every worktree run
the main checkout's copy and `af status` report `hooks: not wired`.

Dogfooding caveat: a session loads the installed plugin, not the worktree's
copy, so a route-text change is exercised in a session loaded with
`claude --plugin-dir <worktree path>` — only a branch you authored or whose
`commands/`, `skills/` and `hooks/` diff you have read, because that
branch's hooks run as shell code with your privileges;
never a contributor's PR, and never the installed plugin, which is the main
checkout's or the marketplace's copy. For the same reason, never leave a contributor's PR
checked out under a feature's branch name (`gh pr checkout` does this) — the
worktree rule's resume clause adopts whatever branch carries the name.

What pytest proves: `tests/test_build_command.py::test_worktree_per_session_route`
pins the line's identity across the six commands, its clause order, its
placement before each route's first step, the exit line in `/af:done` and
`/af:groom`, `/af:auto`'s per-attempt sentences, this section's quotes, and
that no hook names EnterWorktree — content tripwires, never obedience.
Firing is the activation checkpoint's, and after merge every session's
`af status` (a second worktree on one feature shows on its `worktrees:` line).

## The self-hosting ratchet

From F-008-shipped onward, this repo's own feature files are created and
evolved via /af:spec — hand-editing frontmatter the backend can write is a
skipped-rule candidate under the promotion rule (three skips → structural
check). F-009's spec touch was the first mandatory use. From F-009-shipped
onward the ratchet extends: framework plans are made via /af:plan — F-010's
plan is the first mandatory in-repo use. From F-011-shipped onward it
extends again: shipped flips ride /af:done — hand-running the verifier
ceremony the way F-003..F-010 did becomes a skipped-rule candidate under the
promotion rule. F-011's own flip is the first mandatory in-repo use: the
feature ships through the door it just built. From F-012-shipped onward the
ratchet completes: in-repo implementation rides /af:build — hand-driving
implementer sessions the way F-001..F-012 did becomes a skipped-rule
candidate under the promotion rule. F-013's build is the first mandatory
in-repo use (F-012 itself is built manually per the founding plan: the door
cannot ship through itself).
