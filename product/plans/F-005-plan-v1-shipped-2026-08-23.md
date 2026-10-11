# Plan: F-005 — Init & adoption (Phase 2)

Feature: `product/features/F-005-init-adoption.md` (R1–R5, one spec amendment below).
Founding context: founding plan Phase 2 + Packaging & adoption section. Builds on
F-001–F-004 (all shipped). F-006 (Claude hooks) is separate: this feature owns the
GIT hooks (`.githooks/`) and their installation; F-006 owns the two Claude hooks.

## Goal

`af init`: one command that leaves the walls actually STANDING in an adopting repo —
scaffold, git-hook wiring, CI drop, CLAUDE.md append, baseline, vendored checker —
with self-verified activation (existence ≠ activation) and a never-overwrite upgrade
path. Dogfood proof: running it on THIS repo installs the missing `.githooks` wiring
and flips the dashboard's `hooks:` probe.

## Scope (= F-005 requirements)

R1 scaffold + .githooks install + hooksPath + ci.yml + ≤5-line CLAUDE.md append ·
R2 baseline recording + grandfathering (gate already consumes it — F-003) ·
R3 vendored checker (offline, pinned) · R4 self-verified activation, loud partial-
install failure · R5 `--upgrade` regenerates to `*.new`, never overwrites.

NOT in scope: Claude hooks + hooks.json (F-006), plugin packaging + marketplace
(F-007), the `/af:init` command wrapper (F-007).

## Spec amendments (ride in this PR; backlog feature — decisions entries)

1. **R1's ".claude/settings.json plugin reference" deferred to F-007**: the plugin
   does not exist yet; writing a reference to a nonexistent plugin is a dead
   mechanism (ANTIPATTERNS 14). R1 reworded to name the real deliverables; the
   settings.json step becomes a TRACKED requirement added to F-007's feature file
   in this PR (A4 — a LOG line alone is not tracked work).
2. **owns.code gains `.githooks/`**: the hook scripts land committed in this repo
   (dogfood) and in adopters (generated); budget-counted code needing an active
   owner. Asserted by test_init.py.
3. **Adopter mode, pinned across the checker/gate (C1/C5 — the two-mode rule)**:
   `product/baseline.json` present = ADOPTER MODE. In adopter mode (a) the gate's
   reverse-ownership exempts the vendored framework footprint (`bin/af`, `af_lib/`,
   `.githooks/`, `.github/workflows/ci.yml`, `CLAUDE.md`) — it is installed
   infrastructure, like `product/**`; (b) `check_budgets` is skipped — the budgets
   are THIS framework's own anti-accretion immune system, not limits we impose on
   adopters. The framework repo (no baseline) keeps full strictness on both. This
   is what makes the adoption commit pass the very gate it installs. Gate + checks
   changes are genuine F-002/F-003 co-changes (their tests + docs ride along).

## Design

### `af_lib/init.py` (~280 LOC estimate) — idempotent steps, each reports did/skipped

`af init [--upgrade]` runs ordered steps; every step is **idempotent** (exists →
`skip: <what>` line) so re-running is safe and self-hosting (running it on this very
repo) only adds what's missing:

1. **scaffold**: `product/features/`, `product/plans/`, `product/decisions/LOG.md`
   (header line), `product/BACKLOG.md` (`## Queue` + `## Ideas` skeleton), AND a
   first feature file `product/features/F-001-adopt-af.md` (backlog, empty owns,
   one `manual: true` requirement: read docs/adoption.md + spec the first real
   feature) — this is a worked example of the format AND the structural fix for
   C2: the anti-vacuous zero-features check stays untouched everywhere, and the
   adoption commit passes it honestly because one feature genuinely exists. No
   VISION stub — that's the adopter's product voice, not ours to generate.
2. **git hooks**: write `.githooks/pre-commit` and `.githooks/pre-push` (~10 lines
   each, `set -euo pipefail`, run `./bin/af check --fast --changed`), `chmod +x`,
   then the EXACT command `git config core.hooksPath .githooks` (the exact string
   F-006's PreToolUse allowlist will match — R3 there).
3. **ci.yml**: adopter template (checkout fetch-depth 0 → `./bin/af check --all
   --strict` → `--gate` on PRs / full-range re-gate on pushes → `af status`
   degraded-marker step). Exists → skip (never overwrite; `--upgrade` → `.new`).
   The template lives in init.py; the FRAMEWORK repo's own ci.yml legitimately
   differs (it also runs af's own pytest suite) — documented in docs/adoption.md,
   not a mirror file (generated per adopter, never synced).
4. **CLAUDE.md**: append exactly 5 lines, the `<!-- af -->` marker INLINE in the
   first appended line (C6 — append is exactly 5 lines, R1's "at most 5" holds);
   marker present anywhere → skip; file absent → created with the 5 lines. Content
   (A5): run `af status` first; the loop mechanism-agnostically (spec → plan →
   build → verify, see docs/adoption.md — no /af: command names pre-plugin);
   shipped = code+tests+docs match the spec; escalate via `blocked:`; waivers are
   `Sync-Waived:` commit trailers. THIS repo's CLAUDE.md gets the inline marker
   added to its existing status line (C3 — the dogfood run then genuinely skips;
   CLAUDE.md is NFR-001-owned, active owner, so the edit gates clean).
5. **baseline** (R2): STATE-based condition (C8/A2, order-independent): written iff
   `product/baseline.json` is absent AND `product/features/` contains zero feature
   files — i.e. the repo is in a pre-adoption state. Value = HEAD at init time
   (the adoption commit's PARENT — docs say so explicitly). Fresh `git init` with
   no HEAD: `skip: no HEAD yet (commit first, rerun af init)` — and the rerun now
   actually works (condition is state, not "what step 1 just did"). This repo
   (15 features): never written, full strictness retained.
6. **vendoring** (R3): copy `bin/af` + `af_lib/*.py` from the running checker's own
   source tree (`Path(__file__).parent`) into the target. Target == source (self-
   hosting) → skip. Existing differing files → skip with a `--upgrade` hint (never
   overwrite). Byte-identical → skip silently.
7. **self-verify** (R4): AFTER the steps — loud exit-1 report if ANY of: hooksPath
   config ≠ `.githooks`; hook files missing or not executable; ci.yml absent;
   vendored `bin/af` absent/not executable. Then EXECUTES `.githooks/pre-commit`
   in the target; probe PASS = hook exit 0 OR exit 1 whose output ends with the
   recognized `af check: N finding(s)` summary line (repo-state findings are the
   adopter's next steps, printed as such). ANY other outcome — `af: internal
   error`, tracebacks, wrong output shape, crashed vendored module — is a wiring
   failure → exit 1 (C4: a crashed checker is a partial install, never a pass).
8. **`--upgrade`** (R5): for ci.yml, `.githooks/*`, `bin/af`, `af_lib/*.py`: target
   differing from current template/source → write `<path>.new` + print one
   `diff <path> <path>.new` instruction per file; identical → skip. NEVER touches
   the originals; exit 0. Pinned (C7): `.new` files are staging artifacts — a later
   `--upgrade` MAY overwrite them ("never overwrites" in R5 means the originals);
   stated in docs + spec note, tested.

### Checker/CLI groundwork riding in this PR (genuine co-changes)

- `gate.py`: adopter-mode framework-footprint exemption (amendment 3a) —
  test_gate case + gates.md row.
- `checks.py`: `check_budgets` skipped in adopter mode (amendment 3b) —
  test_checks case + checks.md note.
- `cli.py` `changed_set`: third fallback for unborn HEAD (fresh `git init`):
  staged ∪ untracked only, no crash (C2's second half) — test_cli case.

### CLI + docs

`af init` subcommand in cli.py (F-002-owned — genuine co-change: test_cli smoke test
+ docs/checks.md cross-ref line). init errors are fail-CLOSED (exit 1 via main's
handler — init is not a dashboard). `docs/adoption.md`: greenfield + brownfield
walkthroughs, step table with idempotence semantics, baseline rules, vendoring/
upgrade contract, framework-repo-vs-adopter ci.yml difference, self-verify contract.

### Dogfood step (in this PR, after implementation)

First add the inline `<!-- af -->` marker to this repo's CLAUDE.md status line
(step-4 skip precondition, C3). Then run `af init` on THIS repo: expect skip-lines
for everything except `.githooks` install + hooksPath config (no baseline written —
15 features exist; no CLAUDE append — marker present; no scaffold/vendor — exists/
self). Commit the resulting `.githooks/`. Self-verify passes for real. Evidence in
the PR body: init output verbatim, before/after `af status` hooks line. The first
adopter-timeline test (R2's node) additionally simulates the FULL adoption commit
gated as `X...A` — the exact range C1 proved would fail — and asserts it passes
under amendment 3.

### Tests — the five nodes as named in the spec

tmp fixture repos: R1 fresh repo → all four deliverables present, CLAUDE.md append
==5 lines + marker idempotence (second run adds nothing, byte-compare), hooksPath
set; R2 brownfield fixture (pre-existing unowned code file, one commit) → init →
baseline.json points at adoption HEAD, then a gate range where the pre-existing file
is MODIFIED → grandfathered (no reverse_ownership finding), a NEW unowned file →
blocked (uses run_gate in-process — real consumption, not a mock); R3 vendored
bin/af + af_lib present, byte-identical to source, and `./bin/af check --fast` runs
in the fixture with an empty PATH-sandbox (no network assumption is structural);
R4 partial installs (delete hook file / unset hooksPath / remove ci.yml after init)
→ re-run self-verify → exit 1 naming the missing piece; healthy fixture → exit 0;
fresh-adoption zero-features case → probe passes while reporting the no-features
finding as next-step; R5 modify target ci.yml + a vendored file → `--upgrade` →
`.new` files exist, originals byte-unchanged, diff instructions printed, exit 0.

## What this deletes / defers

- Deletes: the `hooks: not wired` steady-state on this repo (hooksPath half).
- Defers: settings.json plugin reference + `/af:init` wrapper (F-007, named);
  hooks.json wiring (F-006); marketplace/PyPI (LOG'd re-entry unchanged);
  3-way upgrade merges (never — `.new` + diff is the contract).

## Risks

1. **Init overwrites something** → every step is skip-on-exists; only `--upgrade`
   writes, and only to `.new`. Tested by byte-compare assertions.
2. **Self-verify false-fail on fresh adoptions** (zero features) → probe separates
   wiring failures (loud exit 1) from repo-state findings (reported as next steps).
3. **Template drift vs framework ci.yml** → documented difference, not a mirror;
   the adopter template is asserted by R1's test, ours by F-002's.
4. **Vendored copies drift from source** → vendoring is byte-copy at init/upgrade
   time + `--upgrade` regenerates; version pinning = plugin version (F-007).

## Verification

Five R-nodes green locally + in CI; the PR passes the gate on its own range (flip
included — F-003 pattern); dogfood run on this repo committed with before/after
status evidence; grandfathering proven against the REAL gate (run_gate in-process).

## Review

Panel: critic + advocate, fresh contexts, round 1 of max 2. Critic: **revise**
(8 findings, C1–C8). Advocate: **qualified-yes** (7 findings, A1–A7). Synthesis:
accept findings, judge fixes; one round sufficed.

| # | Finding (condensed) | Disposition |
|---|---|---|
| C1 (blocker) | The adoption commit fails its own gate — installed framework files are post-baseline unowned code | **Accepted.** Adopter mode (amendment 3a): baseline present → framework footprint exempt from reverse-ownership; framework repo keeps full strictness; R2's node gates the real `X...A` adoption range |
| C2 (blocker) | Freshly installed pre-commit blocks the adoption commit (zero features; unborn-HEAD crash) | **Accepted.** Init scaffolds `F-001-adopt-af.md` (anti-vacuous check untouched, satisfied honestly) + `changed_set` unborn-HEAD fallback |
| C3 (major) | Dogfood run would append 5 redundant lines to our constitution + unowned-md finding | **Accepted.** Inline marker added to our existing CLAUDE.md line first (NFR-001-owned); dogfood run then genuinely skips |
| C4 (major) | Self-verify tolerating any exit-1 output = fail-open on a crashed checker | **Accepted.** Pass = exit 0 or recognized findings-summary line; internal errors are wiring failures |
| C5 (major) | Framework budgets imposed on adopter repos | **Accepted.** Adopter mode skips check_budgets (amendment 3b); our repo unaffected |
| C6 (minor) | Marker on its own line = 6 appended lines vs R1's ≤5 | **Accepted.** Marker inline in appended line 1; append == 5 |
| C7 (minor) | Second --upgrade must overwrite stale .new — vs R5's letter | **Accepted.** Pinned: "never overwrites" = originals; .new is a staging artifact; tested |
| C8/A2 (minor/major) | Baseline condition is a workflow-position proxy; rerun message was a dead path | **Accepted.** State-based condition (baseline absent AND zero features); rerun works; value = adoption commit's parent, documented |
| A1 (minor) | Involvement-mode presets silently omitted | **Accepted.** Defer named: F-007+ (init presets ride the plugin) |
| A4 (minor) | settings.json defer must be tracked work, not a LOG line | **Accepted.** Requirement added to F-007's feature file in this PR |
| A5 (minor) | CLAUDE.md loop line must not name pre-plugin /af: commands | **Accepted.** Mechanism-agnostic wording; waiver-trailer mechanism confirmed shipped (F-003) |
| A3/A6/A7 | Adopter ci.yml status step keep; one-file init.py; dogfood step in-scope | Endorsements; load-bearing set protected (probe executes the hook with the C4 rule; exact hooksPath command string; fail-closed init; .new contract; R2 against the real gate; idempotent skip-on-exists; offline vendoring test; dogfood evidence) |

Diff-critic round (post-build, verdict fix-first — findings D1–D5, all accepted):

| # | Finding | Disposition |
|---|---|---|
| D1 (blocker) | Adopter mode self-grantable: one PR minting baseline.json strips the footprint exemption onto itself (PROVEN) and any parseable-or-not baseline file disabled budgets (PROVEN) | **Accepted.** Exemption keyed on baseline-at-base OR genuine-adoption range (zero features at base); in-range baseline into an af-managed repo = blocking finding; budgets need a schema-valid baseline; attack regression tests added (the old exemption test had encoded the hole as intended behavior — rewritten) |
| D2 (blocker) | The candidate fails its own gate — F-005 still backlog while owning the new files | **Accepted.** Flipped in-progress in the implementation commit |
| D3 (major) | Dogfood step from the plan absent | **Accepted.** Executed post-fix: CLAUDE.md inline marker, real `af init` run, .githooks committed, evidence in PR body |
| D4 (minor) | init on a non-git dir scaffolds-then-crashes | **Accepted.** Early guard before any writes |
| D5 (minor) | CLAUDE-append-without-trailing-newline untested | **Accepted as noted** (behavior verified correct by the critic; coverage rides the next touch of test_init) |
