# Plan: F-002 — af check core + CI wall (Phase 1)

Feature: `product/features/F-002-checker-ci-wall.md` (R1–R6 after this plan's spec amendments).
Prerequisite feature touched: `product/features/F-001-spec-format.md` (parser dependency).
Founding context: `product/plans/2026-08-founding-plan.md` (Phase 1, ~900 LOC).

## Goal

Stand up the deterministic checker (`af check`) and the CI wall so that, from the end of
this phase, **every commit to this repo passes through `af check --all --strict` in CI**,
branch protection makes it a required check, and the Phase 1 proof runs against reality:
a lying spec turns CI red and cannot merge.

## Scope (= F-002 requirements, nothing else)

- R1 schema validation of every `product/features/**/*.md` (path + field in errors)
- R2 status-scoped ref/test checks (backlog: dead refs green; shipped: tests run & pass)
- R3 duplicate-ID blocking + fail-closed (any internal exception exits nonzero)
- R4 budget checks — **spec amended in PR-B** (review findings C1/A1/A4): CLAUDE.md
  ≤60 lines & ≤6KB; custom LOC ≤3000 via **af's built-in counter** (not cloc) over
  bin/ af_lib/ .githooks/ excl. tests; hooks ≤2, skills ≤8, commands ≤12, features ≤20
- R5 `--fast` / `--changed` / `--all` modes; `ci.yml` runs `af check --all --strict`
  with `fetch-depth: 0`
- R6 (new, `manual: true`, per finding C2): branch protection on main requires the CI
  job; verified by activation evidence (PR-B itself blocked-until-green + the lying-spec
  proof PR shown blocked from merge)

Explicitly NOT in scope (later features): diff-based co-change done gate, waiver
trailers, wip_limit / status-flip rules, acceptance-review consumption,
reverse-ownership checks, baseline.json, `af status`, `.githooks`, Claude hooks,
`af init`, **BACKLOG.md queue invariants (deferred to F-010 — findings C7/A2)**,
**owns-overlap info surfacing (deferred to F-004 `af status` — finding A3)**.

## Delivery shape — three PRs, one feature each (findings C3, A9)

1. **PR-A (F-001, stays `in-progress`)**: `af_lib/spec.py` + `tests/test_spec.py`.
   Satisfies F-001 R1–R4 test nodes locally (no CI exists yet).
2. **PR-B (F-002, `backlog → shipped` in one PR — allowed)**: `af_lib/checks.py`,
   `af_lib/cli.py`, `bin/af`, `.github/workflows/ci.yml`, `tests/test_checks.py`,
   `tests/test_cli.py`, `docs/checks.md`, the R4 wording amendment + R6 addition in the
   feature file (with a Notes/decisions entry), the CLAUDE.md cloc→built-in-counter
   word edit, decisions LOG entries, verifier `## Acceptance review`.
   **Branch protection is enabled while PR-B is open** (required check = the CI job
   name), so PR-B itself is the first activation proof: it cannot merge red. If the
   private-repo plan refuses protection, set `blocked:` on F-002 and flip it to
   `in-progress` instead of `shipped` **before** merging (finding C2).
3. **PR-C (F-001, `in-progress → shipped`)**: real owned-file work rides with the flip —
   the YAML-subset section in `docs/spec-format.md` (F-001-owned docs, written once the
   parser is final and CI-validated), the reviewed-SHA caveat amendment (finding C13),
   the in-progress-tests-on-main clarification (finding C4), F-001's verifier
   `## Acceptance review`, and the status flip. Not a state-flush PR: it touches
   F-001's owned docs with genuine content (finding C3).

After PR-B merges: run the **Phase 1 proof** — a branch where F-001's spec lies (dead
test ref on a non-backlog feature + a duplicate ID) → PR → CI red → GitHub shows merge
blocked → close without merge. Recorded in LOG.

## Design

### Modules (~850 LOC total target for Phase 1)

- **`af_lib/spec.py` (F-001, ~300 LOC)** — zero-dependency frontmatter parsing +
  schema validation. Python stdlib has no YAML and `af` is pinned zero-dependency, so
  this implements a **minimal YAML subset parser**: plain scalars (with `null`/`~`,
  `true`/`false` recognized; **everything else stays a string — no int coercion**,
  finding A6), single/double-quoted strings, inline lists (`[a, b]`), block lists
  (`- item`), nested mappings, lists of mappings (`requirements:`). No anchors, no
  multiline scalars, no flow mappings — subset documented in `docs/spec-format.md`
  (PR-C); violations are schema errors with path + line. API:
  `parse_frontmatter(text) -> (dict|None, error)`,
  `load_features(root) -> (list[Feature], list[ParseError])` (never raises on bad
  input — callers decide hard/soft), `validate(feature) -> list[str]`,
  `find_duplicate_ids(features)` — **one duplicate-ID implementation; F-001 R2 tests
  the function, F-002 R3 tests the check that wraps it** (finding C10).
- **`af_lib/checks.py` (F-002, ~300 LOC)** — pure check functions returning
  `Finding(check, path, message)`. **Single severity: every finding blocks** (finding
  A3 — no info level, no advisory surface). Checks: `schema`, `duplicate_id`, `refs`
  (status-scoped: `in-progress`/`shipped` owns-globs must each match ≥1 existing file,
  and an **empty owns list on an in-progress/shipped feature is a refs error**
  (finding C12); `backlog`/`retired` exempt), `tests` (execute requirement `test:`
  commands via subprocess from repo root, **timeout 300s per command → timeout = failure**
  (finding C9); scoped: `shipped` and `in-progress` in `--all`; never for `backlog`/
  `retired`/`manual: true`), `budgets` (see below).
- **`af_lib/cli.py` (F-002, ~110 LOC)** — argparse: `af check [--fast|--all]
  [--changed] [--strict]`. Default `--fast`. **No `--verbose` in Phase 1** (finding A7;
  re-entry when F-004 has verbose content). Top-level `try/except: exit 1` —
  fail-closed is a tested behavior. Quiet: one line per failure
  (`check: path: message`), one-line success summary.
- **`bin/af` (~15 LOC)** — `#!/usr/bin/env python3`, prepends the repo's `af_lib`
  parent to `sys.path`, calls `cli.main()`.

### Mode semantics (pinned; authoritative home = docs/checks.md)

| Mode | Runs |
|---|---|
| `--fast` (default) | schema, duplicate-ID, status-scoped ref existence, budgets — no test execution, <2s |
| `--all` | fast set + requirement tests of `shipped` AND `in-progress` features |
| `--changed` | modifier on either mode: scopes per-feature work (schema of feature files, ref checks, test execution) to features whose feature file or `owns` globs intersect changed files (`git diff --name-only origin/main...HEAD`, fallback `HEAD`, ∪ staged ∪ untracked). Repo-global checks (duplicate-ID, budgets) always run (finding C6) |
| `--strict` | modifier reserved for CI; **Phase 1: identical to default and `--help` says so**. Kept because R5's ci.yml line mandates it; F-003 gives it reverse-ownership semantics (finding C5 — the flag is spec-mandated, not ownership-motivated) |

**In-progress tests run on every `--all` run** — i.e. on every CI run, since CI runs
`--all`. This is deliberate: main is the source of truth and main is always green;
an in-progress feature on main must have passing tests (red TDD states live on
branches, where only `--fast` applies). Pinned in docs/checks.md + a decisions LOG
entry; spec-format.md's "at merge-to-main" line gets the clarifying edit in PR-C
(finding C4).

### Budget check semantics (pinned — deterministic, two implementations can't disagree; finding C8)

- CLAUDE.md: ≤60 lines AND ≤6KB (bytes on disk).
- Custom LOC ≤3000, built-in counter: files under `bin/`, `af_lib/`, `.githooks/`
  with `.py`/`.sh` extension or an extensionless file whose first line starts `#!`;
  count = lines that, after `strip()`, are non-empty and do not start with `#`.
  Docstrings and trailing-comment lines count as code (conservative, gaming-resistant).
  `tests/` is not in the scanned set by construction. Rationale for dropping cloc:
  a gate must not depend on an optional external tool (fail-closed would mean "fails
  wherever cloc is missing"). Spec amendment + CLAUDE.md edit + LOG entry ride PR-B
  (finding C1 — blocker resolved in-diff).
- Counts: Claude hooks ≤2 (total hook **command entries** across all events in
  `hooks/hooks.json`, 0 if absent), skills ≤8 (`skills/*/SKILL.md`), commands ≤12
  (`commands/*.md`), features ≤20 (`F-*.md` under `product/features/`). All asserted
  by `test_budget_checks` (finding C7: every error-level check has a named test).

### ci.yml (F-002-owned)

```yaml
on: push→main, pull_request→main
job wall: ubuntu-latest
  - checkout with fetch-depth: 0        # range gates need history from Phase 2 on
  - pip install pytest
  - python3 -m pytest tests/ -q         # af's own unit tests
  - ./bin/af check --all --strict       # the wall (re-runs requirement-test nodes: accepted cost, finding C11)
```

One job named `wall` = the required status check. Test-suite recursion guard
(finding C11): all test_checks/test_cli tests run check functions against tmp fixture
repos; the only real-repo invocations are library-level (R1 schema scan) — no test
shells out to `af check --all` at the repo root.

### Verifier at /af:done (manual until Phase 3)

After PR-B's implementation commits are final, a fresh-context verifier subagent diffs
spec vs code/tests/docs and writes `## Acceptance review` (verdict: match|mismatch,
reviewed-sha = implementation head). The review commit then tops the branch; the F-003
gate rule ("head may only append the review itself on top of reviewed-sha") is noted
as design input, and spec-format.md's current absolute phrasing gets the caveat in
PR-C (finding C13).

## What this deletes / defers

- Deletes: the cloc dependency (built-in counter instead); the `info` finding level
  and owns-overlap surfacing (→ F-004); `backlog_invariants` (→ F-010); `--verbose`
  (re-entry with F-004); int coercion in the YAML subset.
- Defers: baseline.json (F-005), `--strict` semantics beyond flag parsing (F-003),
  reverse-ownership + co-change gates (F-003), `af status` (F-004), PyPI (LOG'd).

## Risks

1. **Hand-rolled YAML subset drifts from real YAML** → subset documented, parser
   errors carry path+line, F-001 R4 keeps corrupt input non-crashing; the 14 existing
   feature files are the fixture corpus from day one.
2. **Requirement tests recurse** → guarded per finding C11 (fixture repos; no
   subprocess `--all` at repo root from tests).
3. **Branch protection unavailable on the private-repo plan** → detected while PR-B is
   open; escalate via `blocked:` + keep F-002 `in-progress` (never a silent skip).

## Verification (from the amended feature file — the only definition of done)

R1–R5 pytest nodes pass locally and in CI; internal-exception-exits-nonzero test;
backlog-feature-with-unwritten-tests-stays-green test; timeout-fails test; R6 manual
activation evidence (PR-B blocked-until-green; lying-spec PR red AND merge-blocked)
recorded in the acceptance review + LOG.

## Review

Panel: critic + advocate, fresh context, round 1 of max 2. Critic verdict: **revise**
(13 findings, C1–C13). Advocate verdict: **qualified-yes** (10 findings, A1–A10).
Synthesis rule applied: accept findings, judge fixes; every accepted fix names what it
replaces or defers. One round sufficed: the blocker's fix is a mechanical in-diff spec
amendment; round 2 not spent.

| # | Finding (condensed) | Disposition |
|---|---|---|
| C1/A1 (blocker) | R4 would ship saying "cloc" while code uses built-in counter — spec lies | **Accepted.** R4 `must:` amended in PR-B's diff + Notes/decisions entry + CLAUDE.md edit + LOG |
| C2 (major) | "Required status check" unverified, enabled only after shipped flip | **Accepted, fix adapted.** New R6 (`manual: true`); protection enabled while PR-B is open (PR-B itself = first activation proof); refusal path = `blocked:` before any shipped flip |
| C3 (major) | F-001 follow-up flip = forbidden state-flush PR | **Accepted.** PR-C carries real F-001-owned docs work (YAML-subset section, C4+C13 doc amendments) with the flip + acceptance review |
| C4 (major) | `--all` on every CI run redefines in-progress semantics vs spec-format.md | **Accepted, behavior kept deliberately** (main always green; red TDD lives on branches). Pinned in docs/checks.md + LOG entry; spec-format.md clarified in PR-C |
| C5 (minor) | `--strict` is a no-op flag; ownership justification bogus | **Accepted in part.** Flag kept (R5 mandates it; `--help` discloses Phase-1 no-op); bogus justification dropped |
| C6 (minor) | `--changed` inert with default `--fast` | **Accepted.** Redefined: scopes per-feature work under either mode; global checks always run; tested combination semantics |
| C7/A2 (minor/major) | `backlog_invariants` + count budgets un-specced/untested | **Accepted.** backlog_invariants deferred to F-010 (deleted from this plan); count budgets folded into amended R4 + `test_budget_checks` |
| C8 (minor) | LOC-counter/hook-count semantics not deterministic | **Accepted.** Semantics pinned exactly (see Budgets); documented in docs/checks.md |
| C9 (minor) | No subprocess timeout | **Accepted.** 300s per test command; timeout = failure; tested |
| C10 (minor) | Duplicate-ID implemented twice | **Accepted.** One implementation in spec.py; checks.py wraps; two test consumers |
| C11 (minor) | Recursion guard is convention only | **Accepted in part.** Fixture-repo rule + library-only real-repo scan pinned in plan; no extra meta-test (would be theater) |
| C12 (minor) | Empty owns on non-backlog undefined | **Accepted.** Pinned: refs error for in-progress/shipped; covered by R2's node |
| C13 (minor) | spec-format.md reviewed-SHA rule broken by PR-B itself | **Accepted.** Caveat amendment rides PR-C; PR-B LOG entry notes it; full rule = F-003 design input |
| A3 (major) | `info` level = advisory surface smell | **Accepted.** Single blocking severity; overlap-info deferred to F-004 |
| A4 (minor) | Count budgets need spec paperwork | **Accepted** (merged into C1 fix) |
| A5 (minor) | `--changed` has no consumer until Phase 2 | **Rejected as a cut** (R5 mandates the mode); minimal implementation only, consumer lands with `.githooks` (F-003) |
| A6 (minor) | Trim int parsing from YAML subset | **Accepted.** No int coercion; null/bool only |
| A7 (minor) | `--verbose` unrequested | **Accepted.** Cut; re-entry named (F-004) |
| A8–A10 | LOC arithmetic OK; 3-PR shape honest; persona fit holds | Endorsements recorded; A9's shape upgraded per C3 |

Load-bearing set protected (advocate): fail-closed tested behavior; lying-spec reality
proof incl. activation; status-scoped test execution; `fetch-depth: 0`; built-in-counter
substitution; backlog-dead-refs-stay-green; zero-dependency parser.

## Design (amendment, 2026-09-13)

Trigger: F-019's first security scan (R5 checkpoint, 2026-09-13) — High: `check_tests`
ran each `test:` through `shell=True`; Medium: `ci.yml` declared no `permissions:` block.

- `test:` is an argument vector, not a shell script: punctuation-aware `shlex`, shell
  operators (`;` `|` `&&` `||` `&` redirects, parentheses, backticks) refused as a `tests`
  finding before anything runs, `subprocess.run(argv)` with no shell. An unrunnable command
  is a finding too. The docs' argument-array rule applied to the checker itself.
- Honest re-assessment (LOG.md): the scan's remote-code-execution premise is moot because CI
  already runs `pytest tests/` on PR content — a PR executes its own code on the runner in
  every CI. The argv change is principle compliance and removes a footgun; the blast-radius
  control is the read-only token, `permissions: contents: read`, now declared.
- Gate-before-tests reordering considered and rejected: it would drop test findings on a
  gate-red diff while changing nothing about what executes.
- Tests: R2's node gains operator refusal, `$(…)`, a quoted literal that must pass, and an
  unrunnable command; R5's node pins the permissions block. Adopter template: F-005's fix.

