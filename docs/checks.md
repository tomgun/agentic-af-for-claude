---
summary: "af check — the deterministic wall: checks, modes, budgets, exit semantics"
---

# af check

`./bin/af check` runs the deterministic checks from the repo root. One severity:
every finding blocks (exit 1). No advisory tier, no warnings.
Its fail-soft counterpart, the derived `af status` dashboard, is specified in [status](status.md).
`bin/af` also carries the `af spec` subcommand group — the deterministic backend for
spec elicitation (ID minting, feature-file rendering, dated `[Discovered]` appends; F-008-owned)
and `af spec lenses [F-NNN]`, the one read path of a feature's effective lens set (F-023).

The wall is **phase-aware** (F-020, F-024). The repo's lifecycle phase is the optional
`"phase"` key of `product/af.json`, read by the one reader `af_lib.init.read_phase`: an
absent file or key is the formal phase (`"formal"` is never a valid value), `"discovery"`
is the prototype phase described in [adoption](adoption.md), `"graduating"` is the
hardening phase between the two ([adoption](adoption.md), "Graduating"), and anything
else — unparseable JSON, a non-object, an unknown value — is INVALID. The phase reshapes
which checks run, never how a check judges.

## Checks and status scoping

| Check | What it verifies | Scoping |
|---|---|---|
| `phase` | `product/af.json`, when present, parses as an object whose `phase` (if any) is `discovery` or `graduating` (`af_lib.init.PHASES`); an INVALID file is the finding `product/af.json: unparseable or unknown phase — fix the file` in **every** phase, after which the formal checks run unchanged — routed as the strict phase, never silently. In the **discovery phase** every `product/features/**/*.md`, parsed or not, is a finding naming that file and `./bin/af init --graduate` (specs begin at graduation); zero feature files is the healthy state and reports `ok (0 features, …)`. With `--gate` the discovery phase runs the `trace` check below in place of every formal gate leg. The **graduating phase** runs every formal check — the wall, the gate, `budgets` — exactly as the formal phase: a feature file is never a finding there, zero feature files is. Readers of the key: `af init --graduate` dispatches on it (the opening in discovery, the finish in graduating), `af spec new` and `af status` read it, and the gate validates its value (its af.json schema finding ends `and/or "phase" (discovery\|graduating)`) | repo-global; replaces the vacuous-gate half of `schema` in discovery |
| `trace` | discovery phase, `--gate` only (F-020 R12): a range that adds, modifies, renames or deletes any tracked path outside `product/`, `.github/`, `.claude/`, `.githooks/`, `bin/`, `af_lib/`, `CLAUDE.md` and `.gitignore` must also add or modify a `product/plans/YYYY-MM-DD-proto-<slug>.md` or `product/decisions/LOG.md` in the same range; otherwise one finding — `trace: <path>: untraced source change in discovery — …` — naming the first untraced path (sorted) and the two files that would satisfy it. Docs, tests, configs and lockfiles are source on purpose (landed = traced, no carve-outs to argue about); a non-proto file under `product/plans/` is no trace, nor is a deleted proto-plan; a pure rename counts its old path as a deletion, so `git mv src/x.py bin/x.py` is still a source change. The range (`BASE...HEAD` or `staged`, the index), the unborn-HEAD pass and the fail-closed error path are the plumbing — [gates](gates.md#discovery-phase-the-trace-check); its callers, the discovery pre-commit hook and CI step, are in [adoption](adoption.md) | discovery phase + `--gate`; the pure classifier is `af_lib.checks.untraced`, the range and index plumbing `af_lib.gate._trace` |
| `schema` | every `product/features/**/*.md` parses (parse errors are findings) and validates against [spec-format](spec-format.md); errors name path + field. In the formal phase zero feature files / missing `product/features` is itself a finding — the gate never passes vacuously | all files; the vacuous-gate check is repo-global |
| `duplicate_id` | feature IDs unique repo-wide | repo-global |
| `refs` | every `owns` glob matches ≥1 existing file (trailing `/` = the directory subtree); `owns.code+tests+docs` all empty is a finding | `in-progress` + `shipped` only; `backlog`/`retired` fully exempt (dead refs stay green — planning precedes code) |
| `lenses` | every slug of an active feature's **effective lens set** resolves to `docs/lenses/<slug>.md`. The effective set (`af_lib.checks.effective_lenses`, the one function; `./bin/af spec lenses [F-NNN]` prints it) is the project default set — `checks.DEFAULT_LENSES`, or `product/af.json`'s optional `lenses` list — for every feature whose `owns.code` is non-empty, plus the file's bare-slug additions, minus its `<slug>: off — <reason>` drops. Three finding texts: a missing doc is `F-NNN: lens '<slug>' (project default) has no docs/lenses/<slug>.md` (`(added)` for a bare-slug entry); a doc still carrying `<fill at the first /af:plan>` is `F-NNN: lens '<slug>' has unfilled ## Project specifics in docs/lenses/<slug>.md`; a doc that is not UTF-8 is `F-NNN: lens '<slug>': docs/lenses/<slug>.md is not readable as UTF-8`. An entry of neither shape, or a slug both added and dropped, is a `schema` finding at every status and the feature is skipped here (no path is joined from an unvalidated entry); an af.json `lenses` that is not a non-empty list of slugs (`null` = absent, as `wip_limit`) is one `lenses` finding on `product/af.json` per run and the defaults stand | `in-progress` + `shipped` only; `backlog`/`retired` exempt — `af init` seeds every starter and a missing one is restored by rerunning the plugin's `af init`; a freshly specced lens is legal until its plan fills the doc's specifics. `--changed`-scoped like `refs`: deleting a lens doc without touching the feature that names it surfaces in CI (unscoped), not at pre-commit |
| `models` | `product/af.json`'s optional `models` map, the model each spawned role runs on (F-023 R10, `af_lib.spec.validate_model_map`, the one validator the gate's af.json schema check also reads): an object whose keys are roles — `critic`, `advocate`, `specialist`, `verifier`, `implementer`, `fix`, `auto-reviewer`, `harvest`, `retro`, `research` (`af_lib.spec.MODEL_ROLES`, one per spawn-site kind) — or `specialist.<slug>` for one lens (a lens slug; a slug that names no lens doc is valid and unused), and whose values are single model-name tokens: letters, digits and `._:[]-`, at most 64 characters. Names themselves are not validated — the platform's agent tool enumerates its own names and refuses an unknown one at the call. Anything else — a non-object, an unknown key, a bad slug, an empty, whitespace, sentence-shaped or non-string value — is one finding `models: must be an object of <role> or specialist.<slug> → model name (roles: …; names match …) (got <offender>)` naming the first offender in key order, truncated at 40 characters. `null` = absent, and absent = the session model: an absent map, an absent key and `{}` each leave the role on it. A specialist resolves `specialist.<slug>` → `specialist` → the session model; every spawn site in the routers and skills carries one Model line naming its key, and a refused model is a stop naming the entry, never a retry without it. Honest label: whether a session passes the model is not checked — R12 is its one observed run; a new spawn site in a file the R11 test does not list is best-effort; a PR can change the models that review it — read a `models` diff BEFORE running /af:done on a contributor's branch, or run that /af:done with the base branch's `models` (the gate demands a decisions line beside any af.json change). Adopters add the key by hand; `af init` seeds none | repo-global, `--fast` and `--all`, every phase (discovery included); an unparseable or non-object file is the `phase` finding alone |
| `dead_refs` | every tracked file outside `product/` and `tests/` names only mechanisms that exist (F-002 R7). Each `/af:<name>` — the maximal `[a-z0-9-]` run after `/af:` — names an existing `commands/<name>.md`; each `af <word>` reference — `af` at line start or after a backtick, quote or slash, one space, a `[a-z][a-z-]*` word, plus the next such word when the first names a subcommand that has subparsers (`af spec`, `af backlog`) — is registered in `af_lib/cli.py`'s parser tree, read from the built parser (`af_lib.cli.subcommands`), never a hand list. Five finding texts: `line <n>: /af:<name> names no commands/<name>.md`; ``line <n>: `af <word>` is not a registered subcommand``; ``line <n>: `af <sub> <word>` is not a registered `af <sub>` subcommand``; `not UTF-8 (<reason> at byte <offset>)`, the file's only finding; `path contains control characters`, the path rendered through `repr` and the file never read. Files come from the index (`git ls-files`, never a walk — ignored trees such as worktrees are never read); a tracked symlink is never followed and a tracked path deleted from the working tree is skipped; outside a git repository the check is a fail-closed exit 1. The one exemption is F-005's managed-span closer `<!-- /af:framework -->` by exact literal (the opener carries no `/af:`); a prose collision is reworded, never allow-listed — this table describes the grammar in placeholders for that reason | repo-global, unscoped like `budgets` (`--changed` never narrows it); skipped in adopter mode like `budgets`, both halves — the `/af:<name>` half cannot resolve where the plugin's `commands/` is not beside the vendored checker, and the `af <word>` half would judge an adopter's prose the framework cannot reword; skipped in the discovery phase with `budgets` |
| `tests` | each requirement's `test:` command exits 0 — run from repo root as one argument vector (shlex-split, no shell, 300s timeout; timeout or an unrunnable command = failure). Shell operators (`;` `|` `&&` `||` `&` redirects, `$(…)`) are a finding and never execute. Honest label: requirement tests execute repository code by design, the same trust CI extends to `pytest tests/`; CI's token is read-only for that reason | `--all` mode only; `shipped` + `in-progress` features; never `backlog`/`retired`; `manual: true` requirements skipped |
| `budgets` | component budgets (table below) | repo-global |

## Modes

| Mode | Runs |
|---|---|
| `--fast` (default) | schema, duplicate_id, refs, lenses, models, dead_refs, budgets — no test execution, <2s |
| `--all` | fast set + requirement tests of `shipped` AND `in-progress` features |
| `--changed` | modifier on either mode: per-feature work (schema of feature files, refs, test execution) restricted to features whose feature file or `owns` globs intersect the changed set (`git diff --name-only origin/main...HEAD`, fallback `HEAD` diff, ∪ staged ∪ untracked). Repo-global checks always run |
| `--gate BASE...HEAD` | modifier on either mode: additionally runs the diff gate checks (co-change, reverse ownership, shipped protection, status-flip/wip rules, shipped-flip freshness, budget-raise co-change — a `MAX_*` change or a ci.yml edit needs a LOG entry, [gates](gates.md)) on the committed range. Gate semantics live in [gates](gates.md). In the discovery phase it runs the `trace` check instead (table above). A malformed or unresolvable range is a fail-closed exit 1 |
| `--strict` | modifier: with `--gate` it also blocks unowned tests and docs; without a range it adds no checks |

**In-progress tests run on every `--all` run** — hence on every CI run. Main is the
source of truth and main is always green; an in-progress feature on main must have
passing tests. Red TDD states live on branches, where only `--fast` applies.

## Budgets (exact semantics — one implementation, `af_lib/checks.py`)

**Adopter mode:** when `product/baseline.json` is schema-valid (exactly `{"commit": "<sha>"}` — a garbage file never disables anything, fail-closed), `budgets` returns no findings —
the budgets are this framework's own anti-accretion immune system, not limits imposed
on adopting repos. The framework repo has no baseline and keeps full strictness
(F-005 amendment 3b). Adoption wiring — hooks, CI, vendored `af` — is installed by
`af init`; see [adoption](adoption.md).

**Discovery phase:** `budgets` does not run at all — `run_checks` skips it while
`check_budgets` itself is unchanged. The framework repo never carries a phase key, and
discovery plus any feature file is red already (`phase` above), so the key cannot buy
budget relief for real work.

The `MAX_*` constants in `af_lib/checks.py` are the one home of every limit; CLAUDE.md's Budgets line restates them and `test_claude_budgets_line_pinned` holds it to the constants; a raise is `budget_raise`-gated (a `MAX_*` change needs a LOG entry in the same range).

| Budget | Limit | Definition |
|---|---|---|
| CLAUDE.md | `MAX_CLAUDE_LINES` lines AND `MAX_CLAUDE_BYTES` bytes | bytes on disk; missing CLAUDE.md is a finding |
| custom LOC | `MAX_LOC` | 3000 at v1.0, raised to 3300 for the F-004/F-006 dashboard evolutions (LOG 2026-09-26) and to 3400 for the F-005 adopter-docs evolution (LOG 2026-10-11) and to 3600, then 3620 (both provisional, the second when the build measured 3608) for the F-006 mini-dashboard evolution (LOG 2026-10-18, two lines), tightened at its /af:done to 3610 — the measured build total 3608 rounded up to the next multiple of 10 (LOG 2026-10-19). Raised provisionally to 3720 for the F-002 R7–R9 evolution (LOG 2026-10-19), tightened at its /af:done to 3710 — the measured build total 3707 rounded up to the next multiple of 10 (LOG 2026-10-20). Raised provisionally to 3780 for the F-010 R6–R7 evolution (LOG 2026-10-20), which measured 3774 and stood (LOG 2026-10-20). Raised provisionally to 3810 for the F-023 R10–R12 evolution (LOG 2026-10-21), which measured 3807 and stood (LOG 2026-10-21). Raised provisionally to 3960 for the F-005 R10–R13 status-bar evolution (LOG 2026-10-22), tightened at its /af:done. Built-in counter (not cloc — a gate must not depend on an optional external tool). Files under `bin/`, `af_lib/`, `.githooks/`, `hooks/` with `.py`/`.sh` extension, or a `#!` first line regardless of extension; a line counts if non-empty after `strip()` and not starting with `#`. Docstrings and trailing-comment lines count as code. `tests/` excluded by construction |
| Claude hooks | `MAX_HOOKS` | total `"type": "command"` entries across all events in `hooks/hooks.json`; 0 if the file is absent; unparseable JSON is a finding |
| skills | `MAX_SKILLS` | count of `skills/*/SKILL.md` |
| commands | `MAX_COMMANDS` | count of `commands/*.md` |
| features | `MAX_FEATURES` | count of `F-*.md` under `product/features/` (recursive); 20 at v1.0, raised for the v1.1 line (LOG 2026-09-14) |

## Exit semantics

| Outcome | Output | Exit |
|---|---|---|
| clean | `af check: ok (M features, mode)` | 0 |
| findings | one line per finding `check: path: message`, then `af check: N finding(s)` | 1 |
| internal error | one line on stderr | 1 — **fail-closed: enforcement code that crashes denies, it never allows** |

## The honest limit

The wall runs on every PR to main and every push to main. Merge-blocking branch
protection is deferred by decision while the repo is private on a free plan
(re-entry: repo goes public or plan upgrades) — until then, a red `wall` check is
merge-forbidden by convention, and the post-merge run on main still catches violations.

The gate proves linkage (specs parse, owned files exist, requirement tests pass)
and, from F-003 on, co-change. It does not prove content truth: whether the tests
genuinely test the `must:` and the docs tell the truth is owned by the verifier at
`/af:done` and by the human who accepts by merging. Known structural evasions —
enforcement code parked outside the counted dirs, hooks declared in
`.claude/settings.json` instead of `hooks/hooks.json` — are likewise review-owned:
the budget counter measures the pinned scope, reviewers own the intent.

`dead_refs` proves that a named mechanism exists, never that a reference to it is
semantically right. Its grammar is deliberately narrow (line start, backtick, quote,
slash) so prose like "the af block" stays prose; a collision the grammar does catch is
reworded, and whether a future collision was reworded rather than exempted is the
verifier's and the merging human's to read in the diff.
