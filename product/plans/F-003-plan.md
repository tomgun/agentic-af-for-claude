# Plan: F-003 — Done gate (Phase 2)

Feature: `product/features/F-003-done-gate.md` (R1–R5, three spec amendments below).
Founding context: `product/plans/2026-08-founding-plan.md` (Phase 2). Builds on F-001
(spec parser) and F-002 (checker + wall), both shipped.

## Goal

Make "shipped = code + tests + docs match the spec" mechanical where mechanics can
reach: a diff-based gate on git ranges — co-change on owns globs, reverse ownership,
shipped-requirements protection, status-flip/wip-limit rules, and acceptance-review
verdict consumption with a decidable freshness rule. From this PR's merge, the gate
runs inside the CI wall on every PR **and re-gates every push to main** (`HEAD^...HEAD`).

## Scope (= F-003 requirements)

R1 co-change + `Sync-Waived:` trailers + pure-rename exemption · R2 reverse ownership
(post-baseline; unowned tests/docs blocked in `--strict`) · R3 shipped-requirements
protection · R4 status-flip-own-files + `wip_limit` · R5 shipped-flip verdict
consumption + retire semantics · feature-file deletion protection (C1 — R5's retire
semantics imply it: files are history).

NOT in scope: `af status` (F-004), baseline *creation* (F-005 — gate only *reads*
optional `product/baseline.json`), `.githooks` + Claude hooks (F-006), waiver counting
(F-014).

## Spec amendments (ride in this PR; backlog feature — free to amend; decisions entries)

1. **R5 freshness rule** (replaces "reviewed-sha equals the PR head SHA", which is
   impossible by construction — C13 convention already in docs/spec-format.md): a flip
   to shipped (including a NEW file entering at shipped) requires `verdict: match`
   whose `reviewed-sha` is an ancestor of the gated head such that (a) the feature's
   parsed `requirements:` AND `owns:` are **identical** at reviewed-sha and head
   (blockers C2/A1, C8 — the spec cannot drift after review), and (b)
   `git diff reviewed-sha..head -- <owns globs as parsed at reviewed-sha>` is empty,
   the feature file itself excluded (only its status line + review section may change,
   guaranteed by (a)).
2. **R2 exempt set**: pinned to `product/**`, `.claude/**`, `.gitignore`. Everything
   else needs an **in-progress or shipped** owner (backlog ownership does not satisfy
   reverse-ownership — closes the C3 dodge; code lands only when its feature is
   active). Constitution docs get a real owner: **NFR-001 "Constitution & meta-docs"**
   (own small PR first; owns.docs = CLAUDE.md, README.md, docs/ANTIPATTERNS.md,
   docs/SESSION_HYGIENE.md, docs/CAPABILITIES.md; one `manual: true` requirement
   "docs reviewed for accuracy at each phase boundary" — no reference to
   not-yet-existing commands (A2)).
3. **R4 wip_limit wording**: "evaluated against main" → evaluated on the head tree of
   every gated range (PRs and main re-gate). Two same-day PRs can still race the limit
   between their CI runs and the merges — the main re-gate catches it right after
   (concurrency window documented, C13).

## Delivery shape — two PRs

1. **PR-1 (NFR-001, `backlog → shipped` in one PR)**: the NFR file only. Verifier does
   a cheap read (manual-only requirement); human accepts by merging.
2. **PR-2 (F-003, `backlog → shipped`)**: `af_lib/gate.py`, `tests/test_gate.py`,
   `docs/gates.md`, `af_lib/cli.py` wiring (`--gate BASE...HEAD`), ci.yml gate steps,
   the three spec amendments + decisions entries, `--strict` help/docs update,
   verifier acceptance review. cli.py/ci.yml stay F-002-owned; this PR genuinely
   co-changes F-002's tests (a `--gate` CLI test) and docs/checks.md (mode row) —
   satisfying the rule it introduces. **Ordering (C15): the live lying-PR proof runs
   BEFORE the shipped flip** — a proof PR stacked on this branch (gate present in its
   ci.yml) goes red with a `co_change` finding, gets waived green by a
   `Sync-Waived:` trailer, is closed unmerged; the acceptance review cites it, exactly
   like Phase 1's proof.

## Design

### `af_lib/gate.py` (~450 LOC estimate, not commitment — A5) — pure functions over a git range

Git plumbing via subprocess (stdlib): `git diff --name-status -M100% base...head`
(rename detection; **base-absence is derived ONLY from status letter `A` — any other
`git show` failure raises** and the CLI wrapper turns it into exit 1, C14);
`git show rev:path` for base/head feature files; `git log --format=%B base..head`
for trailers; `git merge-base --is-ancestor` + scoped `git diff --quiet` for freshness.
Base↔head feature mapping honors renames of feature files (allowed; same id).
**A base-side feature file that fails to parse is a gate finding** ("cannot gate
against unparseable base — fix forward"), never skipped (C5).

Checks (Findings, same dataclass as checks.py; one severity — blocking):
0. **feature_files** (C1): deleting `product/features/**/*.md` is a finding — retire,
   don't delete (files are history per spec-format). Pure renames allowed. This also
   kills delete+recreate laundering.
1. **co_change** (R1): evaluated against **base-side ∪ head-side owns of features
   active (in-progress/shipped) on either side** (C3). If diff ∩ owns.code
   (non-rename) ≠ ∅ → diff ∩ owns.tests ≠ ∅ AND diff ∩ owns.docs ≠ ∅ (empty owns
   lists demand nothing), unless waived or retiring-in-this-diff.
   Waiver grammar (C10), pinned: `Sync-Waived: (F|NFR)-NNN (tests|docs|all): <non-empty reason>`
   or `Sync-Waived: refactor: <non-empty reason>` (repo-wide). A line starting
   `Sync-Waived:` that doesn't match the grammar, or naming an unknown feature id,
   is itself a finding — malformed waivers are loud, never silently inert.
2. **reverse_ownership** (R2): added/modified non-rename files outside the exempt set
   and owned by no in-progress/shipped feature: code → finding; `tests/**` /
   `docs/**` / `*.md` → finding in `--strict`. `product/baseline.json`
   (`{"commit": sha}`) grandfathers files that existed at that commit. Deleted test
   files under a retiring feature's owns.tests are exempt.
3. **shipped_requirements** (R3): feature shipped at base AND parsed requirements
   differ base→head → require a **non-whitespace addition to the parsed
   `## Notes / decisions` section content** of that file (parsed base vs head
   comparison, not hunk heuristics — C16).
4. **status_flip** (R4): status differs base→head (rename-mapped) → the diff must
   touch ≥1 owned file **with the feature's own file subtracted** (C12). New files:
   no flip check, but new-at-shipped routes through check 6 (A4 — R5's letter).
5. **wip_limit** (R4): in-progress count at head ≤ limit. `product/af.json` schema is
   **exactly** `{"wip_limit": <int>}` — unknown keys or unparseable JSON = finding
   (A3); **any diff touching af.json requires a decisions-line addition (LOG.md or a
   feature's Notes) in the same diff** (C6 — no silent limit bumps). Default 2.
6. **shipped_flip + retire** (R5): per amended R5 (verdict + two-part freshness).
   `retired` flip: decisions-line addition required; owns released; test deletion
   allowed.

### CLI + CI wiring (F-002-owned, genuine co-change)

`af check --gate BASE...HEAD` runs the fast set + gate checks. `--strict` help text
(C9): "with --gate: also blocks unowned tests and docs; without a range it adds no
checks". ci.yml:
- pull_request: `./bin/af check --all --strict --gate "origin/${{ github.base_ref }}...${{ github.event.pull_request.head.sha }}"`
  — the **explicit head sha**, not the synthetic merge ref, so freshness and diffs
  never see main-side changes (C7).
- push to main: `./bin/af check --all --strict --gate "HEAD^...HEAD"` — re-gates the
  merge on main itself, catching PR-side ci.yml neutering after the fact (C4).

### docs/gates.md — including the honest-limit section (named, not discovered)

Checks/trigger/exemption/waiver tables; trailer grammar; freshness rule; retire
semantics. Honest limits: pull_request CI runs the PR's own ci.yml (a PR can neuter
the gate; the main re-gate turns main red right after — with protection deferred,
red-on-main is the loudest available alarm) (C4); pure renames can move files out of
ownership silently until next modification (C11); freshness cannot see post-review
edits to files outside the feature's owns (A10); two racing PRs can pass wip_limit
individually and exceed it at merge — caught by the main re-gate (C13).

### Tests — tmp fixture repos with real git history

The five R-nodes as named in the spec. Coverage per check: co-change blocked / waived
(feature-scoped, refactor-wide, malformed-trailer finding, empty-reason finding) /
rename-exempt / base-side-owns dodge blocked; reverse ownership (unowned code; unowned
test/doc strict-only; backlog owner does NOT satisfy; baseline grandfathering;
product/** exempt); shipped-requirements (blocked bare, green with decisions line,
whitespace-only addition still blocked); flip-own-files (drive-by blocked; own-file
subtraction), wip boundary (2 ok / 3 blocked; af.json override honored; af.json touch
without decisions line blocked; bad af.json = finding); shipped flip (no review /
mismatch / stale after owned-file edit / requirements edited post-review / owns
narrowed post-review → all blocked; clean review green; new-at-shipped routed);
feature-file deletion blocked; retire path green with decisions entry; base parse
error = finding; fail-closed on nonsense range.

## What this deletes / defers

- Deletes: the `--strict` Phase-1 no-op disclosure (replaced by exact semantics text).
- Defers: baseline creation/vendoring (F-005); waiver counting (F-014); PR-body waiver
  parsing (re-entry: squash adoption); affected-graph scoping (never).

## Risks

1. Shallow clones → `fetch-depth: 0` already pinned (Phase 1).
2. Glob/diff-path matcher drift → single shared matcher (extract `_glob_hits` from
   checks.py; one implementation, two consumers).
3. Trailer loss via squash → merge commits are the practice; re-entry path LOG'd.
4. Gate self-application: PR-2 gates itself via its own ci.yml — intended; local
   self-run (`af check --gate origin/main...HEAD`) is a required step before push.

## Verification

Five R-nodes green locally + in CI; PR-2 passes its own gate on its own range; live
proof PR red (co_change) → trailer-waived green → closed unmerged, cited in the
acceptance review BEFORE the shipped flip (C15); the LOG proof entry is the Phase-2
phase-gate condition for this feature; NFR-001 merged first (its docs get gated on all
future PRs — A7 wording).

## Review

Panel: critic + advocate, fresh contexts, round 1 of max 2. Critic: **revise**
(16 findings, C1–C16). Advocate: **qualified-yes** (10 findings, A1–A10). Synthesis
rule: accept findings, judge fixes; every accepted fix names what it replaces. One
round sufficed — the blockers' fixes are rule tightenings fully specified above.

| # | Finding (condensed) | Disposition |
|---|---|---|
| C1 (blocker) | Feature-file deletion erases every protection; delete+recreate launders flips | **Accepted.** New check 0: deletions of feature files blocked (retire instead); renames mapped |
| C2/A1 (blocker) | Freshness excluding the whole feature file lets requirements drift post-review | **Accepted.** Two-part freshness: requirements+owns parsed-identical at reviewed-sha vs head, plus empty owned-file diff |
| C3 (major) | Owns edits via backlog features dodge co-change and satisfy ownership | **Accepted.** co_change on base∪head active owns; only active features satisfy reverse-ownership |
| C4 (major) | PR-controlled ci.yml can neuter the gate; push-to-main had no gate | **Accepted.** Main re-gate `HEAD^...HEAD` + named honest limit |
| C5 (major) | Ignored base-side parse errors = fail-open by policy | **Accepted.** Base parse error is a gate finding |
| C6 (major) | af.json is a frictionless self-serve limit bump | **Accepted.** af.json touch requires decisions line; bad/unknown-key JSON = finding |
| C7 (major) | Merge-ref HEAD pollutes freshness/diffs with main-side changes | **Accepted.** ci.yml passes the explicit PR head sha |
| C8 (major) | Owns narrowed post-review escapes freshness pathspec | **Accepted** (covered by C2 fix: owns identical + globs read at reviewed-sha) |
| C9 (minor) | --strict still no-op without --gate; disclosure deletion overshoots | **Accepted.** Exact help text: strict bites only with --gate |
| C10 (minor) | Waiver grammar unvalidated (empty reason, unknown id, malformed) | **Accepted.** Pinned grammar; malformed/unknown = finding; tested |
| C11 (minor) | Pure rename exits ownership silently | **Accepted as honest limit** (documented; refs/reverse-ownership catch it on next touch) |
| C12 (minor) | Self-owning feature file defeats drive-by rule | **Accepted.** Own file subtracted from the intersection |
| C13 (minor) | wip_limit unenforced at merge; "against main" wording drifts silently | **Accepted.** Main re-gate runs it; amendment 3 declares the wording change; window documented |
| C14 (minor) | Base-absence inferred from git show failure = fail-open | **Accepted.** Absence only from status `A`; other failures raise |
| C15 (minor) | Live proof after the shipped flip | **Accepted.** Proof PR stacked on the gate branch runs BEFORE the flip; cited in the review |
| C16 (minor) | R3 "added line" satisfiable by blank line / hunk ambiguity | **Accepted.** Parsed-section comparison; non-whitespace addition |
| A2 (minor) | NFR-001 half ceremony; references nonexistent /af:retro | **Accepted in part.** NFR kept (real owner beats exemption growth; dogfoods NFR path); requirement reworded to phase-boundary review |
| A3 (minor) | af.json unbounded accretion surface; error paths unstated | **Accepted.** One-key schema enforced; error = finding (merged into C6 fix) |
| A5 (minor) | 360 LOC optimistic | **Accepted.** ~450 estimate, stated as estimate; budget headroom real |
| A7 (minor) | "NFR-001 edits pass the new gate" unverifiable at merge time | **Accepted.** Verification reworded (future PRs) |
| A10 (minor) | Freshness blind to shared files outside owns | **Accepted as honest limit** (documented) |
| A4/A6/A8/A9 | New-at-shipped routing in-scope; six checks map to spec; deferrals sound; load-bearing list | Endorsements recorded; load-bearing set protected below |

Load-bearing (must not be cut): self-gating PR-2 run + pre-flip live proof; fail-closed
paths (base parse, git failures, bad af.json → findings/exit 1); trailer waivers +
rename exemption (cheap loud waivers keep the gate quiet enough to live); shared glob
matcher; new-at-shipped routing; main re-gate.

---

# Amendment: status_flip freshness exemption (2026-09-06)

Trigger (real case, not hypothetical): F-016's content PR #25 was merged
before /af:done ran, so the review+flip follow-up PR #26 — flip-only diff,
verifier `match @ db0bf22`, zero owned-file drift — was blocked by
`status_flip`'s owned-file-touch demand. For a flip to SHIPPED, R5's
freshness evidence already proves the flip corresponds to reviewed, landed
content; R4's blunter demand is double coverage there, and it forbids the
legitimate merge-first-done-after flow. F-003's R4 must-text is already
reworded (same diff, dated [Discovered] entry — shipped_requirements
ceremony satisfied).

## Goal (amendment)

`status_flip` (gate.py check 4) exempts a flip to `shipped` whose R5
freshness evidence passes in full; ANY freshness finding restores the
owned-file-touch demand fail-closed. Every other flip — to in-progress,
to backlog, and any shipped-flip with failing freshness — keeps the
existing drive-by protection unchanged. No new mechanism, no new waiver
grammar: the exemption reuses `_freshness()` verbatim.

## Scope (amendment)

Covers the reworded R4 (exemption + fail-closed restore) and R5 unchanged.
NOT in scope: any change to `_freshness()` itself; any new trailer; any
change to flips not targeting shipped; forgery hardening beyond today's
(a hand-written `verdict: match` already passes R5 if git facts align —
pre-existing residual, owned by human merge review, unchanged by this
amendment since a sham owned-file touch was equally cheap before).

## Design (amendment)

In `check 4` (af_lib/gate.py): where the flip's head status is `shipped`
and `_hit(flip_eligible - {bf.path, hf.path}, globs)` is false, evaluate
`_freshness(root, head, fid, hf, htext)` (htext from head_by_id); empty
list → skip the status_flip finding (exempt); non-empty → emit the
status_flip finding exactly as today (check 6 will additionally surface
the freshness findings — duplicate loudness on the failure path is
accepted, cheaper than a caching layer). Non-shipped flip targets never
reach the freshness call.

**Predicate pinned, verified at plan time 2026-09-06 (rC2/rC4)**:
`_freshness()` (gate.py:255, docstring "R5 shipped flip: verdict +
two-part freshness") is the COMPLETE R5 predicate, not just the git
two-part check — its findings cover, in order: missing review section or
verdict ≠ match or missing reviewed-sha; unresolvable sha; non-ancestor
sha; feature file absent at sha; unparseable at sha; requirements/owns
differing; owned-file drift. Empty list therefore means the FULL R5
evidence passed, verdict included — check 4 exempting on empty is exactly
R4's reworded must-text, and a flip-only PR with NO acceptance review
restores the demand (verdict None → non-empty). No composed predicate,
no extraction, no second parse path. **Error path (rC3)**: only the
rev-parse probe is caught inside `_freshness`; every other `_git` failure
raises RuntimeError, propagating through `run_gate` to the CLI wrapper →
exit 1 — same behavior at the new check-4 call site as at check 6's, and
already exercised by R5's existing fail-closed-range tests (same function,
same wrapper).

docs/gates.md `status_flip` row gains the exemption clause mirroring R4's
new wording, PLUS (rA10) an explicit statement that R5's `shipped_flip`
check still runs independently and unconditionally on every flip to
shipped regardless of check 4's outcome, and (rC1) a pointer to the LOG
interpretation line below. gates.md's honest-limits section gains two
sentences (rC5): (1) on flip-only shipped flips the pre-existing forgery
residual (a hand-written `verdict: match` passes R5 when git facts align)
is now the only barrier — unchanged in cost for a forger, but the merging
human sees no content alongside the flip, so merge review carries it
alone; (2) flip-only PRs being a legitimate shape makes the known R5
blind spot (post-review edits OUTSIDE owns are invisible to freshness)
reachable via minimal-context diffs — both named residuals, owned by
human merge review, per the original plan's named-not-discovered doctrine.

## Tests (amendment)

`tests/test_gate.py::test_status_flip_and_wip_limit` gains the pinned
cases: (a) flip-only PR to shipped with a valid acceptance review (match,
ancestor reviewed-sha, identical reqs/owns, zero drift) → NO status_flip
finding; (b) fail-closed restore, exactly three sub-cases pinned here so
build time improvises nothing (rC2/rC4, bounded per rA6 — the full
freshness failure matrix stays owned by R5's existing
test_shipped_flip_and_retire, never re-enumerated): (b1) no acceptance
review section at all, (b2) verdict: mismatch, (b3) an owned file changed
after reviewed-sha — each asserting the status_flip finding IS present;
(c) existing drive-by cases (in-progress flips, exempt-zone touches)
unchanged and still blocked. Honest label:
pytest asserts gate behavior on constructed repos; that PR #26 itself goes
green is end-to-end evidence recorded in LOG, not a pytest claim.

## Commits (amendment)

One commit, one PR: `fix(F-003): status_flip exempts freshness-passing
shipped flips` — af_lib/gate.py, tests/test_gate.py, docs/gates.md,
product/features/F-003-done-gate.md (R4 reword + [Discovered] entry,
already in tree), product/decisions/LOG.md (amendment line naming PR #26
as the trigger, noting the manual-build route — /af:build's router
refuses shipped features, so this rides the session with the same
discipline: fresh implementer, green wall, human-approved commit — AND
(rC1) pinning the constitution interpretation the exemption rests on:
CLAUDE.md's "status changes ride inside the feature's own PR" reads a
single-feature close-out PR carrying that feature's verifier-written
acceptance review as THE FEATURE'S OWN PR; the forbidden shape is the
state-flush commit — status edits without the feature's own acceptance
evidence, or batched across features. gates.md's exemption row cites this
line, so the gate's docs and the constitution agree in writing rather
than by silence; the LOG line also references the two honest-limits
residuals added to gates.md). 5 files. Verification before proposing the commit: full strict wall green
AND `./bin/af check --all --strict --gate "main...f-016-acceptance"` run
locally with the amended gate — the real blocked case must go green while
a synthetic drive-by stays red.

## Review (amendment)

**Round 1 (2026-09-06).** Critic and advocate spawned fresh, in parallel,
each with exactly the five pinned inputs (the plan, the feature file,
VISION.md, ANTIPATTERNS.md, ARCHITECTURE_PRINCIPLES.md) — the first
in-repo panel run under the five-input protocol F-016 shipped. Critic
verdict: `shippable-once-fixed` (rC1–rC5, two major, none blocker).
Advocate verdict: `yes` (rA1–rA10 plus an explicit protect set: the
exemption itself; the fail-closed restore; `_freshness()` reused verbatim
— no fork, no parameters, no caching; no new waiver grammar or trailer
anywhere; drive-by protection unchanged for every other flip; check 6
unconditional on every flip to shipped; the two-sided local verification;
the original plan's load-bearing list untouched). No blocker, no contested
finding — rC2/rC4 dissolved against read code rather than staying open —
so no round 2. Synthesis under "accept findings, judge fixes, preserve
intent — every accepted fix states what it replaces or defers."

| # | Finding (severity) | Disposition |
|---|---|---|
| rC1 | major — amendment legitimizes flip-only PRs while CLAUDE.md says status changes ride the feature's own PR; contradiction unnamed corrodes instruction trust | Accepted, judged fix (critic offered LOG-or-CLAUDE.md; CLAUDE.md is line-budgeted and the plain text already admits the reading): LOG line pins the interpretation — a single-feature close-out PR carrying the verifier's acceptance review IS the feature's own PR; the forbidden shape is the state-flush (status without acceptance evidence, or multi-feature). gates.md row cites the LOG line |
| rC2 | major — exempting predicate unpinned: does `_freshness()` include verdict/ancestor evidence, or only the git two-part check | Accepted, resolved at plan time by reading gate.py:255 — `_freshness()` IS the complete R5 predicate (verdict/sha presence first, then resolution, ancestry, presence, parse, reqs/owns identity, drift); fact pinned in Design; test (b) split into three pinned sub-cases replacing the improvisable "or" |
| rC3 | minor — fail-closed stated for findings, not the error path | Accepted, fix applied: Design sentence pins exception propagation → CLI exit 1 (same wrapper as check 6), exercised by R5's existing fail-closed-range tests — statement chosen over a duplicate test per rA6's anti-bloat line |
| rC4 | minor — no-review flip-only case unaddressed | Accepted, resolved by the same gate.py read: missing review → verdict None → non-empty findings → restore fires; pinned as test sub-case (b1) |
| rC5 | minor — gates.md honest-limits misses the residuals the amendment shifts | Accepted, fix applied: two named-residual sentences (forgery residual now sole barrier on flip-only shape; R5's outside-owns blind spot reachable via minimal-context diffs); LOG references them |
| rA1 | endorsement — genuine deadlock fix (both doors locked), not compensation for agent misbehavior | Preserved; protect-set item 1 |
| rA2 | endorsement — exemption is evidence-upgrading and self-tightening (a flip PR touching owned files fails drift, restoring status_flip automatically) | Preserved; the self-tightening observation adopted into the reviewer record here |
| rA3 | constraint — no waiver-grammar replacement ever | Accepted as binding; protect-set item 4 |
| rA4 | constraint — keep duplicate loudness; no caching/dedup layer | Accepted as binding |
| rA5 | endorsement — forgery residual correctly pre-existing and out of scope | Preserved; rC5's disclosure names it without hardening it |
| rA6 | constraint — don't re-enumerate the freshness matrix in check-4 context | Accepted; test (b) bounded at exactly three pinned sub-cases, matrix stays with R5's test |
| rA7 | constraint — the drive-by-stays-red half of local verification must not be trimmed | Accepted as binding; both halves pinned in Commits |
| rA8 | endorsement — honest labels (pytest vs end-to-end LOG evidence; manual-build disclosure) | Preserved |
| rA9 | verification — ceremony trail complete, budgets untouched | No change needed |
| rA10 | suggestion — gates.md must not read as if check 4 were the sole freshness consumer | Accepted, fix applied: row states check 6 runs independently and unconditionally on every flip to shipped |
