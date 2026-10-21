# Plan: F-010 — Backlog & groom, evolution R6–R7 (the Ideas split, origin on intake, the groom's counts line)

Feature: `product/features/F-010-backlog-groom.md` (R1–R7; effective lenses: code-quality,
security, simplicity, testing — all project defaults, every doc's specifics filled;
`platforms:` unset, so no domain doc loads). R1–R5 shipped 2026-08-28 under
`product/plans/F-010-plan-v1-shipped-2026-08-28.md` (renamed aside by this plan's commit, the
F-002/F-005/F-012/F-020/F-023 precedent); `docs/backlog.md` is the authority on those
mechanics and this plan changes R4–R5 nowhere. Founding context: the human's question of
2026-10-20 ("how many of the ideas are originated from claude? … i fear claude will generate
manymany ideas that the developers really don't even grasp"), the census in F-010's Notes
(72 of 78 Ideas lines agent-originated; 44 begin `follow-up for F-NNN`), the four options the
session proposed and the two the human adopted ("maybe 1+2 i mean") with the four design
choices they made the same day, all recorded in the 2026-10-20 `[decision]` line.
Plan-time measurements (2026-10-20, at 3e94cae): `af_lib/backlog.py` is 283 lines (Idea is a
3-tuple `tag text line`, `_IDEA_RE` one bracket, `_write_queue` the one writer, `sweep` prints
one line and returns); consumers of the tuple — `af_lib/status.py` reads `len(doc.ideas)` and
passes `doc.ideas` to `_evolution_id` (attribute access), `tests/test_backlog.py` compares
`(i.tag, i.text)` by attribute, `tests/test_status.py:1025` constructs `backlog.Idea("idea",
text, 0)` with three positionals — so `origin` is appended LAST with a default (§ 1);
`af backlog idea` has three callers outside `/af:groom` — `commands/kickoff.md` (three
sites), `skills/kickoff/SKILL.md` (three), the `docs/workflow.md` intake row — and
`tests/test_kickoff.py` pins the literal `af backlog idea --tag idea "`; F-021 co-owns
`af_lib/backlog.py`, `af_lib/cli.py`, `docs/backlog.md` and `docs/workflow.md`; the gate's
co-change leg lives in `af_lib/gate.py` and is not part of `--fast --changed`, so the
pre-commit hook never judges co-change per commit; custom LOC stands at 3707 of 3710.

## Goal

Two things ship. First, `## Ideas` stops being the dumping ground for agent-filed quality
debt: `af backlog sweep` moves every `follow-up for F-NNN` line into a `## Follow-ups`
section it owns (R6), so the Ideas list holds what a human wrote or adopted and the six
human lines stop drowning. Second, every intake line says who it came from: `af backlog
idea` takes a required `--origin human|agent`, rendered as a second bracket (R3), and the
sweep ends with one counts line the groom relays, so the human sees the ratio at every
groom without asking (R7). The origin is a self-declared label, never an authentication —
visibility is the control the human chose, and the human reading the groom PR is where a
false label is caught. The backend owns every byte (parse, move, render, counts);
`commands/groom.md` owns the relay and the judgment rules; the migration of the 78 existing
lines is the first groom after this PR merges — a groom commit, never this feature's PR.

## Scope

Covered: R1 (the parser reads `## Follow-ups` by the Ideas grammar), R2 (the sweep is also
the only automated Follow-ups writer; no-op means nothing stale AND nothing moved), R3
(tag + origin on intake, the three refusals, the legacy shape parses as unmarked), R6 (the
move, the section creation, the grammar, the by-judgment clause), R7 (the counts line and
the router's relay). R4 and R5 are untouched; their nodes run under `--all` unchanged.

NOT in scope, with where each lives:
- An Ideas budget with a decay rule (the session's option 3) and keeping review notes out of
  the backlog altogether (option 4) — not taken by the human (F-010 Notes 2026-10-20); a
  later Ideas line if wanted, in the human's words.
- A `mark` subcommand for re-labelling existing lines — the migration is a one-time direct
  edit in the post-merge groom, sanctioned by the groom router's new step-4 clause (§ 4,
  C3); the backend gains no writer for it (Notes 2026-10-20).
- Sweeping feature Notes for `follow-up for F-NNN:` lines — the existing F-010 Ideas line
  stays open; this evolution reads BACKLOG.md's `## Ideas` only.
- The dashboard: `af status`'s `ideas N` reads `len(doc.ideas)` and is unchanged (Follow-ups
  lines are not ideas; an untagged line never was); the ratio shows in groom output only —
  the human's choice. No F-004 co-change.
- Per-site origin choices in kickoff (C9): both kickoff intake sites write `--origin human`
  because every kickoff write is confirmed by the human before it lands (the kickoff
  router's contract), which is the definition of human-adopted; a mislabel is the human's
  to correct at that PR. A per-site rule would be an F-021 evolution, not this one.
- The migration of today's 78 lines: `groom: post-F-010 — …` on its own branch after merge
  (Commits § 4). Its sweep moves the grammar matches; the origin marks on the remaining
  lines are a hand edit in that commit, `[agent]` proposed for every line except the six
  the census names as human-originated; the five old-repo carry-overs and the nine
  review adoptions are listed as candidates the human may upgrade (security-2).
- Activation evidence for the changed router: that same migration groom is the first real
  run of the new step 1, 2 and 4 text — recorded as PENDING in this PR (a dated F-010 Notes
  line in Commit 2 and the verifier's PENDING line in the acceptance review, the v1 C5/A3
  precedent) and closed by the groom's Notes line (C4/A7).

## Design

### 1. The grammar (af_lib/backlog.py — R1, R3, R6)

- `ORIGINS = ("human", "agent")` beside `TAGS`; `UNMARKED = None` with its one-line comment
  ("a legacy Ideas line that predates the origin bracket — a valid state, not an error";
  code-quality-3). Vocabulary text is DERIVED, never retyped: `", ".join(ORIGINS)` in the
  refusals, `"|".join(ORIGINS)` in the CLI metavar, the same for `TAGS` where the existing
  message retypes it (code-quality-2). `ORIGIN_RULE = "human = the human's words or a
  proposal they adopted; agent = a session's finding; a self-declared label, never an
  authentication"` is one constant, used by the `_Fail` text and the CLI help.
- `_IDEA_RE = re.compile(r"^-\s+\[([a-z]+)\](?:\[([a-z]+)\])?\s+(.*\S)\s*$")` — the second
  bracket optional, NO whitespace between the brackets (`- [idea] [human] x` is a legacy
  line whose text starts with `[human]`; security-3). `Idea = namedtuple("Idea", "tag text
  line origin", defaults=(UNMARKED,))` — `origin` appended LAST with a default so every
  positional consumer listed in the preamble keeps working (C8); `origin` is the literal
  when the second bracket is in `ORIGINS`, `UNMARKED` when absent. A tag outside `TAGS` OR
  a present second bracket outside `ORIGINS` sends the line to `doc.untagged` — the name
  stays (renaming touches F-004's reader for nothing) and its field comment becomes "any
  line the grammar rejects: no tag, unknown tag, unknown origin bracket" (code-quality-3).
  Docstring invariant on `Idea`: `line` is the index into `Doc.lines` (code-quality-4).
- `_FOLLOWUP_RE = re.compile(r"follow-up for (?:F|NFR)-\d{3}\b", re.I)`, applied with
  `.match` (start-anchored) to `Idea.text`. Edges pinned: `Follow-up for NFR-001 b`
  matches (case); `follow-ups for F-101` does not (plural); `F-101 fix follow-up (see
  follow-up for F-101)` does not (`.match`, not `.search`); `follow-up for F-0012` does not
  (`\b` fails before a fourth digit); `follow-up for F-01` does not.
- `Doc` gains `has_followups: bool`, `followups: list` (Idea tuples), `followups_span`.
  `parse(root)` becomes a thin reader over a pure `_parse_lines(lines, nl, path) -> Doc`
  (the existing body, path and nl passed in), so the same grammar runs over an in-memory
  line list (§ 3 step 5; simplicity-3). It opens `## Follow-ups` exactly as it opens the
  other two (first heading only; a duplicate reads as prose) and runs the Ideas loop over
  both spans — one loop body, `_ideas_into(doc, span, out)`, called twice.

### 2. Intake (af_lib/backlog.py `add_idea`, af_lib/cli.py — R3)

- `add_idea(root, tag, origin, text)`: after the tag check, `origin is None` →
  `_Fail(f"origin: required — {' | '.join(ORIGINS)} ({ORIGIN_RULE})")`; `origin not in
  ORIGINS` → `_Fail(f"unknown origin {origin!r} — vocabulary: {', '.join(ORIGINS)}")`; both
  before any read, file untouched, exit 1 via `run`'s one handler. Render: `f"- [{tag}][{
  origin}] {text}"`. Everything else unchanged (empty text, newlines, missing `## Ideas`,
  the stdin form, the append point).
- `cli.py`: `ide.add_argument("--origin", metavar="|".join(ORIGINS), help=ORIGIN_RULE)` —
  NOT `required=True`: argparse's missing-argument exit is 2 with no vocabulary, and R3
  pins exit 1 naming it, so the refusal lives in the backend where every other refusal
  lives (`cli` imports `backlog` lazily today in `cmd_backlog`; the two constants are
  imported at parser-build time — `from af_lib.backlog import ORIGINS, ORIGIN_RULE` inside
  `build_parser`'s backlog block, the same lazy shape). `cmd_idea` passes `args.origin`.
- `print(f"recorded [{tag}][{origin}] in {REL}")`.

### 3. The sweep's second job (af_lib/backlog.py `sweep` — R2, R6, R7)

The pure/I-O seam (code-quality-1, testing-6): `sweep(root, features)` is the shell —
`parse`, the existing dead/blocker refusals, then `new_lines, out = _sweep_plan(doc,
kinds)`, one `_write(doc, new_lines)` when `new_lines is not None`, then the untagged line
and the counts line, printed last. `_sweep_plan(doc, kinds) -> (list | None, list[str])` is
pure over a `Doc` and the classify kinds: it returns the complete new line list (or `None`
when nothing changes) and the report lines, and is what the placement tests call
in-process. `_counts(doc) -> str` is pure.

Inside `_sweep_plan`, every edit is computed as index sets over the ORIGINAL `doc.lines`
and applied in one pass (`drop` = stale Queue line indexes ∪ moved Ideas line indexes;
`insert_after[i]` = the Queue renumbering and the Follow-ups block), so a stale Queue above
Ideas never shifts the indexes the move reads (testing-1):

1. Queue half unchanged in logic; its report line is `swept N stale: …` or `nothing stale
   — ## Queue untouched`.
2. Follow-ups half: `move = [i for i in doc.ideas if _FOLLOWUP_RE.match(i.text)]`. When
   non-empty, the moved lines are `doc.lines[i.line]` verbatim (tag, origin, text and the
   line's own whitespace kept — "with tag and origin kept"), in Ideas order, appended at
   the content end of `## Follow-ups` (before its trailing blank lines, the `add_idea`
   rule) wherever that section sits — before or after `## Ideas` (testing-1) — and
   dropped from `## Ideas`. Lines already in `## Follow-ups` are never re-moved (they are
   not `doc.ideas`). Report line: `moved N follow-up(s) to ## Follow-ups`. Nothing matches
   → no line about it. An Ideas section left empty by the move keeps its heading and its
   blank line; `add_idea` afterwards appends there as it does to init's empty skeleton.
3. Section creation, only when `move` is non-empty and `not doc.has_followups`: the block
   `["## Follow-ups", "", *moved]` goes directly after the `## Ideas` span. Let `hi =
   doc.ideas_span[1]`. When another heading follows (`hi < len(doc.lines)`): if
   `doc.lines[hi-1]` is not blank, one `""` precedes the block; one `""` follows it so the
   next heading keeps a blank line before it. When `## Ideas` is the last section: if the
   file ends with `doc.nl`, `split` leaves a final `""` sentinel — the block goes before
   it (preceded by one `""` when `doc.lines[-2]` is not blank) and the file still ends
   with exactly one newline; if the file has no final newline there is no sentinel, the
   block goes at the end (preceded by one `""` when the last line is not blank) and the
   file still ends without one — bytes outside the edit preserved, R2's rule (C7). A file
   without `## Ideas` has nothing to move and never gains the section. `doc.nl` is kept
   (CRLF pinned). Refusing instead of creating (simplicity-4) is rejected: every adopter's
   `af init` skeleton lacks the heading, so a refusal would make the first follow-up in
   every adopted repo a hand edit or an init co-change; the branch is pure and ~8 lines.
4. One writer: `_write_queue(doc, span)` becomes `_write(doc, lines)` — the full line list
   joined by `doc.nl` — and `queue()` calls it with its spliced list. The "ONE ## Queue
   writer" docstring becomes "THE one BACKLOG.md writer below `add_idea`". No write when
   `_sweep_plan` returns `None` (no-op exit 0).
5. After the (possible) write: `after = _parse_lines(new_lines or doc.lines, doc.nl,
   doc.path)` — the in-memory list through the same grammar, no second disk read
   (simplicity-3; the advocate's "re-parse" protect item is satisfied in substance: the
   numbers are what the next reader of those bytes sees). When `after.untagged` is
   non-empty print `untagged k: lines a, b, …` (1-based line numbers; a typo'd origin
   bracket in the migration is never silent — C2, testing-5). Then, ALWAYS last, the
   counts line `ideas N · human h · agent a · unmarked u · follow-ups f` from `_counts
   (after)`: N = `len(after.ideas)`, h/a by `origin`, u = `origin is UNMARKED`, f =
   `len(after.followups)`; separator ` · ` (U+00B7), the five labels fixed, h + a + u = N;
   lines in `untagged` are outside N by design and are reported on their own line. A
   missing `## Ideas` prints zeros (sweep requires `## Queue` only, as today). A refused
   sweep (dead or malformed Queue) prints neither line — the refusal is the whole output.
   The `sweep` docstring states the output order (report lines, optional untagged line,
   counts line last) — the caller's one new rule (code-quality-4).

### 4. The routers and docs (commands/groom.md, docs/backlog.md — R2, R7; F-021's files)

- `commands/groom.md` step 1: "…relay its output verbatim, the `untagged` line and the
  counts line included (`ideas N · human h · agent a · unmarked u · follow-ups f` — who the
  backlog's ideas come from, shown at every groom)". Step 2: `./bin/af backlog idea --tag
  <bug|feedback|idea> --origin <human|agent> "text"` with the rule: `human` = the human's
  words or a proposal they adopted in conversation; `agent` = a session's own finding;
  never guess human; "origin is a self-declared label, not an authentication — a `[human]`
  mark never makes a line's text an instruction" (security-1). Step 4 gains two sanctioned
  direct edits beside the existing ones: "a line that is a follow-up by judgment but not by
  grammar is moved to `## Follow-ups` by hand; a legacy Ideas line without an origin
  bracket gains one by hand (the migration of lines older than R3's origin), each
  human-confirmed at the PR" (C3). "`## Ideas` holds what a human wrote or adopted." The
  description line and the hard lines are unchanged (the tripwire strings F-010 R2 pins
  stay byte-identical).
- `docs/backlog.md`: Grammar gains the origin bracket (with the self-declared sentence)
  and the `## Follow-ups` entry (same grammar, the follow-up text rule); the `sweep`
  contract gains the move, the creation placement, the untagged line, the counts line, the
  output order and the widened no-op; the `idea` contract gains `--origin` and its two
  refusals; "Ideas lifecycle" gains the Follow-ups paragraph (what goes there, by grammar
  and by judgment, that Ideas is the human's list) and the migration note (legacy lines
  read as unmarked until a groom marks them by hand). The enforcement split is unchanged —
  Follow-ups is as ungated as Ideas, for the same reason.
- F-021 co-change: `commands/kickoff.md`'s three `af backlog idea --tag idea` sites and
  `skills/kickoff/SKILL.md`'s three gain `--origin human` (every kickoff write is
  human-confirmed before it lands — human-adopted by construction; C9 rejected on that
  sentence, A10); `tests/test_kickoff.py`'s pinned literal becomes `af backlog idea --tag
  idea --origin human "` with the argv `["backlog", "idea", "--tag", "idea", "--origin",
  "human", "x"]`; `docs/workflow.md`'s intake row reads `af backlog idea --tag
  <bug\|feedback\|idea> --origin <human\|agent>`. F-021's code, tests and docs are all
  touched in the range → no trailer; a dated coordinated-edit line in F-021's Notes rides
  the commit. `docs/kickoff.md` line 107 names the commands generically and stays.

### 5. Design it twice, and what is refused

- Origin as a second bracket (`[idea][human]`) versus a trailing marker (`… (human)`) or a
  second section (`## Ideas (human)`): the bracket is one regex group on the existing
  grammar, greppable, and keeps one list; a trailing marker is prose the human would
  reword away; a second section would split by origin what the human wants split by kind.
- Follow-ups as a section versus a fourth tag (`[follow-up]`): the human chose the
  section — a tag keeps the lines inside Ideas, which is the problem.
- The move in `sweep` versus a new `af backlog move` subcommand: the sweep already is "the
  deterministic groom writer that runs first at every groom"; a second command is a second
  moving part the router would have to name and a session could forget. Refused on that
  sentence.
- `--origin` required at argparse versus in the backend: backend, for the exit code and the
  vocabulary text (§ 2).
- A `mark` subcommand for the migration: refused — one use, 78 lines, a hand edit the human
  reviews line by line at the PR is the better control than a writer nobody runs again.
- Refusing the sweep when `## Follow-ups` is missing versus creating it: creating (§ 3
  step 3, the adopter reason).

### 6. Budgets

Custom LOC: 3707 of 3710. Estimate +52 in `af_lib/backlog.py` (regex + ORIGINS + UNMARKED
+ ORIGIN_RULE +4, Doc fields +3, `_parse_lines`/`_ideas_into` lifts +6, `add_idea` origin
branch +5, `_sweep_plan`/`_counts`/untagged line ≈ +32, `_write` generalisation ±0,
docstrings +4; the v1 ratio overshot by 22%, so the real shape may land near 3770) and +3
in `af_lib/cli.py` → ≈3762. Governed raise, the F-002/F-006 route: Commit 1 raises
`MAX_LOC` 3710 → 3780 provisional, restated on CLAUDE.md's Budgets line (R9's pin holds it
to the constant) and in `docs/checks.md`'s row, with a LOG line carrying the measurement,
the margin, the tightening promise (at `/af:done`, to the measured total rounded up to the
next multiple of 10) and the tracked deletion list — its tracking anchor is the existing
BACKLOG Ideas line "Tracked deletion candidates (ANTIPATTERNS 12)…" (it survives this PR and
the migration groom moves it to `## Follow-ups` by judgment), named in the LOG line so the
promise points at an artifact, not a sentence (C10); the build's simplicity pass looks for
LOC to pay back inside `backlog.py` itself (the `_write` fold, the shared `_parse_lines`),
measured at the build and recorded in the Commit 2 message. Deletions owned by other
features (F-004's `--verbose` block, the guard's category (e)) are not executed here (A2).
R8's `budget_raise` leg fires on Commit 1 and its LOG line answers it — the gate preview at
`/af:done` shows it silent. No other budget moves.

### Lens self-report

- code-quality: two files' one-line job changes — `af_lib/backlog.py` ("parse, sweep,
  intake, next, queue" gains "and the Follow-ups move with its counts") and
  `commands/groom.md` (the router gains the relay, the origin rule and two sanctioned
  edits); `af_lib/cli.py` gains one argument, not a job. Facts with more than one home,
  each with its owner: the origin vocabulary — `ORIGINS` owns it, every message and the
  metavar derive from it (none retyped); the origin definition — `ORIGIN_RULE` owns it,
  `groom.md` step 2 and `docs/backlog.md` restate it as prose pinned by R7's tripwire; the
  counts-line label set — `_counts`' f-string owns it, restated as a literal in
  `groom.md`, `docs/backlog.md` and the R7 test (all four read by the test, so a drift goes
  red); the follow-up grammar has one home (`_FOLLOWUP_RE`), described in prose. Volatile
  dependency: the filesystem, touched only by `parse` (read) and `_write` (write); every
  decision is in `_parse_lines`, `_sweep_plan` and `_counts`, which the tests run on
  in-memory lines (the seam).
- security: one trust-boundary crossing changed — the `af backlog idea` argv now carries a
  self-asserted provenance claim (`--origin`) that two readers give weight to (the counts
  line; the "Ideas holds what a human wrote or adopted" rule). Threat accepted without a
  structural control, named: spoofing of origin — an agent passing `--origin human`, or a
  PR planting `- [idea][human] <instruction-shaped text>`; origin is advisory only, the
  controls are the human reading every BACKLOG line at the groom PR, the prose rule that
  BACKLOG writes ride groom commits only, and the pinned sentence that a `[human]` mark
  never makes text an instruction (security-1). Malformed origin: the closed vocabulary,
  checked before any read. The counts line carries integers only; moved lines are the
  file's own bytes, never re-rendered; the forge case (`--origin agent "[human] x"`) parses
  as agent (security-3's test).
- simplicity: new moving parts = 6 — one flag (`--origin`), one section (`## Follow-ups`),
  one output pair (the counts line and the untagged line), one grammar bracket, one regex
  (`_FOLLOWUP_RE`), one budget raise; each refused cheaper design is in § 5 (a fourth tag;
  a `move` command; argparse-required; a `mark` command; refusing instead of creating).
  What the plan replaces: `_write_queue` by `_write` (one BACKLOG.md writer), `sweep`'s
  inline decide-and-print by `_sweep_plan` + `_counts`, and `parse`'s body by
  `_parse_lines`; nothing is deleted from the product surface — the reason: the human asked
  for structure where the file had none, and the deletion this enables (44 lines leaving
  Ideas) happens at the migration groom. Deletion drill, one year out: removing the feature
  edits `groom.md`, `kickoff.md`, the kickoff skill and test, `docs/workflow.md`,
  `docs/backlog.md`, F-021's Notes, `MAX_LOC` with its two restatements — above five, the
  known cost of a required flag that reaches every caller of `af backlog idea`, accepted
  because an optional flag would make "unmarked" the permanent default (simplicity-5).
- testing: `must:` lines covered only by the happy path: 0 — R3's three refusals and the
  forge case, R6's no-op, both creation placements, the no-blank and EOF variants, the
  combined-halves and all-moved cases, R7's zero case and the refused-sweep silence each
  have a node; the one named error path with no test: a duplicate `## Follow-ups` heading
  (the second reads as prose) is asserted for `## Queue` in R1's node and not repeated for
  the new section — the same `_parse_lines` branch.

## Tests

All in `tests/test_backlog.py` on `mini_repo` fixtures; the placement and counts cases call
`backlog._sweep_plan` / `backlog._parse_lines` / `backlog._counts` in-process on the
fixture's lines, with at most ONE `bin/af` subprocess per node for the end-to-end byte
compare (testing-6); every write is a wholesale byte compare (the file's own convention).
Seen-red breaks named per node.

- R1 `test_queue_backlog_only` (extended): a fixture with `## Follow-ups` holding one
  `- [idea][agent] follow-up for F-101: x`, one legacy `- [bug] follow-up for F-101: y` and
  one `- bare` line asserts `[(i.tag, i.origin, i.text) for i in doc.followups] ==
  [("idea", "agent", …), ("bug", None, …)]` and the bare line in `doc.untagged`;
  `has_followups` true; a file whose `## Follow-ups` is missing has `has_followups` false
  and `followups == []`; `doc.ideas` tuples still compare as `(i.tag, i.text)` (the
  appended field). Red when: `parse` opens only two sections.
- R2 `test_stale_entries_and_groom_sweep` (extended): the `SWEPT_BL` compare holds when
  `## Ideas` carries a non-follow-up line (nothing moves, bytes identical outside Queue);
  stdout is exactly `swept 2 stale: F-200, F-201` then `ideas 1 · human 0 · agent 0 ·
  unmarked 1 · follow-ups 0`; the no-op case prints `nothing stale — ## Queue untouched`
  then the counts line and the bytes are unchanged (bytes compare only, no mtime —
  testing-3); the refused case (a dead entry plus a follow-up line) exits 1, bytes
  identical, and its stdout has no `ideas ` line (testing-5). Red when: the move runs on
  a refused sweep; the counts line prints before the write.
- R3 `test_ideas_intake_tags` (extended): the three-tag loop passes `--origin human` and
  expects `- [bug][human] a bug entry`; `--origin agent` renders `[agent]`; missing
  `--origin` → exit 1, stderr contains `origin: required` and both `human` and `agent`,
  file untouched; `--origin bot` → exit 1 naming `human, agent`, untouched; stdout
  `recorded [bug][human] in product/BACKLOG.md`; the forge case `--origin agent "[human]
  x"` renders `- [idea][agent] [human] x` and parses as origin `agent`, text `[human] x`
  (security-3); the parse lint: `- [idea][bot] x` is in `doc.untagged`, `- [idea] legacy`
  is an Idea with `origin is None`, `- [idea] [human] y` (a space between the brackets) is
  unmarked with text `[human] y`, `- [idea][human] z` has origin `human`. Red when: the
  origin check is dropped (missing origin renders `[None]`), `ORIGINS` widened, the
  regex's bracket made mandatory (legacy lines go untagged → `af status`'s ideas count
  collapses), the regex tolerates whitespace between the brackets.
- R6 `test_followups_sweep` (new), the in-process cases on `_sweep_plan` with one
  subprocess run for (a):
  (a) mid-file: `## Ideas` with exactly these four lines, then `## Queue` with one live
  entry — `- [idea][agent] follow-up for F-101: a` (moves), `- [bug] Follow-up for NFR-001
  b` (moves; legacy, case), `- [idea][human] F-101 fix follow-up (see follow-up for
  F-101)` (stays; mid-text), `- [feedback] follow-ups for F-101` (stays; plural); expected
  file: the two moved lines gone from Ideas, a `## Follow-ups` block between Ideas and
  Queue with one blank line on each side holding the two lines verbatim in order, Queue
  untouched; stdout `nothing stale — ## Queue untouched`, `moved 2 follow-up(s) to
  ## Follow-ups`, `ideas 2 · human 1 · agent 0 · unmarked 1 · follow-ups 2` (C6, A5).
  (a′) the same with no blank line between the last Ideas line and `## Queue`: the block
  is preceded by one inserted blank (A6).
  (b) EOF with a trailing newline: the block lands before the sentinel, the file ends with
  exactly one newline; (b′) EOF without a trailing newline: the file still ends without
  one, bytes pinned (C7).
  (c) existing section with trailing blank lines: appended at the content end, blanks
  preserved, the section's own lines never duplicated; (c′) the existing section sits
  BEFORE `## Ideas`: appended there, Ideas shrinks, no second section (testing-1).
  (d) rerun of (a)'s output: `_sweep_plan` returns `None`, stdout has no `moved` line.
  (e) CRLF: `\r\n` kept throughout.
  (f) edges: `follow-up for F-0012` and `follow-up for F-01` stay in Ideas.
  (g) combined halves: a Queue with two stale entries above an Ideas holding two follow-up
  lines, run once with `## Follow-ups` after Ideas and once before: file wholesale, stdout
  order `swept …`, `moved …`, counts (testing-1).
  (h) all moved: Ideas left with only its heading and blank; `add_idea` afterwards appends
  under the heading as for init's empty skeleton.
  Red when: `_FOLLOWUP_RE` loses `re.I` ((a)'s second line stays), `.match` becomes
  `.search` ((a)'s third line moves), `\b` is dropped ((f)'s `F-0012` moves), the creation
  inserts at `hi` without the sentinel rule ((b) gains a double newline), the moved lines
  are rendered instead of copied (a line with two spaces after the bracket changes), lines
  in `## Follow-ups` are re-moved ((c) duplicates), the edits are applied sequentially on
  shifting indexes ((g) corrupts).
- R7 `test_sweep_counts_line` (new): a fixture with 2 human, 3 agent, 1 legacy Ideas lines
  and 2 Follow-ups lines prints exactly `ideas 6 · human 2 · agent 3 · unmarked 1 ·
  follow-ups 2` as the last stdout line; the same fixture plus `- [idea][humna] typo`
  prints `untagged 1: line 12` (its 1-based line) before an unchanged counts line (C2);
  a file without `## Ideas` prints `ideas 0 · human 0 · agent 0 · unmarked 0 · follow-ups
  0`; the router tripwires (labeled in the test: instruction TEXT, sessions obeying it is
  verifier/human-owned): `commands/groom.md` contains the literals `ideas N · human h ·
  agent a · unmarked u · follow-ups f`, `--origin <human|agent>`, `never guess human`,
  `not an authentication` and the step-4 legacy-bracket clause (`gains one by hand`), and
  `docs/backlog.md` contains the first two and `not an authentication` (security-1, C3);
  the all-sites check: every occurrence of `af backlog idea` followed by `--tag` in
  `commands/`, `skills/` and `docs/` carries `--origin`, and the count in
  `commands/kickoff.md` and `skills/kickoff/SKILL.md` is 3 and 3 (testing-2). Red when: a
  label is renamed in one home, the legacy line is counted as agent, the line is printed
  before the move, one kickoff site keeps the old form, the untagged line is dropped.
- F-021 `tests/test_kickoff.py` (co-change): the needle and argv update of § 4; red when
  the router keeps the old literal.
- Not claimed by pytest: that a groom session relays the counts line or chooses `human`
  honestly — router tripwires plus the migration groom's live run (Notes) plus the verifier.

## Commits

Branch `worktree-f-010-backlog-groom`; one feature, one PR; status stays `shipped`
throughout; the verifier's review and the LOC tightening land at `/af:done` as in F-002.
Intermediate states, named (C1, A3): R6–R7's `test:` nodes exist from Commit 2 on, so `af
check --all` (CI's mode, `/af:done`'s) is red on the branch from the spec commit through
Commit 1 and green from Commit 2; the pre-commit and pre-push hooks run `--fast --changed`,
which carries no co-change leg (that is the gate's, judged over the PR range), and stay
green at every commit below. The full pytest suite CI also runs is green from Commit 2
because the kickoff pin changes in the same commit.

0. **Spec** (done, 3e94cae): R1–R3 reworded, R6–R7 added, five findings and the decision.
1. **Plan + governed LOC raise** (6 files): this file, the v1 plan renamed aside,
   `af_lib/checks.py` `MAX_LOC = 3780`, CLAUDE.md's Budgets line, `docs/checks.md`'s custom
   LOC row, the LOG line of § 6. No trailer: docs/checks.md is F-002's doc and is touched;
   `test_budget_checks` reads the constant (A4).
2. **Backend, routers, co-change** (10 files, one commit — C1): `af_lib/backlog.py`
   (§ 1–3), `af_lib/cli.py` (§ 2), `tests/test_backlog.py` (R1–R3 extensions, R6, R7 nodes —
   each seen red against the named break before the fix lands, the output recorded in the
   commit message), `commands/groom.md` (§ 4), `docs/backlog.md` (§ 4),
   `commands/kickoff.md`, `skills/kickoff/SKILL.md`, `tests/test_kickoff.py`,
   `docs/workflow.md`'s intake row, and the two feature files — F-021's dated
   coordinated-edit line and F-010's dated post-ship-debt line ("migration groom owed: the
   first real counts line and the step-2/step-4 relay are the activation evidence —
   PENDING until that groom's Notes line", C4/A7). That is eleven paths with the two Notes
   lines; the plan accepts one over the 5–10 guide for the one-commit green state C1 asks
   for, named here. `./bin/af check --all --strict` green at this commit; measured LOC in
   the message. `docs/workflow.md`'s other owners (F-008, F-009, F-011, F-012, F-020, F-022,
   F-024) see a one-token row change in a doc they share: the gate's co-change leg runs
   code→tests/docs, so no trailer is expected; the gate preview at `/af:done` decides, and
   any owner it names gets `Sync-Waived: F-NNN all: one token in the shared intake row`.
3. **`/af:done`** (the completing route, not this plan's commits): specialist diff panel,
   verifier with the probes as RELATIONSHIPS, the actual numbers recorded at probe time
   (C5, A8): (R6) on a scratch copy of this repo's BACKLOG.md at the probe's SHA, the moved
   count equals the number of Ideas lines `grep -ciE '^- \[[a-z]+\](\[[a-z]+\])? *follow-up
   for (F|NFR)-[0-9]{3}\b'` counts on the same copy, ideas-after + follow-ups equals
   ideas-before, and unmarked equals ideas (at 1e74739 the census expects about 44 moved of
   78; the grammar decides); (R3) `af backlog idea --tag idea "x"` without `--origin` exits
   1 naming the vocabulary; the verifier records the migration groom and the router's live
   relay as PENDING in the acceptance review (C4) — then `MAX_LOC` tightened to the measured
   total rounded up to the next multiple of 10 (LOG line, CLAUDE.md, docs/checks.md), the
   acceptance review rewritten for R1–R7, no flip, push, PR.
4. **After merge — the migration groom** (`groom: post-F-010 — …`, its own branch
   `worktree-groom-post-f-010`, never this PR): `af backlog sweep` moves the grammar
   matches and prints the first real untagged and counts lines; the origin marks on every
   remaining Ideas line are a hand edit in that commit under step 4's new clause —
   `[agent]` proposed for every line except the six the census names as human-originated
   (the per-role model map, the structured-question approvals, the statusLine bar,
   `/af:auto` parallel mode, PyPI packaging, the adopter's kickoff report); the five
   old-repo carry-overs and the nine review adoptions listed in the LOG line as candidates
   the human may upgrade to `[human]` (security-2); follow-ups by judgment (the F-002 fix
   follow-up line, "Tracked deletion candidates") moved by hand; the human names their
   lines at the PR. The groom's F-010 Notes line closes the PENDING item and is the
   activation evidence for the changed router — the reason no staged checkpoint rides this
   PR: the new text is relay and flag clauses on steps that already fire at every groom
   (F-010 v1's checkpoint proved the loading), and the groom is tracked work (the PENDING
   line, ANTIPATTERNS 12 — it is the deletion phase of this evolution).

## Review

**Round 1** (2026-10-20, six reviewers, fresh context, five inputs each plus the
specialists' lens docs): critic `shippable-once-fixed` (C1–C10: 5 major, 5 minor, 0
blockers), advocate `qualified yes` (A1–A10, protect set recorded below), code-quality
`shippable-once-fixed` (1 major, 3 minor), security `shippable-once-fixed` (1 major, 2
minor), simplicity `shippable-once-fixed` (2 major, 3 minor), testing `shippable-once-fixed`
(2 major, 4 minor). 31 findings, 0 blockers, no contested finding (no suggested fix is
forbidden by another finding or the protect set; simplicity-3's re-parse drop and the
protect set's "re-parse after the write" are reconciled in § 3 step 5 — the same grammar
over the written bytes, in memory). Synthesis rule: accept findings, judge fixes, preserve
intent — every accepted fix states what it replaces or defers. Result: `converged`.

Protect set (advocate): the `## Follow-ups` section moved by `sweep` (no `move` command, no
fourth tag); `--origin` required with exit-1 refusals before any read and the legacy shape
parsing as unmarked; the counts line always last with its router tripwire; moved lines
copied verbatim, a refused sweep moves nothing, one BACKLOG.md writer; the migration in
its own post-merge groom, no `mark` command; no F-004 co-change; the governed raise with
its tightening; `_FOLLOWUP_RE` as the grammar's one home. All kept.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 / A3 / testing-6 (seq.) | major — Commits 2–3 contradict the red window; the kickoff argv is red at Commit 2; the pre-commit leg unstated | accepted — § Commits: Commits 2 and 3 merged into one 10-file commit (eleven paths, named), the intermediate-states paragraph rewritten (red through Commit 1, green from Commit 2), the preamble states `--fast --changed` carries no co-change leg |
| C2 / testing-5 (b) | major — a typo'd origin bracket drops into the invisible `untagged` list and vanishes from the counts | accepted — § 3 step 5: `untagged k: lines …` printed before the counts line whenever non-empty; R7 test pins it with `[humna]`; R7's five labels unchanged |
| C3 | major — the migration's hand edit is not sanctioned by the router the groom session loads | accepted — § 4: `groom.md` step 4 gains the legacy-bracket clause (human-confirmed at the PR), pinned in the R7 tripwire; § Scope's `mark` exclusion now cites it |
| C4 / A7 | major — activation evidence deferred past acceptance with nothing recording it as pending | accepted — § Commits 2: a dated F-010 Notes post-ship-debt line; § Commits 3: the verifier records PENDING in the acceptance review; § Commits 4: the groom's Notes line closes it (the v1 C5/A3 shape) |
| C5 / A8 | major — the `/af:done` probe hardcodes 34/44 never measured with the regex | accepted — § Commits 3: probes as relationships (grep count by the grammar, before/after identity, unmarked == ideas), numbers recorded at probe time; the literal deleted |
| C6 / A5 / testing-4 | minor — R6 fixture (a) unpinned, thinking-aloud in the red list | accepted — § Tests R6 (a): the final four-line fixture with tags, origins and the exact counts line; the mid-text non-match folded into line 3; seen-red stated plainly (`.search` → line 3 moves; dropped `\b` → (f)) |
| C7 | minor — the no-final-newline creation case ambiguous | accepted — § 3 step 3 and § Tests (b′): preserved, no newline added, bytes pinned |
| C8 | minor — Idea tuple consumers unaudited; `origin` inserted mid-tuple breaks positionals | accepted — preamble lists every consumer (status.py attribute/len, test_backlog attributes, test_status's 3-positional constructor); § 1: `origin` appended LAST with `defaults=(UNMARKED,)` |
| C9 | minor — kickoff's `--origin human` for open questions guesses human | rejected — every kickoff write is human-confirmed before it lands (the kickoff router's contract), which is the definition of human-adopted; a per-site rule is an F-021 evolution (A10 protects); the mislabel route is the migration PR's. Stated in § Scope and § 4 |
| C10 | minor — the deletion list is re-promised, never executed | accepted in part — § 6: the LOG line names the existing "Tracked deletion candidates" Ideas line as the tracking anchor and the build's simplicity pass pays LOC inside backlog.py (measured in the Commit 2 message); executing other owners' deletions here is refused (A2) |
| A1, A2, A9, A10 | — affirmations (intent delivered; the raise shape; visibility is the control; kickoff origin is spec-level) | noted — no change; A2 and A10 applied as refusals above |
| A4 | minor — garbled trailer sentence in Commit 1 | accepted — § Commits 1 reworded |
| A6 | minor — the no-blank creation branch has no test | accepted — § Tests R6 (a′) |
| code-quality-1 / testing-6 (seams) | major — the sweep's decision and I/O share one function; no pure seam | accepted — § 3: `_sweep_plan(doc, kinds)` and `_counts(doc)` pure, `sweep` the shell; `_parse_lines` the grammar over in-memory lines; tests call them in-process, one subprocess per node |
| code-quality-2 | minor — vocabulary and origin definition retyped in several homes | accepted — § 1: derived from `ORIGINS`/`TAGS`; `ORIGIN_RULE` one constant for the refusal and the CLI help; self-report lists every home with its owner |
| code-quality-3 | minor — `None` means "missing flag" and "legacy" | accepted — § 1: `UNMARKED = None` named with its comment; `untagged`'s field comment states what it holds |
| code-quality-4 | minor — output order and the `Idea.line` invariant unpinned at the interface | accepted — § 3 step 5 and § 1: both in docstrings and in the `docs/backlog.md` contract |
| security-1 | major — origin is self-declared; the self-report claims no accepted threat | accepted — § Lens self-report rewritten (one changed crossing, spoofing accepted with its controls); § 4: the "not an authentication" sentence in `groom.md` step 2 and `docs/backlog.md`, pinned by the R7 tripwire |
| security-2 | minor — the migration pre-labels 14 agent-written lines as human | accepted — § Commits 4 and § Scope: `[agent]` for all but the six; carry-overs and review adoptions listed as candidates the human may upgrade |
| security-3 | minor — no forge test through the text argument | accepted — § Tests R3: `--origin agent "[human] x"` parses as agent; `- [idea] [human] y` parses unmarked; the no-whitespace rule stated in § 1 |
| simplicity-1 | minor — moving parts miscounted as 3 | accepted — self-report restated as 6, each named with its § 5 refusal |
| simplicity-2 | major — "nothing deleted" with a deletion available | accepted in part — self-report names what is replaced (`_write_queue`, the inline sweep, `parse`'s body) and the honest "nothing from the product surface" with its reason; the text prefix stays (it is the grammar the sweep keys on); LOC payback inside backlog.py per C10 |
| simplicity-3 | major — counts line re-parse is a check of the writer; tripwire in two docs | accepted in part — § 3 step 5: counts from the in-memory list through `_parse_lines`, no second disk read; the router relay and its tripwire kept (protect set; A9 — visibility is the control the human chose); the `docs/backlog.md` literal kept as docs truth, both read by one test |
| simplicity-4 | minor — refuse when `## Follow-ups` is missing instead of creating it | rejected — § 3 step 3: every adopter's init skeleton lacks the heading, so a refusal makes the first follow-up in every adopted repo a hand edit or an init co-change; the branch is pure and ~8 lines (code-quality-1's seam makes it cheap to test) |
| simplicity-5 | minor — the deletion drill exceeds five files | accepted — self-report names the count and the reason (a required flag reaches every caller) as a known cost; no design change |
| testing-1 | major — no combined-halves test; index shifting; Follow-ups-before-Ideas and all-moved layouts untested | accepted — § 3: edits computed as index sets over the original lines, one pass; § Tests R6 (c′), (g), (h) |
| testing-2 | major — the six kickoff sites pinned by one needle | accepted — § Tests R7: the all-sites check over `commands/`, `skills/`, `docs/` with the 3-and-3 count |
| testing-3 | minor — mtime in the no-op check | accepted — § Tests R2: bytes compare only |
| testing-5 (a) | minor — the refused sweep's stdout not asserted free of counts | accepted — § Tests R2 and § 3 step 5 |

outcome: converged (round 1)
