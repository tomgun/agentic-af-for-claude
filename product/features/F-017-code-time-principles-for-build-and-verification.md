---
id: "F-017"
title: "Code-time principles for build and verification"
status: "in-progress"
parent: null
blocked: null
owns:
  code: []
  tests: ["tests/test_code_quality_doc.py"]
  docs: ["docs/CODE_QUALITY.md"]
requirements:
  - id: "R1"
    must: "docs/CODE_QUALITY.md exists, is nonempty, and covers all ten concepts -- explicit dependencies, functional-core/imperative-shell, one-source-of-truth-per-fact, duplication-over-wrong-abstraction, illegal-states-unrepresentable, fail-fast-and-loud, naming-as-compression, module-size-vs-context-window, pull-complexity-downward, and define-errors-out-of-existence -- each heading paired with the concrete rules recorded in this file's Notes, verified by pinned rule substrings per section, and the fail-fast/define-errors-out tension reconciled explicitly (design the error away first, fail fast loudly for what remains) rather than presented as two independent rules"
    test: "python3 -m pytest tests/test_code_quality_doc.py::test_doc_covers_ten_concepts -q"
  - id: "R2"
    must: "agents/verifier.md names docs/CODE_QUALITY.md as part of its per-requirement review inputs"
    test: "python3 -m pytest tests/test_code_quality_doc.py::test_verifier_names_doc -q"
  - id: "R3"
    must: "skills/implementing/SKILL.md carries ten short standing-instruction lines, one per concept, each naming docs/CODE_QUALITY.md for depth and carrying the concept's self-report habit where the source pairs one"
    test: "python3 -m pytest tests/test_code_quality_doc.py::test_implementing_skill_carries_instructions -q"
  - id: "R4"
    must: "a real /af:build plus /af:done pair shows the implementer visibly applying a principle or the verifier's Acceptance review citing a CODE_QUALITY.md concept by name"
    manual: true
---
## Why

The implementer subagent writing code and the verifier checking it afterward have no lens on code quality itself: implicit dependencies on globals/env/singletons, business logic tangled with I/O, one fact restated in three places, abstractions forced onto fewer than three call sites, representable-but-illegal states, swallowed errors and silent defaults, names that no longer say what a thing does, and modules too large for a fresh subagent to hold in full. Content is distilled in our own words from the same external AI-code-shipping course as F-016 (eight of its thirteen principles are code-time) plus two more Ousterhout concepts; never quoted; this file's Notes are the git-tracked carrier the build session writes docs/CODE_QUALITY.md from. Wired twice, like F-016: write-time (implementing-skill standing instructions) and review-time (a verifier input). In the user's a-f expectations this covers the code-time half of a) maintainable and d) easy to understand, and is the honest home of f) errorless: fail-fast-and-loud, illegal-states-unrepresentable, define-errors-out-of-existence, and exhaustive functional-core edge testing reduce error rates, while the existing per-requirement test wall and verifier own correctness -- errorless is not a checkable predicate beyond that, and this feature says so instead of waving. b) efficient/fast is deliberately not here: performance is domain-relative and lands as measurable per-platform targets in F-018 plus real per-feature perf test requirements where they exist. Cross-feature consequences: agents/verifier.md is F-011 territory and skills/implementing/ is F-012 territory -- each needs the same dated-Notes-entry-plus-co-change mechanic F-016 applies to F-009, in the same diff.

## Notes / decisions

- 2026-08-31 seeded at /af:spec
- 2026-08-31 [Discovered] Distilled 2026-08-31 in one pass by a Fable session holding the full course text: eight code-time concepts from the external AI-code-shipping course plus two from Ousterhout (pull-complexity-downward; define-errors-out-of-existence). The latter sits in real tension with fail-fast-and-loud and docs/CODE_QUALITY.md must reconcile it explicitly, never present both-and: design the error out of existence first, fail fast and loudly for whatever remains. These Notes are the durable git carrier the build session writes the doc from.
- 2026-08-31 [Discovered] Per-concept rules, 1 of 2: explicit-dependencies -- a function says what it depends on: pass config, clock, and database in as arguments; no globals, env reads, or singletons below the startup layer; read config once at startup, validate, fail hard, pass the result down; take the clock as an argument wherever time affects a decision; no work at import time; kill order dependencies with types, not comments -- init() returns what process() needs so it cannot be called wrong. functional-core/imperative-shell -- decision logic lives in pure functions taking inputs as arguments with no I/O; the shell only gathers inputs, calls the decision, and carries out the result, roughly fifteen lines; name the decision as a noun-shaped function (canAccessLesson, calculateRefund); the first if appearing in the shell is where erosion starts; test the core exhaustively and the shell only lightly. one-source-of-truth -- duplicate knowledge, not duplicate lines, is the problem: ask, if this fact changed tomorrow, how many places would I edit; derive rather than restate (generate types from the schema, derive client validation from the server's definition); search for an existing definition before adding any rule, price, limit, or status value; never merge two values only coincidentally equal today. duplication-over-wrong-abstraction -- wait for the third real occurrence before extracting; distinguish essential similarity (same concept, changes together) from incidental (looks alike today, will diverge); the first boolean flag added to fit a new caller is the abstraction failing, two flags means inline it back into the callers and re-extract only what truly belongs. illegal-states-unrepresentable -- model, do not validate: tagged unions instead of flag-plus-optional-value pairs, literal unions instead of bare strings; a bad state that cannot be constructed needs no check.
- 2026-08-31 [Discovered] Per-concept rules, 2 of 2: fail-fast-and-loud -- the worst outcome is not a crash but a plausible wrong answer produced later, far from the cause; never swallow an exception; ban truthy-default fallbacks (?? or crash on missing config -- a deploy that refuses to start is a good day); never use optional chaining to hide a value that should exist; every error names the operation, the record, and what was expected. naming-as-compression -- a name you cannot write without 'and' marks where to split; ban filler words (handle, process, manage, data, info, item, utils); name by intent, not implementation (getUser survives dropping the cache, getCachedUser lies or forces a rename); booleans read as positive assertions, never negatives; use the existing term for a concept, never a synonym; a name that will not come is a design problem announcing itself early. module-size-vs-context-window -- a module small enough to load and reason about in full is the first non-arbitrary size target the field has had; narrow honest interfaces let an agent work inside a module without loading its dependents. pull-complexity-downward -- push complexity into the implementation rather than leaking it to callers; each new layer must add a genuinely different abstraction, not pass arguments through. define-errors-out-of-existence -- before writing error-handling code, ask whether the API or type design can make the error case impossible; apply fail-fast only to what remains.
- 2026-08-31 [Discovered] Self-report habits for the R3 lines in skills/implementing/SKILL.md: report any implicit dependency added (explicit-dependencies); flag any conditional logic added to the shell (functional-core); before adding a null check, say why the model could not prevent the state (illegal-states); when a shared abstraction would have fewer than three real call sites, report that instead of silently adding a flag (duplication-over-wrong-abstraction); when work was done from fragments of a file rather than the whole, say so instead of presenting the change as verified (module-size).
- 2026-08-31 [Discovered] Backported from the old repo's review checklist (era-bound evidence -- older models, blind testing -- structure kept, wording regenerated): the test-quality litmus belongs in docs/CODE_QUALITY.md alongside functional-core testing guidance -- could this test pass with a broken implementation; if yes, the test is too weak.
- 2026-08-31 [Discovered] Naming completeness (fidelity check against the course text before commit): a name needing a comment to explain it has lost the plot -- rename to what the comment says (displayName, not name plus a clarifying comment); a name must not omit part of what the function actually does.
- 2026-09-07 [Discovered] Build deviation record (rC5 reconciliation): the plan's lens-line counting rule collides literally with test_build_command.py's pre-existing startswith('- ') five-inputs filter, which the plan mandates stays as-is; resolved by indenting the ten lens lines two spaces, with R3's test counting stripped '- '-prefixed lines that name the doc path. Both assertions true; no pinned content changed.

- 2026-09-13 [Discovered] R4 ACTIVATION CHECKPOINT recorded -- outcome PASS on the implementer altitude; verifier altitude carried as a named open observation. Loops observed: the two the blocker named, /af:build F-019 (2026-09-08, PR #29) and /af:build F-018 (2026-09-12, PR #30). Evidence verified firsthand in the Claude Code session transcripts (JSONL; the implementer subagent's own final report as returned to the orchestrator), never the orchestrator's paraphrase. Loop 1, F-019 work unit 2 retry (session a074dc17, transcript line 119, 2026-09-08T05:51Z, implementer a5d94bbc2f8c920d6): "one source of truth kept (the tests pin shipped text, the Notes entries record the reasoning, the LOG line derives from both)" -- one-source-of-truth-per-fact named and applied to a text-only unit; F-019 unit 1 mentioned CODE_QUALITY only as a test-file path (does not count). Loop 2, F-018 work unit 2 (session 95626fd8, transcript line 60, 2026-09-12T20:09Z, implementer a674dca1d9933af91), under its heading "Reported deviations / lens notes": "asserts the glob is nonempty (assert docs, \"docs/domain/ holds no platform docs\"). Without it the directory-wide guard would pass vacuously on an empty/deleted directory -- added under the fail-fast-and-loud lens" and "One source of truth: the shape predicate (cap, frontmatter keys, headings) is a single shared helper assert_pinned_shape used by both nodes, so R1's node and the directory guard can never drift apart" -- both decisions exist in committed code (tests/test_domain_knowledge.py:89 and :51, commit 520775f). F-018 work unit 3 (same session, line 91) carried the explicit-dependencies self-report habit as a negative report ("No implicit dependencies, no new abstractions"). Per-altitude record: implementer self-report = EVIDENCE in both loops (strongest in F-018 unit 2: two concepts named by name, each tied to a concrete code decision); verifier citation = NO EVIDENCE, not because a verifier stayed silent but because neither loop has reached /af:done (F-018 and F-019 are parked on their own activation checkpoints; both Acceptance review sections still pending). Open observation, non-blocking: when the first real verifier runs on a CODE_QUALITY-bearing feature (/af:done F-019, F-018, or F-020), record in this file's Notes whether its Acceptance review cites a CODE_QUALITY.md concept by name; F-017's own /af:done verifier is not admissible for this (it reviews the doc itself). blocked: cleared.

## Acceptance review

- verdict: mismatch
- reviewed-sha: ed2d957b5b89dfcfed97d54294ccce14a17cc760
- date: 2026-09-13
- R1: test_doc_covers_ten_concepts genuinely asserts the must — mutation
  probes in a scratch copy went red on a demoted heading, a deleted
  section-scoped pin ("clock as an argument" removed from Explicit
  dependencies), the Fail-fast reconciliation cross-reference removed, and
  the doc padded past 10240 bytes; pins are scoped per section, so a pin
  drifting to the wrong section also fails. Doc is 6575 bytes, all ten
  headings present, every Notes rule (both 2026-08-31 batches, the five
  self-report habits, the test-quality litmus, the naming-completeness rule)
  is present in its section; the fail-fast/define-errors tension is
  reconciled in BOTH sections with an explicit order, not two independent
  rules. Honest label: fidelity to the external course beyond the pins is
  not checkable from this repo (no source text) — the Notes are the carrier
  and the doc matches them. Code quality (named, non-breaking): the owned
  test restates the ten headings twice (HEADINGS tuple and PINS keys) —
  One source of truth; mitigated because a drift raises KeyError loudly —
  and the helper `ws` needs its docstring to be understood — Naming as
  compression. Security: no applicable surface (owns.code empty; doc + test
  only). Clean.
- R2: test_verifier_names_doc asserts the bullet sits inside the `Per
  requirement:` region (index-ordered before "Then: docs truthfulness") and
  carries the citation phrase, the mismatch clause, and "never silently
  dropped"; probes moving the bullet below the Then-paragraph and deleting
  it both went red (deletion fails loud via ValueError). agents/verifier.md
  lines 33–36 match the plan's pinned text. Clean.
- R3: test_implementing_skill_carries_instructions extracts the template
  with the same regex test_build_command.py uses, so the lenses must be in
  what is actually sent; probes went red on the block moved outside the
  closing fence, one lens line deleted (count 10 enforced), two lens lines
  swapped (order enforced), and a self-report habit stripped from Illegal
  states. Ten indented `- ` lines, each naming docs/CODE_QUALITY.md, five
  carrying the Notes habits; the five-inputs assertion stays true. Clean.
- R4 (manual): UNCONFIRMED — the human's only words, relayed verbatim from
  the spawn prompt, were "run af done for f17"; that is an instruction to
  proceed, not a stated outcome for R4, and this verifier never
  auto-confirms. Evidence re-verified firsthand so the fix is one sentence
  from the human: session a074dc17 line 119 (2026-09-08T05:51:34Z) is the
  Task-tool result of implementer a5d94bbc2f8c920d6 (F-019, its prompt
  carried the lens block) and reads "one source of truth kept (…)" —
  authored in the subagent's own transcript at its line 60; session
  95626fd8 line 60 (2026-09-12T20:09:57Z) is the result of implementer
  a674dca1d9933af91 (F-018, prompt carried the block), whose own line 65
  names fail-fast-and-loud and one-source-of-truth against concrete code
  decisions that exist at 520775f (`assert docs, "docs/domain/ holds no
  platform docs"` and the shared `assert_pinned_shape`); line 91 is
  implementer ab93091f2e4a21993's negative explicit-dependencies report.
  Per-altitude: implementer = EVIDENCE in both bounded loops; verifier = NO
  EVIDENCE (F-018/F-019 both still `blocked:` with reviews pending, as the
  Notes state) — the named open observation stands; this review's own
  concept citations are not admissible per the Notes' rule. The committed
  evidence satisfies the spec's OR; only the human's confirmation is
  missing. Fix: the human states R4's outcome in words (e.g. "R4 confirmed
  on the implementer altitude, verifier altitude carried open") and /af:done
  is re-run at an unchanged head.
- docs: docs/CODE_QUALITY.md claims match — cap asserted at
  tests/test_code_quality_doc.py:79; ten lens lines in the template
  (SKILL.md 37–47); verifier per-requirement input (verifier.md 33–36);
  on-demand not always-on (test_build_command.py still pins exactly five
  inputs); the ARCHITECTURE_PRINCIPLES contrast matches that doc's own
  preamble. Plan co-change claims all hold: F-011 Notes 2026-09-07, F-012
  Notes 2026-09-07 with the interpretation sentence verbatim, LOG.md:320,
  workflow.md rows 149/191, companion pins in test_build_command.py and
  test_done_command.py.
- notes: existence ≠ activation — the lens block shows firing evidence
  (two real implementer spawns received it and self-reported concepts by
  name); the verifier bullet has no non-self-referential firing evidence
  yet, carried as the Notes' open observation for the first real /af:done
  on F-019/F-018/F-020. Branch is one commit over main (ed2d957); earlier
  F-017 work merged via PR #28. Wall green at this head.
