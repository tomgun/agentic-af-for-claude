# Plan: F-005 — Init & adoption (evolution: the docs the agents read travel with `af init`)

Feature file: `product/features/F-005-init-adoption.md` (R4 amended, R6–R9 added 2026-10-11;
R1–R5 shipped 2026-08-23 under `product/plans/F-005-plan-v1-shipped-2026-08-23.md`).
Founding context: LOG 2026-10-10 milestone "adopter-ready" item (2) and ADR-001 decisions 6–7;
the human's 2026-10-11 distinction (framework development ≠ adopter usage) and the spec
interview's three doc classes — MANAGED, SEEDED, NOT SHIPPED. Co-change owners this plan names:
F-003 (`af_lib/gate.py`), F-002 (`af_lib/checks.py`), F-009/F-022 (`skills/planning/`,
`tests/test_plan_command.py`), F-008 (`skills/spec-writing/`, `tests/test_spec_command.py`),
F-023 (`tests/test_lenses.py`, `docs/lenses/`), F-001 (`docs/spec-format.md`),
F-016/F-017/F-019 (the three principle docs), NFR-001 (`CLAUDE.md`'s budget line changes in
Commit 0 — NFR-001 owns no code, so no `co_change` fires; `docs/ANTIPATTERNS.md` is read,
never changed — r2C6).

## Goal

A repo adopted from a GitHub-source plugin install runs the whole loop with every input the
agents read present at its repo-relative path: `af init` installs four MANAGED docs (the
generic body of CODE_QUALITY, SECURITY_PRINCIPLES, ARCHITECTURE_PRINCIPLES, spec-format —
skip-on-identical, `.new` on `--upgrade`), SEEDS two project-owned starters once (an adopter
`docs/ANTIPATTERNS.md` carrying only review-loop rules 8–10, and every lens starter under
`docs/lenses/` with its `## Project specifics` values reset — never staged by `--upgrade`),
and ships NOTHING of the framework's own governance (its ANTIPATTERNS as written, the
F-NNN preambles, `docs/domain/`). Self-verify probes every installed doc; the adopter
CLAUDE.md block routes by intent in five lines and `--upgrade` stages `CLAUDE.md.new` when the
block on disk differs; the planning and spec-writing skills stop reading the plugin install
path. Truth ownership: `af_lib/init.py` owns the three doc classes, their sources, the
footprint list and the block text; `af_lib/gate.py` owns the exemption that reads that list;
the four source docs own their generic bodies (markers delimit what stays home);
`docs/adoption.md` owns the contract; the activation checkpoint (R9) and the human merge own
"an adopter actually runs the loop from its own repo".

## Scope

Covered: R4 (amended), R6, R7, R8, R9 (manual; checkpoint). R1–R3, R5 unchanged in substance
— the verifier re-verifies the whole feature at `/af:done`. F-005's `owns` stays unchanged:
`af_lib/gate.py` remains F-003's and the two skills remain F-009/F-022's and F-008's —
co-change by coverage, not ownership transfer; this closes the feature file's "owns.code
gaining af_lib/gate.py" question (r2A5).

NOT in scope, and where each lives instead:
- A lens skill carrying the fifteen lens lines (ADR-001 decision 6's second half) — not in
  this feature's requirements; it stays an ADR-001 work item for `/af:groom`.
- `commands/init.md` and `commands/kickoff.md` reading `${CLAUDE_PLUGIN_ROOT}` — init MUST run
  from the plugin's `bin/af` (the vendored copy has no source docs beside it, D1), and
  kickoff runs before any adoption in a repo that carries no docs; both are the human's and
  the pre-adoption session's reads, not loop inputs. R9's structural pin (§Tests) exempts
  exactly these two files, by name.
- `docs/domain/` — platform docs are JIT-researched into the adopter and never read from the
  plugin (F-018; the feature's 2026-10-11 Discovered line).
- The adopter's own `af check` asserting lens-doc SHAPE or the principle docs' byte caps —
  those are framework tests (`tests/test_lenses.py`, the three doc tests); an adopter's
  shape truth is PR review (named in `docs/adoption.md`, D1 table).
- `product/VISION.md` in a formal adopter: F-020 R1 pins that the formal path scaffolds no
  VISION (`tests/test_init.py::test_formal_init_phase_unaware`), yet the critic and advocate
  name it among their five inputs. An adopter gets one from `/af:kickoff`'s formal exit or
  writes one by hand before `/af:spec`; D9 leg (a) commits a hand-written one and the gap is
  a dated Notes line in Commit 1 plus an Ideas line committed by the groom PR (formal
  `af init` scaffolds `VISION_SKEL` skip-on-exists — an F-020 evolution, not this feature's
  call). (r1 C2)
- The `ANTIPATTERNS 4` pointer in `skills/implementing/SKILL.md` (its `9` resolves) and
  `ANTIPATTERNS 6` in `commands/plan.md` — rationale parentheticals in files this plan does
  not touch; named exemptions in the R9 pin and one Ideas line committed by the groom PR
  (§Commits step 4). The
  `ANTIPATTERNS 7` pointer in `skills/planning/SKILL.md` IS rewritten here (Commit 2 touches
  the file — r1 A5).
- Per-role model map in `product/af.json` (LOG 2026-10-10 follow-up) — the checkpoint passes
  the model by hand (D9).
- Raising the CLAUDE.md line budget — the adopter block stays five lines (R1/R8).
- Deleting `_run_test_once` (~20 LOC, F-020 R1's informational test run) — the one real
  deletion candidate the LOC drill found (D8); an F-020 evolution, committed as an Ideas
  line by the groom PR (§Commits step 4), never deleted here.

## Design

### D1 — three doc classes, one source: the plugin's `docs/` beside `bin/af` (`af_lib/init.py`)

Sources are derived at copy time from the running checker's own tree, never from a second
committed copy (the feature's 2026-10-11 Discovered line: a committed reset copy is a
hand-maintained mirror — ANTIPATTERNS 6). Constants, in `init.py`:

```python
SRC_DOCS = SRC_LIB.parent / "docs"                       # the plugin's docs/ — beside bin/af
MANAGED_DOCS = ("docs/CODE_QUALITY.md", "docs/SECURITY_PRINCIPLES.md",
                "docs/ARCHITECTURE_PRINCIPLES.md", "docs/spec-format.md")
ANTIPATTERNS_DOC = "docs/ANTIPATTERNS.md"
LENS_DIR = "docs/lenses/"
SEEDED_DOCS = (ANTIPATTERNS_DOC, LENS_DIR)
DOC_FOOTPRINT = SEEDED_DOCS + MANAGED_DOCS                # read by gate.FRAMEWORK_FOOTPRINT (D6)
LENS_PLACEHOLDER = "<fill at the first /af:plan>"        # moves here from checks.py (D3)
FRAMEWORK_SPAN = re.compile(r"<!-- af:framework -->\n.*?<!-- /af:framework -->\n\n?", re.S)
```

`_seeded_pairs` and `_probe_docs` consume these constants (`ANTIPATTERNS_DOC`, `LENS_DIR`);
no second list of the seeds exists in code (r1 code-quality-4).

| Class | Files | Copy rule | `--upgrade` | Self-verify probe |
|---|---|---|---|---|
| MANAGED | the four `MANAGED_DOCS`, body = `managed_body(text)` (D2) | absent → written; identical → counted; differing → `skip: <rel> (differs from source — af init --upgrade stages <rel>.new)` — the checker's exact protocol, shared through `_install` | staged as `<rel>.new` + diff line when differing | each path `is_file()` |
| SEEDED | `docs/ANTIPATTERNS.md` = `adopter_antipatterns(text)`; `docs/lenses/<slug>.md` = `reset_specifics(text)` for every `SRC_DOCS/lenses/*.md` (D3) | absent → written; present → counted, bytes never compared | never staged | each path `is_file()`; the lens list is the source dir's |
| NOT SHIPPED | the framework's ANTIPATTERNS as written, the marker spans, `docs/domain/`, `docs/adoption.md` and every other `docs/*.md` | nothing | nothing | nothing |

The text functions take text and return text/bytes — `managed_body(text) -> bytes`,
`adopter_antipatterns(text) -> bytes`, `reset_specifics(text) -> str` — so each is unit-tested
on a literal string; `_managed_pairs(root)` and `_seeded_pairs(root)` do the reads
(r1 code-quality-1). They stay in `init.py` (726 LOC today, ~815 after; the three functions
are ~20 LOC together and a sibling `af_lib/docs_text.py` would cost a LOC-dir file and a
fourth import edge for a one-caller module — the general-vs-special lens pushes them to the
caller; r1 code-quality-6).

`_docs(root)` runs right after `_vendor(root)` in BOTH `_run_formal` and `_run_discovery`
(discovery's light loop applies the code-quality and security lenses by pointer to
`docs/CODE_QUALITY.md` / `docs/SECURITY_PRINCIPLES.md` — `skills/implementing/SKILL.md`
lines 43–54 — so a discovery adopter needs the managed docs; the seeds ride too: one install
step, one probe set, no `seeds=` flag and no second install site at graduation — the design
r1 simplicity-2 asked for was weighed and refused; the rejection was upheld by r2C1 and
r2A1 and the finding withdrawn by r2-simplicity-1). Guards, in order: `SRC_DOCS` not a
directory → `RuntimeError("<SRC_DOCS> missing — run af init from the plugin's bin/af (its
docs/ is the source)")` — fail loud, mid-run like `_hooks_path`'s refusal; the self-hosting
predicate `_own_docs(root)` = `(root / "docs").resolve() == SRC_DOCS.resolve()` is decided
in ONE place and read by `_docs` (prints `skip: docs (target is the checker's own source
tree)`) and by `_upgrade` (stages no doc `.new`) — the vendored copy's rerun in an adopter
and this repo's dogfood both hit it, exactly as `_vendor`'s self-skip (r2-code-quality-1).
Output: `{did|skip}: managed
docs (N copied, M identical)` with the per-file differing line above, then `{did|skip}:
seeded docs (N written, M present)`. Existing adopters pick the docs up on their next plain
`af init` or `--upgrade` run with no flag — `_docs` runs in `_run_formal` before `_upgrade`
regardless of the flag (the `.gitignore` precedent in `docs/adoption.md`; asserted in R7).

`_vendor`'s copy loop becomes `_install(root, pairs, label) -> None` over `(dst, blob)` pairs
(the checker's pairs from `_vendor_pairs`, now returning `(dst, blob)`; the managed docs' from
`_managed_pairs(root)`), and `_upgrade`'s managed list becomes `_vendor_pairs(root) +
_managed_pairs(root)` plus the three templates — one copy/skip/differ protocol, two callers,
one staging convention. The design with fewer parts — reading the docs from the plugin at
use time, no copies — is the status quo R9 fails on (a GitHub-source install's path is not
a repo path the agents' prompts name); the design with pre-reset copies committed under a
`templates/` dir is the mirror the feature's Discovered line refuses; embedding the bodies as
Python strings costs ~400 LOC against a 3300 budget and makes every doc edit a code edit.

Honest limit, named in `docs/adoption.md`: `af init` and `af init --upgrade` are run from the
PLUGIN's `bin/af` (`commands/init.md` already does; the vendored `./bin/af init` finds its
source docs at the adopter's own `docs/` and skips). A deleted seed is restored by rerunning
the plugin's `af init` (idempotent), never by hand copy — the planning skill says so (D7).
Who may invoke the new writes: whoever runs the plugin's `bin/af` in the working tree —
safe because every write lands in the working tree or a `.new` file and reaches git only
through a human commit and PR (r1 security-2). A tampered plugin `docs/` gains nothing new:
the plugin's `agents/` and `skills/` already run verbatim in every session, so the plugin is
already trusted; the human commit and PR review are the control for what later reaches git
(r2-security-2). An adopter that predates this change and reruns the VENDORED `./bin/af
init`: with no `docs/` dir it hits the `RuntimeError` above; with one it takes the
self-hosting skip and self-verify fails naming each doc with the same hint (D4) — both say
to run the plugin's binary; `docs/adoption.md`'s upgrade contract names this path (r2C8).

### D2 — the generic body: marker spans in the four source docs

Each framework-only paragraph in the four docs is wrapped on its own lines:

```
<!-- af:framework -->
This list is CLOSED at ten: an eleventh concept is a deliberate F-017 spec evolution … never
become a sixth context input.
<!-- /af:framework -->
```

`managed_body(text) -> bytes` = `FRAMEWORK_SPAN.sub("", text).encode()` — the span and its
trailing blank line go, nothing else moves. Spans, pinned:
- `docs/CODE_QUALITY.md`: paragraph 2 of the preamble ("This list is CLOSED at ten …
  sixth context input.").
- `docs/SECURITY_PRINCIPLES.md`: paragraph 2 ("This list is CLOSED at five … become a sixth
  context input."); its last two sentences (platform-specific concerns live in the domain
  docs; where a domain doc repeats a universal rule, the wording here governs) are generic
  and move below the closing marker as their own paragraph with the `F-018` reference
  dropped — a truth rewrite, not a span.
- `docs/ARCHITECTURE_PRINCIPLES.md`: paragraph 2 ("This list is CLOSED at eight … never by
  the critic or advocate.").
- `docs/spec-format.md`: one span around a new standalone sentence after the lens template
  ("In the framework repo `tests/test_lenses.py` asserts this shape directory-wide; a
  JIT-generated doc fails pytest the moment it lands off-shape."), replacing the inline
  parenthetical at the template's lead-in, which becomes "(question quality is human
  PR-review territory)"; two stale phrases are rewritten as truth fixes, not spans — "(exact
  gate rule lands with F-003 — a head …)" → "(a head that only appends review/flip content to
  the reviewed sha is valid)", and "this repo seeds its starters under `docs/lenses/`
  (`tests/test_lenses.py` names which exist)" → "`af init` seeds every lens starter under
  `docs/lenses/`" (no count — r1 C10/A4).
- Frontmatter cannot carry a span (an HTML comment inside YAML breaks the parse), so the
  three principle docs' `purpose:` fields are truth-rewritten adopter-true (r1 C3):
  ARCHITECTURE's "(standing instructions in skills/planning/SKILL.md) and by the
  critic/advocate panel as its fifth required input" → "(the planning skill's standing
  instructions) and by the critic/advocate plan-review panel"; CODE_QUALITY's and SECURITY's
  are read with the same eye and rewritten only where they name a path or a budget.
Byte caps hold with the markers: CODE_QUALITY 7528 + ~45 < 10240; SECURITY 4058 + ~45 <
6144; ARCHITECTURE 5435 + ~45 < 8192 (asserted by their existing tests, which read substrings
through `ws()` and are indifferent to two comment lines; `tests/test_lenses.py::lens_catalog`
splits the Lens docs section on the fence and the next heading — the new sentence sits
after the fence, inside the section, and parses unchanged). The byte caps the docs quote
("capped at N bytes, asserted by its test") sit inside the spans; the lens template's
"≤ 6144 bytes per doc" stays — it is the lens docs' size contract, which adopters keep by
PR review (D1 table's last column names what `af check` does not assert).

R6's content assertion is one regex over each WHOLE copy, frontmatter included (r1 C3):
`re.search(r"\bF-\d{3}\b|tests/|skills/|agents/|capped at \d+ bytes", body)` is `None`; no
`af:framework` marker remains; no `\n\n\n`. `F-NNN` (letters) is schema prose and does not
match; `af_lib/` and `bin/af` are adopter paths (vendored) and stay legal. Per doc, two
literal pins give the regex independent weight (r1 testing-7): "This list is CLOSED at" is
absent, and one generic heading is present (`## Explicit dependencies`, `## Coupling and
cohesion`, `## Frontmatter schema`, and SECURITY's first `## ` rule heading). The build wraps
or rewrites whatever the regex flags beyond the spans above; any span beyond the listed ones
is one Notes line in Commit 1 naming the sentence wrapped, and generic guidance is reworded,
never wrapped (r1 A7 — the accretion guard).

### D3 — the seeds: an adopter ANTIPATTERNS and reset lens starters

`adopter_antipatterns(text) -> bytes`: split the framework's `docs/ANTIPATTERNS.md` text on
`(?m)^(?=## \d+\. )`, keep the sections whose heading starts `## 8. `, `## 9. `, `## 10. `
verbatim, prefix with this head (pinned; no framework rule ranges or counts — r1 C10):

```
---
title: Antipatterns — review-loop rules
purpose: >
  Hard rules for plan review, seeded by af init from the framework's failure record and
  owned by this project from then on. Rules 8–10 keep the framework's numbers so the
  plugin's reviewers can cite them; the framework's other rules govern building the
  framework itself and do not ship. Add this project's own rules below as P1, P2, … —
  a separate number space that never collides with a framework rule.
status: normative
audience: [plan-review critics, plan-review advocates, humans]
---

# Antipatterns: review-loop rules

```

Numbers stay so `ANTIPATTERNS 9`/`10` pointers in `agents/advocate.md`, `agents/verifier.md`,
`skills/completing/SKILL.md`, `commands/build.md` and `commands/kickoff.md` resolve in an
adopter; the rationale pointers to 4, 6 and 7 are handled in Scope. The copy is never
byte-equal to the source (R7) — the head alone guarantees it, and the test asserts the three
headings by title words so a framework renumbering is seen red, not silently re-seeded.

`reset_specifics(text) -> str` (rule pinned — r1 C8): the section is located by its heading
name `## Project specifics`, not by position, and runs to the next `## ` line or EOF; inside
it every top-level `- <fact>: <value>` line (`fact` = text before the first `: `) becomes
`- <fact>: <LENS_PLACEHOLDER>`; continuation lines and nested bullets are dropped (they are
value text — `lens_shape` already forbids them, so a shaped starter loses nothing); a `- `
line with no `: ` is dropped too; docs without the section pass through byte-identical;
frontmatter (`generated`, `model`, `sources`) stays — the starter's provenance.
`LENS_PLACEHOLDER` moves to `init.py` (the writer) and `checks.py` imports it (`from
af_lib.init import LENS_PLACEHOLDER, …` on its existing import line) — `checks.LENS_PLACEHOLDER`
keeps resolving, so `tests/test_lenses.py`'s "one literal" pin holds; `init` never imports
`checks` (`checks` imports `init` — a module cycle).

The seeded `docs/lenses/` set is `sorted(SRC_DOCS.glob("lenses/*.md"))` — every starter the
plugin ships, no count anywhere in code, docs or tests — so the plugin's lens catalog grows
into existing adopters on their next `af init` (present files untouched, new starters seeded).

### D4 — self-verify probes the docs (R4), formal and discovery

`_probe_docs(root) -> list` returns `"<rel> missing — run af init from the plugin's bin/af"`
for every path in `MANAGED_DOCS`, `ANTIPATTERNS_DOC` and `LENS_DIR + name` per source
starter (the hint rides every line, so the vendored-rerun case of D1 names its recovery at
no extra LOC — r2C8); `self_verify` appends it after
`_probe_bin_af` and `self_verify_discovery` after its `_probe_bin_af` — the same
`self-verify: FAIL — <piece>` lines and `partial install (existence is not activation) — exit 1`
summary. Honest weakness, named in `docs/adoption.md` and in Commit 1's Notes line as
accepted debt with no scheduled exit (r1 code-quality-5): run from the vendored copy, the
lens list is the adopter's own directory, so that half of the probe is "what exists
exists"; the four managed names and ANTIPATTERNS are probed by fixed name from either
binary. The exit, if an adopter ever reports it, is a vendored lens manifest — a future
F-005 evolution, not scheduled.

### D5 — the formal block routes by intent; `--upgrade` stages `CLAUDE.md.new` (R8)

`CLAUDE_BLOCK` (five lines, marker inline in line 1, `/af:` names now legal — the plugin
exists; the 2026-08-23 A5 reason is gone; no `docs/` path outside `DOC_FOOTPRINT` — r1 C1/A3):

```
## Agentic AF <!-- af --> — spec-driven development, checked by the vendored `af`
Run `./bin/af status` first each session; state is derived from specs + git, never logged.
Route by intent: an in-progress feature → continue its build with /af:build F-NNN; a queued feature → /af:build F-NNN; a new capability → /af:spec first; a fix inside a shipped feature's owns → /af:spec F-NNN (evolve) then /af:build — never a bare edit.
Shipped = code + tests + docs match the spec, verified by /af:done; plan review, lenses and the gate run by default.
Escalate via `blocked:` in the feature file; waive sync gaps with `Sync-Waived:` trailers.
```

Line 4 names no contract source at all (r2C3/r2A3: the round-1 "/af:init relays the
contract" clause pointed a session at an install command and re-opened C1 by another route;
the routes on line 3 and the gate ARE the contract an agent needs; R8 asserts the block names
neither `/af:init` nor `/af:kickoff`).

`_claude` (append/create), `_claude_block_state` and `_run_graduate`'s discovery→formal
replacement are unchanged — they hold the constant, not its text. The decision is a pure
function (r1 code-quality-2): `_replace_block(text) -> str | None` — the block is the FIRST
line that contains `MARKER` AND starts with `## ` (a marker quoted elsewhere in prose is
prose — r1 security-4); none → `None`; the window runs from that line to the line before the
next line starting with `#`, or EOF; window text `== CLAUDE_BLOCK` → `None`; else the new
text `prefix + CLAUDE_BLOCK + suffix`. `_upgrade_claude(root)` is read, call, stage: state
`absent` → nothing (init appends in the same run); `discovery` → nothing (the block is the
phase's; `--upgrade` is refused in discovery anyway); marker present but on no `## ` line →
`skip: CLAUDE.md (af marker is not on the block's heading line — nothing staged)` (this
repo's own CLAUDE.md is that case — r1 C9); `None` → nothing; text → `_stage(root, CLAUDE.md,
text)` — the one staging convention, so the output is `did: staged CLAUDE.md.new — review
with: diff CLAUDE.md CLAUDE.md.new` and `CLAUDE.md` itself is byte-untouched. Named edges: an
adopter who appended heading-less prose directly under the block sees it inside the replaced
window in the `.new`, and a `#`-led line typed inside the block ends the window early — the
diff shows both, and `.new` never lands by itself. An inline end marker on line 5 was weighed
and refused (r1 simplicity-4): existing adopters' blocks carry none, so the heading window is
needed for their first upgrade regardless, and a second rule for new blocks would be two
mechanisms. `docs/adoption.md` step 9 says all of this.

### D6 — the gate's footprint reads init's list (`af_lib/gate.py`, F-003 co-change)

`FRAMEWORK_FOOTPRINT = ("bin/af", "af_lib/", ".githooks/", ".github/workflows/ci.yml",
"CLAUDE.md") + DOC_FOOTPRINT` with `DOC_FOOTPRINT` on gate's existing `from af_lib.init import`
line. The seeded docs are exempt too, not only the managed four: the adoption range
`X...A` adds them after the baseline, and the adopter's first `/af:plan` commit fills
`docs/lenses/security.md` with nobody owning `docs/lenses/` — without the exemption both
are strict reverse-ownership findings (R2's C1 regression asserts the adoption range passes
`run_gate(strict=True)`; D1's seeds would turn it red in the same commit the code lands, so
gate and init change together in Commit 1). The alternative — a second literal list in
`gate.py` — is the second home the code-quality lens asks about; rejected. Security
trade-off, stated in `docs/adoption.md`'s "Docs the agents read" section (r1 security-1,
scope corrected by r2-security-1): in adopter mode, adding or editing ANY file under
`docs/lenses/` (the entry is a directory prefix), or editing the five named docs — reviewer
instructions included — raises no `reverse_ownership` finding; the control is the adopter's
PR review, the same trust every
in-repo lens doc already rides; exempting only the seeds and flagging the managed four was
weighed and refused — merging a `.new` is the ordinary way a managed doc changes, and a
finding there pushes adopters to own framework docs with a feature file, noise for no new
control. `docs/gates.md`'s `reverse_ownership` row names the six doc paths (a mirror, pinned:
R6's node asserts the row contains every `DOC_FOOTPRINT` entry — r1 code-quality-3).
`tests/test_gate.py::test_adopter_footprint_exemption` gains a post-adoption edit of
`docs/lenses/security.md` passing strict AND the negative case — a framework-mode range (no
baseline) editing an unowned `docs/lenses/x.md` still yields `reverse_ownership`
(r1 testing-10).

### D7 — the skills stop reading the plugin install path (R9's co-change; F-009/F-022, F-008)

`skills/planning/SKILL.md` step 1: the copy clause ("An effective catalog slug with no repo
doc is COPIED from the plugin's starter (`"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md` —
verified for directory-source installs only) with every `## Project specifics` value reset …
reviewed by the human in this plan's commit); then") is DELETED — F-023's sunset sentence,
executed — and replaced by: "`af init` seeds every catalog starter under `docs/lenses/` with
its `## Project specifics` reset (F-005); an effective catalog slug with no repo doc is a
deleted seed — rerun the plugin's `af init` (idempotent) to restore it, never a hand copy;
then". The catalog pointer "`"${CLAUDE_PLUGIN_ROOT}"/docs/spec-format.md` — an adopter repo
carries no copy" becomes "`docs/spec-format.md`". The "Honest cost: an adopter's first
code-owning plan copies up to seven starters … until F-005 vendors the starters" sentence is
deleted. Line 212's "(ANTIPATTERNS 7)" becomes "(silence is permission)" (r1 A5).
`skills/spec-writing/SKILL.md` 5b: the same catalog pointer becomes `docs/spec-format.md`,
its parenthetical deleted. `docs/workflow.md` rows for `/af:spec` (line 44) and `/af:plan` +
specialists (line 124): "copied from the plugin's starter" → "seeded by `af init`", the
catalog named at its repo path. `tests/test_lenses.py` line 718's pin
`'`"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md`'` moves to the planning skill's new sentence
("rerun the plugin's `af init`") in the same commit (pytest green at every commit).
Co-change made genuine instead of waived (r1 C12): `tests/test_plan_command.py` gains one
assertion that the planning skill names `docs/spec-format.md` at its repo path and carries no
`CLAUDE_PLUGIN_ROOT…/docs` read; `tests/test_spec_command.py` the same for spec-writing —
F-009/F-022's and F-008's tests move with their skills; `docs/workflow.md` is the genuine docs
half for all three. The one remaining waiver is F-002's (`checks.py`: the import line and the
raise; `docs/checks.md` is its genuine docs half).

### D8 — the LOC budget: 3296 of 3300 today; raise 3300 → 3400, deletion list made real

Measured at d788a0b with `checks.total_loc`: custom LOC 3296 — the feature file's "3115/3300
before this work" predates F-023's and F-004's merges and is corrected by Commit 1's Notes
line (r1 A2). Estimated delta: `init.py` +~90 (constants 12, `managed_body` 3,
`adopter_antipatterns` 6, `reset_specifics` 9, `_managed_pairs` 3, `_seeded_pairs` 5, `_docs`
14, `_probe_docs` 4, `_install` net +2 against `_vendor`'s loop, `_upgrade` +3,
`_replace_block` 10, `_upgrade_claude` 6, the two self-verify hooks +2, the discovery call +1,
the ANTIPATTERNS head string ~11, block text net 0), `gate.py` +1, `checks.py` 0 → ~3387.
The 2026-09-26 raise's LOG line says "the next raise needs a deletion list first". The drill
over the files this feature owns: (a) `init.py`'s `note: ci.yml lacks the af-trace-check step
— (repos initialised before the trace wall)` branch, 3 LOC, serving repos initialised before
2026-09-26's trace wall — none exist outside this repo's deleted scratch repos (F-020's
verifier lists it as an untested essential, not a `must`) — DELETED in Commit 1; (b)
`_run_test_once` and the `ran_test` plumbing, ~20 LOC — F-020 R1's informational test run,
deletable only by an F-020 evolution — tracked as an Ideas line committed by the groom PR
(§Commits step 4; ANTIPATTERNS 12; BACKLOG never rides a feature PR — r2C5); (c)
`_probe_bin_af`'s list-returning shape, ~2 LOC by folding — folded in Commit 1. Round 2's
accepted fixes cost `_own_docs` (+1 LOC) and nothing else in LOC dirs (r2A6's guard).
The raise is sized to THIS feature's need (r1 C7/A1/simplicity-3): `MAX_LOC` 3300 → 3400
through the governed path (`af_lib/checks.py`, the CLAUDE.md budget line, the
`docs/checks.md` row, one LOG line quoting 3296 and the estimate); milestone items (4) F-006
and (5) F-002 bring their own raise or deletion in their own plans — the LOG line says so.
Fallback if Commit 1's measured total exceeds 3400: the build's verify is red on `budgets`;
no second raise is minted silently — the human sees the measured number in Commit 1's Notes
line and chooses between a second governed line in the same PR and a deletion from the drill.
The human's call at Commit 0: a declined raise → `blocked:` on the feature naming this
section; the plan does not shrink R6–R8 to fit.

### D9 — the activation checkpoint (R9): build PR, merge, then a checkpoint-and-flip PR

A GitHub-source install installs `main`, so the checkpoint cannot run before the build PR
merges: LOG 2026-10-03 (1) names the shape — build PR (Commits 0–2, status `in-progress`),
human merge, then the checkpoint, then one checkpoint-and-flip PR carrying the dated
SHA-bearing Notes lines (F-020 R15 shape) and the `/af:done` flip. Legs, each a Notes line
via `./bin/af spec evolve F-005 --discovered "…"` naming the scratch repo's head SHA:
- (a) fresh empty repo outside this one with a hand-written `product/VISION.md` committed
  first (Scope's F-020 gap); `/plugin marketplace add tomgun/agentic-af-for-claude` +
  `/plugin install af@agentic-af` (docs/plugin.md's two commands); `/af:init` → self-verify
  exit 0; `ls docs docs/lenses` shows the four managed docs, ANTIPATTERNS and every starter
  the plugin ships; `grep -c 'af:framework' docs/*.md` is 0 everywhere;
  `docs/lenses/security.md` carries the placeholder, not this repo's assets; the adoption
  commit passes its own pre-commit hook.
- (b) `/af:spec` a one-requirement feature owning one code file → the effective lens set is
  the seven defaults (no `af.json` override in the adopter).
- (c) `/af:plan` → the panel spawns (critic, advocate, seven specialists); the session fills
  `security.md`'s specifics with the human in the plan commit. Pass criterion, pinned
  (r1 C6, r2C4): the human greps EVERY `*.jsonl` under the scratch repo's transcript
  directory (`~/.claude*/projects/<scratch-repo-slug>/`, recursively — subagent transcripts
  included) for any tool input matching `CLAUDE_PLUGIN_ROOT|\.claude/plugins/` (the
  unexpanded variable counts — a `cat "${CLAUDE_PLUGIN_ROOT}"/…` is the read the planning
  skill makes today) during legs (b)–(e): zero hits is the first pass; a second grep over
  tool RESULTS for `does not exist|No such file|ENOENT` on any path must also be zero (R9's
  "found missing" half); positive control: at least one specialist's read of
  `docs/lenses/security.md` appears in the same grepped set, proving the subagent
  transcripts were covered — no positive control, no pass.
- (d) `/af:build`, (e) `/af:done` → verdict line, flip, CI green on the adopter's own `ci.yml`.
- (f) `af init --upgrade` from the plugin after editing line 3 of the block and appending a
  line to `docs/CODE_QUALITY.md` → `CLAUDE.md.new` and `docs/CODE_QUALITY.md.new` staged,
  originals untouched, no `.new` for any lens doc.
Cost rule (LOG 2026-10-10 rule 3): every subagent in the scratch run is passed `model:
sonnet`; never the session's most expensive model there. Fail path: a leg that reads a
plugin path or finds a doc missing is a framework bug (ANTIPATTERNS 13) fixed in a
`fix(F-005)` commit on the checkpoint PR and the leg rerun; the known dangles (Scope: the
`ANTIPATTERNS 4/9` and `6` pointers, the F-020 VISION gap) are accepted, not rediscovered;
the scratch repo is kept until the flip PR merges (LOG 2026-10-03's "checkpoint evidence is
thin" note).

### Lens self-report

- simplicity: new moving parts, enumerated (r1 simplicity-1) — 0 files in LOC dirs, 0
  flags, 0 hooks, 0 config keys; 3 doc classes; 1 marker convention (`<!-- af:framework -->`,
  four docs); 11 functions in `init.py` (three pure text functions, two pair builders,
  `_own_docs`, `_install`, `_docs`, `_probe_docs`, `_replace_block`, `_upgrade_claude` —
  r2-simplicity-2, r2-code-quality-1); 1 new self-verify
  probe group; 1 new staging target (`CLAUDE.md.new`); 1 gate-tuple extension read from init;
  1 budget raise (3300 → 3400); 1 structural test over the prompt directories; per adopter
  4 + 1 + every-starter generated files. Deleted or replaced: `_vendor`'s copy loop (→
  `_install`), `init.py`'s pre-trace-wall note (3 LOC) and `_probe_bin_af`'s shape (2 LOC),
  the planning skill's copy clause, its honest-cost sentence and its `ANTIPATTERNS 7` number,
  `spec-format.md`'s two stale phrases, `CLAUDE_BLOCK` lines 3–4, three `co_change` waivers
  (→ genuine tests, D7). Cheaper alternatives quoted and refused in D1 (three), D5 (end
  marker), D6 (two: a second literal; seeds-only exemption).
- code-quality: files whose one-line job changes — 1 (`init.py`: "… vendored checker and the
  docs the agents read"); `gate.py` and `checks.py` keep their jobs and import. Facts with a
  second home, each named with its pin (r1 code-quality-3): `docs/gates.md`'s footprint row
  (pinned: R6's node asserts every `DOC_FOOTPRINT` entry is in the row); `docs/adoption.md`'s
  quoted block (pinned: R8's node asserts the quote `== CLAUDE_BLOCK`); nothing else — the
  footprint and the placeholder move to their writer (`init.py`), the seeds derive from the
  source docs at copy time, counts appear nowhere; prose descriptions of the classes in
  `docs/adoption.md` and `docs/workflow.md` are descriptions, not value copies — unpinned,
  accepted. The one new caller-visible rule (r2-code-quality-2): `af init` and `--upgrade`
  run from the plugin's `bin/af` — pushed below the interface by the loud `RuntimeError`, the
  self-hosting skip and the probe hint, each tested (R6, R4). Files checked: `init.py`,
  `gate.py`, `checks.py`, `tests/test_lenses.py`, `docs/gates.md`, `docs/checks.md`,
  `docs/adoption.md`.
- security: trust-boundary crossings added or changed — 3 (r1 security-1). (1) `af init`
  reads the plugin's `docs/` and writes the installed docs into the adopter: tampering with
  the plugin's docs steers an adopter's reviewers — accepted because the plugin is already
  trusted (its `agents/` and `skills/` run verbatim in every session, so a tampered `docs/`
  gains nothing new — r2-security-2); the human commit and PR review control what later
  reaches git; invoker = whoever runs the plugin's `bin/af` in the working tree
  (r1 security-2). (2) Reviewer and specialist instructions now live in the adopter repo
  where any PR can edit them (D7): tampering — accepted, the adopter's PR review is the
  control for project-owned docs, the same trust every in-repo lens doc already rides.
  (3) The gate's adopter-mode exemption widens from 5 entries to 11, one of them the
  directory prefix `docs/lenses/` — adding a new file there or editing any installed doc
  raises nothing (D6, r2-security-1): repudiation of a doc edit by the gate — accepted with
  the reason in D6, stated to adopters in `docs/adoption.md`. Symlink at a destination
  (r1 security-3):
  accepted — `af init` is run by the repo owner on their own checkout and the written bytes
  are framework text; `_stage` already behaves so for `ci.yml.new`. `.new` staging never
  overwrites (`_stage`); the `CLAUDE.md.new` window is bounded by a `## ` marker line and the
  next heading, hostile inputs tested (R8: duplicated marker, edited block, `#` inside the
  block). The one threat accepted without a control: none — each acceptance names its reason.
- testing: `must:` lines covered only by the happy path — 0; the error path or boundary with
  no test (re-answered — r1 testing-3): none — `SRC_DOCS` missing (RuntimeError text), the
  self-hosting skip message with nothing written, a differing managed doc's skip line on a
  plain rerun, a deleted seed restored and an edited ANTIPATTERNS untouched (R7), `--upgrade`
  seeding absent seeds, `_replace_block` on absent / identical / EOF / duplicated marker /
  non-heading marker text and `_upgrade_claude` called directly on a discovery-state
  CLAUDE.md staging nothing (R8, r2-testing-1), `--upgrade` under the self-hosting predicate
  staging no doc `.new` (R6), the vendored-rerun probe hint (R4), every managed doc,
  ANTIPATTERNS and one lens each
  named by self-verify plus a two-missing case (R4), the discovery install and its probe
  (R4), the adoption range under strict (R2), the framework-mode negative (D6). Injection
  points (r1 testing-9): `tmp_path` repos, `monkeypatch.setattr(init, "SRC_DOCS", …)`, the
  real pre-commit subprocess every `run_init` spawns through self-verify; the pure functions
  are unit-tested on literal strings and `run_init` runs once per `must:` branch.

### Architecture-time self-report

- Coupling: no new import edges — `gate → init` and `checks → init` already exist; `init`
  gains none. One-line jobs: `init.py` "one-command adoption: scaffold, wiring, checker and
  the docs the agents read, self-verified"; `gate.py` unchanged.
- Feature over layer: R6/R7 touch 10 files (init, gate, their two tests, adoption.md,
  gates.md, four docs' markers) because the exemption lives where the gate is and the markers
  live where each doc is owned; R8 touches 3 (init, test, adoption.md); R9's co-change 7
  (two skills, workflow.md, three test files, feature Notes).
- Deep modules: `_install` hides the copy/skip/differ protocol from two callers; `_docs`
  hides the three classes from both run paths; the three text functions and `_replace_block`
  hide the source docs' and the block's shape and run without I/O.
- Isolate the volatile: the framework docs' shape is the volatile thing; three pure
  functions touch it, nothing else parses a doc.
- Optimize for deletion: removing R6–R9 touches `init.py` (constants + 11 functions),
  `gate.py` (tuple), four docs (markers), `adoption.md`, `gates.md`, four test files, two
  skills + `workflow.md` (which would revert to plugin-root reads) — 14 files; above five
  because the skills' reads are the reason the feature exists, not a hidden dependency.
- Tactical vs strategic, named: the lens half of the docs probe is weak from the vendored
  copy (D4); the checkpoint runs after merge (D9); the `CLAUDE.md.new` window edges (D5).
- Design it twice: D1 (sources: derive at copy time vs committed templates vs embedded
  strings), D5 (heading window vs end marker) and D6 (footprint home; exemption breadth).
- General vs special: `_install` stays general; the self-hosting guard is each caller's
  special case (`_vendor` and `_docs`), never inside the loop.

## Tests

Nodes live in `tests/test_init.py` (R4, R6, R7, R8, the R9 pin) and `tests/test_gate.py` (D6's
rows); the per-skill R9 halves in `tests/test_plan_command.py` and `tests/test_spec_command.py`.
Every node names the break it is seen RED against. pytest never claims a session's behaviour:
R9 is manual, its structural half pinned. Counts in tests derive from
`sorted(SRC_DOCS.glob("lenses/*.md"))`, never literals (r1 testing-8).

- **R6 `test_managed_docs`** — after `run_init` on the brownfield fixture: each of the four
  paths exists; bytes `== init.managed_body(source_text)`; `!=` the source bytes and the
  source contains `af:framework` while the copy does not; D2's regex finds nothing over the
  whole copy; the two literal pins per doc hold; no `\n\n\n`. Unit: `managed_body` on a
  literal with one span, two spans, no span (byte-identical), a span at EOF. Rerun:
  snapshot-identical (R1's existing assertion) and the summary line is `skip: managed docs (0
  copied, 4 identical)`. Append a line to `docs/CODE_QUALITY.md`, plain rerun → `skip:
  docs/CODE_QUALITY.md (differs from source — af init --upgrade stages
  docs/CODE_QUALITY.md.new)` and the file byte-unchanged; `run_init(upgrade=True)` →
  `docs/CODE_QUALITY.md.new == managed_body`, original byte-unchanged, the diff line printed,
  no `.new` for the other three. Gate half of R6 (r1 C4): commit the edited doc post-adoption
  → `gate.run_gate(root, range, strict=True)` yields no `reverse_ownership` finding;
  `docs/gates.md`'s row contains every `DOC_FOOTPRINT` entry. `monkeypatch.setattr(init,
  "SRC_DOCS", tmp_path / "nowhere")` → `RuntimeError` whose text names the path and "from the
  plugin's bin/af"; `monkeypatch.setattr(init, "SRC_DOCS", root / "docs")` on a second repo →
  `skip: docs (target is the checker's own source tree)` and no doc written, and
  `run_init(upgrade=True)` under the same patch stages no doc `.new` (r2-code-quality-1; red
  against: the predicate consulted by `_docs` only). Red against:
  `FRAMEWORK_SPAN` dropped (regex finds `F-017`), the differ branch inverted (an edited doc
  overwritten), `--upgrade` staging the seeds too, `DOC_FOOTPRINT` left off the gate tuple.
- **R7 `test_seeded_docs`** — `docs/ANTIPATTERNS.md` exists, `!=` `REPO/docs/ANTIPATTERNS.md`
  bytes, its `## ` headings are exactly three and start `## 8. Findings`, `## 9. Review-fix`,
  `## 10. Retroactive`, the head's `title:` line present; unit: `adopter_antipatterns` on a
  literal with rules 7–11 keeps exactly 8–10. `docs/lenses/` names `==` the source glob's; for
  each: `tests.test_lenses.lens_shape(doc, lens_catalog()) == []` (a seed is on-shape — one
  shape check, never a copy of it, r1 A8); the count of seeds carrying `## Project specifics`
  equals the source's count, every such line ends with `init.LENS_PLACEHOLDER`, and no
  non-placeholder value line from any source's section appears in any seed (r1 testing-6).
  Unit: `reset_specifics` on literals — a value with a colon and a URL, a continuation line,
  the section not last, a `- ` line without `: `, no section (byte-identical). Delete
  `docs/lenses/privacy.md`, edit `docs/ANTIPATTERNS.md`, rerun → privacy restored, the edit
  intact, summary `did: seeded docs (1 written, <n-1> present)`. Edit `security.md`,
  `run_init(upgrade=True)` → no `docs/lenses/security.md.new`, no `docs/ANTIPATTERNS.md.new`;
  on a repo adopted before this change (seeds absent) `run_init(upgrade=True)` writes them.
  Red against: reset regex inverted (filled values ship), the split keeping `## 11.`, seeds
  routed through `_install` (an edited seed reported as differing / staged), `_docs` skipped
  on `--upgrade`.
- **R8 `test_claude_block_routes_by_intent`** — `init.CLAUDE_BLOCK.count("\n") == 5`, marker in
  line 1, substrings `in-progress`, `/af:build F-NNN`, `/af:spec first`, `(evolve)`, `never
  a bare edit`; every `/af:<name>` in the block resolves to `commands/<name>.md` (r1 C11); no
  `docs/` path in the block outside `DOC_FOOTPRINT` (r1 C1) and neither `/af:init` nor
  `/af:kickoff` named (r2C3/r2A3); `docs/adoption.md`'s quoted block `== CLAUDE_BLOCK`.
  `_upgrade_claude` called directly on a CLAUDE.md holding `CLAUDE_DISCOVERY_BLOCK` stages
  nothing (r2-testing-1; red against: the state check dropped — the discovery block
  replaced). Unit: `_replace_block` on literals — block followed by `## Team
  notes` (only the block replaced), block at EOF, identical block (`None`), no marker
  (`None`), the marker quoted in prose before the real block (the real block replaced, the
  prose intact), the marker on a non-heading line only (`None`), a `#` line inside an
  edited block (window ends there). End-to-end: fixture CLAUDE.md = house rules + the block
  + `## Team notes\n…`; replace the block's line 3 on disk; `run_init(upgrade=True)` →
  `CLAUDE.md.new == house rules + CLAUDE_BLOCK + "## Team notes…"`, `CLAUDE.md` byte-unchanged,
  `diff CLAUDE.md CLAUDE.md.new` printed; restore the block → rerun stages nothing; a
  CLAUDE.md without the marker → init appends (R1) and stages nothing; a marker on a prose
  line → the pinned skip line. Red against: window end dropped (the team notes eaten),
  identical-block compare inverted, `CLAUDE.md` written instead of `.new`, first-marker rule
  dropped (the quoted marker's paragraph replaced).
- **R4 `test_self_verified_activation` (amended)** — after the existing probes: for every
  path in `MANAGED_DOCS`, `ANTIPATTERNS_DOC` and one lens, unlink → exit 1 naming `<rel>
  missing — run af init from the plugin's bin/af`, restore; one case with two docs missing
  names both (r1 testing-4); the vendored-rerun case (r2C8): a docs-less adopter with
  `SRC_DOCS` monkeypatched to `root / "docs"` → `run_init` exits 1 and every probe line
  carries the hint. Discovery
  (r1 C5/testing-2/A6, unconditional, this file): a fresh repo `run_init(discovery=True)` →
  the four managed docs and the seeds exist; unlink `docs/CODE_QUALITY.md` →
  `self_verify_discovery(root, ran_test=False)` returns 1 naming it; `tests/test_discovery.py`
  untouched. Red against: `_probe_docs` not appended on either path; `_docs` dropped from
  `_run_discovery`.
- **R2 `test_baseline_grandfathering` (unchanged, now covering the docs)** — the adoption
  range `X...A` passes strict with every installed doc in it; seen red in Commit 1 with
  `DOC_FOOTPRINT` left off the gate tuple.
- **D6 `tests/test_gate.py::test_adopter_footprint_exemption` (extended)** — a post-adoption
  commit editing `docs/lenses/security.md` yields no `reverse_ownership` finding under
  strict; a framework-mode range (no baseline) editing an unowned `docs/lenses/x.md` still
  yields one (red against: the exemption applied outside adopter mode).
- **R9 structural pin `tests/test_init.py::test_no_plugin_root_doc_reads`** (lands in
  Commit 2 with the skill edits — r1 testing-1): over every file under `skills/`, `agents/`,
  `commands/` and `hooks/` (r1 C2/testing-5): (1) the regex `CLAUDE_PLUGIN_ROOT\}?"?/docs`
  matches nowhere except `commands/init.md` and `commands/kickoff.md`, listed by name;
  (2) every `docs/<path>` an instruction names resolves to a `DOC_FOOTPRINT` entry,
  `docs/domain/`, or this exemption list, ruled here, each entry a human pointer, a comment
  or an example — never an agent input (r2C7, r2-testing-2): `commands/init.md` lines 7, 30,
  42 `docs/adoption.md` (the plugin-root contract the human is pointed at, exempt by file);
  `skills/implementing/SKILL.md` line 208 `(docs/adoption.md)` (a citation inside a
  rationale sentence, not a load instruction); `commands/retro.md` lines 66, 69
  `docs/retro.md` (the retro contract pointer for the human, the init pattern) and line 43
  `docs/tests/code` (an example owns path); `agents/verifier.md` line 99 `docs/x.md` (an
  example path); `hooks/session_start.sh` line 4 and `hooks/pretool_guard.sh` line 5
  `docs/hooks.md` (shell comments). Any path the build finds beyond this list is an R9 gap
  fixed in Commit 2 or `blocked:`, never a new exemption; (3) every `ANTIPATTERNS \d+`
  reference is in {8, 9, 10} or in the exemption list (`skills/implementing/SKILL.md` `4` —
  its `9` resolves; `commands/plan.md` `6` — Scope). Red against: the Commit-1 text of the
  planning skill (the copy clause) and `ANTIPATTERNS 7`. Per-skill halves (r1 C12):
  `tests/test_plan_command.py` asserts the planning skill names `docs/spec-format.md` and
  the "rerun the plugin's `af init`" sentence and matches no plugin-root doc read (red
  against the Commit-1 copy clause); `tests/test_spec_command.py` the same for spec-writing's
  5b (red against the Commit-1 5b catalog pointer
  `"${CLAUDE_PLUGIN_ROOT}"/docs/spec-format.md`). `tests/test_lenses.py` line 718's pin
  becomes the planning skill's new sentence. Cannot assert: that a session in a GitHub-source
  install reads only repo paths — D9's leg (c) and the human's transcript grep own that.
- **Cannot assert, honestly labelled**: that the seeded ANTIPATTERNS changes a critic's
  behaviour; that an adopter's `/af:plan` fills specifics; the plugin loader's path handling
  — R9's checkpoint, legs (a)–(f).

## Commits

Status: `shipped` → `in-progress` rides Commit 1 — the first commit touching an owned file
(the gate's `status_flip` refuses a drive-by flip, so the plan commit cannot carry it) — and
back to `shipped` at `/af:done` on the checkpoint-and-flip PR (D9; LOG 2026-10-03 (1)).
Honest wall label: from the spec commit d788a0b through Commit 0, `./bin/af check --all
--strict` is red on exactly the three unbuilt nodes (`tests: … F-005 R6/R7/R8: exit 4`) — the
inherent state of a shipped feature's evolution; from Commit 1 on it prints `exit 0`, and
`python3 -m pytest -q` prints `exit 0` at EVERY commit (moving pins land with the text they
pin — the R9 pin therefore lands in Commit 2). The pre-commit hook (`af check --fast
--changed`) runs no test nodes, so every commit passes it honestly; nothing lands with
`--no-verify`. Each unit's verify is two commands, exit status the gate: `./bin/af check
--all --strict; echo "exit $?"` and `python3 -m pytest -q; echo "exit $?"`.

0. **`docs(F-005): framework-only spans marked in the four managed docs; LOC budget 3300 → 3400`**
   — `docs/CODE_QUALITY.md`, `docs/SECURITY_PRINCIPLES.md`, `docs/ARCHITECTURE_PRINCIPLES.md`,
   `docs/spec-format.md` (D2: spans, `purpose:` rewrites, the stale-phrase fixes),
   `af_lib/checks.py` (`MAX_LOC`, on the human's yes — D8), `CLAUDE.md` (budget line),
   `docs/checks.md` (budget row), `product/decisions/LOG.md` (the raise line quoting 3296 and
   the estimate, naming that F-006 and F-002 bring their own; the three-doc-classes
   decision). 8 files. Unbuilt after: R6, R7, R8 (red wall unchanged). Declined raise → stop
   here, `blocked:` set (D8).
1. **`feat(F-005): af init installs the docs the agents read — managed, seeded, probed; in-progress`**
   — `af_lib/init.py` (D1, D3, D4, D5, D8 (a)/(c) deletions), `af_lib/gate.py` (D6),
   `af_lib/checks.py` (the placeholder import, D3), `tests/test_init.py` (R6, R7, R8, R4),
   `tests/test_gate.py` (D6 rows), `docs/adoption.md` (the steps table 8–10, the vendoring +
   upgrade contract, self-verify, a "Docs the agents read" section with D1's table, the
   plugin-binary rule, the exemption trade-off and the weak-probe limit, the new block
   quoted), `docs/gates.md` (footprint row), the feature file (status flip + one dated Notes
   line: measured LOC before/after, the VISION gap and the `_run_test_once` Ideas proposals,
   the weak-probe debt, any extra span wrapped). 8 files. Unbuilt after: none — both verifies
   print `exit 0`.
2. **`feat(F-005): planning and spec-writing read the catalog and starters from the repo`**
   — `skills/planning/SKILL.md`, `skills/spec-writing/SKILL.md`, `docs/workflow.md`,
   `tests/test_lenses.py` (the moved pin), `tests/test_init.py` (the R9 pin),
   `tests/test_plan_command.py`, `tests/test_spec_command.py` (the per-skill halves),
   `product/decisions/LOG.md` (F-023's sunset executed). 8 files. The one `co_change` waiver
   over the range is F-002's (`Sync-Waived: F-002 tests` — the raise and the import line).
3. **Build PR** → human merge (feature `in-progress`, `.claude-plugin/plugin.json` untouched —
   the milestone's closing PR bumps 1.0.1).
4. **Groom PR** (`/af:groom`, the only flow whose commits change BACKLOG.md — r2C5): commits
   the three Ideas lines this plan defers — the `_run_test_once` deletion (an F-020
   evolution, ~20 LOC), formal `af init` scaffolding `VISION_SKEL` (F-020), and the
   `ANTIPATTERNS 4`/`6` rationale pointers — so each deferral is tracked work (ANTIPATTERNS
   12), not a Notes-line proposal. Runs right after step 3, beside the checkpoint.
5. **ACTIVATION CHECKPOINT** (R9, D9) from a GitHub-source install of merged `main`: legs
   (a)–(f), each a dated SHA-bearing Notes line; fixes as `fix(F-005)` on the checkpoint PR.
6. **`/af:done`** on the checkpoint PR: verifier → `## Acceptance review`, the shipped flip as
   one commit over the reviewed sha — the checkpoint-and-flip PR.

## Review

**Round 1** (2026-10-11; critic and advocate on Opus, security on Opus, simplicity,
code-quality and testing on Sonnet — LOG 2026-10-10 rule 3). Verdicts: critic
`shippable-once-fixed` (C1–C12: 7 major, 5 minor, 0 blocker); advocate `qualified yes`
(A1–A9: 3 major, 4 minor, 2 info; protect set of 11); simplicity `shippable-once-fixed`
(simplicity-1..5: 2 major, 3 minor); code-quality `shippable-once-fixed` (code-quality-1..6:
3 major, 3 minor); security `shippable-once-fixed` (security-1..4: 1 major, 3 minor); testing
`shippable-once-fixed` (testing-1..10: 6 major, 4 minor). 46 findings, 0 blockers. One
contest: simplicity-2's fix (seed ANTIPATTERNS and the lens starters only on the formal path
or at graduation) is forbidden by the advocate's protect-set item 5 and A9 — the planner
rejected it with a reason, but a contest raised in a round is never settled by the planner
(step 6.2); round 2 audits it. Result: **not converged: contest**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | `CLAUDE_BLOCK` line 4 points at the plugin's `docs/adoption.md`, not an adopter path — R9 fails either way (major) | accepted — §D5: pointer replaced by "/af:init relays the contract"; §Tests R8 asserts no `docs/` path outside `DOC_FOOTPRINT` (round 2: the replacement clause itself deleted — r2C3/r2A3) |
| C2 | the R9 pin is narrower than its claim: directories, spelling, repo-relative docs paths, rule numbers, VISION (major) | accepted — §Tests R9 pin: four dirs, tolerant regex, docs-path audit with a reasoned exemption list, `ANTIPATTERNS \d+` audit; §Scope names the F-020 VISION gap and D9 leg (a) commits a hand-written VISION |
| C3 | frontmatter carries framework-only text spans cannot reach; regex too narrow (major) | accepted — §D2: `purpose:` fields truth-rewritten; regex widened (`skills/`, `agents/`, `capped at \d+ bytes`) and run over the whole copy |
| C4 | R6's linked node does not test the gate half of R6 (major) | accepted — §Tests R6: post-adoption edit passes strict inside `test_managed_docs`; `gates.md` row pinned there too |
| C5 | discovery install untested; the condition hands the decision to the builder (major) | accepted — §Tests R4: unconditional discovery assertions in `test_init.py` (with testing-2, A6) |
| C6 | leg (c)'s grep can pass falsely — subagent transcripts, non-Read reads (major) | accepted — §D9 (c): every JSONL under the project dir recursively, any tool input, positive control required |
| C7 | the raise covers unplanned work; the deletion list is paper (major) | accepted — §D8: 3300 → 3400 sized to this feature; (a) and (c) deleted here, (b) an Ideas line (round 2: committed by the groom PR, §Commits step 4 — r2C5; round 1 had it as a Notes-line proposal); F-006/F-002 bring their own (with A1, simplicity-3) |
| C8 | `reset_specifics` assumptions unpinned (minor) | accepted — §D3: heading-by-name section, top-level lines reset, continuation/nested/colon-less lines dropped |
| C9 | window undefined when the marker is not on a heading line (this repo's CLAUDE.md); `--upgrade` seeding unstated (minor) | accepted — §D5: block = first `## ` line carrying the marker, else a pinned skip line; §D1/§Tests R7: `--upgrade` seeds absent seeds via `_docs`, asserted |
| C10 | hard-coded counts (fourteen; rules 1–7/11–14; rule 15) drift (minor) | accepted — §D2 "every lens starter", §D3 head drops the ranges and numbers adopter rules `P1…`; no count in code, docs or tests (with A4, code-quality-3, testing-8) |
| C11 | commands named in the block unchecked; "resumes" unspecified (minor) | accepted — §D5 drops "resumes"; §Tests R8 resolves every `/af:<name>` to `commands/<name>.md` |
| C12 | co-change waived where a genuine test is cheap (minor) | accepted — §D7/§Commits 2: per-skill assertions in `tests/test_plan_command.py` and `tests/test_spec_command.py`; only F-002's waiver remains |
| A1 | raise sized for unplanned F-006/F-002 work; deletion list not real (major) | accepted with C7 — §D8 |
| A2 | LOC baseline contradicts the feature file (3115 vs 3296) (major) | accepted — §D8 states the re-measurement and its cause; Commit 1's Notes line corrects the feature file |
| A3 | block points at a doc the adopter lacks (major) | accepted with C1 — §D5 |
| A4 | "fourteen" hard-coded in a managed doc (minor) | accepted with C10 — §D2 |
| A5 | deferring the `ANTIPATTERNS 4/7` pointers risks R9; planning's file is touched anyway (minor) | accepted — §D7 rewrites planning's pointer in Commit 2; implementing's 4/9 and plan.md's 6 are the named exemptions (§Scope, §Tests) |
| A6 | R4's discovery test is a hedge (minor) | accepted — §Tests R4: decided, the node runs discovery itself; `tests/test_discovery.py` untouched (with C5) |
| A7 | open-ended span rule risks gutting generic guidance (minor) | accepted — §D2: extra spans are Notes lines; generic text reworded, never wrapped |
| A8 | R7 imports F-023's shape check — keep it (info) | noted — §Tests R7 says so |
| A9 | seeding in discovery is the simpler design; oppose a graduation seed site (info) | noted — the basis of simplicity-2's rejection; audited in round 2 |
| simplicity-1 | self-report undercounts moving parts, "0 checks" false (minor) | accepted — §Lens self-report enumerates |
| simplicity-2 | seeds in discovery are moving parts nothing exercises; seed at graduation instead (major) | rejected — contested by A9 and protect-set 5: a `seeds=` flag, a second probe set and a second install site cost more mechanism than 15 inert files, and R4's `must` names one probe set ("every managed and seeded doc"); `_run_graduate` already reaches `_docs` through `_run_formal`, so no graduation path is missing; §D1 states it — round 2 rules |
| simplicity-3 | the deletion line is thin; the raise pre-spends headroom (major) | accepted with C7/A1 — §D8 |
| simplicity-4 | the end-marker alternative is silently missing (minor) | accepted — §D5 states it and why it loses |
| simplicity-5 | move the stale-phrase fixes out so deletion does not drag them (minor) | rejected — the fixes ride a file Commit 0 touches anyway; a separate PR for two phrases is ceremony; the deletion drill already counts the docs as marker-only touches |
| code-quality-1 | the "pure" text functions read files (major) | accepted — §D1/§D2/§D3: `managed_body(text)`, `adopter_antipatterns(text)`; pair builders read; unit tests on literals |
| code-quality-2 | `_upgrade_claude` mixes decision and I/O (major) | accepted — §D5: `_replace_block(text) -> str | None`, unit-tested; `_upgrade_claude` = read, call, stage |
| code-quality-3 | self-report "none" wrong: gates.md row, adoption.md block quote, "fourteen", the head's ranges (major) | accepted — §D2/§D3 drop the counts; §D6 pins the gates.md row, §Tests R8 pins the adoption.md quote; §Lens self-report names both mirrors with their pins |
| code-quality-4 | `SEEDED_DOCS` is a constant nothing derives from (minor) | accepted — §D1: `ANTIPATTERNS_DOC`, `LENS_DIR` consumed by `_seeded_pairs` and `_probe_docs` |
| code-quality-5 | the weak vendored-copy probe needs a stated exit (minor) | accepted — §D4: named as accepted debt with its exit condition and no schedule, in adoption.md and Commit 1's Notes line |
| code-quality-6 | module size unstated (minor) | accepted — §D1: 726 → ~815 LOC and why the text functions stay |
| security-1 | crossings undercounted: reviewer instructions move in-repo; the exemption widens (major) | accepted — §Lens self-report: 3 crossings with STRIDE and reasons; §D6 states the trade-off and refuses the seeds-only variant; adoption.md tells adopters |
| security-2 | invoker of the new writes unstated (minor) | accepted — §D1 last paragraph, §Lens self-report |
| security-3 | writes follow a planted symlink (minor) | accepted — disposition "accepted with reason" in §Lens self-report (owner's own checkout, framework bytes; `_stage`'s existing behaviour); no code |
| security-4 | CLAUDE.md window's hostile inputs untested (minor) | accepted — §D5 first-`## `-marker rule; §Tests R8 unit cases: quoted marker, `#` inside the block, EOF |
| testing-1 | the R9 pin goes red at Commit 1 (major) | accepted — §Commits: the pin lands in Commit 2 |
| testing-2 | discovery path has no required test (major) | accepted with C5 — §Tests R4 |
| testing-3 | "no untested error path" false: self-skip, upgrade states, EOF window, differing-doc skip (major) | accepted — §Tests R6/R8 add each with its exact message; §Lens self-report re-answered |
| testing-4 | "each missing doc named" overstated (major) | accepted — §Tests R4: every managed doc, ANTIPATTERNS, one lens, plus a two-missing case |
| testing-5 | the pin's spelling, scope and tautology (major) | accepted with C2 — §Tests R9 pin; the `FRAMEWORK_FOOTPRINT` tautology dropped |
| testing-6 | one-phrase leak oracle; reset untested on synthetic input (major) | accepted — §Tests R7: section-count parity, no source value line in any seed, `reset_specifics` unit cases |
| testing-7 | circular oracle in R6; budget references uncaught (minor) | accepted — §D2/§Tests R6: two literal pins per doc; regex gains `capped at \d+ bytes` |
| testing-8 | hard-coded 14 and 19 (minor) | accepted with C10 — §Tests derives counts from the source glob |
| testing-9 | determinism and seams unstated (minor) | accepted — §Lens self-report testing line names the injection points; pure functions unit-tested |
| testing-10 | no negative test that the exemption stays adopter-mode only (minor) | accepted — §D6/§Tests: framework-mode range still yields `reverse_ownership` |

**Round 2** (2026-10-11, audit round; same models as round 1; every reviewer re-spawned fresh
with the pinned audit sentence). Verdicts: critic `shippable-once-fixed` (r2C1–r2C8: 3 major,
4 minor, 1 ruling); advocate `qualified yes` (r2A1–r2A6: 1 ruling, 4 minor, 1 info; protect
set restated below); simplicity `shippable-once-fixed` (r2-simplicity-1 withdraws
simplicity-2; r2-simplicity-2 minor); code-quality `shippable` (r2-code-quality-1..2, minor);
security `shippable` (r2-security-1..2, minor); testing `shippable` (r2-testing-1..2, minor).
Every reviewer audited the round-1 table and found every accepted disposition carried by its
named section and every deferral landing where named; the three exceptions the critic named
(C1's replacement text, C6's grep spelling, C7's "tracked" claim) are fixed below. The
round-1 contest is closed: simplicity-2 withdrawn by its own lens (r2-simplicity-1) and the
planner's rejection upheld by r2C1 and r2A1 — no blocker raised, none carried, none open;
no new contest (r2C8's fix was re-shaped to cost no LOC under r2A6's budget guard, not
refused). Convergence test: (a) every verdict in its accepting set; (b) no blocker rejected
or deferred; (c) no blocker open. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| r2C1 | rules on simplicity-2: the planner's rejection upheld — the fix adds more mechanism than it removes (ruling) | recorded — §D1 cites it; design unchanged |
| r2C2 | §D1 asserted the round-2 ruling before round 2 ran (minor) | accepted — §D1 now cites r2C1/r2A1/r2-simplicity-1 after the fact |
| r2C3 | C1's replacement clause ("/af:init relays the contract") re-opens C1 by another route — a loop-time pointer at an install command (major) | accepted — §D5: clause deleted, line 4 ends at "run by default"; §Tests R8 asserts neither `/af:init` nor `/af:kickoff` is named (with r2A3) |
| r2C4 | leg (c)'s grep misses the unexpanded `${CLAUDE_PLUGIN_ROOT}` and has no "found missing" criterion (major) | accepted — §D9 (c): pattern `CLAUDE_PLUGIN_ROOT\|\.claude/plugins/`, a second zero-hit grep over tool results for missing-file errors, positive control kept |
| r2C5 | the "tracked" deferrals are Notes-line proposals, not tracked work (major) | accepted — §Commits step 4: a groom PR right after the build PR commits the three Ideas lines; §Scope, §D8 and the C7 row reworded |
| r2C6 | header says `CLAUDE.md` is never changed; Commit 0 edits its budget line (minor) | accepted — header corrected; NFR-001 owns no code, so no `co_change` fires and no waiver is needed (verified against the feature file) |
| r2C7 | the R9 pin's docs-path exemptions were candidates, not rulings; implementing's exemption over-broad (minor) | accepted — §Tests R9 pin (2): every candidate ruled by file and line with its reason; implementing narrowed to `ANTIPATTERNS 4` (with r2-testing-2) |
| r2C8 | an old adopter's vendored rerun fails without a recovery hint on the self-hosting path (minor) | accepted — treatment re-shaped: the hint rides every `_probe_docs` line (0 extra LOC); §D1 names the two vendored-rerun outcomes and adoption.md's upgrade contract carries them; §Tests R4 adds the case |
| r2A1 | withdraws simplicity-2: seeding in discovery stays; protect-set item 5 holds (ruling) | recorded — §D1 cites it |
| r2A2 | §D1 claimed the ruling ahead of the round (minor) | accepted with r2C2 — §D1 |
| r2A3 | delete the "/af:init relays the contract" clause (minor) | accepted with r2C3 — §D5 |
| r2A4 | §Review never reproduced the protect set (minor) | accepted — the round-2 protect set is reproduced below |
| r2A5 | the plan never states that `owns` is unchanged (minor/info) | accepted — §Scope: owns unchanged, co-change by coverage; the feature file's open question is closed by this plan |
| r2A6 | budget guard: ~13 LOC headroom; no round-2 fix may spend it (info) | noted — §D8 records round 2's cost as `_own_docs` (+1 LOC) and nothing else in LOC dirs |
| r2-simplicity-1 | withdraws simplicity-2: no graduation path is missing, one probe set, the refusal is written down (ruling) | recorded — §D1 cites it |
| r2-simplicity-2 | the self-report's function count disagrees with its own list (minor) | accepted — §Lens self-report and §Architecture-time self-report: 11 functions, enumerated |
| r2-code-quality-1 | the self-hosting skip is decided in `_docs` only; `_upgrade` would stage doc `.new` files into the framework's own tree (minor) | accepted — §D1: one predicate `_own_docs(root)` read by `_docs` and `_upgrade`; §Tests R6: `--upgrade` under the patched source stages no doc `.new` |
| r2-code-quality-2 | the self-report omits the one new caller-visible rule and the prose descriptions (minor) | accepted — §Lens self-report code-quality line |
| r2-security-1 | crossing (3) understated: `docs/lenses/` is a directory prefix, so new files there are exempt too (minor) | accepted — §D6, §Lens self-report security (3) and adoption.md's section say "adding or editing any file under docs/lenses/, or editing the five named docs" |
| r2-security-2 | crossing (1)'s acceptance rests on the wrong reason (minor) | accepted — §D1 last paragraph and §Lens self-report: the plugin is already trusted (its agents/ and skills/ run verbatim); commit + PR review control what reaches git |
| r2-testing-1 | the testing self-report lists a discovery-state `_replace_block` case R8 never had (minor) | accepted — §Tests R8: `_upgrade_claude` called directly on a discovery-state CLAUDE.md stages nothing, red-against named; self-report corrected |
| r2-testing-2 | spec-writing's per-skill half names no red-against; "two example strings" unnamed (minor) | accepted — §Tests R9 pin: spec-writing red against the Commit-1 5b pointer; the example strings named by file and line (with r2C7) |

**PROTECT SET** (the advocate's round-2 restatement; no accepted fix removed or weakened any):
1. The three doc classes — MANAGED, SEEDED, NOT SHIPPED — with the framework's own
   ANTIPATTERNS as written, the governance spans and `docs/domain/` never shipped.
2. Sources derived at copy time from the plugin's `docs/` beside `bin/af`; no committed
   reset copies, no `templates/` mirror, no embedded strings (D1).
3. The generic body from `<!-- af:framework -->` spans plus truth rewrites; generic guidance
   reworded, never wrapped (D2, the A7 guard).
4. Seeds written once, never byte-compared, never staged by `--upgrade`; specifics reset in
   code; the lens set is the source glob with no count anywhere (D3).
5. One `_docs` install step on both the formal and discovery paths, one probe set, no
   `seeds=` flag or second install site (upheld in r2A1).
6. One copy/skip/differ protocol (`_install`) and one staging convention (`_stage`),
   `CLAUDE.md.new` included; `CLAUDE.md` itself never written by `--upgrade`.
7. The gate's footprint reads `init.DOC_FOOTPRINT`, no second literal list; the exemption
   applies in adopter mode only (D6, with its negative test).
8. The skills stop reading `${CLAUDE_PLUGIN_ROOT}` docs; F-023's copy clause deleted, not
   kept alongside (D7); the R9 pin exempts `commands/init.md` and `commands/kickoff.md` only.
9. The formal block stays five lines and routes by intent, "never a bare edit" included.
10. R9 is an activation checkpoint from a GitHub-source install of merged `main`, with the
    transcript-grep criterion and its positive control (D9); never replaced by pytest.
11. The LOC raise sized to this feature (3300 → 3400) through the governed path; deletions
    (a) and (c) really happen; R6–R8 never shrunk to fit the budget.

outcome: converged (round 2)
