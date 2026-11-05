# Plan: F-021 — Kickoff (vision from foundation docs or interview, sparred, then formal or discovery exit)

Feature: `product/features/F-021-kickoff-vision-from-foundation-docs-or-interview-sparred-then-formal-or-discovery-exit.md`.
Founding context: VISION "product management for agents"; the loop today starts at
/af:spec with no vision-forming step; BACKLOG `[feedback]` — adopters get no VISION.md
although /af:plan's panel requires one; F-020 shipped the discovery phase this feature
exits into. First v1.1 feature (cap raised 20 → 25, LOG 2026-09-14).

## Goal

Ship `/af:kickoff`: one command that takes a developer from foundation documents
and/or an interview to a sparred `product/VISION.md`, then exits the repo into the
formal loop or the discovery phase through the deterministic backends that already
exist plus ONE new writer, `af backlog queue`. Truth ownership: the session owns the
conversation, the recommendation, the VISION prose and exactly one appended LOG line;
`af init`, `af spec new`, `af backlog idea|queue` own every other git-visible write;
the critic + advocate agents (F-009, unchanged) own the sparring; the human owns every
commit and the exit choice. pytest owns the backend and the wiring tripwires; the
activation checkpoint owns "it fires"; the verifier and human merge own content truth.

## Scope

Covered: R1 (`af backlog queue` writer), R2 (docs-or-interview → confirmed draft),
R3 (one panel round → LOG entry), R4 (exit recommendation; discovery exit), R5
(formal exit), R6 (command + skill wiring within budgets).

NOT in scope, with homes:
- Re-kickoff / re-visioning an existing product — future spec evolution of F-021
  when a real adopter needs it; today the command refuses when `product/VISION.md`
  already exists (state-based, see Design).
- Changing `agents/critic.md` / `agents/advocate.md` (F-009's files) — kickoff
  reframes them through the spawn prompt only.
- Proto-plan stubs — removed by the 2026-09-14 [Discovered] entry; /af:build writes
  proto-plans (F-020).
- A VISION.md schema or validator — prose stays prose; harvest (F-020) already reads
  it free-form.
- `/af:groom` adopting `af backlog queue` for reorders — available to it; groom's
  step 3 text (F-010) is not edited here. Tracked, not remembered: a LOG line in
  commit 1 records the deferral (C13).
- ANTIPATTERNS.md / ARCHITECTURE_PRINCIPLES.md scaffolding for adopters — F-005
  territory. Kickoff needs none: the panel reads the PLUGIN's copy via
  `"${CLAUDE_PLUGIN_ROOT}"/docs/ANTIPATTERNS.md`, the route `commands/init.md`
  already uses for `docs/adoption.md` (F-007 R6 checkpoint proved
  `${CLAUDE_PLUGIN_ROOT}` expansion from a command file). Observation for F-009, not
  fixed here: `/af:plan` names `docs/ANTIPATTERNS.md` RELATIVELY, which is why the
  `[feedback]` line exists for adopters.
- Fate of the init-scaffolded starter `F-001-adopt-af.md` in the formal exit — it is
  init's (F-005); kickoff neither queues, edits nor deletes it (C8/A7, see Design).

## Design

### Architecture-time self-report (eight lenses)

- Coupling/cohesion — files touched and their one-line job: `af_lib/backlog.py`
  (the one BACKLOG.md parser + writers; gains `queue` and the shared `_write_queue`),
  `af_lib/cli.py` (argparse wiring only), `commands/kickoff.md` (router: state checks,
  the sequence, the exit commands — thin), `skills/kickoff/SKILL.md` (elicitation
  knowledge: the vision bar, the interview, the panel reframing, the exit rule, the
  two verbatim `af spec new` payloads), `docs/kickoff.md` (user-facing contract),
  `docs/workflow.md` (+ one section), `docs/backlog.md` (+ the `queue` contract).
  New dependencies: none — `backlog.queue` uses `spec.load_features` exactly as
  `next` does.
- Feature over layer — one idea (kickoff) touches 4 plugin surfaces + 2 backend files
  + 3 docs; the backend growth is the single writer the rule "feature PRs never edit
  BACKLOG.md" makes necessary.
- Deep module, narrow interface — `af backlog queue F-A F-B …`: the caller knows IDs
  and an order; titles, numbering, section bounds, leaf-ness, refusals are hidden.
- Isolate the volatile — the LLM half (interview, panel) is Markdown; the byte-exact
  half is Python. No new vendor surface.
- Optimize for deletion — deleting F-021 = remove 4 Markdown files, the `queue`
  subparser + function, one docs section; `_write_queue` stays as sweep's helper.
  Nothing else depends on kickoff.
- Tactical vs. strategic — reusing plan-review agents for a vision review is a named
  tactical tradeoff: a dedicated sparring agent is the strategic shape, deferred until
  first-use evidence says the reframed panel misjudges visions. Recorded in the LOG
  line of commit 1 (C13) and the feature's Notes.
- Design it twice — (A) kickoff as an `/af:init --kickoff` mode: fewer surfaces but
  init's contract is "one command, no prompts"; rejected. (B) `/af:spec --vision`:
  spec's backend is feature-file-shaped and the discovery exit writes no feature;
  rejected. Chosen: its own command + skill (the spec/spec-writing shape).
- General vs. special — `queue` replaces the whole section from an ordered list (the
  general operation); "titles come from feature files" and "only leaves" are the
  Queue grammar's own rules (a Queue entry is buildable work `af backlog next` may
  hand to /af:build), not kickoff special cases.
- Budgets before/after (A5): commands 8 → 9 (≤12), skills 4 → 5 (≤8), hooks 2 → 2,
  features 21 → 21 F-files (F-021 already minted), LOC 2814 → ≤2854 (see fallback).

### `af backlog queue` (R1) — `af_lib/backlog.py`, `af_lib/cli.py`

- Signature: `af backlog queue ID [ID …]` (`F-NNN` or `NFR-NNN`); ≥1 ID required
  (argparse `nargs="+"`).
- Refusals, all exit 1 with the file untouched, message on stderr via `_Fail`:
  - `product/BACKLOG.md` missing / no `## Queue` — the existing `_require`.
  - malformed line in the current `## Queue` — the existing `_blockers` semantics
    ("nothing unparseable is ever rewritten around"). Dead entries in the CURRENT
    queue are NOT a blocker (they are being replaced) — stated in docs/backlog.md.
  - unknown ID: `unknown feature id(s): F-099 — no such feature; file untouched`.
  - status ≠ backlog: `not backlog: F-003 (shipped) — only backlog features are
    queued; file untouched`.
  - not a leaf (C9 — structural, not advisory): any given ID that appears as the
    `parent:` of a loaded feature → `not a leaf: F-002 has children — queue the
    children; file untouched`.
  - duplicate in the argument list: `duplicate id(s): F-002; file untouched`.
  - unparseable feature file(s) — the existing `_features` fail-closed path.
- Write: the `## Queue` content span becomes exactly `N. <id> — <title>` for the
  given order (`title` from the feature frontmatter; `_ENTRY_RE` parses it back).
  Leading and trailing blank lines of the span are preserved as they were; everything
  outside the span is byte-identical; `doc.nl` preserved. If the resulting bytes
  equal the current bytes → print `## Queue unchanged`, exit 0, no write (the rerun
  no-op). Output on write: `queued N: F-002, F-003, …`.
- `_write_queue(doc, span_lines)` — shared by `sweep` (whose renumber loop already
  builds replacement lines) and `queue`: writes `doc.nl.join(...)` bytes, one place.
- LOC rule (A6): target ≤ +40 net (2814 → ≤2854); the `_write_queue` extraction is
  the named offset, not optional. If the delta exceeds +40, the excess is paid in the
  same commit by shrinking `sweep` through the shared helper — never by dropping a
  refusal path. The 3000 hard budget is untouched either way.
- `cli.py`: `q = bsub.add_parser("queue", help="rewrite ## Queue to exactly the given
  order of backlog leaf feature ids — byte-identical elsewhere; unknown, non-backlog,
  parent or duplicate ids refused, file untouched")`, `q.add_argument("ids",
  nargs="+", metavar="ID")`; `run()` map gains `"queue": cmd_queue`.

### `/af:kickoff` router — `commands/kickoff.md` (thin)

Frontmatter `description:` one line. Body pins:

1. Preconditions, state-based (ANTIPATTERNS 10): inside a git repo (else stop);
   `product/VISION.md` absent (present → stop: "a vision exists — kickoff is for a
   product with none; evolve it by hand or via /af:spec"); not af-managed — the same
   predicate `af init --discovery` uses: no `product/features/*.md`, no
   `product/baseline.json`, no `.githooks/`, no af CLAUDE.md block, and additionally
   no `product/af.json` (a managed repo → stop naming `./bin/af status`).
   Arguments: zero or more paths to foundation documents; a path that does not exist
   → stop naming it (never guess a file).
2. Load the `kickoff` skill and run its interview to a confirmed draft (R2) — the
   draft is shown in full and confirmed through a structured question; no write
   before "yes".
3. Write the draft to `product/VISION.md` (mkdir `product/`), then spawn `critic`
   and `advocate` IN PARALLEL with the kickoff spawn prompt (skill section "Panel
   reframing") — inputs named by absolute path: the draft, each foundation document,
   `"${CLAUDE_PLUGIN_ROOT}"/docs/ANTIPATTERNS.md`. Fail-closed (C6): BOTH agents'
   verdict lines must be present verbatim in the returned text, or stop and report —
   never infer a verdict; a reviewer reporting a missing input path is a stop, not a
   proceed (C5). Synthesize under the planning skill's rule — apply it from
   `skills/planning/SKILL.md` step 4 (referenced by path, paraphrased as "accept
   findings, judge fixes, preserve intent"; never a third verbatim copy — C7). Apply
   accepted fixes to `product/VISION.md`, then SHOW the human the disposition and the
   revised sections before anything else (A1/C12). Max ONE round — a vision is the
   human's; standing disagreement is reported to the human, never a round 2.
4. Recommend the exit with the skill's rule and one reason; the human chooses via a
   structured question whose text carries the disposition summary (formal /
   discovery / stop). (R4)
5. Exit — commands verbatim, output relayed verbatim, `./bin/af check --fast
   --changed` after any backend write in the formal exit (discovery has no checks to
   run). The LOG line is written AFTER init (both inits scaffold
   `product/decisions/LOG.md`; if it is absent after init → stop, never create it —
   C1). A BACKLOG.md change ALWAYS rides a `groom:`-prefixed commit (F-010's rule,
   kept literally true — A9); kickoff therefore proposes TWO commits in each exit:
   - **Discovery**: `"${CLAUDE_PLUGIN_ROOT}"/bin/af init --discovery [--test CMD]
     [--setup CMD] [--mode M]` (VISION.md already exists → init prints `skip:
     product/VISION.md (exists)` — pinned expectation; init scaffolds LOG.md,
     BACKLOG.md with `## Queue`/`## Ideas`, `plans/`, CI, the discovery CLAUDE block);
     append the LOG line; propose commit A `kickoff: vision + discovery scaffold`.
     Then each open question → `./bin/af backlog idea --tag idea "<question>"`; each
     agreed first task → `./bin/af backlog idea --tag idea "first task: <task>"`;
     propose commit B `groom: kickoff — open questions, first tasks`; print
     `next: /af:build "<first task>"` as the exact resume command.
   - **Formal**: `"${CLAUDE_PLUGIN_ROOT}"/bin/af init [--mode M]` FIRST (it scaffolds
     LOG/BACKLOG/starter F-001/hooks/CI/CLAUDE block; formal init never writes
     VISION.md). On `skip: no HEAD yet` → propose commit A `kickoff: vision +
     adoption scaffold`, rerun init (baseline = that commit); when HEAD already exists
     the same commit A carries VISION + scaffold + baseline. Then: LOG line; epics via
     `./bin/af spec new --json -` (payload verbatim from the skill: one requirement
     `"the epic is complete when every child feature is shipped"`, `"manual": true`);
     leaf features via `af spec new --json -` with `parent:` set, 2–3 requirement
     bullets each (rough is valid; `/af:spec F-NNN` deepens later; `manual: true`
     unless a real test command exists — never a fabricated node); everything else →
     `af backlog idea --tag idea`; order → `./bin/af backlog queue <leaf ids in
     order>` (epics are refused by the writer; the starter F-001 stays unqueued — it
     is init's adoption feature, the human keeps or retires it later); `./bin/af check
     --fast --changed`; propose commit B `groom: kickoff — epics, first specs, initial
     queue`. Ordering pin: init BEFORE `af spec new` — `_pre_adoption` is
     `all(p.name == STARTER for p in _feature_files(root))` (feature files only;
     VISION.md is irrelevant to it — C4); minting first would make it false, skip the
     baseline, and leave the adopter under the framework's own budgets
     (`check_budgets` adopter mode keys on `baseline.json`).
6. Nothing is committed without the human's approval (constitution); the router
   proposes, the human approves.

Hard lines block: NEVER hand-write a feature file or BACKLOG.md; the session writes
exactly two things directly — `product/VISION.md` and one appended LOG.md line
(C1); after any backend write in the formal exit run `./bin/af check --fast
--changed` and relay findings VERBATIM; both panel verdict lines verbatim or stop.

### `kickoff` skill — `skills/kickoff/SKILL.md` (the knowledge)

Sections, pinned:

- **Vision bar** (what "good" means; the critic hunts its absence): problem stated
  independently of any solution; named roles, never "users"; an explicit `## Not now`;
  every factual claim traceable to a foundation document or marked as assumption —
  with documents, per claim; WITHOUT documents, one `(assumptions)` note under
  `## What & why` covers the draft (A10 — a from-scratch sketch is not a wall of
  markers); `## Success looks like` observable from outside; `## How to proceed`
  names the exit and the reason in one paragraph.
- **VISION.md shape**: `# Vision`, `## What & why`, `## Who`, `## Not now`,
  `## Success looks like`, `## How to proceed` — a superset of F-020's `VISION_SKEL`
  headings so a graduation harvest reads it unchanged.
- **Interview**: with documents — read them fully, then ask ONLY about gaps in the
  bar (each question names the gap); without — the bar's items in order, one question
  at a time, depth following the human's certainty (do not interrogate a sketch).
  Ends with the full draft shown and a structured confirm/amend question — no write
  before "yes".
- **Panel reframing** (verbatim spawn-prompt text): "You are reviewing a PRODUCT VISION
  draft, not a plan; there is no feature file. Inputs, and nothing else: <draft path>,
  <foundation doc paths>, <plugin ANTIPATTERNS path>. Judge the draft against the
  vision bar below and against its source documents (distortion, invention, omission);
  ANTIPATTERNS applies to `## How to proceed` only. End with your verdict line." The
  critic's severities and the advocate's PROTECT SET keep their meaning; the advocate
  protects the human's stated intent against the critic rewriting the product. Honest
  label: first real kickoff is the activation proof that plan-review agents judge
  visions usefully; misjudgment evidence → a dedicated agent (deferred, LOG + Notes).
- **Synthesis + LOG line**: apply the rule from `skills/planning/SKILL.md` step 4
  (by path; paraphrase "accept findings, judge fixes, preserve intent"). One line
  appended to `product/decisions/LOG.md`, composed ONLY from returned reviewer text:
  `- <YYYY-MM-DD> [kickoff] vision sparred — accepted: <ids + 3-word gist each>;
  rejected: <ids + reason>; verdicts: critic <v>, advocate <v>`.
- **Exit rule**: recommend DISCOVERY when ≥2 of — the human cannot name the first
  three features' acceptance criteria; the core mechanic is unvalidated (game feel,
  model quality, market); the human says "prototype", "explore", "not sure yet"; the
  foundation docs are a pitch, not a spec. Otherwise FORMAL. State the reason in one
  sentence; the human chooses — the rule recommends, never decides.
- **`af spec new` payloads, verbatim** (C3 — never improvised at run time): one EPIC
  payload (`title`, `personas` optional, `why`, `requirements: [{"must": "the epic is
  complete when every child feature is shipped", "manual": true}]`, `owns` with three
  empty lists) and one LEAF payload (same keys plus `"parent": "F-NNN"`, 2–3
  requirement bullets, each `manual: true` or a real `test`); both are the exact
  JSON `tests/test_kickoff.py` pipes through the real backend.
- **Formal exit content bar**: epics = 2–5 parent features (outcome-named); leaves =
  the 2–3 features the human can already state acceptance for, each ≤3 bullets; Queue
  order = the human's order after a proposal (leaves only); the rest = Ideas. Never a
  spec for what the human cannot yet describe — that is what Ideas are for.
- **Discovery exit content bar**: open questions verbatim as Ideas; first tasks as
  `first task: <task>` Ideas; `--test`/`--setup` only when the human names them
  (init's placeholders otherwise, relayed).

### Docs

- `docs/kickoff.md` (new): the command's user-facing contract — table of inputs/exits;
  "what gets written by whom" (session: VISION.md + one LOG line; backends: the rest;
  init's starter F-001 is init's — the human keeps or retires it — A7); the honest
  enforcement split (pytest pins tripwires + the `queue` backend; checkpoint proves
  firing; verifier + human own content); the two-commit shape per exit and why the
  second is `groom:`.
- `docs/workflow.md`: a `## /af:kickoff — product kickoff (F-021)` section BEFORE
  `/af:spec`, the loop line gains the optional front step; summary frontmatter updated.
- `docs/backlog.md`: `queue` added to "The `af backlog` contracts" (incl. the leaf
  rule and "current dead entries are replaced, not a blocker") and to "The honest
  enforcement split" (kickoff's one `groom:` commit; `/af:groom` remains the flow for
  every later change).

## Tests

`tests/test_kickoff.py` (new; docstring states the tripwire split like
test_plan_command.py). Fixture, pinned (C10): `F-101`, `F-102` backlog leaves;
`F-104` backlog with `F-101` carrying `parent: F-104`; `NFR-001` backlog; `F-103`
shipped.

- R1 `test_backlog_queue_writer` — (a) `queue F-102 NFR-001 F-101` → `## Queue` is
  exactly `1. F-102 — <title>` / `2. NFR-001 — <title>` / `3. F-101 — <title>`; bytes
  outside the span identical to the original (prefix/suffix compare); a CRLF variant
  preserves `\r\n`; (b) rerun → exit 0, bytes identical, `## Queue unchanged`; (c)
  unknown id, `F-103` (shipped), `F-104` (parent), duplicate, malformed existing line →
  exit 1, message names the offender, bytes identical to before; (d) an existing dead
  entry does NOT block (it is replaced). Cannot assert: that a session calls `queue`
  instead of hand-editing — verifier + checkpoint. (Former (e) — nested pytest —
  deleted per A4/C10: "F-010's tests unchanged" is a DIFF property; the verifier
  checks `tests/test_backlog.py` is absent from the diff.)
- R1 `test_spec_payloads_mint` (C3) — the skill's verbatim EPIC and LEAF JSON, read
  from `skills/kickoff/SKILL.md` fenced blocks, piped through the real `af spec new
  --json -` in a tmp repo; both files parse, the leaf carries `parent:` = the epic's
  id, the epic's single requirement is `manual: true`.
- R6 `test_command_wiring` — files exist and are non-empty; router names `critic`,
  `advocate`, `af init --discovery`, `af init`, `af spec new --json -`, `af backlog
  idea`, `af backlog queue`, `product/VISION.md`, `skills/planning/SKILL.md` (C7 —
  reference, not copy); ordering pins on router text: "Write the draft" < "spawn"
  and, inside the Formal bullet, `af init` < `af spec new`; the skill carries the six
  VISION headings and the `[kickoff]` LOG grammar; budget deltas on the real repo: no
  `checks.check_budgets(REPO)` finding mentions `commands` or `skills` (never a global
  `== []`). Cannot assert: a session obeys any of it — activation checkpoint.
- R6 `test_router_invocations_parse` (C3) — a pinned list of the router's `af`
  invocation strings (`init --discovery --test X --setup Y --mode tech-lead`, `init
  --mode tech-lead`, `spec new --json -`, `backlog idea --tag idea x`, `backlog queue
  F-001`, `check --fast --changed`) each (i) appears in `commands/kickoff.md` modulo
  placeholders and (ii) parses through `cli.build_parser().parse_args` — parse only,
  no execution — so a renamed flag goes red.
- R5-adjacent `test_init_after_vision_keeps_baseline` (C4) — tmp git repo with one
  commit containing only `product/VISION.md` → `af init` writes `product/baseline.json`
  (the ordering assumption the router rests on, pinned against F-005 drift).
- R2–R5 (manual) — the ACTIVATION CHECKPOINT (below) is the evidence; the verifier
  re-verifies with the human at /af:done.

Mutation probes the verifier runs (F-017 rule): drop the status check in `queue` →
(c) shipped case red; drop the parent check → (c) `F-104` case red; skip the
byte-compare → (b) red; swap the init/spec order in the router → ordering pin red;
change a flag name in the router → `test_router_invocations_parse` red.

## Commits

One content commit (F-016 atomic-cure precedent, cba9bd0): every non-manual `test:`
node of F-021 must be green the moment `status: in-progress` lands, and R1's node
needs the backend while R6's needs the Markdown surfaces — splitting them would leave a
red node at the flip. Nine files + LOG.md fits the 5–10 ceiling.

1. `feat(F-021): /af:kickoff — sparred vision, formal or discovery exit, af backlog
   queue writer` — `af_lib/backlog.py`, `af_lib/cli.py`, `tests/test_kickoff.py`,
   `commands/kickoff.md`, `skills/kickoff/SKILL.md`, `docs/kickoff.md`,
   `docs/workflow.md`, `docs/backlog.md`, `product/decisions/LOG.md` (one line, C13:
   the two deferrals — groom → `queue` reorders; dedicated vision-sparring agent
   pending first-use evidence), the feature file (`backlog → in-progress` AND
   `blocked: "ACTIVATION CHECKPOINT pending — plan Commits entry 2"` set in the same
   commit — C2: the checkpoint is a readable state, and `/af:done` stops on
   `blocked:`; Notes entry naming the reused-panel tradeoff). Two implementer work
   units feed this commit (A: backend + R1 tests; B: Markdown surfaces + R6 tests),
   both verified green before the single commit is proposed. Verifier diff check:
   `tests/test_backlog.py` absent from the diff (A4).
2. **ACTIVATION CHECKPOINT** (human-run, session-loaded surfaces — existence ≠
   activation). Two scratch repos, plugin loaded with `--plugin-dir` from this branch
   (the F-007-proven `${CLAUDE_PLUGIN_ROOT}` route):
   (a) `git init`, zero commits, no documents → interview → panel visibly spawns two
   subagents (fresh context) whose verdict lines appear verbatim → disposition and
   revised sections shown BEFORE the exit question → human picks DISCOVERY → `af init
   --discovery` prints `skip: product/VISION.md (exists)` → LOG line → commit A →
   Ideas lines via backend → commit B (`groom:`) → `next: /af:build "<task>"` printed;
   `./bin/af status` renders the DISCOVERY dashboard with 0 proto-plans and the Ideas
   count.
   (b) `git init`, two foundation docs on disk, ZERO commits (C11 — so `skip: no HEAD
   yet` fires) → interview asks ONLY gap questions → panel → human picks FORMAL →
   `af init` → `skip: no HEAD yet` → commit A → rerun writes `baseline.json` → epics +
   leaves minted via backend (IDs from F-002; starter F-001 present, unqueued) →
   `af backlog queue` → `./bin/af check --fast --changed` (the router's) AND `./bin/af
   check --all --strict` (the checkpoint deliberately runs the stricter wall on top)
   both green → commit B (`groom:`) proposed.
   Named failure signatures: a session writing VISION.md before "yes"; a hand-edited
   BACKLOG.md or feature file; panel not spawned (no subagent evidence) or a LOG line
   present without subagent evidence (C6); a reviewer reporting a missing input path
   (C5); init after spec new (no `baseline.json`); an epic minted without a
   requirement (backend refuses — expected); `af check` red after the formal exit; a
   BACKLOG.md change in a non-`groom:` commit. Outcome lands as `chore(F-021): record
   activation checkpoint` — F-021's file only (dated Notes entry + `blocked:`
   cleared); a route-text fix, if any, as `fix(F-021)` before /af:done.
3. `/af:done F-021` — verifier + shipped flip, one commit.

## Review

**Round 1** (2026-09-14) — critic: `shippable-once-fixed` (13 findings, no blocker);
advocate: `qualified yes` (11 findings; PROTECT SET of 10, all honored — both exits,
the single new writer with its `_write_queue` extraction, the reframed one-round
panel with agents' files untouched, confirm-before-write and human-chooses-exit, the
VISION-exists refusal, gap-only interview and 2–3-bullet specs, no VISION schema, init
before spec new, one content commit + checkpoint, budgets as stated). No blocker and
no contested finding → one round; dispositions applied to the sections above.
Synthesis rule applied: accept findings, judge fixes, preserve intent — every accepted
fix below names what it replaces or defers.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Router contradicts itself on who writes LOG.md (major) | Accepted. Hard line now "VISION.md + exactly one appended LOG line"; LOG absent after init → stop, never create. Replaces the "ONLY file" wording. |
| C2 | `blocked:` cleared but never set — position-based checkpoint gate (major) | Accepted. Commit 1 sets `blocked:` with the checkpoint text; the checkpoint commit clears it. Replaces nothing (was missing); F-020's blocker-commit precedent folded into the flip commit. |
| C3 | JSON payloads and `af …` flags unpinned/unverified (major) | Accepted. Skill carries verbatim EPIC + LEAF payloads; `test_spec_payloads_mint` pipes them through the real backend; `test_router_invocations_parse` parses a PINNED invocation list through the real argparse (judged: extracting strings from Markdown is brittle — the list lives in the test and must also appear in the router). Replaces run-time improvisation. |
| C4 | Formal ordering pin rests on an unstated `_pre_adoption` predicate (major) | Accepted. Predicate quoted (feature files only — VISION.md irrelevant, so the feared skip does not occur); `test_init_after_vision_keeps_baseline` pins it against F-005 drift; `--discovery` scaffolding (LOG, BACKLOG with `## Ideas`) pinned. Adds one tripwire; replaces an assumption. |
| C5 | `${CLAUDE_PLUGIN_ROOT}/docs/ANTIPATTERNS.md` route unestablished (major) | Accepted in part. The route IS established (`commands/init.md` → `docs/adoption.md`, F-007 R6 expansion proof) — cited in Scope; the `[feedback]` gap comes from `/af:plan` naming the path relatively (noted for F-009). Accepted fix: missing-input report = stop (fail-closed) + checkpoint signature. Rejected fix: moving scaffolding to F-005 — already out of scope, nothing to move. |
| C6 | Panel step fail-open on missing/absent verdicts (major) | Accepted. Hard line: both verdict lines verbatim or stop; LOG line composed only from returned text; "LOG line without subagent evidence" checkpoint signature. Replaces silence. |
| C7 | Third verbatim copy of the synthesis rule = mirror (major) | Accepted. Reference by path (`skills/planning/SKILL.md` step 4) + paraphrase; the planning skill itself says other surfaces paraphrase. Test pins the reference string, not a copy. Replaces the verbatim copy (deleted). |
| C8 | Starter F-001's fate unpinned (minor) | Accepted. F-001 stays unqueued, untouched — init's feature; docs/kickoff.md says so (merged with A7). Replaces improvisation. |
| C9 | "Epics never queued" advisory only (minor) | Accepted. `queue` refuses parents (`not a leaf`), structural. Judged against protect set #2: the leaf rule is the Queue grammar's (entries are buildable work for `next`), so the writer stays general. Adds a refusal path inside the LOC rule. |
| C10 | R1 test ambiguities; (e) nested pytest (minor) | Accepted. Fixture pinned (F-101/F-102/F-104 parent/NFR-001/F-103 shipped); NFR queued in (a); (e) deleted, replaced by the verifier's diff check (with A4). |
| C11 | Checkpoint (b) may never hit `skip: no HEAD yet`; two check flavours unexplained (minor) | Accepted. (b) pinned as zero commits; both checks stated as deliberate. Replaces ambiguity. |
| C12 | Human confirmed pre-panel draft, chooses exit on unseen text (minor) | Accepted (= A1). Step 3 ends by showing disposition + revised sections; step 4's question carries the disposition. No new step. |
| C13 | Deferrals live only in plan prose / Notes (minor) | Accepted. One LOG line in commit 1 records both deferrals (groom → `queue`; dedicated sparring agent). Replaces remembering with tracking. |
| A1 | Panel edits reach the human only at diff time | Accepted (with C12). |
| A2 | Reused panel is the right tactical call — protect it | Honored; no change. Dedicated agent stays deferred behind first-use evidence. |
| A3 | Both exits load-bearing | Honored; no change. |
| A4 | Test (e) nests pytest — replace with verifier diff check | Accepted. (e) deleted; verifier checks `tests/test_backlog.py` absent from the diff. Net deletion. |
| A5 | Budget claim lacks numbers | Accepted. Before/after counts in the self-report (commands 8→9, skills 4→5, hooks 2, LOC 2814→≤2854). |
| A6 | LOC target has no fallback | Accepted. `_write_queue` extraction named as the offset; excess over +40 paid by shrinking `sweep` in the same commit, never by dropping a refusal. |
| A7 | Starter F-001 leftover — name, don't fix | Accepted (with C8). One sentence in docs/kickoff.md. |
| A8 | Feature `## Why` still says proto-plan stubs | Accepted. Fixed at plan time (prose edit to the feature file, this round). |
| A9 | Discovery commit carries BACKLOG lines under a non-`groom:` prefix | Accepted. Both exits now propose two commits: A (`kickoff:` — vision + scaffold) and B (`groom:` — every BACKLOG.md/feature write). Keeps F-010's "ONLY groom commits" literally true without editing groom.md. Replaces the single mixed commit. (Fact: BACKLOG.md is not gated by `af check`, so the hooks would not have failed — the rename is for the rule's truth, not the wall.) |
| A10 | Traceability bar would turn a from-scratch vision into a wall of markers | Accepted. No-documents path: one `(assumptions)` note. Text only. |
| A11 | Nothing compensates for agent behavior — keep it so | Honored; round-1 additions are one structural refusal (C9), tripwires, and stops — no hook, gate, validator or schema. |
