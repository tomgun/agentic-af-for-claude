# Plan: F-002 — af check core + CI wall, evolution R7–R9 (dead references, budget-raise gate, derived counts)

Feature: `product/features/F-002-checker-ci-wall.md` (R1–R9; effective lenses: code-quality,
security, simplicity, testing — all project defaults; `platforms:` unset, so no domain doc
loads). R1–R6 shipped 2026-08-23 under `product/plans/F-002-plan-v1-shipped-2026-08-23.md`
(renamed aside by this plan's commit, the F-005/F-012/F-020/F-023 precedent); `docs/checks.md`
is the authority on those mechanics and this plan changes R1–R6 nowhere. Founding context: the
F-002 Notes entries of 2026-10-19 (seven `[Discovered]` lines + the decision line), the
BACKLOG Ideas line of 2026-09-23 (the ECC review's promotion of ANTIPATTERNS 14), the F-007
follow-up on docs/plugin.md's hand-maintained counts, the Ideas `[feedback]` line on
docs/checks.md's stale lenses clause, and the tracked-deletion Ideas line of 2026-10-19.
Plan-time measurements (2026-10-19, at b47c58b, a throwaway copy of the tracked tree):
R7's grammar as the spec states it finds eleven collisions in ten files, three of them a
genuine dead reference (`af retro` is not a CLI subcommand — the retro backend is
`af_lib.retro`, reached only through `/af:retro`); the candidate implementation of R7 + R8
measures 3692 custom LOC against today's 3608; with the eleven rewrites applied the real tree
is clean and the whole suite passes once three test fixtures become git repos. An R9 survey
over the same scan set (every number or number-word beside command/skill/agent/hook, every
`≤N`, every "at budget") found the two surfaces R9 names, one more count in docs/plugin.md
(line 75, "The 2 hooks"), two stale counts in docs/CAPABILITIES.md (lines 92 and 106 — a
founding disposition doc no route loads), and five restated LIMITS (docs/SESSION_HYGIENE.md,
docs/hooks.md, docs/kickoff.md, docs/plugin.md line 45, docs/checks.md's table) — see Scope
for where each lands.

## Goal

The checker closes three text-tier rules into exit codes. `af check --fast` gains
`dead_refs`: every `/af:<name>` token in a tracked file outside `product/` and `tests/` names an
existing `commands/<name>.md`, and every `af <word>` reference is a subcommand the parser in
`af_lib/cli.py` actually registers (R7) — ANTIPATTERNS 14 becomes structural. `af check
--gate` gains `budget_raise`: a range that changes a `MAX_*` value in `af_lib/checks.py` or
touches `.github/workflows/ci.yml` must grow `product/decisions/LOG.md` (R8) — CLAUDE.md's
"raising one = constant + LOG entry" stops being prose. No agent-read doc restates a surface
count by hand: docs/plugin.md's bundle table lists names only, pinned by a test, and CLAUDE.md's
Budgets line is pinned number-for-number to the `MAX_*` constants (R9) — the drift that R4's own
must: text showed twice. The feature stays `shipped`; the verifier rewrites the acceptance
review for R1–R9 at the build head, no flip (F-006 precedent 2026-10-18/19). The custom LOC
budget is raised under its governed path, provisional, and tightened at `/af:done`.

## Scope

Covered: R7 (dead_refs check), R8 (budget_raise gate leg), R9 (derived counts: the plugin.md
roster pin and the CLAUDE.md Budgets pin, plus docs/plugin.md line 75's count — the same doc),
R4's reworded must (verified against unchanged code — the constants were always the one home;
only the prose lied), the docs-truth fix of docs/checks.md's lenses row, and the governed
`MAX_LOC` raise with its tracked deletion list. R1–R6 re-verified unchanged.

NOT in scope — and where each lives instead:

- Executing the tracked deletions (F-004 R6's `--verbose` per-record block, the guard's
  category (e)) — they are other owners' shipped behaviour; the LOC-raise LOG line of Commit 1
  carries them as routes (`/af:spec F-004`; an F-006 fix follow-up), naming the 2026-10-19
  Ideas line that queues them. This plan deletes none of them and says so (ANTIPATTERNS 12:
  tracked, not silently hoped for).
- Running CI's full pytest suite inside `af check` (the F-011 follow-up Ideas line) — its own
  line, untouched.
- `docs/spec-format.md`'s lenses row ("`/af:plan` generates a missing doc JIT" — the same
  staleness class as docs/checks.md's clause, F-001's doc) — named here for the next groom, not
  edited: F-001 is not a co-changed owner of this PR.
- R9's reach beyond its two named surfaces, as the survey found it: docs/CAPABILITIES.md's
  "Exactly 2 hooks" and "8 commands, ≤8 skills, 3 agents" are era-stamped lines of a founding
  disposition doc (old-framework numbering, no route loads it; NFR-001's doc) — handed to the
  next groom by the Commit 1 LOG line, not edited by a plan whose owners do not include it.
  Restated LIMITS (`skills ≤8`, `commands ≤12`, `≤2 entries`) in docs/SESSION_HYGIENE.md,
  docs/hooks.md, docs/kickoff.md are the constitution's rule quoted, not a surface count;
  their one pinned home is CLAUDE.md's Budgets line after this plan, and a limit change is
  R8-gated at its source. R9's must: text scopes the count ban by its colon to the two named
  surfaces; the plan reads it so and says so here rather than inventing a doc-wide sweep.
- Consolidating the `<!-- /af:framework -->` literal (init.py's regex, checks.py's new
  `SPAN_CLOSE`) into one home — the existing F-005 evolution Ideas line already tracks the
  three-regex spread; this plan adds one more reader and names it in the code-quality
  self-report.
- Scanning `product/` or `tests/` — excluded by R7's text on purpose: history (LOG, Notes,
  plans) and red fixtures must be able to quote a dead token. This plan file quotes several.
- A per-file byte ceiling for the scan — see the security self-report's accepted DoS line.
- Branch protection (R6's deferred half) — unchanged, re-entry unchanged.
- A version bump — the milestone's close (LOG 2026-10-10), not this PR.

## Design

### 1. R7 — `dead_refs` (af_lib/checks.py + af_lib/cli.py; af_lib/status.py passes the registry through)

Shape: one pure classifier over one file's bytes, one I/O wrapper that walks the index, one
parser walk in cli.py whose result the callers pass down — checks.py never imports cli. All
findings have `check == "dead_refs"`.

Constants (checks.py, beside `LOG_PATH`):

```
CMD_RE = re.compile(r"/af:([a-z0-9-]+)")
SUB_RE = re.compile(r"(?:^|[`\"'/])af ([a-z][a-z-]*)(?: ([a-z][a-z-]*))?")
SPAN_CLOSE = "<!-- /af:framework -->"
SPAN_PRE = SPAN_CLOSE.index("/af:")          # the offsets are derived, never typed twice
DEAD_REFS_EXEMPT = ("product/", "tests/")
```

`scan_file(path, data: bytes, commands, verbs) -> list[Finding]` — pure (no I/O; the seam
every grammar test uses). Strict UTF-8 decode first: `UnicodeDecodeError` returns the one
finding `not UTF-8 (<reason> at byte <offset>)` and nothing else from that file. Then per line
(1-based `n`):

- every `CMD_RE` match whose name is not in `commands` is a finding, EXCEPT when
  `line[m.start() - SPAN_PRE : m.start() - SPAN_PRE + len(SPAN_CLOSE)] == SPAN_CLOSE` —
  F-005's managed-span closer is the one exemption, by literal, so it holds in docs that carry
  the marker and in init.py's `FRAMEWORK_SPAN` regex alike (measured: all six occurrences
  pass). The opening marker `<!-- af:framework -->` carries no slash and never matches
  `CMD_RE`; it needs no exemption and the plan says so rather than pretending the pair needs
  two rules.
- every `SUB_RE` match: the first word must be a key of `verbs`; when it is and that
  subcommand has subparsers (`verbs[first]` non-empty) and a second word was captured, the
  second word must be in `verbs[first]`. A subcommand without subparsers never judges its next
  word (`bin/af status manually` is legal). A backtick, quote, comma or end of line right after
  the first word captures no second word (`` `af spec` backend `` is legal).
- `commands` = `{p.stem for p in root.glob("commands/*.md")}` (computed by the wrapper);
  `verbs` = the registry dict (below).

Finding texts (pinned; `dead_refs: <path>: …` once the CLI prints them; docs/checks.md restates
them as documentation, a named restatement that no test pins — behaviour tests pin the strings):

```
line <n>: /af:<name> names no commands/<name>.md
line <n>: `af <word>` is not a registered subcommand
line <n>: `af <sub> <word>` is not a registered `af <sub>` subcommand
not UTF-8 (<reason> at byte <offset>)
path contains control characters
```

`tracked(root) -> list[str]` — the one git call: `git ls-files -z` from root. Non-zero exit
raises `RuntimeError("git ls-files: <stderr>")` and the CLI's fail-closed handler maps it to
exit 1 (`af status` degrades to its one line, as for any check error). Not a git repository is
not a special case: `af check` is specified over a git repo (`--changed` and `--gate` already
require one, and `changed_set` already raises on the same failure class). Wrong-root runs
(a subdirectory inside a repo) are already caught by `check_nonempty` and the hooks `cd` to
the toplevel; `tracked()` adds no second probe.

`check_dead_refs(root, verbs) -> list[Finding]`:

1. `adopter_mode(root)` → `[]`. The check stands down where budgets do, both halves of it:
   the `/af:<name>` half cannot resolve in an adopter (the plugin's `commands/` is not beside a
   vendored checker, so a seeded CLAUDE.md naming `/af:spec` would be red on every commit),
   and the `af <word>` half, which WOULD resolve against the vendored cli.py, would scan the
   adopter's whole product tree for prose the framework cannot reword — a false positive the
   adopter has no route to fix except an allow-list, which R7 forbids. This is a planner's
   reading of R7's "unscoped like budgets" made explicit; Commit 0 appends it to R7's must:
   text and the human approves it at the PR (F-006 precedent: a planner's spec edit is never
   itself a human decision). The stand-down key is exactly the one budgets already use: `af
   init` writes `product/baseline.json` in the formal path (`init.py` line ~358) and
   `--graduate` mints it; an adopter without a valid baseline is already outside the supported
   shape (budgets would fire there first). The end-to-end adopter proof already exists and
   passed in the throwaway copy: `tests/test_cli.py::test_init_subcommand_smoke` runs `af
   init` into a fresh repo, and init's self-verify runs the vendored `af check --fast` and
   exits 1 on any finding.
2. For each `rel` in `tracked(root)`: skip when `rel.startswith(DEAD_REFS_EXEMPT)`; skip
   when `(root / rel).is_symlink()` — a tracked symlink is never followed (a PR could point one
   outside the repo and have every hook, session start and CI run read and echo that file);
   skip when not `is_file()` (a tracked path deleted in the working tree carries no text; the
   commit that removes it is gated on its own content). A `rel` containing a control character
   (any byte < 0x20 or 0x7f) is the finding `path contains control characters` with the path
   rendered through `repr()`, and the file is not read — a name is PR-controlled output that
   must not be able to spoof a finding line or an `ok` line. Else read bytes and extend with
   `scan_file(rel, data, commands, verbs)`.

`adopter_mode(root) -> bool` is the baseline-validity block of `check_budgets` moved into a
shared predicate (exactly `{"commit": "<sha>"}`; garbage never disables anything), the one
predicate both checks read — a move, net ≈0 LOC, not a deletion. Accepted and named: a PR
that adds a well-formed baseline.json to the framework repo would stand both checks down —
but the gate already makes that addition itself a finding (`reverse_ownership: baseline.json
cannot be introduced into an af-managed repo`) and it is a visible framework-footprint change
the merging human reads; no new mechanism.

`run_checks(root, mode="fast", changed=None, timeout=300, verbs=None)`: inside the existing
`if not discovery:` branch, `check_dead_refs(root, verbs or {})` runs directly before
`check_budgets(root)`. `verbs=None` means "nothing registered" — every `af <word>` token is
then a finding, loud, never a silent skip; the two production callers always pass the real
registry. Unscoped by construction — `changed` never reaches it (R7: "unscoped like budgets");
it runs in `--fast`, hence in every mode, every pre-commit and pre-push hook run, every
`af status`, and every CI run.

`cli.subcommands() -> dict` (cli.py, above `cmd_check`): walks `build_parser()` — for every
`argparse._SubParsersAction` in `parser._actions`, `{name: subcommands-of(choices[name])}`,
recursively — returning `{"check": {}, "init": {}, "status": {}, "spec": {"next-id": {},
"new": {}, "evolve": {}, "lenses": {}}, "backlog": {"sweep": {}, "idea": {}, "next": {},
"queue": {}}}` today. Read from the built parser, never a hand list (R7). Named tactical
tradeoff: `_actions` is an argparse private; the alternative — registering every subparser
name twice, once in `add_parser` and once in a list — is the hand list R7 forbids. Callers:
`cmd_check` passes `verbs=subcommands()` into `run_checks`; `status.derive`'s two
`run_checks(root, mode="fast")` calls (F-004 code, lines ~475 and ~571) pass
`verbs=cli.subcommands()` with `from af_lib import cli` at status.py's top — status → cli →
checks is acyclic (cli reaches status only through `cmd_status`'s late import, unchanged).
The `--fast` help string gains `lenses` and `dead refs` (it was already stale on `lenses`).

Measured collisions at b47c58b, each reworded in Commits 2a/2b (never allow-listed; the only
literal exemption is `SPAN_CLOSE`). Every site is descriptive prose or a message, none is an
instruction a subagent is told to run, so each rewritten token means what the line meant:

| File (owner) | Line | Token | Kind | Rewrite |
|---|---|---|---|---|
| af_lib/init.py (F-005) | 695, 697 | `bin/af missing`, `bin/af not executable` | self-verify messages | `missing: bin/af`, `not executable: bin/af` (tests/test_init.py pins the second) |
| agents/verifier.md (F-011) | 81 | `` `af retro` `` | descriptive ("…`af retro`'s unwatched list…") | `` `/af:retro` `` — a real dead reference: no such subcommand exists |
| bin/af (F-002) | 6 | `# bin/af lives in` | comment | `# this file sits in <repo>/bin; <repo> holds af_lib` |
| docs/adoption.md (F-005) | 441 | line-start `af block, then rerun` | quoted error literal, wrapped | rejoin the literal onto line 440 so no line starts with `af block` |
| docs/adoption.md (F-005) | 521 | `` `af retro` `` | descriptive ("…exactly `af retro`'s definition…") | `` `/af:retro` `` |
| docs/hooks.md (F-006) + hooks/session_start.sh (F-006) | 77, 13 | `bin/af exited nonzero` | the hook's user-visible hint | `the checker exited nonzero` (one literal, three homes: the script, its doc row, tests/test_hooks.py's `NONZERO`) |
| docs/lenses/security.md (F-023) | 19 | `vendor bin/af and af_lib/` | descriptive | `` vendor `bin/af` and `af_lib/` `` |
| docs/plugin.md (F-007) | 94 | `/af:auto-driven` | descriptive | `` `/af:auto`-driven `` |
| docs/workflow.md (F-021) | 303 | `` `af retro` `` | descriptive ("…the same condition `af retro` lists…") | `` `/af:retro` `` |

Docs that describe the check (docs/checks.md's row, cli's help) use angle-bracket placeholders
(`/af:<name>`, `` `af <word>` ``): `<` is outside both character classes, so the description
can never be its own finding. No scanned file may carry a literal dead example — the check's
own documentation is scanned, which is the proof the rule has no exceptions.

### 2. R8 — `budget_raise` (af_lib/gate.py, F-003 co-change)

Constants: `CHECKS_PY = "af_lib/checks.py"`; the wall's path is `init.CI_PATH`
(`".github/workflows/ci.yml"`, already imported from `af_lib.init` by gate.py's footprint
line — no second home); `_MAX_RE = re.compile(r"^(MAX_[A-Z_]+)\s*=\s*([^#]*?)\s*(?:#.*)?$",
re.M)` — the value is the text up to an optional trailing comment, trimmed, so a comment edit
on a budget line is not a raise.

`budget_changes(base_text, head_text) -> list[(name, old, new)]` — pure: `_MAX_RE.findall`
on each side into dicts; one tuple per name in `base ∪ head` whose value differs — changed,
added, or removed (`None` for a missing side; a removed or new budget is as much a decision
as a raised one). Values compare as trimmed text: `3610` vs `3720`; a constant rewritten as
an expression compares unequal to its literal and that is a finding the human reads. A value
changed and changed back inside the range compares equal and is no finding.

`_budget_raise(base_text, head_text, wall_touched, log_grew, adopter) -> list[Finding]` —
pure over its inputs:

- when `log_grew` → `[]`. Notes growth never satisfies R8: budgets and the wall are
  repo-level decisions, so `decisions` is not consulted.
- when not `adopter`: one finding per `budget_changes` tuple —
  `budget_raise: af_lib/checks.py: MAX_LOC changed (3610 -> 3720) without a
  product/decisions/LOG.md addition in the same range` (`absent` stands in for `None`). In
  adopter mode the vendored `MAX_*` values enforce nothing (budgets stand down there), so an
  `af init --upgrade` that moves a `MAX_*` line is not the adopter's decision and the leg
  stands down with them — the ci.yml leg does not: the wall is every repo's wall.
- when `wall_touched`: one finding `budget_raise: .github/workflows/ci.yml: the CI wall
  changed without a product/decisions/LOG.md addition in the same range`.

`run_gate` supplies the inputs: `base` and `head` are the resolved pair `_resolve_range`
already returns — `base` IS `git merge-base BASE HEAD`, so main's own later budget moves
never leak into a branch's range and a branch's raise is never masked by main (one test case
advances the base branch after the fork to pin this); the two texts are `git show
<rev>:af_lib/checks.py` when `_exists_at`, else `""` (a file absent at base — a first adoption
— yields `absent -> X` per constant unless the LOG grew, and in a genuine adoption the LOG is
seeded in the same range and `adopter` is true anyway); `wall_touched` is
`init.CI_PATH ∈ added | modified | deleted | renames.keys() | renames.values()` — a
renamed-away ci.yml is a touched wall (the gate's `-M100%` would otherwise hide it, and R6's
own honest limit names PR-side ci.yml neutering); `log_grew` is `_log_grew(root, base, head)`
computed once and bound to a name (today it is folded into `decisions`; one git read, not
two); `adopter` is the boolean check 2 already computes (valid baseline that existed at the
base or a genuine adoption — not self-grantable), so the leg runs as check 2b, right after
reverse ownership. Accepted and named: a PR that rebinds a budget in a form `_MAX_RE` does
not see (`MAX_LOC: int = 9000`, `MAX_LOC += 1`, an indented reassignment) passes R8 — the
merging human reads the checks.py diff, and `test_budget_checks` reads the constants; the
exact-shape regex is the price of a leg with no parser. Discovery phase: the gate is `trace`
alone and R8 does not run there (the framework repo is never in discovery; an adopter in
discovery has no budgets to raise) — asserted. Adopter cost, stated: an adopter who edits
their own ci.yml writes one LOG line in that PR — the same demand `wip_limit` already makes of
any af.json edit.

Co-change: F-003 owns gate.py, tests/test_gate.py and docs/gates.md; all three are touched
(gates.md gains the `budget_raise` row and one sentence under "Decisions-line addition": the
budget-raise leg counts LOG growth only). F-003's feature file gets a dated `[Discovered]`
"Coordinated F-002 edit" line in Commit 4. CI activation: ci.yml already runs the gate on
every PR (`./bin/af check --all --strict --gate "origin/${{ github.base_ref }}...${{
github.event.pull_request.head.sha }}"`) and re-gates the full pushed range on main
(`--gate "${BASE}...HEAD"`); `tests/test_cli.py::test_modes_and_ci_workflow` already asserts
both lines, so R8 lives in CI the day it lands, not only in local hooks.

### 3. R9 — derived counts (docs/plugin.md + tests/test_plugin.py, F-007 co-change; CLAUDE.md + tests/test_checks.py)

docs/plugin.md's bundle table becomes a roster, names only:

```
| Surface | Roster (pinned to the repo by tests/test_plugin.py::test_bundle_roster_derived) |
| Commands | `/af:auto`, `/af:build`, `/af:done`, `/af:groom`, `/af:init`, `/af:kickoff`, `/af:plan`, `/af:retro`, `/af:spec` |
| Agents | `advocate`, `auto-reviewer`, `critic`, `specialist`, `verifier` |
| Skills | `completing`, `implementing`, `kickoff`, `planning`, `spec-writing` |
| Hooks | `SessionStart` → `session_start.sh`, `PreToolUse` → `pretool_guard.sh` |
```

The "As of F-023 (2026-10-03)" header, every count, and every "at budget (≤N)" literal go. The
prose sentence "Budgets are CI-enforced by af check (commands ≤12, skills ≤8, hook entries
≤2)" loses its numbers: "Budgets are CI-enforced by `af check`; the limits live in
`af_lib/checks.py`'s `MAX_*` constants and are restated only on CLAUDE.md's pinned Budgets
line." Line 75's "The 2 hooks are registered ONLY through the plugin" becomes "The hooks are
registered ONLY through the plugin" (the survey's third count, same doc). The agents sentence
keeps "no cap exists" (F-007 C7 precedent) without a count. Alternative weighed and refused:
a pointer-only row ("the files under `commands/`") with no names at all — cheaper to keep
true, but R9's must: says "lists names only", and a names-only roster is the zero-token
answer to "what does the plugin bundle" that VISION promises a human reading a plain file;
the pin is what keeps it honest.

`test_bundle_roster_derived` (test_plugin.py): parse the four rows out of docs/plugin.md by
their first cell, collect the backticked names, and assert per row against the repo —
Commands: `{"/af:" + p.stem for p in (REPO/"commands").glob("*.md")}`; Agents:
`{p.stem for p in (REPO/"agents").glob("*.md")}`; Skills: `{p.parent.name for p in
(REPO/"skills").glob("*/SKILL.md")}`; Hooks: the set of `(event, basename)` pairs of every
`"type": "command"` entry in hooks/hooks.json (the walk `test_dogfood_single_hook_registration`
already does, lifted into a module helper `_hook_commands()` returning pairs, both tests
call it), whose length is the entry count. Each assertion message names the row. The row
parser is a function over text, so the red case runs on a string with one name renamed and
one event swapped. Agents stay census-reported with no cap.

CLAUDE.md's Budgets block (lines 34–36 today; CLAUDE.md measures 42 lines / 2913 bytes of
60 / 6144, so the ~70 longer header fits with room) becomes:

```
## Budgets (CI-enforced; a `MAX_*` change in af_lib/checks.py or a ci.yml edit without a LOG entry in the same range fails the gate)
CLAUDE.md ≤60 lines & ≤6KB · Claude Code hooks = 2 · skills ≤8 · commands ≤12 ·
custom LOC ≤3720 (af's built-in counter over bin/ af_lib/ .githooks/ hooks/, excl. tests) · features ≤25.
```

The header states R8's rule in one clause, both triggers, no false "either alone".
"(20 at v1.0)" is deleted — history lives in docs/checks.md's table and the LOG, and R9 pins
EVERY number on the line, so a historical literal would have to be allow-listed.

`test_claude_budgets_line_pinned` (test_checks.py): read the `## Budgets` heading line and
the two lines after it; the extractor is a fixed table of seven `(regex, constant)` pairs
matched anywhere in the two body lines —

```
(r"CLAUDE\.md ≤(\d+) lines", MAX_CLAUDE_LINES), (r"≤(\d+)KB", MAX_CLAUDE_BYTES // 1024),
(r"hooks = (\d+)", MAX_HOOKS), (r"skills ≤(\d+)", MAX_SKILLS), (r"commands ≤(\d+)", MAX_COMMANDS),
(r"custom LOC ≤(\d+)", MAX_LOC), (r"features ≤(\d+)", MAX_FEATURES)
```

— each must match exactly once and its group equal the constant (the assertion names the
pair); `MAX_CLAUDE_BYTES == 6 * 1024` (the KB spelling is only true at a multiple); and the
multiset of ALL integers in the two body lines equals the multiset of the seven expected values
(a stray historical number, or two numbers swapped, is the failure, by value). The heading line
must contain `MAX_*`, `ci.yml` and `LOG` (R8's "same rule in one clause" has a tripwire). Red
cases run the extractor on strings: a drifted `≤3610` names `custom LOC`; two numbers swapped
fail the pair check; a stray `(20 at v1.0)` fails the multiset check. docs/checks.md's budgets
table stops restating numbers at all (§4), so this node pins one doc, as R9 says.

### 4. docs/checks.md (F-002 docs)

- Checks table: a `dead_refs` row after `lenses` — the grammar in placeholders, the five
  finding texts, the index source, the symlink and control-character rules, the one literal
  exemption, the UTF-8 rule, scoping "repo-global, unscoped like budgets; skipped in adopter
  mode like budgets (both halves, and why)".
- Modes table: `--fast` row lists `dead_refs`; the `--gate` row's leg list gains "budget-raise
  co-change" and points at gates.md.
- Budgets section: one lead sentence — the `MAX_*` constants are the one home; CLAUDE.md's
  Budgets line restates them and `test_claude_budgets_line_pinned` holds it to the constants;
  a raise is `budget_raise`-gated. The table's `Limit` column names the constant
  (`MAX_CLAUDE_LINES` lines AND `MAX_CLAUDE_BYTES` bytes, `MAX_LOC`, `MAX_HOOKS`, …) instead
  of a number — one restatement fewer, no second pin. The custom LOC row's history prose
  records the raise by date and reason ("raised provisionally for the F-002 R7–R9 evolution,
  LOG 2026-10-19, tightened at its /af:done") with no number that could go stale at the
  tightening.
- Lenses row: the stale clause "`/af:plan` copies the plugin's starter and fills its specifics"
  becomes "`af init` seeds every starter and a missing one is restored by rerunning the plugin's
  `af init`; a freshly specced lens is legal until its plan fills the doc's specifics".
- Honest limit: dead_refs proves that named mechanisms exist, never that a reference is
  semantically right; the grammar is deliberately narrow (line start, backtick, quote, slash)
  so prose like "the af block" stays prose — a collision the grammar does catch is reworded.

### 5. Test fixtures (the verified blast radius: three files)

`check_dead_refs` reads the index, fail-closed, so a fixture that calls `run_checks` or
`bin/af check` must be a git repository. Measured in the throwaway copy: 17 tests fail
without this, 0 with it. The rule is stated in `mini_repo`'s docstring; a new non-repo fixture
fails loudly with the `git ls-files` error — the guard is the failure, by design (a file-lister
parameter with a fake lister would test nothing the pure `scan_file` seam does not already
cover).

- tests/test_checks.py `mini_repo`: after writing CLAUDE.md, `git init -q -b main` when
  `tmp_path/.git` does not exist (unborn HEAD, nothing staged — so `dead_refs` scans nothing
  there; the fixtures that test it stage their files explicitly). Every other test module
  imports this builder; re-inits with `-b main` elsewhere stay harmless.
- tests/test_status.py `repo()`: `git init -q -b <branch>` moves BEFORE `mini_repo` (two trunk
  tests pass a non-main branch, and `git init -b` on an existing repo ignores `-b`).
- tests/test_discovery.py line ~231: the `empty` fixture built by hand gets its `git init -q`.
  F-020/F-024 share the file; the F-024 Notes line of Commit 3 records it.
- The non-repo case of R7's node runs `bin/af` with `GIT_CEILING_DIRECTORIES=<tmp_path's
  parent>` in its environment, so a pytest basetemp inside some repository cannot turn the
  "no repository" case into a silent empty scan; the git-backed cases inherit the suite's
  environment as every existing git fixture does.

### 6. The governed LOC raise (Commit 1)

Prototype measurement: 3692 LOC with the candidate R7 + R8 code untrimmed; the prose rewrites
are LOC-neutral. `MAX_LOC` 3610 → 3720, provisional, tightened at `/af:done` to the measured
build total rounded up to the next multiple of 10 (the F-006 route: LOG 2026-10-18 raised,
2026-10-19 tightened; this plan takes 28 lines of margin over the prototype where F-006's
provisional took none and needed a second line). The LOG line names the measurement, the
margin, the tightening promise, and carries the tracked deletion list as queued work: the
2026-10-19 Ideas line ("Tracked deletion candidates (ANTIPATTERNS 12)…") by date, with its
routes — F-004 R6's `--verbose` per-record block (+8) → `/af:spec F-004`;
`hooks/pretool_guard.sh` category (e) → F-006 fix follow-up — and hands the next groom the
docs/CAPABILITIES.md stale counts and docs/spec-format.md's lenses clause. No further deletion
obligation is added to this PR. The human approves the number at the PR. Commit 1 changes
`MAX_LOC`, CLAUDE.md's line, docs/checks.md's row and the LOG together — the shape R8 will gate
from Commit 4 on; the PR's own CI run is R8's first live firing over a real raise (LOG grew →
green), and the verifier's scratch probe (§ Tests, R8) is the seen-red half.

### 7. Design it twice

- **Scan scope** — (A) the Ideas line's six named paths (CLAUDE.md, README.md, commands/,
  skills/, agents/, docs/) via a filesystem walk; (B) every tracked file outside `product/`
  and `tests/` via `git ls-files`. (B) chosen (the spec's decision): (A) would have missed
  `bin/af`'s comment, `hooks/session_start.sh`'s user-visible hint and `af_lib/init.py`'s
  self-verify strings — three of the eleven collisions — and `.gitignore`-blind walking would
  scan `.claude/worktrees/`. Cost of (B): one git call and the fixture rule of §5.
- **Registry** — (A) a `SUBCOMMANDS` tuple beside the parser; (B) a walk of the built parser.
  (B) chosen (the spec's "read from the built parser, never a hand list"): (A) is the mirror
  ANTIPATTERNS 6 forbids; it would have let `af retro` be "registered" by typo. Delivery of
  (B): callers pass the dict down (a late `cli` import inside checks.py was the first sketch —
  a cycle hidden in a function, rejected at review).
- **R8 home** — (A) a working-tree check in checks.py comparing `MAX_*` to a recorded value;
  (B) a gate leg over the range. (B) chosen (the spec names `--gate BASE...HEAD`): a budget
  raise is a diff property, and the LOG-growth evidence the gate already computes is exactly
  the co-change evidence R8 needs — one more leg, no new plumbing.
- **R9 mechanism** — (A) generate docs/plugin.md's table from the repo (a mirror file);
  (B) keep the doc human-written and pin it by test; (C) delete the names and point at the
  directories. (B) chosen: (A) is ANTIPATTERNS 6's hand-maintained mirror with a script
  attached; (C) is cheapest but R9's must: says "lists names only" and the roster is the
  human's zero-token answer (§3); a pin fails the day a name drifts and names the row.
- **Non-repo roots** — (A) `tracked()` returns `[]` when git reports no repository;
  (B) raise. (B) chosen: (A) is a silent skip of an enforcement check (ANTIPATTERNS 2, 7); the
  price is three fixture lines, measured.

### Lens self-report

- code-quality: files whose one-line job changes: 2 — checks.py gains an index reader
  (`tracked`) beside its pure checks (its job line, "deterministic checks behind af check",
  holds; the git read lands there because the check's input is the index, and the plan keeps
  it in one function with the decision pure in `scan_file`), and cli.py gains the parser
  introspection `subcommands()` (the parser tree is cli's; nowhere else could read it without
  importing cli). gate.py gains one leg, status.py passes one argument through — no job
  change. Facts with two homes after this plan: (1) the marker literal
  `<!-- /af:framework -->` (init.py's `FRAMEWORK_SPAN` regex and checks.py's `SPAN_CLOSE`) —
  named, deferred to the F-005 evolution Ideas line that already tracks the three-regex
  spread; (2) the five `dead_refs` finding texts restated in docs/checks.md as documentation —
  accepted restatements, pinned by behaviour tests not by a doc parse; files checked:
  af_lib/init.py, af_lib/checks.py, af_lib/gate.py (`init.CI_PATH` reused, no new ci.yml
  literal), tests/test_init.py, docs/checks.md. The budget values stay restated in prose on
  CLAUDE.md's line by design, pinned by R9; docs/checks.md stops restating them.
- security: trust-boundary crossings changed: 2 — (a) the checker reads every tracked file's
  bytes (PR content) as text; controls: symlinks never followed, control-character names a
  finding rendered through `repr`, strict UTF-8 decode, two linear regexes, nothing executed,
  adopter repos skipped, hostile input tested (non-UTF-8 file, a symlink out of the repo, a
  control-character name, a line of ten thousand tokens); (b) the gate regex-parses
  `af_lib/checks.py` at the PR-supplied head and the merge-base; control: a fixed-shape regex
  over two blobs, result a value comparison, nothing executed. New destination for PR-derived
  text: `dead_refs` finding lines reach the SessionStart hook's context through `af status`
  (readers: the agent and the human; sensitivity: path, line number, and a `[a-z0-9-]`/`[a-z-]`
  token capture or a decode reason) — controls already there: `status._line` strips control
  characters from every finding fragment, the dashboard shows the count and at most three
  lines, and the hook payload is capped at 8000 characters with a visible marker. Operations
  added: `anyone who can run af check` may invoke both — a decision, safe because both read
  only and write nothing. Denial of service: trigger = any author of a tracked file; cost =
  O(total tracked bytes) per run; no numeric ceiling — accepted: the scan runs in the
  framework repo only (adopters skipped), every tracked addition is human-reviewed at merge,
  and a per-file ceiling would be one more number to raise. Threats accepted without a
  control, two: a PR that raises a `MAX_*` value and adds any one non-whitespace LOG line
  passes R8 (content truth of the line is the merging human's, as for every decisions-evidence
  rule the gate already has); a `MAX_*` rebound in a shape `_MAX_RE` does not read passes R8
  (the human reads the checks.py diff; `test_budget_checks` reads the constants).
- simplicity: new moving parts, counted honestly: 2 checks (`dead_refs`, `budget_raise`),
  4 functions beside them (`scan_file`, `tracked`, `cli.subcommands`, `budget_changes`),
  1 shared predicate (`adopter_mode`, a move), 1 pass-through parameter (`verbs`), 3 pin or
  behaviour tests, 1 fixture rule (git repos) — 12, above three. Refusals, each with its
  sentence: `scan_file` and `budget_changes` exist so every decision runs on strings (the
  testing and code-quality lenses' seam question; the alternative is git-backed tests for every
  branch, refused); `tracked` is the one git read and cannot be inlined without fusing I/O and
  decision; `cli.subcommands` is the parser walk the spec mandates over a hand list;
  `adopter_mode` is the only way two checks share one predicate without a copy; `verbs` is the
  price of no checks→cli import; the fixture rule is the price of fail-closed (§7). What the
  plan deletes or replaces: docs/plugin.md's hand-maintained counts, its "at budget" literals,
  its numeric prose and its "The 2 hooks"; CLAUDE.md's "(20 at v1.0)"; docs/checks.md's
  numeric Limit column (constant names instead) and its stale lenses clause; three dead `af
  retro` references. Cheaper alternatives considered and refused: a hand list of subcommands,
  a pointer-only roster, a numeric-ceiling-free DoS acceptance over a ceiling (§7, §3, security
  line).
- testing: must: lines whose test covers only the happy path: 0 — R7's node runs every finding
  text, the exemption, the UTF-8 branch, the symlink and control-character branches, the
  adopter skip and the git-failure exit; R8's node runs value change, add, remove, comment-only
  edit, change-and-revert, file absent at base, ci.yml edit, rename and delete, Notes-only
  growth, whitespace LOG growth, adopter stand-down of the `MAX_*` leg only, the discovery skip
  and a moved base; R9's nodes run a drifted name, a swapped event, a drifted number, two
  swapped numbers and a stray number. The one named boundary without a test: none — the
  empty-index boundary (fresh `git init`, zero tracked files, zero findings) is asserted inside
  R7's node, and the wrong-root boundary is `check_nonempty`'s existing test.

## Tests

Each node names the breaks it is seen red against (the implementer runs the suite with each
mutation before the fix lands — recorded in the PR body as the pre-commit seen-red evidence).

- **R7 `tests/test_checks.py::test_dead_refs`** — one node (R7's `test:` names it) in two
  sections. Section 1, table-driven over the pure `scan_file(path, data, commands, verbs)`
  with `commands={"plan","spec"}` and `verbs={"check":{}, "status":{}, "spec":{"new":{},
  "lenses":{}}}`, each row `(text, expected finding messages)`: `/af:nope` → `line 1:
  /af:nope names no commands/nope.md`; `/af:plan` → none; `<!-- /af:framework -->` on its own
  line and inside a regex-shaped string → none, while `<!--  /af:framework -->` (two spaces)
  → a finding (the literal, not a pattern); `` `af retro` `` → the unregistered-subcommand
  text; `` `af spec nope` `` → the sub-subcommand text; `` `af spec` backend `` and `bin/af
  status manually` → none; `"af check"` after a quote and `./bin/af spec new` after a slash
  → none (matched and registered), `naf check` and `- af check` → none (not matched: proven by
  `naf nope` and `- af nope` also yielding none); bytes `\xff\xfe` → exactly `not UTF-8 (…)`
  and nothing else; `verbs={}` → `` `af check` `` is a finding (nothing registered is loud); a
  line of 10 000 `/af:nope` tokens → exactly 10 000 findings (a hostile input bounded by
  count, no clock). Section 2, git-backed, one `mini_repo` with staged files: a token in
  `product/plans/p.md` and in `tests/t.py` is ignored; an unstaged file is not scanned; a
  tracked path deleted from the working tree is skipped; a tracked symlink to a file OUTSIDE
  the fixture containing `/af:nope` yields no finding; a tracked file whose name contains
  `\x1b` yields `path contains control characters` with the `repr` name and is not read; a
  valid `product/baseline.json` → `[]` while a garbage one leaves the findings standing;
  wiring: `run_checks(mode="fast", verbs=…)` surfaces a `dead_refs` finding, `--changed`
  scoping does not hide it, and a fresh `git init` with nothing staged yields none; a non-repo
  directory with `GIT_CEILING_DIRECTORIES` set → `bin/af check` exits 1 with `git ls-files` on
  stderr; `cli.subcommands()` returns `spec` and `backlog` with their verbs and
  `{"check","init","status"}` mapped to empty dicts. Seen red against, one per branch: the
  exemption comparison dropped (marker findings appear); the second-word branch inverted
  (`af spec new` reported); the `DEAD_REFS_EXEMPT` test dropped (the product/ token reported);
  the decode error swallowed (the `\xff` case yields nothing); the symlink skip dropped (the
  outside token reported); the control-character branch dropped (the name is read and echoed
  raw). Cannot assert: that every future prose collision is reworded rather than exempted —
  the verifier reads the diff for new allow-lists.
- **R8 `tests/test_gate.py::test_budget_raise_co_change`** — Section 1 on strings through
  `budget_changes`: `MAX_LOC = 100` → `120` gives `("MAX_LOC","100","120")`; `MAX_LOC = 100
  # note` vs `MAX_LOC = 100` gives nothing (comment stripped); `MAX_SKILLS = 8` added gives
  `("MAX_SKILLS", None, "8")`; `MAX_HOOKS` removed gives `("MAX_HOOKS","2",None)`; an
  indented or annotated rebinding gives nothing (the named accepted threat, pinned so a
  widening is deliberate); base text `""` gives one `None`-old tuple per constant. Section 2
  on a `grepo` fixture with `af_lib/checks.py` (`MAX_LOC = 100`, `MAX_HOOKS = 2`), a ci.yml
  and a LOG, branches off `base`: `MAX_LOC` → 120 without LOG → exactly one `budget_raise`
  finding on `af_lib/checks.py` with `MAX_LOC changed (100 -> 120)`; the same plus one LOG
  line → none; the same plus Notes-only growth of a feature file → the finding stands; a
  whitespace-only LOG touch → stands; a non-`MAX_` line edited → none; changed to 120 and
  back to 100 in two commits → none; ci.yml edited, deleted, and pure-renamed → the wall
  finding each time; base branch advanced with its own `MAX_LOC` change after the fork →
  the feature range (`main...branch`) reports nothing (merge-base semantics); a valid baseline
  that existed at base plus a `MAX_LOC` change → none, while the same range with a ci.yml
  edit → the wall finding (adopter stands the `MAX_*` leg down only); `product/af.json` with
  `"phase": "discovery"` → no `budget_raise` at all; the CLI path `bin/af check --gate
  base...b` exits 1 with `budget_raise:` on stdout. Seen red against: `_budget_raise` reading
  `decisions` instead of `log_grew` (the Notes-only case goes green); the `adopter` guard
  applied to the wall leg too (the adopter ci.yml case goes green); the rename union dropped.
  Cannot assert: that the LOG line says anything true.
- **R9 `tests/test_plugin.py::test_bundle_roster_derived`** — the real docs/plugin.md rows
  against the repo as §3 states; red cases on strings: one backticked name renamed names its
  row; one hook event swapped names the Hooks row.
  **`tests/test_checks.py::test_claude_budgets_line_pinned`** — the real CLAUDE.md against the
  constants and the heading tripwire; red cases on strings as §3 lists (drifted number, two
  swapped, a stray number, a heading without `ci.yml`). Cannot assert: that the numbers are
  good budgets — LOG and the human own that.
- **R4 `tests/test_checks.py::test_budget_checks`** — unchanged node, still reads the
  constants; the LOC boundary case follows `MAX_LOC` automatically.
- **R5 `tests/test_cli.py::test_modes_and_ci_workflow`** — unchanged assertions (they already
  pin the `--gate` lines CI runs); the `red` fixture now runs inside a repo (§5) and `--help`
  additionally asserts `dead refs` in the `--fast` line.
- **R7 in adopters, end to end** — `tests/test_cli.py::test_init_subcommand_smoke`, unchanged:
  `af init` into a fresh repo, whose self-verify runs the vendored `af check --fast` (now with
  `dead_refs`) and exits 1 on any finding; green = an adopter stays green.
- **R2/R1/R3/R6** — unchanged nodes; R6 manual, re-verified from the PR's CI run.
- Fixture tripwire: every existing node runs on git-repo fixtures (§5); a new non-repo fixture
  that calls `run_checks` fails loudly with the `git ls-files` error — the boundary is the
  test suite itself.

## Commits

Branch `worktree-f-002-checker-ci-wall`; one feature, one PR; status stays `shipped`
throughout; the verifier's review and the LOC tightening land at `/af:done` as in F-006.
Intermediate states, named: R7–R9's `test:` nodes do not exist until Commits 3–5, so `af
check --all` (CI's mode, and `/af:done`'s) is red on the branch until Commit 5 — the
pre-commit and pre-push hooks run `--fast --changed` and stay green, so every commit and push
below goes through the hooks unwaived; CI judges the PR head only.

0. **Spec amendment** (1 file): `product/features/F-002-checker-ci-wall.md` — R7's must: text
   gains the adopter-mode clause of §1 (both halves, the reason); R8's must: gains "changed,
   added or removed" for a `MAX_*` value, "touched, renamed or deleted" for ci.yml, and the
   adopter stand-down of the `MAX_*` leg alone; one dated `[Discovered]` line records that the
   planner proposed all three at plan time for the human's approval at the PR
   (`shipped_requirements` is satisfied by the Notes growth).
1. **Governed LOC raise** (4 files): `af_lib/checks.py` `MAX_LOC = 3720`; CLAUDE.md's Budgets
   block as §3 (header clause, number, "(20 at v1.0)" deleted); docs/checks.md's custom LOC
   row and Limit column (§4); `product/decisions/LOG.md` line (measurement, margin, tightening
   promise, deletion list as queued work with routes, the two groom hand-offs). This is the
   raise R8 gates from Commit 4 on.
2a. **Prose rewrites, docs** (8 files): agents/verifier.md, docs/adoption.md (two sites),
   docs/hooks.md, docs/lenses/security.md, docs/plugin.md (line 94 only), docs/workflow.md —
   plus dated Notes lines in F-005 and F-006, whose user-visible strings change in 2b (F-011
   and F-021 get no Notes line: a one-word rewrite of descriptive prose, evidenced by the
   `Sync-Waived` trailers below — no gate leg asks for more; F-007's and F-023's lines ride
   Commits 5 and 3 where their files change more).
2b. **Prose rewrites, code strings** (5 files): af_lib/init.py (two strings), bin/af
   (comment), hooks/session_start.sh (the hint), tests/test_init.py and tests/test_hooks.py
   (the pinned literals). Trailers: none needed — F-005 and F-006 each have code, tests and
   docs touched across 2a/2b (co-change is judged on the range).
3. **R7** (10 files): af_lib/checks.py (constants, `adopter_mode`, `scan_file`, `tracked`,
   `check_dead_refs`, `run_checks`'s `verbs`), af_lib/cli.py (`subcommands`, `verbs` passed,
   help string), af_lib/status.py (import + two `verbs=` arguments), tests/test_checks.py
   (`mini_repo` git init, `test_dead_refs`), tests/test_status.py and tests/test_discovery.py
   (§5 fixture lines), docs/checks.md (dead_refs row, --fast row, lenses clause, honest
   limit), F-023, F-024 and F-004 feature files (dated coordinated-edit lines). Local
   `./bin/af check --fast` is green at this commit because 2a/2b precede it. Seen-red evidence
   for the PR body: Commit 3's code applied uncommitted onto COMMIT 1's tree (b47c58b plus the
   raise — every collision still present) must print exactly the eleven findings of §1's table,
   matched by path and line; the implementer records that output, then the clean run at
   Commit 3. Trailers: `Sync-Waived: F-023 tests: dead_refs lands beside check_lenses in
   checks.py; no lens behaviour changes`, `Sync-Waived: F-021 tests: cli.subcommands reads
   the parser; no kickoff path changes`, `Sync-Waived: F-004 docs: status passes the parser
   registry through; no rendered line changes`.
4. **R8** (5 files): af_lib/gate.py, tests/test_gate.py, docs/gates.md (row + sentence),
   docs/checks.md (--gate row), F-003 feature file (dated line). F-003's code, tests and docs
   all touched — no trailer.
5. **R9** (4 files): docs/plugin.md (table, prose, line 75), tests/test_plugin.py
   (`_hook_commands`, `test_bundle_roster_derived`), tests/test_checks.py
   (`test_claude_budgets_line_pinned`), F-007 feature file (dated line). Trailer:
   `Sync-Waived: F-011 tests: one token reworded in agents/verifier.md (Commit 2a)` rides this
   last content commit so the range carries it.
6. **`/af:done`** (the completing route, not this plan's commits): `./bin/af check --all
   --strict --gate origin/main...HEAD` green; the verifier's probes — (R7) a scratch commit
   adding `/af:nope` to README.md turns `./bin/af check --fast` red with the pinned text;
   (R8) a scratch commit bumping `MAX_LOC` without a LOG line turns `./bin/af check --gate
   HEAD~1...HEAD` red with `budget_raise:` — then `MAX_LOC` tightened to the measured total
   rounded up to the next multiple of 10 (LOG line, CLAUDE.md), the acceptance review
   rewritten for R1–R9 at that head, no flip. No activation checkpoint beyond this: R7–R9 add
   no session-loaded surface; their activation is the CI wall R6 already proved fires — the
   `--all --strict --gate` steps ci.yml runs on every PR and push, exercised by this PR's own
   run.

## Review

**Round 1** (2026-10-19; panel: critic and advocate on opus, security on opus, code-quality,
simplicity and testing on sonnet — fresh context, the five inputs plus each specialist's lens
doc). Verdicts: critic `shippable-once-fixed` (C1–C12: five major, seven minor, no blocker);
advocate `qualified yes` (A1–A10 with a ten-item PROTECT SET); code-quality
`shippable-once-fixed` (code-quality-1..6: two major); security `shippable-once-fixed`
(security-1..6: two major); simplicity `shippable-once-fixed` (simplicity-1..6: three major);
testing `shippable-once-fixed` (testing-1..6: two major). 46 findings, 0 blockers, 0 contested
(no suggested fix is forbidden by another reviewer's finding or the protect set; the two
overlapping treatments of the docs/checks.md numbers — pin them or delete them — are both
inside the protect set and the planner chose deletion). Synthesis under "accept findings,
judge fixes, preserve intent — every accepted fix states what it replaces or defers"; every
accepted disposition names the section it was applied in. Result: **converged** — every
verdict in its accepting set, no blocker raised, disposed or open.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 / A1 | major — R7 seen-red evidence staged on Commit 2b's tree, where the collisions are already reworded | accepted — § Commits 3: the baseline is Commit 1's tree; expected output = the eleven findings of §1's table by path and line, then the clean run |
| C2 | major — R8 does not pin which `base` `_budgets_at` reads | accepted — §2: `base` is the merge-base `_resolve_range` already returns, named; one moved-base test case (§ Tests R8) |
| C3 | major — adopter stand-down rests on an unshown assumption; only the `/af:` half is justified; no end-to-end adopter proof | accepted — §1 step 1: both halves named with reasons; the stand-down key is the one budgets use and `af init` writes it (init.py ~358, `--graduate` mints it); the end-to-end proof is the existing `test_init_subcommand_smoke` (self-verify runs the vendored `af check --fast`), passed in the throwaway copy; cited in § Tests |
| C4 | major — R9's universal claim backed by no survey | accepted — survey run (preamble) and its results placed: plugin.md line 75 fixed in §3; CAPABILITIES.md's two stale counts and the five limit restatements named in Scope with the reading of R9's colon-scoped must; the groom hand-off rides Commit 1's LOG line. R9's text is not amended: the plan reads it as written |
| C5 | major — plan claims CI fires R8 without showing ci.yml runs `--gate` | accepted in part — the premise is false (ci.yml runs `--gate` on PRs and pushes, and R5's node already asserts both lines): §2 now quotes the steps and names the test; no new test node, no CI-side scratch PR |
| C6 | minor — new CLAUDE.md heading misstates R8 ("either alone") and omits ci.yml | accepted — §3 heading reworded with both triggers; the pin test gains a heading tripwire (`MAX_*`, `ci.yml`, `LOG`) |
| C7 / A7 / testing-1 | minor / — / major — the Budgets-line extractor rule contradicts its own expected keys | accepted — §3: seven `(regex, constant)` pairs, each matched exactly once, plus the integer-multiset check; red cases include two numbers swapped |
| C8 | minor — planner readings beyond the spec handled inconsistently (R8 add/remove; docs/checks.md Limit pin) | accepted — the R8 reading (add/remove, rename/delete, adopter stand-down) joins Commit 0's amendment; the docs/checks.md Limit pin is dropped (see A5/simplicity-3) |
| C9 | minor — a rewrite may replace a dead reference with an unreachable instruction | accepted — §1's table gains a Kind column; all nine sites are descriptive prose or messages, none an instruction |
| C10 / testing-5 | minor — non-repo test depends on host layout; git env leakage | accepted in part — §5: the non-repo case sets `GIT_CEILING_DIRECTORIES`; a toplevel probe inside `tracked()` rejected (one more git call per run for a case `check_nonempty` and the hooks' `cd` already cover); a suite-wide env scrub rejected (the suite is never run under a git hook here; existing git fixtures inherit the environment unchanged) |
| C11 | minor — hand-maintained facts survive: the provisional number in checks.md prose; hook events unpinned | accepted — §4: the history prose carries date and reason, no number; §3: the Hooks row pins `(event, basename)` pairs |
| C12 | minor — intermediate commit states unnamed; Commit 2a count wrong | accepted — § Commits preamble names the red `--all` window and the green `--fast --changed` hooks; 2a counted as 8 files (two Notes lines dropped per A8) |
| A2 | — R8's `MAX_*` leg should stand down in adopter mode; ci.yml leg stays | accepted — §2: `adopter` from check 2 gates the `MAX_*` leg only (not self-grantable, reuses the existing boolean); joins Commit 0's amendment; replaces the adopter-cost paragraph's `af init --upgrade` clause |
| A3 | — the `check_budgets` lift is a move, not a deletion | accepted — §1 and the simplicity self-report report it as a shared predicate, net ≈0 |
| A4 | — tracked deletions acceptable only as routed queue items | accepted — §6: the LOG line names the 2026-10-19 Ideas line by date with its routes; no further deletion obligation |
| A5 / simplicity-3 | — / major — the docs/checks.md Limit pin protects a third restatement; delete the numbers instead | accepted — §4: the Limit column names the constants; the second half of `test_claude_budgets_line_pinned` is deleted; CLAUDE.md stays the single pinned restatement. Replaces the plan's beyond-R9 extension |
| A6 | — CLAUDE.md byte headroom unmeasured | accepted — §3: 42 lines / 2913 bytes of 60 / 6144 today; the longer heading fits |
| A8 | — Notes lines for one-word rewrites look like ceremony | accepted — § Commits 2a: F-011 and F-021 lose their Notes lines (no gate leg demands them; the trailers are the evidence); F-005 and F-006 keep theirs (user-visible strings change) |
| A9 | — protect: never loosen fail-closed for non-repo roots | accepted as binding — §7 (B) stands; code-quality-6's lister injection rejected on this ground |
| A10 | — the adopter-mode skip is a justified spec amendment; do not widen it | accepted as binding — no allow-list, no configuration; §1 step 1 |
| code-quality-1 | major — checks.py imports cli inside a function: a cycle papered over, no seam | accepted — §1: `verbs` is passed down; `cmd_check` and `status.derive` call `cli.subcommands()`; checks.py never imports cli. Adds the status.py touch (F-004) and its `Sync-Waived: F-004 docs` trailer (§ Commits 3) |
| code-quality-2 | major — R8 decision and git I/O share a function | accepted — §2: pure `budget_changes(base_text, head_text)`; `_budget_raise` takes texts and booleans; `run_gate` does the reads; string-level cases in § Tests R8 |
| code-quality-3 | minor — read, decode and scan fused | accepted — §1: `scan_file(path, data: bytes, commands, verbs)` decodes and scans; the wrapper only walks and reads; the UTF-8 case runs on bytes |
| code-quality-4 / simplicity-6 | minor — `SPAN_CLOSE` offsets typed twice | accepted (code-quality-4's form) — §1: `SPAN_PRE = SPAN_CLOSE.index("/af:")`, slice derived from the constant; simplicity-6's strip-before-match rejected (loses the reported position) |
| code-quality-5 | minor — `CI_YML` a second home; finding texts restated in docs unpinned | accepted in part — §2: `init.CI_PATH` reused, no new literal; the five finding texts named as accepted documentation restatements in the code-quality self-report, not doc-parsed (behaviour tests pin them) |
| code-quality-6 | minor — the git-repo precondition is a rule fixture authors must know; inject a lister | rejected with reason — the pure `scan_file` seam already runs every grammar branch without git; a fake lister would test the wrapper's loop and nothing else; the precondition is documented in `mini_repo` and fails loudly (A9) |
| security-1 | major — symlinks followed out of the repo | accepted — §1 step 2: `is_symlink()` skipped before any read; hostile fixture in § Tests R7 |
| security-2 | major — crossings undercounted; `af status` destination unnamed | accepted — security self-report rewritten: two crossings, the SessionStart destination with its readers, sensitivity and the existing controls (`status._line`, three-line cap, 8000-char payload cap), the "anyone who can run af check" decision |
| security-3 | minor — non-literal `MAX_*` rebinding bypasses R8 | accepted as a named accepted threat — §2 and the self-report; the pinned string case in § Tests R8 makes any widening deliberate; a line-diff widening rejected (a parser-free leg is the design) |
| security-4 | minor — DoS trigger and bound unnamed | accepted as a named acceptance — security self-report: trigger, cost, no ceiling and why; Scope lists the ceiling as out |
| security-5 | minor — one planted baseline.json disables two checks | accepted as a named acceptance — §1: the gate already flags the addition (`reverse_ownership: baseline.json cannot be introduced…`), a visible footprint change |
| security-6 | minor — raw tracked path in finding text can spoof lines | accepted — §1 step 2: a control-character name is its own finding rendered through `repr`, the file unread; fixture in § Tests R7 |
| simplicity-1 | major — moving parts undercounted, so the above-three rule never fired | accepted — simplicity self-report recounts (12) with a refusal sentence per non-mandated part |
| simplicity-2 | major — the roster is a mirror with a test; pointer-only alternative unweighed | accepted — §3 and §7 weigh the pointer-only row and refuse it on R9's "lists names only" and the zero-token reader |
| simplicity-4 | minor — R8 adds/removes/renames beyond the spec's letter | accepted in part — kept with their reasons (a removed budget is a decision; a renamed ci.yml is R6's named neutering), folded into Commit 0's amendment (C8) rather than silently pinned |
| simplicity-5 | minor — raise with the deletion left for later; take the +8 here | rejected with reason — F-004 R6's block is shipped behaviour that needs `/af:spec F-004` first (its own Ideas line says so); the tightening at `/af:done` stands (§6); A4 binds |
| testing-2 | major — R8 boundaries uncovered (absent file, comment edit, discovery, change-and-revert) | accepted — §2: comment-tolerant `_MAX_RE`; § Tests R8 adds every named case; the testing self-report's "none" rewritten |
| testing-3 | minor — wall-clock timing assertion | accepted — § Tests R7: the hostile line asserts the exact finding count, no clock |
| testing-4 | minor — one monolithic git-backed node | accepted — § Tests R7: table-driven section over the pure `scan_file`, a short git-backed section, one node name as R7 requires |
| testing-6 | minor — seen-red mutations named for two branches only | accepted — § Tests R7: one named mutation per error path (exemption, second word, exempt dirs, decode, symlink, control characters); R8 gains two more |

outcome: converged (round 1)
