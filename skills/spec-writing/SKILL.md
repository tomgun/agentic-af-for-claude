---
name: spec-writing
description: Interview a human from a rough idea to an acceptance-shaped feature spec and hand the structured result to the deterministic `af spec` backend — the elicitation knowledge behind /af:spec's interview, evolve and harvest modes
---

# Spec writing — the elicitation contract

You own the conversation; `./bin/af spec` owns everything git-visible (ID
minting, rendering, validation). Never hand-write the feature file — emit the
JSON handoff and let the backend refuse anything schema-invalid.

## Interview sequence — a quality criterion per step, not just a question

1. **Idea** — restate it in one sentence the human confirms. Criterion: they say
   "yes, that" without adding a correction.
2. **Goal / why** — capture the problem, not the solution. Criterion: the `why`
   stays true even if the implementation changes completely.
3. **Users / personas** — who feels the problem. Criterion: named roles, never
   "users"; omit the field honestly if the human doesn't know yet.
4. **Requirements** — acceptance-shaped; craft rules below. Criterion: a stranger
   could verify each one without asking anyone anything.
5. **Owns skeleton** — where code, tests, docs will live (globs from repo root;
   trailing `/` = dir/**). Criterion: plausible paths in THIS repo's layout;
   empty lists are legal while status is backlog.
5b. **Lenses** — the project default set applies to any feature that will
   own code: `./bin/af spec lenses` (no ID) prints it; never derive it by
   hand. Ask only for ADDITIONS — list the `intent:` line of every other
   `docs/lenses/*.md`, then the catalog table in `docs/spec-format.md` for
   any slug with no repo doc, which `/af:plan` resolves at its step 1 (a
   deleted seed is restored by the plugin's `af init`; a slug outside the
   catalog is generated just-in-time, human-confirmed first) — and for
   DROPS, each with
   its one-line reason as `<slug>: off — <reason>`; omit the field when the
   human adds and drops nothing. Criterion: each addition names a concern
   this feature's `must:` lines can violate; each drop names why this
   feature cannot.
6. **Open questions** — anything unanswered. Criterion: each lands verbatim in
   `blocked:` — an open question in `blocked:` is a feature; the same question
   resolved by your guess is a defect.

Rough start is OK: 2–3 requirement bullets are a valid spec. Depth follows the
human's certainty, not your thoroughness — don't interrogate a sketch.

## Requirements craft

- One testable sentence each. "Handles errors gracefully" is not testable;
  "exits 1 naming the file on stderr when X is malformed" is.
- Each carries a real `test` shell command (run from repo root, exit 0 = holds)
  or an honest `"manual": true`. Never point pytest at LLM behavior — pytest can
  only assert what deterministic code does.
- Sanity-check the named command CAN exist: name a test file/node only if this
  feature's plan will create it. A fabricated pytest node ID is a lie the gates
  catch only later.

**Bad**: `must: "the interview asks good questions"` with
`test: "pytest tests/test_interview.py::test_quality"` — untestable adjective,
pytest pointed at LLM behavior, fabricated node ID.
**Good**: `must: "af spec new refuses an existing ID with exit 1, file
untouched"` with `test: "python3 -m pytest
tests/test_spec_command.py::test_interview_flow_output -q"` — one behavior,
deterministic subject, a test this feature's own plan creates.

## JSON handoff → `./bin/af spec new --json -`

```json
{
  "id": "F-NNN — optional; omit to mint max+1 (never gap-filling)",
  "title": "short noun phrase",
  "personas": ["optional"],
  "platforms": ["optional"],
  "lenses": ["optional — additions by slug, drops as '<slug>: off — <reason>'"],
  "area": "optional relative subfolder",
  "parent": "optional F-NNN",
  "blocked": "optional — the open questions, verbatim",
  "why": "prose; no line may start with '#' (refused: injection guard)",
  "requirements": [
    {"must": "…", "test": "shell command"},
    {"must": "…", "manual": true}
  ],
  "owns": {"code": [], "tests": [], "docs": []}
}
```

NO per-requirement `id` — the backend assigns `R1..Rn` positionally and refuses
an `id` key. `owns` must hold exactly code/tests/docs. The backend pins
`status: backlog`, seeds Notes and Acceptance review, and self-validates by
re-parsing its own render; a nonzero exit means fix the INPUT — never write the
file by hand. After the handoff, commands/spec.md's commit step proposes the minted file as
the structured question its hard line names — never a typed 'commit'.

## Evolve etiquette (`/af:spec F-NNN`)

- `[Discovered]` = a finding, not a decision — what reality taught, dated. One
  line per entry via `./bin/af spec evolve F-NNN --discovered "<text>"`
  (newlines refused; an exact duplicate is a clean no-op).
- Requirement rewording is YOUR edit to the same file, validated by
  `./bin/af check --fast --changed` — the backend only appends markers.
- Changing a shipped feature's requirements needs a dated `## Notes / decisions`
  entry in the same diff (gate rule).
- Never a second file for the same ID; on unknown-ID refusal, stop and ask —
  don't work around the backend.

## Harvest mode (`/af:spec --harvest`, F-020)

The interview in reverse: the prototype already exists, so the subagent
reads what was built and proposes the specs it implies — one `af spec new`
handoff (the JSON shape above, no `id`) per observed capability, as a JSON
array in `product/plans/harvest-<YYYY-MM-DD>.json`, its ONLY write. The
proto-plans are the first candidate boundaries, merged or split by behaviour;
a feature ID already present is never re-proposed. The content bar:

- `must` = observed behaviour, present tense, phrased so a stranger could
  verify it against the running code — never a plan or a wish.
- `test` = a command that exists and passes NOW the way `check_tests` runs
  it: split by `checks._argv`, no shell. Run each candidate from repo root
  exactly that way before writing it —
  `python3 -c 'import subprocess,sys; from af_lib import checks; argv, why = checks._argv(sys.argv[1]); sys.exit(why or subprocess.run(argv).returncode)' "<command>"`
  — a command `_argv` refuses (`;` `|` `||` `&&` `$(…)` backticks; the
  project's own CI line `python3 -m pytest -q || [ $? -eq 5 ]` is one) is
  rewritten as one argv, and one that exits non-zero makes the proposal
  `untested` (next bullet) — never a fabricated node claimed to pass; a node
  that does not pass is a lie the wall catches at the flip. `"manual": true`
  only for behaviour no test could assert.
- Every proposal is tagged by evidence, and the tag is READ OFF its `test:`
  nodes — never a key in the handoff (`af spec new` refuses unknown keys).
  `tested`: every `test:` node passes now under the bar above. `untested`: at
  least one `test:` node names a file absent from `git ls-files` — a
  proto-plan's non-struck `## Untested` line names the behaviour, or no test
  exists — and its `why` quotes the ledger line. An untested proposal's
  `test:` nodes name the file and node the hardening plan will create, under
  the directory the CI test command runs (`tests/` when none exists), e.g.
  `python3 -m pytest tests/test_<slug>.py::test_<behaviour> -q` — never
  `"manual": true` for behaviour a test could assert, never a node claimed
  to pass. The harvest never claims a test discovery declared absent.
- `lenses` is `[]` — lenses are chosen when the hardening feature is planned
  or evolved, never at harvest (`check_lenses` is red for a shipped feature
  naming a lens doc the repo does not carry).
- `owns.code` and `owns.docs` globs name paths present in `git ls-files`;
  an untested proposal's `owns.tests` names the test file its nodes name,
  not yet in `git ls-files`. An
  empty `owns.tests` is refused by the human at the proposal step — the
  finish refuses an unwatched shipped feature.
- `why` quotes the proto-plans and `product/decisions/LOG.md` — the trail
  discovery kept is what makes the harvest cheap; nothing the code does not
  do, no `#`-leading line.

The session presents each proposal; the human confirms, edits, or strikes it
before any mint. Hard lines unchanged: never hand-write frontmatter, never
edit BACKLOG.md — an Idea the harvest turned into a feature leaves the Ideas
list only in a groom commit.
