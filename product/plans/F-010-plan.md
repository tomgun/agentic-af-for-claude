# Plan: F-010 — Backlog & groom

Feature: `product/features/F-010-backlog-groom.md` (R1–R5, evolved 2026-08-25:
honest test split, `af backlog` backend, /af:build consumption deferred to
F-012; R2/R4 reworded post-panel — see ## Review C1/C7/C8). Founding context:
Phase 3 §"Backlog — conflict-tolerant by design" + §"Monorepo support —
areas, not machinery". First mandatory in-repo /af:plan use per the F-009
self-hosting ratchet.

REVISION 1 (post round-1 panel): writer-set contradiction resolved via spec
reword (C1), malformed-line refusal pinned (C2), commit sequencing fixed
(C3), status health surfacing designed in (C4), first real groom run tracked
(C5/A3), Ideas removal path pinned (C6), R4 reword + test rename (C7/C8),
gate-scope answer stated (C9), checkpoint fixture pinned (C10).

## Goal

BACKLOG.md becomes machine-parsed and conflict-tolerant: a deterministic
`af backlog` backend (parse, stale classification, sweep, tagged-idea intake,
next, area grouping) owned by pytest; a thin `/af:groom` router owning the
session flow (sweep, intake, ordering judgment) whose firing is
checkpoint-proven; docs owning the format truth. Feature PRs never edit
BACKLOG.md — including this one: the real BACKLOG.md is untouched in this PR;
the first real in-repo groom run happens post-ship in its own groom commit
(tracked — see Commits).

## Scope (= F-010 requirements)

R1 deterministic parse + stale/dead classification · R2 backend-owned sweep,
groom-commit-only write discipline (tripwires) · R3 tagged Ideas intake · R4
`af backlog next` (the deterministic half F-012 consumes) · R5 area grouping
shared by status/backlog. BACKLOG health (dead/malformed) surfaces fail-soft
in `af status` — designed in §status.py, not merely claimed (C4).

NOT in scope: /af:build (F-012 owns consuming `next`); /af:done (F-011);
BACKLOG checks inside `af check` (deliberate — a gated BACKLOG would make
every feature PR conflict-prone again, defeating the feature's reason to
exist; health surfaces fail-soft in `af status` and blocking inside
`af backlog` exit codes, stated in docs, not silent); queue-reorder machinery
(ordering is groom-session judgment via direct edit in groom commits — a
reorder backend would be machinery compensating for judgment); GitHub-issue
intake (founding plan: deferred); epic-breakdown tooling (`parent:` exists
per F-001; groom uses it as-is).

## Design

### af_lib/backlog.py — single parser, ~180 counter-LOC

- Queue grammar pinned (moved from status.py, ONE parser): `N. F-NNN — title`
  (also `NFR-NNN`); Ideas grammar: `- [tag] text`, tag ∈ {bug, feedback,
  idea}.
- `parse(root)` → doc object: ordered queue entries (number, id, title,
  line index), ideas entries (tag, text), structural findings (missing
  `## Queue`/`## Ideas` section — distinct from empty, drift visible;
  malformed queue lines — any non-blank, non-entry line inside `## Queue`;
  untagged ideas lines). Fail-soft data, never raises on content.
- `classify(doc, features)` → per queue entry: `live` (feature exists,
  status backlog) | `stale` (feature exists, status ≠ backlog) | `dead`
  (no such feature id — an error finding per R1: dead references corrode).
- `sweep(root, features)` → rewrites ONLY the `## Queue` section: stale
  entries dropped, survivors renumbered 1..n, blank lines inside the section
  preserved verbatim; everything else byte-identical; newline style and
  trailing-newline presence preserved end-to-end (F-008 evolve mechanics
  precedent); nothing stale → no-op exit 0 with "nothing stale"; any `dead`
  entry OR any malformed line → exit 1 naming it, file untouched (C2:
  nothing unparseable is ever rewritten around — a typo'd ID or mangled line
  must be fixed by the groomer, never silently dropped).
- `add_idea(root, tag, text)` → appends `- [tag] text` at the end of
  `## Ideas`; unknown tag exit 1 listing the vocabulary; missing `## Ideas`
  section exit 1 — intake never restructures the file (F-008 C3 precedent);
  byte-identical elsewhere, same newline preservation; empty/whitespace text
  refused exit 1.
- `next_entry(root, features, area=None)` → the top `live` entry, skipping
  `stale` ones; with `area`, the top live entry whose feature's `area:`
  matches. Any `dead` entry at or above the answer → exit 1 naming it
  (returning a result past a typo would hide it). Empty queue / no live
  entry / no live entry in area → exit 1 with an actionable message naming
  which case. `area:` is already schema-valid and parsed (F-001 shipped
  `spec.py` support; no spec.py change in this plan).
- `group_by_area(features)` → {area-or-"(no area)": [features]}, the one
  grouping implementation status and backlog share.

### af_lib/cli.py — `af backlog` subparser group, ~25 LOC

`sweep`, `idea --tag <bug|feedback|idea> TEXT` (or `-` for stdin, matching
`af spec new`), `next [--area X]`. Help lines state the sweep/intake
byte-safety promise. Registered exactly like the `spec` group (`ssub`
pattern at af_lib/cli.py:76–96).

### af_lib/status.py — consume, don't duplicate (F-004 co-change) + health line

`_queue_line` (status.py:100–120) drops its inline `_QUEUE_RE` loop and
consumes `backlog.parse` + `classify` — one parser, drift impossible; its
three rendered outcomes (top-live line / "queue: empty (all stale,
malformed, or none)" / missing-section) stay byte-identical on a healthy
backlog. Health surfacing (C4 — the fail-soft claim made real): when parse/
classify finds dead entries or malformed lines, ONE extra fail-soft line
renders after the queue line — `backlog: N dead (F-XXX…), M malformed —
groom needed`; stale entries do NOT trigger it (stale is designed-normal;
sweep exists for it). Zero findings → no line, output byte-identical to
today. The verbose `features (N):` section groups by `group_by_area` when
≥1 feature carries `area:`; with zero areas the output stays byte-identical
(flat). Genuine co-change, not waivers: tests/test_status.py gains (a) an
anti-drift tripwire — af_lib/status.py's source no longer contains a
queue-grammar regex, and imports backlog — (b) the health-line cases
(dead/malformed rendered; healthy and stale-only silent), and (c) an
area-grouped rendering case; docs/status.md gains the queue-line/health-line
and area-grouping paragraphs.

### commands/groom.md — thin router, ~24 lines (session surface)

Groom is THE one flow allowed to change BACKLOG.md, in its own commits:
1. `af backlog sweep` (deterministic; relay output verbatim).
2. Intake: new bugs/feedback/ideas via `af backlog idea` — free-form Ideas
   ADDITIONS are never hand-written.
3. Ordering + epic breakdown: direct Queue edits, judgment-shaped,
   session-proposed and human-approved before commit; `parent:` field for
   epics (exists since F-001).
4. Promotion of an idea to a feature → route to /af:spec (never mint files
   here); removing a promoted or resolved Ideas line is a sanctioned direct
   edit in groom commits (C6 — the ban is scoped to intake, removal is
   groom judgment like ordering).
Hard lines: BACKLOG.md changes ride ONLY groom commits (`groom:` prefix);
never inside a feature PR; after any write `./bin/af check --fast --changed`,
relay findings VERBATIM; `--area <X>` argument scopes the view via the
backend filter. Honest label: the router instructs; sessions obeying it is
checkpoint- and verifier-owned.

### docs/backlog.md — format + semantics truth

BACKLOG.md grammar (Queue entry, Ideas tags), staleness semantics (stale =
info, dead/malformed = blocking for backend writes, and why), the sweep/
intake/next contracts with their exit codes, the Ideas lifecycle (intake by
backend; removal of promoted/resolved lines by groom judgment — C6), the
area portfolio view, and the honest enforcement split stated plainly:
BACKLOG is deliberately NOT gated by `af check` (rationale:
conflict-tolerance is the feature's reason to exist) — its health is
surfaced fail-soft by `af status` (dead/malformed line) and blocking only
inside `af backlog` commands; feature-PR discipline is prose + router
tripwires + verifier, and the promotion rule escalates if the record shows
sessions editing BACKLOG.md in feature PRs. docs/workflow.md gains the
`## /af:groom` section (mode table, checkpoint note, first-real-groom-run
note) in the docs commit.

## Tests — tests/test_backlog.py (5 nodes, real behavior + labeled tripwires)

Fixture repos in tmp (features + BACKLOG.md variants), like test_spec_command.
These test deterministic code for real — the honest label is narrower than
F-009's: only the router-string assertions are tripwires. Node names match
the R-line `test:` commands as reworded in the same PR (C7/C8).

- `test_queue_backlog_only` (R1): parse+classify on a fixture with live,
  stale, dead, and malformed entries — stale classified (not an error), dead
  is an error finding, order preserved, malformed line reported; missing
  `## Queue` distinct from empty.
- `test_stale_entries_and_groom_sweep` (R2): sweep drops exactly the stale
  entries, renumbers survivors, preserves blank lines in-section,
  byte-identical outside `## Queue` (wholesale string compare), no-op exit 0
  when clean, dead entry → exit 1 file untouched, malformed line → exit 1
  file untouched (C2); CRLF and no-trailing-newline both preserved
  (byte-level). Tripwire half (labeled, added in commit 2 with the router —
  C3): commands/groom.md carries the groom-commits-only hard line and the
  Ideas-removal scoping; spec.md/plan.md still carry their NEVER lines.
- `test_ideas_intake_tags` (R3): append lands at the end of `## Ideas`
  byte-identical elsewhere; each tag accepted; unknown tag exit 1 naming the
  vocabulary; missing section exit 1 never restructured; untagged line
  reported by parse.
- `test_next_takes_queue_top` (R4, renamed per C8): top live entry returned
  past a stale head; dead above the answer → exit 1; empty and all-stale →
  exit 1 with the actionable message; honest label in-test: this asserts
  `af backlog next`; the F-012 consumption is NOT claimed here.
- `test_area_grouping` (R5): group_by_area buckets (including "(no area)"),
  `next --area` filters, status renders grouped when an area exists and
  byte-identical-flat when none does; budget deltas per the F-007/8/9
  precedent (no budgets finding naming commands/skills/CLAUDE.md/LOC;
  census: af_lib/backlog.py present in commit 1, commands/groom.md census
  added in commit 2 — C3).

F-004 co-change rides in tests/test_status.py (anti-drift tripwire + health
line + area case) — genuine, no waiver. Full suite + `af check --all
--strict` green at every commit; LOC delta ≈ +195 counter-LOC (~2130/3000
after), leaving F-011/F-012 headroom — asserted as no-LOC-finding, never a
global pass. Any post-review addition names its offset against that headroom
(A7).

## Commits (small batches, 5–10 files)

Gate-scope note (C9): the co-change/linkage gate runs on the PR RANGE
(ci.yml: `af check --all --strict --gate "origin/main...HEAD"`), not per
commit; local pre-commit runs fast checks only (by design, F-002 — red-TDD
states may exist mid-branch). Per-commit greenness below is a suite
discipline, not a gate claim; by PR end every owns leg intersects the range.

1. feat(F-010): af_lib/backlog.py + `af backlog` CLI group +
   tests/test_backlog.py (backend behavior only — C3) + status.py consumes
   the one parser + health line + test_status.py + docs/status.md (7 files;
   F-004 co-change complete in the same commit). Feature stays `backlog` —
   owns globs commands/groom.md and docs/backlog.md don't exist yet
   (dead-glob rule).
2. feat(F-010): commands/groom.md router + docs/backlog.md + the router
   tripwire/census assertions added to tests/test_backlog.py (C3) + status
   flip `backlog → in-progress` (now every owns glob matches a file).
3. docs(F-010): workflow.md /af:groom section + [Discovered] entries via the
   backend (R2/R4 rewording rationale if not already recorded, budget
   deltas, checkpoint contract, and the tracked follow-through: "first real
   in-repo groom commit owed post-ship — sweep the 9 stale entries, intake
   the af-init VISION/ANTIPATTERNS gap as [feedback]" — C5/A3: the debt
   lives in the feature file, not memory; the verifier's acceptance review
   records it as pending).
4. ACTIVATION CHECKPOINT (ordering gate, F-007..F-009 precedent): a fresh
   session runs /af:groom from the dogfooded plugin against a scratch repo.
   Fixture pinned (C10): `af init`, then seed product/VISION.md +
   docs/ANTIPATTERNS.md (known init gap), three features (one backlog, two
   shipped), a BACKLOG.md whose `## Queue` holds the live entry + two stale
   entries and whose `## Ideas` holds one tagged line. Checkpoint proves:
   sweep fires via the backend and relays verbatim (drops exactly the two
   stale), intake lands one tagged idea, `next` answers the live ID, one
   ordering edit proposed and committed as a groom commit — zero artifacts
   in this repo. Only the human starts that session: set `blocked:` and
   stop. `--area` in a live groom session is best-effort until first real
   use (the backend area path is pytest-proven; stated, not silent — A8).
5. chore(F-010): acceptance review (verifier; records the post-ship groom
   follow-through as pending) + shipped flip.
Post-ship, NOT in this PR (tracked via the commit-3 [Discovered] entry): the
first real in-repo groom commit.

## Review

Round 1, 2026-08-25 — critic (C1–C10, verdict: shippable-once-fixed) ∥
advocate (A1–A8, verdict: qualified yes; protect set: BACKLOG ungated by af
check with the stated enforcement split, feature PRs never edit BACKLOG.md
including this one, dead-entry blocking in sweep/next, one parser + anti-
drift tripwire, byte-identical write contract, no reorder machinery, the
activation checkpoint as ordering gate, `next` as R4's shipped half).
Findings converged — no blocker, no contested finding (C4's accepted fix
implements what the protect set already claimed) — no round 2. All
dispositions applied to the sections above.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | R2's "only sanctioned writer" contradicts the plan's three writers (major) | Accepted — R2 reworded via [Discovered] in this PR: sweep is the only automated Queue-sweep writer; ALL BACKLOG.md writes (backend sweep/intake, judgment-shaped direct edits) ride only groom commits. Replaces the contradictory sentence |
| C2 | Sweep on malformed Queue lines unpinned — silent data loss shape (major) | Accepted — pinned: any malformed line → exit 1, file untouched, mirroring dead-entry treatment; blank lines preserved verbatim; asserted in the R2 test. Replaces the regenerate-ambiguity |
| C3 | Commit 1 ships tests asserting commit-2 files — red commit (major) | Accepted — router tripwire + groom.md census assertions move to commit 2 alongside the router; commit 1 tests backend behavior only. Replaces the broken sequencing |
| C4 | "health surfaces fail-soft in af status" claimed but not designed (major) | Accepted — one fail-soft `backlog: N dead, M malformed — groom needed` line pinned in status.py (silent when healthy or stale-only; deliberate byte-change tested in test_status.py). Implements the Scope claim instead of deleting it — consistent with the advocate's protect set |
| C5 | First real groom run planned but untracked (major) | Accepted — tracked as a [Discovered] entry on the feature (commit 3) and recorded as pending in the verifier's acceptance review. Same as A3 |
| C6 | No pinned mechanism ever removes an Ideas entry (major) | Accepted — pinned in router + docs: removal of promoted/resolved Ideas lines is a sanctioned judgment-shaped direct edit in groom commits; the never-hand-write rule is scoped to intake additions. Replaces the improvisation-guaranteed gap |
| C7 | R4 literal text ("non-stale") vs dead-entry exit 1 (minor) | Accepted — R4 reworded via [Discovered]: top live entry; dead at/above → exit 1. Replaces the divergent wording |
| C8 | Test node name claims F-012 behavior (minor) | Accepted — renamed test_next_takes_queue_top, R4 test: line updated in the same spec edit |
| C9 | Cross-feature co-change asserted, gate behavior unverified (minor) | Accepted — gate-scope note pinned in Commits: the linkage gate is PR-range (ci.yml --gate origin/main...HEAD), pre-commit is fast-only; per-commit greenness is suite discipline. Verified against ci.yml and F-002's design |
| C10 | Checkpoint fixture unpinned — operator improvises (minor) | Accepted — fixture contents pinned in the checkpoint step (init + VISION/ANTIPATTERNS seed + three features + live/stale Queue + tagged Ideas) |
| A1 | BACKLOG ungated is the feature's soul; gating it would be rigor-shaped deletion | Honored — NOT-in-scope unchanged; C4 resolved by surfacing, not gating |
| A2 | R4 deferral to F-012 is discipline, not cowardice | Honored — `next` ships at full strength |
| A3 | Post-ship groom run needs a git-tracked anchor | Accepted — folded into C5 ([Discovered] + verifier-pending) |
| A4 | Dead-entry blocking is load-bearing; "skip and sweep the rest" would corrode | Honored — blocking kept in sweep AND next; C2 extends the same stance to malformed |
| A5 | Single-parser consolidation is net replacement; keep the anti-drift tripwire | Honored — unchanged, tripwire stays |
| A6 | Refused-scope list is real work; only labeled tripwires + checkpoint compensate for behavior | Honored — refusals unchanged |
| A7 | Budget posture clean; any review addition names its offset | Honored — C4's ~10 LOC health line absorbed in the stated ~+195 estimate, F-011/F-012 headroom named |
| A8 | --area session path best-effort is the honest budget; don't inflate the checkpoint | Honored — checkpoint scope unchanged, label kept |
