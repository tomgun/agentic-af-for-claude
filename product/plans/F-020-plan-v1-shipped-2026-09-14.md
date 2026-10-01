# Plan: F-020 — Prototype-first lifecycle (discovery phase and graduation)

See `product/features/F-020-prototype-first-lifecycle-discovery-phase-and-graduation.md`.
Founding context: VISION limits the framework to long-lived products, so a
prototype gets nothing from af today — no lenses, no TDD rule, no decision
trail — and the old framework's Discovery *profile* (advisory gates, never
dogfooded) is the failure this must not repeat. Its author's last recorded
judgment (v5 redesign plan, 2026-04-26) is the design rule here: **lightness
in content, never in enforcement**. Spec decisions already taken by the human
at /af:spec: spec-less `/af:build` (not a new command, not CLAUDE.md prose);
harvested features land `shipped`, verifier-accepted; mandatory artifacts =
VISION + LOG + Ideas + dated proto-plans; discovery enforcement = tests-pass
CI only; the graduation PR carries every harvested feature, one review+flip
commit per feature (the `blocked:` question, answered 2026-09-13 — a logged
exception to one-feature-one-PR, recorded by `af init --graduate` itself).

## Goal

A repo can start under af in a **discovery phase**: `af init --discovery`
scaffolds three gate-free artifacts (`product/VISION.md`,
`product/decisions/LOG.md`, `product/BACKLOG.md` Ideas) plus `product/plans/`,
a tests-only CI, the plugin reference and the vendored checker — no feature
files, no owns/co-change gates, no git hooks. `/af:build "<task>"` builds
prototype tasks with the SAME fresh-implementer + lenses + verify-fix loop the
formal loop uses, adding a test-first rule and two logging duties (a dated
proto-plan written BEFORE code, one LOG line after). `af status` shows the
phase, what was built recently, what is in flight, what is open for the
human, and how to graduate. One human decision — `af init --graduate` —
flips the repo to the formal phase with the prototype grandfathered by the
baseline; `/af:spec --harvest` turns observed behaviour + the accumulated
trail into feature files; `/af:done --harvest` ships them with a verifier
review each. Truth owners: `af_lib/init.py` owns both phase transitions and
every scaffolded byte; `af_lib/checks.py` owns the phase-aware wall;
`af_lib/status.py` owns the discovery dashboard; the routers/skills own the
session behaviour; `docs/adoption.md` owns the lifecycle narrative.

## Scope

Covers R1–R8 of F-020.

**NOT in scope** (named home for each):
- Formal `af init` scaffolding `product/VISION.md` — the open `[feedback]`
  Ideas entry; this plan scaffolds VISION only on the `--discovery` path.
- `/af:auto` in a discovery repo — it reads `af backlog next`, which has no
  Queue; it stops with the existing "no live entry" path. No discovery
  autonomy: prototype decisions are the human's by definition.
- Reversing graduation (formal → discovery). One-way by design, the same
  rule as "no single PR can downgrade a strict repo" (adopter mode). A repo
  that wants to prototype again does it in a new repo.
- Deferred/batched git (`git_mode: deferred` of the old framework). Git is
  the memory here; a discovery commit is cheap because no hook runs.
- Harvest quality beyond structure: whether the harvested `must:` lines are
  the *right* capabilities is plan-review/verifier/human territory, exactly
  as for interview-mode specs (docs/workflow.md "what the backend proves").
- Discovery in CI mode (headless `/af:build`) — F-013's re-entry list.
- Multi-area/monorepo discovery (`area:` needs feature files) — re-enters
  with a monorepo adopter asking for it.

## Design

### Design it twice — the phase signal (load-bearing)

| | A: `"phase": "discovery"` in `product/af.json` | B: absence of `product/features/` | C: `product/DISCOVERY.md` |
|---|---|---|---|
| Truth | explicit, committed, one JSON key next to `mode`/`wip_limit` | implicit — any stray file silently changes phase | a sentinel file |
| Gate | validated where af.json is already validated (`gate._wip_limit`) | nothing to validate; nothing to refuse | ANTIPATTERNS 6 |
| Graduation | delete the key (absent = formal, the same convention as absent `mode` = tech-lead) | create the dir — invisible in a diff | delete file |

**A.** `PHASES = ("discovery",)` lives in `af_lib/init.py` next to `MODES`
(af.json is init's file; gate already imports `MODES` from there). One
reader: `init.read_phase(root) -> "discovery" | None | INVALID` — `None` for
an absent file (absent IS formal; `"formal"` is never a valid value), the
sentinel `INVALID` for unparseable JSON, a non-dict, or an unknown `phase`
value. Every caller ROUTES `INVALID` as formal (still the STRICT phase: no
discovery relief), but it is never silent (re-plan C25, cli-tool
Correctness "refuse to run on an invalid config — never fall back
silently"): `run_checks` emits `Finding("phase", "product/af.json",
"unparseable or unknown phase — fix the file")` in EVERY phase (exit 1);
`build_status` renders that finding under `Checks` and suffixes the header
`— phase: INVALID af.json` instead of switching to the formal render
unannounced (which R3's must forbids); `_run_graduate` precondition 1's
message names the parse failure instead of "not in discovery phase" while
the file visibly says discovery. ONE predicate: `init.phase_valid(value)`
(the `phase in PHASES` set test) imported by `gate._wip_limit` and
`read_phase` alike — no second af.json validator (advocate protect set).

### `af_lib/init.py` — `--discovery`, `--graduate`, `--test`

`run_init(root, upgrade=False, mode=None, discovery=False, graduate=False,
test_cmd=None, setup_cmd=None)` (re-plan C27: the `--setup` slot arrived in
round 2 and the signature had not followed). Git-probe first, as today.

**Discovery path (`_run_discovery`)** — refuses (RuntimeError, nothing
written) when any `product/features/**/*.md` or `product/baseline.json`
exists, or `CLAUDE.md` already carries the af `MARKER`, or `.githooks/`
exists: "already af-managed — discovery is for a pre-adoption repo"
(re-plan C35: a copied formal CLAUDE.md would otherwise leave a discovery
repo whose agent instructions run the formal loop, and graduation
precondition 3 would later demand a discovery block that never existed). Steps,
all skip-on-exists via `_write`:

1. `product/VISION.md` ← `VISION_SKEL` (rough by design):
   ```
   # Vision (discovery draft — rough is fine; graduation harvests from it)

   ## What & why
   <one paragraph: the product idea and the problem it solves>

   ## Who
   <named roles, never "users">

   ## Not now
   <what this prototype deliberately ignores>
   ```
   `product/decisions/LOG.md` ← `LOG_HEADER`; `product/BACKLOG.md` ←
   `BACKLOG_SKEL`; `product/plans/` mkdir; `.gitignore` ← `GITIGNORE`.
   **No** `product/features/` dir, **no** starter.
2. `.github/workflows/ci.yml` ← `CI_DISCOVERY_HEAD + TEST_JOB.format(...)`.
   `TEST_JOB` is ONE constant, the project-test job, reused verbatim by
   graduation (round-2 C14/A13 — the job must survive the transition):
   ```
   name: ci
   # Least privilege: this job runs the project's own tests, so the token they
   # can see stays read-only.
   permissions:
     contents: read
   on:
     push:
       branches: [main]
     pull_request:
       branches: [main]
   jobs:
   ```
   ```
     tests:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         # af: this project's tests — in discovery the ONE wall (no af check, no gate).
         # Graduation keeps this job and adds the adopter wall above it.
         # af-setup-command
         - run: |
             {setup}
         # af-test-command
         - run: |
             {test}
   ```
   `{test}` = `--test CMD` when given, else `PLACEHOLDER_TEST` =
   `echo "af: set this project's test command — af init --discovery --test CMD" && exit 1`
   — red until set, never a vacuous green (ANTIPATTERNS 1). `{setup}` =
   `--setup CMD` when given (e.g. `pip install pytest`), else
   `PLACEHOLDER_SETUP` = `true  # af: dependency install — af init --discovery --setup CMD`
   (round-2 C17: without an init-written setup slot every real project
   hand-edits the file and graduation's overwrite path becomes the rare
   case; with it, both commands are init-owned bytes). Block-scalar form
   (`run: |` + the command on its own indented line — round-1 C11): a
   command containing `: `, `#` or quotes cannot break the YAML, and
   `init.discovery_test_command(root)` reads exactly the first non-blank
   line after the `run: |` that follows the `# af-test-command` marker
   (`discovery_setup_command` likewise for `# af-setup-command`). The
   marker line `DISCOVERY_TEST_MARKER = "# af-test-command"` is the ONE
   anchor, resolved by `discovery_test_command` alone: status prints the
   result as the dashboard's `Test` line and the build router READS that
   line — one grammar, in Python, tripwired once; never re-parsed from
   ci.yml by eye (re-plan C33). Re-run with `--test`/`--setup` on an existing
   ci.yml: the corresponding placeholder command line is replaced
   byte-exactly when present (`did: ci.yml test command set`), otherwise
   `skip: ci.yml test command already set (<current command>) — --test not
   applied; edit .github/workflows/ci.yml by hand` (same shape for
   `--setup`; re-plan C32: the flag lost to the file by rule, so the line
   says so AND what CI actually runs) — init never rewrites a human-edited
   file.
3. `CLAUDE.md` ← `CLAUDE_DISCOVERY_BLOCK`, exactly 5 lines, `MARKER` inline
   in line 1 (same marker-guard as `_claude`):
   ```
   ## Agentic AF <!-- af --> — DISCOVERY phase: prototype under principles; no specs, no owns gates yet
   Run `./bin/af status` first each session — it shows the phase, recent proto-plans, open questions.
   Build every prototype task with `/af:build "<task>"`: proto-plan first, test first, one LOG line.
   Later work → `product/BACKLOG.md` Ideas; decisions → `product/decisions/LOG.md`; no feature files.
   Graduate to specs + gates: `./bin/af init --graduate`, then `/af:spec --harvest`, `/af:done --harvest`.
   ```
   Named deviation from F-005's A5 (formal block names no `/af:` command):
   the discovery phase's whole value IS the `/af:build` route, and this same
   init writes the plugin reference; one `/plugin install` confirmation
   stands between the text and the command, as for every adopter.
4. plugin reference — `_plugin_ref`, unchanged.
5. `product/af.json` ← merge `{"phase": "discovery"}` (+ `mode` when
   `--mode` given) via the `_mode` merge pattern; `skip:` when already set.
6. vendoring — `_vendor`, unchanged (the dashboard and graduation run from
   the vendored copy; the SessionStart hook injects `./bin/af status`).
7. `self_verify_discovery`: probes af.json phase == discovery, ci.yml
   present, `enabledPlugins["af@agentic-af"]` true, `bin/af` executable,
   `CLAUDE.md` marker present; then EXECUTES `./bin/af check --fast` via
   subprocess and requires exit 0 — proving the vendored checker READS the
   phase (a "no features found" red here is a wiring failure). When
   `--test` was passed ON THIS INVOCATION (round-2 C23: an idempotent rerun
   must not spend 300 s running the suite), it runs that command ONCE
   — pinned (re-plan C30): first `note: running test command once (timeout
   300 s)` on the same stream as the `did:`/`skip:` lines (one stream
   convention for all of init — advocate A26), then `subprocess.run(["bash",
   "-e", "-o", "pipefail", "-c", cmd], stdin=DEVNULL, capture_output=True,
   timeout=300)` — a shell line run BY a shell with the semantics GitHub's
   default `run:` uses, never argv-split (A28; the human's own flag, never repo
   content — the argument-array rule's boundary is repo-derived `test:`,
   F-002 2026-09-13), so `a; b` cannot read
   `exited 0` locally yet stop red at `a` in CI; stdin closed so a prompting
   suite cannot hang a TTY session; the last 10 lines of combined output
   relayed indented; `TimeoutExpired` caught → `note: test command timed
   out after 300 s`, still exit 0 — and prints `note: test command
   exited N` — informational, never the verdict (the wording never says
   FAIL or error; docs/adoption.md states that init's exit code is the
   scaffold's verdict, never the suite's — C30/A23) (round-1 C3: the human
   learns at init time whether the command is green on an empty repo —
   pytest exits 5 with nothing collected, so a first prototype typically
   needs `python3 -m pytest -q || [ $? -eq 5 ]` or an equivalent). The
   placeholder command prints `note: CI test command is the placeholder —
   CI is red until set` instead. Exit code = the probes' verdict. Nothing
   else: no hooks, no hooksPath config, no baseline, no starter. A rerun
   therefore writes nothing and prints `skip:` lines plus the self-verify
   report (R1 amended accordingly).

**Graduation path (`_run_graduate`)** — three preconditions, each a
RuntimeError with nothing written (all checked BEFORE the first write, so a
refused graduation leaves a repo still in discovery — round-2 C15 killed a
"fix and rerun" story whose rerun the phase precondition itself refused):
(1) `read_phase(root) == "discovery"`, else "not in discovery phase —
nothing to graduate; af init wrote nothing"; (2) NO `product/features/**/*.md`
exists, else "feature files exist in a discovery repo — remove or relocate
them, then rerun" (round-1 C6: a stray file would make `_scaffold` skip
the starter and `_baseline` skip the baseline — a fail-open transition);
(3) `CLAUDE.md`'s af block is the verbatim `CLAUDE_DISCOVERY_BLOCK` or the
`MARKER` is absent, else "the af block in CLAUDE.md was edited — restore
the 5-line discovery block or delete the af block, then rerun" (the
verbatim block is replaced in step 4; an absent block gets the formal one
from `_claude`; nothing else is a state graduation can leave consistent).
Steps:

1. `sha = HEAD` — precondition 0, checked with the other three before any
   write: no HEAD → RuntimeError "no commits yet — commit the prototype,
   then rerun ./bin/af init --graduate" (re-plan C28: a `skip:` + exit 0
   here is the cli-tool doc's green-exit-on-failure — the repo stays in
   discovery while a script reads success).
2. `product/af.json`: drop `phase` — immediately preceded by `note: if
   interrupted after this point, finish with ./bin/af init` (re-plan C34:
   once the key is gone `--graduate` refuses by precondition 1 and the
   recovery is the formal, idempotent init — named here and in
   docs/adoption.md; no reorder, `self_verify` depends on the formal
   phase; no rollback machinery — git is the undo, A29); an af.json left
   `{}` is DELETED (the gate
   refuses an empty object — `ok` requires a non-empty dict).
3. `product/decisions/LOG.md` += one line (the gate's decisions-line rule
   for af.json/baseline.json changes, satisfied structurally):
   `- <YYYY-MM-DD> [graduate] discovery → formal; baseline <sha12>; harvest next (/af:spec --harvest, then /af:done --harvest); the graduation PR carries every harvested feature — logged exception to one-feature-one-PR (F-020)`
4. `CLAUDE.md`: `CLAUDE_DISCOVERY_BLOCK` present verbatim → replaced by
   `CLAUDE_BLOCK` (`did: CLAUDE.md (discovery block → formal block)`);
   absent → left for `_claude` in step 6. (Precondition 3 excludes every
   other state.)
5. `ci.yml` — the gate must fire on the graduation PR itself (round-1 C1,
   blocker: a `pull_request` run uses the PR branch's workflow, and the
   discovery file has no `af check --gate` step), AND the project-test job
   must survive (round-2 C14/A13: bare `CI_YML` runs no project tests, so
   an overwrite would delete the one wall discovery had; `check_tests` runs
   only harvested `test:` nodes — a subset, not the suite). Graduated CI =
   `expected_ci(root)` = `CI_YML` + `TEST_JOB.format(setup=<read from the
   setup marker>, test=<read from the test marker>)` — the wall job first,
   the carried project-test job second, both init-owned bytes, and
   `discovery_test_command` keeps resolving after graduation (the marker
   is preserved). Rule: when the current `ci.yml` is byte-identical to
   `CI_DISCOVERY_HEAD + TEST_JOB.format(<same two commands>)` — every byte
   is init's own — it is OVERWRITTEN with `expected_ci(root)`
   (`did: ci.yml (discovery → adopter wall + project tests)`); init-owned
   bytes replacing init-owned bytes is not rewriting a human edit. Any
   other content → `_stage(root / CI_PATH, expected_ci(root))` writes
   `ci.yml.new` + the diff instruction and prints `todo: apply ci.yml.new
   before /af:done --harvest` (`_stage` is factored OUT of `_upgrade` — one
   staging function, two callers). `_upgrade` compares ci.yml against
   `expected_ci(root)` too (the bare `CI_YML` when no test marker exists),
   so a graduated repo is not perpetually staged `.new`. `/af:done
   --harvest` makes the gate-bearing CI a state-based precondition (below),
   so an unapplied `.new` cannot ship anything. docs/adoption.md documents
   BOTH paths, the `.new` + apply path first as the one every hand-edited
   repo takes (round-2 C17).
6. Then the existing formal sequence, unchanged and idempotent: `_scaffold`
   (creates `product/features/` and the starter — the honest zero-features
   fix, so the graduation commit itself passes the wall), `_githooks`,
   `_write(CI_PATH)` → `skip:`; `_claude` → skip (marker); `_plugin_ref`
   → skip; `_mode` (none); `_baseline` → `{"commit": sha}` (pre-adoption
   holds: only the starter exists); `_vendor`; `self_verify` (formal).
   `self_verify` gains ONE general probe (round-1 C7, narrowed by round-2
   C15): `CLAUDE.md` containing the block's line-1 prefix `## Agentic AF
   <!-- af --> — DISCOVERY phase` while `read_phase` is formal is
   `self-verify: FAIL — CLAUDE.md still carries the discovery block;
   replace it with the formal 5 lines, then rerun ./bin/af init` (exit 1;
   the named rerun is the FORMAL, idempotent init — never `--graduate`).
   Precondition 3 means graduation itself never trips it; it catches later
   drift on any adopter's rerun. Prose that merely mentions the phase never
   matches the prefix. Exit = verdict.

Docs pin the operational rule the gate implies: run `af init --graduate` as
the FIRST commit of a fresh branch off `main`, so the baseline (= that
`main` tip) is an ancestor of the graduation PR's base. A baseline minted
after other branch commits is the gate's existing "baseline set inside the
range" finding — surfaced, not special-cased.

### `af_lib/cli.py`

`init` gains a mutually exclusive group `--discovery | --graduate |
--upgrade`, plus `--test CMD` and `--setup CMD` (metavar `CMD`;
`parser.error` when either is given without `--discovery`). `--mode` stays
combinable with `--discovery`.
`cmd_init` passes the new kwargs through. Help text names docs/adoption.md.
`cmd_init` catches `RuntimeError` from the two new paths: `error: <message>`
on stderr, return 1 — a deliberate refusal is never labelled `af: internal
error` by `main()`'s catch-all and never a traceback (re-plan C26; proven
through the vendored binary, Tests below). Validation at the writer
(re-plan C29): `parser.error` when `--test`/`--setup` is empty,
whitespace-only, or contains a newline or carriage return — the block
scalar carries exactly one line, so the ONE anchor cannot diverge from the
wall (an empty body is also an invalid workflow on GitHub). Constitution
line (re-plan C37/A24/A25, adopted into the protect set): no env or
user-config tier, no prompt, no `--yes`/`--force`/`--dry-run` on any init
path — phase and mode are read from `product/af.json` only;
refuse-before-write plus the human's commit is the safety. Exit codes stay
af's own: 0/1 plus argparse's 2 for usage errors — no sysexits table (A22).

### `af_lib/checks.py` — the phase-aware wall (R2)

`run_checks`: `phase = init.read_phase(root)` (new import: checks → init;
init imports nothing from checks — no cycle; pinned by a test, not prose:
a fresh interpreter importing `af_lib.init` loads exactly the `af_lib`
module set it loads today, stdlib only, no import-time subprocess —
re-plan C36, hooks and SessionStart pay every import). When `phase == "discovery"`:
`check_nonempty` is replaced by `check_discovery(features, errors)` — every
feature file or parse error becomes `Finding("phase", <path>, "feature file
present in discovery phase — graduate first: ./bin/af init --graduate")`;
`check_budgets` returns `[]` (the discovery analog of adopter mode; the
framework repo never carries a phase key, and discovery + feature files is
red anyway, so the key cannot buy budget relief for real work). Everything
else runs as today and is a no-op over zero features. When `phase is
INVALID`: the `phase` finding named in Design A, then the formal checks
unchanged (re-plan C25). `docs/checks.md`
`schema` row gains the phase clause.

### `af_lib/gate.py`

`_wip_limit` schema: `set(data) <= {"wip_limit", "mode", "phase"}` and
`phase in PHASES` (imported alongside `MODES`); the finding message names all
three keys. Nothing else: no gate leg is phase-aware — in discovery no hook
or CI step invokes the gate, and a formal repo never has the key.

### `af_lib/status.py` — the discovery dashboard (R3; the developer's "what mode, what did we do, what's open" view, injected every session start)

`build_status` branches once: `if init.read_phase(root) == "discovery":
return _discovery_status(root)`. A discovery repo has few lines to show, so
this render trades the formal contract's terseness for grouping and
alignment (human-requested at plan time); the formal render stays
byte-identical. Full render, quiet default:

```
af status @ main 1a2b3c4 — DISCOVERY phase
  no specs, no owns gates · tests-pass CI is the only wall

Recent work
  2026-09-13  scoring-and-lives
  2026-09-12  guess-the-number-loop
  2026-09-12  project-skeleton

WIP
  2026-09-13  hard-mode                     (uncommitted)

Open for you
  scoring-and-lives: should lives reset per round or per game?

Trail   proto-plans 3 · decisions 5 · ideas 2

CI      last run on main: failure → https://github.com/o/r/actions/runs/123
Checks  ok

Graduate when ready: ./bin/af init --graduate
```

- Groups with nothing to show vanish entirely (header included): the
  common quiet state is header, `Recent work`, `Trail`, `Checks`, and the
  graduate line.
- `Recent work` = up to three proto-plans matching
  `product/plans/????-??-??-proto-*.md`, newest first by filename date then
  name, `<date>  <slug>` (slug = filename minus date, `-proto-`, `.md`).
- `WIP` = proto-plans matching that SAME glob (round-1 C12: never an
  arbitrary file in the exempt zone) that are untracked or modified per
  `git status --porcelain -- product/plans`, each tagged `(uncommitted)` —
  a task commits plan + tests + code together, so an uncommitted plan IS
  the task started and not landed.
- `Open for you` = every non-blank line under a proto-plan's `## Open`
  heading (to the next `## ` or EOF), `  <slug>: <line>` — EXCLUDING lines
  starting with `~~` (struck = answered) or `- [x]` (checked = answered),
  and everything inside a fenced ``` block (round-2 C20: a STOP's failure
  tail is one plain line followed by a fenced block, so it renders as ONE
  open item, not twenty). This is the discovery-phase `blocked:`.
  Answering = striking, checking, or removing the line in the commit that
  resolves it (docs/adoption.md states this; C12).
- `Trail` = proto-plan count · LOG.md lines matching `^- \d{4}-\d{2}-\d{2} `
  · `len(backlog.parse(root).ideas)` (F-010's parser — no second grammar).
- `CI` (round-1 C5 — the session-start PULL check for the one wall, since
  discovery commits land on `main` with no PR): precedence — the
  placeholder command → `CI      test command unset → ./bin/af init
  --discovery --test CMD`; marker missing → `CI      test command marker
  missing — see docs/adoption.md`; otherwise `gh run list --branch
  <current branch> --limit 1 --json status,conclusion,url,headSha`
  (3 s timeout, the `_gh_prs` degrade pattern) → `last run on <branch>:
  <conclusion|status> (HEAD|behind: not HEAD) → <url>` — the suffix
  compares `headSha` with local HEAD so a green run over three unpushed
  commits cannot read as current (round-2 C19); an empty list → `CI
  no runs for <branch> (workflow runs on main pushes/PRs)` (C19/A17); gh
  missing/failing → three renders, one `returncode` switch, no state
  machine (re-plan C31): `CI      unknown (gh not installed)`, `CI
  unknown (gh exit N — run gh auth status)`, `CI      unknown (gh timed
  out)` — an expired `gh auth` must not read as permanent silence
  (ANTIPATTERNS 7). Never omitted;
  render-only, never an exit code or a build-route input (A18). This is
  the second and last gh touchpoint in status.py; it shares `GH_TIMEOUT`.
- `Test` = `discovery_test_command(root)` verbatim (`Test    python3 -m
  pytest -q`) or `Test    unset → ./bin/af init --discovery --test CMD` —
  the one grammar, in Python; the build router takes this line instead of
  re-parsing ci.yml by eye (re-plan C33). Render-only, like `CI`.
- `Checks` = `run_checks` (phase-aware), `ok` or `N finding(s)` + first 3
  indented, exactly the formal semantics under a different label.
- Never rendered in discovery: the status-counts line, `queue:`, `prs:`,
  `hooks:`, blocked/building/awaiting-merge (no `gh pr list` call).
  `--verbose` adds nothing. The degraded marker path is unchanged.
- Every repo- or gh-derived fragment in this render — slug, `Open` line, `Test`
  command, `CI` conclusion/url — passes through `status._line` (F-004's
  sanitizer, 2026-09-13: one line, control characters stripped) because the
  SessionStart hook injects this render as agent context; the hook's
  data-not-instructions delimiter wraps it unchanged. Zero LOC.

### `af_lib/retro.py` — `unwatched(root)` (R8)

Returns the sorted IDs of `status: shipped` features whose filtered
`owns.tests` (via `gate._owns`-style filtering, reused) is empty. Router
step 2b prints `unwatched (N): F-00X, ...` followed verbatim by: "co-change
is silent for these — owns.tests is empty, so a code change never demands a
test change; fill owns.tests or accept the silence knowingly". Zero → the
section prints `unwatched: none`. docs/retro.md gains the section.

### `commands/build.md` + `skills/implementing/SKILL.md` — the discovery route (R4)

Router: a **Discovery route** block inserted BEFORE "Preconditions", keyed
on state (`product/af.json` has `"phase": "discovery"`), never on position:

- Argument is free text. An `F-NNN`/`NFR-NNN` argument → stop: "discovery
  phase has no features — graduate first: ./bin/af init --graduate".
- Preconditions: clean tree — where "clean" is state-based (round-2
  C16/A16): `git status --porcelain` empty EXCEPT an uncommitted proto-plan
  matching `product/plans/????-??-??-proto-*.md` whose slug equals this
  task's, plus the paths its `## Touches` names — that is the resume state;
  any other dirty path → stop. The test command = the `Test` line of `./bin/af
  status` (which resolves `discovery_test_command` — one grammar, in
  Python, never re-parsed from ci.yml by eye; re-plan C33); `unset` → stop
  and ask the human to set it (never invent a test command). Green baseline = that command exits
  0 ONCE before any spawn (a red baseline stops, as in the formal route) —
  EXCEPT when `product/plans/` holds zero committed proto-plans (round-1
  C3, state-based, runner-agnostic): the very first task has nothing to
  baseline, so the baseline run is skipped and the unit's own red-then-green
  run becomes the first baseline; from the second task on, the test
  command must exit 0 on the landed repo.
- Sequence: (1) **proto-plan first** — the SESSION writes
  `product/plans/<YYYY-MM-DD>-proto-<slug>.md` (slug = kebab-case of the
  task, ≤5 words) BEFORE any spawn, from this pinned template (the `## Open`
  body is empty unless a question exists). Resume rule (R4 "writes or
  updates"; round-1 C10/A9): an UNCOMMITTED proto-plan with the same slug
  already present is resumed — `## Approach` / `## Tests to write` updated
  in place, never a second file; a committed one with the same slug means a
  new task → a new date-prefixed file. On a max-3 STOP the session appends
  under the proto-plan's `## Open` one line — `STOP after 3 fix iterations
  — see tail below` — followed by the failure tail (last 20 lines) in a
  fenced block, so the next session's dashboard shows ONE open item; the
  red code stays in the tree as evidence. Resuming that state: the fix loop
  restarts from the current tree with a fresh fix subagent and a fresh
  3-iteration budget, OR the human discards — the session proposes the
  exact `git checkout -- <the Touches paths>` line and never runs it
  (round-2 C16):
  ```
  # Proto-plan: <slug> — <YYYY-MM-DD>
  ## Task
  <the human's task, one paragraph, their words>
  ## Approach
  <3–7 bullets>
  ## Tests to write
  <the failing tests, by behaviour — written before the code>
  ## Touches
  <files created or changed>
  ## Open
  ```
  A plan written after the code is the refused retroactive plan
  (ANTIPATTERNS 10). (2) Spawn ONE fresh implementer with the skill's
  discovery substitution (below). (3) Verify = the test command; red → the
  fix loop exactly as the formal route (fresh fix subagent, verbatim
  failure tail, `At most 3 fix iterations, then STOP and report — red work
  is never committed`). A unit whose diff touches NO path named in the
  proto-plan's `## Tests to write` (written before the spawn — the
  state-based definition of "no test change", round-2 C21; no
  language-specific filename pattern) is a red of its own kind — stop and
  report, never accept. (4) The session
  appends exactly one line to `product/decisions/LOG.md`:
  `- <YYYY-MM-DD> [proto] <slug>: <the one decision this task made>`.
  (5) Propose ONE commit (proto-plan + tests + code + LOG line) to the
  human; nothing is committed without approval.
- The three router↔skill pinned lines stay full-line identical (F-012's
  tripwire): the discovery route reuses them by reference, never rewords.

Skill: a `## Discovery substitution (F-020)` section placed AFTER the pinned
fenced template (never inside it — F-012's tripwire extracts the fenced
block and counts exactly five `- ` inputs). It states: use the pinned
template with these substitutions — the five context inputs become
`product/plans/<date>-proto-<slug>.md`, `product/VISION.md`,
`product/decisions/LOG.md`, and the files the proto-plan's `## Touches`
names (nothing else up front); "Work unit" = the proto-plan's `## Task`;
Rules gain one line: `Test first: write the failing test, run it red, then
make it green — report the red run in your summary; a unit touching none of
the proto-plan's "Tests to write" paths is refused.` (same definition as
the router, C21); the lens lists are unchanged and NOT repeated
(one source of truth). The fix-subagent rule is unchanged except the verify
command is the project test command.

### `commands/spec.md` + `skills/spec-writing/SKILL.md` — `--harvest` (R6)

Router route 3: `--harvest`. State-based preconditions: `read_phase` is
formal (no key), `product/baseline.json` exists, and every feature file
other than the starter `F-001-adopt-af.md` is `backlog` — i.e. graduated and
not yet shipped anything; re-entrant by construction (round-1 A8: a session
that minted three proposals and died can resume; nothing is single-shot).
Any other state → stop and say which. Sequence: spawn ONE fresh subagent
whose ONLY write is `product/plans/harvest-<YYYY-MM-DD>.json` (results as a
file; the exempt zone, committed with the PR as evidence). Inputs: `git
ls-files`, `product/VISION.md`, `product/decisions/LOG.md`, every
`product/plans/*-proto-*.md`, `product/BACKLOG.md` (Ideas), the IDs + titles
of feature files already present (so nothing is re-proposed), and the code
the proto-plans' `## Touches` name. Output: a JSON array of `af spec new`
handoffs (the skill's existing JSON shape, no `id`), one per observed
capability — proto-plans are the first candidate boundaries, merged or split
by behaviour. Content bar (skill text): `must` = observed behaviour in the
present tense a stranger could verify; `test` = a command that exists and
passes NOW the way `check_tests` runs it — `checks._argv` split, no shell
(F-002, 2026-09-13); a command `_argv` refuses (`;` `|` `||` `$(…)`, e.g. the
project's `a || b` CI line) or that exits non-zero becomes `"manual": true`
— never a fabricated node; `owns` globs name paths present in `git ls-files`; `why`
quotes the proto-plans/LOG; nothing the code does not do. Session: present
each proposal; the human confirms, edits, or strikes; per confirmed entry
`python3 -c 'import json,sys; print(json.dumps(json.load(open(sys.argv[1]))[int(sys.argv[2])]))' <file> <i> | ./bin/af spec new --json -`
(status pinned `backlog` by the backend); then `./bin/af check --fast
--changed`, findings relayed verbatim. Hard lines unchanged (no BACKLOG.md
edit; never hand-write frontmatter).

### `commands/done.md` + `skills/completing/SKILL.md` + `agents/verifier.md` — `--harvest` (R7)

Router route: `--harvest`. Preconditions, all state-based: (a) the wall is
gate-bearing — `.github/workflows/ci.yml` contains `af check --all --strict
--gate` AND no `ci.yml.new` exists, else stop: "apply ci.yml.new first —
the graduation PR must run the gate" (round-1 C1: the license below is the
gate's; a range the gate never sees has no license); (b)
`product/baseline.json` exists; (c) `BASE` = `origin/main` when an `origin`
remote exists, else `main` (round-1 C8 — a local scratch repo has no
origin), and the range is a genuine adoption: `git ls-tree -r --name-only
"$(git merge-base BASE HEAD)" -- product/features` prints nothing (the
gate's own adopter-mode test, checked up front so a mid-PR surprise cannot
happen); (d) clean tree; (e) every non-starter feature is `backlog` or
`shipped` — shipped ones are skipped (re-entry after a partial run), any
`in-progress` → stop naming it (round-2 C18 fixed the self-contradicting
wording). Per backlog feature in ID order: (1) `./bin/af check --all
--strict` stop-on-red;
(2) manual re-verification with the human, outcomes verbatim; (3) record
`head=$(git rev-parse HEAD)`, spawn the `verifier` (fresh context; the plan
file is absent — the verifier says so, per its existing contract) — this
per-feature head IS the reviewed-sha (round-1 C2: the graduation base
commit cannot be it — `_freshness` refuses a reviewed-sha at which the
feature file is absent, and at the base no feature file exists; R7 amended
by `[Discovered]` in this PR); (4) `match` → flip `backlog → shipped` +
review as ONE commit `chore(F-00N): harvest acceptance review (verifier:
match @ <sha>) + shipped flip`; `mismatch` → review committed as evidence,
the feature STAYS backlog, continue with the next ID; ABORT → relay, re-run
that feature from (1). After the last: retire the starter — `status:
retired` + a dated Notes line — commit `chore(F-001): retire starter —
harvest shipped`. Finally `./bin/af check --all --strict --gate
BASE...HEAD`, relayed verbatim — a local preview; the wall is the PR's CI
run, which precondition (a) guarantees carries the gate. Skill: a
`## Harvest variant (F-020)` section stating the ONE relaxation and its
license — the direct `backlog → shipped` flip, permitted only in a
genuine-adoption range, where `gate` check 6 (`new-at-shipped`) demands the
verifier's full freshness evidence per feature AND the PR's CI runs that
gate; WIP is untouched (nothing passes through in-progress). Verifier: one
added bullet under "Per requirement" → after the docs line: `unwatched:
when the feature's owns.tests is empty, add the note "- unwatched:
owns.tests empty — co-change is silent for this feature"` — general, not
harvest-specific, so /af:retro's list and each feature's own review agree
(R7's "listed by ID" is this per-feature note — amended alongside).

### Coordinated edits (other features' owns) — honest co-change, no waivers

| Owner | Code touched | Co-change this plan lands (tests + docs) |
|---|---|---|
| F-002 | af_lib/checks.py, af_lib/cli.py | tests/test_checks.py (phase-aware nonempty/budgets), docs/checks.md |
| F-003 | af_lib/gate.py | tests/test_gate.py (phase key accepted / bad value refused), docs/gates.md |
| F-004 | af_lib/status.py | tests/test_status.py (formal render byte-identical when no phase key), docs/status.md (discovery rows state the same one-line rule) |
| F-005 | af_lib/init.py | tests/test_init.py (formal `run_init` unchanged; `_stage` factoring), docs/adoption.md |
| F-008 | commands/spec.md, skills/spec-writing/ | tests/test_spec_command.py (`--harvest` tripwire), docs/workflow.md |
| F-011 | commands/done.md, skills/completing/, agents/verifier.md | tests/test_done_command.py (`--harvest`, `unwatched` tripwires), docs/workflow.md |
| F-012 | commands/build.md, skills/implementing/ | tests/test_build_command.py (discovery route; five-input block intact), docs/workflow.md |
| F-014 | af_lib/retro.py, commands/retro.md | tests/test_retro.py (`unwatched`), docs/retro.md |

Zero `Sync-Waived:` trailers planned. F-019 precedent (skills/implementing +
agents/verifier edited as coordinated edits with their owners' tripwires).

### Self-report (architecture lenses, applied while drafting)

- **Coupling/cohesion**: new dependency: `checks → init` (`read_phase`,
  `PHASES`) and `status → init` (`read_phase`, `discovery_test_command`);
  `gate → init` already existed. One-line jobs: init.py = every scaffolded
  byte + both phase transitions; checks.py = the phase-aware wall; status.py
  = two renders, one branch; retro.py = one more pure query.
- **Feature over layer**: the phase idea touches 4 backend files because one
  committed fact has three consumers (wall, dashboard, gate schema) and one
  writer — inherent, not layering.
- **Deep module, narrow interface**: callers know one function
  (`read_phase`) and one constant tuple; the dashboard hides the proto-plan
  grammar; `_stage` hides the `.new` convention from two callers.
- **Isolate the volatile**: the CI YAML and CLAUDE block are constants in
  init.py like their formal siblings; the test-command anchor is ONE marker
  constant shared by status and (tripwired) the build router.
- **Optimize for deletion**: deleting F-020 = remove `_run_discovery`,
  `_run_graduate`, the two status/checks branches, `unwatched`, and four
  router/skill sections; every `read_phase` caller degrades to formal. No
  feature depends on F-020.
- **Tactical vs strategic (named tradeoffs)**: (1) budgets keyed off the
  phase rather than a baseline — accepted because discovery + features is
  red regardless; (2) docs land one commit behind their code inside the
  same PR for units 1→2 (the gate's co-change unit is the range; VISION's
  "same commit" is honoured for units 3–4 and as closely as the 5–10 file
  ceiling allows for the backend); (3) the harvest JSON lives in
  `product/plans/` (exempt zone) as committed evidence rather than a
  throwaway — cheap provenance.
- **Design it twice**: phase signal (table above); build entry, harvest
  status, artifact set, enforcement — decided with the human at /af:spec,
  alternatives recorded in the feature's `why`.
- **General vs special**: `_stage` generalises `_upgrade`'s inner loop for
  the graduation caller instead of a second copy; the `unwatched` verifier
  note is general (any feature), not a harvest special case.

## Tests

`tests/test_discovery.py` (F-020 owns): fixtures in tmp git repos per
`tests/test_init.py`'s `brownfield`/`commit_all` helpers; `run_init`
in-process (capsys), the vendored `bin/af` via subprocess against the
fixture only.

Every node is mutation-probed before it is trusted (F-017 rule, LOG
2026-09-13): the implementer's summary names the break each test went red
against — R1: `run_init(discovery=True)` writing `features/`; R2:
`check_discovery` returning `[]` with a stray feature file present; R3: the
`Open` parser not skipping fenced blocks; R5: precondition 2 removed (a repo
with feature files graduates); R8: `unwatched` ignoring status — and the
verifier repeats one probe per requirement at `/af:done`.

- **R1** `test_init_discovery_scaffold`: `run_init(root, discovery=True,
  test_cmd="python3 -m pytest -q") == 0`; asserts present: VISION.md with
  the three headings, LOG.md, BACKLOG.md, `product/plans/` dir, .gitignore,
  ci.yml containing `permissions:` + `contents: read` and the marker line
  immediately followed by the given `run:`, CLAUDE.md with the 5-line block (marker in line 1; exactly 5
  lines appended), `.claude/settings.json` plugin entry, af.json ==
  `{"phase": "discovery"}`, `bin/af` executable; asserts ABSENT:
  `product/features/`, `product/baseline.json`, `.githooks/`, and the
  hooksPath git config empty. Rerun (no flags) → no `did:` line, no
  `note: test command exited` line (C23), and a byte-identical snapshot.
  Placeholder path (no `--test`): ci.yml carries `PLACEHOLDER_TEST` and
  `PLACEHOLDER_SETUP` in block-scalar form and stdout has the placeholder
  `note:` line; with `--test "exit 3"` stdout has `note: test command
  exited 3` and the exit code is still 0 (informational); `--setup "pip
  install pytest"` lands under the setup marker. A `--test` value
  containing `: ` and `#` round-trips through `discovery_test_command`
  byte-exactly (C11). Refusal: a repo with one feature file → RuntimeError,
  snapshot unchanged. Honest label: proves bytes and refusals; that CI
  actually runs the command is GitHub's, proven at checkpoint (a2).
- **R2** `test_check_discovery_phase`: in the R1 fixture, `bin/af check
  --all --strict` exits 0 and prints `ok (0 features`; also with a 70-line
  CLAUDE.md (budgets silent). Then write `product/features/F-001-x.md` →
  exit 1, output names that path and `graduate first`. Formal fixture
  without a phase key still yields the classic `no features found` finding
  (fail-closed direction preserved).
- **R3** `test_status_discovery`: fixture with two committed proto-plans
  (one carrying an `## Open` line), one untracked proto-plan, one untracked
  NON-proto file in `product/plans/`, three dated LOG lines, two Ideas,
  placeholder ci.yml, and `PATH` = a temp bin dir holding only a `git`
  symlink and a `gh` stub that exits 127 (round-2 C24 — asserted inside
  the test, never machine-tuned): asserts the header `— DISCOVERY phase`,
  `Recent work` order (newest first, two lines), `WIP` with exactly the
  proto file tagged `(uncommitted)` (the stray file absent), `Open for
  you` line text, `Trail   proto-plans 3 · decisions 3 · ideas 2`,
  `CI      test command unset`, `Checks  ok`, the graduate line last.
  Second fixture, command set, `gh` stub exits 127 → `CI      unknown (gh
  unavailable)`; `gh` stub printing `[]` → `CI      no runs for main
  (workflow runs on main pushes/PRs)`; `gh` stub printing one run whose
  `headSha` ≠ HEAD → `(behind: not HEAD)` in the line (C19/A17). Open
  parser fixture (C20): a `~~struck~~` line, a `- [x]` line, and a fenced
  block under `## Open` are NOT rendered; the STOP one-liner above the
  fence IS. An `## Open` line carrying a tab and `\x1b` renders as one clean
  line (`_line`). A fixture with no `## Open` lines and nothing uncommitted
  asserts the `WIP` and `Open for you` headers are ABSENT. Asserts
  `backlog ` / `queue` / `prs` / `hooks:` absent. Formal fixture (no key) →
  output byte-identical to pre-F-020 (delta assertion in
  `tests/test_status.py`). Honest label: a real `gh run list` against a
  remote is observed at checkpoint (a2), never pytest-asserted.
- **R4** `manual: true`: pytest pins the router/skill TEXT only
  (`test_build_discovery_route_text`: marker literal == `init.
  DISCOVERY_TEST_MARKER`, "proto-plan" precedes "spawn" by index, the
  `[proto]` LOG grammar, the F-NNN refusal string, the test-first rule in
  the skill's substitution section, and the pinned fenced block still names
  exactly five inputs). Honest label: whether a session writes the plan
  first and the test first is the ACTIVATION CHECKPOINT's evidence, never
  pytest's.
- **R5** `test_init_graduate`: from a committed R1 fixture:
  `run_init(root, graduate=True) == 0`; af.json gone (phase was its only
  key) — and with `{"phase":"discovery","mode":"visionary"}` the mode
  survives alone; baseline.json commit == the pre-graduation HEAD;
  `.githooks/*` present + hooksPath config set; ci.yml == `CI_YML` +
  `TEST_JOB` with the fixture's setup and test commands carried verbatim
  (the init-owned discovery file was OVERWRITTEN, the project-test job
  survived — C14/A13) and no `ci.yml.new`; `discovery_test_command` still
  resolves; CLAUDE.md contains `CLAUDE_BLOCK` and not the discovery block;
  starter `F-001-adopt-af.md` present; LOG.md gained exactly one
  `[graduate]` line naming the baseline sha12; `bin/af check --fast` exits
  0; a following `run_init(root, upgrade=True)` stages NO `ci.yml.new`
  (expected_ci parity). Second fixture with a hand-edited ci.yml (one
  extra step) → ci.yml byte-identical, `ci.yml.new` == the same graduated
  content, stdout carries the `todo:` line. Refusals, each RuntimeError
  with a byte-identical snapshot AND `read_phase` still `discovery` (C15 —
  a refused graduation leaves the repo graduatable): formal fixture; stray
  `product/features/x.md` (C6); hand-edited CLAUDE af block (C15).
  Separately, `self_verify` on a formal fixture whose CLAUDE.md carries
  the block's line-1 prefix returns 1 with the FAIL line naming `./bin/af
  init`; the same fixture with the phrase "DISCOVERY phase" only in prose
  passes (C7 narrowed).
- **R6** `manual: true`: `test_spec_command.py` tripwire — router names
  `--harvest`, the three state preconditions, the single-write file
  pattern, `"manual": true` never-fabricate rule, and "confirms, edits, or
  strikes". Honest label: proposal quality is the checkpoint's + human's.
- **R7** `manual: true`: `test_done_command.py` tripwires — `--harvest`,
  the gate-bearing-CI precondition (`--gate` present, no `ci.yml.new`), the
  `BASE` resolution rule, the `git ls-tree … product/features` precondition,
  `backlog → shipped`, per-feature commit grammar, starter retirement, and
  the verifier's `unwatched` bullet; plus a real-gate round-trip in
  `tests/test_gate.py`, pinned to the real two-step sequence (round-2 C22):
  base B has zero features; commit X adds baseline.json + a decisions line
  + the feature as `backlog`; commit Y flips it to `shipped` with a review
  citing reviewed-sha X → `run_gate(B...Y)` yields no finding; the same Y
  citing reviewed-sha B → the `feature file absent at reviewed-sha`
  finding (C2's reasoning as an assertion); Y without a review →
  `shipped_flip` finding. Proves the "genuine adoption" license is the
  gate's, not prose.
- **R8** `test_retro_unwatched`: three features — shipped with
  `tests: []`, shipped with a test glob, in-progress with `tests: []` →
  exactly the first ID. Router text names `unwatched` (test_retro.py).
- **Re-plan round additions (2026-09-13, cli-tool doc; each maps to a
  finding above, none adds a node)**: R1 — refusal cases for a CLAUDE.md
  carrying `MARKER` and for an existing `.githooks/` (C35); a two-line
  `--test` value and `--test ""` → argparse exit 2 with usage on stderr,
  snapshot unchanged (C29); the `skip: … --test not applied` text when the
  command is already set (C32); the `note: running test command once` line
  precedes the `exited N` line, and a monkeypatched `TimeoutExpired` → the
  `timed out` note, exit 0 (C30). R2 — `product/af.json` with a trailing
  comma → exit 1 naming `product/af.json` and `unparseable or unknown
  phase`; same for `{"phase": "beta"}` (C25). R3 — the `Test` line in both
  states (C33); the `gh` stub gains an exit-4 case → `gh exit 4 — run gh
  auth status`, and a missing-binary case → `gh not installed` (C31); an
  INVALID af.json fixture renders the header suffix and the finding under
  `Checks` (C25). R5 — an uncommitted fixture → RuntimeError naming `no
  commits yet`, snapshot unchanged (C28); the interrupt `note:` precedes
  the `did: af.json` line (C34). Black-box through the vendored `bin/af`
  (C26/C27): `init --graduate` on a formal fixture → exit 1, `error:` on
  stderr, no `Traceback`, snapshot unchanged; `init --discovery` with a
  feature file → same; `init --discovery` happy path → exit 0; `init
  --test x` without `--discovery` and `init --discovery --graduate` → exit
  2 (usage). `--help` exits 0 and names the three flags and
  docs/adoption.md — an assertion on presence, NOT a golden (argparse
  wraps at terminal width; the critic's golden is declined). Import pin
  (C36): a fresh `python3 -c` importing `af_lib.init` and printing the
  loaded `af_lib*` module names equals the set pinned at build time.
- Budget delta (F-011–F-015 precedent, never exact counts): no new command,
  skill, hook, or agent; features 20 of 20 (this IS the last v1.0 slot —
  raising the cap is a checks.py edit + LOG entry, not this feature's
  business). Custom LOC, per file (round-1 C9/A7 — the first estimate was
  optimistic; round-2 A20 nudged it again): init.py +170–215 (five
  multi-line constants ≈50, two paths + three preconditions ≈85,
  `read_phase`/`discovery_test_command`/`discovery_setup_command`/
  `expected_ci`/`_stage`/discovery self-verify ≈60), status.py +75–95
  (six groups, Open parser with fence/strike exclusion, gh run line with
  four states), checks.py +15, gate.py +5, cli.py +20, retro.py +10 →
  **+295–360**, landing at ≈2605–2670 of 3000 (headroom ≈330–395 for
  post-v1.0 work). Re-plan round (2026-09-13): the accepted C25–C36 fixes
  add ≈35 LOC (init.py ≈20: INVALID sentinel + `phase_valid`, precondition
  0, two refusal probes, the pinned test-command run, two notes; cli.py
  ≈5; status.py ≈6; checks.py ≈2; gate.py ≈2) → **+330–395**, landing at
  ≈2640–2705 against the 2309 base at review; the base moved to 2379 on main
  (F-002/F-004/F-006 fixes, 2026-09-13), so the same delta lands at
  ≈2709–2774. This exceeds the advocate's ≤2-LOC envelope (A34) by
  design and is named as such: C25, C28 and C30 are fail-closed
  correctness defects the cli-tool doc surfaced, not domain polish; the
  shrink order below is unchanged; the trigger moves 2700 → 2800 by the
  human's decision (2026-09-13, LOG entry) — ≥200 headroom is the
  post-v1.0 reserve. If the build lands above 2800,
  what shrinks — in this order, none load-bearing (A12): the `--test`
  re-run replacement (the human edits ci.yml by hand; the `CI` hint text
  changes to say so), then the informational init-time test-command run
  (C3's note), never the wall, the phase signal, or a route.

Review IDs (C-/A-numbers) and "replaces X" narration live in this plan and
LOG.md, never in code or template comments; comments say why, 1–2 lines
(docs/CODE_QUALITY.md; F-019's verifier flagged the opposite pattern on
2026-09-13).

## Commits

Sequenced under the flip-at-first rule AND `check_tests` reality: every
non-manual `test:` node runs the moment status is in-progress, so ALL five
R-named nodes land green in unit 1 (the F-016/F-018 bug class is designed
around here, not deviated from).

1. `feat(F-020): discovery phase — af.json phase key, phase-aware checks/status, init --discovery/--graduate, retro unwatched` —
   `af_lib/init.py`, `af_lib/cli.py`, `af_lib/checks.py`, `af_lib/gate.py`,
   `af_lib/status.py`, `af_lib/retro.py`, `tests/test_discovery.py` (R1, R2,
   R3, R5, R8 nodes + the af.json phase-key cases), `product/decisions/LOG.md`
   (one entry: the phase-key decision, the budgets-by-phase tradeoff, the
   graduation-PR exception to one-feature-one-PR as THIS repo's recorded
   decision — round-1 A6; the adopter-side line `af init --graduate` writes
   is the adopter's record, not ours — and the one exception to "init never
   overwrites": it may replace a file it can prove it wrote byte-for-byte,
   round-2 A15). Flips `status:
   backlog → in-progress` riding this commit (dead-glob rule: every owns
   glob matches after this commit — `tests/test_discovery.py` is created
   here; all other owned paths pre-exist). 8 files. (The `blocked:` question
   itself was answered at plan time and cleared in the plan commit, with a
   dated Notes line — a build never starts over a stale question.)
2. `test(F-020): owners' co-change tests + deterministic docs` —
   `tests/test_init.py`, `tests/test_checks.py`, `tests/test_status.py`,
   `tests/test_gate.py` (incl. the R7 gate round-trip), `tests/test_retro.py`,
   `docs/checks.md`, `docs/status.md`, `docs/gates.md`, `docs/retro.md`.
   9 files.
3. `feat(F-020): /af:build discovery route, af init docs` —
   `commands/build.md`, `skills/implementing/SKILL.md`,
   `tests/test_build_command.py`, `tests/test_discovery.py` (R4 tripwire),
   `commands/init.md`, `commands/retro.md`, `docs/adoption.md` (the
   discovery → graduate walkthrough with BOTH ci.yml paths, `.new` + apply
   first (C17); the "first commit of a fresh branch off main" rule; the
   `--setup`/`--test` slots; and two sentences the panel demanded: in
   discovery ONLY the
   tests-pass CI enforces — test-first and the no-test-change refusal are
   best-effort session behaviour observed at the checkpoint (C5); an open
   question is answered by removing or striking its line in the commit that
   resolves it (C12)), `docs/workflow.md`. 8 files.
4. `feat(F-020): /af:spec --harvest, /af:done --harvest, verifier unwatched note` —
   `commands/spec.md`, `skills/spec-writing/SKILL.md`, `commands/done.md`,
   `skills/completing/SKILL.md`, `agents/verifier.md`,
   `tests/test_spec_command.py`, `tests/test_done_command.py`,
   `docs/workflow.md`. 8 files.
5. **ACTIVATION CHECKPOINT** (human-observed, scratch repo, plugin loaded by
   local path from this branch; F-007/F-012 precedent): (a) `git init` a
   scratch prototype; `af init --discovery` (placeholder) exits 0 and the
   `note:` names the placeholder; a fresh session's SessionStart injects the
   discovery dashboard (`— DISCOVERY phase` header visible — existence ≠
   activation). (a2) The ONE wall observed firing (round-1 C4/C5, the
   ANTIPATTERNS 13 proof): push the scratch repo to a private GitHub repo
   (plain CI, no Claude tokens); observe the placeholder run RED; `af init
   --discovery --setup "pip install pytest" --test "python3 -m pytest -q ||
   [ $? -eq 5 ]"` (both slots init-written — no hand edit), push, observe
   GREEN; the next session's dashboard `CI` line shows that conclusion +
   URL with `(HEAD)`; after one local commit without a push it shows
   `(behind: not HEAD)` (C19). Both run URLs go in the Notes entry. (b) Two
   real `/af:build "<task>"` runs (e.g. a guess-the-number CLI game, then a
   scoring rule): firsthand evidence that the proto-plan commit content
   precedes the code in the unit diff, the implementer's summary names a
   red-then-green test run, one `[proto]` LOG line per task, the first task
   ran with the zero-proto-plans baseline skip (C3), and `af status` shows
   `Recent work` and an `Open for you` line when one is written. A unit
   touching none of the proto-plan's "Tests to write" paths must be REFUSED
   (construct one, C21). Construct one max-3 STOP: the dashboard shows ONE
   open item with the fenced tail, the tree stays dirty, and the next
   `/af:build` with the same task enters the resume state instead of
   refusing on "clean tree" (C16/C20). (c) `af init --graduate` as the
   first commit of a branch off main, from TWO states (round-2 C17): the
   (a2) repo (init-owned bytes) → exits 0, ci.yml OVERWRITTEN with the
   adopter wall PLUS the carried project-test job — the PR's CI shows both
   jobs run (C14); a second scratch repo whose ci.yml was hand-edited →
   the `.new` + `todo:` path, `/af:done --harvest` REFUSING until it is
   applied (C1), then accepting. LOG line present in both. (d) `/af:spec
   --harvest`: proposals presented, at
   least one struck by the human, the rest minted; every `test:` shown
   passing before minting; a second invocation after minting is accepted
   and re-proposes nothing already present (A8). (e) `/af:done --harvest`:
   one review+flip commit per feature, starter retired, local `af check
   --all --strict --gate BASE...HEAD` green, AND the graduation PR's CI run
   on GitHub shows the gate step executed and green (C1) — URL in the Notes
   entry. Named failure signatures: plan written after code; a fabricated
   test node; a sixth `- ` input inside the pinned block; `backlog →
   shipped` refused by the gate (a plan bug, not a gate bug); a CI run red
   for a dependency reason (install line missing — a template bug, not the
   wall). Outcome lands as `chore(F-020): record activation checkpoint`
   — F-020's file only: dated Notes entry + `blocked:` cleared. Until then
   `blocked:` carries this checkpoint text; `/af:done F-020` only after it.
6. `chore(F-020): acceptance review (verifier: match @ <sha>) + shipped flip`
   — normal `/af:done` flow.

## Review

### Round 1 — Critic ∥ Advocate (parallel, fresh context, five inputs each)

**Critic** (verdict: shippable-once-fixed — one blocker C1, six majors
C2–C7, five minors C8–C12; all dispositioned below and applied to the
sections above). **Advocate** (verdict: qualified yes — intent intact;
twelve findings, three of them fixes A6/A8/A9, one estimate correction A7,
the rest an explicit protect set the planner adopts as-is: no new command,
skill, hook or sentinel; no reduced lens set; no structural discovery gate;
test-first stays content with checkpoint evidence; graduation one-way;
commit 1 unsplit). Synthesis rule applied: accept findings, judge fixes,
preserve intent — every accepted fix states what it replaces or defers.
Round 2 is required (a blocker stood).

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Graduation PR runs with the tests-only ci.yml — the gate that licenses `backlog → shipped` never fires on that range; nothing surfaces the pending `.new` (blocker) | **Accepted, both halves of the fix.** Replaces "always stage `ci.yml.new`": `_run_graduate` OVERWRITES ci.yml when it is byte-identical to init's own discovery template with the marker command substituted (init-owned bytes → init-owned bytes), stages `.new` + prints `todo:` otherwise; `/af:done --harvest` gains the state-based precondition "ci.yml contains `--gate` and no `.new` exists"; checkpoint (c)/(e) observe both paths and the PR's CI gate step. Intent preserved: the relaxation's license is now demonstrably the gate's. |
| C2 | R7 "reviewed-sha = the graduation base commit" is gate-infeasible (`_freshness` refuses an absent feature file); plan silently deviated; "listed by ID" vs per-feature note (major) | **Accepted.** R7 amended in the feature file (this PR): reviewed-sha = the per-feature head recorded before its flip commit; unwatched = a note in that feature's own review. Plan sentence names why the base cannot be the reviewed-sha. Replaces the spec wording, not the mechanism. |
| C3 | First-task deadlock: a fresh prototype's test command exits non-zero with zero tests, so the green-baseline precondition can never be met (major) | **Accepted, both suggested forms.** State-based rule: zero committed proto-plans → baseline run skipped, the unit's own red-then-green is the first baseline; plus `self_verify_discovery` runs the command once and prints `note: test command exited N` (informational). Replaces the unconditional baseline rule for exactly one state. |
| C4 | The wall is never observed firing; template has no dependency-install step (major) | **Accepted.** Checkpoint (a2): push a private scratch repo (plain CI, no Claude tokens), observe placeholder RED then configured GREEN, URLs in Notes; commented install line added to `CI_DISCOVERY_YML`. Adds checkpoint effort, not code. |
| C5 | CI outcome invisible to the agent in discovery (commits go to main; no pull check) — an advisory gate in effect (major) | **Accepted.** `CI` dashboard line from `gh run list --branch <current> --limit 1` with the `_gh_prs` degrade pattern (`CI      unknown (gh unavailable)`); docs/adoption.md states that in discovery only CI enforces and test-first/refusal are best-effort. Replaces "no gh call at all" with one bounded call; the advocate's "no structural discovery gate" protect holds — this pulls the wall's verdict in, it adds no wall. |
| C6 | `_run_graduate` with a stray feature file → starter and baseline silently skipped: fail-open transition (major) | **Accepted.** Refuses (RuntimeError, nothing written) when any feature file exists, mirroring `_run_discovery`; R5 test gains the refusal case. |
| C7 | Hand-edited discovery CLAUDE block survives graduation forever (major) | **Accepted, generalised.** `self_verify` (formal) fails when CLAUDE.md carries the `DISCOVERY phase` token while no phase key exists — catches the graduation case and any later drift on a rerun; R5 test covers it. |
| C8 | `origin/main` hardcoded; the local scratch checkpoint has no origin (minor) | **Accepted.** `BASE` = `origin/main` when an `origin` remote exists, else `main`; pinned in the route and the final gate preview. |
| C9 / A7 | LOC "+~180" implausible (minor / estimate) | **Accepted.** Per-file estimate, +255–315, headroom ≈375–435; ordered shrink list if the build lands >2700 (drawn from A12's non-load-bearing set). |
| C10 / A9 | R4 "writes or updates" unpinned; same-slug resume; orphan after STOP (minor) | **Accepted.** Uncommitted same-slug proto-plan is resumed in place, never re-created; on a max-3 STOP the failure tail lands under `## Open` so the next dashboard shows it. |
| C11 | `run: {test}` YAML injection (minor) | **Accepted.** Block-scalar `run: |` form; `discovery_test_command` reads the line after it; R1 test round-trips a command with `: ` and `#`. |
| C12 | WIP scan unfiltered; `## Open` has no answered mechanic (minor) | **Accepted.** WIP filtered to the proto glob; docs sentence: answer by removing/striking the line in the resolving commit. |
| A1 | Intent intact, no fix | Noted. |
| A2 | Deferral unavailable at 20/20 — any scope cut is deletion (constraint on the panel) | Adopted as a rule for round 2: no R was cut; none is proposed for cutting. |
| A3 | Keep test-first as content; no structural discovery gate | **Protected.** C5's `CI` line is a pull check on the existing wall, not a new gate; the only refusal remains in-session with checkpoint evidence. |
| A4 | Keep the `/af:` names in the discovery CLAUDE block | **Protected** (the named A5 deviation stands). |
| A5 | Graduation-PR exception is right; protect | **Protected**; C1 strengthens its license rather than weakening the exception. |
| A6 | Exception recorded only adopter-side; stale `blocked:` text | **Accepted, adjusted.** Commit 1's LOG entry records the exception in THIS repo; `blocked:` is CLEARED in the plan commit with a dated Notes line (not rewritten to the checkpoint text — that would make `/af:build` refuse; the checkpoint blocker is set after unit 4, F-017/F-018/F-019 precedent). |
| A8 | Harvest single-shot; make re-entrant | **Accepted.** Precondition = graduated AND every non-starter feature is `backlog`; existing IDs + titles join the subagent's inputs. Replaces the "only the starter" clause. |
| A10 | Budgets silent in discovery — protect | **Protected.** |
| A11 | Accretion vectors to refuse | Adopted verbatim as round-2 guardrails; none was taken. |
| A12 | Tradeable non-load-bearing items | Used as the ordered shrink list under the LOC estimate. |

### Round 2 — Critic ∥ Advocate (fresh instances, same five inputs, asked to verify round-1 dispositions)

**Critic** (verdict: shippable-once-fixed — no blocker; confirmed C1–C3,
C5, C6 applied honestly; found the C7 rerun path dead and two new problems
introduced by the C1 fix; C13–C24 below). **Advocate** (verdict: qualified
yes — confirmed every round-1 disposition honest and intent intact;
independently found the same C1-fix defect as C14 (A13), plus A14–A17;
confirmed C5's `CI` line and C1's precondition stayed inside "pull check
on the existing wall" (A18)). Two rounds is the cap: no round 3; no
reviewer verdict of reject/no stands, so the fixes below are planner
judgment, self-attested, applied to the sections above. Residual trust:
the verifier's cross-check at `/af:done` and human merge review.

| # | Finding (severity) | Disposition |
|---|---|---|
| C13 / A14 | R5 `must` still says "stages ci.yml.new" while the plan overwrites — the C2 silent-deviation class (major) | **Accepted.** R5 amended in the feature file by `[Discovered]` in the plan commit: overwrites an init-owned discovery ci.yml (project-test job carried), stages `.new` otherwise; refusals named. |
| C14 / A13 | Bare `CI_YML` has no project-test step — graduation deletes discovery's one wall; `check_tests` runs only harvested nodes (major) | **Accepted — the round's load-bearing fix.** Graduated CI = `CI_YML` + the discovery `TEST_JOB` carried verbatim (`expected_ci(root)`), on BOTH the overwrite and `.new` paths; `_upgrade` compares against the same expectation; the marker survives so `discovery_test_command` still resolves. Replaces the bare-`CI_YML` overwrite. |
| C15 | C7's "fix and rerun" is dead: the phase key is gone before self-verify fails, and `--graduate` refuses without it; probe token too broad (major) | **Accepted, restructured.** The CLAUDE af block becomes graduation PRECONDITION 3 (verbatim discovery block or absent), checked with the other two before any write — a refused graduation leaves the repo graduatable. The general probe stays, narrowed to the block's line-1 prefix, FAIL text naming `./bin/af init` (formal, idempotent). Replaces the `skip:` + post-hoc-fail design. |
| C16 / A16 | Clean-tree precondition contradicts the resume rule; post-STOP resume unpinned (major) | **Accepted.** Clean = porcelain empty except the same-slug uncommitted proto-plan + its `## Touches` paths; resume = fresh fix subagent with a fresh 3-iteration budget, or a human-approved discard whose exact `git checkout -- <Touches>` line the session proposes and never runs. Checkpoint (b) constructs the state. |
| C17 | Checkpoint (c) asserts the overwrite path from a hand-edited repo; the `.new` path is the real norm (major) | **Accepted, with a judged fix.** The critic's "make `.new` primary in docs" is taken; the critic's implicit premise (hand-editing is the norm) is answered by an init-written `--setup CMD` slot, so a normal project needs NO hand edit and the byte-identical rule is not widened (his stated constraint honoured). Checkpoint (c) runs from both states. Replaces the commented install hint. |
| C18 | Harvest precondition self-contradictory (minor) | **Accepted.** "backlog or shipped; shipped skipped; in-progress → stop naming it". |
| C19 / A17 | `CI` line: empty-run state unspecified; last run ≠ local HEAD (minor) | **Accepted.** `no runs for <branch> (…)` state; `headSha` requested; `(HEAD)` / `(behind: not HEAD)` suffix; R3 fixture stubs all four states. |
| C20 | `Open for you` renders a 20-line tail as 20 questions; struck lines still render (minor) | **Accepted.** Parser skips `~~`, `- [x]`, and fenced blocks; STOP writes one line + a fence; fixture added. |
| C21 | "no test change" undefined without owns (minor) | **Accepted.** State-based: the unit diff must touch a path the proto-plan's `## Tests to write` names; identical text in router and skill. |
| C22 | R7 gate fixture as written cannot pass (minor) | **Accepted.** Two-step fixture (mint backlog at X, flip citing X) + the negative `reviewed-sha = base` case + the no-review case. |
| C23 | Every rerun executes the suite; R1 "no-op" wording stale (minor) | **Accepted.** The informational run happens only when `--test` is passed on that invocation; R1 amended by `[Discovered]`: a rerun writes nothing and prints `skip:` lines plus the self-verify report. |
| C24 | "PATH scrubbed of gh" machine-dependent (minor) | **Accepted.** Temp bin dir with a `git` symlink and a `gh` stub, asserted in the test. |
| A15 | Overwrite exception unlogged in this repo | **Accepted.** One clause in commit 1's LOG entry. |
| A18 | `CI` line and harvest precondition stayed inside the wall (confirmation) | Noted; the render-only / never-an-input property is now stated in the Design. |
| A19 | All other round-1 dispositions honest (confirmation) | Noted. |
| A20 | LOC still light; keep the shrink order | **Accepted.** Estimate restated +295–360 (≈2605–2670); shrink order unchanged. |

**Protect set carried into the build** (advocate rounds 1+2, adopted
verbatim as guardrails for the implementer and the verifier): discovery
`ci.yml` stays tests-only with no `af` step; the project-test job survives
graduation; one af.json key, fail-closed to formal, absent = formal, no
sentinel; spec-less `/af:build` runs the same implementer with the
unreduced lens set; test-first and the "Tests to write" refusal stay
in-session content with checkpoint evidence; proto-plan before spawn, one
`[proto]` LOG line, one human-approved commit; graduation one-way and
refused-before-write on three states; the graduation-PR exception licensed
by the gate running in the PR's CI, per-feature head as reviewed-sha, WIP
untouched; `CI` dashboard line render-only; harvest re-entrant, `test:`
nodes run before minting, `manual: true` over any fabricated node; no new
command, skill, hook, agent or sentinel; commit 1 unsplit; the ordered
shrink list is the only permitted LOC relief.

### Re-plan round — 2026-09-13 (platform retag `cli-tool`; F-018 leg A; six inputs)

Trigger: the human retagged F-020 `platforms: ["cli-tool"]` after plan
approval (feature Notes, 2026-09-13) — `af` is honestly a developer CLI
tool, and F-018's R4 checkpoint leg A needs a real `/af:plan` run against
an unseeded platform with no other plan run left at 20/20 features. The
planning skill's JIT rule ran as written: `docs/domain/` listed (six seeds,
no near-match to `cli-tool`), slug confirmed by the human, one bounded
research subagent whose only write was `docs/domain/cli-tool.md` (clig.dev
and POSIX XBD 12 fetched; GNU standards and sysexits recorded as model
knowledge after rate-limiting), on-template under F-018's directory-wide
shape test. Critic and advocate spawned fresh, in parallel, with the five
pinned inputs PLUS the doc, scoped to the doc's concerns only. **Critic**
(verdict: shippable-once-fixed — C25–C28 major, C29–C36 minor, C37 the
doc-as-first-reader list). **Advocate** (verdict: qualified yes — A21–A34,
with a protect set adopted below). One round by the F-016/F-018 re-plan
precedent: no round 2; fixes are planner judgment, self-attested, applied to
the sections above. The two reviewers converged on the doc's misleading
rules (C37 = A32/A33), which were applied to the doc before commit.

| # | Finding (severity) | Disposition |
|---|---|---|
| C25 | Invalid af.json collapses to formal silently: dashboard switches render, graduation refuses with a false reason, only the wall is red (major) | **Accepted.** `read_phase` distinguishes absent from `INVALID`; a `phase` finding in every phase, header suffix, precondition-1 message; ONE predicate `phase_valid` shared with `gate._wip_limit` (A25's "no second validator" honoured). Replaces the `None`-for-everything collapse. +~10 LOC. |
| C26 | RuntimeError refusals reach the user as `af: internal error` (or a traceback); no new init flag is tested through `bin/af` (major) | **Accepted.** `cmd_init` catches `RuntimeError` → `error:` + exit 1; five subprocess assertions through the vendored binary. Judged fix: the `--help` golden is DECLINED (argparse wraps at terminal width — a flaky pin) and replaced by a presence assertion. |
| C27 | `setup_cmd` missing from the pinned `run_init` signature; usage errors untested (major) | **Accepted.** Signature fixed; `--test` without `--discovery` and `--discovery --graduate` → exit 2 tests (= A22's suggestion). |
| C28 | `--graduate` before the first commit prints `skip:` and exits 0 — green exit on failure (major) | **Accepted.** Precondition 0, RuntimeError, R5 case. Replaces the `_baseline`-style skip. |
| C29 | Multi-line or empty `--test` writes a body the marker reader cannot round-trip / GitHub rejects (minor) | **Accepted.** `parser.error` at the writer; R1 cases. |
| C30 | Informational test-command run unpinned: silent 300 s, inherited stdin, uncaught timeout, `/bin/sh` vs CI's `bash -e` semantics (minor) | **Accepted, one judgment.** All five points pinned; the note goes to init's EXISTING stream, not stderr (A26: one stream convention; capsys tests). `["bash","-e","-o","pipefail","-c",cmd]` keeps the human's shell line intact (A28). |
| C31 | `unknown (gh unavailable)` hides four states; an expired auth reads as permanent silence (minor) | **Accepted.** Three renders, one returncode switch; fixture cases. |
| C32 | `skip:` on a set command hides that `--test` was ignored (minor) | **Accepted.** Pinned text names the current command and the hand-edit path. |
| C33 | Router re-implements the marker grammar in prose (minor) | **Accepted.** `Test` dashboard line; router reads it. Replaces the prose grammar (the constant stays the one anchor). |
| C34 | Interrupted graduation after the key drop has no named recovery (minor) | **Accepted.** One `note:` before step 2 + one docs sentence; no reorder (self_verify needs the formal phase), no rollback code (A29). |
| C35 | Discovery refusal misses a copied formal CLAUDE.md / existing `.githooks/` (minor) | **Accepted.** Two more probes, same message; R1 case. |
| C36 | "no cycle / stdlib only" is prose (minor) | **Accepted.** Import-set assertion in `tests/test_discovery.py`. |
| C37 / A32 / A33 | Doc rules that would mislead an `af` implementer: user/env config tier, TTY confirmation on `--graduate`, `shell=True` ban applied to the human's own CI line, XDG-written files, dual exit-code tables, hyperfine asserted in CI; missing the agent-context consumer | **Accepted — applied to `docs/domain/cli-tool.md` before commit** (qualifiers, not deletions: the rules stay true for CLIs with user-level state). Plus the constitution line in the cli.py section. The human reviews the doc in this PR. |
| A21 | Retag adds no scope, enforcement, component, or LOC; dual motive disclosed | Noted on the record. F-018's checkpoint evidence lives in F-018's file. |
| A22 | Exit codes already honoured; sysexits table = accretion | **Accepted.** Test-only usage-error case (with C27); af stays 0/1/2. |
| A23 | `note: test command exited N` + exit 0 is not green-exit-on-failure; protect it | **Accepted into the protect set.** No language-specific exemptions in init. |
| A24 | TTY gating, `--yes`, `--dry-run`, confirmations = accretion | **Accepted into the protect set.** |
| A25 | Config precedence honoured fail-closed; no env/flag override, no XDG, no second validator | **Accepted into the protect set**; C25's fix reuses the one predicate. |
| A26 | Per-feature stdout/stderr split = accretion; no `--json` for status | **Accepted.** Shaped C30's disposition. |
| A27 | No timing/hyperfine nodes; the one `note:` before the run is fine | **Accepted.** Note line in C30; timing nodes refused. |
| A28 | Shell execution of the test command is by contract | **Accepted.** One clause in the cli.py section; C30's argv form keeps the shell. Scope (re-review 2026-09-13): the `--test` CI command only — harvested `test:` nodes follow `check_tests`'s argv rule. |
| A29 | Zero-LOC reorder of the phase drop (optional) | **Declined** in favour of C34's note: `self_verify` depends on the formal phase (critic's reasoning verified against the graduate steps). |
| A30 | Black-box testing already exceeds the doc's bar | Noted; C26 adds the binary-level refusal cases the plan lacked. |
| A31 | Secrets, XDG files, flag deprecation: nothing to reopen | Noted. |
| A34 | ≤2-LOC envelope for doc-driven changes | **Deviation, named.** ≈35 LOC accepted (Budget delta): C25/C28/C30 are correctness, not polish; shrink order unchanged. |

**Protect set extension (advocate, adopted verbatim in substance; additive
to rounds 1+2):** af's exit codes stay 0/1 (+argparse 2) on every F-020
path — no sysexits, no redesign; `note: test command exited N` stays
informational, never the verdict, no language-specific exemptions; no
prompts, confirmations, `--yes`/`--force`/`--dry-run`, or isatty machinery
on any init path — refuse-before-write plus the human's commit is the
safety; one phase truth in af.json, fail-closed to strict, no env-var or
flag override, no user-level/XDG config, no second af.json validator;
F-020's output lines keep init's and status's existing stream convention,
no `--json` for status; no timing, hyperfine, throughput, or
dependency-ceiling test nodes, no CI performance assertion; the discovery
CI test command (`--test`, run by GitHub's `run:` and by init's one
informational run) is a shell line by contract, never argv-split — feature
`test:` nodes are argv (F-002, 2026-09-13) and the harvest respects that; no
transactional or rollback write machinery — sequencing and git are the
recovery path; the domain doc adds no requirement, test node, owns entry,
or commit, and F-018's checkpoint evidence lives in F-018's file; the
ordered shrink list is the only permitted LOC relief.

verdict: approved for build (rounds 1+2: critic shippable-once-fixed ×2, advocate qualified yes ×2, every fix applied; re-plan round 2026-09-13: critic shippable-once-fixed with every accepted fix applied, advocate qualified yes, protect set extended)
