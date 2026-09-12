# Plan: F-018 — Domain-knowledge system for platform-specific conventions

Feature: `product/features/F-018-domain-knowledge-system-for-platform-specific-conventions.md`
Founding context: the feature's Why + three 2026-08-31 [Discovered] Notes (old-repo two-layer
record: hand-written corpus + JIT bootstrap; doc shape mined from the audio pack; staleness
judged from git, never a tracking file). Human decision 2026-09-12 (resolves the `blocked:`
question): seed ALL SIX platforms from the original ask; consequence accepted — R4's JIT leg
needs a seventh, unseeded platform (candidate: `cli-tool`, which this repo itself is).

## Goal

Ship git-native platform knowledge: six seeded prose docs under `docs/domain/` (each
generated at build time, human-reviewed in the PR), loaded by critic/advocate/verifier and
the planning skill only when a feature's `platforms:` frontmatter names a match, with a
bounded JIT research pass for unseeded platforms and a 90-day git-timestamp staleness flag.
Truth ownership: each `docs/domain/<slug>.md` owns one platform's review knowledge;
`tests/test_domain_knowledge.py` owns the tripwires; the agents' own files own their loading
rules; the planning skill owns JIT + staleness mechanics. No checker code changes — the
`platforms:` field already exists in the spec schema (F-043 deferral kept it; `af_lib/spec.py:299`).

## Scope

Covers R1 (six seeded docs — commit 1 amends R1's `must:` from "at least two" to the six
pinned basenames as a dated spec evolution; the floor was raised by human decision
2026-09-12, recorded verbatim in the same Notes entry — panel round 1 C7b/A3), R2 (loading
rule in the three reviewer agent files), R3 (JIT fallback + staleness rules in the planning
skill), R4 (manual activation checkpoint: one real JIT generation run, one real seeded-doc
citation).

NOT in scope, and where each lives instead:
- Checker/schema changes — none needed; `platforms:` is already optional PM metadata
  (`af_lib/spec.py`, `docs/spec-format.md`); custom-LOC delta is exactly 0.
- Per-domain executable check scripts (old repo ran 6) — stays deferred with F-041's entry in
  `docs/CAPABILITIES.md`; re-enter only if the dogfood record demands it.
- A separate NFR catalog — performance targets live as measurable statements INSIDE each
  platform doc (the feature's Why pins this as the honest home of "efficient/fast").
- Build-time loading by the implementer — R2 names only critic/advocate/verifier;
  plan-time + review-time + acceptance-time is the wiring. Extending to
  `skills/implementing` is a future feature after the checkpoint record shows these fire.
- Auto-regeneration of stale docs — staleness FLAGS only; re-research is a human decision at
  plan time, never automatic (human-reviewed content is the point).
- Old-repo content — structure mined per the Notes; content never copied (constitution rule;
  packs presumed stale).
- A `commands/done.md` co-change for verifier input assembly — deferred by design: the
  verifier self-resolves platform docs (Design 2), so no orchestrator wiring exists to break.

## Design

### 0. Gate-semantics reading (panel round 1 C3 — verified firsthand at plan time)

Ownership in `af` is coverage, not exclusivity: the gate never blocks another feature's
commit for touching an F-018-owned path. Verified in code: `af_lib/checks.py:252`
(`glob_hits` — trailing `/` matches the whole subtree, so `docs/domain/` covers every future
JIT doc) and `af_lib/gate.py:344-403` (co_change fires only off `owns.code`, which F-018
leaves empty; reverse_ownership's owner set is exactly `ACTIVE = ("in-progress", "shipped")`
— `af_lib/checks.py:15`, applied at `gate.py:386` — so F-018's `docs/domain/` glob covers
the path from the in-progress flip onward, `--strict` included; round 2 C4 asked for the
predicate quoted, not paraphrased). Consequence: future plan PRs committing new JIT docs
into `docs/domain/` pass the gate with F-018 shipped; F-018 owns the SHAPE (template, caps,
tripwires — enforced on EVERY `docs/domain/*.md` by the whole-directory shape test below,
round 2 C2, not just the six seeds), other features contribute instances. This reading rides
commit 1's Notes entry.

### 1. The docs — `docs/domain/<slug>.md`

Closed seed list, exact basenames (lowercase kebab-case; matching is exact string equality
between a `platforms:` entry and the basename minus `.md`):
`web-app.md`, `mobile-app.md`, `3d-multiplayer-game.md`, `audio-application.md`,
`batch-job.md`, `server-software.md`.

Pinned per-doc template — frontmatter, then exactly these six `##` headings, closed at six:

```
---
platform: <slug>
generated: YYYY-MM-DD
model: <exact model id that generated it>
sources: [<key sources consulted, 2-5 entries>]
---
# <Platform name> — domain knowledge

## Correctness
## Performance targets
## Security
## Testing
## Anti-patterns
## Review checklist
```

Content bar (from the feature's Notes, the old audio pack's shape): rules imperative,
thresholded, and tool-named — never platitudes; 3–7 items per section; `## Performance
targets` entries are measurable statements each with a how-to-measure; `## Anti-patterns`
entries are Symptom/Cause/Fix triads; `## Review checklist` is a short manual list. Cap:
≤10240 bytes per doc (F-017's precedent for a conditionally-loaded input; keeps a matched
panel spawn's extra input bounded at roughly 2.5K tokens). Anti-hallucination: a thin honest
section beats an invented tool name; sources named in frontmatter — and when a generation
pass ran without external research (WebSearch/WebFetch unavailable), the honest entry is
`sources: ["model knowledge only — <model id>"]`, never fabricated citations; the staleness
clock is unchanged by provenance (round 1 A5).

Design-it-twice (lens): Option A — whole prose docs, exact-slug match, loaded wholesale
(chosen). Option B — the old corpus's YAML+prose pairs with per-concern section extraction.
B saves tokens on partial loads but doubles the file count into a mirror-pair shape
(ANTIPATTERNS 6), and extraction machinery is custom LOC compensating for context size
rather than solving the product problem. A wins under KISS; its token cost is bounded by the
byte cap. Interface (deep-modules lens): the caller knows one thing — the slug; everything
else is inside the doc.

### 2. R2 — reviewer loading rules (three agent files)

Budget reconciliation (round 1 C1/A1): `docs/ARCHITECTURE_PRINCIPLES.md` pre-authorizes
platform knowledge as "contextually gated (F-018 territory)", but its budget sentence as
written ("a sixth input must displace one, never stack") contradicts conditional loading.
Commit 3 amends that sentence — the ONLY edit to that file, preamble only, no ninth lens,
within its 8192-byte cap (5025 today), and no test pins this file's preamble prose —
`test_architecture_principles.py`'s section PINS cover only the eight `##` sections, and its
five-inputs phrase guard iterates the four wiring surfaces (critic, advocate, plan command,
workflow doc), not this file (round 2 A4 precision). Pinned replacement text:

> The panel's always-on input budget is five: a sixth always-on input must displace one,
> never stack; matched platform docs (`docs/domain/`, F-018) are the gated exception —
> loaded only on a `platforms:` match and budgeted by their own 10240-byte per-doc cap.

The per-doc byte cap is the budget instrument that makes the gated exception affordable —
that is the reconciliation, not a displacement of any fixed input.

`agents/critic.md` and `agents/advocate.md` — insert, as a new paragraph directly after the
five-input paragraph (keeping the pinned phrase "five inputs" intact — `tests/
test_architecture_principles.py::test_five_input_wording_consistent` stays green):

> Platform docs: when the feature's `platforms:` field names a match, the spawn prompt adds
> `docs/domain/<platform>.md` per match to your input set. A platform doc is an input, not a
> license to read further; judge the plan against its named concerns and cite the doc by name
> when one grounds a finding.

`agents/verifier.md` — insert a bullet in the per-requirement list, directly after the
existing `Security:` bullet, same shape as its Code-quality/Security siblings. The verifier
SELF-RESOLVES its platform docs (round 1 C2/A2): it already receives the feature file, so no
orchestrator assembly step exists to silently break — the old repo's unloaded-knowledge
failure has no seam here, and `commands/done.md` needs no co-change (named deferral, Scope):

> - Platform fit: resolve each entry in the feature's `platforms:` field to
>   `docs/domain/<slug>.md` yourself and load it; check the implementation against that
>   doc's concerns, citing the doc and concern by name in that requirement's note. A
>   violation that breaks the `must:` is a mismatch; one that does not is still a named
>   note — never silently dropped. A named platform with no doc is itself a named note.

### 3. R3 — planning-skill mechanics (`skills/planning/SKILL.md`)

Insert a new subsection `### Platform docs (domain knowledge)` inside step 2, directly after
the "Architecture-time standing instructions" lens list (before step 3) — placement
documents the rules where the planner reads; the Load rule's EFFECT lands at step 1's
context load and the JIT/staleness decisions land before panel spawn, and commit 3's
insertion must not move those moments (round 2 A5). Exactly these mechanics:

- **Load rule**: when the feature's `platforms:` field is set, resolve each entry to
  `docs/domain/<entry>.md` at context-load time (step 1). More than two matched docs on one
  feature is a named tradeoff line in the plan, never a silent load (round 1 C7a).
- **Staleness rule**: for each matched doc, check just-in-time from git — pinned command
  `git log -1 --format=%cs -- docs/domain/<slug>.md` — and when the last commit is older
  than 90 days, flag it: record a `STALE (last commit YYYY-MM-DD)` line in the plan's Design
  section and offer the human a re-research pass before panel spawn. Empty output (a doc on
  disk but never committed — e.g. an aborted plan run's leftover) means the doc is NOT yet
  knowledge: flag `UNCOMMITTED`, treat as unseeded, and confirm with the human before use or
  regeneration (round 1 C6). Never a tracking file, never auto-regeneration.
- **JIT fallback rule**: when no matching doc exists, BEFORE panel spawn: first list the
  existing `docs/domain/` basenames and surface near-matches — a genuinely-new slug requires
  explicit human confirmation before any research runs, so a typo never births a duplicate
  doc (round 1 C5; check-before-creating). Then one bounded research pass — a single fresh
  subagent whose only write is the new `docs/domain/<slug>.md`, following the pinned
  template and content bar (actionable, tool-named, thresholded, 3–7 items per section,
  generation-metadata frontmatter naming date, model, key sources; WebSearch/WebFetch where
  available, sources recorded honestly per Design 1). The doc is committed alongside the
  plan and human-reviewed in the same PR. Fail path (round 1 C4): a failed, empty, or
  off-template JIT pass HALTS before panel spawn and escalates to the human — retry, proceed
  docless (a named Notes entry on the feature), or drop the `platforms:` entry; never a
  silent proceed.
- **Panel input**: matched platform docs join each reviewer's spawn-prompt input list —
  the five inputs plus `docs/domain/<slug>.md` per matched platform (round 2 re-spawns carry
  the same set).

Amendments in the same file: step 3's input sentence gains "— plus `docs/domain/
<platform>.md` for each platform the feature's `platforms:` field matches"; step 6's "same
five inputs" becomes "same inputs (including any matched platform docs)". The phrase "five
inputs" survives verbatim in both.

### 4. Co-change surfaces (living documentation, same commit as the wiring)

- `docs/ARCHITECTURE_PRINCIPLES.md` — the budget-sentence amendment pinned in Design 2
  (round 1 C1; replaces the standing contradiction rather than adding mechanism).
- `commands/plan.md` — the hard-line "exactly five inputs … nothing else" gains
  ", plus `docs/domain/<platform>.md` per matched `platforms:` entry" before "— nothing
  else" (phrase "exactly five inputs" kept verbatim; `tests/test_plan_command.py` pins it).
- `docs/workflow.md` — the `/af:plan` row's input list gains the same clause.
- `docs/spec-format.md` — the `platforms` row becomes: "PM metadata; names
  `docs/domain/<platform>.md` docs loaded at plan review and acceptance; scopes test
  expectations".

### 5. Lens self-reports (drafting-time, condensed)

- Coupling/cohesion — new dependency: critic/advocate/verifier/planning skill gain one
  conditional read-dependency on `docs/domain/` via spawn-prompt input lists (verifier:
  self-resolution); blast radius of deleting a doc is one platform's review depth, nothing
  structural. One-line jobs: each doc = one platform's review knowledge; test file =
  tripwires; agent files = own loading rules.
- Feature over layer — all six docs + the test live together under two feature-owned paths;
  the wiring edits are one-paragraph insertions into files other features own (sequenced
  last precisely so these cross-feature touches are singular).
- Isolate the volatile — content provenance (date, model, sources) is frontmatter; freshness
  derives from git; no apparatus to drift.
- Optimize for deletion — deletion drill: remove `docs/domain/`, the three loading-rule
  paragraphs, the SKILL.md subsection, the four co-change clauses, and the test file; no
  feature depends on F-018; the schema field was already there and stays.
- Tactical vs. strategic — seeding all six despite the staleness caveat is a NAMED tradeoff:
  human decision 2026-09-12, six 90-day clocks accepted for ready coverage; recorded in the
  feature's Notes by the plan commit.
- General vs. special — the loading rule is one general slug-match; no per-platform special
  case anywhere in the wiring.

## Tests

One file, `tests/test_domain_knowledge.py` — every node a labeled content TRIPWIRE
(F-016/F-017/F-019 pattern): substring/structure presence only, never prose-quality grading.
Honest label carried in the module docstring: pytest asserts files and pinned strings exist;
whether a panel actually LOADS a doc, a JIT pass actually RUNS, or a reviewer actually CITES
a concern is R4-checkpoint + verifier + human territory — existence is never activation.

- R1 `test_seeded_platform_docs_exist` — for each of the six pinned basenames: file exists
  under `docs/domain/`, nonempty, ≤10240 bytes; frontmatter carries `platform:`,
  `generated:`, `model:`, `sources:`; all six pinned `##` headings present. Genuinely
  asserts: the seeds exist with the pinned shape and provenance. Cannot assert: content
  quality or currency (human PR review owns that).
- R2 `test_reviewers_document_loading_rule` — `agents/critic.md` and `agents/advocate.md`
  each contain `docs/domain/` and the pinned fragment "adds `docs/domain/<platform>.md`";
  `agents/verifier.md` contains the pinned bullet lead "Platform fit:", the self-resolution
  fragment "yourself", and `docs/domain/`. Genuinely asserts: the rule text is present in
  all three. Cannot assert: an agent obeys it.
- R3 `test_planning_skill_documents_jit_and_staleness` — `skills/planning/SKILL.md` contains
  the subsection heading "### Platform docs (domain knowledge)", the JIT fragments
  "BEFORE panel spawn" and "never a silent proceed" (C4), the slug-confirmation fragment
  "existing `docs/domain/` basenames" (C5), the staleness fragments "older than 90 days",
  the pinned git command, "UNCOMMITTED" (C6), and "Never a tracking file". Genuinely
  asserts: the rules are documented where the planner reads. Cannot assert: a real plan run
  executes them (R4's job).
- Labeled extra guard `test_input_budget_exception_documented` (not R-mapped; the
  F-016-test's labeled-extra precedent) — `docs/ARCHITECTURE_PRINCIPLES.md` contains "gated
  exception" and still contains "never stack" and stays ≤8192 bytes; asserts the C1
  amendment landed without violating the doc's own cap. Cannot assert: reviewers reason
  from it.
- Labeled extra guard `test_all_domain_docs_carry_pinned_shape` (round 2 C2; not R-mapped) —
  globs EVERY `docs/domain/*.md` present, seeds and future JIT docs alike, and asserts the
  structural shape: ≤10240 bytes, the four frontmatter keys (`platform:`, `generated:`,
  `model:`, `sources:`), all six pinned `##` headings. This is what makes Design 0's "F-018
  owns the shape of the directory" true rather than theater: an off-template JIT doc landing
  in any future plan PR fails pytest from the moment it is committed. Genuinely asserts:
  directory-wide shape. Cannot assert: content quality (human PR review) or that the JIT
  pass ran bounded (R4 + planner).
- R4 — `manual: true`; no pytest node. Owned by the activation checkpoint below.

Existing guards that must stay green (co-change tripwires, not new tests):
`test_architecture_principles.py::test_five_input_wording_consistent` ("five inputs" kept,
no "four inputs" strays) and `test_plan_command.py` ("exactly five inputs" in
`commands/plan.md`).

## Commits

1. `plan(F-018): reviewed plan — <panel outcome>` — this plan file + the feature file:
   dated Notes entry recording (a) the 2026-09-12 all-six seeding decision — floor raised
   from "at least two" to all six by the human, (b) the `cli-tool` JIT-leg candidate,
   (c) the Design-0 gate-semantics reading; R1's `must:` amended to the six pinned basenames
   (dated spec evolution, C7b/A3); `blocked:` cleared — the plan-time question is answered.
   Status stays `backlog` (round 2 C5; pinned to precedent verified firsthand: F-019's plan
   commit `1424b4e` left `status: "backlog"`, and the dead-glob rule binds only at
   `ACTIVE = ("in-progress", "shipped")` — unmatched owns globs are legal at backlog).
   2 files.
2. `feat(F-018): seed six platform domain docs` — the six generated docs (each produced by a
   bounded research pass under the Design 1 bar, reviewed by the human in this PR) +
   `tests/test_domain_knowledge.py` (R1 test) + the feature file (status → `in-progress`;
   dead-glob rule satisfied: both owns globs now match files). 8 files.
3. `feat(F-018): wire platform-doc loading into panel, verifier, planning skill` —
   `agents/critic.md`, `agents/advocate.md`, `agents/verifier.md`,
   `skills/planning/SKILL.md`, `docs/ARCHITECTURE_PRINCIPLES.md` (C1 amendment),
   `commands/plan.md`, `docs/workflow.md`, `docs/spec-format.md` +
   `tests/test_domain_knowledge.py` (R2/R3 tests + budget-exception guard). 9 files.
4. `chore(F-018): set R4 activation checkpoint blocker` — feature file only (F-019
   precedent). ACTIVATION CHECKPOINT (R4), between the last content commit and any shipped
   flip — existence is never activation. Contract: observe real `/af:plan` runs until BOTH
   legs have firsthand evidence (plan file's committed Review/Design text, committed domain
   doc, or session transcript — never the orchestrator's paraphrase):
   - Leg A (JIT): a plan run against a feature naming ANY unseeded platform produces a new,
     committed, human-reviewed `docs/domain/<slug>.md` alongside that plan. Candidate: the
     next feature spec'd with `platforms: ["cli-tool"]` — but any real unseeded platform
     counts. Three real plan runs with no unseeded platform named = a dated Notes
     observation and a human decision on how to proceed (A4; F-019 deviation precedent) —
     never an indefinite silent stall.
   - Leg B (seeded citation): a plan run against a feature naming one of the six seeded
     platforms shows a reviewer citing that doc or one of its named concerns, with no
     re-research pass.
   One leg observed = named open observation carried in Notes until the other lands. The
   anti-stall clause is SYMMETRIC (round 2 C1 — in this cli-tool repo Leg B is the likelier
   stall, since all six seeded platforms are foreign here): three real plan runs after
   commit 4 with either leg's trigger condition never arising = a dated Notes observation +
   a human decision for that leg — retag a genuine upcoming feature with a truthfully
   applicable seeded platform and run a real plan against it, or record the leg
   unobserved-by-decision and proceed; never an indefinite silent stall.
   Additionally (A2/C2, non-blocking): the first `/af:done` of a `platforms:`-bearing
   feature is a named open observation on verifier-side loading — never a third blocking
   leg, and commit 4's blocker Notes entry itself names this pending observation in one line
   (round 2 C3: the obligation lives in git, not session memory). Outcome lands as
   `chore(F-018): record R4 activation checkpoint`
   (feature file only: dated Notes entry naming both legs' evidence + `blocked:` cleared).
   `/af:done F-018` only after that entry exists. Cross-checkpoint note: F-018's own build
   loop is simultaneously F-017's second observed loop — evidence for both is gathered
   independently, each in its own file.

## Review

### Round 1 — 2026-09-12

Critic: `verdict: shippable-once-fixed` (C1–C7: normative-text contradiction, verifier load
path unnamed, ownership semantics unverified, JIT fail-open, typo-duplicate risk, staleness
empty-git-log edge, unbounded platform count + R1 must-text drift). Advocate: `verdict:
qualified yes` (A1–A7 incl. a nine-item protect set; A6 records no scope creep and no scope
cowardice). Synthesis rule applied: accept findings, judge fixes, preserve intent — every
accepted fix states what it replaces or defers. Notable judged treatments: C2 resolved by
verifier SELF-resolution (replaces the critic's suggested `commands/done.md` co-change,
which is now a named deferral — one fewer surface than the suggestion, A7-compliant); C3
resolved at plan time by reading `gate.py`/`checks.py` firsthand rather than deferring the
check to build time. Net added surface vs round-1 draft: `docs/ARCHITECTURE_PRINCIPLES.md`
(C1 — replaces a standing contradiction, adds no mechanism). All protect-set items intact.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | ARCHITECTURE_PRINCIPLES "never stack" sentence contradicts conditional loading (major) | Accepted. Fix accepted as suggested, merged with A1: pinned amendment in Design 2, file added to Design 4 co-changes + labeled extra test guard. Replaces the standing contradiction; no new mechanism, no ninth lens, cap respected. |
| C2 | Verifier told to check a doc nothing delivers; acceptance-time firing unobserved (major) | Accepted. Fix judged: verifier SELF-resolves from the feature file it already receives (Design 2) — replaces the suggested `commands/done.md` co-change (named deferral, Scope); verifier firing recorded as a non-blocking named observation in the R4 contract (per A2), not a third leg. |
| C3 | Ownership collision on `docs/domain/` for future JIT docs unverified (major) | Accepted. Resolved at plan time, stronger than the suggested "before commit 3": firsthand code reading pinned in Design 0 (`checks.py:252`, `gate.py:344-403`) — coverage not exclusivity; JIT docs in other features' PRs pass the gate. Reading rides commit 1's Notes. |
| C4 | JIT failure path fail-open by omission (major) | Accepted, fix as suggested: pinned halt-and-escalate fail path in Design 3 ("never a silent proceed"), fragment added to the R3 tripwire. |
| C5 | Exact-slug + JIT-on-miss turns typos into duplicate docs (major) | Accepted, fix as suggested: pre-research basename listing + human confirmation of genuinely-new slugs pinned in Design 3, fragment in the R3 tripwire. |
| C6 | Staleness rule undefined for uncommitted docs (minor) | Accepted, fix as suggested: empty `git log` = `UNCOMMITTED`, treat as unseeded, human confirms (Design 3, R3 tripwire fragment). |
| C7 | (a) unbounded matched-doc count; (b) R1 must says "at least two" while tests pin six (minor) | Accepted both. (a) soft cap: >2 matched docs = named tradeoff line (Design 3). (b) merged with A3: commit 1 amends R1's `must:` to the six basenames as a dated spec evolution with the human decision recorded verbatim. |
| A1 | Name the budget reconciliation before it's mislabeled (pre-authorized gating vs never-stack) | Accepted, merged into C1's disposition; the byte cap named as the budget instrument (Design 2). The fix's guardrail honored: no fixed input displaced, panel loading kept. |
| A2 | Verifier load path unnamed; acceptance-time evidence path missing | Accepted, merged into C2's disposition: self-resolution named; non-blocking named observation added to the checkpoint — not a third leg, per the suggested weight. |
| A3 | Raised floor must be traceable as deliberate spec evolution, not drift | Accepted, merged with C7b: commit 1 Notes carries the Scope language verbatim; R1 `must:` amended datedly. |
| A4 | Leg A stalls if no `cli-tool` feature arrives | Accepted, fix as suggested: Leg A accepts ANY unseeded platform; 3 evidence-less real plan runs = dated Notes observation + human decision (Commits 4). |
| A5 | JIT provenance honesty without web access | Accepted, fix as suggested: `sources: ["model knowledge only — <model id>"]` clause in Design 1; staleness clock unchanged. |
| A6 | Positive: scope discipline, LOC 0, Option B rejected by name | Noted on the record; no change. |
| A7 | Accretion guard: any 8th surface must name what it replaces | Honored: the one added surface (ARCHITECTURE_PRINCIPLES.md) replaces a contradiction; the anticipated `commands/done.md` addition was avoided entirely (C2 treatment). |

### Round 2 — 2026-09-12

Triggered: two major findings' treatments diverged from the reviewers' suggested fixes (C2's
self-resolution; C3's plan-time code reading) — fresh instances verified the round-1
dispositions. Critic: `verdict: shippable-once-fixed` (disposition audit explicit: "honest…
nothing from the table was silently dropped"; both judged treatments endorsed as stronger in
kind; five fresh findings 2C1–2C5). Advocate: `verdict: yes` (line-by-line disposition
verification clean; net accretion exactly one justified file edit; eleven-item protect set
carried; two precision notes 2A4/2A5). All round-2 fixes applied above; both round-2
protect sets intact — notably verifier self-resolution NOT re-litigated toward the weaker
co-change (2A2's guardrail).

| # | Finding (severity) | Disposition |
|---|---|---|
| 2C1 | Leg B has the stall Leg A was cured of — likelier in this cli-tool repo (major) | Accepted, fix as suggested: anti-stall clause made symmetric in Commits 4 (three-run trigger, per-leg human decision incl. unobserved-by-decision). Replaces the asymmetric A4 clause. |
| 2C2 | Shape tripwire covers only six seeds; future JIT docs unchecked — Design 0's ownership claim part-theater (major) | Accepted, fix as suggested: new labeled extra guard `test_all_domain_docs_carry_pinned_shape` globs every `docs/domain/*.md` for byte cap + frontmatter + headings; seeds keep their pinned-basename node. Design 0 claim now enforced, not asserted. |
| 2C3 | Verifier-firing observation "recorded when seen" has no standing record until seen (minor) | Accepted, fix as suggested: commit 4's blocker Notes entry names the pending observation in one line — durable in git. |
| 2C4 | Design 0 paraphrases the status predicate its whole reading depends on (minor) | Accepted, fix as suggested: predicate quoted — `ACTIVE = ("in-progress", "shipped")`, `checks.py:15` / `gate.py:386` — in Design 0 and carried into commit 1's Notes. |
| 2C5 | Commit 1's resulting feature status unpinned; dead-glob legality ambiguous (minor) | Accepted, fix as suggested: pinned `backlog`, with the F-019 plan-commit precedent (`1424b4e`) verified firsthand and the ACTIVE-only dead-glob rationale stated in Commits 1. |
| 2A1 | Disposition table verified honest line by line | Noted on the record; no change. |
| 2A2 | Judged treatments stronger than suggested fixes; must not be re-litigated weaker | Honored: self-resolution and the Design-0 reading stand; 2C3/2C4 refine them without reinstating the co-change or deferring the check. |
| 2A3 | No accretion: net one justified file edit, LOC 0, batch sizes legal | Noted on the record; commit 3 stays 9 files (the new test node rides the same test file). |
| 2A4 | Design 2's pin-verification claim internally imprecise (minor) | Accepted, fix as suggested (wording): claim now states which guard touches which file — section PINS vs the four-surface phrase guard; replaces the over-broad sentence. |
| 2A5 | Design 3 placement note could let the load moment drift to post-step-1 (minor) | Accepted (flag, no mechanism per the finding's own weight): insertion sentence now states the Load rule's effect lands at step 1 and commit 3 must not move it. |
| 2A6 | No scope cowardice; C5 confirmation is a human decision point, not fuzzy matching | Noted on the record; exact-slug semantics unchanged. |
| 2A7 | R4 evidence bar stayed honest; checkpoint did not grow a third leg | Noted on the record; 2C1/2C3 tightened the same contract without adding a leg. |

Panel closed at two rounds (max). Standing verdicts: critic `shippable-once-fixed` with all
named fixes applied above (planner self-attested, per the contract — residual trust:
verifier cross-check + human merge review); advocate `yes`. No reject/no stands; the feature
does not re-enter `blocked:` for panel reasons — commit 1 clears the plan-time blocker.
