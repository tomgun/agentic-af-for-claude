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
