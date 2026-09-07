# Plan: F-017 — Code-time principles for build and verification

See `product/features/F-017-code-time-principles-for-build-and-verification.md`
for the founding context: the implementer subagent writing code and the
verifier checking it have no lens on code quality itself. The feature file's
`## Notes / decisions` carries the complete distillation (ten concepts, the
five self-report habits, the test-quality litmus, the naming-completeness
rules, and the fail-fast/define-errors reconciliation order) as the content
source — this plan cites and structures it, never re-derives it.

## Goal

Ship `docs/CODE_QUALITY.md` (ten concepts, each heading paired with the
concrete rules from F-017's Notes, the fail-fast/define-errors tension
reconciled explicitly) and wire it at two altitudes: write-time (ten
standing-instruction lens lines INSIDE the implementing skill's pinned spawn
template, so every implementer and fix subagent carries them) and review-time
(`agents/verifier.md` names the doc as a per-requirement review input). F-017
owns the new doc and its test. The wiring is a coordinated cross-feature edit
to F-011's surface (`agents/verifier.md`) and F-012's surface
(`skills/implementing/SKILL.md`), each with the dated-Notes-entry-plus-honest-
co-change mechanic F-016 applied to F-009 — and, deliberately, NO reword of
any shipped requirement: F-012's R1 ("ONLY … five … nothing else") stays true
by design (see Design-it-twice below).

## Scope

Covers F-017's R1–R4.

**Not in scope, and where it lives instead:**
- Performance/efficiency principles — F-018 (measurable per-platform targets).
- Security principles and the scheduled scan — F-019.
- Architecture-time principles — F-016, shipped.
- Any change to the implementer's five context INPUTS or to F-012's R1
  must-text — rejected Sketch A below; the lenses are instructions riding the
  template, not a sixth input.
- Any change to `skills/completing/` or the verifier's one-writer contract —
  the verifier reads the doc itself under its existing license; the spawn
  prompt is untouched.
- A new always-on session surface — the doc loads on demand (per-spawn lens
  lines point to it), NOT as a fixed panel-style input; no activation-
  checkpoint-of-a-session-surface applies (R4's checkpoint is the build/done
  pair instead).

## Design

### Design it twice (wiring mechanism — the load-bearing choice)

**Sketch A — sixth context input.** The pinned template's context list gains
`docs/CODE_QUALITY.md`. Interface: every implementer and fix spawn must
ingest a ~10KB doc up front, every time; F-012's shipped R1 must-text
("ONLY … five … nothing else") is falsified and needs the F-009-style reword
ceremony; `test_build_command.py`'s EXACTLY-five assertion rewrites.

**Sketch B — lens lines inside the template's Rules (chosen).** The template
gains a compact block: ten one-line lenses, each naming
`docs/CODE_QUALITY.md` for depth. The doc is read on demand under the
template's existing license ("follow direct references out of your owned
files when the work requires it — read reality, don't stuff context").
Interface: the implementer must know ten lines, not a doc; token cost is
~12 lines per spawn instead of ~10KB; F-012's R1 stays TRUE — the lenses are
instructions, not context inputs, and the up-front input set remains exactly
five. Fix subagents inherit the lenses for free (same template).

B wins on every lens that separates them: narrower interface, token
economics (VISION foundation 3 — this cost is paid on EVERY spawn, unlike
F-016's once-per-panel input), and no shipped-requirement rewrite. What B
gives up: the implementer is not FORCED to read the doc — accepted, the
standing lines carry the rules' one-line forms themselves, and R4's
checkpoint proves application in a real run.

### `docs/CODE_QUALITY.md` (new; F-017 owns)

Frontmatter in ANTIPATTERNS.md house style (`title`, `purpose`, `status:
normative`, `audience: [implementer subagents, fix subagents, verifiers,
humans]`). Attribution line: "an external AI-code-shipping course" for eight
concepts, Ousterhout's *A Philosophy of Software Design* for
pull-complexity-downward and define-errors-out-of-existence; paraphrased,
never quoted. Preamble carries: the closed-list-at-ten statement (an
eleventh concept = deliberate F-017 spec evolution, never a review side
effect); a 10240-byte cap (asserted in R1's test — ten concepts vs F-016's
eight at 8192); and the loading rationale (on-demand via the template's lens
lines, NOT always-on — per-spawn token economics; the contrast with
ARCHITECTURE_PRINCIPLES' always-on panel role stated in one sentence so a
future "make it a sixth input" fix meets the recorded reasoning).

Ten `##` headings, pinned exact text so pytest asserts by substring:
`## Explicit dependencies`, `## Functional core, imperative shell`,
`## One source of truth`, `## Duplication over wrong abstraction`,
`## Illegal states unrepresentable`, `## Fail fast and loud`,
`## Naming as compression`, `## Module size vs. context window`,
`## Pull complexity downward`, `## Define errors out of existence`.

Each section: one paragraph of why, then the concrete rules from the Notes.
The five paired self-report habits ride their sections (explicit-deps,
functional-core, illegal-states, duplication, module-size). The test-quality
litmus ("could this test pass with a broken implementation — if yes, too
weak") lands under Functional core's testing guidance. The
naming-completeness rules (comment-name rule, no-omission rule) land under
Naming as compression. **Tension reconciliation (R1's explicit demand)**:
`## Define errors out of existence` opens with the pinned order — "design
the error out of existence first; fail fast and loudly for whatever
remains" — and `## Fail fast and loud` cross-references it in its first
paragraph ("after define-errors-out-of-existence has had its pass"); R1's
test pins a reconciliation substring in BOTH sections, so the doc can never
present them as two independent rules.

### `skills/implementing/SKILL.md` (F-012 owns.code — coordinated edit)

Inside the pinned spawn-prompt template (between its code fences), after the
existing `Rules:` sentences and before the ambiguity-STOP sentence, insert
the lens block — pinned heading line
`Code-quality lenses — apply while coding; each names docs/CODE_QUALITY.md for depth:`
followed by exactly ten lines, one per concept, each line carrying its
pinned keyword and the doc path, with the self-report habit appended on the
five paired concepts. Pinned keywords (R3's test needles, fixed here so
build time improvises nothing): `Explicit dependencies`, `Functional core`,
`one source of truth`, `wrong abstraction`, `Illegal states`, `Fail fast`,
`Naming`, `Module size`, `complexity downward`, `errors out of existence`.
The five-inputs sentences ("the five context inputs and nothing else", the
R1-boundary paragraph) are NOT touched — grep-verified at plan time that the
lens block contradicts none of them. The fix-subagent paragraph is untouched
(it already inherits the template verbatim).

### `agents/verifier.md` (F-011 owns.code — coordinated edit)

In the `Per requirement:` list, after the `manual: true` bullet and before
the "Then: docs truthfulness" paragraph, insert one bullet (pinned):
"- Code quality: check the implementation against docs/CODE_QUALITY.md's
concepts; cite any violated concept by name in that requirement's note. A
violation that breaks the `must:` is a mismatch; one that does not is still
a named note — never silently dropped." Nothing else in the file changes;
the one-writer contract and example block are untouched (grep-verified: no
existing `test_done_command.py` assertion pins the bullet list's exact
shape).

### Companion test edits (the tripwired surfaces)

- `tests/test_build_command.py` — the template-block regex still matches
  (the block only gained interior lines); the EXACTLY-five-inputs assertion
  stays as-is and passing. Add to the template test: the lens-block heading
  and the ten pinned keywords are present inside the template block (content
  tripwire for R3's activation path — the lines must be in what actually
  gets sent, not elsewhere in the file). Honest F-012 owns.tests co-change.
- `tests/test_done_command.py` — add one assertion to the existing verifier
  content test: `agents/verifier.md` contains `docs/CODE_QUALITY.md` and the
  bullet's pinned phrase "cite any violated concept by name". Honest F-011
  owns.tests co-change, labeled a content tripwire.
- `docs/workflow.md` — `/af:build` row gains "the implementer template
  carries ten code-quality lenses (docs/CODE_QUALITY.md)"; `/af:done` row
  gains "the verifier reviews against docs/CODE_QUALITY.md concepts". Honest
  owns.docs co-change for BOTH F-011 and F-012 (shared docs surface).
- `tests/test_code_quality_doc.py` (new; F-017 owns) — three nodes matching
  R1/R2/R3's `test:` commands exactly.

### Self-report (architecture lenses, applied while drafting)

- One idea touches 8 files in commit 1 — two wiring altitudes plus their
  tripwired test pins and the shared workflow doc; each file's touch is
  demanded by a test or a co-change rule, none is drive-by.
- New dependencies gained: implementer spawns now reference
  docs/CODE_QUALITY.md by name (read-on-demand); verifier likewise. No code
  dependency (owns.code is empty).
- What each surface hides: the doc hides the full rules behind ten one-line
  lenses; the template hides spawn mechanics from the session; verifier.md
  hides review method from /af:done's router.
- Deletion drill: `rm docs/CODE_QUALITY.md tests/test_code_quality_doc.py`,
  delete the lens block from the template, delete the verifier bullet, drop
  the two workflow.md clauses, revert the two companion test asserts. Notes
  entries stay as history. No other feature's behavior changes.

## Tests

- **R1** — `test_doc_covers_ten_concepts`: exists, nonempty, ≤10240 bytes,
  all ten pinned headings present, and the enumerated pins below — exactly
  as listed, one or two per section, scoped under the matching heading
  (rC6/rA5: the list IS the spec; build time adds no pins and drops none)
  (from the Notes: "no globals" and
  "clock as an argument" under Explicit dependencies; "roughly fifteen
  lines" and "could this test pass with a broken implementation" under
  Functional core; "third real occurrence" and "two flags" under
  Duplication; "tagged unions" under Illegal states; "plausible wrong
  answer" and "refuses to start" under Fail fast; "without 'and'" and
  "getUser" under Naming; "load and reason about in full" under Module size;
  "genuinely different abstraction" under Pull complexity; "make the error
  case impossible" under Define errors) AND the reconciliation pins: "design
  the error out of existence first" under Define errors and a
  cross-reference substring under Fail fast. Substring presence only —
  structural, never prose grading; fidelity beyond pins is verifier + human.
- **R2** — `test_verifier_names_doc`: `agents/verifier.md` contains
  `docs/CODE_QUALITY.md` and the pinned bullet phrase, positioned inside the
  `Per requirement:` region (index-ordered against the section markers).
  Honest label: pytest asserts the text exists where pinned; that a real
  verifier applies it is R4 + human territory.
- **R3** — `test_implementing_skill_carries_instructions`: the pinned
  template block (extracted with the same regex test_build_command.py uses)
  contains the lens-block heading and all ten pinned keywords, each lens
  line naming `docs/CODE_QUALITY.md`; exactly ten lens lines, counted by
  the pinned rule (rC5): lines inside the block matching a `- ` prefix AND
  containing `docs/CODE_QUALITY.md` — the heading line has no `- ` prefix,
  so it never inflates the count; the five self-report habits present on
  their paired lines. Honest label: pytest cannot assert an implementer
  applies them — that is R4.
- **R4** — manual (ACTIVATION CHECKPOINT below). Pass = during the NEXT real
  feature loop in this repo, the implementer's summary visibly applies a
  lens (a self-report naming a concept) OR the verifier's `## Acceptance
  review` cites a CODE_QUALITY.md concept by name — evidence verified
  firsthand (session transcript or committed review text), never the
  orchestrator's paraphrase (F-016 rC1 precedent).

**Build preflight (F-016 C7 precedent)**: before editing, re-grep every
pinned string above — the template regex, the five-inputs sentences, the
verifier section markers, the ten keywords, PLUS (rC7) `docs/workflow.md`'s
`/af:build` and `/af:done` row structure and the existence of the
`tests/test_done_command.py` verifier-content test this plan amends; any
mismatch is a logged plan deviation in F-017's Notes, never a silent
adaptation. **R1-scope interpretation, pinned against quoted text (rC2)**:
F-012's R1 must-text reads "assembles per-task context from ONLY the
feature file, its plan, its owns files, VISION.md, and ANTIPATTERNS.md —
nothing else", and the skill's own R1-boundary paragraph reads "R1 governs
UP-FRONT context assembly — the spawn prompt names five inputs and nothing
else; following direct references out of owned files during the work is
reading reality, not context assembly" (both verified verbatim at plan
time). The lens lines add an instruction, not an up-front input, so R1
stays true; F-012's dated Notes entry (commit 2) carries this
interpretation sentence explicitly — "on-demand reads under a template
instruction are not context inputs" — so a future re-verifier meets the
recorded reading, not an assertion. Had the must-text not scoped to
up-front assembly, the F-009-style reword ceremony would be required
instead. **Cap-collision path (rC8/rA4)**: if the drafted doc exceeds
10240 bytes, first compress the why-paragraphs; if still over, RAISE the
cap as a logged deviation with a Notes rationale. Dropping a Notes-sourced
rule is excluded entirely — R1's must demands the Notes rules, so a cut
list is scope cowardice, not a fix. Green-wall sequencing
is designed-in, not discovered: the status flip in commit 1 activates R1+R2+
R3's test commands at once (`check_tests` runs every non-manual requirement
test of an in-progress feature — the F-016 re-plan lesson), so commit 1 is
atomic by construction.

## Commits

**Same-diff mechanic, pinned (rC1)**: "same diff" is the PR's BASE...HEAD
range — the gate's co_change and shipped_requirements evaluate ranges, never
single commits (verified against gate.py during the F-016 re-plan and
recorded there), and the two commits below ride ONE PR the human merges
atomically, so F-011's and F-012's Notes entries in commit 2 sit in the same
diff as the surface edits in commit 1; an unmerged branch dying between
commits leaves nothing on main, not undocumented drift. Moving the Notes
entries into commit 1 was considered and rejected: it makes commit 1 ten
files with zero preflight headroom — the critic's own noted cost. The
no-waiver claim is re-verified, not assumed: F-011's and F-012's
requirements and owns are untouched, so `shipped_requirements` never
triggers, and their owns.tests/owns.docs are honestly co-touched in
commit 1.

1. `feat(F-017): add code-quality doc, wire implementer lenses + verifier
   input` — `docs/CODE_QUALITY.md`, `tests/test_code_quality_doc.py` (all
   three nodes), `skills/implementing/SKILL.md`, `agents/verifier.md`,
   `tests/test_build_command.py`, `tests/test_done_command.py`,
   `docs/workflow.md`, and F-017's own file (`backlog → in-progress` riding
   its first content commit; dead-glob satisfied — both owned files land
   here). 8 files, headroom of 2 under the ceiling for preflight
   discoveries; an extra surface beyond that headroom → `blocked:` + logged
   deviation, never a silent overrun (F-016 rC3 precedent). NO waiver
   trailers expected: F-011's and F-012's tests+docs are all honestly
   touched in this same commit, and F-017's owns.code is empty so no F-017
   waiver can ever be demanded.
2. `chore(F-017): notes on F-011/F-012, log code-quality wiring; set R4
   checkpoint blocker` — F-011's file (dated Notes entry: verifier gained
   the code-quality review input, coordinated F-017 edit, tests updated same
   diff), F-012's file (dated Notes entry: pinned template gained the ten
   lens lines; R1's five-input contract unchanged and still true, with the
   rC2 interpretation sentence verbatim — "on-demand reads under a template
   instruction are not context inputs; R1 governs up-front context assembly
   only"), LOG.md
   (one line: code-quality principles wired at both altitudes by F-017;
   template-lenses-not-sixth-input decision recorded), F-017's own file
   (`blocked:` set naming the checkpoint below). 4 files.
3. ACTIVATION CHECKPOINT (human-observed, in THIS repo — no scratch needed,
   unlike F-016: R4 wants a real build/done pair and the queue provides
   them): observe the next real `/af:build` + `/af:done` loops, bounded at
   TWO (rC4 — the evidence channels are mostly violation-triggered, so one
   clean loop is not proof of inert wiring; F-019 then F-018 per the queue).
   Pass per R4's criterion on either loop. The checkpoint Notes entry MUST
   record which altitude(s) produced evidence (rC3): implementer
   self-report, verifier citation, or both; an altitude with no evidence
   yet is logged as a named open observation carried until a later loop
   shows it — never silently closed by the other altitude's pass. TWO clean
   loops with zero evidence from either altitude = the recorded outcome is
   FAIL (an instructed lens that never surfaces in two real loops is not
   firing) → re-plan the wiring; the criterion itself is never softened
   (advocate A6 preserved: FAIL still answers with re-planning — rC4 only
   defines FAIL fairly so a clean run is not punished as one). Outcome
   lands as `chore(F-017): record R4 activation checkpoint` — F-017's file
   only: dated Notes entry (naming the feature(s) observed, the evidence
   verbatim, where it was verified firsthand, and the per-altitude record)
   + `blocked:` cleared. `/af:done F-017` only after that entry exists.

## Review

**Round 1 (2026-09-07).** Critic and advocate spawned fresh, in parallel,
each with exactly the five pinned inputs. Critic verdict:
`shippable-once-fixed` (C1–C8, three major, none blocker). Advocate verdict:
`qualified yes` (A1–A10 plus an explicit protect set: Sketch B itself —
lenses in the template, doc read-on-demand, never a sixth input, F-012's R1
untouched; all ten lenses with their five paired self-reports, no token
trimming; closed-at-ten + exactly-ten assertion; the reconciliation order in
BOTH sections; the verifier bullet's mismatch-vs-named-note distinction
including "never silently dropped"; R4 as a real-loop checkpoint with
firsthand evidence and FAIL→re-plan; empty owns.code — no checker, gate, or
hook may arrive as a review fix; Notes-as-source discipline). No blocker and
no contested finding — C1's move-the-Notes fix was declined on grounds the
critic's own text supplies, C4 was reconciled WITH the protect set rather
than against it — so no round 2. Synthesis under "accept findings, judge
fixes, preserve intent — every accepted fix states what it replaces or
defers."

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | major — F-011/F-012 Notes entries in commit 2 break the Why's "same diff"; session death strands undocumented edits; no-waiver claim possibly false | Accepted diagnosis, judged fix (critic's move rejected using the critic's own cost note — it would leave commit 1 at ten files, zero headroom): "same diff" pinned as the PR's BASE...HEAD range (gate is range-scoped — verified at the F-016 re-plan), both commits ride one atomically-merged PR, and a dead branch leaves nothing on main; no-waiver claim re-verified — F-011/F-012 requirements and owns untouched, so shipped_requirements never triggers |
| C2 | major — "F-012's R1 stays TRUE" leaned on the wrong license quote; the truth claim was never pinned against R1's scope | Accepted, fix applied: R1's must-text and the skill's R1-boundary paragraph now quoted verbatim in the Build preflight (both verified at plan time — R1 scopes to UP-FRONT context assembly); the interpretation sentence rides F-012's dated Notes entry verbatim; the reword-ceremony fallback stated had the scope not held |
| C3 | major — R4's OR lets one wiring altitude ship inert (existence ≠ activation) | Accepted, fix applied as suggested: the checkpoint Notes entry records which altitude(s) produced evidence; an evidence-less altitude is a named open observation carried to a later loop, never closed by the other's pass; the spec's OR remains the pass gate |
| C4 | minor — a clean run yields a false FAIL, mandating re-planning of working wiring | Accepted, judged fix reconciling A6 (FAIL→re-plan preserved, never softened): checkpoint bounded at the next TWO real loops; two loops with zero evidence from either altitude = honest FAIL → re-plan; the critic's alternative (an unconditional checked-and-clean channel in the verifier bullet) declined — it grows every acceptance review to protect against a case the two-loop bound already handles |
| C5 | minor — "exactly ten lens lines" counting rule unpinned; the heading also contains the doc path | Accepted, fix applied: counting rule pinned — `- `-prefixed lines inside the block containing the path; the heading has no `- ` prefix |
| C6 | minor — "two pins per section" contradicts the enumerated list (= A5) | Accepted, fix applied: the enumerated list IS the spec, one or two per section exactly as listed; the generalization dropped |
| C7 | minor — preflight omits workflow.md row structure and the amended done-test's existence | Accepted, fix applied: both added to the preflight list |
| C8 | minor — 10240-byte cap vs. content volume is untested arithmetic; silent trimming is the failure mode (= A4) | Accepted, fix applied: cap-collision path pinned — compress why-prose first, then RAISE the cap as a logged deviation with Notes rationale; dropping a Notes-sourced rule excluded entirely (R1's must demands the rules) |
| A1 | endorsement — Sketch B correctly reasoned; a sixth-input review fix must be rejected on recorded reasoning | Preserved; protect-set item 1; the doc preamble carries the reasoning |
| A2 | endorsement — closed-at-ten + exactly-ten assertion is the anti-accretion immune system | Preserved untouched |
| A3 | guard — no trimming lenses for token thrift | Accepted as binding; nothing trimmed |
| A4 | risk — cap binding invites silent rule-dropping | Accepted, same fix as C8 |
| A5 | honesty gap — pin-count generalization vs. enumeration | Accepted, same fix as C6 |
| A6 | endorsement — R4's real-loop checkpoint with FAIL→re-plan must survive | Preserved; C4's fix defines FAIL fairly without softening the answer |
| A7 | guard — verifier bullet: reject both hard-mismatch escalation and dropping "never silently dropped" | Accepted as binding; bullet ships as pinned |
| A8 | endorsement — empty owns.code is the feature, not a gap; no checker/gate may arrive by review fix | Preserved; protect-set item |
| A9 | verification — budgets, atomic commit 1, preflight, co-change mechanics all check out | No change needed |
| A10 | verification — scope exclusions all have named homes | No change needed |
