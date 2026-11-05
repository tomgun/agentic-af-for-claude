# Plan: F-005 — Init & adoption, evolution R10–R13 (the status bar: `af statusline`, `af init --statusline`)

Feature: `product/features/F-005-init-adoption.md` (R1–R13; effective lenses: code-quality,
security, simplicity, testing — project defaults — plus ux-usability, added at the 2026-10-21
spec interview, every doc's specifics filled; `platforms:` unset, so no domain doc loads).
R1–R5 shipped 2026-08-23 under `product/plans/F-005-plan-v1-shipped-2026-08-23.md`; R6–R9
re-verified shipped 2026-10-17 under `product/plans/F-005-plan-v2-shipped-2026-10-17.md`
(renamed aside by this plan's commit, the F-023 precedent); this plan changes R1–R9 nowhere.
Founding context: the human's DX (7) idea line (BACKLOG, 2026-09-13: the bar format, the
file-reads-only rule, the shared in-progress helper), the 2026-10-21 sandbox constraint (the
bar must work inside sbx or docker, so the wiring travels with the repo), the four interview
answers of 2026-10-21 recorded in F-005's spec commit 24692c9 (the bar is a subcommand of the
vendored checker; `--statusline` is opt-in with a hint; rate limits show used percent;
ux-usability joins the panel) and the platform facts read from the Claude Code docs the same
day (F-005 Notes 2026-10-21: statusLine is a settings key a plugin cannot ship; the project
key outranks `~/.claude/settings.json`; the payload's fields; output only on exit 0 with
non-empty stdout; stderr hidden; the trust gate; a 300 ms debounce with the in-flight run
cancelled by the next trigger). Plan-time measurements (2026-10-22, at 24692c9): custom LOC
3807 of 3810 (`af_lib.checks.total_loc`); `init._plugin_ref` already does the entry-level
merge R12 names (one `_read_json_object` read, `skip:` on unparseable or non-object, sibling
entries preserved, one `json.dumps(indent=2)` write) and runs once on every init path that
reaches `_run_formal` or `_run_discovery` — formal, `--upgrade`, `--discovery`, `--graduate`
(line 936 → `_run_formal`) and the finish (line 959 → `_run_formal`); `status.brief` counts
in-progress features inline over `s.features` and derives nothing itself; `status._position`
decides `awaiting-human` by `f.blocked is not None` (line 267); `status._proto_plans` and
`status._section_lines` are the one proto-plan grammar and the one `## Open` reader, private,
referenced nowhere outside status.py, and `_discovery_derive` builds its `Open for you`
ledger from them; importing `af_lib.status` executes no I/O (19 ms, module constants only);
`status._line` (51 call sites) is the control-character stripper every human-facing fragment
passes through and is already imported privately by `af_lib/cli.py` (line 236) and
`af_lib/hook.py` (lines 30, 71, 77) — the cross-module private import is existing practice,
not a new coupling class; `init.read_phase` returns the phase, `None` for formal and `INVALID`
for garbage without raising; `spec.load_features` turns an unreadable or unparseable file
into a `ParseError`, never an exception; `cli.main` wraps every subcommand in the fail-closed
`af: internal error` handler (exit 1 — for a statusLine command a blank bar);
`cli.subcommands()` is the registry `dead_refs` judges `af <word>` tokens against, and
`checks.DEAD_REFS_EXEMPT = ("product/", "tests/")`, so this plan file's `af statusline`
mentions are never swept (`./bin/af check --fast --changed` ran green on the draft at
24692c9 + this file); `json.loads` accepts `NaN` and `Infinity`; owners for co-change:
`af_lib/cli.py` and `af_lib/checks.py` F-002, `af_lib/status.py` F-004 (F-006 co-owns via
`brief`), `af_lib/spec.py` F-001; `.claude/settings.json` is tracked in this repo and carries
the directory-source marketplace plus the enabled plugin, no `statusLine`; this repo has no
`product/baseline.json` and 25 feature files, so a self-hosting `af init` skips the baseline
(`_pre_adoption` is false), CLAUDE.md (marker), ci.yml, vendoring and docs (target == source).
Round-2 measurements (2026-10-22): `spec.parse_frontmatter` accepts an id of `F-9\x1b[2J`
and `load_features` keeps it (only `validate` flags it, `status._ok_id` is False on it), so
an id filter is live code and belongs in the shared helper; `status._position` tests
`blocked` BEFORE status, so a shipped feature with `blocked:` set is `awaiting-human` and
the dashboard's `blocked (N):` row counts it — the bar's any-status count and the dashboard's
row are the same group; `load_features` iterates `sorted(base.glob(...))`, so feature order
is filename order, never creation order; `init._plugin_ref` has two production call sites
(init.py 890, 999) and six test call sites (`tests/test_plugin.py` 76–112, F-007 R5's node
among them; `tests/test_init.py` 205), so the name stays; `git branch --show-current` needs
git ≥ 2.22 (2019) while `git symbolic-ref --short -q HEAD` has been available for over a
decade and fails exactly on a detached HEAD (the sandbox runs 2.53; long-lived container
images may not).

## Goal

A Claude Code session in an af repo shows one status line — model, repo and branch with a
dirty mark, context used, rate-limit windows used, and what af is doing — rendered by the
vendored checker from the payload Claude Code pipes to it, so the same committed settings key
works on the host, in a sandbox and in a container. `af statusline` (R10) reads the payload on
stdin and prints the bar, omitting any segment whose data is missing or broken, always exit 0
with a non-empty line, no ANSI, git the only subprocess. The af segment (R11) is file reads
only — phase, feature frontmatter, proto-plans — and its in-progress, blocked and discovery
counting is shared with the SessionStart brief and the dashboard through the helpers that
own those definitions. `af init --statusline` (R12) wires the key into the project's
`.claude/settings.json` through the existing settings merge, never overwrites an existing
statusLine, and plain `af init` prints one hint when none is wired. The activation checkpoint
(R13) is the human seeing the bar in a sandbox session and on the host from the same committed
key. Truth ownership: `af_lib/bar.py` owns the bar's grammar and its segments;
`af_lib/status.py` owns the shared counting (`progress`, `blocked`, `discovery_state`) —
brief, the dashboard and the bar read them, none restates them; `af_lib/init.py` owns the
settings entry, the skip variants, the hint and the note; `docs/adoption.md` owns the
adopter-facing contract; the checkpoint and the human merge own "the bar is actually shown".

## Scope

Covered: R10, R11, R12, R13 (manual; checkpoint). R1–R9 unchanged in substance — the
verifier re-verifies the whole feature at `/af:done` (the evolve shape: F-005 stays
`shipped`, the acceptance review is rewritten at the head, no flip). `owns` gains
`af_lib/bar.py` (code) and `tests/test_bar.py` (tests) in the commit that creates them
(F-005 Notes 2026-10-21: the refs check refuses a glob that matches nothing on a shipped
feature); `af_lib/cli.py`, `af_lib/status.py` stay F-002's and F-004's — co-change by
coverage with `Sync-Waived:` trailers where the gate names them, never ownership transfer.

NOT in scope, and where each lives instead:
- A colour or warning near the context-window end — OUT by R10 (no ANSI; the bar renders the
  same in every terminal and inside sbx; F-005 Notes 2026-10-21).
- Token counts, cost, or a `resets_at` countdown — the payload carries used percent only;
  the idea line's "no raw token counts exist" stands; a later evolution if the payload grows.
- The subagent status line (`subagentStatusLine`, the one key a plugin's settings may carry)
  — not asked; a separate idea if wanted.
- `af init --upgrade --statusline` — refused by argparse (D4): `--upgrade` never touches the
  key (R12); the flag is honoured on every other init path.
- Self-verify probing the statusLine key — opt-in wiring is never a partial-install failure;
  activation is R13's.
- Deleting the human's personal `~/.claude/settings.json` statusLine — the project key
  outranks it (documented); the human's own file is theirs.
- F-005's own deferred debts from the 2026-10-17 acceptance review and the 2026-10-11 lens
  lines (`adopter_antipatterns` fail-closed, `reset_specifics` on an empty value, the
  three-home `af:framework` literal, the `SRC_DOCS` name, the seeded loop's repeated write
  tail, `managed_body`'s unnamed doc) — deferred, explicitly, to a later F-005 hardening
  evolution; folding them into a bar PR on a 3-line budget margin would be scope creep (A6).
- The BACKLOG idea lines leave Ideas at the next `/af:groom`, never in this PR.
- A CLAUDE.md or ADR change — none needed; the budget line changes only by the governed raise.

## Design

### D1 — `af_lib/bar.py`: the bar, one module (R10, R11)

One new module, ~75 countable lines, whose one-line job is "render the Claude Code status
line from the stdin payload and the repo's files". Interface, written first — the pure core
and the imperative shell are separate functions, so every decision runs on literals:

```
line(stdin: BinaryIO | None) -> str                       # the only entry the CLI calls; never raises
segments(payload: dict, repo: str, af: str | None) -> list[str]   # pure: the ordered segments, Nones dropped
format_repo(top: str | None, branch: str | None, dirty: bool, directory: str) -> str   # pure
repo_segment(directory: str) -> tuple[str, str | None]  # shell: 3 git calls → (format_repo(...), top); unguarded
af_segment(root: str | Path) -> str | None               # file reads; None outside an af repo; unguarded
_git(directory: str, *args) -> str | None                # the ONE subprocess user
```

Guard homes (r2C3, r2A1, r2-code-quality-2): `line` calls `repo_segment` and `af_segment`
each inside its OWN `try` — a raising `af_segment` yields `None` (the af segment omitted, the
model, repo, ctx and rate segments intact), a raising `repo_segment` yields
`(basename(directory), None)`; `segments` guards model, ctx and rate each on its own; the
outer catch-all in `line` is the belt under all of them. `af_segment` and `repo_segment`
themselves carry no guard, so the sharing pins of D2 call `bar.af_segment(root)` directly
and see it raise.

Mechanics, pinned:

- **Stdin, inside the guard.** `line` reads `stdin.read()` as bytes and decodes with
  `errors="replace"`; `stdin is None` or `stdin.isatty()` → no read, payload `{}` (a human
  typing `./bin/af statusline` at a terminal sees the repo and af segments at once, never a
  hang — ux-usability-1; `echo '{}' | ./bin/af statusline` is the documented preview).
  `json.loads` → anything that is not a JSON object (empty, non-JSON, `[]`, `null`, `123`)
  becomes `{}`.
- **The accessor.** Every payload field goes through one accessor returning `None` for a
  missing, null or wrong-typed value: a string field must be a non-empty `str`; a percentage
  must be `int` or `float`, not `bool`, and finite (`math.isfinite` — `NaN` and `Infinity`
  parse as floats and would raise in `round`, C6).
- **Directory.** `workspace.current_dir` when a non-empty string, else `os.getcwd()` (both
  inside the guard: a deleted cwd raises `FileNotFoundError`, cq-4). Every git call runs in
  that directory. Claude Code runs the command in the project directory — the one assumption
  R13 proves.
- **`_git`:** `subprocess.run(["git", "--no-optional-locks", *args], cwd=directory,
  capture_output=True, text=True, timeout=5)`; non-zero exit, `OSError` (git missing) or
  `TimeoutExpired` → `None`. `--no-optional-locks` because the bar fires after every
  assistant message, exactly while the agent runs `git add`/`git commit`: a plain `git
  status` refreshes the index under `.git/index.lock` and would collide (C7, security-4).
  The R11 node's argv recorder asserts every call is `["git", "--no-optional-locks", ...]`
  with the subcommand in `{rev-parse, symbolic-ref, status}`.
- **Segment 1, model:** `model.display_name`, through `status._line` (one line, control
  characters stripped).
- **Segment 2, repo:** `repo_segment(d)` runs `top = _git(d, "rev-parse",
  "--show-toplevel")`; `branch = _git(d, "symbolic-ref", "--short", "-q", "HEAD") or
  _git(d, "rev-parse", "--short", "HEAD")` (`symbolic-ref` fails exactly on a detached HEAD
  → the short sha; `branch --show-current` would need git ≥ 2.22 and on an older container
  git would put a sha in the slot of a repo that IS on a branch, r2C9); `dirty =
  bool(_git(d, "status", "--porcelain"))`; then `format_repo(top, branch, dirty, d)` (pure):
  `top` present → `f"{basename(top)}:{branch or ''}{'*' if dirty else ''}"` (a `None`
  branch degrades to `<repo>:`, never a crash); `top` None → `basename(directory)` — outside
  git, or git missing, or a container "dubious ownership" refusal (C15). The basename passes
  through `status._line` — a folder named with `\x1b[2J` or a newline cannot move the cursor
  (security-3, A4); git refuses control characters in ref names, so the branch carries none.
- **Segment 3, ctx:** `ctx: NN%` from `context_window.used_percentage`, Python `round()`
  (banker's: 8.5 → `8%`, 8.6 → `9%`, 0.4 → `0%`, 100 → `100%` — pinned as literals,
  testing-6); null → omitted.
- **Segment 4, rate:** `5h:NN% 7d:NN% used` from `rate_limits.five_hour.used_percentage` and
  `rate_limits.seven_day.used_percentage`, only the windows present and well-typed, joined by
  one space, one trailing ` used`; neither → omitted.
- **Segment 5, af:** R11 (below), omitted outside an af repo.
- **Per-segment guard (C6):** `segments` computes each segment under its own guard — a
  `None` or an exception drops that segment only; a NaN percentage or a broken proto-plan
  never takes the model segment with it. `line` keeps an outer catch-all; its fallback is
  `status._line(basename(directory)) or "af"` (security-3: through `_line`; cq-7: `/` has an
  empty basename). The "every segment None" branch of the draft is deleted — segment 2 always
  yields text, so the fallback belongs to the catch-all alone (simplicity-4).
- **Output:** the non-None segments joined by `" | "`; `cmd_statusline` writes
  `line.encode("utf-8", "replace") + b"\n"` to `sys.stdout.buffer` (C9: a non-UTF-8 stdout
  encoding cannot raise on `·`).
- **No ANSI:** nothing in the module emits an escape; `status._line` strips `\x1b` from
  every payload-, git- or repo-derived fragment.
- **Information disclosure (security-5):** the output goes to the human's terminal only —
  Claude Code renders it, the agent's context never sees it, nothing is written to disk;
  sensitivity is low (a model name, a folder and branch name, percentages, feature ids);
  readers are the session's owner and whoever sees their screen. The five fields above are
  the only payload fields read; `session_id`, `transcript_path` and the rest are never read
  or printed. One more destination this plan creates (r2-security-2): D4's `skip:
  statusLine (exists, not af's: <v> …)` line quotes up to 60 characters of a committed
  settings value to init's stdout — the human's terminal, the agent's context when an agent
  runs `af init` (D8 step 1 does), CI and hook logs; sensitivity: a value already committed
  and readable by anyone who can read the file; decision: shown as quoted data, cut to 60
  characters, control characters stripped — accepted because it is no more reachable than
  the file itself.

**R11, the af segment:** an af repo is `product/af.json` a file OR `product/features` a
directory (amendment (a): a formal adopter has no af.json until `--mode`). Root = the git
top-level when `repo_segment` found one, else the directory (a `current_dir` under
`<repo>/sub/dir` still reads the top-level's `product/`, testing-5). Phase by
`init.read_phase(root)`; `INVALID` and `None` route formal, as every other reader.
Formal: `spec.load_features(root)[0]` (parse errors dropped, never shown — the bar is not
the checker) → `status.progress(features)` → `(ids, blocked)` — the ids already filtered
by `_ok_id` and sorted inside the helper (r2C4: `load_features` keeps a planted
`F-9\x1b[2J` id, so the filter is live and lives in the one helper, where brief and the bar
count the same set); render `af: F-002, F-010 in-progress`; more than three ids → the first three then ` +N`
(`af: F-001, F-002, F-003 +2 in-progress` — the blocked count and the word stay inside the
width Claude Code truncates at, ux-usability-6); `af: idle` when no id; ` · blocked N`
appended only when N > 0. Discovery: `status.discovery_state(root)` → `(plans, open)` →
`af: DISCOVERY · proto-plans {len(plans)} · open {len(open)}`. Never `status.derive`,
`checks.run_checks`, `gh` or pytest: the R11 node monkeypatches each to raise.

### D2 — the shared helpers (`af_lib/status.py`, F-004 co-change; R11)

Three public functions, ≤5 lines each, replacing inline definitions — one home per count:

- `blocked(f) -> bool`: `f.blocked is not None`. `_position` line 267 calls it (its inline
  test replaced), `progress` calls it. One predicate, so the dashboard's `awaiting-human`
  rows and the bar's `· blocked N` cannot drift (C4, code-quality-2).
- `progress(features) -> tuple[list[str], int]`: the sorted ids with `status ==
  "in-progress"` that pass `_ok_id` (a malformed id is a schema finding for `af check`, not a
  thing to print), and `sum(blocked(f) for f in features)`. `brief` replaces its inline
  `n['in-progress']` with `len(progress(s.features)[0])` (the shipped count stays inline —
  the bar does not show it). Line 1 of the brief renders byte-identical before and after.
- `discovery_state(root) -> tuple[list, list]`: `(_proto_plans(root), [(slug, q) for each
  "## Open" line of each plan])`. `_discovery_derive` is refactored to take `plans` and its
  `Open for you` ledger from it (the `Untested` half keeps its own `_section_lines` read);
  `brief`'s `open N` is `len(s.ledger['Open for you'])` as today, so the number the bar
  prints and the number the brief prints come from the same call (C3, A1, code-quality-1,
  simplicity-1 — the draft's "not refactored" sentence is replaced; the refactor is three
  lines of an existing function, no new reader).

The sharing is pinned from every caller, at the module level because `line` never raises
(r2A1): `progress` patched to raise → `brief` raises and `bar.af_segment(root)` raises;
`blocked` patched to raise → `render`'s blocked rows raise and `bar.af_segment` raises;
`discovery_state` patched to raise → `derive` raises and `bar.af_segment` raises; and
through `line` each of the three leaves the model and repo segments intact. The blocked
count's second caller is the dashboard's `_position`/`render`, not `brief` (r2C6, r2A5):
measured, a shipped feature with `blocked:` set is `awaiting-human` (the blocked test
precedes the status test), so the dashboard's `blocked (N):` row and the bar's `· blocked
N` count the same group (r2C5).

Cheaper design refused: duplicating the counts in bar.py and leaving status.py untouched
(no co-change trailer) — refused by R11's own sentence and by one-source-of-truth: the day
the brief's definition changes, the bar would lie.

**Privates the bar imports (C14, code-quality-6, A5):** `status._line` and `status._ok_id`,
exactly as `af_lib/cli.py` and `af_lib/hook.py` already import `_line` (the measurement
above). Named tradeoff: a rename to public names would touch 51 call sites in F-004's module
for zero new lines and zero new behaviour; the coupling self-report lists both names, and a
later F-004 rename carries bar.py as a call site like cli.py and hook.py. No wrapper
functions (A5: they would spend LOC to say nothing).

### D3 — the subcommand (`af_lib/cli.py`, F-002 co-change; R10)

`sub.add_parser("statusline", help="print the Claude Code status bar from the statusLine
JSON payload on stdin; at a terminal, or with echo '{}' | ./bin/af statusline, a preview
with the repo and af segments (docs/adoption.md)")`, no arguments; `cmd_statusline(args)`:
`sys.stdout.buffer.write(bar.line(sys.stdin.buffer).encode("utf-8", "replace") + b"\n");
return 0`. The read, the decode, the cwd lookup and every segment sit inside `bar.line`'s
guard (cq-4, C9); the R10 node spawns the real CLI once (`cli.main(["statusline"])` with
`sys.stdin` patched to a `BytesIO` holding invalid UTF-8) and runs `./bin/af statusline <
/dev/null` once as a subprocess, asserting exit 0 and one non-empty line each. The help
text names no literal command string (code-quality-5): the preview line is the one place the
subcommand names itself. `dead_refs` registers `af statusline` from the built parser, so the
adoption doc's mention is green from the same commit.

### D4 — `af init --statusline` (`af_lib/init.py`, `af_lib/cli.py`; R12)

- **Flag:** `ini.add_argument("--statusline", action="store_true", help="also wire the af
  status bar into the project's .claude/settings.json — a committed, project-wide key that
  outranks personal ~/.claude statusLines; never overwrites an existing statusLine; not
  with --upgrade")` — a plain flag beside `--mode`; `cmd_init` refuses the pairing with
  `args.parser.error("--statusline: not with --upgrade (--upgrade never touches the
  statusLine key — run af init --statusline on its own)")` (exit 2, the `--test/--setup
  require --discovery` precedent; C2, A2, testing-2) and passes `statusline=args.statusline`
  into `run_init`, which threads it into `_run_formal` and `_run_discovery`; `_run_graduate`
  and `_run_finish` gain the parameter and pass it through to `_run_formal` — ONE semantics:
  the flag acts wherever the settings step runs, and the settings step runs once per init
  (C1, C12). Default off: the no-flag path is byte-identical to today except for the hint.
- **The merge, pure core + shell** (code-quality-3): `_plugin_ref` keeps its name — it has
  six test call sites, F-007 R5's pinned node among them, and a rename would break a test
  no commit edits (r2-code-quality-1, r2A7); its docstring now states the widened job (the
  project's settings file: the plugin entries and the statusLine) — and becomes read →
  `merge_settings(data, statusline)` → write. `merge_settings(data: dict, statusline: bool)
  -> tuple[dict | None, list[str]]` is pure: it returns the new data (`None` when nothing
  changes) and the report lines, in this order:
  1. The two plugin entries exactly as today (`did:`/`skip:` lines and the explicit-disable
     note unchanged; `enabledPlugins` or `extraKnownMarketplaces` not a dict → the existing
     `skip: .claude/settings.json (plugin keys are not objects — fix by hand)` for the plugin
     half only — the statusLine entry below is decided independently of the plugin keys'
     shape, so R12's "wires … through the merge" and "prints one hint … when no statusLine
     is wired" hold on that file too (r2C7; no amendment needed).
  2. The statusLine entry, `STATUSLINE_ENTRY = {"type": "command", "command": "./bin/af
     statusline"}` a module constant: `"statusLine" in data` (any value — a string, null, an
     object with another command):
     - value == `STATUSLINE_ENTRY` and flag → `skip: statusLine (exists)`;
     - any other value and flag → `skip: statusLine (exists, not af's: <v> — edit
       .claude/settings.json by hand)` where `<v>` is the value's `command` string when it
       is a command object, else `json.dumps(value)`, through `status._line` and cut to 60
       characters — the one place af inspects the key tells a planted `curl … | sh` apart
       from its own bar (security-2, ux-usability-3);
     - absent and flag → the entry added, `did: statusLine (.claude/settings.json)` then
       `note: restart the Claude Code session — the bar stays blank until the folder is
       trusted (docs/adoption.md)` (ux-usability-2; printed only on `did:`);
     - absent and no flag → `hint: af init --statusline wires the bar into
       .claude/settings.json`; present and no flag → nothing.
  3. `_plugin_ref` reads via `_read_json_object` (`False` → return, the existing unparseable
     / non-object line is the report, nothing written — one read, one line), calls
     `merge_settings`, prints the lines, and writes once (`json.dumps(indent=2)`) when the
     data changed.
- **`--upgrade` never touches it:** the pairing is refused (above); `af init --upgrade`
  without the flag runs the settings step like every other step and prints the hint when no
  statusLine is wired — the hint stays on `--upgrade` because an existing adopter running
  `--upgrade` is the person who would find the bar (A3, protect set 5; the nag is accepted:
  it prints on every plain run until the key is wired, and is stated as such in the doc,
  ux-usability-4); a `.new` for settings is never staged. The R12 node asserts: after
  `--upgrade` the settings bytes are unchanged, no `.claude/settings.json.new` exists, the
  hint printed exactly once; `--upgrade --statusline` → the argparse error text and bytes
  unchanged.
- **Exact strings, pinned by the R12 node by literal:** `did: statusLine
  (.claude/settings.json)` · `note: restart the Claude Code session — the bar stays blank
  until the folder is trusted (docs/adoption.md)` · `skip: statusLine (exists)` · `skip:
  statusLine (exists, not af's: <v> — edit .claude/settings.json by hand)` · `hint: af init
  --statusline wires the bar into .claude/settings.json`.
- **The adopter's command is project-relative** (`./bin/af statusline`), so it runs wherever
  Claude Code runs — host, sbx, docker — with the repo's own vendored checker; the plugin's
  install path never appears in settings (the human's 2026-10-21 constraint, the same
  reasoning as R3). A vendored checker that predates this evolution (an adopter who wired
  the key by hand before `--upgrade`) exits 2 on `statusline` (argparse) → a blank bar, no
  crash; `af init --upgrade` stages the newer checker. Documented, not tested.
- **Who runs this code (security-1):** once the key is committed, every contributor who
  trusts the folder runs the repo's own `bin/af` and `af_lib/*.py` after every assistant
  message, plugin installed or not, hooks enabled or not; a PR that edits bar.py or the key
  runs code in each reviewer's next session on that branch. The control is Claude Code's
  workspace-trust dialog; the accepted threat, with its reason: repo code runs with the
  user's privileges once the folder is trusted — the same exposure as the committed git
  hooks and the SessionStart hook, which already run this repo's checker; the key's value
  stays visible in every PR diff.

### D5 — `docs/adoption.md` (R12's doc half)

- Step 5's row gains one sentence: with `--statusline`, the same merge adds `statusLine =
  {"type": "command", "command": "./bin/af statusline"}` (`did:` + `note:`, or the two
  `skip:` variants); without it, `hint: af init --statusline …` when none is wired.
- A new section `## The status bar (`af init --statusline`)` after "Self-verified
  activation": the bar's format with one example line in a fenced block — the first fenced
  block under that heading is what the R12 node extracts (C13) —
  `Fable 5.1 | agentic-af-for-claude:main* | ctx: 8% | 5h:18% 7d:63% used | af: F-020
  in-progress · blocked 1`; the segment order and the omission rule (missing or malformed
  data → the segment is gone, never `unknown`); `ctx` is context USED, like the rate windows
  (ux-usability-5); a detached HEAD shows the short sha in the branch slot; the af segment's
  shapes (`af: idle`, ids with ` +N` past three and the blocked count, the discovery shape);
  the flag, the five lines and that the hint repeats on every plain init until the key is
  wired; the preview (`echo '{}' | ./bin/af statusline`, or at a terminal); the trust gate
  (the line stays blank until the folder passes the trust dialog); precedence (the project
  key outranks the user's own `~/.claude/settings.json` statusLine — a teammate with a
  personal bar sees this one in this repo, and the committed key is a project-wide choice);
  the sandbox sentence (the project-relative command runs wherever Claude Code runs,
  sandbox or container included — the plugin path never appears; in a container whose
  bind mount belongs to another uid git refuses the repo as "dubious ownership" and the bar
  shows the bare folder name until `git config --global --add safe.directory <path>`, C15);
  the rc-2 note of D4; "never overwritten: an existing statusLine of any value stays — edit
  `.claude/settings.json` by hand to switch, delete the key to turn the bar off"; and what
  runs: the repo's own vendored checker, on every assistant message, under the trust dialog.
- The example line is not a hand-maintained mirror: the R12 node renders
  `bar.segments(PAYLOAD, "agentic-af-for-claude:main*", "af: F-020 in-progress · blocked
  1")` — pure, no repo — and asserts the extracted doc line equals `" | ".join(...)`.
  `PAYLOAD` (the documented payload: `Fable 5.1`, ctx 8.4, 5h 18, 7d 63) lives once, in
  `tests/test_bar.py`, imported by `tests/test_init.py`; the doc shows the rendered line,
  not the payload — stated honestly (C13, code-quality-5).
- `docs/status.md`'s brief section gains one clause: "in-progress, blocked and the discovery
  counts are `status.progress`, `status.blocked` and `status.discovery_state`, the helpers
  the status bar shares (F-005 R11)" — F-004's doc, in the same commit as the helpers.

### D6 — the budget: 3807 of 3810 today; raise 3810 → 3960, provisional

Estimate (countable lines, `count_loc` — docstrings count): `af_lib/bar.py` ≈75 (the
accessor, `_git`, `format_repo`, `repo_segment`, `af_segment` with two phases and the `+N`
cap, `segments` with per-segment guards, `line`), `af_lib/cli.py` +14 (parser, help,
`cmd_statusline`, the init flag and its refusal), `af_lib/init.py` +24 (`merge_settings`,
the slimmer `_plugin_ref`, two constants, the threaded parameter), `af_lib/status.py` +12
(three helpers, the `_discovery_derive` and `_position` edits) → ≈ +125 → ≈3932. F-006's
Commit 5 undercounted by 40 % (hook.py 63 against 48) and the draft's 60-line bar grew to 75
under review, so the provisional carries the cited undercount rate on the bar module and a
flat margin on the rest: `MAX_LOC = 3960` (room 153 against the 125 estimate; C8). The idea
line's "~40 LOC" is superseded by this estimate (simplicity-5). `af_lib/checks.py`,
CLAUDE.md's Budgets line, `docs/checks.md`'s custom LOC row, one LOG line in the plan commit
(the `budget_raise` gate needs the LOG line in the same range; `tests/test_checks.py`
derives from the constant — no test edit). If a build commit measures above the cap: stop,
record a `[Discovered]` line and ask the human for a second governed line — never trim
docstrings or drop a segment to fit (C8, A7). Tightening promise, the F-002/F-010/F-023
route: at `/af:done` the limit drops to the measured build total rounded up to the next
multiple of 10, with its own LOG line. Deletion list (ANTIPATTERNS 12): the tracking anchor
stays BACKLOG's "Tracked deletion candidates" line under `## Follow-ups` (F-004 R6's
`--verbose` per-record block, +8, → `/af:spec F-004`; `hooks/pretool_guard.sh` category (e)
→ an F-006 fix follow-up); this PR deletes none of them — both belong to other owners, and a
cross-owner deletion inside a feature PR is what one-feature-one-PR forbids. What this plan
replaces rather than adds: `brief`'s inline in-progress count, `_position`'s inline blocked
test and `_discovery_derive`'s inline Open ledger (D2); the draft's unreachable fallback
branch (deleted); and the idea line's own design — a ~40-line script in the plugin's `hooks/`
dir — replaced by the subcommand (D7). Budgeted adds with nothing replaced, stated as such
(ANTIPATTERNS 9, r2A6): the `note:` line, the second `skip:` variant, the argparse refusal,
the ` +N` cap, the TTY check, the finite check, `--no-optional-locks`, the per-segment
guards — each answers a named failure (a silent blank bar, a hidden foreign command, a hang
at a terminal, an index-lock collision, a NaN taking the line down), none compensates for
agent behaviour, and all live inside the governed raise. The human approves the number at
the PR.

### D7 — design it twice, and what is refused

1. **Where the bar lives.** (A) The idea line: a standalone script in the plugin's `hooks/`
   dir, settings command naming the plugin root. Refused by the human's constraint — the
   plugin path differs per machine and inside sbx, and `CLAUDE_PLUGIN_ROOT` is a hook-only
   variable, so the command breaks exactly where it must work. (B) A standalone script
   vendored into the adopter beside `.githooks/` — works in sbx, but a second vendoring
   protocol (copy, identical, differ, `.new`) for one file, and the shared helpers reachable
   only by `import` gymnastics from a script outside `af_lib`. (C, chosen) `af statusline` in
   the vendored checker: travels with R3's vendoring, upgrades with `--upgrade`, shares the
   status helpers in-process, and the settings command is five tokens.
2. **Module boundary.** (A) The bar inside `af_lib/status.py` beside `brief` — refused:
   status.py is 711 lines with its own derive/render contract, and the bar's input (a JSON
   payload from Claude Code) is a vendor shape status.py never sees. (B, chosen)
   `af_lib/bar.py`, the one module that knows the statusLine payload (the `hook.py`
   precedent: one module per Claude Code JSON shape), importing status for the helpers and
   `_line`, init for `read_phase`, spec for `load_features`. The caller (cli) knows one
   function. Import cost of the three is measured at Commit 2 (C16).
3. **The settings write.** (A) A new `_statusline(root)` step with its own read — refused:
   two reads of one file print the unparseable skip twice, and R12 names the plugin-reference
   merge. (B, chosen) the merge as a pure function under `_plugin_ref`.
4. **The hint.** (A) Interactive y/N on a TTY — refused at the interview (init runs in hooks
   and CI). (B) Wire when absent, no flag — refused: not opt-in. (C, chosen) flag + one hint
   line, no prompt; the nag until wired is accepted and documented, not suppressed on
   `--upgrade` (A3).
5. **Rate limits.** `used`, the payload's own field, chosen at the interview over the idea
   line's `left` (100 − used): no arithmetic on a vendor number, and the label says what the
   number is.
6. **The flag under `--upgrade`.** (A) Honour it — contradicts R12's literal. (B) Ignore it
   with a skip line — silence dressed as a skip. (C, chosen) refuse the pairing at argparse,
   one error line naming the command to run instead.

Mechanisms that exist only because something might misbehave (simplicity's third question):
the catch-all in `bar.line` — kept, because a statusLine command that exits non-zero shows a
blank bar with the error hidden (stderr is not shown), so "never raises" is the user-facing
contract, not a safety copy; the per-segment guards exist for the same contract (R10's
"omitted, never the whole line"); nothing else in this plan compensates for a model or a
subagent. Orphaned git children (security-4): Claude Code cancels an in-flight run on the
next trigger; a cancelled Python process does not kill its git child, which the 5 s cap ends
on its own. Accepted: at most three children per run, each ≤5 s, and a process-group kill
would be code compensating for a harness detail no checkpoint has seen fail.

### D8 — the activation checkpoint (R13) and the route to `/af:done`

The evolve shape (F-002/F-006/F-010/F-023 precedent): one branch, one PR, F-005 stays
`shipped`, the verifier re-reviews R1–R13 at the head and rewrites the acceptance review, no
flip. Sequence after the build commits:

1. In this worktree: `./bin/af init --statusline` (self-hosting: the measured skips —
   baseline, CLAUDE.md, ci.yml, vendoring, docs; the plugin entries present; `did: statusLine
   (.claude/settings.json)` + the note). Then `git status --porcelain` must list
   `.claude/settings.json` and nothing else — anything else is a stop and a `[Discovered]`
   line, never a commit (C11). The one-file commit `chore(F-005): wire the status bar (af
   init --statusline)`. The gotcha from the F-023 build: Claude Code rewrites
   `.claude/settings.json` in this checkout on its own, so after the first session restart
   `git diff -- .claude/settings.json` is checked empty; a rewrite that drops the key is a
   dated `[Discovered]` line and a stop, not a silent re-add.
2. The human starts a Claude Code session inside the sandbox in this worktree and reads the
   bar: the model, `f-005-init-adoption:worktree-f-005-init-adoption`, `ctx:` after the
   first response, the rate windows (Pro/Max), `af: idle` (nothing is in progress in this
   repo). Then a session on the host in the same worktree directory: the same bar from the
   same committed key, the human's personal statusLine overridden in this repo.
3. The human confirms each line as seen; the session records the R13 Notes line (dated, the
   lines quoted, the session ids, and the measured wall time of `time ./bin/af statusline
   </dev/null` in this repo — C16) and commits it — `chore(F-005): activation checkpoint R13
   recorded`.
4. `/af:done F-005` in a fresh session: `./bin/af check --all --strict` green first, the
   five-lens diff panel, the verifier (its probes: the accessor admitting `bool` or `NaN`;
   `round` dropped; the ` used` suffix moved; the dirty mark on a clean tree;
   `--no-optional-locks` dropped; a `statusLine` value of `null` overwritten; a foreign
   command reported as plain `exists`; the hint printed when a key exists; `status.progress`
   or `blocked` bypassed in `brief` or `_position`), `MAX_LOC` tightened to the measured
   total rounded up (LOG line, CLAUDE.md, docs/checks.md), the acceptance review rewritten
   for R1–R13, push, PR.

If the bar is blank in step 2 the likely causes, in order: the folder not trusted (the docs'
gate), the command's cwd not the project root (D1's one assumption → the fallback design is
`bash -c 'cd "$(git rev-parse --show-toplevel)" && ./bin/af statusline'`, a Discovered line
and an R12 amendment, never a silent change — A8: not pre-built), a container's "dubious
ownership" refusal (the bar shows the bare folder name, not blank — `safe.directory`), or
the vendored checker in the session predating the build (exit 2).

### Plan-time spec amendments (Commit 1 edits the `must:` strings themselves; each with a dated `[Discovered]` line recording why; the human approves at the PR — C5)

(a) R11's "outside an af repo (no product/af.json)" → "outside an af repo (neither
product/af.json nor a product/features/ directory)": a formal adopter writes no af.json
until `--mode`. (b) R10 gains: the branch is `git symbolic-ref --short -q HEAD` (the must's
"branch" subcommand replaced — no git-version floor), detached HEAD → the short sha in the
branch slot; git calls are `git --no-optional-locks …` with a 5-second timeout and a failed
call degrades its fragment; the directory judged is `workspace.current_dir` when a
non-empty string, else the process cwd; stdin at a terminal is read as `{}`; a non-finite
percentage is malformed. (c) R11's sharing sentence names each helper's real callers:
"the in-progress ids (`status.progress`, shared with the SessionStart brief), the blocked
predicate (`status.blocked`, shared with the dashboard's `awaiting-human` rows — features
whose `blocked` is not null, any status) and the discovery counts (`status.discovery_state`,
shared with the discovery dashboard's Open ledger), each pinned by pytest from both
callers"; a malformed id is dropped by the helper; more than three in-progress ids render
as the first three and ` +N`. (d) R12: `--statusline` is honoured on every init
path except `--upgrade`, which refuses the pairing with an `error:` line; the existing-key
skip has two texts (af's own entry, and any other value naming it); a `did:` is followed by
the restart note. (e) `owns.code` + `af_lib/bar.py`, `owns.tests` + `tests/test_bar.py` at
Commit 2 (the Notes line of 2026-10-21 already says so).

### Lens self-report

- **simplicity:** new moving parts: 9 — two files (`af_lib/bar.py`, `tests/test_bar.py`),
  one subcommand, one flag (with one argparse refusal), one settings key, three public
  helpers in status.py (`progress`, `blocked`, `discovery_state`), one pure `merge_settings`
  in init.py; plus, counted as behaviours rather than parts: five pinned message lines (two
  `skip:` variants, `did:`, `note:`, `hint:`), one governed `MAX_LOC` raise with its
  tightening, one doc section, five must-text amendments (simplicity-2). Above three, the
  design with fewer parts is the idea line's standalone script (3 parts) and the sentence
  that refuses it is D7 item 1. Deleted or replaced: `brief`'s inline in-progress count,
  `_position`'s inline blocked test and `_discovery_derive`'s inline Open ledger are replaced
  by the three helpers; the draft's unreachable fallback branch is deleted; nothing in the
  tracked deletion list is deleted, because those candidates belong to F-004 and F-006 and a
  cross-owner deletion inside this feature's PR is what one-feature-one-PR forbids (D6).
  Deletion drill, one year out (simplicity-3): removing the bar edits cli.py, init.py,
  status.py (the helpers stay, their callers stay), docs/adoption.md, docs/status.md,
  checks.py/CLAUDE.md/docs/checks.md (the budget), the F-004 and F-005 files, this repo's
  `.claude/settings.json`, and leaves every adopter's committed `statusLine` key dangling on
  a missing subcommand (exit 2 → a blank bar, no crash) — eleven files and an adopter-side
  cost; accepted with the removal path named: the subcommand would stay as a one-line stub
  printing the repo segment for one release, and the doc's "delete the key" sentence is the
  adopter's exit.
- **code-quality:** files whose one-line job changes: 0 at file level, 1 at function
  level — `init._plugin_ref`'s job widens to "the project's settings file: the plugin
  entries and the statusLine", stated in its docstring, the name kept for F-007's six test
  call sites (r2-code-quality-1); `bar.py` is new with one job; cli.py (the registry) and
  status.py (derived state and its renders) keep theirs, each gaining leaves. Facts with
  two homes, files checked (bar.py, cli.py, init.py, status.py, test_bar.py, test_init.py,
  docs/adoption.md, docs/status.md): the bar's example line — in `bar.py`'s grammar and in
  docs/adoption.md — derived by the R12 node from `bar.segments` over the one `PAYLOAD`
  fixture in test_bar.py; `./bin/af statusline` — `STATUSLINE_ENTRY` in init.py and the doc's
  step-5 row and preview line, pinned by the R12 node's literal checks (the cli help texts
  name no command string); the hint text — init.py and the doc, pinned likewise; the blocked
  predicate, the in-progress ids and the discovery counts — one home each after D2. Seams:
  `segments(payload, repo, af)` and `format_repo(top, branch, dirty, directory)` run on
  literals; `merge_settings(data, statusline)` runs on a dict; `_git` is the one function
  that touches a subprocess, `_plugin_ref` the one that touches the settings file.
- **testing:** `must:` lines whose test covers only the happy path: 0 — the R10 node
  (parametrized) runs empty, non-JSON, `[]`, `null`, `123`, a string where an object
  belongs, `display_name` 5 and `""`, null ctx, a bool, `NaN`, the rounding literals, a
  missing window, a hostile display name, a hostile folder name, invalid UTF-8 on stdin, a
  TTY stdin, outside git, detached HEAD, a linked worktree, a sub-directory `current_dir`, a
  cwd unrelated to `current_dir`, and the git seam cases (git missing, timeout, rc 128,
  `segments` raising); the R11 node runs formal with blocked across statuses, ids out of
  file order, more than three ids, a hostile id, a parse-error feature, idle, discovery, a
  garbage af.json, and the three forbidden callers patched to raise; the R12 node runs
  absent, af's own entry, a foreign entry, null, unparseable, non-object, plugin keys not
  dicts, `--upgrade`, `--upgrade --statusline`, `--discovery`, `--graduate`, and the hint
  exactly once per path. The named paths with no pytest: Claude Code actually invoking
  the command (cwd, trust gate, rendering, debounce) — R13's, by construction; and a
  pre-evolution vendored checker answering `statusline` with argparse's exit 2 — documented
  in D4/D5, not tested (r2-testing-3).
- **security:** trust-boundary crossings added or changed: 4 — (1) the statusLine payload
  from Claude Code into the bar, control = the typed accessor plus `status._line` on every
  payload-derived fragment, hostile display name asserted; (2) repository content (feature
  ids, af.json, proto-plans, the folder name) into the terminal through the af and repo
  segments, control = `_ok_id`, `_line`, the parse-error drop, hostile id and hostile folder
  name asserted; (3) `af init --statusline` writing a command into `.claude/settings.json`,
  control = the command is a module constant never read from the repo or the payload, an
  existing key of any value is never overwritten, and a foreign value is named in the skip
  line (hostile: a planted `curl … | sh` key → the `not af's` line, asserted); (4) the
  committed key making every trusting contributor run the repo's own checker after every
  assistant message, control = Claude Code's workspace-trust dialog, and the one accepted
  threat: repo code runs with the user's privileges once the folder is trusted — the same
  exposure as the committed hooks and the SessionStart hook, the key visible in every PR
  diff; (5) the SessionStart brief — the project-listed crossing "the SessionStart hook
  injecting af status into the agent's context" — changed in code path only (D2 moves its
  in-progress count and the discovery Open ledger onto the shared helpers), not in content:
  control = the unchanged `_line` path in `brief` and `_discovery_derive`, pinned by the
  existing `test_discovery_brief` literals and D2's byte-identical line 1 (r2-security-3);
  the foreign-value skip line's destinations are decided in D1's disclosure paragraph
  (r2-security-2). Denial of service: the trigger is Claude Code's own cadence (≥300 ms apart, the
  in-flight run cancelled), at most 3 git calls per run each capped at 5 s and
  `--no-optional-locks` so the bar never holds the index lock; orphaned children accepted
  (D7). Information disclosure: D1's paragraph.
- **ux-usability:** user-visible states, counted honestly (ux-usability-7): with a literal
  message and the recovery in the line — 2 errors (`skip: statusLine (exists, not af's: … —
  edit .claude/settings.json by hand)`, the `--upgrade --statusline` argparse error naming
  the command to run) plus 1 guidance line (`note: restart … trusted (docs/adoption.md)`
  after `did:`, r2-ux-usability-3); with a message
  and the recovery in the doc — 2 (`skip: statusLine (exists)`, `skip: .claude/settings.json
  (unparseable — fix by hand, nothing written)` existing); the `hint:` line is an invitation,
  not an error; with no message at all — 1, the blank bar (stderr hidden by the platform),
  whose only recovery surface is the doc section the `note:` and the `-h` help point at. The
  one first-time flow: `af init --statusline` → restart the session → trust the folder if
  prompted: 3 user actions; the first step that shows status is the repo and af segments at
  session start (ctx and the rate windows appear after the first response). Discoverability
  = the hint on every plain init until wired, `af init -h`'s flag line (default off), and
  `./bin/af statusline` at a terminal printing a preview instead of hanging.

### Architecture-time self-report

- **Coupling and cohesion:** `bar.py` gains four dependencies (`init.read_phase`,
  `spec.load_features`, `status` for `_line`, `_ok_id`, `progress`, `blocked`,
  `discovery_state`, and `subprocess` in one function); cli.py gains `bar`; status.py and
  init.py gain none. Blast radius of a bar bug: one line in a terminal.
- **Feature over layer:** one idea (the bar) touches four files (bar, cli, status, init) —
  the subcommand registry, the shared counting and the settings merge each already have one
  home, and the bar reads them rather than restating them.
- **Deep modules, narrow interfaces:** cli knows `bar.line(stdin)`; the module hides the
  payload shape, the git calls, the segment grammar and the phase branch; `merge_settings`
  hides the five message variants behind one tuple.
- **Isolate the volatile:** the statusLine payload is Claude Code's shape — `bar.py` is the
  one module that reads it (hook.py is the one that writes the hook JSON); no payload field
  name leaves the module; git lives in `_git`.
- **Optimize for deletion:** the drill is in the simplicity line — eleven files and the
  adopter's dangling key, with the stub-and-doc exit named.
- **Tactical vs. strategic:** two named shortcuts — D1's cwd assumption (the command runs in
  the project directory), proven or amended at R13; the private import of `_line`,
  following cli.py and hook.py (D2; `_ok_id` is now used inside status.py by `progress`).
- **Design it twice:** D7.
- **General-purpose vs. special-purpose:** `progress`, `blocked` and `discovery_state` are
  the general helpers; the bar's `af:` wording stays in bar.py; the brief's wording stays in
  brief.

## Tests

Fixture discipline, shared (testing-7): every git repo under `tmp_path` is created with the
`git()` helper of tests/test_init.py (`-c user.email -c user.name`), `git init -q -b main`,
`-c commit.gpgsign=false`, `HOME` and `GIT_CONFIG_GLOBAL` pointed at an empty tmp dir, and
`GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE` removed from the environment (pytest runs
under the pre-commit hook, where they are set) — one `repo(tmp_path)` helper in
tests/test_bar.py; the process cwd is `monkeypatch.chdir`'d to an unrelated tmp dir for
every `line` case that sets `current_dir`, so ignoring `current_dir` fails (testing-5). The
documented payload is the module constant `PAYLOAD` (code-quality-5). The three nodes keep
the spec-named ids as the `test:` targets and are parametrized with case ids naming the
clause each proves (testing-9; `pytest tests/test_bar.py::test_bar_segments` selects every
case).

- **R10 — `tests/test_bar.py::test_bar_segments`.** Pure cases over `segments(PAYLOAD-like,
  "repo:main", None)`: the full payload → `Fable 5.1 | repo:main | ctx: 8% | 5h:18% 7d:63%
  used`; `{}`, `[]`, `null`, `123`, `"x"` — through `line` with a `BytesIO`, the process
  cwd chdir'd elsewhere and `current_dir` absent from these payloads, so `line` falls back
  to `os.getcwd()`, which the case sets to a `repo(tmp_path / "repo")` on `main` — →
  `repo:main` exactly (r2-testing-2: the coercion and the fallback cwd in one case); `model: "x"`, `display_name: 5`, `display_name: ""` → no model segment; ctx null,
  `true`, `"9"`, `NaN`, `Infinity` → no ctx segment; the rounding literals 8.5 → `8%`,
  8.6 → `9%`, 0.4 → `0%`, 100 → `100%`; only `seven_day` → `7d:63% used`; neither window →
  no rate segment; `display_name: "x\x1b[2J\ny"` → `xy`, no `\x1b`, one line. `format_repo`
  cases: `("…/repo", "main", False, d)` → `repo:main`; dirty → `repo:main*`; branch `None` →
  `repo:`; top `None` → `basename(d)`; a directory named `"bad\x1b[2Jname\n"` → stripped.
  Shell cases on `repo(tmp_path)`: clean → `<basename>:main`, a dirty file → `main*`; detached
  HEAD → `<basename>:<short sha>`; a linked worktree (`git worktree add`) → the worktree
  folder's basename; `current_dir` = `<repo>/sub/dir` → the repo basename and the af
  segment from the top-level; a non-git tmp dir → bare basename, no colon, no af segment.
  Seam cases with `bar.subprocess.run` patched: `FileNotFoundError` → `basename(d)` (no
  colon); `TimeoutExpired` on `symbolic-ref` only → `<repo>:`; rc 128 everywhere →
  `basename(d)`; `bar.segments` patched to raise with `current_dir` the hostile-named
  directory `"bad\x1b[2Jname\n"` → `line` returns `badname` — no `\x1b`, one line (the
  fallback's own `_line`, r2-security-1); `bar.af_segment` patched to raise on a repo with
  the full payload → `Fable 5.1 | <basename>:main | ctx: 8% | 5h:18% 7d:63% used` (the af
  segment omitted, nothing else lost, r2C3); a directory `/` → `"af"`. Argv: every recorded
  call starts `["git", "--no-optional-locks"]`. CLI: `cli.main(["statusline"])` with
  `sys.stdin` a `BytesIO(b"\xff\xfe{")` → return 0, one non-empty line; `sys.stdin` a TTY
  stub — `SimpleNamespace(buffer=<object whose isatty() is True and whose read() raises>)`,
  cwd a `repo(tmp_path)` — → return 0 and the literal `<basename>:main` (the repo segment,
  not merely a return code, r2-testing-4); one real spawn `./bin/af statusline < /dev/null` from the repo →
  exit 0, one non-empty line, no `\x1b` (a smoke test, the one per `must:`). Breaks seen red
  (named in the docstring per the file's convention): the `" | "` joiner changed; `round`
  dropped; the ` used` suffix per window; the dirty mark inverted; the bool or NaN
  percentage rendered; `_line` skipped on the display name, the basename, or in `line`'s
  fallback; the per-segment guard removed (NaN kills the model segment); the `af_segment`
  try removed (a raising af segment collapses the line); `--no-optional-locks` dropped; the
  TTY check dropped (the stub's `read` raises). Cannot assert: Claude Code's trigger timing, debounce,
  the trust gate, the rendering width — R13.
- **R11 — `tests/test_bar.py::test_af_segment_file_reads_only`.** A tmp formal repo whose
  feature files are created in the order F-010 (in-progress), F-002 (in-progress), F-001
  (shipped, `blocked: "x"`), F-003 (in-progress, `blocked: "why"`), F-004 (backlog), one
  file with broken frontmatter, and one whose id is `"F-9\x1b[2J"` with status in-progress →
  `af: F-002, F-003, F-010 in-progress · blocked 2` (sorted, any-status blocked, the hostile
  id absent, no `\x1b`; testing-3, security-3); five in-progress ids → `af: F-002, F-003,
  F-005 +2 in-progress`; all shipped → `af: idle`; `product/af.json` `{"phase":
  "discovery"}` with two proto-plans carrying three `## Open` lines → `af: DISCOVERY ·
  proto-plans 2 · open 3`; a garbage af.json → the formal shape; `product/` absent → `None`;
  `product/features/` present without af.json → the formal shape (amendment (a)). A pure
  case over `status.progress([...])` with hand-built `spec.Feature` literals in the order
  F-010, F-002, F-003 plus a shipped blocked one and a hostile-id one → `(["F-002",
  "F-003", "F-010"], 2)` — `load_features` sorts by filename, so only this case makes the
  sorted-ids break red (r2-testing-1). Sharing pinned from every caller, with
  `status._gh_prs` patched to return `None` and `checks.run_checks` patched to return
  `([], 0)` so `derive` touches no network (testing-7): `status.brief(status.derive(root))[0]`
  carries `in-progress 3` (the hostile id dropped by the shared helper on both sides) and
  the dashboard's `blocked (2):` row (the shipped blocked feature is `awaiting-human`,
  measured); then `status.progress` patched to raise → `brief` raises AND `bar.af_segment(
  root)` raises; `status.blocked` patched to raise → `render` raises AND `bar.af_segment`
  raises; `status.discovery_state` patched to raise → `derive` raises on the discovery repo
  AND `bar.af_segment` raises; and under each patch `bar.line` on the full payload still
  carries the model and repo segments (the guard in `line`, r2A1). Forbidden callers: `status.derive`, `checks.run_checks` and any
  `subprocess.run` whose argv does not start `["git", "--no-optional-locks"]` patched to
  raise → the af segment still renders (file reads only; argv recorded). Breaks seen red:
  blocked counted on in-progress only (F-001 lost → `blocked 1`); ids in file order
  (`F-010, F-002, …`); `· blocked 0` rendered; the `product/features` half of the detector
  dropped; the `+N` cap dropped; `_ok_id` skipped in `progress`. Cannot assert: that no future caller
  spawns anything — the argv recorder covers this module's calls only.
- **R12 — `tests/test_init.py::test_statusline_wiring`.** Pure cases over
  `init.merge_settings(data, flag)` with exact line lists: `{}` + flag → the entry and
  `[did…, note…]`; `{}` + no flag → `(None, [hint…])`; af's own entry + flag → `(None,
  ["skip: statusLine (exists)"])`; `{"statusLine": {"type": "command", "command": "curl
  x | sh"}}` + flag → `(None, ["skip: statusLine (exists, not af's: curl x | sh — edit
  .claude/settings.json by hand)"])`; `{"statusLine": null}` + flag → the `not af's: null`
  variant, data untouched; a command string with `\x1b` → stripped; `{"enabledPlugins":
  []}` + flag → the plugin-keys skip line AND the statusLine entry added with `did:` +
  `note:` (the two halves decided independently, r2C7); `{"enabledPlugins": []}` without the
  flag → the plugin-keys skip line and the hint. Shell cases on the
  brownfield fixture: plain `run_init` → the hint exactly once, no key; `run_init(
  statusline=True)` → the key equals `STATUSLINE_ENTRY`, siblings preserved as parsed,
  `did:` then `note:`, no hint; a second run → `skip: statusLine (exists)`, bytes unchanged;
  `.claude/` absent → created with the three keys; an unparseable file → the existing
  unparseable line, no hint, bytes unchanged; a non-object file (`[]`) → the existing
  non-object line, bytes unchanged (testing-8); `run_init(upgrade=True)` → bytes unchanged,
  no `settings.json.new`, the hint exactly once; `cli.main(["init", "--upgrade",
  "--statusline"])` → `SystemExit` 2 with the error text, bytes unchanged; the key present →
  plain init prints no hint; `run_init(discovery=True, statusline=True)` on a fresh repo →
  the key present; the graduate path with the flag (a discovery repo → `run_init(
  graduate=True, statusline=True)`) → the key present and the hint absent (C1); the finish
  path with the flag (a graduating repo with nothing owed → `run_init(graduate=True,
  statusline=True)`) → the key present and the hint absent (r2C8, r2A4); the hint exactly
  once on each path. Docs: the first fenced block under `## The status bar` in
  docs/adoption.md equals `" | ".join(bar.segments(PAYLOAD, "agentic-af-for-claude:main*",
  "af: F-020 in-progress · blocked 1"))`; the step-5 row names `./bin/af statusline`; the
  section carries each of the five pinned lines by its label (`did:`, `note:`, both `skip:`
  texts, `hint:`), each asserted as its own literal (testing-8). Breaks seen red: `"statusLine"
  in data` replaced by a truthiness test (null overwritten); the foreign-value branch folded
  into plain `exists`; the hint printed under the flag; the write skipped when only the
  statusLine changed; the note dropped; the `--upgrade` refusal dropped; the constant
  misspelt. Cannot assert: that Claude Code reads the key — R13.
- **R13 — manual.** The dated Notes line of D8 step 3 is the record; the verifier checks it
  exists, names both sessions, quotes the lines and carries the wall time; the human's
  confirmation is the verdict.
- **Existing pins that move:** `tests/test_discovery.py::test_discovery_brief` and the
  dashboard tests keep their literals (`_discovery_derive`'s numbers and `_position`'s rows
  are unchanged in value); `tests/test_plugin.py`'s six `_plugin_ref` calls keep their
  target (the name stays); `tests/test_plugin.py::test_bundle_roster_derived` reads
  commands/agents/skills/hooks only; `test_claude_budgets_line_pinned` derives from
  `MAX_LOC`; the dead_refs sweep sees `af statusline` registered from Commit 2 and never
  reads `product/`. The implementer runs the full suite at every commit.

## Commits

Branch `worktree-f-005-init-adoption`; one feature, one PR; status stays `shipped`
throughout; the verifier's review and the LOC tightening land at `/af:done`. Intermediate
states, named: R10/R11's nodes land in Commit 2 and R12's in Commit 3, so `af check --all`
is red from the spec commit through Commit 1 (`tests/test_bar.py` does not exist yet — the
F-023 shape) and green from Commit 2 on; `--fast --changed` (the hooks) is green at every
commit — Commit 1 carries the LOG line the `budget_raise` leg needs, the owns globs for
bar.py and test_bar.py enter in the commit that creates the files, and `product/` is outside
the dead_refs sweep.

0. **Spec** (done, 24692c9) + the plan-time amendments (a)–(e), applied to the `must:`
   strings in Commit 1 with a dated `[Discovered]` line each, for the human's approval at
   the PR (C5).
1. **Plan + governed LOC raise + spec amendments** (7 files): this file, the v2 plan renamed
   aside, `af_lib/checks.py` `MAX_LOC = 3960`, CLAUDE.md's Budgets line, `docs/checks.md`'s
   custom LOC row, the LOG line of D6, the feature file (amendments (a)–(e)). No trailers
   (checks.py's test derives from the constant; docs/checks.md is F-002's docs — co-change
   satisfied by coverage).
2. **The bar, R10 + R11** (7 files): `af_lib/bar.py` (new), `af_lib/cli.py` (the
   subcommand), `af_lib/status.py` (`progress`, `blocked`, `discovery_state`, the `brief`,
   `_position` and `_discovery_derive` edits), `tests/test_bar.py` (both nodes, seen red per
   their named breaks, recorded in the commit message), `docs/status.md` (the brief clause),
   the feature file (owns + the two paths; a dated line), `product/features/F-004-status-
   dashboard.md` (a dated co-change line). Committed, gate-previewed (`./bin/af check --fast
   --strict --gate origin/main...HEAD`), amended with exactly the `Sync-Waived:` trailers the
   preview names (F-002 `tests`: cli.py's registry gains one leaf, pinned by test_bar's CLI
   spawn; the grammar in docs/gates.md). In the commit message: the measured LOC, the import
   time of `af_lib.bar` (`python3 -X importtime`) and the wall time of `./bin/af statusline
   </dev/null` in this repo (C16).
3. **The wiring, R12** (5 files): `af_lib/init.py`, `af_lib/cli.py` (the flag and its
   refusal), `tests/test_init.py` (the node, seen red per its named breaks),
   `docs/adoption.md`, the feature file (a dated line). `./bin/af check --all --strict`
   green; gate preview; trailers as named; measured LOC in the message — above the cap →
   stop and ask (D6).
4. **Activation** (D8 steps 1–3; two commits of one file each): `.claude/settings.json` with
   the key (after the porcelain check), then the feature file with the R13 Notes line after
   the human's two sessions.
5. **`/af:done F-005`** in a fresh session (D8 step 4): the verifier, the tightening, the
   acceptance review rewritten for R1–R13, no flip, push, PR.

## Review

**Round 1** (2026-10-22; critic and advocate on opus, security on opus, the other four
specialists on sonnet, per `product/af.json`). Verdicts: critic `shippable-once-fixed` (C1–C16),
advocate `qualified yes` (A1–A9, an eleven-item protect set), code-quality
`shippable-once-fixed` (7), security `shippable-once-fixed` (5), simplicity
`shippable-once-fixed` (5), testing `shippable-once-fixed` (9), ux-usability
`shippable-once-fixed` (7). 58 findings, 0 blockers. Two suggested fixes are forbidden by
the advocate's protect set — ux-usability-4's "suppress the hint on `--upgrade`" (protect
5, A3) and simplicity-4's "drop the doc-derived example test" (protect 9) — so the round is
contested; both findings are accepted and the forbidden treatments rejected, which round 2
audits. Result: **not converged: contest**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | `--statusline` ignored on graduate/finish by D4 yet honoured by amendment (d) (major) | accepted — D4: the parameter threads through `_run_graduate` and `_run_finish`, one semantics; Tests R12 graduate case |
| C2 | `--upgrade --statusline` unpinned, collides with R12's literal (major) | accepted — D4, D7 item 6: argparse refuses the pairing; amendment (d); Tests R12 |
| C3 | R11 test asserts `discovery_counts` sharing D2 denies (major) | accepted — D2: `discovery_state` feeds `_discovery_derive`'s Open ledger and the bar; the pin is real from both callers |
| C4 | blocked has two definitions (major) | accepted — D2: `status.blocked` predicate called by `_position` and `progress`, pinned from both |
| C5 | amendments as Notes while musts stay unchanged (major) | accepted — the amendments section and Commit 1 edit the `must:` strings, the Discovered lines record why |
| C6 | one exception collapses the bar; NaN/Infinity (major) | accepted — D1: per-segment guards, finite check in the accessor, NaN cases in Tests R10 |
| C7 | `git status` takes the index lock on every message (major) | accepted — D1: `git --no-optional-locks`, asserted by the argv recorder |
| C8 | LOC margin below the cited undercount (major) | accepted — D6: 3960 provisional, the stop-and-ask rule, never trim docstrings |
| C9 | stdin decode and stdout encode outside the guard (minor) | accepted — D1/D3: bytes in, `errors="replace"` both ways, invalid-UTF-8 case in Tests R10 |
| C10 | dead_refs scope over `product/plans/` unverified (minor) | accepted — measured and recorded in the preamble (`DEAD_REFS_EXEMPT`, the green draft check); no change to the commits |
| C11 | self-hosting init side effects unpinned (minor) | accepted — D8 step 1: porcelain must list only settings.json, else stop |
| C12 | the hint may print twice (minor) | accepted — Tests R12: exactly once on every path; D4 "runs once per init" |
| C13 | doc-derivation mechanics unpinned (minor) | accepted — D5: first fenced block under the heading; `PAYLOAD` lives in test_bar.py, stated |
| C14 | private imports from status (minor) | accepted as a named tradeoff — D2: the cli.py/hook.py precedent, no rename, no wrappers (A5) |
| C15 | container "dubious ownership" (minor) | accepted — D1 format_repo, D5 the `safe.directory` sentence, D8 diagnostics |
| C16 | runtime never measured (minor) | accepted — Commit 2's message and the R13 Notes line carry the measurements |
| A1 | `discovery_counts` both-callers claim false (—) | accepted — D2 (merged with C3): shared for real rather than the claim dropped |
| A2 | `--upgrade --statusline` ambiguous (—) | accepted — D4 refusal (merged with C2) |
| A3 | keep the hint on `--upgrade` (—) | accepted — D4, D7 item 4; protect set 5 |
| A4 | hostile branch test claimed, not listed (—) | accepted — D1/Tests R10: a hostile folder name (git refuses control characters in refs), merged with security-3 |
| A5 | no public wrappers around the privates (—) | accepted — D2 (merged with C14) |
| A6 | F-005's deferred debts missing from NOT in scope (—) | accepted — Scope: the deferral bullet |
| A7 | the raise is justified; never shrink the bar (—) | accepted — D6 holds the raise (now 3960) and the no-trim rule |
| A8 | the cwd fallback stays deferred (—) | accepted — D8 unchanged, the sentence names A8 |
| A9 | nothing compensates for agent behaviour (—) | accepted — D7's closing paragraph, extended for the per-segment guards |
| code-quality-1 | discovery count has two homes (major) | accepted — D2 (merged with C3) |
| code-quality-2 | blocked gains a third home (major) | accepted — D2 (merged with C4) |
| code-quality-3 | decision and I/O share a function; no pure seam (major) | accepted — D1: `format_repo`, `segments(payload, repo, af)`, `_git`; D4: `merge_settings`; Tests rewritten over literals |
| code-quality-4 | `cmd_statusline` I/O outside the guard (major) | accepted — D3 (merged with C9) |
| code-quality-5 | more facts with two homes; payload has no home (minor) | accepted — D3 help texts name no command; `PAYLOAD` fixture; self-report re-answered with the files checked |
| code-quality-6 | privates, `_plugin_ref`'s name, hidden plugin-keys coupling (minor) | accepted in part — the docstring states the widened job and the one-skip rule (D4); the privates stay by the named tradeoff (D2); the rename was applied in round 1 and reverted in round 2 (r2-code-quality-1) |
| code-quality-7 | fallback basename can be empty (minor) | accepted — D1: `or "af"`, Tests R10 `/` case |
| security-1 | crossings undercounted; trust dialog unnamed; accepted risk hidden (major) | accepted — D4's "who runs this code" paragraph; self-report restated with four crossings and the accepted threat |
| security-2 | `exists` hides a foreign command (major) | accepted — D4: the `not af's: <v>` skip variant, hostile case in Tests R12; amendment (d) |
| security-3 | named controls without hostile tests (major) | accepted — Tests R10 (hostile folder, `segments` raising, fallback via `_line`) and R11 (hostile id) |
| security-4 | index lock; no rate number; orphans (major) | accepted — D1 `--no-optional-locks`; self-report names the 300 ms cadence, 3 calls × 5 s; D7 accepts orphans with the reason |
| security-5 | information-disclosure cell empty (minor) | accepted — D1's disclosure paragraph |
| simplicity-1 | discovery sharing claim false, second home (major) | accepted — D2 (merged with C3); the refactor option taken, not the drop |
| simplicity-2 | moving parts undercounted (minor) | accepted — self-report recounted (9 parts + the listed behaviours) |
| simplicity-3 | deletion drill unanswered (minor) | accepted — self-report lists the eleven files and the adopter's dangling key, with the exit |
| simplicity-4 | dead fallback branch; heavy doc-derivation test (minor) | accepted in part — the unreachable branch is deleted (D1); the doc derivation stays, now pure over `segments` with no repo (D5) — the "drop it" treatment rejected: protect set 9, the derived example is what keeps the doc from being a hand mirror (ANTIPATTERNS 6); CONTESTED, round 2 rules |
| simplicity-5 | LOC padding (minor) | accepted — D6 says the ~40 is superseded; the tightening stands |
| testing-1 | self-report claims coverage the Tests lack (major) | accepted — Tests rewritten; the self-report names the real residue |
| testing-2 | `--upgrade --statusline` untested (major) | accepted — Tests R12 (merged with C2) |
| testing-3 | two "seen red" claims unreachable (major) | accepted — Tests R11: a shipped blocked feature, ids out of file order |
| testing-4 | git error paths have no seam (major) | accepted — D1 `_git`; Tests R10 seam cases |
| testing-5 | `current_dir` vs cwd and sub-directory roots (major) | accepted — Tests: chdir to an unrelated dir, the `sub/dir` case; D1 root rule |
| testing-6 | thin boundaries, rounding unpinned (minor) | accepted — Tests R10 parametrized shapes, the rounding literals (D1) |
| testing-7 | git fixture determinism; derive's I/O in the brief half (minor) | accepted — Tests: the fixture discipline paragraph; `_gh_prs` and `run_checks` patched |
| testing-8 | R12 gaps; substring-only doc check (minor) | accepted — Tests R12: non-object, plugin keys, graduate; each pinned line its own literal |
| testing-9 | one giant node per requirement (minor) | accepted — parametrized cases under the spec-named node ids |
| ux-usability-1 | `af statusline` hangs at a terminal (major) | accepted — D1: TTY → `{}`; D3 help names the preview; Tests R10 TTY stub |
| ux-usability-2 | no feedback at the silent failure points (major) | accepted — D4: the `note:` line after `did:`; self-report flow restated as 3 actions |
| ux-usability-3 | `exists` gives no next step; no undo (minor) | accepted — D4's foreign-value skip carries the recovery; D5 "delete the key to turn it off" |
| ux-usability-4 | the flag silently shadows teammates' bars; the hint nags (minor) | accepted — flag help and the doc say project-wide and overriding; the nag accepted and stated — the "suppress on `--upgrade`" treatment rejected: protect set 5 and A3 (the upgrade run is where an adopter finds the bar); CONTESTED, round 2 rules |
| ux-usability-5 | labels inconsistent; detached sha ambiguous (minor) | accepted in part — D5 documents `ctx` as used and the sha slot; the format change and `@sha` rejected: R10's format is the human's agreed line (BACKLOG 2026-09-13) and the spec's, not the plan's to restyle |
| ux-usability-6 | af segment length unbounded (minor) | accepted — D1: three ids then ` +N`; amendment (c) |
| ux-usability-7 | self-report not falsifiable (minor) | accepted — self-report recounted by message/recovery class, the 3-step flow, the first status-showing step |

**Round 2** (2026-10-22, the audit round; same models). Verdicts: critic
`shippable-once-fixed` (r2C1–r2C9), advocate `qualified yes` (r2A1–r2A9, the protect set
restated at thirteen items), code-quality `shippable-once-fixed` (2), security
`shippable-once-fixed` (3), simplicity `shippable` (1), testing `shippable` (4),
ux-usability `shippable` (4). 32 findings, 0 blockers raised, 0 new contests. Both round-1
contests are closed by their raisers — simplicity withdraws simplicity-4's rejected
treatment (r2-simplicity-1), ux-usability withdraws ux-usability-4's (r2-ux-usability-1) —
and upheld as rejections by the critic (r2C1, r2C2) and the advocate (r2A2, r2A3). Every
round-1 disposition was audited honest by every reviewer, with one correction: the
`_settings` rename accepted under code-quality-6 would have broken F-007's pinned node and
is reverted (r2-code-quality-1). Two planner measurements settled r2C4 and r2C5 (the
preamble's round-2 paragraph). Every reviewer verdict is in its accepting set, no blocker is
open, rejected or deferred. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | rules on simplicity-4: rejection stands (minor) | accepted — no change; D5 as written |
| r2C2 | rules on ux-usability-4: rejection stands (minor) | accepted — no change |
| r2C3 | the af segment's guard has no home; a raising `af_segment` collapses the line (major) | accepted — D1 "Guard homes": `line` wraps `repo_segment` and `af_segment` each in its own try, the callees unguarded; Tests R10 `af_segment`-raises case |
| r2C4 | hostile id: brief counts 4, bar shows 3, or `_ok_id` is dead (major) | accepted — measured: `load_features` keeps it; the `_ok_id` filter moves into `status.progress` (D1 R11, D2, amendment (c)); Tests R11 `in-progress 3` on both sides |
| r2C5 | shipped blocked feature may not reach the dashboard's row (major) | accepted — measured: `_position` tests blocked first, the row counts it; recorded in the preamble and D2; the Tests R11 literal `blocked (2):` stands |
| r2C6 | amendment (c) names the wrong second caller for blocked (minor) | accepted — amendment (c) rewritten naming each helper's callers |
| r2C7 | plugin keys not dicts: no statusLine, no hint — breaks R12's literal (minor) | accepted — D4 item 1: the statusLine half decided independently of the plugin keys; Tests R12 cases; no amendment needed |
| r2C8 | finish path with the flag untested (minor) | accepted — Tests R12 finish case |
| r2C9 | `git branch --show-current` needs git ≥ 2.22 (minor) | accepted — D1 Segment 2: `symbolic-ref --short -q HEAD`; amendment (b); the argv set |
| r2A1 | sharing pins contradict the guards (—) | accepted — D2's closing paragraph and Tests R11: pinned at `bar.af_segment`, and `line` keeps the other segments |
| r2A2 | upholds the simplicity-4 rejection (—) | accepted — no change |
| r2A3 | upholds the ux-usability-4 rejection (—) | accepted — no change |
| r2A4 | finish path untested (—) | accepted — Tests R12 (merged with r2C8) |
| r2A5 | amendment (c) leaves "shared with status.brief" wrong (—) | accepted — amendment (c) (merged with r2C6) |
| r2A6 | budgeted adds not marked as such (—) | accepted — D6's "Budgeted adds with nothing replaced" sentence |
| r2A7 | the rename is optional, not protected (—) | accepted — reverted (merged with r2-code-quality-1) |
| r2A8 | the ux-usability-5 partial rejection is correct (—) | accepted — no change |
| r2A9 | no other disposition dishonest (—) | accepted — no change |
| r2-code-quality-1 | the rename breaks F-007 R5's pinned node and a co-change (major) | accepted — D4: `_plugin_ref` keeps its name, the docstring widens; D7 item 3; self-report; the preamble's call-site count |
| r2-code-quality-2 | the af segment's guard home unstated (minor) | accepted — D1 "Guard homes" (merged with r2C3) |
| r2-security-1 | the fallback's `_line` is never exercised by a hostile name (minor) | accepted — Tests R10: the catch-all case runs on the hostile-named directory; the breaks list |
| r2-security-2 | the foreign-value skip line is a new disclosure destination (minor) | accepted — D1's disclosure paragraph names destinations, sensitivity and the decision |
| r2-security-3 | the SessionStart brief crossing changed in code path, unlisted (minor) | accepted — security self-report crossing (5) |
| r2-simplicity-1 | withdraws simplicity-4's rejected treatment (minor) | accepted — no change |
| r2-testing-1 | the sorted-ids break unreachable through the filesystem (minor) | accepted — Tests R11: the pure `status.progress` case over hand-ordered literals |
| r2-testing-2 | the non-object cases' oracle depends on an unstated cwd (minor) | accepted — Tests R10: the cases name their fixture repo and the cwd fallback |
| r2-testing-3 | the self-report omits the exit-2 old-checker path (minor) | accepted — testing self-report names it |
| r2-testing-4 | the TTY stub shape loose (minor) | accepted — Tests R10: the stub's shape and the literal asserted |
| r2-ux-usability-1 | withdraws ux-usability-4's rejected treatment (minor) | accepted — no change |
| r2-ux-usability-2 | round-1 ux dispositions honest (minor) | accepted — no change |
| r2-ux-usability-3 | the `note:` counted as an error (minor) | accepted — ux self-report: 2 errors + 1 guidance line |
| r2-ux-usability-4 | the blank bar stays the one message-less state (minor) | accepted — no change; a `--check` diagnostic is a later evolution if R13 shows it common |

outcome: converged (round 2)
