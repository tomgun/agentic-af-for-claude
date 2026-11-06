---
id: F-008
title: Spec elicitation (/af:spec)
status: shipped
parent: null
blocked: "ACTIVATION CHECKPOINT unrun (product/plans/F-008-plan.md ## Commits 3): human-run, two scratch-repo runs with the plugin loaded from this worktree (claude --plugin-dir) — run 1 interview mode: the spec(F-NNN) commit as an AskUserQuestion with approve/amend/drop, a free-text approving phrase re-asked unchanged, drop leaving the minted file with its path named and the route stopped; run 2 evolve mode (/af:spec F-001 on the scratch starter): the evolve commit as the same question; record each outcome as a dated Notes line via af spec evolve, clear this field, then /af:done F-008"
personas: [product-owner, maintainer]
owns:
  code: [af_lib/specgen.py, commands/spec.md, skills/spec-writing/]
  tests: [tests/test_spec_command.py]
  docs: [docs/workflow.md]
requirements:
  - id: R1
    must: "/af:spec runs an interview flow (idea → goal → users/personas → acceptance-shaped requirements → owns skeleton → open questions captured into blocked:) whose file-writing half is deterministic: an af backend renders structured interview output into a schema-valid feature file that passes af's own parser and fast checks; the interview's content quality stays owned by plan review and the verifier, never asserted by pytest"
    test: "python3 -m pytest tests/test_spec_command.py::test_interview_flow_output -q"
  - id: R2
    must: "/af:spec F-NNN evolves the existing feature file in place — never creating a second file for the same ID — marking implementation-time findings as dated [Discovered] entries in ## Notes / decisions; the backend's evolve mode refuses an unknown ID and leaves unrelated file content byte-identical"
    test: "python3 -m pytest tests/test_spec_command.py::test_evolve_mode_discovered -q"
  - id: R3
    must: "ID minting is deterministic and collision-averse: next ID = max existing + 1 (never gap-filling — retired/renamed IDs stay dead), scanning product/features/** on the current checkout and open-PR head branches via gh when available (silently degrading to local-only without gh); parallel collisions remain caught by the duplicate-ID gate check"
    test: "python3 -m pytest tests/test_spec_command.py::test_id_minting -q"
  - id: R4
    must: "/af:spec never edits BACKLOG.md (queue order changes only in groom commits — the anti-conflict rule); the command file stays a thin router with the elicitation knowledge in skills/spec-writing/, and both land within CI budgets (commands <=12, skills <=8)"
    test: "python3 -m pytest tests/test_spec_command.py::test_no_backlog_edit_and_budgets -q"
  - id: R5
    must: "/af:spec proposes every commit it makes — the interview mode's commit of the minted feature file, the evolve mode's commit of the evolved file, and the harvest route's spec and groom commits — as /af:build's structured question (commands/build.md step 3: the commit message and the files-changed summary in the question, options exactly approve / amend / drop; amend changes the message only; drop commits nothing, leaves the written file in the tree and stops), never a prose prompt answered by a typed commit; /af:auto never runs this route (its loop refuses an unspecced feature), so no stand-in applies"
    test: "python3 -m pytest tests/test_spec_command.py::test_structured_spec_commit -q"
---
## Why

The PM front door and the missing front half of the old loop: this is where detailed requirements
actually get made, in an acceptance-shaped form the checker and gates can consume. Starting rough
is OK (2–3 bullets are a valid spec); the same command carries [Discovered] evolution back into
the spec so it stays the source of truth.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 3) / old-repo capability F-002 + cap 15
  (Spec-Driven Development, Project Kickoff; successor to the writing-specs skill).
- 2026-08-24 [decision] spec evolved at /af:spec against repo reality: (1) the original R1-R3
  pointed pytest at an LLM interview — dishonest tests. Requirements reworded around the
  F-007-established split: deterministic halves (file rendering, evolve-in-place, ID minting)
  live in an af backend and are pytest-asserted; interview content quality stays with plan
  review + verifier (content truth, not mechanics). (2) "next free ID" disambiguated to
  max+1, never gap-filling — a resurrected retired ID would collide with history. (3) R4
  added: /af:spec must not edit BACKLOG.md (founding anti-conflict rule: queue changes only
  in groom commits) and the router-plus-skill layout rides within CI budgets. LOC headroom
  checked: 1676/3000 before this feature.
- 2026-08-24 [decision] panel round 1 (C1-C12/A1-A10, dispositions in the plan's ## Review):
  R4's enforcement split stated honestly (C6) — pytest covers the backend tripwire and budget
  deltas; the LLM-behavior half (a session editing BACKLOG.md) is prose-enforced in the router
  and verifier-checked, with the named escalation being a gate check via the promotion rule if
  it recurs. Emitter hardened against our own parser's comment-stripping/coercion (C1,
  blocker); evolve/new gained fail-closed injection guards for gate-trusted body sections
  (C2). Version-skew degrade for pre-F-008 vendored checkers: stop + `af init --upgrade`,
  never hand-write (C5).
- 2026-08-24 [decision] owns staged under the dead-glob rule (in-progress features may
  not hold globs matching no file): commit 1 carries af_lib/specgen.py + tests only;
  commands/spec.md + skills/spec-writing/ join owns.code in commit 2, docs/workflow.md
  joins owns.docs in commit 3 — each glob lands in the commit that creates its file.
- 2026-08-24 [Discovered] activation checkpoint passed in a fresh session (2026-08-24): router + spec-writing skill loaded from the plugin; (a) interview mode against a scratch repo minted F-001 and rendered a schema-valid file via af spec new (only check finding: scratch repo's own missing CLAUDE.md); (b) evolve appended one dated entry to a scratch F-004 copy, byte-identical elsewhere, unknown ID F-999 refused exit 1
- 2026-09-26 [Discovered] Coordinated F-023 edit (commits ea7efe8 2026-09-25 and bcd3c9c 2026-09-26): af_lib/specgen.py passes `lenses` through — TOP_KEYS, _render's key tuple after platforms, cmd_new's pass-through loop — zero new lines, round-tripped by the emitter's existing deep-equality self-check; tests/test_spec_command.py's adversarial fixture now carries lenses and expects it back. skills/spec-writing/SKILL.md gained interview step 5b Lenses, placed after Owns skeleton rather than the plan's 4b because its `testing` recommendation keys on owns.tests, elicited at step 5: list every docs/lenses/*.md intent then the spec-format catalog, recommend `testing` for any feature with owned tests, the human may decline, the field omitted honestly; the JSON handoff gained "lenses". docs/workflow.md's /af:spec row names the lens step. R1–R4 unchanged in substance: the backend still refuses anything schema-invalid, ID minting and evolve-in-place untouched, BACKLOG.md never edited. Rationale: LOG 2026-09-26 (F-023 entry).
- 2026-10-17 [Discovered] Coordinated F-012 edit (2026-10-17): commands/spec.md gained the pinned Worktree rule line after its route paragraph; pinned full-line identical across the six committing commands by tests/test_build_command.py::test_worktree_per_session_route; rationale in product/plans/F-012-plan.md
- 2026-11-06 [Discovered] R5 added at /af:spec (evolve, 2026-11-06; milestone 2 item 2, LOG 2026-11-05, grouped by owning feature): the spec-side third of the human's DX (5) line — every commit /af:spec makes proposed as /af:build's structured question (F-012 R7 owns the contract, commands/build.md step 3; F-011 R6 is the done side). Reality check 2026-11-06: commands/spec.md names a commit only in its harvest route ('Propose ONE commit … nothing is committed without approval'); the interview and evolve modes never say they commit, though every /af:spec run ends in a spec(F-NNN) commit — R5 names that step for both modes. /af:auto never runs this route (its loop step 3 stops on an unspecced feature), so unlike F-012 R7 and F-011 R6 no auto-reviewer stand-in clause applies. Text only, no code
- 2026-11-06 [Discovered] R5 build (Unit 1, 2026-11-06): the plan's Surface 3 places the harvest doc row's clause 'after its commit clause' while the row carries two commit clauses; the clause reads 'both commits', so it landed after the groom clause (before 'Next: /af:done --harvest'), pinned by the row's leading cell either way; all nine plan seen-red mutations went red and were reverted

## Acceptance review

verdict: match
reviewed-sha: 5501353f77fc8a39cf9ffa9be7467a2a7005c476
date: 2026-08-24

- **R1 — pass.** Ran `python3 -m pytest tests/test_spec_command.py::test_interview_flow_output -q` (pass). The test is not existence theater: it feeds the C1 adversarial fixture (` # ` mid-prose, leading `[`, a value spelled `true`, apostrophe, `: `, backslash, double quote) through `af spec new`, then asserts DEEP equality of `spec.parse_frontmatter` output against the expected dict, `status == "backlog"`, `blocked:` carrying the open question verbatim, all three body sections plus the dated seed entry (regex date, not hardcoded), and that the tmp repo passes `af check --fast`. Refusal paths are real: same-ID rerun exits 1 with the file byte-untouched; a `##`-leading line in `why` exits 1 with no file (C2 fail-closed, matching `_check_why` in af_lib/specgen.py); a per-requirement `id` key is refused (A9 — backend assigns `R1..Rn` positionally in `_build_reqs`); `area` subfolder and stdin (`-`) paths covered. The C1 disposition is real in code: `_q` always-double-quotes with `\`/`"` escaping, and `cmd_new` refuses to write on any round-trip mismatch (deep equality, not parse-success). The interview conversation itself is correctly NOT pytest-claimed — R1's `must` scopes pytest to the file-writing half, and the skill/checkpoint own the rest.
- **R2 — pass.** Ran `python3 -m pytest tests/test_spec_command.py::test_evolve_mode_discovered -q` (pass). The byte-identical-elsewhere promise is asserted wholesale — the post-evolve text must equal the original with exactly one inserted line (`text == orig.replace(...)`), not a per-line approximation. Unknown ID `F-999` exits 1 listing known IDs with no second file created; exact-duplicate append is a no-op exit 0 (C10); newline/whitespace-only `--discovered` refused with file untouched (C2); missing `## Notes / decisions` exits 1 (C3 — evolve never restructures); CRLF preserved end-to-end and no-trailing-newline preserved, both asserted at the byte level. `cmd_evolve` implements the pinned C3 mechanics (first heading wins, insert before next `##`/EOF, newline detection).
- **R3 — pass.** Ran `python3 -m pytest tests/test_spec_command.py::test_id_minting -q` (pass). Max+1 asserted with the F-002 gap staying dead (F-001+F-003 → F-004), NFR space independent, gh-absent degrade asserted as genuinely silent (stderr must be empty string, exit 0). The gh path is exercised for real via a fake `gh` shim on a stripped PATH: a PR adding F-009 folds into the max (→ F-010); a malformed-JSON shim degrades silently to local-only. Fail-closed scan (C7): a malformed frontmatter file blocks minting exit 1 naming the file. Exhaustion at F-999 exits 1 with the widen-deliberately message (C9). Code matches (`--limit 200`, 10s timeout, broad-except degrade paired in a comment with the duplicate-ID gate per A5). Non-blocking gaps, honestly noted: the shim does not assert the exact `gh` argument list (the `--limit 200`/timeout values are code-inspected, not shim-asserted), and the timeout branch rides the same broad except rather than its own test — both within the C4 disposition's accepted coverage.
- **R4 — pass.** Ran `python3 -m pytest tests/test_spec_command.py::test_no_backlog_edit_and_budgets -q` (pass). The test is honestly labeled in its own comments as the C6 split prescribes: a tripwire (BACKLOG.md byte-identity across `new` + `evolve` runs — the backend has no BACKLOG code path, and this keeps it that way) plus router-content assertions (`NEVER edit BACKLOG.md`, `af init --upgrade` C5 degrade — both present verbatim in commands/spec.md) plus budget DELTAS per the C11/F-007 precedent (no budgets finding naming commands/skills/LOC — never a global `== []`). Budgets confirmed on the real repo: commands 2/12, skills 1/8, `./bin/af check --all --strict` ok. The LLM-behavior half (a session hand-editing BACKLOG.md) is prose-enforced in the router and belongs to this verifier + the promotion rule — the test does not pretend otherwise. skills/spec-writing/SKILL.md is the writing-specs successor in substance, not a stub: per-step quality criteria (A3), the worked good/bad requirement contrast, the anti-fabrication rule for test commands, the JSON handoff contract, and evolve etiquette are all present.

Full suite: `python3 -m pytest -q` — 41 passed. `./bin/af check --all --strict` — ok (15 features). F-002 co-change verified honest: tests/test_cli.py::test_spec_subcommand_registration asserts the subparser group and its error surface. docs/workflow.md tells the truth: the "What the backend proves — and what it doesn't" section states plainly that content quality is not pytest-assertable and who owns it, the no-BACKLOG rule's enforcement split names the tripwire vs prose+verifier halves with the promotion-rule escalation, gh degrade limits (~100-file truncation, 200-PR cap) are stated with the gate as the fail-closed catch, and the minimum-checker stop is explicitly labeled prose-enforced. No overclaims found.

Human-verified evidence, recorded as given (not machine-reproducible by this verifier): the 2026-08-24 activation checkpoint in the feature's Notes — a fresh session loaded the router and spec-writing skill from the plugin, interview mode minted F-001 in a scratch repo via `af spec new` (schema-valid, not hand-written), and evolve mode appended one dated entry byte-identical elsewhere with F-999 refused exit 1. Pytest covers specgen, not that the router routes or the skill fires; that claim rests on this checkpoint. Final acceptance is the human merge — shipped ≠ accepted.
