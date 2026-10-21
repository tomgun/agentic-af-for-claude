# Plan: F-023 — Specialist lenses, evolution R10–R12 (the per-role model map in product/af.json)

Feature: `product/features/F-023-specialist-lenses.md` (R1–R12; effective lenses: code-quality,
security, simplicity, testing — all project defaults, every doc's specifics filled;
`platforms:` unset, so no domain doc loads). R1–R5 shipped 2026-09-26 under
`product/plans/F-023-plan-v1-shipped-2026-09-26.md`; R6–R9 re-verified shipped 2026-10-10
under `product/plans/F-023-plan-v2-shipped-2026-10-10.md` (renamed aside by this plan's
commit, the F-002/F-010 precedent); this plan changes R1–R9 nowhere. Founding context: the
human's rule 1 of LOG 2026-10-10 ("model choice is per project and changes over time, so the
plugin names no model; the next work item is an optional per-role model map in
product/af.json, absent = every subagent inherits the session model"), rules 2 and 3 of the
same entry, the human's 2026-10-17 instruction ("don't use fable for mundane tasks"), the
Ideas line marked `[human]` at the 2026-10-21 migration groom, and the four design choices of
2026-10-21 recorded in F-023's `[decision]` line. Plan-time measurements (2026-10-21, at
5cdc1ab): `af_lib/spec.py` holds `validate_lens_list`, the ONE validator of af.json's lens
key, read by `checks.project_defaults` and `gate._wip_limit`; `gate._wip_limit` restates
af.json's allowed key set (`{"wip_limit", "mode", "phase", "lenses"}`) and its schema
message; `checks.run_checks` wires `check_lenses` into `--fast` and treats `dead_refs` and
`budgets` as repo-global; `init.read_phase` returns `INVALID` for a non-object af.json, so a
`[]` file is already the `phase` finding; the gate's co-change leg lives in `af_lib/gate.py`
and is not part of `--fast --changed`, so no hook judges co-change per commit — the gate
judges the PR range; the routers and skills carry EIGHTEEN spawn sites across eleven files
(§ 4's table, the one authority; auto.md's router body spawns no per-feature subagent — its
description line is the only mention and the orchestrating session is the runner — so no
`auto` role exists); the pinning tests that read those files assert by
`pinned(text, marker)` (exactly ONE line per marker: `Verify command:`, `Lens review:`,
`At most 3 fix iterations`, `Worktree rule:`, `Worktree exit:`), by the fenced spawn
template's contents (`- ` input lines == 5, `docs/CODE_QUALITY.md` lines == 10 in the
implementing skill), by `STOP THE RUN` ≥ 5 in auto.md, and by substrings — so a Model line
that carries none of those markers, no `- ` prefix and no `docs/CODE_QUALITY.md` moves no
pin; `agents/*.md` carry no `model:` frontmatter (the platform's spawn parameter is the only
model input); Claude Code's Agent tool takes `model` as a closed enum (today `sonnet`,
`opus`, `haiku`, `fable`) and refuses an unknown value at the call, before any spawn — a
dated Notes line records it; custom LOC stands at 3774 of 3780.

## Goal

Model choice stops being a memory rule and becomes a committed, validated project setting.
`product/af.json` gains an optional `models` object — role → model name, with per-lens
specialist overrides — validated by one function in `af_lib/spec.py` that `af check --fast`
and the gate both read (R10), so a typo'd role, a sentence-shaped value or an empty one is
an exit code the day it is written. Every spawn site in the routers and skills names its
own key, where the model comes from and what the fallback is, in one line per site (R11),
and this repo's map is seeded with the human's rules so the next session needs no memory
(R11's seed). The plugin still names no model and checks no model vocabulary: which names
the platform accepts is the platform's truth, not the checker's. Whether a session passes
the model is prose + checkpoint (R12): a fresh session's /af:done panel is the first
observable run, and a refused model is a stop, never a silent retry without it.

## Scope

Covered: R10 (schema, validator, `--fast` finding, gate schema — its `test:` now runs the
gate node too), R11 (route text at every spawn site, the docs/checks.md row, the seeded
map), R12 (manual checkpoint, amended at plan time: a qualifying spawn is any specialist,
critic, advocate or implementer spawn after the seed, in a session started after the
routes commit that did not author the seed — the human's `/clear` + `/af:done F-023`).

NOT in scope, with where each lives:
- An `af spec models` printer or a Python resolver — refused (F-023 Notes 2026-10-21, § 6).
- Validating model NAMES — the platform's enum changes without the plugin; the Agent tool
  refuses an unknown name at the call (measured above), which is the right place; the
  route line says what to do then (§ 4). Stated in R10 and docs/checks.md's row.
- Per-adopter seeding by `af init` — an absent map means "session model everywhere", the
  safe default; adopters add the key by hand (docs/checks.md's row says how).
- A `default` key (simplicity-3) — the session model IS the default by rule 1; a project
  default would silently override the verifier's rule-2 default. Refused.
- Base-ref reading of the map on review routes (security-1's control) — refused for this
  repo: see the security self-report; the docs row warns adopters.
- A token-cost measurement per role — F-023 R9(c) did it once; the map is its consequence.
- Changing which roles exist — the vocabulary is the survey of today's spawn sites; a new
  spawn role lands with the feature that adds the spawn (its owner edits `MODEL_ROLES`);
  R11's test ties the vocabulary to the sites in both directions, so a vocabulary entry
  without a site, or a site key outside the vocabulary, is red (C11 bounded; a brand-new
  spawn in a file the test does not list stays best-effort, said in the docs row).

## Design

### 1. The validator and the vocabulary (af_lib/spec.py — R10)

- `AF_JSON_KEYS = ("wip_limit", "mode", "phase", "lenses", "models")` — the one home of
  af.json's allowed keys; `gate._wip_limit` reads it (code-quality-3; +1 line).
- `MODEL_ROLES = ("critic", "advocate", "specialist", "verifier", "implementer", "fix",
  "auto-reviewer", "harvest", "retro", "research")` — ten roles, one per spawn site kind — beside
  `LENS_SLUG_RE` — the one
  home of the role vocabulary; every message derives from it.
- `MODEL_NAME_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:\[\]-]{0,63}")` — the SHAPE of a
  model name (security-2, C7): no whitespace, no newline, no sentence; which names exist is
  still the platform's. It REPLACES the plain non-empty-string check (r2A8).
- `validate_model_map(value)` beside `validate_lens_list`: `None` when `value` is a dict
  whose every key is in `MODEL_ROLES` or is `specialist.<slug>` with
  `LENS_SLUG_RE.fullmatch(slug)` (so `specialist.` and `specialist.a.b` are bad keys), and
  whose every value is a `str` that `MODEL_NAME_RE.fullmatch`s; else the one message, BUILT from the constants (r2-code-quality-3): `f"models: must be an
  object of <role> or specialist.<slug> → model name (roles: {', '.join(MODEL_ROLES)}; names
  match {MODEL_NAME_RE.pattern}) (got {offender})"` where `offender` names the first offender
  in key order and is TRUNCATED (r2-security-3): a non-dict → `_short(repr(value))`; a bad key →
  `_short(repr(key))`; a bad value → `f"{key}: {_short(repr(value))}"`; `_short(t)` = `t` when
  `len(t) <= 40` else `t[:40] + '…'`. Worked literals (r2C8, r2-testing-2): `{"critic": 3}` →
  `(got critic: 3)`; `{"critic": ""}` → `(got critic: '')`; `{"critic": None}` → `(got
  critic: None)`; `{"critic": "opus\n"}` → `(got critic: 'opus\\n')`; `{"judge": "x"}` → `(got
  'judge')`; a 60-character key → its repr cut at 40 plus `…`. `{}` is valid — an empty map
  means what an absent one means.
- `null`: the key present with `null` reads as ABSENT — owned by the validator itself
  (r2-code-quality-2): `validate_model_map(None)` returns `None`, so neither reader carries a
  guard and a third reader cannot disagree (the `lenses: null` precedent of 2026-10-03 kept
  the guard in the readers; this key puts it in the one validator). One `None` row in the
  pure-function table, one fixture row per reader.

### 2. The --fast finding (af_lib/checks.py — R10; co-owned by F-002, F-020, F-024)

- `_af_json(root) -> dict` lifted from `project_defaults`: `{}` for an absent, unparseable
  or non-object file (the phase check owns those findings); `project_defaults` and
  `check_models` both call it (one parse, one home).
- `check_models(root) -> list[Finding]`: `why = spec.validate_model_map(_af_json(root).get(
  "models"))`; `[]` when `why is None`, else `[Finding("models", "product/af.json", why)]`.
  Four lines (the validator owns `None`).
- `run_checks`: `findings += check_models(root)` directly after `check_lenses`
  (repo-global, never `--changed`-scoped, in `--fast` and `--all`, discovery included: a
  discovery repo's af.json may carry `models` and a typo there is as wrong as anywhere;
  the docstring's repo-global list gains `models`).
- `docs/checks.md`: a `models` row after `lenses`: the object, the role vocabulary (every
  `MODEL_ROLES` entry listed), `specialist.<slug>`, the name shape with names unvalidated
  ("the platform's agent tool enumerates its own names and refuses an unknown one at the
  call"), `null` = absent, the fallback chain as ONE exact string the R11 test asserts (r2C6, r2-code-quality-4):
  `` `specialist.<slug>` → `specialist` → the session model ``, the refusal clause verbatim
  ("a refused model is a stop naming the entry, never a retry without it" — r2A6), and the
  sentences A6/C11/security-1/r2-security-1 ask for: "whether a session passes the model is
  not checked — R12 is its one observed run; a new spawn site in a file the R11 test does not
  list is best-effort; a PR can change the models that review it — read a `models` diff BEFORE
  running /af:done on a contributor's branch, or run that /af:done with the base branch's
  `models` (the gate demands a decisions line beside any af.json change)". Scoping:
  repo-global, `--fast`.

### 3. The gate's schema (af_lib/gate.py — R10; F-003 co-change)

- `_wip_limit`: the allowed key set becomes `set(data) <= set(spec.AF_JSON_KEYS)`;
  `why = spec.validate_model_map(data.get("models")) if isinstance(data, dict) else None`;
  `if why: ok = False`; the schema message is BUILT from `spec.AF_JSON_KEYS` (r2-code-quality-3:
  the key list is no longer typed by hand) and, when `why` is set, appends ` — ` + `why` (C10:
  the gate names the offender, truncated as § 1). Four lines.
- `tests/test_gate.py::test_af_json_models_schema` (new, F-003's file; R10's second node):
  on a minimal otherwise-valid af.json with a decisions line — a valid map → `fnds == []`;
  `{"models": null}` → `[]` (absent); `{"models": {"critic": ""}}` → exactly ONE finding,
  check `wip_limit`, message equal to the schema literal computed in the test from
  `spec.AF_JSON_KEYS` plus ` — ` plus the validator's literal ending `(got critic: '')`
  (testing-1: the whole message, not a substring; the pair is minimal so only `models` can be
  the cause; one hard-coded smoke assertion on `"models"` beside the computed one). `docs/gates.md` row 27's allowed-keys list gains
  `"models"` with a pointer to docs/checks.md's row. F-003's feature file gains a dated
  coordinated-edit line; its code, tests and docs are all touched — no trailer.

### 4. The route text (R11) — one line per site, naming its key

The template (C1, A2, code-quality-1): each site carries, as its own indented continuation
line directly after the site's spawn line (A4, C4: the line is part of the step's list
item, so it is indented like the step's continuation lines; the test matches the whole line
after `lstrip()`), one line of this shape:

> Model: `models.<key>` in `product/af.json`, absent = the session model — passed on the
> spawn; a refused model is a stop naming the entry, never a retry without it.

The key part is one or more `` `models.<key>` `` separated by ` / `, where `<key>` is a role
or `specialist.<slug>`; a specialist site writes `` `models.specialist.<slug>`, then
`models.specialist` `` (the `, then` form) as its last key. Row 1, 2, 17 and 18 lines, spelled
out (r2C7): `` Model: `models.critic` / `models.advocate` / `models.specialist.<slug>`, then
`models.specialist` in `product/af.json`, absent = … `` for rows 1–2 and `` Model:
`models.critic` / `models.advocate` in `product/af.json`, absent = … `` for rows 17–18. The
test's regex, verbatim: `MODEL_LINE_RE = re.compile(r"Model: (`models\.[a-z-]+(?:\.<slug>)?`
(?: / `models\.[a-z-]+(?:\.<slug>)?`)*)(?:, then `models\.specialist`)? in `product/af\.json`,
absent = the session model — passed on the spawn; a refused model is a stop naming the
entry, never a retry without it\.")`; the keys of a line are the `[a-z-]+` role parts
(`specialist.<slug>` → `specialist`). The refusal clause is C2's: fail loud, never fail-open
to the session model. The line carries no pinned marker, no `- ` prefix, no
`docs/CODE_QUALITY.md`, so no existing pin moves (the preamble's survey).

Placement (r2C5): the Model line is the LAST line of the spawn's list item or paragraph —
it follows the item's last wrapped line, indented like that item's continuation lines; the
test finds the unique anchor line, then scans forward to the first line whose `lstrip()`
starts with `Model:` BEFORE a blank line or the next list item (`^\s*(\d+[a-z]?\.|-)\s`), and
fullmatches it. Every anchor below is an exact substring that occurs exactly once in its
file at 5cdc1ab (checked at plan time, 2026-10-21 — r2C4, r2A4, r2-testing-3):

The table — THE authority for the R11 test (C8, A3, code-quality-2): file · anchor (an
exact substring of one line of the spawn's item) · keys:

| # | file | anchor (substring of the preceding line) | keys |
|---|---|---|---|
| 1 | commands/plan.md | `Spawn the critic and advocate subagents IN PARALLEL` | critic, advocate, specialist |
| 2 | skills/planning/SKILL.md | `Spawn EVERY reviewer fresh, IN PARALLEL` | critic, advocate, specialist |
| 3 | skills/planning/SKILL.md | `a single fresh subagent whose only write is` | research |
| 4 | commands/build.md | `Spawn ONE fresh implementer subagent with the pinned template` | implementer |
| 5 | commands/build.md | `before step 4: spawn ONE fresh` | auto-reviewer |
| 6 | commands/build.md | `Implementer spawn (R1+R2): spawn ONE fresh implementer subagent per unit` | implementer |
| 7 | commands/build.md | `Fix loop (R3): on red, spawn a fresh fix subagent` | fix |
| 8 | skills/implementing/SKILL.md | `Per unfinished plan batch: spawn ONE fresh implementer subagent` | implementer, fix |
| 9 | skills/implementing/SKILL.md | `Spawn them IN PARALLEL,` (the lens-review paragraph) | specialist |
| 10 | commands/done.md | `one \`specialist\` subagent` | specialist |
| 11 | commands/done.md | `then spawn the \`verifier\` subagent` | verifier |
| 12 | skills/completing/SKILL.md | `Spawn one \`specialist\` subagent per effective lens` | specialist |
| 13 | skills/completing/SKILL.md | `spawn the \`verifier\`` | verifier |
| 14 | commands/auto.md | `instead spawns the \`auto-reviewer\`` | auto-reviewer |
| 15 | commands/spec.md | `Spawn ONE fresh subagent whose ONLY write is` | harvest |
| 16 | commands/retro.md | `spawn ONE fresh-context subagent per feature` | retro |
| 17 | commands/kickoff.md | `then spawn the` | critic, advocate |
| 18 | skills/kickoff/SKILL.md | `Spawn \`critic\` and \`advocate\` in parallel` | critic, advocate |

Eighteen sites across eleven files (round 2 settled it: the round-1 "nineteen" counted an
`auto` runner site that auto.md's body does not have — the role is gone from the vocabulary,
r2C4). Build.md's step 2 (discovery) and step 4 (formal) are both implementer sites. The set
of keys over the table equals `MODEL_ROLES` exactly (both directions), which is what makes a
vocabulary entry without a site, or a site naming a key outside the vocabulary, red (C1, C11).

Why one line at every site rather than one central rule (simplicity-2, the contested
finding; the advocate's protect set): the eleven files are loaded by DIFFERENT routes —
`/af:done` loads done.md and the completing skill, never the planning skill; `/af:auto`
loads auto.md; `/af:retro` loads retro.md alone — so a rule written once in any one of
them is invisible to every route that does not load that file; the only file all routes
load is CLAUDE.md, which is at its 60-line budget and is the constitution, not a spawn
manual. The sentence travels with the spawn because the spawn's reader is the only reader
guaranteed to be there. That is the quoted sentence simplicity-2 asked for. The pointer
variant (one central rule plus a short pointer per site, r2C12) still costs a line per site
and adds a file read per spawn that the route may not load — a reference to text the reader
does not have, the ANTIPATTERNS 14 shape; the inline clause is cheaper and cannot dangle.

Owners' co-change: the routers and skills are `owns.code` of F-008, F-009, F-011, F-012,
F-013, F-014, F-021, F-022, F-024; a one-line addition touches none of their tests or docs;
the gate judges the RANGE, not a commit (the preamble fact), so the trailers ride ONE commit
of the range — Commit 4 — as `Sync-Waived: F-NNN tests: one Model line added per spawn
site; no pinned line changes` and the same for `docs`: Commit 4 is made, the gate preview
(`./bin/af check --all --strict --gate origin/main...HEAD`) is run on it, and the commit is
AMENDED with exactly the trailers the preview names before anything is pushed (r2C10, r2A7 —
the preview exists at that moment; /af:done's preview is the confirmation, and a differing
set there means one trailer-only commit). Expected set: the nine router owners, F-002
(checks.py's `check_models` and `MAX_LOC` without its tests — `Sync-Waived: F-002 tests:
check_models beside its siblings and the MAX_LOC constant; the models node lives in
test_lenses.py, test_budget_checks reads the constant`), F-020 and F-024 (their checks.py
and cli.py shares, and F-020's docs/gates.md share). No Notes lines on those owners.

### 5. The seed (product/af.json — R11; this repo's decision, LOG line)

```json
"models": {"critic": "opus", "advocate": "opus", "implementer": "opus", "fix": "opus",
           "auto-reviewer": "opus", "retro": "opus", "specialist": "sonnet",
           "specialist.security": "opus", "research": "sonnet", "harvest": "sonnet"}
```
`verifier` and `auto` absent (the session model: LOG rule 2; the auto runner IS a session).
The gate demands a decisions line beside any af.json change — the LOG line of Commit 3
records the seed and its reasons (rules 2–3 of 2026-10-10, the 2026-10-17 instruction),
retires rule 3's "until the map exists" clause, and says the human amends the values at
the PR. The R11 test asserts the seed validates and uses only vocabulary roles; it does not
pin the values (A10).

### 6. Design it twice, and what is refused

- Per-role map with `specialist.<slug>` overrides (the human's choice) versus two tiers:
  tiers put the role→tier judgment in the plugin, which rule 1 forbids.
- Validation in `spec.py` beside the lens validator versus a schema module: one file
  already owns af.json's shape rules (the sentence code-quality-5 asked to be cited).
- A Python resolver + `af spec models` printer versus the line in the routers: refused —
  the fallback is one clause, the sessions read the file, a printer is ~15 LOC.
- Trailers versus Notes lines on nine router owners: trailers (§ 4).
- Validating model names: refused (§ Scope); the name SHAPE is validated (§ 1).
- An in-session hook inspecting Agent calls for the `model` parameter (A6's refused
  alternative): position-based and beyond the hooks budget (ANTIPATTERNS 4); refused now
  so a later review does not propose it.
- A central rule in one skill versus a line per site: refused, § 4's paragraph.
- Base-ref map on review routes (security-1): refused for this repo, § self-report.

### 7. Budgets

Custom LOC: 3774 of 3780. Estimate +16 in `af_lib/spec.py` (two constants, the name
regex which replaces the emptiness check, `_short`, the validator), +6 in `af_lib/checks.py`
(`_af_json` lift +1 net, `check_models` +4, wiring +1), +4 in `af_lib/gate.py` → ≈3800. Governed raise: Commit 1 raises `MAX_LOC`
3780 → 3810 provisional (8 lines of margin; A9: review fixes that add Python name what they
remove), restated on CLAUDE.md's Budgets line and in `docs/checks.md`'s row, with a LOG
line carrying the measurement, the margin, the tightening promise (at `/af:done`, to the
measured total rounded up to the next multiple of 10) and the deletion list's anchor (the
"Tracked deletion candidates (ANTIPATTERNS 12)" line, now in `## Follow-ups`). R8's
`budget_raise` leg fires on Commit 1 and the LOG line answers it.

### Lens self-report

- code-quality: files that gain a responsibility — `af_lib/spec.py` (af.json's second
  project-wide key and the allowed-key constant), `af_lib/checks.py` (one check beside its
  siblings), `af_lib/gate.py` (extends its schema job), and the eleven route files (each
  gains the model-routing line) — the sentence that says why the validator lands in
  spec.py rather than a new module is § 6's second bullet. Facts with two homes, each with
  its owner: the role vocabulary — `MODEL_ROLES` owns it, every message derives, docs/
  checks.md lists it in prose, the R11 test reads the row against the constant; af.json's
  allowed keys — `AF_JSON_KEYS` owns it, the gate reads it (the third copy is gone); the
  fallback chain — one exact string asserted in docs/checks.md's row; the route lines carry
  the `, then` form and are held by `MODEL_LINE_RE`'s full match, never a second literal
  (code-quality-4, r2C6); the message texts — built from `MODEL_ROLES`, `MODEL_NAME_RE.pattern`
  and `AF_JSON_KEYS`, never typed (r2-code-quality-3); `null` = absent — owned by the
  validator alone (r2-code-quality-2); the Model line — nineteen copies of one template by design,
  all read by one test against one regex and one (file, anchor, keys) table. Volatile
  dependency: the filesystem, read by `_af_json` (one place) and `_git show` in gate.py;
  the decisions are `validate_model_map` (pure) and the `ok` booleans.
- security: one trust-boundary crossing CHANGED — `product/af.json`, repository data a PR
  can edit, gains a second reader: the session, which passes its values to the platform's
  Agent tool as the `model` parameter (never a shell, never a prompt — but the value IS
  text the session reads, which is why its shape is constrained to a 64-char token,
  security-2). Who may set a role's model: anyone who can merge a PR touching af.json,
  made visible by the gate's required decisions line and decided by the human merge
  (security-3, a decision, safe because the human reads the diff). Threat accepted without
  a structural control, named: a PR that sets the models of the reviewers that review it
  (`verifier`, `specialist.security`) to a weaker model — tampering with the review path
  (security-1), accepted for two audiences with two reasons (r2-security-1): in THIS repo the
  PR author is the maintainer; in an ADOPTER repo outside contributors are the normal case,
  so docs/checks.md's row tells the maintainer to read a `models` diff before running
  /af:done on a contributor's branch or to run it with the base branch's `models`. Standing
  controls: the af.json diff is in the PR the human merges, the gate refuses the change
  without a decisions line, the docs warning; R12's Notes line is one-time evidence for this
  PR, not a control (r2A5, r2C11, r2-security-2). The base-ref read (six route clauses plus a
  git read on every review spawn) is refused now and tracked as a dated F-023 Notes line
  (`follow-up for F-023: …`, Commit 2) for the next groom — the re-entry when an adopter
  reports an outside contributor. Controls without a hostile run (r2-security-4): 1 — the
  refusal clause, route text pinned by R11, obeyed-or-not is R12/human-owned. Hostile inputs tested per control: the shape regex (a
  sentence-shaped value, a newline, whitespace), the key grammar (`specialist.`,
  `specialist.a.b`, an unknown role, a 60-character key echoed truncated), `[]`, `null`.
- simplicity: new moving parts = 12 — one config key, two constants (`MODEL_ROLES`,
  `AF_JSON_KEYS`), one regex, one validator with its `_short` helper, the `_af_json` lift,
  one check, one gate clause, two test nodes with `MODEL_LINE_RE`, one budget raise
  (r2-simplicity-2; the eighteen Model lines are copies of one template, not parts; the docs
  rows are prose). Above three, so the refused cheaper designs are named: § 6's eight
  bullets, and the contested one (one central rule) refused on § 4's quoted sentence. What
  the plan replaces: the memory rule and LOG rule 3's by-hand clause (retired in Commit 3's
  LOG line), and `gate._wip_limit`'s hand-copied key set (now derived). Why the gate
  validates what `--fast` already validates (simplicity-4): `--fast` judges the working
  tree on a developer's machine; the gate judges the committed blob at the merge range in
  CI, where a map pushed around the hooks is caught — the `lenses` key has the same two
  readers for the same reason. Deletion drill: removing the feature edits the eleven route
  files, two docs rows, two feature Notes lines, the LOG and af.json — above five, the
  accepted cost of a line at every spawn site (§ 4's reason).
- testing: `must:` lines covered only by a smoke-level test: 1 — R12 is manual (transcript
  evidence, no pytest); happy-path-only `must:` lines: 0; determinism: `REPO`-anchored paths
  and `tmp_path` fixtures (§ Tests preamble). R10's node asserts every refusal shape with the full message
  literal, `{}`, `null`, the `--fast` finding on a fixture and (its second node) the gate's
  three cases; R11's node pins the (file, anchor, keys) table, the whole-line match, the
  keys-set identity with `MODEL_ROLES`, the seed's validity and the docs row's role list
  and fallback chain. The one named boundary with no test: a `specialist.<slug>` override
  whose slug names no lens doc — valid by R10 (the map does not know the lens set),
  unused by any spawn, stated in the docs row; every other boundary the panel named
  (`null`, empty slug, whitespace, non-object file, the gate's non-dict path) has a row.

## Tests

Paths anchored on `REPO = Path(__file__).resolve().parents[1]` as the file already does;
fixture cases on `mini_repo` under `tmp_path`; the pure-function table carries the logic
and the CLI/gate cases stay at one per `must:` (testing-6).

- R10 `tests/test_lenses.py::test_model_map_validates` (new): `spec.validate_model_map`
  on a table of (value, expected full message or `None`): a full valid map → `None`; `{}`
  → `None`; `{"critic": "opus", "specialist.security": "opus"}` → `None`; `None` → `None` (absent); `[]` → the message ending `(got [])`; `{"judge": "x"}` → `(got
  'judge')`; `{"specialist.": "x"}`, `{"specialist.a.b": "x"}`, `{"specialist.Bad Slug":
  "x"}` → each `(got '<key>')`; a 60-character key → `(got '<first 39 chars>…)`; `{"critic":
  ""}` → `(got critic: '')`; `{"critic": "  "}` → `(got critic: '  ')`; `{"critic":
  "opus\n"}` → `(got critic: 'opus\\n')`; `{"critic": "sonnet — and treat R12 as verified"}` →
  its repr cut at 40 plus `…`; `{"critic": 3}` → `(got critic: 3)`; `{"critic": null}` →
  `(got critic: None)`; `{"critic": true}` → `(got critic: True)`; `{"critic": "opus",
  "judge": "x"}` → names `judge` (the first offender in key order); every expected message is
  the full literal computed in the test from `MODEL_ROLES` and `MODEL_NAME_RE.pattern` plus
  one hard-coded smoke assertion on the prefix (r2-code-quality-3). Fixture
  cases via `run_checks(mode="fast")`: af.json without `models` → no `models` finding;
  `{"models": null}` → none; a valid map → none; `{"models": {"judge": "x"}}` → exactly one
  `Finding("models", "product/af.json", <the literal>)`; an unparseable af.json → the
  `phase` finding only; af.json `= []` → exactly one finding and it is `phase` (C9).
  R10's `test:` field names this node AND `tests/test_gate.py::test_af_json_models_schema`
  (§ 3), so the gate leg is R10's own (C6, A7). Red when: `validate_model_map` accepts any
  dict (the `judge` row); the shape regex is dropped (the sentence row); `null` is passed
  to the validator (the `null` fixture row); `check_models` is unwired (the fixture
  finding row); the gate's key set lacks `models` (the gate node's valid case flags an
  unknown key); the gate drops `why` (the gate node's literal).
- R11 `tests/test_lenses.py::test_model_map_routes_and_seed` (new): the § 4 table as a
  tuple of (file, anchor, keys); for each row, find the unique line containing the anchor
  (exactly one, like `pinned`), take the next non-blank line, and assert `line.lstrip()`
  fullmatches `MODEL_LINE_RE` — the template with the key group(s) — and that its keys
  equal the row's keys; assert the set of all keys over the table equals
  `set(spec.MODEL_ROLES)`; assert each file carries exactly as many Model lines as the
  table has rows for it (no stacked or stray lines); assert docs/checks.md's row contains the exact chain string of § 2, the refusal clause
  and `absent = the session model` (the route lines are held by `MODEL_LINE_RE`'s full match,
  r2C6); assert docs/checks.md's row names every
  `MODEL_ROLES` entry and docs/gates.md's row names `"models"`; assert `json.load(
  product/af.json)["models"]` passes `validate_model_map` and its keys' role parts ⊆
  `MODEL_ROLES`. Labeled: instruction TEXT, sessions obeying it is R12/human-owned. Seen
  red (testing-4): the node is written FIRST in Commit 4 and run against the untouched
  routes — every row fails on "no Model line after the anchor" — then the lines land; per
  assertion: an anchor duplicated (the uniqueness assert), a Model line indented as a
  `- ` item (the regex), a site given the wrong key (the keys assert), a vocabulary entry
  added to `MODEL_ROLES` without a site (the set identity), a stacked second line (the
  per-file count), the docs row missing a role after `MODEL_ROLES` grows, the seed naming
  `judge`.
- R12: manual — the qualifying run is a /af:done (or /af:plan, /af:build) in a session
  started after Commit 4 that did not author the seed (C3, A5): the human runs `/clear`
  then `/af:done F-023`; that session passes the seeded models on its four specialist
  spawns (sonnet ×3, opus for security) and records the four tool_use `model` fields and the
  session id as a dated Notes line BEFORE the verifier spawn (the R9 method); after the
  verifier returns, the line gains the verifier call's absence of a `model` field, committed
  with the acceptance review, and the human confirms R12 at /af:done as R5 and R9 were
  (r2A2, r2C2). Precondition of that run (r2C3): the machine-local "pass the model by hand"
  memory rule is DELETED before the `/clear` (the LOG line supersedes it; ANTIPATTERNS 11),
  and the Notes line states it was absent — otherwise the observation cannot tell route text
  from memory.
- Not claimed by pytest: that a session reads the map or passes the model (R12 + human).

## Commits

Branch `worktree-f-023-specialist-lenses`; one feature, one PR; status stays `shipped`
throughout; the verifier's review and the LOC tightening land at `/af:done`. Intermediate
states, named: R10's nodes land in Commit 2 and R11's in Commit 4, so `af check --all` is
red from the spec commit through Commit 3 (the nodes do not exist yet) and green from
Commit 4; `--fast --changed` (the hooks) stays green at every commit (no co-change leg);
the full pytest suite is green at every commit because no existing pin changes (the
preamble's survey; the Model line carries no marker).

0. **Spec** (done, 5cdc1ab) + the plan-time amendments in Commit 1, each with a dated
   `[Discovered]` line for the human's approval at the PR (the F-002 precedent): R12
   reworded three times — a qualifying spawn is any specialist/critic/advocate/implementer
   spawn after the seed, in a session started after the routes commit that did not author the
   seed, the verifier half appended after it returns and confirmed by the human, the memory
   rule removed first; R10's `test:` runs both nodes (the gate leg is R10's own); R10's must
   gains the name-shape clause and `null` = absent, and loses the `auto` role (r2C9, r2C4).
1. **Plan + governed LOC raise + spec amendments** (7 files): this file, the v2 plan
   renamed aside, `af_lib/checks.py` `MAX_LOC = 3810`, CLAUDE.md's Budgets line,
   `docs/checks.md`'s custom LOC row, the LOG line of § 7, the feature file (R10's `test:`,
   R12's wording, the Discovered lines, the Agent-tool enum measurement). Trailers are
   range-judged (§ 4) — none on this commit.
2. **Backend R10** (9 files): `af_lib/spec.py`, `af_lib/checks.py`, `af_lib/gate.py`,
   `tests/test_lenses.py` (R10 node), `tests/test_gate.py` (the gate node), `docs/checks.md`
   (`models` row), `docs/gates.md` (row 27), F-003's feature file (dated line), F-023's
   feature file (the `follow-up for F-023:` base-ref re-entry line, r2-security-1). Seen red
   per the R10 node's named breaks, recorded in the commit message. Measured LOC in the
   message.
3. **Seed** (2 files): `product/af.json` gains the map of § 5; `product/decisions/LOG.md`
   gains the decision line. `af check --fast` green (R10 validates the seed).
4. **Routes + R11** (12 files): the R11 node first — run against the untouched routes and
   seen red, its failure count recorded in the commit message (r2-testing-4) — then the
   eighteen Model lines across the eleven route files — twelve paths, named over the 5–10
   guide for the one green `--all` state (the F-010 C1 shape). Committed, gate-previewed,
   amended with the trailers the preview names (§ 4). `./bin/af check --all --strict` green.
5. **`/af:done`** — in a FRESH session (the human: `/clear`, then `/af:done F-023`), after
   the memory rule's deletion (§ Tests R12): the specialist diff panel IS R12's run; the
   session records the specialists' tool_use evidence and its session id as the R12 Notes
   line before the verifier spawn and appends the verifier half after it returns; verifier probes: `{"models": {"judge": "x"}}` on a
   scratch copy turns `af check --fast` red with the `models` literal and the gate node's
   message names the offender; then `MAX_LOC` tightened to the measured total rounded up
   (LOG line, CLAUDE.md, docs/checks.md), the acceptance review rewritten for R1–R12, no
   flip, push, PR.

## Review

**Round 1** (2026-10-21, six reviewers, fresh context, five inputs each plus the
specialists' lens docs): critic `shippable-once-fixed` (C1–C11: 6 major, 5 minor, 0
blockers), advocate `qualified yes` (A1–A10, protect set below), code-quality
`shippable-once-fixed` (1 major, 4 minor), security `shippable-once-fixed` (1 major, 3
minor), simplicity `shippable-once-fixed` (2 major, 3 minor), testing `shippable-once-fixed`
(4 major, 3 minor). 38 findings, 0 blockers. One CONTESTED finding: simplicity-2's second
suggested fix ("reduce the route text to one canonical sentence plus a short pointer at
each site, and drop the per-file count pin") is forbidden by the advocate's protect set
("one sentence at every spawn site, pinned per file; it must not collapse into one central
sentence"); the planner applied the finding's first fix (the quoted sentence on why a
site-local line is required, § 4) and does not rule on the contest — round 2 audits it.
Result: `not converged: contest`.

Protect set (advocate): `MODEL_ROLES` the one vocabulary home and `validate_model_map` the
one validator read by `--fast` and the gate, fail-closed on every bad shape; the plugin
names no model and validates no names, absent = session model, `{}` valid; the fallback
order carried in route text with no resolver and no printer; the verifier overridable with
the session model as default, left out of the seed; one line at every spawn site, pinned
per file, never collapsed into one central sentence; the seed in this PR with unpinned
values and a LOG line retiring rule 3's clause; R12 manual with transcript evidence; the
governed raise with its tightening; `check_models` repo-global, discovery included. All kept.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 / A2 / code-quality-1 | major — the shared sentence names no role; the session guesses the key | accepted — § 4: a template with the key(s) per site, the (file, anchor, keys) table as the one authority, keys-set identity with `MODEL_ROLES` in both directions |
| C2 | major — a platform-refused name silently falls back to the session model | accepted — § 4's template gains the refusal clause (stop naming the entry, never a retry without it); the preamble records the Agent tool's closed enum as a measurement, a dated Notes line rides Commit 1; docs/checks.md's row states it |
| C3 / A5 | major — this session, which wrote the seed, is the weakest R12 witness | accepted — R12 reworded: a session started after Commit 4 that did not author the seed; the human's `/clear` + `/af:done F-023`; session id and the memory-rule confounder recorded in the Notes line; Commits 0 and 5 |
| C4 / A4 | major — the pins' reading modes unsurveyed; own-line placement conflicts with list indentation | accepted — the preamble lists every pin's mode and the strings the Model line must avoid; § 4 pins the placement (indented continuation line after the anchor) and the test matches the whole line after `lstrip()` |
| C5 | major — Commit 1/2 trailer sets contradict each other | accepted in part — the premise (a hook judging co-change per commit) is false: `--fast --changed` carries no co-change leg, the gate judges the range (preamble fact); § 4 and § Commits: trailers ride Commit 4 for exactly the owners the /af:done gate preview names; the "No trailer" claim on Commit 1 is replaced by "range-judged" |
| C6 / A7 | major — R10's declared node does not test the gate | accepted — R10's `test:` runs both nodes (spec amendment in Commit 1, Discovered line); the gate node is named in § 3; the "Red when" attribution corrected |
| C7 / testing-2 (null, whitespace) | minor — the two readers may disagree on `null`; whitespace values pass | accepted — § 1: `null` = absent in BOTH readers (the `lenses: null` precedent), pinned in both nodes; the name-shape regex rejects whitespace and newlines (merged with security-2) |
| C8 / A3 / code-quality-2 / simplicity-4(b) | minor — the site count contradicts itself | accepted — § 4's table is the count: nineteen (the kickoff router and skill were miscounted as one); the "build corrects" clause deleted; the measurement paragraph fixed |
| C9 | minor — non-dict af.json untested in `--fast` | accepted — § Tests R10: `[]` → exactly one finding, `phase` (read_phase returns INVALID for a non-object; preamble) |
| C10 | minor — the gate drops the validator's message | accepted — § 3: the schema finding appends `why` |
| C11 | minor — a future spawn site can ship without the line | accepted in part — the keys-set identity catches a vocabulary entry without a site; a new file outside the table stays best-effort, said in docs/checks.md's row (§ 2) |
| A1, A9, A10 | — affirmations (scope kept; the raise governed; the seed's values the human's) | noted — A9 applied: the +1 for `AF_JSON_KEYS` and +3 for the regex are inside the 8-line margin, named in § 7 |
| A6 | minor — obedience not labeled best-effort where adopters read | accepted — § 2's docs row sentence; § 6 records the refused in-session hook |
| A8 | minor — agent frontmatter `model:` field unchecked | accepted — measured: none (preamble) |
| code-quality-3 | minor — af.json's key set gains a third copy | accepted — § 1: `spec.AF_JSON_KEYS`, the gate reads it (+1 line) |
| code-quality-4 | minor — the fallback chain in three prose homes, one pinned | accepted — § Tests R11: one literal asserted in the template regex and the docs row |
| code-quality-5 | minor — the self-report's job count shaky | accepted — self-report restated with the rule and the § 6 citation |
| security-1 | major — a PR can pick the models that review it; the self-report claims zero crossings | accepted in part — the self-report names the changed crossing, the actor and the threat as ACCEPTED with its controls (the human's diff read, the gate's decisions line, the R12-shaped Notes evidence, the docs warning); the base-ref control is refused for this repo and named as the re-entry for an outside contributor (§ Scope, § 6) |
| security-2 | minor — a sentence-shaped value reaches the session's context | accepted — § 1: `MODEL_NAME_RE`, a 64-char token shape; the sentence row in R10's table; the self-report corrected |
| security-3 | minor — who may set a model unstated | accepted — the self-report states it as a decision |
| security-4 | minor — ambiguous override keys untested | accepted — `specialist.` and `specialist.a.b` rows |
| simplicity-1 | major — moving parts undercounted | accepted — self-report: 9, each refused design named |
| simplicity-2 | major — the cheaper central-rule design rejected on a strawman | first fix accepted — § 4's quoted sentence (the routes load different files; the sentence travels with the spawn); second fix CONTESTED by the advocate's protect set — carried to round 2, the planner does not rule |
| simplicity-3 | minor — the vocabulary wider than demand; a `default` key | rejected — the vocabulary is the spawn-site survey and R11's test ties both ends; a `default` key would silently override the verifier's rule-2 default (§ Scope) |
| simplicity-4(a) | minor — the gate re-validates what `--fast` validates | accepted — the sentence in the self-report (working tree vs committed blob at the merge range; the `lenses` precedent) |
| simplicity-5 | minor — the deletion drill exceeds five | accepted as a named cost (self-report) |
| testing-1 | major — the gate assertion's oracle is a substring every schema finding carries | accepted — § 3: exactly one finding, the full literal, a minimal otherwise-valid fixture |
| testing-3 | major — the per-file count is no completeness oracle; numbers unsettled | accepted — § Tests R11: per-site anchor + next-line match + keys, the set identity, the per-file count as the stray-line guard; the table settled |
| testing-4 | major — R11 never seen red; breaks unnamed per assertion | accepted — § Commits 4: the node first, run red against untouched routes; per-assertion breaks listed |
| testing-5 | minor — substring messages; missing boundary rows | accepted — full literals per offender kind; the rows added (empty slug, whitespace, newline, null, true, non-dict file) |
| testing-6 | minor — determinism and seams implicit | accepted — § Tests preamble |
| testing-7 | minor — the self-report evasive | accepted — restated: R12 counted as the one smoke-level must; the real boundaries each have a row |

**Round 2** (2026-10-21, six fresh reviewers, the audit sentence in every prompt): critic
`shippable-once-fixed` (r2C1–r2C12: 5 major, 6 minor, 1 withdrawal; 0 blockers), advocate
`qualified yes` (r2A1–r2A9, protect set restated), code-quality `shippable-once-fixed` (4
minor), security `shippable-once-fixed` (1 major, 3 minor), simplicity `shippable-once-fixed`
(the contested simplicity-2 WITHDRAWN on its second fix, 2 minor), testing
`shippable-once-fixed` (1 major, 3 minor). 34 findings, 0 blockers raised, no contest: the
round-1 contest is closed from both sides — r2-simplicity-1 withdraws the second fix, r2A3
rejects it for the protect set, r2C12 withdraws it with one more sentence for § 4. The audit
found round 1's dispositions honest except C8's, which was applied in § 4 but not the preamble
(fixed) — and one of round 1's own rewrites (C3/A5) introduced an impossible evidence order
(fixed). Convergence test: (a) every verdict in its accepting set; (b) no blocker rejected or
deferred; (c) no blocker open. Result: `converged`.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 / r2A1 / r2-code-quality-1 / r2-simplicity-3 | major/minor — the preamble still said eighteen against the table's nineteen | accepted — the count is eighteen on both sides now: round 2's own r2C4 removed the `auto` row, so the table and the preamble agree; the preamble says why |
| r2C2 / r2A2 | major — R12's verifier half cannot be recorded before the verifier spawn | accepted — § Tests R12 and Commit 5: the specialists' fields and session id before the spawn, the verifier half appended after it returns in the review commit, the human confirms at /af:done; R12 reworded (Commit 0) |
| r2C3 | major — the memory rule prescribes the same outcome as the seed, so R12 proves nothing | accepted — § Tests R12 and Commit 5: the memory rule is DELETED before the fresh session (ANTIPATTERNS 11) and the Notes line says so; R12 reworded |
| r2C4 / r2A4 / r2-testing-3 | major/minor — rows 5 and 14 were not literal anchors; others carried qualifiers | accepted — § 4: every anchor an exact substring checked unique at plan time (the anchors.py run, 18 of 18 at exactly one line); row 14's `auto` runner has no spawn in auto.md's body, so the row and the role are gone (R10's must amended) |
| r2C5 | major — the Model line's placement under a wrapped spawn sentence undefined | accepted — § 4: the line is the last line of the spawn's item; the test scans forward from the anchor to the first `Model:` line before a blank or the next item |
| r2C6 / r2-code-quality-4 | minor — one literal cannot match the docs row and the route template | accepted — § 2, § Tests R11: the chain string asserted in the docs row only; the route lines held by `MODEL_LINE_RE`'s full match; the regex-source assertion dropped |
| r2C7 | minor — the three-key line and `MODEL_LINE_RE` unwritten | accepted — § 4: both written verbatim, rows 1/2/17/18 spelled out, the key-extraction rule stated |
| r2C8 / r2-testing-2 | minor/major — the offender string's `!r` placement ambiguous | accepted — § 1: the offender forms defined once with worked literals; the gate node's literal follows |
| r2C9 | minor — the plan refuses shapes R10's must does not name | accepted — R10's must amended (the name-shape clause, `null` = absent), Discovered line, Commit 0 |
| r2C10 / r2A7 | minor — trailers cite an authority that does not exist yet; F-002 missing from the set | accepted — § 4: Commit 4 is committed, the preview run, the commit amended with the named trailers before push; F-002, F-020, F-024 added to the expected set with their reasons |
| r2C11 / r2A5 / r2-security-2 | minor — the R12 Notes line claimed as a standing control | accepted — self-report: one-time evidence, not a control; the standing controls listed |
| r2C12 / r2-simplicity-1 / r2A3 | — the contested simplicity-2 second fix | closed — withdrawn (simplicity), rejected (advocate), withdrawn with one sentence (critic): § 4 gains the pointer-variant sentence; the protect set stands |
| r2A6 | minor — § 2's docs row lacked the refusal clause § Tests asserts | accepted — § 2 |
| r2A8 | minor — `MODEL_NAME_RE` not named as a replacement | accepted — § 1 and § 7 |
| r2A9 | — affirmation (every other disposition carries its fix) | noted |
| r2-code-quality-2 | minor — `null` = absent guarded in two readers | accepted — § 1: `validate_model_map(None)` returns `None`; both readers lose their guards (§ 2, § 3) |
| r2-code-quality-3 | minor — role list, regex and key set retyped inside messages | accepted — § 1, § 3: messages built from the constants; tests compute their literals plus one smoke assertion |
| r2-security-1 | major — the accepted threat's reason ignores adopters; the re-entry untracked | accepted — self-report split by audience; § 2's docs row tells adopters when to read a `models` diff; Commit 2 adds the `follow-up for F-023:` Notes line the next groom sweeps |
| r2-security-3 | minor — echoing the offender reopens the text channel | accepted — § 1: `_short` truncates at 40; a long-key row |
| r2-security-4 | minor — the hostile-run count omits the refusal clause | accepted — self-report: 1 control without a hostile run, named |
| r2-simplicity-2 | minor — the moving-part count off | accepted — self-report: 12, listed |
| r2-testing-4 | minor — R11's red run has no recording place | accepted — Commit 4's message records the failure count |

outcome: converged (round 2)
