# Plan: F-023 — Specialist lenses

Feature: `product/features/F-023-specialist-lenses.md`. Founding context: the 2026-09-23
design brief (`~/.claude-kipinateam/plans/now-that-our-plan-review-zazzy-toucan.md`, F-023
half) and its human decisions — commit-stage lens review at all four points, lenses
project-owned and per-project, one parameterised specialist rather than a per-lens agent
catalog (the predecessor built that catalog in 2026-03, never enabled it, deleted it a day
later), this repo seeding only the four lenses its own features use. The Plan reviewer's
dissent (defer the /af:done panel and the per-unit pass until retro evidence) is recorded
in the feature's Why for this panel to weigh. F-022 shipped the loop the specialist joins
(its accepting set already names "any later specialist reviewer"); F-018 shipped the
gated-doc pattern (`docs/domain/`) this feature generalises.

## Goal

Ship project-owned lens knowledge under `docs/lenses/` (four seeds, a 13-row catalog as a
menu), an optional `lenses:` frontmatter field parsed, rendered and checked fail-closed by
`af`, ONE fresh-context `specialist` agent that reviews a plan or a diff through exactly one
lens, and the wiring that makes matched lenses ride every altitude: the planner's draft
(`### Lens self-report`), the plan panel (one specialist per lens beside critic + advocate,
inside F-022's convergence test), the implementer's spawn (Code-time lines), the per-unit
commit review (specialist diff pass, one fix iteration, `Lens-Review:` trailer), /af:auto
(fail-closed stop), /af:done (diff panel before the verifier) and the verifier (per-requirement
`Feature lenses:` bullet plus an always-on `untested essentials:` note). `--panel <personas>`
is retired: `lenses:` is what it was reaching for, and it never fired. A feature without
lenses spawns no specialist at any altitude — today's flow, with exactly one always-on
addition: the verifier's `untested essentials:` note, evidence for a future coverage
decision and never a verdict input (C7/A2). Truth ownership is the F-009/F-018 split:
`af check` owns field validity and doc resolution (exit codes); pytest pins docs shape and
instruction content as tripwires and never claims a session obeys them; the four-leg
activation checkpoint (R5) proves firing; the verifier and the human merge own whether a
specialist's review was real.

## Scope

Covered: R1 (seeded lens docs + directory-wide shape + catalog), R2 (`lenses:` field and the
fail-closed check), R3 (specialist agent + reviewer lens rules + second gated exception),
R4 (the four altitudes wired as content, `--panel` swept), R5 (manual four-leg checkpoint;
its leg-(a) wording amended to "after F-023's PR merges in-progress" in the plan commit,
dated Notes line — C12).

NOT in scope, and where each lives instead:

- Seeding the other nine catalog lenses — the catalog is a menu; a project's first feature
  naming one generates it JIT at `/af:plan` (F-018 rule by pointer), human-reviewed in that
  plan's PR.
- `af init` seeding `docs/lenses/` (and `docs/domain/`) into adopting repos — a known adoption
  gap, widened here because a named lens with no local doc is a real dead reference and the
  check is correct to be red; groom intake as an Idea, never this PR (NEVER edit BACKLOG.md).
- `/af:retro` parsing `Lens-Review:` trailers and `outcome:` lines — groom intake.
- Coverage tooling behind the `testing` lens — no new dependency; the verifier's
  `untested essentials:` notes are the evidence the promotion rule reads later.
- A deterministic cap on `lenses:` length — the ≤3 bound is a plan-time tradeoff line and a
  spec-time recommendation, not a check (KISS; promote on observed abuse, VISION's rule).
- Lens docs as critic/advocate inputs — Design §0, sketch B, refused: the specialist is the
  lens's reviewer; the fixed pair's five inputs stay five.
- Amending `docs/CAPABILITIES.md`, `docs/plugin.md` — agents are census-reported with no cap
  (`tests/test_plugin.py`), nothing there names a count to fix.
- `tests/test_architecture_principles.py::test_five_input_wording_consistent` gaining the
  specialist as a fifth surface — F-016's test stays untouched; F-023's own R3 node asserts
  the specialist's five-input wording and the no-`six inputs` sweep across every agent and
  router surface (named deferral: one owner per pin).
- The `personas:` field — stays PM metadata, untouched; spec-format's row is not this PR's.
- `/af:kickoff`'s vision spar — reuses critic + advocate by its own decision (LOG 2026-09-21);
  no specialist joins it (a vision has no `lenses:`), no edit.

## Design

### 0. Lenses self-report and sketches

Architecture lenses, self-report. One idea (a lens rides every altitude) touches many files
by construction — each altitude is a different surface with a different owner — so the
design's job is to keep every surface's edit to a pointer or a one-line rule and to put ALL
lens knowledge in one place, `docs/lenses/<slug>.md`. File jobs: `docs/lenses/*.md` — one
perspective's plan-time questions and code-time lines; `agents/specialist.md` — review one
artifact through one lens; `af_lib/spec.py` — parse/validate one more optional list;
`af_lib/specgen.py` — render it; `af_lib/checks.py` — `check_lenses`, status-scoped like
`check_refs`. New dependencies: `check_lenses` reads `docs/lenses/` (a path, like
`check_refs`); no module gains an import. Deep module / narrow interface: the specialist's
caller knows two things — a slug and a target; a lens doc's reader knows one — the slug.
Isolate the volatile: every lens's content is in its doc; agents and skills name only the
path shape `docs/lenses/<slug>.md`. Deletion drill: remove `docs/lenses/`,
`agents/specialist.md`, `tests/test_lenses.py`, the `lenses` token in three Python files,
`check_lenses` and its `run_checks` line, one paragraph or bullet in four agents, four
skills, four routers and five docs; a feature file still naming `lenses:` keeps parsing
(unknown keys are carried in `raw`, never rejected). Features depend on shared
infrastructure, never on each other: the specialist joins F-022's loop through the verdict
vocabulary the loop already reserves for it; F-022's loop contract (vocabularies, audit
sentence, six evaluation steps, outcome line) is unchanged — one sentence in its file is
reworded (step 6.3(a)) and its co-owned F-009 R5 is rewritten in place, both noted on
F-022 (A5). General vs.
special-purpose: one agent parameterised by `lens:`/`target:` instead of N per-lens agents
(the predecessor's sprawl) and instead of two agents (plan-specialist, diff-specialist) —
the two targets share the lens, the fresh-context stance, the numbering and the never-writes
rule; only inputs and verdict vocabulary differ, and both are stated in one file.

Design it twice. **Sketch A (chosen)**: project-owned lens docs + one parameterised
specialist; lens docs load into the specialist only. **Sketch B**: lens lines inlined into
the critic's and advocate's spawn prompts, no new agent — cheapest, but it inflates the
fixed pair's inputs per lens, makes nobody's ONLY job the lens (the property the Why asks
for: "nothing reviews a plan or a diff for simplicity as its only job"), and gives diffs no
lens reviewer at all. **Sketch C**: one agent file per lens (the predecessor's F-0236) —
refused by the founding decision. A holds the five-input budget and gives one reviewer per
perspective; its cost is one more agent file (agents 4→5, census only) and, per lens, one
extra spawn per panel round and per work unit — bounded at three lenses by the tradeoff
rule and at zero when a feature names none. Tactical-vs-strategic, named: the per-unit diff
pass and the /af:done panel are the human's 2026-09-23 decision against the Plan reviewer's
deferral, weighed here and declined (A1): the deferral's own precondition — retro evidence —
can only be produced by the mechanisms it would defer (`Lens-Review:` trailers, the
verifier's lens notes), and cutting the per-unit pass removes the only commit-time reviewer
whose sole job is one lens, the gap the Why names. Both evidence channels land in git by
this plan, so the revisit is cheap. Distinct jobs, so a later deletion is arguable from
evidence (A3): the specialist GATES (approve/reject in an ephemeral transcript, recorded
only as the trailer); the verifier RECORDS the per-requirement lens note in the feature
file's `## Acceptance review` (the durable artifact); the auto-reviewer is the whole-change
safety gate when no human is present and sees the aggregate diff, not one unit. These two
overlap pairs (done panel/verifier bullet; /af:auto's inherited unit pass/auto-reviewer
bullet) are the first candidates a retro reads `Lens-Review:` trailers against.

Platforms: F-023 has no `platforms:` field — no domain doc loads, no staleness check.
Lenses: F-023 has no `lenses:` field either (the field ships here; R5(a) says so), so this
plan carries no `### Lens self-report` — the first plan that does is the checkpoint's leg (a).

Budget arithmetic, stated up front: custom LOC 2854/3000 today; §2 adds ≈16 → ≈2870.
Agents 4→5 (census, no cap). Skills, commands, hooks unchanged. Every plan-review spawn
with lenses costs (2 + N) reviewers per round, N ≤ 3; every work unit costs N diff spawns
(2N when a lens-fix iteration re-spawns the full set, C2); /af:done costs N. `lenses:`
absent or empty → zero specialist spawns anywhere. Honest common case (A7): once `/af:spec`
recommends `testing` for every feature with owned tests, N ≥ 1 is the expected case, not
the exception — the human declining at the interview is the lever; R5(c) records the
observed spawn count for one real unit so the first retro has a number.

### 1. R1 — `docs/lenses/<slug>.md`, four seeds, the catalog

Closed seed list, exact basenames (lowercase kebab-case; matching is exact string equality
between a `lenses:` entry and the basename minus `.md`): `simplicity.md`, `ux-usability.md`,
`resilience.md`, `testing.md`.

Pinned per-doc template (asserted directory-wide by `tests/test_lenses.py`, so a JIT doc
minted by another feature's plan PR fails pytest the moment it lands off-shape):

```
---
lens: <slug>                       # equals the basename minus .md
intent: <one line — the catalog row's intent, verbatim>
generated: YYYY-MM-DD
model: <exact model id that generated it>
sources: [<key sources consulted; "model knowledge only — <model id>" when no external research ran>]
---
# <Lens name> — lens

## Plan-time
- <question 1>            # 3–7 `- ` lines: thresholded, answerable against a plan
- …
Depth: <existing docs>    # REQUIRED for simplicity; optional elsewhere; precedes Self-report
Self-report: <one line the planner answers in the plan's ### Lens self-report — the section's last line>

## Code-time               # OPTIONAL section; MUST be absent for simplicity, architecture,
- <one-liner> (docs/lenses/<slug>.md)     #   product-value, security (the anti-mirror rule)
- …                                       # 3–5 `- ` lines, each ending (docs/lenses/<slug>.md)
```

Shape rules the test asserts (counting rules pinned so build improvises nothing): the five
frontmatter keys at line start inside the `---` block (`sources:` a non-empty inline list —
no count asserted, C9c); `lens:` value equals the basename; exactly two `## ` heading kinds
allowed (`## Plan-time` required, `## Code-time` optional), no others; plan-time questions
= `- ` lines between `## Plan-time` and the `Self-report:` line, 3–7 of them; exactly one
line starting `Self-report:`, and it is the LAST non-blank line of the Plan-time section
(R1's "ending in a Self-report: line", C9a); a line starting `Depth:` required when the slug
is `simplicity`, placed before `Self-report:`; `## Code-time`, when present, holds 3–5 `- `
lines to end of file, each ending with the literal `(docs/lenses/<slug>.md)` for its own
slug; absent when the slug is one of the four NO_CODE_TIME slugs — R1's "absent for
simplicity" is the seeded instance of the catalog's `none` rule, which the directory-wide
test applies to any of the four should a JIT pass mint one (C9b); ≤ 6144 bytes per doc
(SECURITY_PRINCIPLES' cap: three lens docs at draft ≈ 18 KB, under two platform docs).
Content bar (human PR review owns it): questions
name a threshold or an observable, never "is it good?"; the `Self-report:` line asks for a
count or a named thing; Code-time lines are imperative and end with the depth pointer, the
CODE_QUALITY line format. Lenses backed by existing material carry ONLY what does not exist
yet: `simplicity`'s `Depth:` names `docs/CODE_QUALITY.md`, `docs/ARCHITECTURE_PRINCIPLES.md`
and VISION's KISS; its Plan-time questions are the deletion/moving-parts/compensating-
mechanism questions the brief lists; it has no Code-time section because those lines
already ride every spawn (ANTIPATTERNS 6 — no second copy).

Seed generation at build time (commit 2): `simplicity` distilled by one subagent holding
CODE_QUALITY + ARCHITECTURE_PRINCIPLES + VISION and nothing else, its brief carrying the
load-bearing line "ONLY what does not exist yet — never restate ARCHITECTURE_PRINCIPLES'
eight lenses or CODE_QUALITY's ten; questions, not rules" (A10); `ux-usability`,
`resilience`, `testing` by one research subagent each under the template, WebSearch/WebFetch
where available, sources recorded honestly. Each seed's frontmatter carries the real model
id and date. The human reviews all four in the PR.

`docs/spec-format.md` (F-001's doc, coordinated) gains, under the frontmatter table: the
`lenses` row —

> | `lenses` | no | list of lens slugs, ≤3 recommended; each names `docs/lenses/<slug>.md`, loaded at plan draft, plan review (one `specialist` reviewer per lens), build (Code-time lines in the implementer spawn + per-unit diff review), `/af:done` (diff panel + verifier bullet); `af check` fails closed when an `in-progress`/`shipped` feature names a lens with no doc by exact basename — `backlog` exempt because `/af:plan` generates a missing doc JIT |

— a `## Lens docs` section carrying the template above verbatim and the 13-row catalog
(`| slug | intent | code-time |`): `simplicity`, `ux-usability`, `resilience`, `testing`,
`architecture`, `product-value`, `security`, `performance`, `type-safety`, `data`,
`observability`, `api-compat`, `privacy` — intents as the brief's table, code-time column
`none` for `simplicity`, `architecture`, `product-value`, `security` and `yes` for the other
nine; a sentence that the catalog is a menu, not a load-out (this repo seeds four); the
"not a lens" sentence ("quality" is `simplicity`'s territory); that project-specific
slugs outside the catalog are legal and JIT-generated the same way; and the staleness
sentence (C8): lens docs are resolved and JIT-generated under the platform-doc rules but
EXEMPT from the 90-day staleness clause — a project's simplicity or testing questions do
not move on a vendor's schedule, and a hand-tuned lens doc is never re-minted by a plan
run; regeneration is a human's explicit request. The test asserts each of the 13 slugs has
a row and the four `none` cells.

### 2. R2 — the `lenses:` field and `check_lenses` (≈16 LOC)

`af_lib/spec.py`: `Feature.lenses: Any = None`; `"lenses"` appended to `_FIELDS`; the
optional-list loop becomes `for opt in ("personas", "platforms", "lenses")` — error text
`lenses: must be a list of strings, got …` (the existing message shape). Absent = `None` =
valid. Unknown-key policy unchanged.

`af_lib/specgen.py`: `"lenses"` in `TOP_KEYS`; `"lenses"` appended to `_render`'s key
tuple after `"platforms"` (rendered as an inline list of double-quoted strings by `_v`,
round-tripped by the existing deep-equality self-check); `cmd_new`'s pass-through loop
becomes `for key in ("personas", "platforms", "lenses")`. Zero new lines beyond the tuple
edits.

`af_lib/checks.py` — new pure function, placed after `check_refs`:

```python
def check_lenses(root, features) -> list:
    """Status-scoped like refs: every lenses entry of an in-progress/shipped
    feature must resolve to docs/lenses/<slug>.md by exact basename equality.
    backlog is exempt — /af:plan's JIT pass seeds the doc; a non-list value is
    check_schema's finding (spec.validate), never silently skipped here."""
    root = Path(root)
    out = []
    for f in features:
        if f.status not in ACTIVE or not isinstance(f.lenses, list):
            continue
        for slug in f.lenses:
            ok = isinstance(slug, str) and slug and Path(slug).name == slug \
                and (root / "docs" / "lenses" / f"{slug}.md").is_file()
            if not ok:
                out.append(Finding("lenses", f.path,
                                   f"{f.id}: lens {slug!r} has no docs/lenses/{slug}.md"))
    return out
```

`run_checks`: `findings += check_lenses(root, scoped_f)` directly after the `check_refs`
line — `--fast` set, `--changed`-scoped like refs. `Path(slug).name == slug` refuses a slug
carrying a separator or `..` (a path is not a basename) with the same finding text. A
`lenses:` value that is a string is a `schema` finding at every status (validate runs
unscoped by status) — R2's "red on a non-list value". `docs/checks.md` (F-002's doc,
coordinated): one `lenses` row in the checks table (scoping: `in-progress` + `shipped`;
`backlog`/`retired` exempt) and `lenses` added to the `--fast` mode list.

Design it twice, small: putting resolution inside `check_refs` (treat `docs/lenses/<slug>.md`
as an implied owns glob) was sketched and refused — it would make a lens doc look owned by
every feature naming it, and `refs` findings say "owns glob", which this is not.

### 3. R3 — `agents/specialist.md` and the reviewers' lens rules

`agents/specialist.md`, frontmatter `name: specialist`, `tools: Read, Grep, Glob, Bash`
(Bash for reading a diff, the auto-reviewer's grant; the plan target needs none of it —
honest label in the file), description: "One-lens reviewer for /af:plan, /af:build and
/af:done — parameterised by `lens: <slug>` and `target: plan | diff`; fresh context, judges
one artifact through one lens only, findings `<slug>-1..n`, one verdict line, never
writes". Body, pinned:

- Stance: "You are the SPECIALIST — one lens, one reviewer. Fresh context." Parameters come
  from the spawn prompt: `lens: <slug>`, `target: plan | diff`. Judge ONLY against the
  concerns `docs/lenses/<slug>.md` names; a concern outside the lens is not your finding —
  this is what keeps N specialists from becoming N generalists.
- `target: plan` — inputs: the five panel inputs (the plan under review, the feature file,
  `product/VISION.md`, `docs/ANTIPATTERNS.md`, `docs/ARCHITECTURE_PRINCIPLES.md`) plus
  `docs/lenses/<slug>.md` plus `docs/domain/<platform>.md` per matched `platforms:` entry;
  the honest label verbatim ("your tools permit reading more; the five-input restriction is
  self-enforced discipline, and reading beyond it voids the fresh-context premise"); hunt
  through the lens's `## Plan-time` questions and check the plan's `### Lens self-report`
  line for your lens answers its `Self-report:` honestly; findings numbered `<slug>-1..n`
  (`ux-usability-1`) — from round 2 on the spawn prompt supplies the round prefix and you
  number `r<N>-<slug>-k` (C3); each with severity `blocker | major | minor`, the concrete
  failure scenario and a separately labeled `suggested fix:`; end with exactly one line
  `verdict: shippable | shippable-once-fixed | reject`. Fail-closed (C4): the planning
  skill's panel rule applies to you as to every reviewer — a missing or malformed verdict
  line counts as `reject` for your lens and the round cannot converge on it; never emit an
  ambiguous verdict.
- `target: diff` — inputs: the feature file, the plan file (may be absent — say so), and
  `docs/lenses/<slug>.md`, plus what to review, named in the prompt: a git range
  (`BASE...HEAD`) or the working tree (`git diff HEAD` plus untracked paths from
  `git status --porcelain`) — read it yourself, never a diff pasted into your prompt
  uninspected; an empty diff is `reject` with the single finding `<slug>-1: nothing to
  review` (C6); judge the change against the lens's `## Code-time` lines, or its Plan-time
  questions when the doc has none; override matching (C1): a finding is not re-raised ONLY
  when the feature file's `## Notes / decisions` carries a line `lens <slug> override:
  "<the Code-time line or finding text>" — <reason>` or `lens <slug> deferred: "<the
  finding text>" — <where it lands>` whose quoted text names the same Code-time line or
  concept as your finding; a bare override line naming no finding suppresses nothing;
  findings `<slug>-1..n`, each a concrete violation naming the Code-time line it breaks;
  `reject` only for a violation you can name that way — an observation is a finding under
  `approve`; end with exactly one line
  `verdict: approve | reject`, and the fail-closed clause: "Your output is trusted only if it
  ends with that literal `verdict: approve` line; the caller treats anything else — a crash,
  a timeout, truncated or malformed output, a missing verdict line entirely — as `reject`".
- "You never write files, never commit, and never merge a pull request. You review; the
  planner, the implementer or the human revises."

`agents/critic.md` and `agents/advocate.md` — one paragraph directly after the Platform docs
paragraph (keeps every existing pin: "five inputs", "self-enforced discipline", "adds
`docs/domain/<platform>.md`"):

> Lens docs: the feature's `lenses:` field seats one `specialist` reviewer per lens beside
> you on the panel. `docs/lenses/<slug>.md` is that specialist's input, not yours — do not
> read it; a lens-scoped concern is the specialist's finding to raise, and its verdict enters
> the same convergence test as yours. Your five inputs stay five.

`agents/verifier.md` — (i) a bullet directly after `Platform fit:`, its siblings' shape:

> - Feature lenses: resolve each entry in the feature's `lenses:` field to
>   `docs/lenses/<slug>.md` yourself and load it; check the implementation against that
>   lens's `## Code-time` lines (its `## Plan-time` questions when it has none), citing the
>   lens and concept by name in that requirement's note — cite any violated concept by
>   name. A violation that breaks the `must:` is a mismatch; one that does not is still a
>   named note — never silently dropped. A named lens with no doc is itself a named note
>   (and an `af check` red the flip cannot pass).

(ii) an always-on addition to the mutation-probe bullet, after "A probe that stays green is
theater → mismatch.": "Then record, as `untested essentials:` in that requirement's note,
the error paths and boundaries of the owned change that no test exercises — `none` when you
find none. A note, never a verdict input: it is the retro evidence a later coverage decision
reads." (A4/C7: `/af:retro` exists — `commands/retro.md`, F-014 — but reads no such note
today; the sentence names no consumer that does not read it.) The pinned example block's
R1 line gains `; untested essentials:
none` (the block still round-trips through `gate._review`). `tests/test_done_command.py`'s
`count("cite any violated concept by name") == 2` becomes `== 3` (F-011's test, coordinated,
same commit as the agent edit — a red otherwise).

`agents/auto-reviewer.md` — one bullet appended to "Hunt for:":

> - Violations of the feature's lens docs: resolve each `lenses:` entry to
>   `docs/lenses/<slug>.md` yourself (read on demand, never pasted) and check the diff
>   against its `## Code-time` lines; a violation is a numbered finding, and a `reject` when
>   it breaks a `must:` or an ANTIPATTERNS rule.

`docs/ARCHITECTURE_PRINCIPLES.md` (F-016's doc, coordinated; preamble only, no ninth lens,
≤ 8192 bytes — 5205 today): the budget sentence becomes

> The panel's always-on input budget is five: a sixth always-on input must displace one,
> never stack; matched platform docs (`docs/domain/`, F-018) are the gated exception —
> loaded only on a `platforms:` match and budgeted by their own 10240-byte per-doc cap — and
> matched lens docs (`docs/lenses/`, F-023) the second: loaded only on a `lenses:` match,
> budgeted by a 6144-byte per-doc cap, and read by that lens's specialist reviewer alone,
> never by the critic or advocate.

(`gated exception` and `never stack` stay as substrings — F-018's test keeps passing.)

### 4. R4 — the four altitudes, as content

**4a. `skills/planning/SKILL.md`** (F-009/F-022's file, coordinated).

- Step 1 gains: "…and, when the feature's `lenses:` field is set, `docs/lenses/<slug>.md`
  per entry — resolved, staleness-checked and JIT-generated under the Platform docs rules
  below applied with `lenses:` for `platforms:` and `docs/lenses/` for `docs/domain/` (one
  rule set, referenced never copied) — the Load rule, the UNCOMMITTED handling and the JIT
  fallback apply; the 90-day staleness clause does NOT (lens docs are exempt, C8: a
  hand-tuned lens doc is never re-minted by a plan run); a JIT lens doc follows the lens
  template in `docs/spec-format.md` and is committed alongside the plan, human-reviewed in
  the same PR. More than three matched lenses is a named tradeoff line in the plan, never a
  silent load."
- Step 2 gains, after the eight-lens block: "**Lens self-report.** When `lenses:` is
  non-empty, `## Design` carries a `### Lens self-report` subsection: one line per matched
  lens answering that doc's `Self-report:` line. Absent when the feature names no lenses."
- Step 3 — which is F-022's per-round spawn step ("**Panel, round r (r ≥ 1)**: Spawn EVERY
  reviewer fresh, IN PARALLEL"), so an edit here seats the specialists in every round, not
  only the first (C3 — the sentence is generic, quoted from the skill as it stands): the
  `--panel` sentence ("plus — with `--panel <personas>` — one persona reviewer per name …
  like any other") is REPLACED by: "plus one `specialist` subagent per matched lens
  (`lens: <slug>`, `target: plan`) in the SAME parallel message, every round — the same
  five inputs plus `docs/lenses/<slug>.md` plus the matched platform docs; findings
  `<slug>-1..n` in round 1 and `r<N>-<slug>-k` from round 2 (`r2-simplicity-1`, the round
  prefix supplied by the spawn prompt), the critic's verdict vocabulary; specialist findings
  enter the same disposition table and its verdicts the convergence test; the fail-closed
  panel rule below covers a specialist's missing verdict exactly as the critic's (C4)." The
  Finding IDs sentence drops `P1..Pn`/`r2P1` and gains the `r2-simplicity-1` example.
- Step 6.3(a): "critic, persona reviewers and any later specialist reviewer" becomes
  "critic and every specialist reviewer" — the literal ``specialist reviewer `shippable |
  shippable-once-fixed`, advocate `yes | qualified yes` `` stays intact (F-022's set-equality
  test parses it).
- No other step changes; F-022's vocabularies, audit sentence and outcome line are untouched.

**4b. `commands/plan.md`.** Route item 2 becomes: "Specialist reviewers are selected by the
feature file's `lenses:` field (≤3 recommended) — one `specialist` per matched lens joins
the panel alongside critic + advocate, never replacing them; there is no flag. See the
skill." Item 3 drops "combinable with `--panel`". The hard line on inputs gains "; each
specialist additionally receives its own `docs/lenses/<slug>.md`" after "nothing else".

**4c. `--panel` sweep.** After this PR the literal `--panel` appears nowhere under
`CLAUDE.md`, `commands/`, `skills/`, `docs/` (R4's node greps them; `product/` is history
and exempt). `docs/workflow.md`: the `--panel` table row becomes a `lenses:` row ("one
`specialist` per lens named in the feature file's `lenses:` field joins critic + advocate —
same five inputs plus its lens doc, `<slug>-n` findings, same disposition table, same
convergence test"); the "Honest label for `--panel`" paragraph becomes the honest label for
lenses (the checkpoint's four legs prove firing; cost bound: `lenses:` absent = today's flow,
else rounds × (2 + N) + units × N + N, N ≤ 3). F-009 R5 is rewritten in place (F-016/F-022
precedent, dated `[Decision]` Notes line in the same commit — `shipped_requirements` demands
it): `must:` "specialist reviewers selected by the feature file's `lenses:` field join the
panel alongside critic + advocate, never replacing them; no `--panel` flag exists on the
router (retired 2026-09-24, never fired) — pytest asserts the router states it; both
surfaces stay within CI budgets (deltas)"; `test:` node renamed
`test_specialists_join_default_panel`; the old node's `P1..Pn` / `one-line persona lens`
pins are removed with it, the budget-delta assertion kept.

**4d. `skills/implementing/SKILL.md` and `commands/build.md`** (F-012's and F-020's files,
coordinated).

- Pinned template: ONE indented line inserted after the last security lens line and before
  "If the unit is ambiguous":

  ```
    Feature lenses (the feature's lenses: field; omit this line when the field is empty or absent): <the ## Code-time lines of each matched docs/lenses/<slug>.md, verbatim, indented under this line>
  ```

  Indented (never a `- ` line at column 0, so `test_minimal_context_assembly`'s
  EXACTLY-five stays true); names neither `docs/CODE_QUALITY.md` nor
  `docs/SECURITY_PRINCIPLES.md` and carries no `for depth:` (the ten/five/one pinned counts
  stay intact). Pasted lines, not a sixth input: the R1 boundary sentence already covers
  on-demand reads under a template instruction. `## Discovery substitution` gains one
  bullet: "The Feature lenses line is omitted: there is no feature file, hence no `lenses:`
  field."
- Loop contract, new pinned line (full-line identical in router and skill, the `pinned()`
  discipline), placed after the Verify command paragraph and before the max-3 line:

  ```
  Lens review: one specialist (target: diff) per matched lens after a green verify, before the commit is proposed — one fix iteration, then the human decides.
  ```

  Skill paragraph under it: only when `lenses:` is non-empty; spawn IN PARALLEL, foreground,
  each with the feature file, the plan file, `docs/lenses/<slug>.md` and "the working tree:
  `git diff HEAD` plus untracked paths from `git status --porcelain`"; a missing verdict line
  counts as `reject`. Any `reject` → ONE lens-fix iteration: a fresh fix subagent (the pinned
  template PLUS `Previous attempt failed; full failure output:` + the specialist findings
  verbatim + the verify line), re-verify (a red here enters the ordinary verify-fix loop and
  its max-3 count — the lens-fix iteration is a separate, single budget), then re-spawn ALL
  matched specialists fresh — the diff changed, so every earlier `approve` is void (C2; cost
  one extra round of N spawns). Still `reject` → the human decides, findings relayed
  VERBATIM: fix by hand and re-run the full pass; override — the session records
  `./bin/af spec evolve <ID> --discovered "lens <slug> override: \"<Code-time line or
  finding text>\" — <reason>"` inside the unit and commits (the quoted text is what the
  specialist matches, C1); or defer — `… --discovered "lens <slug> deferred: \"<finding
  text>\" — follow-up for <ID>"`. The batch commit carries one trailer
  `Lens-Review: <slug>=<approve|fixed|overridden|deferred>[, …]`, absent when the feature
  names no lenses, each value describing that lens's verdict on the FINAL diff (`fixed` =
  rejected once, approved after the fix). Honest label (C10): no gate checks the trailer's
  presence or format — it is best-effort session behaviour, proven once by R5(c), with a
  named promotion trigger: three observed omissions on lens-bearing commits make a
  pre-push/CI grep tracked work (a one-line check, LOC named then), never a per-plan patch.
- Router: step 5b — the pinned `Lens review:` line + "the skill carries the contract"; step 7
  reports the trailers made. Flip wording, both files (the third occurrence — LOG 2026-09-12
  promotion trigger; tracked here via F-012's Notes line, never another per-plan deviation):
  "The ONLY status write is `backlog → in-progress`, riding the first content commit whose
  diff leaves every requirement `test:` command it activates green — when node-scoped test
  commands span batches, that is the last content commit (LOG 2026-09-12)"; router step 2
  likewise. `test_never_done_on_red`'s substring ("…riding the first content commit") holds.
  This is not instruction-as-gate (A6): the gate already exists — `check_tests` binds at
  ACTIVE and goes red on an early flip; the amendment makes the instruction match the exit
  code, not the reverse.
- `tests/test_build_command.py` (F-012's test, coordinated): pins the placeholder line
  (exactly one line containing `Feature lenses`, indented, not starting `- `), keeps every
  count. `tests/test_discovery.py` (F-020's test): the substitution names the omitted lens
  line. `docs/adoption.md` (F-020's doc): one clause — discovery has no `lenses:`, the
  implementer runs with the always-on lens set only.

**4e. `commands/auto.md`, `docs/autonomy.md`, `agents/auto-reviewer.md`** (F-013's,
coordinated). Step 5 gains a third bullet: "The `implementing` skill's lens review is
inherited unmodified; with no human present, a `reject` still standing after its one fix
iteration is treated exactly like an `auto-reviewer` rejection — `gh pr comment` with the
findings verbatim, skip, surfaced, STOP THE RUN (fail-closed: the human decision point has
no human)." `docs/autonomy.md`: one sentence beside the auto-reviewer paragraph.
`tests/test_auto.py`: one pin for the bullet (co-change; the never-merges grep unchanged).

**4f. `skills/completing/SKILL.md` and `commands/done.md`** (F-011's). New step **2b.
Specialist diff panel** between checks and manual re-verification — placed here so the
human's manual re-verification is not spent on a build a `reject` sends back: only when
`lenses:` is non-empty; spawn one `specialist` (`target: diff`) per matched lens IN
PARALLEL, foreground, inputs the feature file, the plan file, `docs/lenses/<slug>.md` and
the range `BASE...HEAD` (BASE = `origin/main` when an `origin` remote exists, else `main`),
which it reads itself; a missing verdict counts as `reject`. Any `reject` → relay findings
VERBATIM and STOP: no manual re-verification, no verifier spawn, no flip, no fix loop here
(the kept rule). The landing is pinned (C5), two human routes verbatim: (i) fix by hand on
the feature branch, `./bin/af check --all --strict` green, commit with a `Lens-Review:`
trailer, re-run `/af:done`; (ii) record the decision — the same `af spec evolve` override /
deferral lines as §4d, committed — then re-run `/af:done`; the specialist honors the
recorded line, so the re-run passes on that finding. A fix large enough to need an
implementer is a re-plan item: `/af:plan` adds a `## Commits` entry, which gives `/af:build`
a unit and §4d's pass runs there. Harvest variant: the same step per feature over the
graduation PR's `BASE...HEAD` (the harvest route runs on a branch off `main` by its own
precondition (c), so the range is never empty; an empty diff is the specialist's `reject`
regardless, C6), the specialist told no plan file exists. Router: step 1b, one line. The
verifier bullet (§3) is the fourth commit-stage point.

**4g. `skills/spec-writing/SKILL.md`** (F-008's/F-020's). Interview step **4b. Lenses** —
"which perspectives (≤3) should review this feature's plan and diffs: list the `intent:`
line of every existing `docs/lenses/*.md`, then the catalog table in `docs/spec-format.md`
for anything unseeded (an unseeded slug is JIT-generated at `/af:plan`, human-confirmed
first); recommend `testing` for every feature whose `owns.tests` is non-empty — the human
may decline; omit honestly. Criterion: each chosen lens names a concern this feature's
`must:` lines can violate." JSON handoff gains `"lenses": ["optional — at most three
recommended"]`. `docs/workflow.md`'s `/af:spec`, `/af:build` and `/af:done` rows each gain
one clause naming the lens step; its honest label carries the A2/A7/C10 sentences (the
always-on verifier note as the one exception to "today's flow"; N ≥ 1 as the expected case;
the trailer as best-effort with its promotion trigger).

### 5. R5 — activation checkpoint, four legs

Recorded as dated Notes entries via `af spec evolve F-023 --discovered`, evidence firsthand
(committed plan text, committed lens doc, commit trailer, transcript — never the
orchestrator's paraphrase). Legs: (a) a `/af:plan` run on a feature naming two or three
lenses shows the specialists spawned in the SAME message as critic + advocate, `<slug>-n`
findings in the disposition table, `### Lens self-report` present, the `outcome:` line
closing — candidates: the first in-repo feature spec'd after F-023's PR MERGES in-progress
with `blocked:` set (F-018's pattern; "after F-023 ships" would wait on a ship that waits on
this leg, C12 — R5's wording is amended in the plan commit with a dated Notes line), its
`/af:spec` now asking the lens question, else a scratch repo; (b) a feature naming an unseeded lens
(`game-feel` in a scratch repo) yields a reviewable `docs/lenses/game-feel.md` committed
alongside the plan; (c) a `/af:build` run whose transcript shows the Feature lenses line in
the implementer spawn, a per-unit diff pass, and a `Lens-Review:` trailer on the commit;
(d) a `/af:done` run showing the diff panel before the verifier and a verifier note citing a
lens concept by name. Leg (c)'s entry also records the observed specialist spawn count for
that unit (A7). Anti-stall (F-018 precedent): three real loops after the blocker is
set with no lens-bearing feature arising = a dated Notes observation and a human decision —
retag a genuine upcoming feature with a truthfully applicable lens, run the scratch repo, or
record a leg unobserved-by-decision; never an indefinite silent stall. One leg observed =
named open observation carried in Notes until the rest land.

## Tests

All F-023 nodes live in `tests/test_lenses.py`; every node is a labeled content tripwire
except R2, which exercises code. Cross-feature test edits are named per surface above and
listed in Commits.

- **R1 `test_seeds_and_catalog_shaped`** — genuinely asserts: the four pinned basenames exist
  under `docs/lenses/`; EVERY `docs/lenses/*.md` passes the shape predicate of Design §1
  (frontmatter keys, `lens:` = basename, heading set closed at two, 3–7 plan-time `- ` lines
  before exactly one `Self-report:`, `Depth:` for `simplicity`, Code-time 3–5 lines each
  ending `(docs/lenses/<slug>.md)` when present, absent for the four NO_CODE_TIME slugs, ≤
  6144 bytes); `docs/spec-format.md` carries a row for each of the 13 catalog slugs with
  `none` in the four pinned rows. Cannot assert: question quality or currency (human PR
  review), or that a planner loads a doc (R5).
- **R2 `test_lenses_field_resolves_fail_closed`** — tmp-repo fixtures via `from
  tests.test_checks import mini_repo, write` (reuse, never a second copy — C11c; the
  precedent is `test_discovery.py` importing `test_build_command`'s helpers; the feature
  frontmatter is written inline because `feature()` has no `lenses` parameter and F-002's
  helper is not this PR's to widen): an `in-progress` feature with `lenses: [x]`, an owned
  file and `docs/lenses/x.md` → `run_checks(mode="fast")` has no `lenses` finding; delete
  the doc → exactly one finding, `check == "lenses"`, message naming the id, `'x'` and
  `docs/lenses/x.md`; `lenses: "x"` → a `schema` finding naming `lenses`; a `backlog` feature
  with the missing doc → no `lenses` finding; `lenses: ["../x"]` → a `lenses` finding.
  Backend: `specgen._render` with `lenses` re-parses equal (the emitter's own round-trip);
  `cmd_new` accepts the key (`TOP_KEYS`). Real repo, library-level: every feature validates
  with the field optional. Each assertion was seen red against the corresponding break
  (missing `check_lenses` line in `run_checks`; loop tuple without `lenses`) — the builder
  names the break in the unit summary. Cannot assert: that `/af:plan` generates a missing
  doc (R5 b).
- **R3 `test_specialist_and_reviewer_contracts`** — `agents/specialist.md`: `name:`/`tools:`
  frontmatter lines, `one lens, one reviewer`, `target: plan`, `target: diff`, `<slug>-1..n`,
  `blocker | major | minor`, `suggested fix:`, `verdict: shippable | shippable-once-fixed |
  reject`, `verdict: approve | reject`, the fail-closed clause (`as \`reject\``) AND its
  plan-target twin (`counts as \`reject\` for your lens`), `r<N>-<slug>-k`, `nothing to
  review`, the override grammar (`lens <slug> override:`, `suppresses nothing`), `not
  re-raised`, `self-enforced discipline`, `five inputs`, `never write files`, `never merge a
  pull request`; critic and advocate carry `Lens docs:` and `do not read it` while keeping
  `adds \`docs/domain/<platform>.md\``; verifier carries `Feature lenses:`, `docs/lenses/`,
  `yourself`, `untested essentials:` and three occurrences of `cite any violated concept by
  name`; auto-reviewer carries `docs/lenses/<slug>.md` and `yourself`;
  `docs/ARCHITECTURE_PRINCIPLES.md` ≤ 8192 bytes with `docs/lenses/`, `gated exception`,
  `never stack`; five-input consistency: no `six inputs`, `four inputs` or `four-input` in
  any `agents/*.md` or `commands/plan.md`. Cannot assert: a specialist obeys its scope, or a
  verifier writes the note (R5 d).
- **R4 `test_altitudes_wired`** — planning skill: `docs/lenses/<slug>.md`, `### Lens
  self-report`, `one \`specialist\``, `SAME parallel message`, `More than three matched
  lenses`, `r<N>-<slug>-k`, `r2-simplicity-1`, and the F-022 accepting-set literal still
  present; sweep: the literal `--panel` absent from `CLAUDE.md`, `commands/*.md`,
  `skills/**/*.md`, `docs/**/*.md` (assertion names file); implementing skill: exactly one
  template line containing `Feature lenses`, indented, not starting `- `, the `- ` input
  count 5, the `docs/CODE_QUALITY.md` `- ` count 10, the security `- ` count 5, exactly one
  `for depth:` line; `Lens review:` full-line identical in router and skill; `one fix
  iteration`, `re-spawn ALL matched specialists`, `the human decides`, `Lens-Review:`,
  `lens <slug> override:`, `no gate checks the trailer` present; router and skill carry the
  amended flip wording (`every requirement \`test:\` command it activates green`); the
  planning skill's step-1 pointer says lens docs are exempt from staleness (`exempt from the
  90-day`); completing skill: `Specialist diff panel` whose index precedes the verifier
  step's, `re-run \`/af:done\``, `BASE...HEAD`, `never empty`; done router names the panel;
  `commands/auto.md`: `Lens review` and `STOP THE RUN` in the same bullet; spec-writing:
  `Lenses`, `recommend \`testing\``, `"lenses"` in the JSON block. Cannot assert: any of it
  fires (R5).
- **R5** — manual; Commits entry 8.

Cross-feature nodes touched (each a genuine pin, none a padding edit): `test_plan_command.py`
(R5 node renamed and rewritten), `test_done_command.py` (count 3), `test_build_command.py`
(placeholder pin), `test_auto.py` (lens stop pin), `test_discovery.py` (omitted-line pin),
`test_spec.py` (`lenses` non-list schema error), `test_checks.py` (pipeline surfaces a
`lenses` finding), `test_spec_command.py` (render passes `lenses` through).

## Commits

**Sequencing rule, stated once.** `check_tests` runs every non-manual `test:` command of an
in-progress feature, and R1–R4's node-scoped commands span six batches; the atomic cure is
~30 files. So the `backlog → in-progress` flip rides the LAST content commit (commit 6), the
one whose diff makes every activated command green — F-018's re-plan pattern, and the THIRD
occurrence of the bug class, which fires the 2026-09-12 promotion trigger: this PR amends the
router's and skill's flip wording (Design §4d) as tracked work via F-012's Notes line.
Interim legality, verified in code: `check_tests` and the dead-glob rule bind at
`ACTIVE = ("in-progress", "shipped")` (`checks.py:15`); nodes present in the file at each
commit are green under CI's full-suite run. Push discipline: `reverse_ownership` judges by
HEAD-side status, so the branch is first pushed and the PR opened only with commit 6 or
later at head (unowned `docs/lenses/`, `agents/specialist.md`, `tests/test_lenses.py`
before it). Co-change is range-evaluated (`BASE...HEAD`): every active feature whose
`owns.code` this PR touches has its `owns.tests` AND `owns.docs` honestly touched in the
range — F-001 (`test_spec.py`, `spec-format.md`), F-002 (`test_checks.py`, `checks.md`),
F-008 (`test_spec_command.py`, `workflow.md`), F-009/F-022 (`test_plan_command.py`,
`workflow.md`), F-011 (`test_done_command.py`, `workflow.md`), F-012 (`test_build_command.py`,
`workflow.md`), F-013 (`test_auto.py`, `autonomy.md`), F-020 (`test_discovery.py`,
`adoption.md`); F-016's `owns.code` is empty. NO `Sync-Waived:` trailer expected. Builder
step, not forecast: `./bin/af check --all --strict` after every batch, halt on red.

1. `feat(F-023): lenses field, fail-closed check, catalog` — `af_lib/spec.py`,
   `af_lib/specgen.py`, `af_lib/checks.py`, `tests/test_lenses.py` (charter docstring + R2
   node), `tests/test_spec.py`, `tests/test_checks.py`, `tests/test_spec_command.py`,
   `docs/spec-format.md` (field row, `## Lens docs` template + catalog, menu and not-a-lens
   sentences), `docs/checks.md`. 9 files; status stays `backlog`. Commit message names the
   LOC delta.
2. `feat(F-023): seed four lens docs` — `docs/lenses/simplicity.md`, `ux-usability.md`,
   `resilience.md`, `testing.md` (one bounded subagent each, Design §1 bar, human-reviewed in
   this PR), `tests/test_lenses.py` (adds R1). 5 files; `backlog`.
3. `feat(F-023): specialist agent, reviewer lens rules, second gated exception` —
   `agents/specialist.md`, `agents/critic.md`, `agents/advocate.md`, `agents/verifier.md`,
   `agents/auto-reviewer.md`, `docs/ARCHITECTURE_PRINCIPLES.md`, `tests/test_lenses.py`
   (adds R3), `tests/test_done_command.py` (count 3 — same commit or that node is red).
   8 files; `backlog`.
4. `feat(F-023): plan altitude — lens load, self-report, specialists on the panel; --panel
   retired` — `skills/planning/SKILL.md`, `commands/plan.md`, `docs/workflow.md` (plan
   section), `tests/test_plan_command.py` (R5 node rewritten), `product/features/F-009-…md`
   (R5 `must:`/`test:` + dated `[Decision]` Notes line — `shipped_requirements` satisfied in
   the same commit). 5 files; `backlog`. The `--panel` sweep is complete after this commit.
5. `feat(F-023): build altitude — Feature lenses line, per-unit lens review, Lens-Review
   trailer, /af:auto stop; flip wording amended` — `skills/implementing/SKILL.md`,
   `commands/build.md`, `commands/auto.md`, `docs/autonomy.md`, `docs/adoption.md`,
   `tests/test_build_command.py`, `tests/test_auto.py`, `tests/test_discovery.py`. 8 files;
   `backlog`.
6. `feat(F-023): done altitude — specialist diff panel, spec-time lens question; altitude
   tripwire; in-progress` — `skills/completing/SKILL.md`, `commands/done.md`,
   `skills/spec-writing/SKILL.md`, `docs/workflow.md` (spec/build/done rows),
   `tests/test_lenses.py` (adds R4, the file now complete), `product/features/F-023-…md`
   (`backlog → in-progress` — every owns glob matches from commits 1–3; all four `test:`
   nodes exist and pass). 6 files. Push + open the PR here.
7. `chore(F-023): decision entries and cross-feature notes` — two batches ≤ 6 files each:
   (7a) `product/decisions/LOG.md` (two entries: the lens decision — project-owned docs as
   the second gated exception, one parameterised specialist, `--panel` retired in favour of
   `lenses:`, commit-stage review at all four points with the dissent weighed and declined
   (A1), the two overlap pairs named as the first retro candidates (A3), the always-on
   verifier note as the one exception to "today's flow" (C7/A2), lens docs staleness-exempt
   (C8), the trailer best-effort with its promotion trigger (C10), the catalog as a menu,
   Notes-recorded overrides as the pedantry valve, follow-up ideas named for groom intake;
   and the third-occurrence flip-wording amendment with A6's sentence — the gate exists,
   the instruction catches up) + dated `[Discovered]` Notes
   lines via `af spec evolve` on F-001, F-002, F-008, F-016, F-020; (7b) the same on F-011,
   F-012 (the flip-wording amendment named here), F-013, F-022, and `product/features/
   F-023-…md` with `blocked:` set to the checkpoint text below.
8. **ACTIVATION CHECKPOINT** (human-run; `/af:build` skips this entry by its literal
   marker): Design §5's four legs, each recorded as a dated Notes entry naming the evidence
   and where it was verified firsthand; the anti-stall clause applies per leg. `blocked:` is
   set in 7b — `"activation checkpoint pending — four legs: plan panel with specialists,
   JIT lens doc, build lens review + Lens-Review trailer, done diff panel + verifier lens
   note; runs after this PR merges in-progress; see product/plans/F-023-plan.md Commits 8"`
   — and cleared by the commit recording the last leg.
9. `/af:done F-023` — shipped flip, verifier-owned.

## Review

**Round 1** (2026-09-24) — critic: `shippable-once-fixed` (12 findings: C1–C4 major,
C5–C12 minor, 0 blockers); advocate: `qualified yes` (11 findings, PROTECT SET of fifteen
items, 0 blockers). Both reviewers reported with a literal verdict line; no blocker raised;
no contest — no critic fix is forbidden by the advocate's PROTECT SET (C2's full re-spawn
and C8's staleness exemption strengthen protected items; C10's optional grep was refused in
favour of its label, keeping the LOC and hook budgets). Convergence test: (a) both verdicts
in their accepting sets; (b) no blocker disposed rejected or deferred; (c) no blocker open.
Result: **converged**. Note for F-022's own checkpoint: this run raised no round-1 blocker,
so F-022's leg stays unproven here and falls to its scratch-repo mutation probe.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Override suppression has no finding identity — one bare `lens <slug> override:` line blankets every future finding for that slug (major) | accepted — §3 diff target (override grammar quotes the Code-time line or finding text; match rule; "a bare override line … suppresses nothing"), §4d (evolve command carries the quoted text), Tests R3 pins; replaces the slug-only format |
| C2 | Re-spawning only the rejecting specialists lets the `Lens-Review:` trailer certify approvals nobody gave for the fixed diff (major) | accepted — §4d: re-spawn ALL matched specialists after any lens-fix change; trailer values describe the final diff; cost noted in §0; Tests R4 pin; replaces the narrower re-spawn |
| C3 | Round-2 re-spawn of specialists asserted, not wired; "nothing in F-022 is edited" may leave them out after round 1 (major) | accepted (finding), fix judged — no extra edit is needed: step 3 IS the per-round spawn step ("Panel, round r (r ≥ 1): Spawn EVERY reviewer fresh") and §4a now quotes it and says "every round"; the specialist body pins that the round prefix comes from the spawn prompt (§3); §0's claim reworded (see A5) |
| C4 | No fail-closed clause for the `target: plan` specialist (major) | accepted — §3 plan target (the skill's panel rule applies; missing verdict = reject for that lens), §4a step-3 sentence, Tests R3 pin (`counts as \`reject\` for your lens`) |
| C5 | /af:done lens reject has no defined landing and no override route (minor) | accepted — §4f: two human routes verbatim (fix by hand → re-run /af:done; override/defer via the §4d lines → re-run), implementer-sized fixes as a re-plan item that gives /af:build a unit; "route to /af:build" wording replaced; Tests R4 pin |
| C6 | Harvest range can be empty and approve as theater (minor) | accepted — §3: empty diff = `reject` with `nothing to review`; §4f: harvest range is the graduation PR's `BASE...HEAD`, non-empty by precondition (c); Tests R3/R4 pins |
| C7 | "reproduces today's flow at every altitude" false for the always-on verifier note; `/af:retro` named as a reader that does not read it (minor) | accepted — Goal reworded (one always-on exception), §4g workflow honest label, LOG entry (Commits 7a); verifier sentence reworded to "the retro evidence a later coverage decision reads" (§3); same as A2/A4 |
| C8 | Staleness rule by pointer would re-mint hand-tuned lens docs (minor) | accepted — §4a step 1 and §1 spec-format: lens docs exempt from the 90-day clause (Load, UNCOMMITTED and JIT apply); Tests R4 pin; LOG entry |
| C9 | Spec/plan wording mismatches the tests will freeze: Depth after Self-report; "absent for simplicity" vs four slugs; sources 2–5 unasserted (minor) | accepted — §1 template: `Depth:` precedes `Self-report:`, which is the section's last line (a); four-slug rule stated as the catalog's `none` rule applied directory-wide, R1's wording the seeded instance, no spec change (b); sources count dropped from the template, "non-empty" asserted (c) |
| C10 | `Lens-Review:` trailer is an unenforced expectation not labeled best-effort (minor) | accepted (finding); fix judged — the label, not the grep: §4d honest label with a named promotion trigger (three observed omissions → tracked one-line check); a CI/pre-push grep now would spend LOC and reach for the hook budget before any omission is observed (ANTIPATTERNS 9); LOG entry |
| C11 | Unverified: (a) trailing-slash owns glob; (b) F-016 test sweeps `agents/*.md`; (c) `mini_repo` rebuilt (minor) | (a) rejected — verified in code: `_glob_exists` (`checks.py:84`) and `glob_hits` (`checks.py:294`) treat a trailing `/` as the directory subtree, and F-018 ships `owns.docs: ["docs/domain/"]` under the same rule; (b) rejected — verified: `test_five_input_wording_consistent` iterates a fixed four-file tuple (`test_architecture_principles.py:82`), never `agents/*.md`; Scope's deferral already names it; (c) accepted — Tests R2 imports `mini_repo`/`write` from `tests.test_checks` |
| C12 | R5 leg (a) "after F-023 ships" is circular with `blocked:` (minor) | accepted — §5, Scope and the `blocked:` string (Commits 8) say "after F-023's PR merges in-progress"; R5's `must:` amended in the plan commit with a dated Notes line |
| A1 | Weigh and decline the Plan reviewer's deferral dissent explicitly | accepted — §0 tactical-vs-strategic paragraph carries the weighing; LOG entry (Commits 7a) |
| A2 | Goal invariant broken by the always-on `untested essentials:` note | accepted — Goal, §4g honest label, LOG (with C7); the note stays always-on, never gated on `testing` |
| A3 | Two overlap pairs need stated distinct jobs today | accepted — §0 (specialist gates / verifier records / auto-reviewer whole-change gate; pairs named as first retro candidates); LOG entry |
| A4 | `/af:retro` named as a consumer that does not consume | accepted — §3 verifier wording (with C7); `/af:retro` exists (`commands/retro.md`) but reads no such note today, so the sentence names no consumer |
| A5 | "nothing in F-022 is edited" is false as written | accepted — §0 reworded: loop contract unchanged, one sentence reworded, co-owned F-009 R5 rewritten, both noted on F-022 |
| A6 | Flip-wording amendment reads as instruction-as-gate | accepted — §4d: the gate exists (`check_tests` red on an early flip), the instruction catches up; LOG entry |
| A7 | Cost label reads as if N = 0 were the default | accepted — §0 honest common case (N ≥ 1 once `testing` is recommended; the human declining is the lever); §4g workflow label; §5 leg (c) records the spawn count |
| A8 | `--panel` retirement is a genuine deletion with a named replacement — protect | accepted, no change — §4c stands |
| A9 | ≤3 bound stays a labeled best-effort tradeoff, not a check — protect | accepted, no change — Scope names the deferral and its promotion trigger |
| A10 | Seeds are build artifacts under a template + shape test + content bar — protect; the `simplicity` brief must not restate the eight lenses | accepted — §1 seed-generation brief carries the load-bearing line verbatim |
| A11 | Nothing compensates for agent behaviour; A3's overlaps are where accretion would start | accepted, no change — recorded; A3's lines are the watch-point |

outcome: converged (round 1)
