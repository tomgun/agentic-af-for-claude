# Plan: F-023 — Specialist lenses (evolution: split, default-on, starters)

Feature file: `product/features/F-023-specialist-lenses.md` (R1 rewritten, R6–R9 added, R2/R4/R7
reworded 2026-10-03; R2–R5 shipped 2026-09-26 under
`product/plans/F-023-plan-v1-shipped-2026-09-26.md`).
Founding context: the three 2026-09-26 Ideas lines in the user's words ("why is 'code quality +
simplicity' named 'simplicity'? a lot is lost in that name"; "I don't know why we need to select
them for each feature… always essential when producing code"; "some preliminary/general
instructions for them so that each project does not necessarily need to create them from
scratch") and the human's three decisions of 2026-10-03: one specialist per lens with the cost
MEASURED before any merged pass; seven defaults without architecture; starters for all 14
catalog slugs. Vendoring the starters into adopters stays F-005's ADR-001 Ideas line.

## Goal

A code-producing feature is reviewed through seven lenses by default — simplicity, code-quality,
resilience, security, performance, type-safety, testing — without anyone choosing them at
`/af:spec`; a feature adds a lens or drops a default with a one-line reason in its own
`lenses:` field; one function in `af_lib/checks.py` computes that effective set and every
altitude reads it through one command, `af spec lenses`. The simplicity lens stops claiming
code quality; a new code-quality lens reviews diffs against the ten CODE_QUALITY principles by
pointer. The plugin ships a project-neutral starter doc for every catalog slug, and `/af:plan`
copies the plugin's starter (re-asking its `## Project specifics` facts of the human) before it
ever researches a lens doc from nothing; an effective lens doc whose specifics are still blank
is a finding for an active feature. The spawn-count and token cost of one-specialist-per-lens
is measured on the activation checkpoint's scratch feature and on this feature's own done
panel, recorded, and the merged-pass alternative is decided from those numbers in the LOG,
never before them. Truth ownership: `af_lib/checks.py` owns the default set, the effective-set
function and the blank-specifics check; `af_lib/spec.py` owns the entry grammar; `docs/lenses/`
owns the fourteen starters (in this repo they are also this project's filled lens docs — D2
says how the two roles coexist); `docs/spec-format.md` owns the catalog; the four skills and
`agents/specialist.md` own the altitude wiring (co-owned by F-008, F-009, F-011, F-012 — the
same co-change this feature's first run carried).

## Scope

Covered: R1 (rewritten), R2/R4/R7 (reworded), R6, R7, R8, R9.

NOT in scope, and where each lives instead:
- A merged specialist pass per altitude (one subagent holding all default lens docs) — R9(c)
  measures first; the decision is a dated LOG entry after the measurement, by the human's
  2026-10-03 choice. This plan changes no spawn shape, and the measurement gates none of its
  commits (R8 pins the per-lens shape; the number informs the LOG decision that follows).
- `af init` vendoring `docs/lenses/` into adopters — F-005's ADR-001 Ideas line. Consequence
  this plan accepts and names: an existing adopter with shipped code-owning features and no
  `docs/lenses/` goes red on seven `(default)` no-doc findings per shipped feature when it re-vendors
  `af` (`af init --upgrade`) until its first code-owning `/af:plan` copies the starters or the seven are copied by
  hand — the vendoring gap's cost, not a reason to weaken either rule. When vendoring lands, the
  copy clause in planning step 1 (D5) is deleted and only the fill clause stays — the sunset is
  recorded IN THIS PR as F-023's Notes line at Commit 4b (BACKLOG.md never rides a feature PR),
  and the next groom copies it onto F-005's Ideas line.
- Re-running F-023 R3/R5 or the v1 legs — shipped; the verifier re-verifies the whole feature
  at `/af:done`.
- A `/af:plan`-time drop of a default lens recorded only in the plan — the drop lives in the
  feature file's `lenses:` entry (one source of truth); `/af:plan` may PROPOSE it to the human
  and record it there in the plan commit, with a Notes line.
- Making the SessionStart dashboard show the effective set — the F-006 evolution's territory.
- A packaged-install proof that `${CLAUDE_PLUGIN_ROOT}/docs/lenses/` exists — this repo loads
  the plugin by directory source (every checkpoint so far); the honest label rides D5 and the
  Notes line, as it already does for `docs/spec-format.md`.

## Design

### D1 — the catalog and the two lens docs that change (`docs/spec-format.md`, `docs/lenses/simplicity.md`, new `docs/lenses/code-quality.md`)

Catalog table: 14 rows; new row after `simplicity`:
`| \`code-quality\` | the ten docs/CODE_QUALITY.md principles as a dedicated diff reviewer, by pointer; plan-time: module boundaries and seams | yes |`
(the intent names the file, never the ten headings — one home for that list). The table
gains a fourth column `default` (`yes` for the seven, `—` otherwise) so a human `cat`-ing
spec-format sees the project default set; the R1 node asserts the column's `yes` set equals
`checks.DEFAULT_LENSES`, so the column is a pinned mirror, never free prose.
`simplicity`'s intent cell and the doc's `intent:` frontmatter become identically
`simplicity as a dedicated perspective: deletion, complexity pulled downward, one source of truth, illegal states, moving-part count; depth in the existing docs`
(the words `code quality +` leave; the five plan-time questions, `Depth:` and the absent
`## Code-time` stay). The sentence `Not a lens: "quality" as a separate slug — it is
\`simplicity\`'s territory (one perspective, one reviewer).` is deleted. The `lenses` field
row drops `≤3 recommended` and reads: `list of lens entries; the project default set (seven,
[Lens docs](#lens-docs)) applies to every feature whose owns.code is non-empty, a bare slug
adds a lens, an entry \`<slug>: off — <reason>\` drops a default; …` (rest unchanged).

`docs/lenses/code-quality.md`: `## Plan-time` 3–5 questions on module boundaries and seams
(which module gains a job it did not have; what the caller must know after the change; where
the volatile dependency is isolated; which fact gets a second home; the seam a test uses to
run the decision without I/O), `Depth: docs/CODE_QUALITY.md (ten code-time principles),
docs/ARCHITECTURE_PRINCIPLES.md`, a `Self-report:` line asking for the count of files whose
one-line job changes and the one fact that now has two homes (or "none"); `## Code-time` 3–5
imperative lines each ending `(docs/lenses/code-quality.md)` and each naming a CODE_QUALITY
principle by its `## ` heading, never restating its text — the heading-name rule plus human
PR review of the doc commit carry the anti-mirror property (a consecutive-words tokenizer in
the test was considered and rejected as a check of a check). ≤6144 bytes, sources honest.

### D2 — the template gains an optional third section, and the dogfood collision is resolved (`docs/spec-format.md`, `tests/test_lenses.py::lens_shape`)

`## Project specifics` — optional, after `## Code-time` (or after `## Plan-time` when there is
none): dash lines, each `- <fact the lens needs>: <value>`, where `<value>` is the literal
`<fill at the first /af:plan>` until a project fills it. `lens_shape` enforces: the three
headings in that order (`## Plan-time` required, the other two optional), every line under
the section of that `- <fact>: <value>` form, and nothing else under it — no count bound (a
count guards no failure; the form does). A placeholder
value is NOT a shape violation (shape is about form); blank specifics are caught at use, not
at shape — D4's `check_lenses` emits a finding when an ACTIVE feature's effective lens doc
still carries the literal, so an unfilled copy cannot ride `/af:build` or `/af:done` green
(fail-closed; R7 names it).

A specifics line exists only for a fact with no repo home: product-value's facts (users,
alternatives, why they stay) live in `product/VISION.md`, which the specialist already
receives — product-value gets `Depth: product/VISION.md (## What & Why, ## Who)` and NO
`## Project specifics`; security (assets, trust boundaries, threat actors), privacy (PII
inventory, jurisdictions, retention), data (stores, retention, migrations), api-compat
(consumers, versioning policy) and observability (the SLOs, who reads the dashboards) have
no file today and get the section. Architecture, performance, type-safety, simplicity,
code-quality, testing, resilience, ux-usability are project-neutral: no section. The
fewer-parts design — no section at all, those facts re-asked as `## Plan-time` questions
each plan — was weighed and loses: a PII inventory, a jurisdiction list or a store/retention
table is project-stable, and re-eliciting it on every plan is the costlier repetition; a
separate project doc per lens would be five new files where a section inside the lens doc is
none.

This repo IS the plugin, so `docs/lenses/*.md` here are both the plugin's starters and this
project's lens docs. Resolution: the fact NAMES are the starter's; the VALUES are the
project's. `security` is a default, so this repo's `docs/lenses/security.md` ships FILLED in
Commit 2 — the session drafts the values (assets: the adopter repos that vendor `bin/af`;
trust boundaries: a PR-supplied `test:` string meeting `_argv`, hook and CI input; threat
actors: a feature file or BACKLOG line planted to steer a session) and the human confirms or
edits them at that commit's proposal — never left as placeholders, so D4's finding is silent
in this repo from the commit that adds it (asserted by an R7 row over this repo's real tree).
The other four specifics starters (privacy, data, api-compat, observability) are not defaults
and no feature here names them, so they ship with placeholders — honest starters. `/af:plan`'s
copy step for an adopter copies the plugin doc and RESETS every `## Project specifics` value to
the placeholder before asking the human, so an adopter never inherits this repo's assets or
threat actors; that reset is prose carried by the human's review of the adopter's plan commit
(best-effort, labelled), and R9 leg (d) checks the committed adopter doc carries none of this
repo's values. R1's
test asserts the section's form, never the literal: a filled value and a placeholder are both
on shape. The design that deletes the reset's cause was weighed — this repo's specifics VALUES
living outside the plugin-shipped file (a `## Lens specifics` section in `product/VISION.md`,
or one `product/lens-specifics.md`), the starter carrying names and placeholders only, the
blank check reading the project home — and loses: the diff-target specialist does not receive
VISION, a project file is a second home for the fact names the starter already carries, and
the blank check would need a per-project path convention; the reset is one sentence in one
skill, observed at leg (d).

### D3 — nine more starters (`docs/lenses/<slug>.md` for architecture, product-value, security, performance, type-safety, data, observability, api-compat, privacy)

Each: the template shape; `intent:` = the catalog row verbatim; `## Plan-time` 3–7
thresholded questions; `Self-report:` last; `## Code-time` 3–5 lines for the `yes` slugs
(performance, type-safety, data, observability, api-compat, privacy) and ABSENT for
architecture, product-value, security (the anti-mirror rule); `Depth:` naming
`docs/ARCHITECTURE_PRINCIPLES.md` (architecture), `docs/SECURITY_PRINCIPLES.md` (security),
`product/VISION.md` (product-value); `## Project specifics` per D2's table. Generation: a fresh
subagent per batch of three docs under the JIT content bar (actionable, thresholded, 3–7
items; `generated`/`model`/`sources` honest; WebSearch where available, `"model knowledge only
— <model id>"` otherwise), ≤6144 bytes each, `python3 -m pytest tests/test_lenses.py -q`
green before the batch is reported. Project-neutral means no sentence presumes a web app, a
game or a CLI; a lens that must presume one says so in its first question.

### D4 — the effective set (`af_lib/checks.py`, `af_lib/spec.py`, `af_lib/specgen.py`, `af_lib/cli.py`, `af_lib/gate.py`)

- `checks.DEFAULT_LENSES = ("simplicity", "code-quality", "resilience", "security", "performance", "type-safety", "testing")`.
- `spec.LENS_SLUG_RE = re.compile(r"^[a-z][a-z0-9-]*$")` — the ONE slug definition;
  `spec.parse_lens_entries(entries) -> (adds: set, drops: list[(slug, reason)])` is the ONE
  parser of the `lenses:` grammar — `validate`, `effective_lenses`, `check_lenses` and
  `cmd_lenses` all call it, none re-parses an entry; it raises `ValueError` with the schema
  error text on an entry matching neither regex, which `validate` turns into the finding and
  which no later caller ever meets (they run on validated features only).
  `spec.validate_lens_list(value) -> str | None` is the ONE validator of a project-wide lens
  list (`None` = a non-empty list of `LENS_SLUG_RE` strings; otherwise the one message
  `lenses: must be a non-empty list of slugs (<what was found>)`), called by both
  `checks.project_defaults` and `gate._wip_limit` so the rule and its text have one home;
  `spec.LENS_OFF_RE = re.compile(r"^([a-z][a-z0-9-]*): off (?:-|--|—) (\S.*)$")` — a drop,
  the separator normalised (a human types `-`, `--` or `—`; VISION: files editable by both).
  `spec.validate`: every `lenses` entry is a string matching one of the two; anything else
  (`"Type Safety"`, `"testing.md"`, `"type-safety: off"` with no reason, `"../x"`) is the
  schema error `lenses[i]: must be a slug or '<slug>: off — <reason>'`; a slug both added and
  dropped in one list is the schema error `lenses: 'data' is both added and dropped`;
  duplicates are legal and deduped. The traversal guard the shipped R2 placed in
  `check_lenses` moves here — R2's node moves with it (Tests).
- `checks.project_defaults(root) -> tuple[list, list]` returns `(slugs, findings)`:
  `product/af.json` absent, or parseable with no `lenses` key → `(DEFAULT_LENSES, [])`;
  `lenses` a non-empty list of `LENS_SLUG_RE` strings → `(that list, [])`; anything else
  (non-list, empty list, a non-string element such as `1`, a non-slug such as `"../x"`) →
  `(DEFAULT_LENSES, [Finding("lenses", "product/af.json", validate_lens_list(value))])` — the
  guard applies to af.json slugs exactly as to feature entries, and `[]` is not a silent
  project-wide off switch (the gate's schema check rejects it too, through the same
  validator). An unparseable af.json is the formal `phase` finding's territory already; this
  returns `(DEFAULT_LENSES, [])` without raising.
- `checks.effective_lenses(root, f) -> (slugs, origin, drops)` — the ONE function, called
  only on validated features: `adds, drops = spec.parse_lens_entries(f.lenses or [])`;
  `base = project_defaults(root)[0] if f.owns.code is a non-empty list else ()`;
  `slugs = sorted((set(base) | adds) - {s for s, _ in drops})` — union first, then the drops
  (the precedence is the point); `origin = {slug: "project default" | "added"}` (a slug in
  both is `"added"`); the explicit `adds` apply whether or not the feature owns code (a
  docs-only feature naming `ux-usability` keeps it — an early `return` on empty `owns.code`
  is the RED break). A drop of a slug not in the base is legal and inert. The callers unpack
  what they need and never re-parse: `check_lenses` labels findings from `origin`,
  `cmd_lenses` prints `origin` and `drops` — one spelling of the origin everywhere,
  `project default` / `added` (the CLI column, the spawn-prompt label `lens: security
  (project default)`, and the finding text `(project default)` / `(added)`).
- `checks.check_lenses(root, features)`: for `f.status in ACTIVE` (`checks.ACTIVE =
  ("in-progress", "shipped")` — status-scoped exactly as today; the graduating phase is a
  repo phase, not a status, and changes nothing here) resolves `effective_lenses(root, f)`;
  per effective slug with no `docs/lenses/<slug>.md`: `F-NNN: lens 'security' (project
  default) has no docs/lenses/security.md` / `(added)` for a bare-slug entry; per effective
  slug whose doc carries the literal `<fill at the first /af:plan>`: `F-NNN: lens 'security'
  has unfilled ## Project specifics in docs/lenses/security.md` — for defaults and added slugs
  alike; a doc that cannot be read as UTF-8 is the finding `F-NNN: lens 'x': docs/lenses/x.md
  is not readable as UTF-8`, never a traceback. A feature with a schema error on its
  `lenses:` is skipped here (check_schema already reports it; no path is ever joined from an
  unvalidated entry). `project_defaults`' findings are emitted once per run (not per
  feature). `check_lenses`' own basename guard is deleted (the schema rule owns it).
- `af spec lenses [F-NNN]` (`cli.py` + `specgen.cmd_lenses`): with an ID, runs
  `spec.validate` on that feature first (a schema error → its text on stderr, exit 1, no path
  joined), then prints one line per effective slug — `<slug>  project default` or `<slug>
  added` — then `off: <slug> — <reason>` per drop, exit 0; with NO ID, prints the project default set one slug per line (the spec interview's
  one read path); in both forms a `project_defaults` finding (af.json `lenses` non-list,
  empty or non-slug) is printed to stderr and exits 1 — the one read path never reports a
  set the project did not configure; unknown ID → `af spec: unknown id F-NNN`, exit 1; a feature with `owns.code: []` and no entries prints nothing, exit 0. This
  is how every route reads the one function (the alternative — a `python3 -c` one-liner in
  each route — is four copies of one call that a human cannot type).
- `specgen.cmd_new` renders both entry shapes unchanged (strings; `_v` quotes them) — one R7
  row round-trips them; the harvest bar's `lenses` is `[]` stays.
- `gate._wip_limit`: the af.json schema set gains `"lenses"` — a non-empty list of
  `LENS_SLUG_RE` strings; any other value → the existing schema finding, whose text names the
  key; F-003's `tests/test_gate.py` gains one row — genuine co-change.

LOC: 3196 today; estimate +76 (checks +30 incl. the specifics and UTF-8 checks, spec +16
incl. the parser and the list validator, specgen +16, cli +6, gate +4 after the validator
replaces its inline rule), planned as ≈+90 because v1's estimate ran 19% over; ceiling 3300,
margin ≈14. Commit 3's ACTUAL delta is recorded as a dated Notes line before anything else is
proposed (v1's 2026-09-25 precedent). On overshoot the remedy of FIRST resort is a deletion
inside Commit 3's own files: the optional-list-field set is restated at five sites
(`spec._FIELDS`, `spec.validate`, `specgen.TOP_KEYS`, `specgen._render`, `specgen.cmd_new` —
named by the v1 R2 acceptance review) and collapses onto one `spec` table — a net-negative
diff with no new owner; only if that does not fit is `MAX_LOC` raised, by the minimum that
fits, with a LOG entry naming what was weighed — never the entry grammar, the af.json
override or the origin in the message, all of which R7 requires.

### D5 — the altitudes (`skills/spec-writing/SKILL.md`, `skills/planning/SKILL.md`, `skills/implementing/SKILL.md`, `skills/completing/SKILL.md`, `agents/specialist.md`, `agents/critic.md`, `agents/advocate.md`, `docs/ARCHITECTURE_PRINCIPLES.md`, `commands/plan.md`, `commands/spec.md`, `docs/workflow.md`)

- spec-writing 5b: "**Lenses** — the project default set applies to any feature that will own
  code: `./bin/af spec lenses` (no ID) prints it. Ask only for ADDITIONS (list every other
  `docs/lenses/*.md` intent and the catalog in `"${CLAUDE_PLUGIN_ROOT}"/docs/spec-format.md`
  — an adopter carries no copy; directory-source installs only, as D5 labels the lens copy) and for DROPS, each with its one-line reason as
  `<slug>: off — <reason>`; omit the field when the human adds and drops nothing." The `≤3`
  wording, "recommend `testing`" and any hand-derivation of defaults leave. The harvest
  section's `python3 -c` one-liner (it runs `checks._argv`, unrelated to lenses) is untouched.
- planning step 1: "resolve the feature's effective lens set with `./bin/af spec lenses <ID>`
  and load `docs/lenses/<slug>.md` per effective slug. An effective catalog slug with no repo
  doc is COPIED from the plugin's starter (`"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md`;
  verified for directory-source installs only) with every `## Project specifics` value reset
  to `<fill at the first /af:plan>` (the reset is yours, reviewed by the human in this plan's
  commit); then every effective lens doc — copied or already present — that still carries
  that literal has its values filled WITH THE HUMAN in this plan's commit (a default lens
  whose doc is blank is `af check`'s finding for an in-progress feature, so the build cannot
  start on it). A slug outside the catalog follows the JIT research rule as before. Honest
  cost: an adopter's first code-owning plan copies up to seven starters and fills security's
  specifics in one commit — that plan commit may exceed the 5–10 files rule until F-005
  vendors the starters (named on the sunset Notes line too)." The sentence `More than three matched lenses is a named tradeoff
  line in the plan, never a silent load` is DELETED; "one `specialist` per effective lens"
  replaces every "matched lens"; the spawn prompt names the origin: `lens: security (project
  default)` / `lens: data (added)`; the `### Lens self-report` carries one line per effective
  lens.
- implementing template: the `Feature lenses` placeholder line reads "the ## Code-time lines of
  each EFFECTIVE lens doc (`./bin/af spec lenses <ID>`), verbatim, indented"; the per-unit pass
  and the completing skill's step 2b say "per effective lens" and their specialist spawn
  prompts carry the same origin label as the plan panel's — `lens: security (project
  default)` / `lens: data (added)` — so the Commit 5 observable is produced by specified text. `agents/specialist.md` gains one
  sentence under `target: plan`: "Your lens may be a project default the feature never named —
  the spawn prompt says `(project default)` or `(added)`; a default is judged exactly like a
  named lens." `agents/critic.md` and `agents/advocate.md`'s Lens docs paragraph and
  `docs/ARCHITECTURE_PRINCIPLES.md` lines 28–31 say "a lens in the feature's effective set
  (F-023)" instead of "a `lenses:` match" (one phrase each; ARCHITECTURE_PRINCIPLES stays under
  its 8192-byte cap and keeps the R3 pin).
- `commands/plan.md` item 2 and `commands/spec.md`'s interview line replace "selected by the
  feature file's `lenses:` field (≤3 recommended)" with "the effective set (`./bin/af spec
  lenses <ID>`: project defaults for code-owning features plus the file's additions minus its
  reasoned drops)". `./bin/af` is the vendored path every route already uses in adopters.
- `docs/workflow.md`: the spec row's lens sentence, the plan row's panel sentence and the
  build/done rows gain "effective set"; one new sentence names `af spec lenses`.
- F-023's own `lenses: ["simplicity", "testing"]` is DROPPED in Commit 4b (both are defaults;
  the effective set covers them) — stated here so the verifier reads the removal as intended.
- Plugin reload: skill and agent text changes do not reach a running session (F-023's own v1
  acceptance review, note 1). The session that lands Commits 4/4b therefore ENDS, and Commits
  5–6 run in a FRESH session whose implementing skill is the effective-set text; Commit 5's
  verify includes the observable — the per-unit spawn prompts carry `(project default)` and
  count seven — and a count other than seven stops the build with `blocked:` naming it.

### D6 — R9's measurement and the checkpoint

Token source: the Agent tool's completion notification carries a `subagent_tokens` figure per
spawn in this harness (observed on every spawn of this plan's own panel); the session sums it
per altitude. Fallback if a harness reports none: the sidechain JSONL's per-record `usage`
fields; if neither exists the Notes line records spawn counts and `tokens: unmeasured — <why>`
and the LOG decision waits.

Two data points, both recorded as dated SHA-bearing Notes lines before any LOG decision:
- **(c1) the checkpoint's scratch feature** — Commit 7's legs (a)/(b) on `F-002` already run
  `/af:plan` (critic + advocate + seven specialists), one `/af:build` unit and `/af:done`
  under the new semantics with the seven starters present; the Notes line records `plan N
  spawns / T tokens · build per unit N / T · done N / T`, labelled `scratch adopter, one
  unit` (no second scratch run — the one the checkpoint needs anyway is the measurement).
- **(c2) in-repo, F-023 itself** — Commits 5–6's unit passes are docs-only diffs (labelled
  so); F-023's `/af:done` panel over `origin/main...HEAD` is the code-bearing in-repo number,
  and its Notes line states the range's composition (≈90 LOC of `af_lib` plus ~25 prose
  files: fourteen lens docs, skills, agents, commands, docs) beside the figures, and says
  "build altitude: docs-only units only — the code-bearing build number is (c1), scratch",
  so the LOG decision reads exactly the evidence it has.
The scratch adopter is a FRESH repo (`af-ckpt-lenses-2`, `af init` formal, no `docs/lenses/`)
with `F-002`, `F-003`, `F-004` minted in the states named here — v1's `af-ckpt-lenses` was
deleted after its checkpoint. Leg (d) runs FIRST on it so the finding is seen firing: `F-004`
names `product-value` and `data` (both added) and, being code-owning, has the seven defaults
effective — its `/af:plan` therefore copies NINE starters (the honest first-plan cost of
D5); the working-tree order is pinned so the red is produced: flip `F-004` to in-progress, copy
the starters, run `af check --fast` and RECORD the red on `unfilled ## Project specifics` for
`security.md` AND `data.md`, then fill both with the human, run it again green, then commit; and the committed adopter docs carry none of this repo's values (the reset observed);
`product-value.md` is copied with `Depth: product/VISION.md` and no specifics — so the
named-slug copy (`data`, R9(d)'s fill), the Depth-only copy and the default-driven fill are
each observed on the slug the must points at. Leg (a): `F-002`
(code-owning, no `lenses:` entries) → `/af:plan` spawns critic + advocate + seven specialists
in ONE message, each spawn prompt carrying `(project default)`; `F-003` carrying
`type-safety: off — shell-only diff` spawns six. Leg (b): `/af:build` on `F-002` with one unit
runs seven diff specialists; `/af:done` runs seven before the verifier. Any leg that fails is
a framework bug fixed forward in a numbered commit.

### Lens self-report

- **testing**: `must:` lines whose test covers only the happy path: 0 of R1/R6/R7/R8 — R1's
  directory-wide shape rows name the off-shape breaks (a fourth heading; Project specifics
  before Code-time; one or seven specifics lines; a `yes` slug without Code-time; over 6144
  bytes); R6 names the intent mismatch, the surviving "quality is simplicity's territory"
  sentence, a simplicity plan-time count other than five and a code-quality plan-time count
  outside 3–5; R7 names every error path (each bad entry shape → the exact schema error;
  add+drop of one slug → its error; af.json `lenses` non-list, empty, or non-slug → the named
  finding on the `af check` path AND the gate's schema finding; a default with no doc → the
  `(default)` finding; an unfilled specifics doc → its finding, and zero such findings over
  THIS repo's tree; unknown ID → exit 1 with the message; `owns.code: []` → defaults off but
  explicit adds kept); R8's
  text pins are tripwires, honestly labelled. Named error paths and the rows that close them:
  `af spec lenses F-NNN` on a bad af.json `lenses` (R7 with-ID `capsys` row); the blank
  specifics of an ADDED slug (R7 `data` row); unparseable af.json, a non-string af.json
  element, an empty reason after the separator (three R7 rows); a lens doc not readable as
  UTF-8 (R7 row); a schema-invalid `lenses:` entry reaching `af spec lenses` or
  `check_lenses` (two R7 rows). Prose-only: the spawn counts, the fill and the reset — R9's
  legs.
- **simplicity**: new moving parts, one per line — (1) `code-quality` lens doc; (2) nine more
  starter docs; (3) the optional `## Project specifics` section; (4) `DEFAULT_LENSES` + the
  af.json `lenses` key; (5) the `<slug>: off — <reason>` entry grammar; (6)
  `effective_lenses`; (7) `af spec lenses`; (8) the copy-and-reset rule in the planning skill;
  (9) the blank-specifics finding in `check_lenses`; (10) the plugin-reload session boundary
  between Commits 4b and 5 (D5); (11) the origin label contract across CLI, spawn prompts
  and finding text (one spelling). Eleven — (4) counted as one trio (constant + key +
  reader). Deleted or replaced: `code quality
  +` in the simplicity intent; the "Not a lens: quality" sentence; `≤3 recommended` in two
  docs and the spec-writing step; the more-than-three tradeoff sentence; "recommend testing";
  the hand-derivation of defaults at spec time; `check_lenses`' own basename guard (the
  schema rule owns it); "matched lens" → one phrase, "effective lens"; the gate's inline af.json list rule (replaced by the one validator);
  the 2–6 count bound on specifics (dropped — form only). Cheaper alternatives quoted and rejected: no
  subcommand (four one-liner copies, untypeable); defaults written into each feature's
  `lenses:` by `af spec new` (freezes the set per feature, a 25-file project-wide edit); a
  consecutive-words tokenizer for the anti-mirror rule (a check of a check); no `## Project
  specifics` at all with the facts re-asked per plan (D2: project-stable facts, the costlier
  repetition); no af.json override — drops per feature only — refused by R7 itself, the
  human's 2026-10-03 shape. Deletion drill: removing the evolution edits
  checks/spec/specgen/cli/gate, four skills, three agent files, one principles doc, two
  commands, two docs, the test file and ten lens docs — about twenty-five files, five times
  the lens's threshold: the feature IS load-bearing for the altitude wiring by design (four
  altitudes read it), and its deletable core is the five `af_lib` files, `tests/test_lenses.py`
  and `docs/lenses/`.

### Architecture-time self-report

- Coupling: `checks` gains `project_defaults`/`effective_lenses`/the specifics check (checks
  already imports `init` and `spec`); `specgen` gains `cmd_lenses` reading
  `checks.effective_lenses` (specgen already imports `spec` and `init`; `checks` imports
  neither `specgen` nor `cli` — no cycle); `gate` gains one allowed key read through
  `spec.LENS_SLUG_RE`. File jobs unchanged.
- Deep module, narrow interface: callers (four routes, `check_lenses`, the subcommand) know
  one function and its return (a sorted list); the grammar, the defaults and af.json stay
  hidden behind it.
- Design it twice: effective set computed in `spec.validate` (parse-time) vs in `checks`
  (check-time) — parse-time would make `Feature.lenses` lie about the file's bytes; chosen:
  the file keeps the human's entries, `checks` derives.
- Tactical tradeoff, logged: the plugin's specifics starters carry placeholders except where
  this repo itself needs the values (security, filled), and the copy step resets them for an
  adopter — a starter honest about what it does not know, filled at first use under a
  fail-closed finding, never a generated guess.

## Tests

`tests/test_lenses.py` (owned). `CATALOG` gains `code-quality` (14); `LENS_SEEDS` becomes the
14 starters at Commit 6 (R1); `NO_CODE_TIME` unchanged; `lens_shape` accepts the optional
`## Project specifics` section in order with `- <fact>: <value>` lines only and still refuses
any other heading. `lens_catalog` parses the fourth `default` column. `LENS_SEEDS` GROWS with
every doc commit (1: +code-quality; 2: +security, performance, type-safety; 5: +architecture,
product-value, data; 6: +observability, api-compat, privacy) so each starter is asserted from
the commit it lands and R1's node is never green on an unmet claim. Owned pins that MOVE: `test_lenses_field_resolves_fail_closed` (R2's node —
its traversal rows become `spec.validate` schema-error rows and its message assertion gains
`(added)`; its fixture features use `owns.code: []` so no default is resolved against a
missing doc; moves in Commit 3) and `test_altitudes_wired` (R4's node — its more-than-three
and recommend-testing pins leave and its spawn-shape pin stays; moves in Commit 4). Pins have
one owner: R4's node keeps "one specialist per effective lens in the same parallel message";
R8's node pins only what R8 adds. Co-owner rows:
`tests/test_gate.py` (af.json `lenses` key, F-003), `tests/test_cli.py` (`spec lenses` on the
parser surface, F-002), and the pins the plan-time sweep found (grep over `tests/` for `≤3`,
"matched lens", "more than three", "recommend `testing`", "Not a lens", "code quality +" at
plan time, 2026-10-03): `tests/test_plan_command.py:217` pins the planning skill's "one
`specialist` subagent per matched lens" (moves in Commit 4) and `:211` pins commands/plan.md's
"one `specialist` per matched lens" (moves in 4b) — F-009's test, genuine co-change; nothing
pins the `≤3` text Commit 1 removes or the F-016 principles doc's lens paragraph
(`tests/test_architecture_principles.py` pins the closed-eight rule only). The sweep is re-run
before every commit proposal; a pin found broken lands in that commit.

- **R1 `test_seeds_and_catalog_shaped`** (rewritten at Commit 6; until then the existing node
  with `CATALOG` at 14) — all 14 `docs/lenses/<slug>.md` exist; every file passes
  `lens_shape`; the catalog has 14 rows with `none` for exactly simplicity, architecture,
  product-value, security; the "quality is simplicity's territory" sentence is absent; the
  five specifics starters (security, privacy, data, api-compat, observability) carry the
  section with `- <fact>: <value>` lines and the other nine do not; the catalog's `default`
  column marks exactly `checks.DEFAULT_LENSES`. RED against: a starter missing; a fourth
  heading; `## Project specifics` before `## Code-time`; a line not of the `- <fact>: <value>`
  form; a `yes` slug with no `## Code-time`; the catalog at 13; a `default` column that
  disagrees with the constant.
- **R6 `test_code_quality_lens_split`** — `simplicity.md`'s intent equals the catalog cell and
  contains neither `code quality` nor `quality +`, and its `## Plan-time` has exactly five
  question lines; `code-quality.md` has 3–5 plan-time questions and 3–5 Code-time lines each
  ending `(docs/lenses/code-quality.md)` and each containing a `## ` heading text of
  `docs/CODE_QUALITY.md` (parsed from that file); `Depth:` names `docs/CODE_QUALITY.md`; the
  spec-format `lenses` row has no `≤3` (R6's clause, moved from R7 by a dated Notes line);
  the catalog's code-quality intent names
  `docs/CODE_QUALITY.md` and none of the ten headings. RED against: intent left as is; a
  Code-time line naming no heading; `Depth:` dropped; a sixth simplicity question; two or six
  code-quality questions.
- **R7 `test_default_lenses_resolve`** — library rows on `mini_repo`s: a code-owning feature
  with no `lenses:` → `effective_lenses` == the seven defaults sorted; `lenses: []` → seven;
  `["data"]` → eight; `["type-safety: off — shell-only diff"]` → six, and the same with `-`
  and `--` separators; `["data", "data: off — x"]` → the exact schema error; a drop of a
  non-default → unchanged, no error; duplicates → deduped; `owns.code: []` with no entries →
  `[]`; `owns.code: []` with `["data"]` → `["data"]`, and `check_lenses` on such an in-progress
  feature with no `data.md` → the `(added)` finding (RED: an early return on empty
  `owns.code`); `product/af.json` `{"lenses": ["testing"]}` → `["testing"]`; af.json
  `{"lenses": "testing"}`, `{"lenses": []}` and `{"lenses": ["../x"]}` → `project_defaults`
  returns the defaults plus ONE finding naming `product/af.json` and `lenses`, and
  `check_lenses` emits it once per run with no `../x` path ever joined; bad entries (`"Type
  Safety"`, `"testing.md"`, `"type-safety: off"`, `"../x"`) → `spec.validate` returns the exact
  schema error text; `af spec new --json` with `["data", "type-safety: off — x"]` round-trips
  both strings verbatim; `check_lenses` on an in-progress code-owning feature in a
  mini_repo with NO lens docs → the exact sorted list of SEVEN `(project default)` findings,
  and the exact six when `security: off — <reason>` is present (a membership check would pass
  a loop that stops at the first); a `security.md` carrying `<fill at the first /af:plan>` →
  the `unfilled ## Project specifics` finding for the in-progress feature and none for a
  backlog one; the same finding for an ADDED slug — `owns.code: []`, `lenses: ["data"]`,
  `data.md` with the literal (RED: the scan living in the default branch only); a lens doc
  with a latin-1 byte → the `not readable as UTF-8` finding, no traceback; a feature with
  `lenses: ["../x"]` → the schema finding only and no `docs/lenses/../x.md` lookup
  (`check_lenses` skips it); af.json `{"lenses": [1]}` → the named finding (RED: `re.match`
  on an int raising); malformed af.json → `project_defaults` returns the defaults and no
  finding, without raising; `"type-safety: off — "` and `"type-safety: off —  "` → the exact
  schema error (empty reason); `check_lenses(REPO, load_features(REPO))` over THIS repo's real tree →
  zero `unfilled` findings (the dogfood wall asserted, not assumed); The gate rows live in
  `tests/test_gate.py` only (F-003's co-owner row, one owner per pin): a range adding
  `{"lenses": ["testing"]}` with a decisions line → clean, `{"lenses": "testing"}`,
  `{"lenses": []}` and `{"lenses": ["../x"]}` → the schema finding naming `lenses` (RED: a
  str-only gate check). `specgen.cmd_lenses` through its function with `capsys`: no ID → the
  seven defaults one per line, exit 0; no ID with af.json `{"lenses": []}` → the
  `project_defaults` finding text on stderr, exit 1, empty stdout; WITH an ID and af.json
  `{"lenses": "testing"}` → the same finding on stderr, exit 1, empty stdout (RED:
  `cmd_lenses` reading only `effective_lenses`' slugs); with an ID whose `lenses:` carries
  `"../x"` → the schema error on stderr, exit 1, no path joined; unknown ID → stderr `af spec:
  unknown id F-999`, exit 1; `owns.code: []` with no entries → empty stdout, exit 0.
  ONE subprocess row with the exact expected stdout: `bin/af spec lenses F-001` on a fixture
  with `["data", "type-safety: off — shell-only"]` prints
  `code-quality  project default\ndata  added\nperformance  project default\nresilience  project default\nsecurity  project default\nsimplicity  project default\ntesting  project default\noff: type-safety — shell-only\n`
  exit 0. RED against: defaults applied when owns.code is empty; adds dropped when owns.code
  is empty; drops ignored (`set(base) | adds - drops`); the off-regex accepting a reasonless
  entry or `Type Safety`; af.json `lenses` ignored or unguarded; the gate rejecting the key;
  the specifics finding dropped.
- **R8 `test_altitudes_consume_effective_set`** — content tripwires for what R8 ADDS, landing
  in two parts so no row ever precedes the text it pins: the skill/agent/principles rows in
  Commit 4, the three command/workflow rows appended in 4b:
  spec-writing 5b carries `<slug>: off — <reason>` and `./bin/af spec lenses` (no trailing
  ID), no `≤3`, no "recommend `testing`"; planning step 1 carries `./bin/af spec lenses <ID>`,
  the copy-and-reset rule with `"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md` and `<fill at
  the first /af:plan>`, `(project default)`, and NOT the exact sentence `More than three
  matched lenses is a named tradeoff line in the plan, never a silent load`; implementing's
  Feature lenses line and the completing skill's 2b carry "effective" and "project default"
  (their spawn-prompt origin label); `agents/specialist.md` carries "project default"; critic, advocate and ARCHITECTURE_PRINCIPLES carry "effective
  set"; `commands/plan.md` and `commands/spec.md` carry `af spec lenses`; `docs/workflow.md`
  names `af spec lenses` once. RED against: any one surface left on "matched lens"/"≤3"/
  "lenses: match".
- **Not asserted by pytest**: that a session spawns seven specialists, fills specifics with the
  human, resets them on copy, or records the measurement — R9's legs, human PR review and the
  verifier own them; that starter QUESTIONS are good — human PR review of the doc commits.

## Commits

Status: `shipped` → `in-progress` rides Commit 1 (the first content commit — F-020's re-open
precedent, 94c06ce; the gate's `status_flip` requires an owned file in the diff) and back to
`shipped` at `/af:done` with the review, in this one PR. Honest label on the wall: from the
spec commit (4314dfa) until the last of the R6/R7/R8 nodes exists, `./bin/af check --all
--strict` is red on exactly F-023's not-yet-built `test:` nodes — the inherent state of a
shipped feature's evolution the F-012 follow-up names. Every unit's verify is TWO commands and
EXIT STATUS is the gate, never a pipe: `./bin/af check --all --strict; echo "exit $?"` and
`python3 -m pytest -q; echo "exit $?"`. From Commit 4 on both print `exit 0`. For Commits 1–3
the checker's exit is `1` (a `2` or a traceback is a crash, red) and its stdout is DIFFED
against a pinned here-doc holding exactly the unbuilt `tests:` lines for that commit
(`tests: product/features/F-023-specialist-lenses.md: F-023 R7 …` — the line format is
`<check>: <path>: <message>`, cli.py line 166) plus the `af check: N finding(s)` summary —
`R7` and `R8` after Commits 1–2, `R8` after Commit 3; `pytest` must print `exit 0` at EVERY
commit (no shipped or co-owner node ever fails — the moving pins land in the commit
that breaks them). Docs land BEFORE the code that resolves defaults, and this repo's
`security.md` is filled BEFORE the finding that would flag it exists. The pre-commit hook runs
`./bin/af check --fast --changed` (`.githooks/pre-commit` line 6) — no test execution — so
Commits 1–3 pass it honestly; nothing is committed with `--no-verify`. `LENS_SEEDS` grows per
doc commit, so R1's node asserts exactly the starters that exist at each commit. Co-owner `co_change`
findings over the range (F-001 spec-format, F-002 cli, F-003 gate, F-008/F-009/F-011/F-012
skills and agents, F-016 ARCHITECTURE_PRINCIPLES, F-007 commands) are listed by the gate
preview before `/af:done`; the ones whose tests move genuinely clear themselves, the rest are
the human's `Sync-Waived:` trailer as in PR #74.

1. **`feat(F-023): code-quality lens split from simplicity; the template's Project specifics; in-progress`**
   — `docs/lenses/code-quality.md`, `docs/lenses/simplicity.md`, `docs/spec-format.md` (D1,
   D2), `tests/test_lenses.py` (R6 node, `lens_shape`'s third section, `CATALOG` 14), the
   feature file (status flip). 5 files. Unbuilt after: R7, R8.
2. **`docs(F-023): starters — security (filled for this repo), performance, type-safety`** —
   three docs (D3; `security.md`'s specifics values drafted by the session and confirmed by
   the human at the commit proposal — D2). The seven default docs now exist. 3 files. Unbuilt
   after: R7, R8.
3. **`feat(F-023): effective lens set — defaults, reasoned drops, af spec lenses`** —
   `af_lib/checks.py`, `af_lib/spec.py`, `af_lib/specgen.py`, `af_lib/cli.py`, `af_lib/gate.py`
   (D4), `tests/test_lenses.py` (R7 node; R2's node moved), `tests/test_gate.py`,
   `tests/test_cli.py`, `docs/checks.md` (the three new finding texts and `af spec lenses` in
   the `lenses` row — co-owned by F-002 and F-024, whose tests move here and whose docs this
   is). 9 files. Unbuilt after: R8. The specifics finding is silent here (the only default
   specifics doc is filled) — the R7 dogfood row asserts it. BEFORE this commit is proposed,
   one structured question to the human (recorded as a dated Notes line): an existing adopter
   with shipped code-owning features and no `docs/lenses/` goes red on seven `(project
   default)` findings per feature at `af init --upgrade` until a plan copies the starters —
   accept that consequence now, or pull F-005's vendoring forward first? A "pull forward"
   answer sets `blocked:` naming F-005; the check itself is never weakened. Commit 3's actual
   LOC delta is recorded as a dated Notes line (A5).
4. **`docs(F-023): the altitudes read the effective set`** — four skills,
   `agents/specialist.md`, `agents/critic.md`, `agents/advocate.md`,
   `docs/ARCHITECTURE_PRINCIPLES.md` (D5), `tests/test_lenses.py` (R8 node's skill/agent/
   principles rows; R4's node moved — its `More than three matched lenses` and `recommend
   \`testing\`` pins at lines 304/354), `tests/test_plan_command.py` (F-009's `:217` pin on the
   planning skill) — 10 files. Unbuilt after: none; `./bin/af check --all
   --strict` exits 0 from here on, pytest green.
   **4b `docs(F-023): commands and workflow read the effective set; pins follow`** —
   `commands/plan.md`, `commands/spec.md`, `docs/workflow.md`, `tests/test_lenses.py` (the R8
   node's three command/workflow rows appended), the feature file (`lenses:` field dropped;
   the copy-clause sunset Notes line naming the >10-files first-plan cost; one dated pointer
   clause on R5 — "v1 checkpoint 2026-09-26; the spawn shape is R9's now" — and a one-line
   superseded marker at the head of `## Why`), `tests/test_plan_command.py` (F-009's `:211`
   pin). ≤10 files.
   Then the session ENDS (D5 plugin reload).
5. **`docs(F-023): starters — architecture, product-value, data`** — fresh session; 3 files;
   the per-unit pass runs seven specialists with `(project default)` in each spawn prompt
   (the D5 observable) — (c2) docs-only data point.
6. **`docs(F-023): starters — observability, api-compat, privacy; R1 asserts all fourteen`** —
   three docs plus `tests/test_lenses.py` (`LENS_SEEDS` → 14, the specifics presence rows).
   4 files.
7. **ACTIVATION CHECKPOINT** (R9; dated SHA-bearing Notes lines via `af spec evolve`): scratch
   adopter with `F-002` (code-owning, no entries), `F-003` (`type-safety: off — shell-only
   diff`), `F-004` (`product-value` added); legs (d), (a), (b) in that order per D6, fresh
   session per leg; the (c1) measurement line recorded from legs (a)/(b).
8. **`chore(F-023): acceptance review (verifier: match @ <sha>) + shipped flip`** — `/af:done
   F-023`; its seven-specialist panel is the (c2) code-bearing data point, recorded as a Notes
   line before the verifier spawn.
9. **`docs(F-023): LOG — the merged-pass decision from R9(c)`** — the HUMAN decides from the
   (c1)/(c2) Notes lines and the session appends the dated LOG entry (PR #74's
   `docs(F-024): decision log entry` is the in-PR precedent); a human who defers says so, and
   R9(c)'s must is reworded by a dated Notes line to "recorded, and the decision scheduled as
   a dated LOG entry" so the verifier is never asked to match a decision that does not exist.
   Rides this PR after the flip (the LOG is not an owned file; the gate's drift check ignores
   it).

## Review

**Run 1 — escalated at round 3**

**Round 1** — critic: reject (14 findings: 3 blockers C1–C3, 5 major, 6 minor); advocate:
qualified yes (11 findings, protect set of 10); specialist testing: shippable-once-fixed (7
findings, 4 major, 0 blockers); specialist simplicity: shippable-once-fixed (6 findings, 3
major, 0 blockers). Three blockers were raised, so this round cannot converge regardless of
the planner's dispositions: all three are accepted and applied below, and round 2 audits them.
Result: **not converged: blocker**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | shipped R4 (and R2, ## Why) contradict R8; Commit 3 would turn R4's node red while the plan calls the wall green (blocker) | accepted — feature file: R2/R4 reworded via the plan-commit Notes line (clauses R8 supersedes become pointers); §Tests names `test_altitudes_wired` as an owned pin that moves (Commit 4) |
| C2 | commit order resolves defaults before four default docs exist; every "red only on" claim false; the verify is an eyeball rule (blocker) | accepted — §Commits reordered (docs 1–2 before the D4 code in 3); the per-unit verify is a pinned command whose output is `0`; §Commits names the order |
| C3 | plan and feature file disagree on the status flip; precedents cited for opposite behaviours (blocker) | accepted — F-020's re-open (94c06ce) is the precedent: the flip rides Commit 1, back to shipped at /af:done, one PR; the feature's Notes line corrected by a dated line; §Commits |
| C4 | dogfood collision: this repo's lens docs are both plugin starters and project docs; the fill never activates here or adopters inherit our facts (major) | accepted — §D2: fact names are the starter's, values the project's; copy RESETS values; this repo's `security.md` is filled in Commit 2 (round 2 moved it from "the first in-repo plan after merge"); R1 asserts form, never the literal |
| C5 | unfilled placeholder accepted indefinitely — fail-open (major) | accepted — §D4 `check_lenses` emits `unfilled ## Project specifics` for an ACTIVE feature's effective lens doc; R7's must names it (round 2); §Tests R7 rows |
| C6 | af.json lens slugs bypass the basename guard; non-list unpinned (major) | accepted — §D4 `project_defaults` returns `(slugs, findings)` with the slug guard and the non-list/empty/non-slug finding; §Tests R7 rows |
| C7 | the spec altitude reads constants by hand, not the one function (major) | accepted — §D4 `af spec lenses` with no ID prints the project defaults; §D5 5b calls it; §Tests R7/R8 |
| C8 | R9(c) measures a scratch toy and names an unverified token source (major) | accepted — §D6: token source named (`subagent_tokens` in the Agent completion notification) with fallbacks; two data points, scratch labelled, F-023's own done panel the in-repo one |
| C9 | `${CLAUDE_PLUGIN_ROOT}/docs/lenses/` proven for directory-source installs only (minor) | accepted — §Scope exclusion and §D5 honest label |
| C10 | entry-grammar edge cases unpinned (add+drop, duplicates, af.json `[]`, separator) (minor) | accepted — §D4 pins each; §Tests R7 rows |
| C11 | "ACTIVE" undefined in the inputs (minor) | accepted — §D4 names `checks.ACTIVE = ("in-progress", "shipped")` and says graduating changes nothing |
| C12 | Commit 7 feature count; origin of a lens not carried to the specialist (minor) | accepted — §D6 names F-002/F-003/F-004; `af spec lenses` prints `default`/`added`; the spawn prompt carries `(project default)`; §Tests R8 pins it |
| C13 | `./bin/af` in adopter-facing skills (minor) | rejected — `./bin/af` is the vendored path every existing route uses in adopters (commands/spec.md: "the vendored ./bin/af does every write"); §D5 says so |
| C14 | Project specifics bounds differ between D2 and the R1 test (minor) | accepted — §D2 `lens_shape` enforces 2–6 `- <fact>: <value>` lines; §Tests R1 RED rows one and seven lines |
| A1 | sequencing: defaults on before the default docs exist | accepted with C2 — §Commits order |
| A2 | status contradiction plan vs feature file | accepted with C3 — flip rides Commit 1 (F-020 precedent), not "stays shipped" |
| A3 | token-usage mechanism referenced, not shown to exist | accepted — §D6 names the field and the fallback |
| A4 | scratch toy vs "one real feature" | accepted — §D6 two data points, the scratch one labelled |
| A5 | stale "lenses: match" wording in ARCHITECTURE_PRINCIPLES and critic/advocate | accepted — §D5 one phrase each, Commit 4 |
| A6 | Commit 3 (now 4) can exceed ten files | accepted — §Commits 4/4b split |
| A7 | LOC overshoot remedy order | accepted — §D4: a logged raise, never the grammar (round 2 removed the phantom deletions) |
| A8 | fill-at-first-plan must be labelled best-effort | superseded — C5 makes it gated; §D2 says fail-closed; the copy-time RESET is the best-effort part and is labelled (round 2, r2A10) |
| A9 | net replacement must stay visible | noted — §Lens self-report lists the deletions |
| A10 | nothing compensates for agent behaviour | noted |
| A11 | F-023's own `lenses:` becomes redundant | accepted — §D5 drops the field in Commit 4b, stated for the verifier |
| testing-1 | R4's shipped node pins what D5 deletes (major) | accepted with C1 |
| testing-2 | "Type Safety" passes the bare-slug rule the R7 row expects to fail (major) | accepted — §D4 `LENS_SLUG_RE` is the one slug definition; `testing.md` added as a negative row |
| testing-3 | `set(base) \| adds - drops` precedence drops nothing (major) | accepted — §D4 `(set(base) \| adds) - drops`; add+drop row |
| testing-4 | af.json slugs bypass the guard (major) | accepted with C6 |
| testing-5 | 2–6 bound unenforced (minor) | accepted with C14 |
| testing-6 | five-question count, `lenses: []`, af.json `[]`, empty-output CLI case unpinned (minor) | accepted — §Tests R6/R7 rows; af.json `[]` is a finding, not an opt-out |
| testing-7 | self-report inaccurate; "tradeoff" negative pin risks a false red; subprocess stdout not literal (minor) | accepted — §Lens self-report rewritten; §Tests R8 pins the exact deleted sentence; R7's subprocess row carries the literal stdout |
| simplicity-1 | second derivation of defaults at the spec altitude (major) | accepted with C7 |
| simplicity-2 | the cost is measured after the wiring it informs (major) | accepted in round 1 as a scratch run before Commit 4; round 2 (r2-simplicity-6, r2C6, r2A9) found that run duplicated the checkpoint and would measure JIT minting — the fix is REVERSED: the checkpoint's own run is the scratch number (§D6), the wiring lands per R8 and the measurement informs the LOG decision, which the human chose |
| simplicity-3 | Project specifics duplicates VISION for product-value (major) | accepted — §D2 rule "a specifics line only for a fact with no repo home"; product-value → `Depth: product/VISION.md`, no section |
| simplicity-4 | code-quality intent cell enumerates the ten headings (minor) | accepted — §D1 intent names the file only |
| simplicity-5 | copy rule has no sunset; first-plan cost unstated (minor) | accepted — §Scope sunset sentence, recorded in this PR as a Notes line at Commit 4b (round 2 tightened it from "the next groom"); §D5 honest cost |
| simplicity-6 | eight-consecutive-words tokenizer is a check of a check (minor) | accepted — deleted; §D1 heading-name rule plus PR review |

**Round 2 (audit)** — critic: reject (12 findings: 1 new blocker r2C1, upholds C2, withdraws
C1 and C3; 3 major, 5 minor); advocate: qualified yes (11 findings; upholds C2, withdraws C1
and C3; protect set of 10); specialist testing: reject (6 findings; upholds C1 on a residual
and C2, withdraws C3; 2 major, 1 minor); specialist simplicity: reject (8 findings: 1 new
blocker r2-simplicity-1, upholds C2, withdraws C1 and C3; 3 major, 1 minor). Audit clause (1):
every round-1 "accepted" disposition was found in its named section, with four pointer slips
(r2C8) and one phantom deletion (r2C5/r2A5/r2-simplicity-5) corrected below. Clause (2): C1
withdrawn by three reviewers and upheld by one on a residual (the R4 pin moving one commit
after the text it pins — fixed below), C3 withdrawn by all four, C2 upheld by all four on the
same residual as the two new blockers: the blank-specifics finding (added in round 1 for C5)
would fire on every code-owning feature in THIS repo from Commit 3, because `security` is a
default and this repo's own `security.md` was to ship blank until a post-merge plan. One fact,
three IDs (C2 upheld, r2C1, r2-simplicity-1), one fix: fill this repo's `security.md` values
in Commit 2 with the human (the plan's own values-are-the-project's rule), delete the
post-merge leg, and assert zero `unfilled` findings over this repo's tree in R7. Blockers were
raised and upheld this round, so it cannot converge; round 3 (the cap) audits the applications
below. Result: **not converged: blocker**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | the specifics finding reds this repo's wall from Commit 3 through merge (blocker) | accepted — §D2 this repo's `security.md` filled in Commit 2 with the human; post-merge in-repo leg deleted from §D6/§Commits; §Tests R7 dogfood row; §Commits 3 states the finding is silent |
| r2C2 | upholds C2 (blocker), narrowed: Commit 4 red between 4 and 4b; "Unbuilt after" missing for 4 | accepted — §Commits: `tests/test_lenses.py` (R4 pin move, R8 node) rides Commit 4; `commands/plan.md`+`commands/spec.md` move to 4b; "Unbuilt after: none" at 4; exit-0 claim from 4 |
| r2C3 | withdraws C1 | — closed (residual ruled under r2C2 / r2-testing-1) |
| r2C4 | withdraws C3 | — closed |
| r2C5 | plan contradicts itself on the harvest `python3 -c` one-liner; phantom deletion in the ledger and the LOC remedy (major) | accepted — the one-liner is struck from the self-report ledger, the LOC remedy and Commit 3's files (§D5 says it is unrelated and untouched); §D4 remedy = a logged raise |
| r2C6 | (c1) would measure seven JIT research passes, not reviews (major) | accepted — (c1) as a separate run is deleted; §D6 (c1) = the checkpoint's own legs (a)/(b) with the seven starters present |
| r2C7 | (c2) assumes the build session runs the post-Commit-4 skill (major) | accepted — §D5 plugin-reload paragraph: the session ends after 4b, Commits 5–6 in a fresh session, Commit 5's verify includes the `(project default)` seven-spawn observable, else `blocked:` |
| r2C8 | four disposition pointers wrong (minor) | accepted — round-1 table pointers corrected (C1 → Commit 4; C2 → §Commits; A11 → 4b; C4's in-repo leg deleted) |
| r2C9 | R4 and R8 double-pin the spawn-shape string (minor) | accepted — §Tests: R4's node keeps the spawn-shape pin, R8's node pins only R8's additions |
| r2C10 | code-quality plan-time count and `af spec new` round-trip untested (minor) | accepted — §Tests R6 (3–5, RED at two or six) and R7 (round-trip row) |
| r2C11 | reset-on-copy is unlabelled prose; leg (d)'s red-then-green only observable once (minor) | accepted — §D2/§D5 label the reset best-effort carried by human PR review; §D6 runs leg (d) FIRST |
| r2C12 | (c1) informs nothing pinned (minor) | accepted by deletion — §Scope: the measurement gates no commit; it informs the LOG decision the human chose |
| r2A1 | withdraws C1; 4 vs 4b drift | accepted — §Tests/§D5/§Commits say the same commit for each move |
| r2A2 | upholds C2 (blocker) on the specifics residual | accepted with r2C1 — fixed by filling, never by narrowing ACTIVE or relabelling |
| r2A3 | withdraws C3 | — closed |
| r2A4 | disposition audit: two dishonest residues (phantom deletion, 4/4b drift) | accepted with r2C5 and r2A1 |
| r2A5 | phantom deletion; plan ≈+84 with ~20 margin | accepted — §D4 LOC paragraph |
| r2A6 | the ninth moving part has no home in the spec (major) | accepted — R7's must gains the unfilled-specifics clause (feature file, dated Notes line) |
| r2A7 | adopter upgrade consequence unnamed (new) | accepted — §Scope vendoring exclusion names it and the upgrade path |
| r2A8 | R2's node fixture under R7 semantics (major) | accepted — §Tests: R2's node moves in Commit 3, fixtures `owns.code: []` |
| r2A9 | (c1) preconditions; (c2) docs-only label | accepted — (c1) is the checkpoint run with starters present; §D6 labels Commits 5–6 docs-only and the done panel code-bearing |
| r2A10 | reset-on-copy becomes load-bearing once this repo's values are real (minor) | accepted — §D2 label; §D6 leg (d) checks the adopter doc carries none of this repo's values; §Architecture self-report reworded |
| r2A11 | intent survives | noted |
| r2-testing-1 | upholds C1 (blocker) on the Commit 4/4b residual | accepted with r2C2 |
| r2-testing-2 | upholds C2 (blocker): the specifics finding reds the repo; verify's second clause still a reading | accepted with r2C1; §Commits pins pytest green at every commit and the exact unbuilt lines per commit |
| r2-testing-3 | withdraws C3 | — closed |
| r2-testing-4 | R2's node moves unlisted (major) | accepted with r2A8 — §Tests "Owned pins that MOVE" |
| r2-testing-5 | `owns.code: []` + explicit adds unpinned; fail-open shortcut (major) | accepted — §D4 adds apply regardless; §Tests R7 row and RED break |
| r2-testing-6 | three subprocess rows; CLI empty-output case unlisted; `yes`-slug RED row missing (minor) | accepted — §Tests R7: one subprocess row, the rest through `cmd_lenses` with `capsys`; R1 RED row added |
| r2-simplicity-1 | the ninth part reds the repo from Commit 3 (blocker); the part itself earns its keep | accepted with r2C1 |
| r2-simplicity-2 | upholds C2 (blocker): R2's node unlisted; Commit 4 window; `lenses:` drop said twice | accepted with r2C2/r2A8; `lenses:` drop is 4b everywhere |
| r2-simplicity-3 | withdraws C1 | — closed |
| r2-simplicity-4 | withdraws C3 | — closed |
| r2-simplicity-5 | phantom one-liner deletion; guard double-counted; Commit 3 file list (major) | accepted with r2C5 |
| r2-simplicity-6 | (c1) duplicates the checkpoint run and its number is contaminated (major) | accepted — (c1) deleted as a separate run; round-1 simplicity-2's timing fix reversed and recorded as such in the round-1 table |
| r2-simplicity-7 | no fewer-parts alternative quoted for the specifics subsystem (major) | accepted — §D2 quotes the no-section design and why it loses; §Lens self-report lists it |
| r2-simplicity-8 | the copy rule's sunset is a promise to a future session (minor) | accepted — §Scope: the sunset is a Notes line in Commit 4b of THIS PR |

**Round 3 (audit, the cap)** — critic: shippable-once-fixed (10 findings; withdraws C2 and
r2C1; 2 major, 6 minor); advocate: qualified yes (12 findings; withdraws C2, r2C1 and
r2-simplicity-1; protect set of 11); specialist testing: reject (5 findings; **upholds C1
(blocker)** on the Commit 4/4b residual, withdraws C2; 3 minor); specialist simplicity:
shippable-once-fixed (6 findings; withdraws r2-simplicity-1 and C2; 1 major, 3 minor). Audit
clause (1): every round-2 disposition was found in its named section; one pointer slip
(§Scope "Commit 4" → 4b) corrected. Clause (2): C2, r2C1 and r2-simplicity-1 are withdrawn by
every reviewer who ruled on them — closed. C1 is withdrawn by three reviewers (its spec half
was closed in round 2) and UPHELD by the testing specialist on one residual the round-2 fix
created: the R8 node's three command/workflow rows landed in Commit 4, one commit before the
files they pin (moved to 4b for the file budget), so Commit 4 would be pytest-red against the
plan's own "green at every commit" rule — the same fact the critic (r3C3), the advocate
(r3A3) and the simplicity specialist (r3-simplicity-3) rate major. Every round-3 finding is
accepted and applied above (the three rows now land in 4b; the per-commit `grep -v` filter;
the gate's `../x` row; `af spec lenses` failing closed on a bad af.json `lenses`; the `≤3`
clause moved from R7 to R6; a Commit 9 for R9(c)'s LOG decision; the origin label at every
altitude; `F-004` naming `data`; the R1 honesty sentence; the ten-part count). The convergence
test fails on (a) and (c): one verdict is `reject` and one blocker was upheld in the capped
round. The planner never judges its own blocker: **outcome: escalated** — the standing finding
is the testing specialist's `r3-testing-1 — upholds C1` with its fix already applied; a human
clears `blocked:` with a dated Notes line and `/af:plan F-023` starts Run 2 from this file.

| # | Finding (severity) | Disposition |
|---|---|---|
| r3C1 | withdraws C2 | — closed |
| r3C2 | withdraws r2C1 | — closed |
| r3C3 | R8's node in Commit 4 pins three 4b files; Commit 4 pytest-red (major) | accepted — §Tests R8 split into Commit-4 rows and 4b rows; §Commits 4/4b; co-owner pins "land in the commit that breaks them" |
| r3C4 | R9(c)'s LOG decision has no commit (major) | accepted — §Commits 9: the human decides from the (c1)/(c2) lines, or defers by a dated Notes line rewording R9(c) |
| r3C5 | §Scope says Commit 4 for the sunset line (minor) | accepted — 4b |
| r3C6 | `af spec lenses` drops `project_defaults`' findings (minor) | accepted — §D4 stderr + exit 1 in both forms; §Tests R7 `capsys` row |
| r3C7 | Commit 5's observable is produced by no specified text (minor) | accepted — §D5 origin label in the implementing/completing spawn prompts; §Tests R8 pins "project default" there |
| r3C8 | leg (d) fills a slug the must does not name (minor) | accepted — §D6 `F-004` names `product-value` and `data`; the fill observed on `data` |
| r3C9 | gate rows double-pinned; R7's `≤3` clause unwatched by R7's node (minor) | accepted — §Tests gate rows in `tests/test_gate.py` only; the clause moved to R6 (feature file, dated Notes line) |
| r3C10 | R1's node green on a partly-met must until Commit 6 (minor) | accepted — §Commits honesty sentence |
| r3A1 | disposition audit clean, two slips | accepted with r3C5/r3A3 |
| r3A2 | withdraws C2, r2C1, r2-simplicity-1 | — closed |
| r3A3 | the 4/4b pin residual (major) | accepted with r3C3 |
| r3A4 | §Scope pointer (minor) | accepted with r3C5 |
| r3A5 | decision 1 honoured; the reversal protected | noted |
| r3A6 | (c2) label names the range's composition (minor) | accepted — §D6 |
| r3A7 | scratch adopter provenance unstated (minor) | accepted — §D6 names a fresh `af-ckpt-lenses-2` |
| r3A8 | leg (d) copies nine docs, not two (minor) | accepted — §D6 |
| r3A9 | protect set survived | noted |
| r3A10 | nothing compensates for agent behaviour | noted |
| r3A11 | no scope cowardice | noted |
| r3A12 | the adopter trigger is re-vendoring, not plugin upgrade (minor) | accepted — §Scope |
| r3-testing-1 | **upholds C1 (blocker)** — the R8 node lands one commit before three surfaces it pins | accepted and applied with r3C3 — STANDING at the cap (the planner never closes its own blocker) |
| r3-testing-2 | withdraws C2; the filter is constant per commit (minor) | accepted — §Commits per-commit `<unbuilt>` alternation, none from Commit 4 |
| r3-testing-3 | the gate's `lenses` rows cannot see a str-only check (minor) | accepted — `tests/test_gate.py` gains `["../x"]` |
| r3-testing-4 | `af spec lenses` with no ID and a bad af.json unspecified (minor) | accepted with r3C6 |
| r3-testing-5 | R7's `≤3` clause unproven by R7's node (minor) | accepted with r3C9 — moved to R6 |
| r3-simplicity-1 | withdraws r2-simplicity-1 | — closed |
| r3-simplicity-2 | withdraws C2 | — closed |
| r3-simplicity-3 | the 4/4b pin residual (major) | accepted with r3C3 |
| r3-simplicity-4 | §Scope pointer (minor) | accepted with r3C5 |
| r3-simplicity-5 | ledger one round stale: the reload boundary; part (4) a trio (minor) | accepted — §Lens self-report counts ten |
| r3-simplicity-6 | no alternative quoted for the af.json override (minor) | accepted — §Lens self-report names it as refused by R7 |

(run 1 outcome: escalated (round 3))

**Run 2** — started 2026-10-03 after the human cleared `blocked:` (feature Notes, same date); the
draft above carries every Run 1 disposition, including the fix for the standing finding.

(pending — the Run 2 panel reads this file)

**Run 2, Round 1** — critic: shippable-once-fixed (14 findings, 4 major, 10 minor, 0
blockers; confirms the Run 1 standing finding closed); advocate: qualified yes (12 findings,
protect set of 12); specialist testing: shippable-once-fixed (6 findings, 2 major, 4 minor, 0
blockers; confirms the standing finding closed); specialist simplicity: shippable-once-fixed
(6 findings, 2 major, 4 minor, 0 blockers). Every verdict is in its accepting set, no blocker
was raised, no finding's suggested fix is forbidden by another reviewer's finding or the
PROTECT SET (simplicity-1 asks for the alternative to be weighed and its losing sentence
written, which is what §D2 now does; simplicity-6's dropped count bound touches nothing the
set protects). Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | the one function returns a sorted list but its callers need origin and drops — re-parsing sites (major) | accepted — §D4 `spec.parse_lens_entries` is the ONE parser; `effective_lenses` returns `(slugs, origin, drops)`; one origin spelling; LOC restated |
| C2 | the per-commit verify pipe fails open on a crash (major) | accepted — §Commits: exit status is the gate (`echo "exit $?"`), stdout diffed against a pinned here-doc for Commits 1–3; line format confirmed from cli.py |
| C3 | behaviour on a schema-invalid entry unspecified; path-join open (major) | accepted — §D4: callers run on validated features only, `cmd_lenses` validates first and exits 1, `check_lenses` skips such a feature; two R7 rows |
| C4 | the overshoot remedy is a budget raise (major) | accepted — §D4: the five-site optional-list-field collapse is the remedy of first resort; raise by the minimum, second; Commit 3's actual delta recorded first |
| C5 | docs/checks.md in no commit (minor) | accepted — Commit 3 (9 files) |
| C6 | no plain file lists the seven defaults (minor) | accepted — §D1 `default` column in the catalog, pinned to `checks.DEFAULT_LENSES` by an R1 row |
| C7 | `LENS_SEEDS` frozen until Commit 6 manufactures the R1 label (minor) | accepted — §Tests: `LENS_SEEDS` grows per doc commit; the honesty label is gone |
| C8 | co-owner pin discovery deferred and narrow (minor) | accepted — §Tests names the sweep's findings (test_plan_command :211/:217, nothing on `≤3`, F-016's test pins the closed eight only); re-run before every proposal |
| C9 | leg (d)'s red depends on an unstated order (minor) | accepted — §D6 working-tree order pinned |
| C10 | R5 and ## Why carry v1 semantics without a pointer (minor) | accepted — Commit 4b: R5 pointer clause and a superseded marker on ## Why |
| C11 | the per-doc read's crash path (minor) | accepted — §D4 `not readable as UTF-8` finding; R7 row |
| C12 | adopter red-on-upgrade is a product decision taken for the human (minor) | accepted — §Commits 3: a structured question before Commit 3, recorded; "pull vendoring forward" sets `blocked:` naming F-005; the check is never weakened |
| C13 | how Commits 1–3 clear the pre-commit hook (minor) | accepted — §Commits: the hook runs `--fast --changed`, no tests; no `--no-verify` |
| C14 | 5b points at a catalog path adopters lack (minor) | accepted — §D5 names `${CLAUDE_PLUGIN_ROOT}/docs/spec-format.md` with the directory-source label |
| A1–A3 | the three human decisions honoured | noted |
| A4 | ten parts each with a named replacement; Run 2 must be net-neutral | accepted as a rule — every fix here names what it replaces (C1 replaces re-parse sites; simplicity-4 replaces the gate's inline rule; simplicity-6 deletes a bound); part count is eleven only because the origin contract was already there uncounted |
| A5 | the raise must not be the first responder; record Commit 3's delta first | accepted — §D4 and §Commits 3 |
| A6 | first-plan cost collides with 5–10 files (minor) | accepted — §D5 clause and the 4b sunset line; no split-the-copy rule |
| A7 | the specialist sentence is pre-emptive prose | noted — kept at one sentence; no further "judge it like X" lines |
| A8 | (c2) has no in-repo code-bearing build number (minor) | accepted — §D6 (c2) Notes line clause |
| A9 | dead-reference check on `af init --upgrade` and `af spec evolve` | confirmed at plan time — both exist (cli.py `--upgrade`, `evolve` subparser) |
| A10–A12 | tolerance must only shrink; `[]` is a finding; the dogfood fill is not reopened | noted |
| testing-1 | with-ID form of a bad af.json unpinned (major) | accepted — §D4 both forms fail closed; §Tests R7 `capsys` row |
| testing-2 | blank specifics pinned for a default slug only (major) | accepted — §D4 "defaults and added slugs alike"; §Tests R7 `data` row |
| testing-3 | the `(default)` row's oracle passes on a partial emission (minor) | accepted — §Tests R7 exact seven / exact six |
| testing-4 | unparseable af.json, non-string element, empty reason unpinned (minor) | accepted — §D4 and three R7 rows |
| testing-5 | pin-move window narrower than the breaking edits (minor) | accepted with C8 — the sweep ran at plan time and is re-run before every proposal |
| testing-6 | self-report says "none" where gaps exist (minor) | accepted — §Lens self-report lists each error path with its row |
| simplicity-1 | reset-on-copy has no quoted alternative (major) | accepted — §D2 quotes the values-outside-the-plugin design and why it loses |
| simplicity-2 | the code side only adds; the remedy is a raise (major) | accepted with C4 |
| simplicity-3 | three spellings of the origin; an uncounted part (minor) | accepted — one spelling `project default` / `added` everywhere; part (11) counted |
| simplicity-4 | af.json `lenses` validated in two modules with two texts (minor) | accepted — §D4 `spec.validate_lens_list` shared by `project_defaults` and `gate` |
| simplicity-5 | the ledger pads deletions; the drill reframes (minor) | accepted — §Lens self-report: two non-deletions struck, the drill's honest sentence written |
| simplicity-6 | the 2–6 count bound guards nothing (minor) | accepted — §D2/§Tests: form only, no count, the two RED rows gone |

outcome: converged (round 1)
