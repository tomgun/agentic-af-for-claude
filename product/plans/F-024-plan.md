# Plan: F-024 — Graduating phase: graduation hardens the prototype through the backlog before any shipped spec is unwatched

Feature file: `product/features/F-024-graduating-phase-graduation-hardens-the-prototype-through-the-backlog-before-any-shipped-spec-is-unwatched.md`.
Founding context: conversation 2026-09-26 (graduation must do the work, through the
backlog, under a phase that stays on while it is not done); F-020 shipped the one-commit
graduation this plan splits into an opening and a finish. Evolves F-020 R5–R7.

## Goal

`af init --graduate` stops finishing in one commit. In a discovery repo it opens a
committed **graduating** phase (`product/af.json` keeps `"phase": "graduating"`) and
performs today's graduation otherwise unchanged; in a graduating repo it is the
**finish**, dropping the phase only when every feature file is shipped or retired and no
shipped feature is unwatched. Between the two, the harvest sorts proposals by evidence:
capabilities with passing tests ship through `/af:done --harvest` as today, capabilities
without tests are minted as backlog features whose `test:` nodes name the test file the
hardening plan will write, queued by a groom commit, and paid through the ordinary
`/af:plan` → `/af:build` → `/af:done` (or `/af:auto`). New product specs are refused
until the debt is paid, which is what makes the finish condition derivable from feature
status alone. Truth ownership: `af_lib/init.py` owns the phase (`PHASES`, `read_phase`,
the opening, the finish and the ONE debt predicate both the finish and the dashboard
read); `af_lib/specgen.py` owns the `spec new` refusal; `af_lib/status.py` owns the
graduating render; the route text in `commands/spec.md`, `commands/done.md` and the two
skills owns R5–R6; the verifier and the human own content truth at the activation
checkpoint.

## Scope

Covered: R1–R7 of the feature file.

NOT in scope, and where each lives instead:
- A graduating-specific CLAUDE.md block — the formal block already sends every session to
  `./bin/af status`, whose GRADUATING header carries the phase (KISS; one block fewer).
- Changing F-020's discovery route, one-way rule, trace wall, or `af init --discovery` —
  untouched (F-020 R1–R4, R8–R15).
- A gate rule or hook that blocks `af spec new` without `--harvest` — the refusal is the
  backend's own exit 1 (R2); the gate's job stays the diff (docs/gates.md). The flag is a
  speed bump, not a lock: a smuggled spec only lengthens the queue the finish refuses to
  close, and the finish predicate (exit 1) is the structural backstop.
- Making `af retro`'s unwatched list a gate in formal repos — a formal feature may still
  ship with empty `owns.tests` knowingly (NFR-001 precedent); only the finish refuses it.
- Widening "unwatched" to "owns.tests glob matches no tracked file" — `check_refs` already
  makes that state a `refs` finding for every shipped feature (the wall is red), so the
  finish never meets it in a gated repo; D3 states the dependency and a test row proves the
  finding fires on that fixture.
- `/af:auto` parallel mode and the Dashboard `next:` line ideas — BACKLOG.md Ideas, own
  features.
- `docs/retro.md`'s sentence "after a graduation harvest a feature can legitimately land
  shipped with empty owns.tests" becomes false; it is F-020's doc and is corrected in
  Commit 5 beside F-020's R5–R7 rewrite (reverse ownership: F-020 shipped owns it).

## Design

### D1 — the phase vocabulary (`af_lib/init.py`)

`PHASES = ("discovery", "graduating")`. `phase_valid`/`read_phase` change by that one
tuple: `read_phase` returns `"graduating"`, the gate's af.json schema message becomes
`and/or "phase" (discovery|graduating)` through its existing `"|".join(PHASES)`. Every
consumer that today asks `phase == "discovery"` (`checks.run_checks`, `gate.run_gate`,
`status.build_status`, `init.run_init`'s formal-init refusal) treats graduating as the
formal phase with no edit — that is R1's "exactly as the formal phase" by construction,
asserted not assumed (Tests, R1). `af_lib/checks.py` is NOT edited by this plan; F-024's
`owns.code` entry for it is a co-change claim (the phase check it hosts reads `PHASES`),
not a diff. The one formal-phase consumer that does change is `status.build_status` (D4).

`_phase_key(root, mode)` (today: writes `phase = "discovery"`) becomes
`_phase_key(root, phase, mode=None)`: same merge, same skip line generalised to
`skip: product/af.json (phase already <phase>)` / `did: product/af.json phase = <phase>`.
`_run_discovery` calls it with `"discovery"`; the opening (D2) calls it with
`"graduating"`. One writer of the phase key, two callers — replaces the inline
`del data["phase"]` / `unlink` block in today's `_run_graduate`, which moves to the
finish (D3).

### D2 — the opening: `af init --graduate` in a discovery repo

`_run_graduate(root, today)` keeps every precondition and every step of today's R5
(ordering intact: refusals → interruption note → phase → LOG → CLAUDE block → ci.yml
handoff → pre-commit handoff → `_run_formal(... baseline_what="the prototype's last
commit, grandfathered")`), with exactly three changes:

1. **Phase**: `_phase_key(root, "graduating")` instead of dropping the key. The did-line is
   `did: product/af.json phase = graduating`. A `mode` survives beside it
   (`{"mode": "visionary", "phase": "graduating"}`); the file is never removed here.
2. **LOG line** (one line, exact):
   `- <date> [graduate] discovery → graduating; baseline <sha12>; harvest next (/af:spec --harvest, then /af:done --harvest); the graduation PR carries every harvested feature — logged exception to one-feature-one-PR (F-020); finish: ./bin/af init --graduate once every feature is shipped or retired and watched (F-024)`
   (R1 requires the line to name the finish command.)
3. **Interruption note** reworded so "finish" means D3 only:
   `note: if interrupted after this point, rerun ./bin/af init (completes the opening's formal steps)`.
   Plain `af init` in a graduating repo runs the idempotent formal steps (D1: graduating
   is formal to `run_init`); a rerun of `--graduate` is ALSO a supported recovery — D3
   step 1 runs the same formal steps before refusing by name — and docs/adoption.md says
   both.

Dispatch: `run_init(graduate=True)` reads the phase once — `"discovery"` → opening,
`"graduating"` → finish (D3), `None` → today's refusal reworded
`not in the discovery or graduating phase — nothing to graduate or finish; af init wrote nothing`,
`INVALID` → today's unparseable refusal unchanged.

### D3 — the finish: `af init --graduate` in a graduating repo

Two functions in `af_lib/init.py`.

`finish_debt(root) -> tuple[list[str], list[str], list[ParseError]]` — the ONE debt
predicate, read by the finish and by the dashboard (D4), and it never raises:
`features, errors = spec.load_features(root)`; with any `errors` it returns
`([], [], errors)` — nothing is judged over a broken set, and the caller decides (the
finish refuses, the dashboard renders the files under its existing `unparseable:` block);
otherwise `open_ = [f"{f.id} ({f.status})" for f in features if f.status not in
("shipped", "retired")]` in path order (`load_features` iterates
`sorted(base.glob(...))` — verified at plan time, `af_lib/spec.py`; the starter
`F-001-adopt-af.md` is INCLUDED while it is `backlog`; the harvest retires it), and
`unwatched = sorted(retro.unwatched(root))` — the sort is local so the contract is this
function's, not a co-owner's — via a local import carrying a one-line comment naming the
cycle (`retro → gate → init` at module import; the local import is the tactical dodge,
logged here, not a refactor invitation).

`_run_finish(root, today) -> int`, in this order:

1. `rc = _run_formal(root, upgrade=False, mode=None)`; `if rc: return rc` — an explicit
   line: the idempotent formal steps and the formal self-verify run first (an interrupted
   graduation completes here), and a red self-verify returns before anything below with
   the phase intact (fail-closed, tested).
2. `open_, unwatched, errors = finish_debt(root)`; any `errors` → `RuntimeError`
   (`graduation unfinished — unparseable: <path>: <msg>; …`, exit 1, nothing written).
3. Any `open_` or `unwatched` → `RuntimeError` (the CLI's `cmd_init` prints `error: <msg>`
   on stderr and exits 1; stdout carries only the `did:`/`skip:` lines of step 1), one
   line, exact shape:
   `graduation unfinished — not shipped or retired: F-002 (backlog), F-004 (in-progress); unwatched (owns.tests empty): F-003 — harden through the queue (/af:build or /af:auto), then rerun ./bin/af init --graduate`
   An absent half is omitted with its label. Nothing of the finish is written: the phase
   key stays `graduating`, af.json is not removed, no LOG line.
4. Otherwise: drop the key — `del data["phase"]`, write the remaining object or `unlink`
   when empty (`did: product/af.json (phase dropped)` / `did: product/af.json (phase
   dropped — file removed, no keys left)` — today's two did-lines, moved here) — and
   append one LOG line, exact:
   `- <date> [graduated] graduating → formal; every feature shipped or retired, none unwatched (F-024)`.
   Return 0.

Reading pinned for the verifier (a dated `[Discovered]` Notes line on F-024 rides Commit
1 saying the same): R3's "nothing written" is scoped to the finish's own writes (phase
key, af.json removal, LOG line). The formal steps print `did:`/`skip:` as always; they are
the rerun recovery R3 asks for ("so an interrupted graduation completes on rerun"), and
they can never make the predicate pass vacuously — step 1 writes the starter when
`product/features/` is empty, and the starter is `backlog` until the harvest retires it,
so a repo whose harvest never ran is refused by name (`F-001 (backlog)`). Alternative
considered and rejected: predicate first, formal steps only on success — literal "nothing
written" on refusal, but the interrupted graduation then completes only through plain
`af init`, which R3's first clause rules out.

Dependency stated, both sides: `check_refs` is status-scoped — `in-progress` and
`shipped` only, `backlog`/`retired` fully exempt (docs/checks.md `refs` row, verified at
plan time). The shipped side is what the finish relies on (a `shipped` feature whose
`owns.tests` glob matches no tracked file is a `refs` finding in every `af check` run —
the wall, the pre-commit hook, the gate's CI job — so "unwatched" is not widened). The
backlog side is what D6's mint stands on (a harvested `backlog` feature whose `owns.tests`
names a file the hardening plan will create passes the wall and the gate, so the mint and
groom commits land). One R3 test row asserts each side on its own fixture.

What this deletes: the inline phase-drop block and the `one-feature-one-PR`-only LOG line
leave `_run_graduate` (replaced by D2's lines; the drop moves to D3 step 4).

### D4 — the graduating render (`af_lib/status.py`)

`build_status` keeps one dispatch: `"discovery"` → `_discovery_status` (unchanged);
otherwise the formal render, which gains three graduating-only insertions when
`phase == "graduating"` — no second render function (the alternative, a
`_graduating_status` mirroring the formal lines, is a second copy of the queue/checks
logic; rejected). Pinned:

- **Header** suffix ` — GRADUATING phase` (same slot as the INVALID suffix; the two are
  exclusive — INVALID is never graduating).
- **Hardened line**, directly after the header (before `blocked`, so the finish debt is
  the first thing read):
  `hardened N of M · open K: F-001 (backlog), F-003 (shipped, unwatched), F-004 (in-progress)`
  where `open_, unwatched, errors = init.finish_debt(root)`; M = parsed features whose
  path basename is not `init.STARTER` (`STARTER = "F-001-adopt-af.md"`, a basename,
  `af_lib/init.py` line 20 — verified at plan time; `Path(f.path).name` is compared, not
  the path);
  N = shipped features in that M-set whose ID is not in `unwatched`; the rendered open
  list is `open_` (so the starter appears as `F-001 (backlog)` until retired — exactly the
  name the finish will refuse with) followed by every `unwatched` ID as `F-NNN (shipped,
  unwatched)`; K = its length. With nothing open the line is `hardened N of M · open 0`.
  Every fragment passes `_line`. The list is NOT capped: the features budget (≤25) bounds
  it, and a debt list that elides is a dashboard that lies by omission. (One line,
  every ID — the dashboard and the finish name the same debt by construction; a session
  reading `open 0` and running the finish is never refused.) With `errors` non-empty the
  line is exactly `hardened — unparseable feature file(s), see unparseable below` (no
  counts, no open list — the finish will refuse on the same files), and the formal
  render's existing `unparseable (N):` block names each file as it does today; the
  dashboard never degrades for this, because `finish_debt` never raises.
- **Finish line**, appended last (after `unparseable`/verbose blocks):
  `finish: ./bin/af init --graduate` — the last line always, as R4 requires, so a
  session reading the dashboard never has to remember the command.

Everything else on the formal render stays (blocked, building, awaiting-merge, plans,
worktrees, counts, queue, checks, hooks, prs, unparseable, verbose) — R4 names the queue
and checks lines as required; the rest riding along keeps a hardening feature's
`blocked:` visible, which a closed line set would hide. Retired non-starter features
count in M (R4's definition) and never in open; the finish allows them. No fourth
insertion.

### D5 — the `spec new` refusal (`af_lib/specgen.py`, `af_lib/cli.py`)

`cli.py`: `new.add_argument("--harvest", action="store_true", help="graduating phase only: mint a harvest proposal (af spec new is otherwise refused while graduating — docs/workflow.md)")`.

`specgen.cmd_new`, first statements, before `_load_doc` reads stdin:
```
phase = init.read_phase(root)
if phase is init.INVALID:
    raise _Fail("product/af.json is unparseable or carries an unknown phase — fix it "
                "before af spec new (./bin/af check names the error)")
if phase == "graduating" and not args.harvest:
    raise _Fail("graduating phase — new specs wait until the hardening queue is paid "
                "(./bin/af status shows what is open); harvest proposals pass --harvest; "
                "finish: ./bin/af init --graduate")
if args.harvest and phase != "graduating":
    raise _Fail("--harvest is the graduating phase's flag — this repo is not graduating "
                "(./bin/af status shows the phase)")
```
All three exit 1 through `run`'s `_Fail` handler (`af spec: <msg>` on stderr), nothing
read, nothing written. The no-flag message names the finish command and the hardening
queue because R2's text requires both — the same reason R1 keeps the command in the
`[graduate]` LOG line. The INVALID arm is the fail-closed shape D2 already uses
(cli-tool.md: never fall back silently on an invalid config file); `evolve` and `next-id`
are untouched (R2) — this is not a sweep making every subcommand phase-aware.

Why R2's parts earn their keep over the finish predicate alone (the fewer-parts design:
no flag, no refusal, a product spec minted during graduating simply becomes one more
backlog feature the finish refuses): without the refusal a team can grow the queue
faster than it pays it and the finish never arrives — the refusal is what bounds the
phase, and it is what lets the finish condition be read off feature status alone. The
second refusal (`--harvest` outside graduating) is R2's own clause ("no phase licenses
it"); it turns a session following graduating route text in the wrong repo into a
message instead of a silent mint.

### D6 — route text, R5 (`commands/spec.md`, `skills/spec-writing/SKILL.md`)

`commands/spec.md` route 3, exact replacements:
- Preconditions: `product/af.json` carries `"phase": "graduating"` (`./bin/af status`
  renders the GRADUATING header) — replaces "carries no `phase` key (graduated — … formal
  header)"; `product/baseline.json` exists and the every-non-starter-is-`backlog` clause
  stay.
- Subagent output: unchanged inputs; adds the **evidence sort** — every proposal is
  tagged `tested` (every `test:` node passes now, today's content bar) or `untested`
  (at least one behaviour has no passing node); an untested proposal's `test:` nodes
  name the file and node the hardening plan will create, in the project's test directory
  (the directory the CI test command runs — `tests/` when none exists), e.g.
  `python3 -m pytest tests/test_<slug>.py::test_<behaviour> -q`; `owns.tests` names
  that same not-yet-existing file; never `"manual": true` for behaviour a test could
  assert, never a node claimed to pass.
- Mint: `./bin/af spec new --harvest --json -` (replaces `--json -`).
- After the mint commit: propose ONE separate `groom:` commit —
  `./bin/af backlog queue <ID> [<ID> ...]` over the untested IDs in ID order (the
  subcommand's operand is `ids nargs="+"` in `af_lib/cli.py`, verified at plan time),
  then `./bin/af check --fast --changed`, commit `groom(harvest): queue <N> features for
  hardening` — following `/af:kickoff`'s precedent (BACKLOG.md rides only `groom:`
  commits; the starter stays unqueued). Next: `/af:done --harvest`.

`skills/spec-writing/SKILL.md` Harvest mode: the bullet "A capability whose proto-plans
carry non-struck `## Untested` lines … until F-024 ships the honest form is `"manual":
true`" is REPLACED by the untested-proposal rule above (quoting the ledger line in `why`
stays). The `owns` bullet's "An empty `owns.tests` is legal and honest — that feature is
then `unwatched`" is replaced by: an untested proposal's `owns.tests` names the test file
its nodes name; empty `owns.tests` is refused by the human at the proposal step because
the finish will refuse it. Hard lines unchanged.

### D7 — route text, R6 (`commands/done.md`, `skills/completing/SKILL.md`)

`commands/done.md` Harvest route, exact replacements:
- Precondition (f), new: `product/af.json` carries `"phase": "graduating"`, else stop:
  "not in the graduating phase — the harvest route needs an opened graduation".
- Per `backlog` feature, step (0), new, before (1): a feature whose `owns.tests` is empty
  or any of whose `owns.tests` globs matches no file (`git ls-files -- <glob>` prints
  nothing) is SKIPPED by name — `skipped F-00N: queued for hardening (owns.tests
  <empty|names tests/… which does not exist yet>)` — never a mismatch, never a verifier
  spawn; the loop continues with the next ID. (The harvest minted these with nodes the
  hardening plan creates — a node that would fail for a missing file is not red, it is
  the queue.)
- The sentence pair tying a harvested feature's empty `owns.tests` to an unwatched note in
  its review is deleted from this route (the verifier's own unwatched bullet in
  `agents/verifier.md` stays — a formal feature may still ship unwatched knowingly).
- After the starter retirement and the local gate preview, the route's closing next line:
  `next: /af:build <top of queue> or /af:auto N over the hardening queue (N = how many
  features to run — commands/auto.md); finish with ./bin/af init --graduate when af status
  shows open 0`.

`skills/completing/SKILL.md` Harvest variant: one paragraph added after "What differs per
feature" — the skip rule and why it is not a mismatch (a `test:` node naming a file the
plan will create is the hardening contract, not a claim), and that the unwatched bullet
never rides a harvest review because such a feature never reaches the verifier here.

### D8 — docs, R7 (`docs/adoption.md`, `docs/workflow.md`, `docs/status.md`, `docs/checks.md`)

- `docs/adoption.md` Graduating: steps 1–3 of the table rewritten to D2's note, the
  graduating key and D2's LOG line verbatim, plus the sentence that a rerun of
  `--graduate` is also a supported recovery; a new **Finishing** subsection with D3's
  order, the refusal line verbatim (stderr, exit 1), the `[graduated]` LOG line verbatim,
  the `check_refs` dependency sentence, and the one-sentence rule "deterministic: R1–R4;
  session prose observed at the activation checkpoint: R5–R6".
- `docs/workflow.md`: the `/af:spec --harvest` row and the `/af:done --harvest` row carry
  D6/D7's preconditions, the evidence sort, the `--harvest` mint flag, the groom commit,
  the skip-by-name rule and the next line; the spec table gains the R2 refusals (all
  three messages verbatim, the INVALID one included).
- `docs/status.md`: the phase paragraph names three renders; a **Graduating phase render**
  section pins the header suffix, the hardened line grammar (M, N, open, K, the starter's
  appearance, no cap and why) and the finish line, and says what stays from the formal
  render.
- `docs/checks.md`: the `phase` row reads "`phase` (if any) is `discovery` or `graduating`;
  graduating runs every formal check (the wall, the gate, budgets). Readers: `af init
  --graduate` dispatches on it (opening vs finish), `af spec new` and `af status` read it,
  the gate validates its value".

### D9 — F-020's shipped requirements (its feature file, `docs/retro.md`)

Gate rule `shipped_requirements`: a shipped feature's requirements may change when its
Notes grow in the same range. Commit 5 rewrites F-020 R5 ("flips … to the formal phase" →
"opens the graduating phase (F-024 R1); the rest unchanged"), R6 (the harvest sorts by
evidence, F-024 R5) and R7 (harvest ships only tested features; untested ones are queued,
F-024 R6), adds the dated `[Discovered]` Notes line via `./bin/af spec evolve F-020`, and
corrects `docs/retro.md`'s one sentence. F-020's `test:` nodes for R5 (`test_init_graduate`)
keep passing because Commit 1 rewrites that test's phase assertions (Tests, R1).

### D10 — owns amendment (already applied)

R2's backend is `af_lib/specgen.py` (`cmd_new`), not `af_lib/spec.py` (the frontmatter
parser, untouched by this plan). The swap and its dated `[Discovered]` line were applied
to F-024's file at plan time and ride the plan commit; nothing remains to do.

### Lens self-report

- **testing**: `must:` lines whose test covers only the happy path: 0 of R1–R4 — each
  test below names its refusal/boundary rows (R1: the formal-repo refusal reworded, the
  INVALID-af.json refusal of `run_init(graduate=True)`, the graduating-is-formal rows;
  R2: all three refusal messages, the stdin-ordering row, the evolve-unaffected row; R3:
  the refusal's two halves separately and together, the unparseable-file branch with its
  path, the vacuous zero-feature path via the starter, the red-self-verify branch, the
  `check_refs` dependency on both sides; R4: the `open 0` boundary, the starter rendered
  as open, the shipped-unwatched rendering, the joint starter row, the unparseable-file
  row, the finish line last under verbose too). Named error paths with no test: none —
  each is listed above by the row that covers it.
- **simplicity**: new moving parts, counted one per line — (1) the `graduating` phase
  value; (2) the `--harvest` flag; (3) the `cmd_new` refusal with three arms; (4)
  `finish_debt`; (5) `_run_finish`; (6) the three render insertions; (7) the `[graduated]`
  LOG tag; (8) the evidence-sort rule in the harvest route; (9) the `groom(harvest)`
  commit step; (10) the done-route skip-by-name step; (11) the done-route phase
  precondition (f); (12) `tests/test_graduating.py`. Twelve. The fewer-parts design (no D5 at all, the finish predicate alone) and the
  sentence refusing it are in D5. Deleted or replaced: the discovery-only `_phase_key`
  writer (generalised), the inline phase-drop block in `_run_graduate` (moved), the
  "until F-024 ships, `manual: true`" bullet and the "empty owns.tests is legal" bullet in
  the spec-writing skill, the unwatched-note sentence pair in the done router, F-020
  R5–R7's superseded wording. Cheaper alternatives quoted and rejected in D3
  (predicate-first), D4 (second render function) and D5 (no refusal). Deletion drill, one
  year out (the lens asks for the list): `init.py`, `specgen.py`, `status.py`, `cli.py`,
  `commands/spec.md`, `commands/done.md`, `commands/init.md`, two skills, four owned docs,
  `docs/retro.md`, F-020's feature file, plus `tests/test_graduating.py`,
  `tests/test_discovery.py`, `tests/test_gate.py`, `tests/test_cli.py`,
  `tests/test_spec_command.py`, `tests/test_done_command.py` — about twenty; the honest
  cost of a phase (every reader of `PHASES` is a file), with D5's share kept for the reason
  in D5.

### Architecture-time self-report

- Coupling: `init.py` gains one local import (`retro`, inside `finish_debt`, cycle named
  in a comment); `specgen.py` gains `init.read_phase`; `status.py` gains
  `init.finish_debt` and `init.STARTER` (it already imports `init`), and does NOT reach
  into `gate._owns` — N is derived from `unwatched`, so the render and the finish share
  one predicate. File jobs unchanged: init = phase truth and transitions; specgen = spec
  writer; status = render; cli = argv surface.
- Feature over layer: one idea (the phase) touches init (truth), specgen/status (two
  readers), cli (one flag), four route files, four docs — the readers are the point, each
  reads through `read_phase`, never the file.
- Deletion drill: see the simplicity self-report.
- Design it twice: (a) a phase-keyed dispatch in each reader (chosen: three `==`
  comparisons against one tuple), vs (b) a `Phase` object with per-phase hooks — (b) is a
  framework for two values; rejected.
- Tactical tradeoff, logged: the local `retro` import.

## Tests

`tests/test_graduating.py` (new, owned) plus edits to `tests/test_discovery.py` (owned,
F-020's graduation tests change). Helpers reused from `tests/test_discovery.py` /
`tests/test_init.py` / `tests/test_checks.py` (`discovery`, `commit_all`, `mini_repo`,
`feature`, `write`, `snapshot`, `run_af`). Every row runs `run_init`/`build_status`/
`run_checks`/`run_gate`/`specgen.run` in-process; the vendored `bin/af` by subprocess for
at most ONE black-box row per `must:` (entry-point wiring, exit code, stream). Rows with
many scenarios are `pytest.mark.parametrize`d or split into named helpers whose assertion
messages name the row — the `test:` node (`::test_graduate_finish` etc.) selects every
parametrized case.

- **R1 `test_graduate_opens_phase`** — a discovery fixture graduated: `af.json ==
  {"phase": "graduating"}` (and `{"mode": "visionary", "phase": "graduating"}` on a
  `--mode` fixture), `read_phase == "graduating"`, `did: product/af.json phase =
  graduating` present, the reworded interruption note present and BEFORE the af.json
  did-line, exactly one `[graduate]` LOG line containing `discovery → graduating`,
  `baseline <sha12>`, `one-feature-one-PR` and `finish: ./bin/af init --graduate`.
  Formal-equivalence rows, each on a `mini_repo` with `{"phase": "graduating"}`:
  `run_checks` returns no `phase` finding and DOES return `no features found` when
  `product/features/` is emptied (check_nonempty active — in discovery it is not);
  budgets: a 61-line CLAUDE.md and no baseline → a `budgets` finding (in discovery the
  same repo yields none); gate: a range flipping af.json to graduating without a
  decisions line → the `af.json changed without a decisions-line addition` finding and
  the schema message containing `(discovery|graduating)` on a `"phase": "beta"` range;
  (the status row — header contains ` — GRADUATING phase` and not `DISCOVERY` — lands in
  Commit 2 with D4). Refusal rows: plain `run_init` in a graduating repo runs the formal
  steps (exit 0, phase intact); `run_init(graduate=True)` on a formal repo with NO
  `product/af.json` raises `not in the discovery or graduating phase` (the `{"mode": …}`
  -without-`phase` fixture is R3's re-run row — both `None` shapes covered, named);
  `run_init(graduate=True)` on `{"phase": "beta"}` and on malformed JSON raises
  `unparseable`, snapshot intact. RED against: `PHASES` left at one value (read_phase →
  INVALID → the gate's schema finding appears where none is expected); `_phase_key`
  still writing `discovery`; the INVALID arm dropped from the dispatch.
- **R2 `test_spec_new_refused_while_graduating`** — in-process via `specgen.run(args)`
  with a stub stdin (`monkeypatch.setattr(sys, "stdin", io.StringIO(...))`) and `cwd` the
  fixture: graduating + no flag → `_Fail` message starts `graduating phase — new specs
  wait` AND contains `finish: ./bin/af init --graduate` and `hardening queue` (R2's two
  named things), stdin NOT consumed (the body is invalid JSON and the phase message, not `invalid
  JSON`, is raised — the ordering row); graduating + `--harvest` → return 0, file written;
  formal + `--harvest` and discovery + `--harvest` → message contains `not graduating`,
  nothing written (snapshot); INVALID af.json, with and without `--harvest` → message
  starts `product/af.json is unparseable`, nothing written; `spec evolve` on the graduating
  fixture appends as today. ONE subprocess row: `bin/af spec new --json -` on the
  graduating fixture → exit 1, stderr contains `af spec: graduating phase — new specs
  wait`, stdout empty, `product/features/` byte-identical. RED against: the check placed
  after `_load_doc`; the `and not args.harvest` clause dropped; the INVALID arm dropped
  (the formal path mints).
- **R3 `test_graduate_finish`** (parametrized rows) — a graduating fixture (graduate a
  discovery repo, commit) with the starter `backlog` and two minted features: finish
  refused, `RuntimeError` matching `graduation unfinished — not shipped or retired:` and
  naming `F-001 (backlog)`; snapshot shows the phase key intact and no `[graduated]` LOG
  line. Then: starter `retired`, one feature `shipped` with tests, one `shipped` with
  empty `owns.tests` → refused naming only the unwatched half (`unwatched (owns.tests
  empty): F-003`), no `not shipped or retired:` label; one `in-progress` and one unwatched
  → both halves, labels in order; `retro.unwatched` monkeypatched to return
  `["F-005", "F-003"]` → the message renders `F-003, F-005` (RED when `finish_debt`'s
  `sorted()` is dropped — the row is constructible because the sort is local). All shipped-with-tests →
  exit 0, `af.json` removed (phase was the only key) / `{"mode": …}` kept, exactly one
  `[graduated]` line. **Red self-verify row**: all shipped-with-tests, `.githooks/pre-push`
  hand-edited (F-020's break) → return 1, `af.json` still `{"phase": "graduating"}`, no
  `[graduated]` line, and `graduation unfinished` ABSENT from the output (step 1 returned
  before the predicate). **Interrupted-graduation row**: delete the starter and
  `.githooks/pre-push` from a graduating fixture whose other features are shipped → the
  finish re-creates the starter (`did: product/features/F-001-adopt-af.md`) and then
  refuses naming `F-001 (backlog)` — step 1 precedes step 2 and the vacuous path is
  closed. **Joint starter row** (lands in Commit 2 with D4, beside R4): the same
  fixture's `build_status` line 2 is `hardened N of N · open 1: F-001 (backlog)` — the
  dashboard names what the finish refuses. Unparseable feature file → message starts
  `graduation unfinished — unparseable:` and contains that file's path. **`check_refs`
  dependency rows, both sides**: a shipped feature whose `owns.tests` names a missing file
  → `run_checks(mode="fast")` returns a `refs` finding naming the glob (the wall is red
  before the finish could be reached); a `backlog` feature whose `owns.tests` names a
  missing file → `run_checks(mode="fast")` returns NO `refs` finding and `run_gate` over
  the range that adds it is clean (the mint commit lands — if this row is red at build
  time, the plan is wrong about `check_refs`'s scope and `af_lib/checks.py` becomes a real
  edit, which F-024's `owns.code` covers). Re-run after finish: `graduate=True` on the
  now-formal `--mode` fixture (`{"mode": "visionary"}`, no `phase` key) raises the D2
  refusal. ONE subprocess row:
  `bin/af init --graduate` on the refused fixture → exit 1, stderr contains `error:
  graduation unfinished`, stdout holds only `did:`/`skip:`/`note:` lines. RED against:
  predicate evaluated before the formal steps (the interrupted row finishes vacuously);
  `retro.unwatched` call dropped (the unwatched row finishes); `_run_formal`'s return not
  propagated (the red self-verify row finishes).
- **R4 `test_status_graduating`** — `build_status` on a graduating `mini_repo` with the
  starter (`backlog`), F-002 shipped with tests, F-003 shipped without, F-004 in-progress,
  F-005 retired: line 1 ends ` — GRADUATING phase`; line 2 is exactly `hardened 1 of 4 ·
  open 3: F-001 (backlog), F-004 (in-progress), F-003 (shipped, unwatched)` (open_ in path
  order, then unwatched); the `queue:` and `checks:` lines are present; the last line is
  exactly `finish: ./bin/af init --graduate`; the text contains neither `DISCOVERY` nor
  `Graduate when ready`. Boundary: starter retired, all hardened → `hardened 2 of 2 · open
  0`. A `blocked:` on F-004 renders the `blocked (1):` line (the superset reading).
  `checks.MAX_FEATURES` open IDs (the budget's own constant, not a literal) render on one
  line, none elided. The last-line assertion is parametrized over `verbose` on and off.
  **Unparseable row**: one malformed feature file → line 2 is exactly `hardened —
  unparseable feature file(s), see unparseable below`, the `unparseable (1):` block names
  the file, no `status: degraded` marker, the finish line still last. RED against: M
  counting the starter; the starter omitted from open; `retired` listed as open; the
  finish line appended before the verbose block; the hardened-line insertion raising on a
  parse error.
- **F-020's `test_init_graduate` and `test_gate_accepts_phase_key`** (owned
  `tests/test_discovery.py`) — the phase assertions move to graduating (`af.json ==
  {"phase": "graduating"}`, `read_phase == "graduating"`, the LOG line contains `finish:`),
  the interruption-note literal moves to D2's wording, the `match="not in discovery
  phase"` literal moves to `not in the discovery or graduating phase`, the `(discovery)`
  message literal becomes `(discovery|graduating)`; every ci.yml, hook and CLAUDE-block
  row stays byte-for-byte. `tests/test_gate.py:346` (F-003's) carries the same schema
  literal and changes with it — a co-owner test that genuinely moves.
- **Co-owner route tripwires that must move**: `tests/test_spec_command.py::
  test_harvest_route_text` pins `carries no \`phase\` key` → pins `"phase":
  "graduating"` and `--harvest --json -`; `tests/test_done_command.py::
  test_harvest_route_and_unwatched` keeps every pin (the verifier's unwatched bullet and
  the router's harvest literals all survive) and gains `queued for hardening`;
  `tests/test_cli.py` gains the `--harvest` flag on the `spec new` parser surface. Honest
  label: these pin TEXT; R5–R6 content is the checkpoint's.
- **Not asserted by pytest** (honest labels): that a session sorts proposals correctly,
  mints with `--harvest`, proposes the groom commit, skips untested features by name,
  and that the finish is reached in a real repo — R5/R6/R7 are manual; the activation
  checkpoint (Commits) and the verifier own them.

## Commits

1. **`feat(F-024): graduating phase — vocabulary, opening, finish`** — `af_lib/init.py`
   (D1–D3), `tests/test_graduating.py` (R1 and R3 rows EXCEPT the two that read
   `build_status` — the R1 status row and the R3 joint starter row land in Commit 2 with
   D4, so no commit carries an owned test that cannot pass at that commit), `tests/test_discovery.py`
   (moved literals), `tests/test_gate.py` (one literal), F-024 feature file
   (`status: in-progress` — the flip rides the commit that makes it true, and every owns
   glob matches from this commit on because `tests/test_graduating.py` lands here — plus
   the dated `[Discovered]` line pinning the "nothing written" reading). 5 files.
2. **`feat(F-024): spec new refusal and the graduating render`** — `af_lib/specgen.py`,
   `af_lib/cli.py` (D5), `af_lib/status.py` (D4), `tests/test_graduating.py` (R2, R4
   rows plus the two status rows deferred from Commit 1), `tests/test_cli.py` (the
   `--harvest` flag — F-002's genuine co-change). 5 files.
3. **`docs(F-024): harvest route sorts by evidence; done route skips the queue`** —
   `commands/spec.md`, `skills/spec-writing/SKILL.md` (D6), `commands/done.md`,
   `skills/completing/SKILL.md` (D7), `tests/test_spec_command.py`,
   `tests/test_done_command.py` (the moved pins). 6 files.
4. **`docs(F-024): graduating phase in adoption, workflow, status, checks`** — the four
   owned docs (D8), `commands/init.md` (its "graduate" bullet gains "in a graduating repo:
   the finish" — F-007's route file, one sentence, reverse ownership satisfied by F-007
   shipped; F-007's `tests/test_plugin.py` does not move → named co_change finding for
   the human to waive). 5 files.
5. **`docs(F-020): R5–R7 superseded by F-024`** — F-020's feature file (requirements
   rewrite + `af spec evolve` Notes line, D9), `docs/retro.md` (one sentence). 2 files.
6. **ACTIVATION CHECKPOINT** (no commit of its own; results land as dated Notes lines on
   F-024 via `af spec evolve`, each naming the scratch repo and SHA — the LOG 2026-10-03
   recommendation). Scratch repo, `af init --discovery`, two proto-plans (one with a
   passing test, one with an `## Untested` line), commit; fresh sessions per leg:
   (a) `./bin/af init --graduate` → `af status` renders GRADUATING, `hardened 0 of 0 · open
   1: F-001 (backlog)`, finish line last; `af spec new --json -` is refused with the R2
   text; `./bin/af init --graduate` again is refused naming `F-001 (backlog)` (the
   dashboard and the finish agree).
   (b) `/af:spec --harvest` → proposals tagged tested/untested, the untested one's `test:`
   names a file under `tests/` that does not exist, mint via `--harvest`, the session
   proposes the `groom(harvest)` commit and `af backlog queue` lands it.
   (c) `/af:done --harvest` → ships the tested feature, prints `skipped F-00N: queued for
   hardening`, retires the starter, closes with the next line naming `/af:build`.
   (d) `./bin/af init --graduate` → refused naming the queued feature; `/af:build F-00N`
   → `/af:done F-00N` through the ordinary loop (the verifier confirms the new test
   asserts the must); then `./bin/af init --graduate` → `[graduated]`, af.json gone,
   formal `af status`.
   All four legs run; any leg that fails is a framework bug: fix forward in a numbered
   commit, re-run the leg.
7. **`chore(F-024): acceptance review + shipped flip`** — `/af:done F-024` (the verifier
   writes the review; the flip rides the same commit).

Gate expectations named up front (F-020's precedent, PR #60 carried ten waivers): editing
`init.py`/`cli.py`/`status.py`/`specgen.py` and the route files touches code co-owned by
F-002, F-004, F-005, F-008, F-011, F-015, F-020, F-023; their docs move with Commit 4 and
the tests of F-002 (test_cli), F-003 (test_gate), F-008 (test_spec_command), F-011
(test_done_command) and F-020 (test_discovery) move genuinely; F-004, F-005, F-015, F-023
and F-007 tests have no honest assertion to gain, so their `co_change` findings are waived
by the HUMAN in a trailer commit (the auto-mode classifier refuses agent-written
`Sync-Waived` trailers). `owns.code` is not shrunk to dodge findings. LOC: 3119 today,
estimate +70–90 (init +45 with `finish_debt`, the two-half message and the moved drop
block; status +15; specgen +10; cli +3), ceiling 3300 — no budget raise, and the margin is
stated so nobody later trades the step order or the uncapped line for LOC.

## Review

**Round 1** — critic: shippable-once-fixed (11 findings, 2 major, 0 blockers); advocate:
qualified yes (12 findings, protect set of 9); specialist testing: shippable-once-fixed
(7 findings, 2 major, 0 blockers); specialist simplicity: shippable-once-fixed (5
findings, 2 major, 0 blockers). Every verdict is in its accepting set and no blocker was
raised; one finding is CONTESTED — C10 (cap the hardened line's open-ID list) proposes
exactly what advocate A5 and PROTECT SET item 4 forbid (no truncation of the debt list),
so the planner does not judge it alone. Result: **not converged: contest** → round 2
audits.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | `af spec new` on INVALID af.json falls through to the formal path — fail-open in the R2 enforcement path (major) | accepted — §D5 third arm, §Tests R2 INVALID rows, §D8 workflow.md |
| C2 | the finish's fail-closed step 1 has no test on the finish path; `_run_formal`'s rc not pinned as propagated (major) | accepted — §D3 step 1 explicit `rc` line, §Tests R3 red self-verify row |
| C3 | dashboard says `open 0` while the finish refuses by name (starter asymmetry) (minor) | accepted — §D3 `finish_debt` shared predicate, §D4 open list = `open_` incl. starter, §Tests R4 line and joint row, §Commits leg (a) |
| C4 | finish's unwatched predicate weaker than D7's "test file does not exist" shape (minor) | accepted, option (a) — §Scope exclusion, §D3 dependency sentence (`check_refs` makes it a `refs` finding), §Tests R3 `check_refs` row; "unwatched" not widened |
| C5 | `status → gate._owns` private reach unreported (minor) | accepted — §D4 N derived from `unwatched`, no `gate._owns`; §Architecture self-report names `status → init` |
| C6 | `af backlog queue <ids>` and `/af:auto N` signatures referenced, not pinned (minor) | accepted — §D6 quotes `ids nargs="+"` from cli.py, §D7 names commands/auto.md's `N` |
| C7 | docs/checks.md readers sentence inaccurate (minor) | accepted — §D8 checks.md row lists all four readers |
| C8 | two meanings of "finish" in one command's output (minor) | accepted — §D2 note reworded `rerun ./bin/af init (completes the opening's formal steps)`, both recoveries pinned in adoption.md; §Tests lists the moved literal |
| C9 | plan/feature-file inconsistencies: D10 already applied; checks.py "not edited" vs "editing"; F-020's refusal literal moves (minor) | accepted — §D10 "already applied", §D1 checks.py not edited (co-change claim only), §Tests F-020 row lists `not in discovery phase` as a moving literal |
| C10 | uncapped open-ID line in an agent-context render (minor) | CONTESTED by A5 / PROTECT SET 4 — planner's view recorded in §D4 (features budget ≤25 bounds it; a debt list that elides lies by omission; R4 mandates the IDs); carried to round 2 for the fresh panel's ruling |
| C11 | R3 refusal has no black-box row; stream unstated (minor) | accepted — §D3 step 3 names stderr/stdout, §Tests R3 subprocess row |
| A1 | R3's "nothing written" reading lives only in the plan; the verifier reads the feature file | accepted — §D3 pins a dated `[Discovered]` Notes line in Commit 1; §Commits 1 |
| A2 | local `retro` import is a named tactical tradeoff, not a refactor invitation | accepted — §D3 comment naming the cycle, §Architecture self-report "tactical tradeoff, logged" |
| A3 | INVALID af.json in D5 — critic's to press; guard: one `elif`, not a sweep | accepted with C1 — §D5 says "not a sweep" |
| A4 | LOC estimate optimistic; restate as a range | accepted — §Commits gate paragraph +70–90 with the margin's purpose stated |
| A5 | never truncate the open-ID list | accepted — §D4 "NOT capped" with the reason; this is what contests C10 |
| A6 | starter basename literal in D4 → reuse init's constant | accepted — §D4 `init.STARTER` |
| A7 | `--harvest` is a speed bump, not a lock; refuse hardening proposals | accepted — §Scope third exclusion widened to hooks and the "speed bump" sentence |
| A8 | verbatim doc mirrors are the existing convention; refuse generated docs / string-sync tests | noted — no change; nothing proposed one |
| A9 | checkpoint must run all four legs including (d) | accepted — §Commits 6 "All four legs run" |
| A10 | eight co-owners + human waiver is the owns model's cost; never shrink owns to dodge | accepted — §Commits gate paragraph "owns.code is not shrunk" |
| A11 | scope cowardice check: none | noted |
| A12 | superset formal render justified; no fourth insertion | accepted — §D4 "No fourth insertion" |
| testing-1 | finish's fail-closed branch untested; self-report justification wrong (major) | accepted with C2 — §Tests R3 red self-verify row, §Lens self-report corrected |
| testing-2 | self-report claims an R1 INVALID row that does not exist (major) | accepted — §Tests R1 INVALID rows (bad value and malformed JSON), self-report lists only existing rows |
| testing-3 | unparseable-feature refusal has a swappable oracle (minor) | accepted — §Tests R3 asserts `graduation unfinished — unparseable:` plus the path |
| testing-4 | R2 spawns the real CLI for every row (minor) | accepted — §Tests R2 in-process via `specgen.run` with stub stdin, one subprocess row |
| testing-5 | `unwatched` order not pinned (minor) | accepted — §D3 "sorted IDs by that function's contract", §Tests R3 opposite-insertion row |
| testing-6 | starter asymmetry never tested on one fixture (minor) | accepted with C3 — §Tests R3 joint starter row |
| testing-7 | one node carries 6–8 scenarios (minor) | accepted — §Tests preamble: parametrize or named helpers, the `test:` node still selects every case |
| simplicity-1 | self-report undercounts moving parts; no fewer-parts design refused (major) | accepted — §Lens self-report recount (eleven, one per line), §D5 names the no-refusal design and the sentence rejecting it |
| simplicity-2 | finish condition computed twice, already disagreeing at leg (a) (major) | accepted with C3 — §D3 `finish_debt`, §D4 renders from it, §D7 next line "open 0", §Commits leg (a) |
| simplicity-3 | the second D5 refusal protects nothing (minor) | rejected — R2 mandates it ("no phase licenses it"); what it prevents is stated in §D5 (a session following graduating route text in a non-graduating repo gets a message, not a silent mint); evolving R2 is the human's call, not the planner's |
| simplicity-4 | deletion drill ~fourteen files, not acted on (minor) | accepted — §Lens self-report lists the files (about twenty) and keeps D5's share for D5's reason |
| simplicity-5 | finish command repeated in seven places; drop it from the LOG line and the D5 refusal (minor) | rejected for the LOG line — R1 requires the `[graduate]` line to name the finish command; the D5 half was accepted in round 1 and REVERSED in round 2 (r2C2 / r2A3 / r2-simplicity-1: R2 requires the refusal to name the finish command too) — rejected for both; §D5 message carries `finish: ./bin/af init --graduate` |

**Round 2 (audit)** — critic: shippable-once-fixed (5 findings, 2 major, 0 blockers;
withdraws C10); advocate: qualified yes (6 findings, protect set of 11; withdraws C10,
upholds A5); specialist testing: shippable-once-fixed (4 findings, 1 major, 0 blockers);
specialist simplicity: shippable-once-fixed (3 findings, 1 major, 0 blockers; withdraws
C10). Audit clause (1): every reviewer confirmed the round-1 "accepted" dispositions
landed in their named sections and the two rejections' reasons hold; the one accepted
disposition that cut below the spec (simplicity-5's D5 half) was caught by three
reviewers independently and is reversed above. Clause (2): no blocker was carried; the
contested C10 received three `withdraws` rulings and none upholding it — the contest is
closed. Clause (3): each new finding names why round 1 missed it (paths created by the
round-1 revision, or sections audited for LOC and waivers rather than per-commit test
alignment). Every verdict is in its accepting set, no blocker is open, no blocker was
raised, no finding is contested. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | withdraws C10; residual: the R4 density row should use the budget constant, not a literal 20 (minor) | accepted — §Tests R4 uses `checks.MAX_FEATURES`; C10 closed |
| r2C2 | §D5 refusal no longer names the finish command R2 requires (major) | accepted, option (a) — §D5 message restored, §Tests R2 asserts `finish: ./bin/af init --graduate` and `hardening queue`; simplicity-5 disposition reversed |
| r2C3 | the mint design assumes `check_refs` is status-scoped; nothing asserts the backlog side (major) | accepted — §D3 dependency paragraph states both sides (scope verified in docs/checks.md), §Tests R3 adds the backlog-side row with the build-time consequence named |
| r2C4 | status-dependent rows land in Commit 1, one commit before `status.py` (minor) | accepted — §Commits 1 and 2: the R1 status row and the R3 joint starter row move to Commit 2 |
| r2C5 | `init.STARTER` asserted, not verified (minor) | accepted — §D4 names `STARTER = "F-001-adopt-af.md"` (basename, `af_lib/init.py` line 20, verified at plan time, compared against `Path(f.path).name`) |
| r2A1 | withdraws C10, upholds A5; optional: density row on the budget constant | accepted — same as r2C1 |
| r2A2 | disposition audit clean; label nit (C1 "third arm" is the first `if`) | noted — order in §D5 is right (fail-closed before policy); the C1 row's wording stands as history |
| r2A3 | §D5 refusal cut below R2 (major) | accepted with r2C2 |
| r2A4 | protect set survived; budgets hold; no accretion | noted |
| r2A5 | scope cowardice re-check: none | noted |
| r2A6 | `--harvest` is budgeted best-effort; never promote it to a gate or hook | noted — §Scope exclusion 3 holds |
| r2-testing-1 | `finish_debt` raising on an unparseable file reaches the dashboard untested; self-report said "none" (major) | accepted — §D3 `finish_debt` never raises (returns `errors`), §D4 pins the exact unparseable line and the surviving `unparseable (N):` block, §Tests R4 unparseable row, self-report names it |
| r2-testing-2 | ordering oracle rests on unpinned contracts; the opposite-order row names no RED break (minor) | accepted — §D3 `sorted(retro.unwatched(root))` local, `load_features` sort verified and cited; §Tests R3 row uses a monkeypatched reversed list and names the RED break |
| r2-testing-3 | finish line last asserted only on the default render (minor) | accepted — §Tests R4 last-line assertion parametrized over verbose |
| r2-testing-4 | the `None` arm's two shapes (absent file; `{"mode": …}` without `phase`) not both named (minor) | accepted — §Tests R1 names the absent-file fixture, §Tests R3 re-run row names the `--mode` fixture |
| r2-simplicity-1 | simplicity-5's D5 half collides with R2 (major) | accepted with r2C2 — the D5 half is withdrawn, one string carries the command |
| r2-simplicity-2 | withdraws C10: the uncapped line is the simpler design (minor) | accepted — §D4 "NOT capped" stands; C10 closed |
| r2-simplicity-3 | recount omits the done-route precondition (f): twelve, not eleven (minor) | accepted — §Lens self-report counts twelve |

outcome: converged (round 2)
