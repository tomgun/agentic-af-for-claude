---
id: "F-017"
title: "Code-time principles for build and verification"
status: "shipped"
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
- 2026-09-13 [Discovered] Code-comment rules (human decision 2026-09-13, prompted by observed model behaviour: code history and evolution narrated in comments): comments earn their place by saying what the code cannot -- explain why, not what; a comment restating the line below it is deleted; NO change history in code ('used to be', 'previously we sent X', 'renamed from Y', 'moved here in the refactor') -- git blame, commit messages, LOG.md and ADRs own history, so every comment reads as if the current code is the only code that ever existed; the one exception is load-bearing history (a trap someone will re-introduce, a constraint a human raised, an upstream bug being worked around), one line, then move on; say a fact once, at the layer that owns it, never across handler, use-case and client; 1-2 lines is the norm -- a comment longer than the code it describes belongs in docs/. Not an eleventh concept: these are rules under one-source-of-truth (history has one home) and naming-as-compression (a comment is a name's overflow), carried into docs/CODE_QUALITY.md and the one-source-of-truth lens line's short form, each pinned by test.
- 2026-09-13 [Discovered] Mutation probes (human decision 2026-09-13): the test-quality litmus is measured, not guessed -- break the implementation on purpose in a scratch copy and watch the test fail before trusting it. Wired at both altitudes: the functional-core lens line gains the self-report 'for each new test, name the broken implementation it was seen failing against'; agents/verifier.md's theater bullet gains 'run at least one mutation probe' per test node with probe and result named in the requirement note, a green probe = theater = mismatch. Trigger: the F-017 and F-018 /af:done verifiers improvised exactly this and one probe found a zero-pin section. Content-only; no tool or dependency.

## Acceptance review

- verdict: match
- reviewed-sha: 5b545dfc1a6556e4eba84c3349fbda4c7bc3cb03
- date: 2026-09-13
- R1: test_doc_covers_ten_concepts genuinely asserts the must for the
  closed list and nine of ten sections — fresh mutation probes in a scratch
  copy went red on: a pin moved to the wrong section ("clock as an
  argument" relocated out of Explicit dependencies), the Fail-fast
  reconciliation cross-reference stripped (the two rules made independent),
  a heading renamed (Pull complexity downward → Push complexity down), and
  an emptied file. Doc is 6575 bytes under the 10240 cap; all ten pinned
  headings present; every Notes rule (both 2026-08-31 batches, five
  self-report habits, the test-quality litmus, the naming-completeness
  rule) is present in its section, verified by reading; the
  fail-fast/define-errors tension is reconciled in BOTH sections with the
  pinned order, not presented both-and. Named test-coverage gap (NOT a
  mismatch — behavior matches the must and the pin set is the plan's
  panel-ratified enumeration, rC6/rA5): the plan's list assigns One source
  of truth ZERO content pins although its own wording says "one or two per
  section" and R1's must says "pinned rule substrings per section"; probe
  E gutted that section's four rules to a placeholder and the test stayed
  green. Fix is one pin (e.g. "how many places would I edit") added as an
  F-017 follow-up under Notes, not a review side effect. Code quality
  (named, non-breaking): One source of truth — the test restates the ten
  headings in HEADINGS and again as PINS keys (a drift raises KeyError
  loudly, so it fails fast); Naming as compression — helper `ws` needs its
  docstring to be read. Security: no applicable surface (owns.code empty;
  the test reads repo files only). Clean.
- R2: test_verifier_names_doc asserts position (inside `Per requirement:`,
  index-ordered before "Then: docs truthfulness") plus the citation phrase,
  the mismatch clause, and "never silently dropped"; probes moving the
  bullet below the Then-paragraph and softening "never silently dropped"
  to "may be omitted" both went red. agents/verifier.md lines 33–36 carry
  the plan's pinned bullet verbatim; test_done_command.py:77–85 co-pins it
  (count == 2 with the F-019 Security twin). Clean.
- R3: test_implementing_skill_carries_instructions extracts the template
  with the same regex test_build_command.py uses, so the lenses must be in
  what is sent; probes went red on one lens line deleted (count 10
  enforced), the illegal-states habit phrase stripped from its line, two
  lens lines swapped (order enforced), and the whole block moved outside
  the closing fence (present in the file, absent from the template). Ten
  indented `- ` lines at SKILL.md 37–47, each naming docs/CODE_QUALITY.md,
  five carrying the Notes habits; test_build_command.py:53's EXACTLY-five
  inputs assertion (unindented `- ` lines) stays true, so the doc is not a
  sixth input. Clean.
- R4 (manual): human confirmed — "R4 confirmed on the implementer altitude;
  verifier altitude carried as an open observation." (selected over the
  offered alternative "R4 not confirmed — you do not accept implementer
  self-reports alone as R4 evidence"). Evidence re-verified firsthand, not
  copied: the three cited orchestrator lines are task-notification relays
  (a074dc17:119 → agent a5d94bbc2f8c920d6, 2026-09-08T05:51Z; 95626fd8:60 →
  a674dca1d9933af91 and :91 → ab93091f2e4a21993, 2026-09-12T20:09Z/20:19Z),
  and each phrase is assistant-authored in the subagent's OWN transcript
  (agent-a5d94bbc…:60 "one source of truth kept (…)"; agent-a674dca1…:65
  "Reported deviations / lens notes" naming fail-fast-and-loud and One
  source of truth against `assert docs, "docs/domain/ holds no platform
  docs"` and the shared `assert_pinned_shape`, both present at 520775f and
  at HEAD, tests/test_domain_knowledge.py:89/:51; agent-ab93091f…:97 "No
  implicit dependencies, no new abstractions"). All three received the lens
  block in their prompt (line 1 of each subagent transcript; the
  orchestrators' `Agent` tool_use blocks at a074dc17:50/91/109 and
  95626fd8:50/84 carry it). Per-altitude: implementer = EVIDENCE in both
  bounded loops; verifier = NO EVIDENCE — no committed `## Acceptance
  review` outside F-017's own cites a CODE_QUALITY.md concept (F-018 and
  F-019 reviews still "pending", both `blocked:` on their own checkpoints),
  and this review's citations are inadmissible per the Notes' rule. The
  open observation stands exactly as the human's outcome states it.
- docs: docs/CODE_QUALITY.md claims match behavior as implemented — byte
  cap asserted at tests/test_code_quality_doc.py:79; "ten one-line lenses"
  in the spawn template (SKILL.md 37–47; heading + ten = 11 lines, the
  "~12" is honest); per-requirement verifier input (verifier.md 33–36);
  "never a sixth context input" held by test_build_command.py:53; the
  ARCHITECTURE_PRINCIPLES contrast matches that doc's own preamble
  ("loads always-on … panel's always-on input budget"). workflow.md rows
  149/191 name both altitudes. Plan co-change claims hold: F-011 Notes
  2026-09-07, F-012 Notes 2026-09-07 with the interpretation sentence
  verbatim, LOG.md:322.
- notes: existence ≠ activation — the template altitude has firing
  evidence (three real implementer spawns received the block and
  self-reported concepts by name against committed code); the verifier
  altitude has none yet and is carried as the Notes' named open
  observation for the first real /af:done on F-019/F-018/F-020 — record it
  there when it lands. R1's One-source-of-truth zero-pin gap is the one
  actionable follow-up. Branch head equals main (5b545df, PR #32 merged);
  `af check --all --strict` and the three requirement tests green at this
  head.
