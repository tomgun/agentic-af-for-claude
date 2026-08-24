# Plan: F-008 — Spec elicitation (/af:spec)

Feature: `product/features/F-008-spec-elicitation.md` (R1–R4, evolved 2026-08-24 at
/af:spec — see the feature's Notes: deterministic-backend split, max+1 minting,
no-BACKLOG rule).
Founding context: Phase 3, first loop command. F-007 shipped the plugin container;
F-008 puts the first real workflow surface into it — the PM front door where
acceptance-shaped requirements get made and where [Discovered] reality flows back
into the spec.

## Goal

`/af:spec "idea"` interviews the human into a schema-valid feature file;
`/af:spec F-NNN` evolves an existing one in place with dated [Discovered] entries.
The LLM owns the conversation; a deterministic `af spec` backend owns everything
git-visible (ID minting, file rendering, marker appending), so pytest asserts real
behavior and the interview's content quality stays with plan review + the verifier
— the same honesty split F-007 established for /af:init.

## Scope (= F-008 requirements)

R1 interview flow with a deterministic file-writing backend (schema-valid output,
passes af's own parser + fast checks) · R2 evolve-in-place with dated [Discovered]
markers, unknown-ID refusal, byte-identical elsewhere · R3 max+1 ID minting across
local checkout + open-PR files via gh, silent local-only degrade · R4 never edits
BACKLOG.md; thin router + skills/spec-writing/ knowledge, within CI budgets.

NOT in scope: /af:plan, /af:build, /af:done, /af:groom (F-009–F-012 own those);
requirement-text rewriting by the backend (evolve's requirement edits are LLM edits
validated by `af check` — the backend only does the mechanical, gate-relevant
marker append); BACKLOG.md queue insertion (groom's job, F-011); any use of the
`mode` preset (F-013).

## Design

### Backend — `af spec` subcommand group (new module `af_lib/specgen.py`)

- **`af spec next-id [--nfr]`**: scan `product/features/**/*.md` frontmatter ids on
  the current checkout; next = max existing + 1 per type (F vs NFR) — never
  gap-filling (a resurrected retired ID collides with history). Fail-closed scan
  (C7): any `ParseError` from the features scan → exit 1 naming the broken file;
  minting never proceeds over an unreadable ID space. ID exhaustion (C9): at 999,
  exit 1 with "ID space exhausted — widen ID_PATTERN deliberately (F-001 change)".
  When `gh` resolves and authenticates, additionally scan open PRs' changed files
  (`gh pr list --state open --limit 200 --json files`, subprocess timeout 10s) for
  `product/features/` additions and fold their IDs into the max; any gh failure —
  absence, auth, timeout, malformed JSON — degrades silently to local-only
  (founding contract: "via gh when available"; safe ONLY as a pair with the
  duplicate-ID gate, which stays the fail-closed catch — A5). Accepted limits,
  stated in docs/workflow.md (C4): gh's `files` field truncates at ~100 files/PR;
  beyond `--limit 200` open PRs are unscanned — in both cases the gate still
  catches the collision at merge.
- **`af spec new --json <path|->`**: input is a JSON document (LLM-produced at the
  end of the interview): `{id?, title, personas?, platforms?, area?, parent?,
  blocked?, why, requirements: [{must, test | manual}], owns: {code, tests,
  docs}}`. Requirement IDs are NEVER in the JSON — the backend assigns positional
  `R1..Rn` (A9). Absent id → mint via next-id logic. Renders YAML frontmatter with
  a minimal emitter written against `af_lib/spec.py`'s parser (the emitter exists
  only to satisfy our own parser, not YAML-general — A1). Emitter quoting rules
  (C1, pinned): every string value and list item is ALWAYS double-quoted with `\`
  and `"` escaped — no bare values, ever (the parser strips ` #` comments from
  unquoted values and coerces `true`/`null`, so bare prose is silent corruption).
  Self-validation is DEEP EQUALITY (C1): parse the rendered text back and compare
  the resulting data against the input; any mismatch → refuse to write, exit 1.
  Skeleton pins (C8): `status: backlog` always; filename slug = lowercased title,
  `[^a-z0-9]+` → `-`, trimmed; `area` present → `product/features/<area>/`;
  refuses an existing ID or existing target path (never overwrites). Body
  skeleton: `## Why` (from `why`; any line starting with `#` inside `why` is
  refused, exit 1 — body-section injection is fail-closed, C2), `## Notes /
  decisions` seeded with a dated "seeded at /af:spec" entry, `## Acceptance
  review` pending placeholder.
- **`af spec evolve F-NNN --discovered "<text>"`**: append
  `- <date> [Discovered] <text>` to the file's `## Notes / decisions`. Injection
  guard (C2): text containing `\n`/`\r`, or empty/whitespace-only → exit 1 (a
  forged multi-line block could fake an `## Acceptance review` the gate trusts).
  Insertion mechanics (C3, pinned): missing `## Notes / decisions` section → exit
  1 with a clear message (evolve never restructures a file); insertion point =
  immediately before the next `##` heading or EOF; first matching heading wins;
  newline-preserving (CRLF detected and kept; no-trailing-newline preserved) — the
  byte-identical-elsewhere promise is wholesale, not per-line. Unknown ID → exit 1
  listing known IDs; no new file is ever created in evolve mode. Idempotency
  (C10): an exact-duplicate line (same date + text) → no-op exit 0 with "already
  recorded" — LLM retries stay clean. Dates (C3): ISO `YYYY-MM-DD` from the local
  clock, both here and in `new`'s seeded entry; tests match by regex, never a
  hardcoded date.

### Command router — `commands/spec.md` (thin, init.md-sized)

Routing only: bare `/af:spec` or free text → interview mode via the
`spec-writing` skill; `F-NNN`/`NFR-NNN` argument → evolve mode. Uses the repo's
vendored `./bin/af` (spec always runs post-adoption; in this repo `./bin/af` IS
the source). Hard lines the router states: never edit BACKLOG.md; after any write
run `./bin/af check --fast --changed` and relay findings verbatim; unresolved
interview questions land in `blocked:`, never in guesses (A10 — the escalation
channel wired in at the moment uncertainty is created). Version-skew degrade (C5):
if `af spec` fails with an unknown-subcommand error (adopter's vendored checker
predates F-008), STOP and instruct `af init --upgrade` — never hand-write the
file. This half is honestly prose-enforced (the R4 test asserts the router file
carries the instruction; behavior is verifier-checked).

### Skill — `skills/spec-writing/SKILL.md` (the knowledge)

The interview contract (successor to the old repo's writing-specs capability,
rebuilt not ported — A2: elicitation judgment is knowledge no command computes;
it IS the skill's payload, not decoration). Question sequence idea → goal →
users/personas → acceptance-shaped requirements → owns skeleton → open questions
→ `blocked:`. Depth commitment (A3): each step carries its quality criterion, not
just its question — requirements: one testable sentence, a real `test:` command
or an honest `manual: true`, never a pytest pointer at LLM behavior, and a
sanity-check that the named test command CAN exist (a fabricated pytest node ID
is a lie caught only later by status-scoped ref rules); plus one worked good/bad
requirement contrast. Rough-start rule stated: 2–3 requirement bullets are a
valid spec. Output contract: emit the JSON handoff and call
`af spec new --json -`; never hand-write the file. Evolve etiquette: [Discovered]
entries are findings, not decisions; requirement rewording is an LLM edit in the
same file, validated by the fast checks, with shipped-feature requirement changes
needing a Notes entry (gate rule).

### Tests — `tests/test_spec_command.py` (all in tmp repos)

- `test_interview_flow_output` (R1): JSON fixture → `af spec new` → file exists,
  parse round-trips with DEEP equality, `status == "backlog"`, `af check --fast`
  passes on the tmp repo, body has the three sections, `blocked:` carries the
  open question; second run with the same ID exits 1, file untouched. The
  round-trip fixture is ADVERSARIAL (C1): prose containing ` # `, a leading `[`,
  a value spelled `true`, an apostrophe, a mid-sentence `: `, a backslash, a
  double quote. Injection case (C2): `why` containing a `##` line → exit 1, no
  file.
- `test_evolve_mode_discovered` (R2): evolve appends exactly one dated (regex)
  [Discovered] line at the pinned insertion point; rest byte-identical; unknown
  ID exits 1; no second file appears. Edge cases (C2/C3/C10): newline in
  `--discovered` → exit 1; missing Notes section → exit 1; CRLF file stays CRLF
  throughout; no-trailing-newline preserved; exact-duplicate append → no-op exit
  0.
- `test_id_minting` (R3): F-001 + F-003 present → next is F-004 (max+1, the gap
  stays dead); NFR minted independently; gh absent from PATH → silent local-only
  (no stderr noise, exit 0). Real gh path via fake `gh` shim on PATH (C4):
  deterministic JSON with a PR adding F-009 → next folds it in (F-010);
  malformed-JSON shim → silent local-only. Fail-closed scan (C7): a malformed
  frontmatter file in the tmp repo → minting exits 1 naming it.
- `test_no_backlog_edit_and_budgets` (R4): honest split stated (C6) — pytest here
  is a TRIPWIRE against future backend code touching BACKLOG.md (byte-identity
  across new + evolve runs) plus the budget deltas; the LLM-behavior half of R4
  (a command session editing BACKLOG.md) is prose-enforced in the router and
  verifier-checked at /af:done — pytest cannot see it and does not pretend to.
  Budget assertions follow the F-007 C10 precedent as deltas (C11): no
  `budgets`-category finding names commands/skills/LOC — NOT global
  `check_budgets == []` (which would couple this test to every unrelated future
  breach). Router carries the C5 upgrade instruction and the no-BACKLOG line;
  SKILL.md nonempty (labeled tripwire, not activation proof — the checkpoint owns
  that).

### Docs — `docs/workflow.md` (new, F-008-owned)

The loop's user-facing doc, seeded with the /af:spec half: both modes, the JSON
handoff, the honesty split (backend proves schema validity and mechanics; content
quality is plan review + verifier + human merge; R4's no-BACKLOG rule is
prose+verifier-enforced with the pytest as tripwire — C6), minting semantics
(max+1, gh-when-available, the C4 accepted limits, the C5 minimum-checker note).
Self-hosting ratchet named (A7): from F-008-shipped onward, framework feature
files are created/evolved via /af:spec — hand-editing frontmatter the backend can
write is a skipped-rule candidate for the promotion rule; F-009's spec touch is
the first mandatory use. F-009–F-012 extend THIS file feature by feature (A8:
shared docs ownership is gate-legal — the gate checks intersection, not
exclusivity; a later reviewer must not "fix" the overlap into per-command docs).

### Co-changes (named, per the gate)

- `af_lib/cli.py` (F-002-owned): register the `spec` subparser group →
  F-002's `tests/test_cli.py` gains the help/exit assertions for the new
  subcommand and F-002's owned docs get the one-line surface addition, in the same
  commit — co-change satisfied honestly, no waiver.
- `product/features/F-008-spec-elicitation.md`: owns.code gains
  `af_lib/specgen.py` in the same commit that creates the file (gate rule:
  in-progress features may not hold dead globs — glob lands with its file).

### Budgets after F-008

commands 2/12 · skills 1/8 · hooks 2/2 (untouched) · LOC ≈ 1676 + ~300 (specgen
~270 with the C1–C3 hardening, cli wiring ~25) ≈ 1980/3000 · features 15/20.

## Commits (small batches, 5–10 files)

1. feat(F-008): `af spec` backend (specgen.py, cli.py wiring + F-002 co-change,
   test_spec_command.py with R1–R3 tests AND the budgets/tripwire leg of R4
   (C12 — no dangling test ref at any commit), owns update, status →
   in-progress).
2. feat(F-008): /af:spec surface — command router + spec-writing skill; R4 test
   extended with the router-content assertions.
3. docs(F-008): docs/workflow.md (+ any cross-ref touch-ups).
4. chore: acceptance review + shipped flip.

ORDERING GATE (the F-007 precedent, not repeated as improvisation): between
commit 3 and commit 4 sits the ACTIVATION CHECKPOINT — a fresh Claude session in
this repo must load `/af:spec` from the dogfooded plugin and (a) new mode: run the
interview against a scratch repo and produce a schema-valid file via
`af spec new` (not hand-written), (b) evolve mode: append a [Discovered] entry via
the backend to a scratch copy. This needs the human (only they can start the
fresh session) — the session pauses and asks rather than proceeding. The verifier
pass and any `verdict: match` come AFTER the checkpoint passes (A6: pytest covers
specgen, not that the router routes or the skill fires; no verdict exists before
firing is proven). Fallback if the command file does not load or route:
fix-forward on the branch (the plugin loading mechanism itself is F-007-proven; a
routing bug here is a content bug, not a wiring unknown — no revert protocol
needed).

## Review

Round 1, 2026-08-24 — critic (C1–C12, verdict: shippable once C1–C7 fixed) ∥
advocate (A1–A10, verdict: qualified yes; protect set A1/A2/A4/A5/A6/A8/A10).
Findings converged, none contested — no round 2. All dispositions applied to the
Design/Tests/Commits sections above.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Emitter round-trip underspecified where the parser bites: ` #` comment-stripping amputates unquoted prose; parse-success ≠ data equality (blocker) | Accepted — always-double-quote rule, `\`/`"` escaping, DEEP-equality self-validation (refuse on mismatch), adversarial round-trip fixture |
| C2 | `--discovered`/`why` are injection channels into gate-trusted body sections (major) | Accepted — newline/CR/empty refused in `--discovered`; `#`-leading lines in `why` refused; both fail-closed, both tested |
| C3 | Evolve insertion mechanics unpinned (missing section, insertion point, CRLF, trailing newline, dup headings, date format) (major) | Accepted — missing section exit 1; insert before next `##`/EOF; first heading wins; newline-preserving bytes; ISO date via regex in tests |
| C4 | gh path has zero test coverage; silent degrade hides our own bugs; `--limit 30` default + 100-file truncation mint collisions while gh "succeeds" (major) | Accepted — fake-gh shim tests (success + malformed JSON), explicit `--limit 200`, 10s timeout, accepted limits stated in docs/workflow.md |
| C5 | Adopters' vendored pre-F-008 `bin/af` lacks `af spec` — /af:spec there hits argparse error, inviting hand-written files (major) | Accepted — router states the degrade: STOP and instruct `af init --upgrade`, never hand-write; docs state minimum-checker; honestly labeled prose-enforced |
| C6 | Half of R4's test is theater: backend never touches BACKLOG.md; existence assertions are green paint (major) | Accepted — relabeled honestly: pytest = tripwire + budget deltas; LLM-behavior half is prose+verifier-enforced; deferred escalation named (promotion rule → gate check on `feat(F-*)` PRs diffing BACKLOG.md) |
| C7 | Unparseable feature file skipped during scan → silent ID collision (fail-open) (major) | Accepted — any ParseError in the scan → exit 1 naming the file; tested |
| C8 | Skeleton unpinned: status value, slug derivation, area subfolder (minor) | Accepted — `status: backlog` always (asserted), slug rule pinned, area → subfolder |
| C9 | F-999 + 1 mints schema-invalid F-1000 (minor) | Accepted — exhaustion exits 1 with explicit widen-deliberately message |
| C10 | Evolve non-idempotent under LLM retry (minor) | Accepted — exact-duplicate line → no-op exit 0 "already recorded", tested |
| C11 | Global `check_budgets == []` couples R4's test to every unrelated future breach (minor) | Accepted — delta assertions per F-007 C10 precedent |
| C12 | R4 test ref dangles between commits 1 and 2 (minor) | Accepted — budgets/tripwire leg lands in commit 1, extended in commit 2 |
| A1 | [protect] JSON handoff + emitter is the spine; don't trim to LLM-writes-the-file | Honored — survives verbatim, reinforced by C1 |
| A2 | [protect] Skill's elicitation content is the payload; thin-skills must not gut it | Honored — Design states it explicitly |
| A3 | [gap] Skill is a table of contents, not yet the writing-specs successor | Accepted — per-step quality criteria + worked good/bad contrast + test-command anti-fabrication committed |
| A4 | [protect] Byte-identical evolve + unknown-ID refusal + never-a-second-file | Honored — strengthened by C3's byte-level pins |
| A5 | [protect] Silent gh degrade safe only paired with duplicate-ID gate; state the pairing | Honored — pairing stated at the degrade itself |
| A6 | [protect] Activation checkpoint is honest dogfooding; never after the verifier | Honored — ordering gate unchanged, rationale recorded |
| A7 | [gap] Self-hosting ratchet moment unnamed | Accepted — named in plan + docs/workflow.md: F-009's spec touch is the first mandatory /af:spec use |
| A8 | [protect] One workflow doc extended feature-by-feature; overlap is gate-legal | Honored — clarifying line added |
| A9 | [gap] Requirement-ID assignment unspecified; `platforms` field missing from JSON | Accepted — positional R1..Rn backend-assigned, never in JSON; `platforms` added |
| A10 | [protect] "Open questions → blocked:, never guesses" stays in router hard lines | Honored — survives with rationale |
