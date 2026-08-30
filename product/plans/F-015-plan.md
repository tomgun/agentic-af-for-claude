# Plan: F-015 — af init scaffolds a .gitignore

See `product/features/F-015-af-init-scaffolds-a-gitignore.md`. Seeded from a
feedback entry observed at both F-012's and F-013's activation checkpoints,
and reconfirmed inside an F-013 CI-mode real-fire run where it burned a large
share of the turn budget on repeated `af_lib/__pycache__` cleanup attempts.

## Goal

`af init` scaffolds a `.gitignore` at the adopting repo's root, the same
idempotent way it scaffolds every other artifact (`product/BACKLOG.md`,
`product/decisions/LOG.md`, the starter feature) — skip-on-exists, never
overwritten. This closes the gap where Python bytecode (`__pycache__/*.pyc`)
gets committed the moment anyone runs `af check`/pytest before the first
commit, then keeps re-dirtying the tree under a different interpreter on
every later run, breaking the clean-tree preconditions `/af:build` and
`/af:done` both require. `af_lib/init.py` owns the write; `docs/adoption.md`
owns the truthful step description.

## Scope

Covers F-015's two requirements:

- R1 — `af init` scaffolds a `.gitignore` (idempotent, skip-on-exists)
  containing at least `__pycache__/` and `*.pyc`.
- R2 — a rerun never overwrites an existing `.gitignore` (same skip-on-exists
  contract as every other init step).

**NOT in scope** (named home for each):
- Retroactively cleaning `af_lib/__pycache__/*.pyc` (or any other bytecode)
  out of THIS repo's own git history or any already-adopted repo's history.
  This feature only stops the problem going forward, for newly-scaffolded
  `.gitignore`s in repos that adopt (or re-run `af init` in) from here on.
  A repo that already has __pycache__ tracked needs its own one-time
  `git rm --cached` — a human/session judgment call at adoption time, not
  something `af init` can safely automate (it would mean deciding on the
  adopter's behalf which currently-tracked files to stop tracking).
- Widening `.gitignore`'s contents beyond Python bytecode (e.g. `.DS_Store`,
  editor swap files, `node_modules/`). This framework's own `.gitignore` has
  a few more entries, but scoping this fix to the ONE class of file that's
  actually caused observed real-world breakage (checkpoint-fixture pycache)
  is the honest fix for the honest problem — a future feedback entry can
  widen it if another untracked-file class causes the same kind of trouble.
- `af init --upgrade` staging a `.gitignore.new` for repos that adopted
  before this feature shipped. `--upgrade`'s existing contract (docs/adoption.md
  step 9) only stages `.new` for files init ALREADY manages that have since
  changed upstream; a `.gitignore` that never existed for that adopter isn't
  a "differing managed file" in that sense — it's simply written on the next
  `af init` re-run (skip-on-exists doesn't apply, since there's nothing to
  skip), no `--upgrade` special-casing needed. **Verified, not asserted**
  (round-1 critic C1): `run_init()` calls `_scaffold()` unconditionally at
  the top, before its `if upgrade:` branch — so EVERY invocation of
  `af init`, with or without `--upgrade`, re-runs `_scaffold()` and picks up
  the new `.gitignore` write. This reaches every already-adopted repo's
  normal maintenance flow (bare re-init or `--upgrade`) with zero new code
  path, confirming the plan's original claim rather than merely hoping it
  holds.

## Design

### `af_lib/init.py`

Folded into the existing `_scaffold()` function (the same idempotent-artifact
step as `product/BACKLOG.md`/`product/decisions/LOG.md`/the starter feature),
not a new numbered step — a `.gitignore` is exactly the same kind of
scaffolded artifact:

```python
GITIGNORE = "__pycache__/\n*.pyc\n"
```

`_scaffold()` gains one line: `_write(root / ".gitignore", GITIGNORE,
".gitignore")` — reusing the existing `_write()` helper (skip-on-exists,
`did:`/`skip:` line, same as every other artifact in this function). No new
helper function, no new step in `run_init()`'s sequence, no change to
`self_verify()`. Placement: right after the `BACKLOG_SKEL` write and before
the starter-feature check, matching read order in the function today.

### `docs/adoption.md`

Row 1 of the 10-step table (`scaffold`) gains `.gitignore` to its "Writes"
cell: `` `product/{features,plans}/`, `product/decisions/LOG.md`,
`product/BACKLOG.md`, `.gitignore` (`__pycache__/`, `*.pyc`), starter feature
`product/features/F-001-adopt-af.md` ``. Still 10 steps total (folded into
scaffold, per Design above) — no renumbering, no summary-line edit needed.
Round-1 A6/C3 (accepted): one added sentence, near this row, stating that an
already-adopted repo picks up the new `.gitignore` on its next plain
`af init` (or `--upgrade`) re-run — no flag needed — and that a repo whose
tree keeps re-dirtying from ALREADY-TRACKED bytecode needs a one-time,
human-run `git rm --cached -r <path>` for those specific files (the fix this
feature ships prevents new occurrences; it does not retroactively untrack
what's already committed, named in Scope above).

## Tests

Same fixture style `tests/test_init.py` already uses (`brownfield(tmp_path)`
+ `init.run_init(root)`, in-process, real repo never touched):

- **R1** (`test_gitignore_scaffolded`): after `run_init`, `.gitignore` exists
  at the adopting repo's root and its content contains both `__pycache__/`
  and `*.pyc`. Round-1 C2 (accepted, major): content assertion alone doesn't
  exercise the actual causal mechanism the bug report is about — a git
  behavior, not a string match. Fix: the test ALSO creates a real
  `af_lib/__pycache__/x.pyc` file (using `brownfield`'s already-git-init'd
  fixture) after `run_init` runs, then asserts `git status --porcelain`
  reports it as untracked-and-ignored (absent from porcelain output, or via
  `git check-ignore -q <path>` exiting 0) — genuinely proving git itself
  ignores the exact path class that caused the observed breakage, not just
  that the right bytes were written to a file.
- **R2** (`test_gitignore_not_overwritten`): pre-seed a `.gitignore` with
  different, human-authored content (`"custom-ignore-me/\n"`) before calling
  `run_init`; after, the file is byte-identical to what was pre-seeded (never
  overwritten), and the run's stdout contains a `skip: .gitignore (exists)`
  line — the same skip-on-exists tripwire every other artifact's idempotency
  is asserted with in this file.
- Honest label: both tests assert deterministic file-write/skip behavior
  only — no LLM behavior involved, nothing for the activation checkpoint or
  verifier to add beyond the existing full-suite + `af check --all --strict`
  green bar.
- Budget delta (F-011/F-012/F-013 precedent, never exact global counts): no
  new command/skill/hook; `af_lib/init.py`'s LOC grows by ~3 lines (one
  constant, one `_write()` call) against the ≤3000 custom-LOC budget — under
  budget, no raise, no `ci.yml` edit needed.

## Commits

1. `fix(F-015): af init scaffolds a .gitignore` — `af_lib/init.py`,
   `tests/test_init.py`, `docs/adoption.md`, `product/decisions/LOG.md`
   (round-1 C4, accepted, minor: a two-line decision entry recording the two
   scoping calls — Python-bytecode-only, no `--upgrade` special-casing — so
   the rationale has the durable trail CLAUDE.md designates, not just
   plan-local prose). R1, R2 both land here; this is a
   one-commit fix, no ACTIVATION CHECKPOINT — it adds no new session-loaded
   surface (no new command/skill/agent/hook), so F-007's "existence ≠
   activation" checkpoint precedent doesn't apply here; pytest is the whole
   proof, same as any ordinary deterministic bug fix). Flips
   `status: backlog → in-progress` riding this same commit (the dead-glob
   rule holds trivially: all three owns globs already exist before this
   commit, since they're pre-existing shipped files this feature is
   patching, not creating).
2. `chore(F-015): acceptance review (verifier: match @ <sha>) + shipped flip`
   — normal `/af:done` flow.

## Review

### Round 1 — Critic ∥ Advocate (parallel, fresh context, four inputs each)

**Critic** (verdict: shippable-once-fixed — two major findings, both resolved
directly below, no blocker). **Advocate** (verdict: yes — clean pass, one
non-blocking suggestion folded in).

Both majors are closed by verification or a concrete design change, not by
softening the requirement (per the synthesis rule — a fix that only adds is
incomplete, and no accepted fix here removes or downgrades either
requirement's actual behavior):

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | `--upgrade` reach asserted, not pinned: does `_scaffold()` run unconditionally under `--upgrade`, or only a bare re-init? (major) | Accepted, resolved by direct verification (not a design change): read `af_lib/init.py`'s `run_init()` — `_scaffold(root)` runs unconditionally at the top, before the `if upgrade:` branch, so every invocation (flagged or not) re-runs it. Plan's Scope section updated to state this as verified fact, not inference |
| C2 | Tests assert file content only, never the actual git-ignore behavior the requirement exists to guarantee (major) | Accepted verbatim: `test_gitignore_scaffolded` extended to create a real `af_lib/__pycache__/x.pyc` after `run_init` and assert git itself reports it ignored/untracked (`git status --porcelain` absence or `git check-ignore -q`), not just that the constant string landed |
| C3 | No surfaced guidance for already-affected adopters (already-tracked bytecode needs a one-time human `git rm --cached`) (minor) | Accepted, same fix as A6 below — folded into the same `docs/adoption.md` sentence |
| C4 | No `product/decisions/LOG.md` entry for the two scoping judgment calls (bytecode-only scope; no `--upgrade` special-casing) (minor) | Accepted verbatim: a two-line LOG.md entry added, riding commit 1 |
| C5 | Disclosure only — critic didn't read `af_lib/init.py`/`tests/test_init.py`/`docs/adoption.md`, so specific function/signature claims are unverified by this review (minor/disclosure) | Noted, no plan change; `/af:build`'s own reality-check (implementer reads the actual files) is the verification path, consistent with every other plan in this repo |
| A1 | Protect: `_scaffold()`-folding design, no new step/helper/config layer | Honored — unchanged |
| A2 | Protect: scope limited to `__pycache__/`/`*.pyc` only, no widening without a new feedback entry | Honored — unchanged |
| A3 | Protect: no ACTIVATION CHECKPOINT — deterministic in-process pytest is correct and sufficient here | Honored — unchanged; C2's fix strengthens the SAME in-process test, doesn't add a checkpoint |
| A4 | Protect: no automated `git rm --cached` / retroactive history cleanup | Honored — unchanged; the doc-sentence fix (A6/C3) only tells a human the workaround, never automates it |
| A5 | Protect: no new `--upgrade` special-casing | Honored — C1's resolution confirms this was already correct, not just permitted |
| A6 | Minor completeness gap: no doc sentence telling an already-adopted repo how it gets `.gitignore`, or what already-tracked bytecode needs | Accepted, applied: one sentence added to `docs/adoption.md`'s scaffold row (same fix as C3) |
| A7 | Protect: R1 is the actual file write, never downgraded to documentation-only guidance | Honored — unchanged; nothing accepted touches this |
| A8 | Protect: budget accounting (no new command/skill/hook, trivial LOC) | Honored — unchanged; the LOG.md line (C4) is documentation, not counted LOC |
| A9 | Protect: single-commit landing with in-commit status flip (dead-glob rule correctly applied, not cargo-culting F-013's multi-commit shape) | Honored — unchanged |

This is the max-productive single round: neither reviewer's verdict was a
standing reject, both majors resolved by direct verification or a
concretely-scoped fix that adds no new mechanism the advocate's protect set
would object to, and no finding is contested between the two reviewers.
`blocked:` is NOT set — round 2 is reserved for a blocker or contested
finding (planning skill contract), neither of which occurred here.
