# Plan: F-014 — Retro & promotion rule (/af:retro)

See `product/features/F-014-retro-promotion.md` (Phase 5 of
`product/plans/2026-08-founding-plan.md`: "`/af:retro`, deletion pass of
anything unused since Phase 2, budget audit, tag v1.0 at ≤20 features" —
this feature covers `/af:retro` itself; the budget audit and v1.0 tag are
separate, not-yet-spec'd Phase 5 items).

## Goal

`/af:retro` closes the learning loop VISION names ("a behavioral rule skipped
3+ times is misclassified: promote it to a structural gate. The reverse
holds too: noisy gates get fixed or deleted.") by making skip/waiver
occurrences COUNTABLE from git history instead of living only in someone's
memory of "didn't we see this before?". Two genuinely deterministic
operations (counting trailers, finding dormant owned files) live in a new
`af_lib/retro.py`, mirroring F-010's `af_lib/backlog.py` precedent — a
generic-command backend for a router that also has two content-judgment
steps (spec-vs-reality drift, promotion wording) which stay a fresh-context
session's job, the same residual-trust split as `/af:done`'s verifier.
`/af:retro` never auto-applies anything; every output is a PROPOSAL a human
acts on — same discipline as `/af:groom`'s human-approved reordering, never
an auto-committing judgment call.

## Scope

Covers F-014's five requirements:

- R1 — counts `Sync-Waived:` trailers (existing grammar, `af_lib/gate.py`)
  and a NEW `Rule-Skipped:` trailer (this feature's own addition) from git
  history.
- R2 — 3+ occurrences of the same waived/skipped rule/gate produces a
  promotion-or-demotion candidate in the report.
- R3 — audits shipped features for spec-vs-reality drift.
- R4 — states the phase-boundary process rule.
- R5 — lists deletion candidates: shipped-feature owned files with no
  commits touching them AND no textual reference from elsewhere in the repo,
  since a cutoff.

**NOT in scope** (named home for each):
- Auto-applying any promotion, demotion, or deletion. `/af:retro` reports;
  a human decides. A future feature could wire an accepted promotion
  proposal into an actual `af_lib/checks.py` rule, but that is itself
  product work (a new check needs its own spec/plan/build/done cycle), never
  something this feature's report performs on its own.
- A new commit-trailer ENFORCEMENT gate. `af_lib/gate.py` already validates
  `Sync-Waived:`'s grammar because gate.py is the thing that CONSUMES it to
  excuse a co-change finding — `Rule-Skipped:` has no such consumer (it is
  purely self-reported, informational), so it gets no new gate-side
  validation. A malformed `Rule-Skipped:` trailer is simply not counted, the
  same silent-skip-of-unparseable-input behavior `af backlog`'s "malformed"
  category uses elsewhere (never a NEW blocking finding for a feature this
  small to introduce).
- A machine-tracked `phase:` field on feature files. Phases are the founding
  plan's own five (soon six) named markers, not a per-feature attribute —
  R4 is a documented human-process convention, never a structural gate keyed
  off a field that doesn't exist and isn't proposed here.
- Deletion candidates beyond shipped-feature-owned files (round-1 C3):
  stray/orphaned artifacts with no owning feature at all, and
  backlog/in-progress features' owned files, are NOT scanned — R5's spec
  text ("anything built but unused") is narrower in this plan to what a
  feature file's `owns` actually enumerates, since that is the only
  place this repo already tracks a file-to-purpose mapping. Orphaned-file
  detection is a different, harder problem (no `owns` list to start from)
  and is its own future feature if it recurs as a real need.
- Retroactively counting skips predating this feature's own `Rule-Skipped:`
  convention. Counting starts from whenever a session first uses the new
  trailer — an honest limit, the same shape as adopter-mode's baseline
  (gates only apply going forward from adoption, F-005).
- Wiring `/af:retro` into a Claude Code hook or automatic trigger. It is a
  command a human (or `/af:groom`, later, by explicit judgment) runs at a
  phase boundary — never a background process, keeping the 2-hook budget
  untouched.

## Design

### `af_lib/retro.py` (NEW — the deterministic backend, F-010 precedent)

```python
WAIVER_RE = gate._WAIVER_RE          # reused, not reimplemented
SKIP_RE = re.compile(
    r"^Rule-Skipped:\s+([\w.\-\/]+):\s*\S.*$")
```

- `_trailers(root, pattern) -> list[str]`: `git log --all --format=%B` (every
  reachable commit, not just `main` — waivers/skips can live on unmerged
  branches too), split into lines, filtered by `pattern.match`. One shared
  helper for both trailer kinds — no duplicated git-plumbing.
- `count_waivers(root) -> dict[str, int]`: `_trailers` against `WAIVER_RE`,
  keyed by `"<feature-or-refactor> <key>"` (e.g. `"F-011 tests"`,
  `"refactor"`), counting occurrences.
- `count_skips(root) -> dict[str, int]`: `_trailers` against `SKIP_RE`,
  keyed by the rule name (e.g. `"promotion-rule"`, `"two-round-panel-cap"`)
  — free-form but conventionally kebab-case, never validated (see Scope:
  no new gate). Round-1 C4 (accepted): `docs/retro.md` pins the kebab-case
  convention explicitly, naming it as the reason near-identical rule-name
  phrasing (`"two-round-panel-cap"` vs `"two round panel cap"`) would
  otherwise fragment one real recurring signal into several near-miss keys,
  each silently staying under R2's threshold.
- `_resolve_since(root, since_ref) -> tuple[str, str]`: round-1 C6
  (accepted) — resolves `since_ref` via `git rev-parse` and
  `git merge-base --is-ancestor since_ref HEAD` (reusing the exact
  ancestor-check pattern `af_lib/gate.py`'s `_is_ancestor` already uses,
  never a second implementation); a ref that doesn't resolve or isn't an
  ancestor of `HEAD` is a `RuntimeError` surfaced to the router as a plain
  failure (not a silent fallback to some default window). Returns the
  resolved commit SHA and its author date, both printed prominently in the
  report header (Design, `commands/retro.md`, below) so a human reviewing
  the report can judge whether the window looks right, even without a
  stronger structural gate.
- `promotion_candidates(root, threshold=3) -> list[dict]`: merges both
  counts (they are different namespaces — a waiver key always has a `F-NNN`
  or `refactor` prefix, a skip key never does, so no collision), returns
  every entry at or above `threshold` as `{"key": ..., "count": ...,
  "kind": "waiver"|"skip"}`. Pure arithmetic — a real, deterministic test.
- `deletion_candidates(root, since_ref) -> list[str]`: calls `_resolve_since`
  first (fail loudly on a bad ref, never silently). For every SHIPPED
  feature's `owns.code`/`owns.tests`/`owns.docs` glob hits (reusing
  `spec.load_features` + `checks.glob_hits`, never a second parser), a file
  is a candidate iff BOTH hold: (a) `git log <since_ref>..HEAD -- <path>`
  is empty (untouched since the cutoff) AND (b) the file's basename (or,
  for `commands/*.md`/`skills/*/SKILL.md`, its `/af:<name>` form) appears
  in NO OTHER tracked file's content — a grep-based reference check, run
  via `git grep -l --fixed-strings`, excluding the file's own path. Honest
  limit, stated in the report's own header: this is a heuristic proxy for
  "unused" (dormant + unreferenced), not a proof of non-use — a file could
  be invoked without ever being named in another file's text (e.g. picked
  up by a directory-glob convention). Named, not hidden.

### `commands/retro.md` (router)

`/af:retro [--since <ref>]` — `--since` defaults to the previous phase's
tag/commit if one exists (this repo has none yet; first real run passes
`--since` explicitly, naming the commit where the previous phase closed —
e.g. F-013's shipped-flip commit for a Phase-4-boundary retro). Steps:

1. Call `af_lib.retro.count_waivers` + `count_skips` +
   `promotion_candidates` — print the resolved `--since` date/SHA (round-1
   C6) prominently first, then the full counts table, then a "3+
   occurrences" section naming each candidate and asking the reader to judge
   promote-to-check vs demote-or-delete-the-gate (VISION's own "reverse
   holds too" clause) — the report states both options, never assumes
   promotion is always the right call.
2. Call `af_lib.retro.deletion_candidates` — print the list with the honest
   heuristic-limit sentence from Design above, verbatim.
3. **Drift audit (R3, content-truth, not backend-computable)**: for every
   `status: shipped` feature, spawn ONE fresh-context subagent per feature
   (small-batch precedent, same shape as `/af:build`'s per-unit implementer)
   with exactly two inputs — the feature file plus its `owns.code`/
   `owns.tests`/`owns.docs` files (round-1 C5: corrected wording — this is
   two CATEGORIES, one to three actual files depending on the feature, never
   literally "three inputs") — nothing else — asked to report any drift
   between the spec's `must:` text and the files' actual current content (a
   shipped feature's docs/tests/code that silently diverged after shipping,
   e.g. via a later feature's edit that forgot to update this one's Notes).
   Findings are relayed verbatim in the report; `/af:retro` never edits
   anything itself — a human or a follow-up `af spec evolve` after this
   session addresses a drift finding.
4. Print the run's summary (counts, candidates, drift findings), THEN
   propose ONE commit for human approval (round-1 C2, accepted — same
   "propose to the human" discipline every other commit in this repo already
   uses, never an auto-commit): a single `product/decisions/LOG.md` line,
   `- <date> [retro] /af:retro ran, --since <resolved SHA> (<date>): N
   promotion candidates, M deletion candidates, K drift findings` — a
   durable, git-committed trace that a run actually happened and when,
   closing the gap between R4's "a phase is not closed without it" and a
   prose-only convention nobody can verify later. `/af:retro` itself decides
   NOTHING else and files NOTHING else — a human decides what to act on
   beyond this one trace line (a `[Discovered]` entry, a groom intake, a new
   feature spec, or nothing).

**R4, stated as prose, not a gate**: before marking a phase in
`product/plans/2026-08-founding-plan.md` (or its post-v1.0 successor) as
closed, a human runs `/af:retro --since <the previous phase-closing ref>`.
This is a documented process convention — no `phase:` field exists to key a
structural check off of (Scope), so enforcement is human discipline plus
this line existing in the router text and this doc, the same honest-limit
class as `/af:done`'s "shipped ≠ accepted" (ANTIPATTERNS: never fabricate a
gate for a thing with no structural signal to key off of).

### `docs/retro.md`

Same "You type | What happens" + "What pytest proves here — and what it
doesn't" shape every other loop-command doc uses. Documents the
`Rule-Skipped:` trailer grammar as a new, lightweight, ungated convention
(compare/contrast with `Sync-Waived:`'s gate-enforced grammar in
`docs/gates.md`) and the `--since` argument's role.

**Round-1 C1/A5 (accepted, major — both reviewers independently flagged the
same gap)**: a trailer grammar with no producer is a parser that will count
zero, forever. `docs/retro.md` gets an explicit "When to write
`Rule-Skipped:`" section, cross-referenced by name from `commands/retro.md`'s
own text (so a session reading either surface finds it): append
`Rule-Skipped: <rule-name>: <reason>` to the commit where a documented
behavioral rule (anything in `docs/ANTIPATTERNS.md` or CLAUDE.md's Hard
rules) was consciously not followed — the same moment a session already
writes an "Honest label: ..." sentence into a commit message, plan file, or
LOG.md entry (a pattern used dozens of times across this repo's own history,
e.g. F-013's build). One worked example: `Rule-Skipped:
five-input-spawn-template: intentionally passed a sixth reference file
because X`. Also states the kebab-case naming convention (round-1 C4) with
one worked pair of the SAME rule named consistently vs. fragmented
(`two-round-panel-cap` vs `two round panel cap`), so recurring skips of the
identical rule actually collide into one counted key instead of several
near-misses each staying under R2's threshold.

## Tests

- **R1** (`test_counts_waivers_and_skips`): a scratch git repo (same
  `tmp_path` + real `git commit` fixture style as `tests/test_init.py`) with
  several commits carrying `Sync-Waived:` and `Rule-Skipped:` trailers
  (including one on a NON-checked-out branch, proving `--all` reach) —
  asserts `count_waivers`/`count_skips` return the exact right per-key
  counts. Genuinely deterministic; asserts real behavior, not theater.
- **R2** (`test_promotion_threshold`): 3 occurrences of one key and 2 of
  another → only the 3-occurrence key appears in `promotion_candidates`;
  raising the second to 3 makes it appear too. A real threshold-boundary
  test (2 vs 3), not just "some number works."
- **R3** (`test_shipped_drift_audit`): router-text tripwire only — asserts
  `commands/retro.md` names the per-feature fresh-context spawn, the input
  set (round-1 C5: the feature file plus its owns files, nothing else —
  never asserted as a literal count, since owns can hold 1-3 files), and
  that findings are relayed, never auto-fixed. Honest label: pytest cannot
  assert a
  spawned session actually finds real drift — that is a human/fresh-session
  content-truth judgment, the same residual trust as `/af:done`'s verifier's
  own drift-catching.
- **R4** (`test_phase_boundary_run`): router-text tripwire — asserts the
  "before closing a phase... run `/af:retro`" sentence is present, that it
  is explicitly labeled a process convention (not a structural gate), AND
  (round-1 C2) that the router text names the single proposed
  `product/decisions/LOG.md` line as the structural trace a run happened —
  grep for the honest-limit wording and the LOG-line proposal, not just the
  process rule itself.
- **R5** (`test_deletion_candidates`): scratch repo with one shipped
  feature's owned file untouched-and-unreferenced since a cutoff (appears
  as a candidate) and one recently-touched-OR-referenced file (doesn't) —
  two negative cases, not one, since "recently touched" and "referenced
  elsewhere" are independently sufficient to exclude a file. PLUS
  (round-1 C6): `deletion_candidates`/`count_waivers` called with a
  `since_ref` that doesn't resolve, or isn't an ancestor of `HEAD`, raises
  rather than silently defaulting — a real negative-path test, not just the
  happy path.
- Budget deltas (F-011/F-012/F-013 precedent, never exact global counts):
  `af_lib/retro.py` is new custom-LOC — estimate ~120-160 lines against the
  ≤3000 budget (comfortably under; no raise, no `ci.yml` edit). `/af:retro`
  is the 8th command (`/af:init /af:spec /af:plan /af:build /af:done
  /af:groom /af:auto /af:retro`) against the ≤12 budget — under budget.

## Commits

1. `feat(F-014): af_lib/retro.py backend (R1, R2, R5) + tests` —
   `af_lib/retro.py`, `tests/test_retro.py` (R1/R2/R5 tests only),
   `product/decisions/LOG.md` (round-1 C7, accepted: a decision entry
   recording the new `Rule-Skipped:` trailer convention's existence and its
   deliberate non-enforcement — CLAUDE.md's "Decisions → LOG.md" rule
   applies to introducing a repo-wide commit-trailer convention the same
   way it applied to `Sync-Waived:`). Lands
   BEFORE the status flip — `af_lib/retro.py` is a NEW owns.code entry not
   in the feature file's current frontmatter (seeded before this plan was
   drafted); this commit's own diff ALSO hand-edits `owns.code` to name it
   (via `./bin/af spec evolve F-014 --discovered "owns.code gains
   af_lib/retro.py — the deterministic backend for R1/R2/R5, mirroring
   F-010's af_lib/backlog.py precedent; commands/retro.md alone can't host
   genuinely deterministic counting/threshold/reference-scan logic"`) plus
   the frontmatter list edit, both landing here (F-013 round-2 C5
   precedent: a frontmatter naming a file that doesn't exist yet is a
   dead-glob risk the SAME commit that creates the file must close).
2. `feat(F-014): commands/retro.md router + docs/retro.md (R3, R4 tests)` —
   `commands/retro.md`, `docs/retro.md`, `tests/test_retro.py` (R3/R4 tests
   added). Flips `status: backlog → in-progress` riding THIS commit — the
   last commit that creates every remaining owns file (dead-glob rule:
   `af_lib/retro.py` already exists from commit 1, `commands/retro.md` and
   `docs/retro.md` are created here, so all three owns globs match the
   instant status leaves `backlog`).
3. `chore(F-014): acceptance review (verifier: match @ <sha>) + shipped
   flip` — normal `/af:done` flow. No ACTIVATION CHECKPOINT: `/af:retro` is
   a command like `/af:groom` (F-010), not a framework mechanic other
   commands/skills depend on being loaded correctly (contrast F-007/F-011/
   F-012/F-013's checkpoints, which all proved a NEW session-loaded
   dependency actually fires) — its own pytest tripwires plus the verifier's
   read-the-actual-files pass are the proof, the same class as F-010's own
   build (no checkpoint either).

## Review

### Round 1 — Critic ∥ Advocate (parallel, fresh context, four inputs each)

**Critic** (verdict: shippable-once-fixed — two major findings, both closed
below, no blocker). **Advocate** (verdict: qualified yes — one substantive
gap independently confirming one of the critic's majors, plus protect-set
guidance).

Both reviewers converged on the SAME core gap (C1/A5: `Rule-Skipped:` had no
producer, so it would count zero forever) without contradicting each other —
no blocker, no contested finding, closed in one round:

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | `Rule-Skipped:` is a brand-new trailer with no documented producer anywhere a session would learn to write one — the counting mechanism would have real input of zero, indefinitely (major) | Accepted verbatim, same fix as A5: `docs/retro.md` gains a "When to write `Rule-Skipped:`" section, cross-referenced from `commands/retro.md`, naming the exact moment (consciously skipping a documented rule in `docs/ANTIPATTERNS.md`/CLAUDE.md's Hard rules) and one worked example |
| C2 | R4's spec text ("a phase is not closed without it") ships as pure prose + a text-tripwire test — no structural trace that a run ever happened, repeating the "docs get ignored" failure this feature's own Why section names | Accepted, fix JUDGED not applied verbatim: rather than a `phase:` field or a new gate (both explicitly protected against by A4/A7's NOT-in-scope reasoning), `/af:retro` proposes ONE `product/decisions/LOG.md` line for human approval after printing its report — the SAME "propose to the human" discipline every other commit in this repo already uses, never an auto-commit. Preserves A3's protect set (never auto-applies) while giving R4 a durable, checkable trace |
| C3 | R5's "anything built but unused" narrows silently to shipped-feature-owned files only, with no NOT-in-scope bullet naming the narrowing | Accepted verbatim: NOT-in-scope bullet added naming orphaned/non-owned artifacts and backlog/in-progress features as out of scope for deletion-candidate scanning |
| C4 | Skip/waiver keys are free-form with no naming convention — near-identical phrasing would fragment one real recurring signal below R2's threshold | Accepted verbatim: `docs/retro.md` pins a kebab-case convention with a worked collide-vs-fragment example |
| C5 | R3's design text says "exactly three inputs" while actually naming two categories (feature file, owns files) that expand to 1-3 actual files | Accepted verbatim: wording corrected in both Design and the R3 test description; test asserts the input SET, never a literal count |
| C6 | `--since <ref>` is unvalidated — a bad or too-recent ref silently narrows the window with no structural guard | Accepted verbatim: new `_resolve_since` helper validates ancestry (reusing `gate.py`'s `_is_ancestor` pattern) and fails loudly on a bad ref; the resolved SHA/date is printed prominently in the report header; a negative-path test added to R5's test bullet |
| C7 | Introducing a new, repo-wide commit-trailer convention is exactly the kind of decision CLAUDE.md's "Decisions → LOG.md" rule targets, but no LOG.md entry was planned | Accepted verbatim: commit 1 gains a `product/decisions/LOG.md` entry recording the new convention and its non-enforcement rationale |
| A1 | Protect: R5 (deletion candidates) stays in full scope with its heuristic honesty limit intact — the single most load-bearing element per the feature's own Why section (ANTIPATTERNS #12) | Honored — no accepted fix narrows R5 beyond C3's own explicitly-named, pre-existing scope boundary |
| A2 | Protect: promote-vs-demote direction stays a human judgment call in the report; the backend never infers a direction | Honored — unchanged; `promotion_candidates` still returns bare counts, no directional inference added |
| A3 | Protect: `/af:retro` never commits, auto-applies, or auto-files anything on its own | Honored in spirit, not letter — C2's fix has `/af:retro` PROPOSE one commit for human approval, the identical discipline every other commit in this repo already requires (a proposal is not an auto-apply); no accepted fix has it commit WITHOUT approval |
| A4 | Suggests (optional) a `[Discovered]` note pre-empting the R4 tension | Not applied as a plan-time feature-file edit (that channel is build-time, per this repo's own `af spec evolve` convention) — the underlying tension itself is substantively closed by C2's fix, which is the load-bearing resolution A4 was gesturing at |
| A5 | Same finding as C1 — Rule-Skipped needs usage guidance or adoption stays near-zero | Accepted, same fix as C1 |
| A6 | Protect: no machine-local memory/cache/sentinel backing any count — git history stays the sole source | Honored — unchanged; `_resolve_since` and all counting functions still read only from `git log`/`git rev-parse` |
| A7 | Protect: the five NOT-in-scope boundaries (auto-apply, new gate, phase field, retroactive counting, hook/auto-trigger) stay excluded | Honored — C2's LOG-line proposal is NOT a new gate (nothing blocks on its presence) and is not automatic (human approves); no accepted fix reopens any of the five |
| A8 | Protect: R3/R4 tests stay labeled as tripwires, never reclassified as behavioral coverage | Honored — C2/C5's fixes extend what the tripwires check, never claim they prove real firing |
| A9 | Protect: no ACTIVATION CHECKPOINT — this is a leaf command, not a mechanic other commands depend on | Honored — unchanged; no accepted fix adds a new session-loaded dependency |

`blocked:` is NOT set — neither reviewer's verdict was a standing reject,
and every finding was resolvable by a concrete plan edit rather than an
open question needing further research. This is the max-productive single
round (planning skill contract: round 2 is reserved for a blocker or
contested finding, neither of which occurred here).
