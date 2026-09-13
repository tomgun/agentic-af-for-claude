---
summary: "af init — one-command adoption: the 10 idempotent steps, adopter mode, baseline semantics, plugin reference, vendoring/upgrade contract, self-verified activation"
---

# Adopting af (`af init`)

`af init` is one command that leaves the walls actually **standing** in an adopting
repo — not merely present. Every step is idempotent (already done → a `skip:` line),
so re-running is always safe; init never overwrites an existing file (only
`--upgrade` writes updates, and only to `<path>.new`). The exit code is the
self-verify verdict: 0 means the wiring demonstrably fires.

## Greenfield walkthrough (brand-new repo)

```
git init my-product && cd my-product
<path-to-framework>/bin/af init     # scaffolds everything; baseline skipped:
                                    #   skip: no HEAD yet (commit first, rerun af init)
git add -A && git commit -m "adopt af"
./bin/af init                       # rerun: writes product/baseline.json (= HEAD)
git add product/baseline.json && git commit -m "baseline"
```

With no HEAD there is no commit to record, so the baseline step prints the skip
above and the rerun — a state-based condition, not a workflow position — writes it.
In this flow the baseline is the adoption commit itself (nothing predates it).

## Brownfield walkthrough (existing code)

```
cd existing-repo                    # HEAD = X, no product/ yet
<path-to-framework>/bin/af init     # all 10 steps; baseline.json -> {"commit": X}
git add -A && git commit -m "adopt af"   # the adoption commit A
```

The baseline value is **the adoption commit's parent** (HEAD at init time): every
file already in the tree at X is grandfathered — only files added or modified after
the baseline need an owner. The gate additionally requires the baseline commit to be
an ancestor of any gated range's base, so a baseline can never be minted inside the
range it excuses (see [gates](gates.md)).

## The 10 steps

| # | Step | Writes | Idempotence / skip rule |
|---|---|---|---|
| 1 | scaffold | `product/{features,plans}/`, `product/decisions/LOG.md`, `product/BACKLOG.md`, `.gitignore` (`__pycache__/`, `*.pyc`), starter feature `product/features/F-001-adopt-af.md` | each artifact skip-on-exists; the starter is created only when **no** feature files exist |
| 2 | git hooks | `.githooks/pre-commit`, `.githooks/pre-push` (+x), then exactly `git config core.hooksPath .githooks` | files skip-on-exists (exec bit re-ensured); config skipped when already `.githooks` |
| 3 | CI | `.github/workflows/ci.yml` (adopter template) | skip-on-exists — never overwritten; `--upgrade` stages `.new` |
| 4 | CLAUDE.md | appends exactly 5 lines, the `<!-- af -->` marker inline in appended line 1; absent file → created with the 5 lines | marker anywhere in the file → skip |
| 5 | plugin reference (F-007) | entry-level merge into `.claude/settings.json`: `extraKnownMarketplaces["agentic-af"]` (github source) + `enabledPlugins["af@agentic-af"] = true` — sibling entries preserved | per-entry skip-on-exists; an explicit `false` is user intent, never re-enabled; an unparseable/non-object file is reported and **never overwritten**. Teammate onboarding truth: on clone + trust the marketplace registers and Claude Code surfaces a **one-step install** — never a silent auto-install (see [plugin](plugin.md)) |
| 6 | `--mode` only (F-007) | merges `{"mode": <tech-lead\|visionary\|autonomous>}` into `product/af.json` (ADR-002 preset; consumed by F-013) | no flag → no write (absent mode IS tech-lead); same mode → skip; the af.json **commit** needs a decisions line (gate rule) |
| 7 | baseline | `product/baseline.json` = `{"commit": "<HEAD sha>"}` | written iff baseline absent AND no feature files beyond the scaffolded starter AND HEAD exists; no HEAD → `skip: no HEAD yet (commit first, rerun af init)` |
| 8 | vendoring | `bin/af` (+x) + `af_lib/*.py`, byte-copied from the running checker's own source | target == source (self-hosting) → skip; existing identical → skip; existing **differing** → skip with an `--upgrade` hint |
| 9 | `--upgrade` only | `<path>.new` for each differing managed file + one `diff <path> <path>.new` line each | identical/absent targets skipped; originals never touched; a later `--upgrade` may overwrite a stale `.new` |
| 10 | self-verify | nothing — probes (incl. the specific `enabledPlugins["af@agentic-af"]` entry — mere key presence would pass a silent non-install), then **executes** the pre-commit hook | always runs; the exit code |

An already-adopted repo that predates the `.gitignore` step picks it up on its
next plain `af init` (or `--upgrade`) re-run — no flag needed, since `_scaffold()`
runs unconditionally on every invocation. This only stops NEW bytecode from being
tracked going forward; a repo whose tree keeps re-dirtying from ALREADY-TRACKED
`__pycache__`/`*.pyc` needs a one-time, human-run `git rm --cached -r <path>` for
those specific files — this feature doesn't retroactively untrack git history.

## Adopter mode

A schema-valid `product/baseline.json` = adopter mode, pinned across the checker
and gate:

- the gate's `reverse_ownership` exempts the installed framework footprint
  (`bin/af`, `af_lib/`, `.githooks/`, `.github/workflows/ci.yml`, `CLAUDE.md`) —
  it is installed infrastructure, like `product/**`. This is what makes the adoption
  commit pass the very gate it installs.
- `budgets` is skipped — the budgets are the framework's own anti-accretion immune
  system, not limits on adopters ([checks](checks.md)). A garbage baseline never
  disables budgets (fail-closed).

**Adopter mode is not self-grantable.** The gate honors it only when the baseline
existed at the gated base, or the range is a genuine adoption (zero feature files
at base — what `af init` on a pre-af repo produces). Introducing baseline.json into
a repo that already has feature files is a blocking finding: no single PR can
downgrade a strict repo. The rare brownfield repo with a pre-existing unrelated
`product/features/*.md` must remove/relocate those files before adopting. The
framework repo itself has no baseline and keeps full strictness.

## The first CI run

The first CI run is **green, honestly**: the scaffolded starter feature
(`F-001-adopt-af`, backlog, one manual requirement) satisfies the anti-vacuous
zero-features check without weakening it anywhere, the baseline grandfathers all
pre-existing code, and adopter mode exempts the installed footprint. There is no
red-until-first-feature phase. Your real next step is the starter's requirement:
spec the first real feature, then retire the starter. New unowned code added after
adoption blocks immediately — that is the point.

## Vendoring + upgrade contract

`af init` byte-copies `bin/af` and `af_lib/*.py` from its own source tree so hooks
and CI run with **no network and no package manager** — the checker is pinned at the
bytes you adopted. Upgrades: run `af init --upgrade` from a newer framework checkout
(or the newer vendored copy). Managed files (`ci.yml`, `.githooks/*`, `bin/af`,
`af_lib/*.py`) that differ from the current templates/source are staged as
`<path>.new` with a printed `diff` instruction; you merge deliberately and delete
the `.new`. Originals are **never** touched by `--upgrade`; `.new` files are staging
artifacts and a later `--upgrade` may overwrite a stale one.

## Self-verified activation (existence ≠ activation)

After the steps, self-verify fails loudly (exit 1, each missing piece named) if any
of: `core.hooksPath` ≠ `.githooks`; a hook file is missing or not executable;
`ci.yml` is absent; `bin/af` is absent or not executable. It then **executes**
`.githooks/pre-commit`. Pass = hook exit 0, or exit 1 whose output ends with the
recognized `af check: N finding(s)` summary — repo-state findings are your next
steps, printed as such. Any other outcome (`af: internal error`, a traceback, a
crashed vendored module, wrong output shape) is a **wiring failure** and exits 1:
a crashed checker is a partial install, never a pass.

## Framework repo vs adopter ci.yml

The adopter template runs the wall (`./bin/af check --all --strict` with the
diff gate on PR ranges and full-range re-gates on pushes) plus the `af status`
degraded-marker step. The framework repo's own `ci.yml` legitimately differs — it
also runs af's own pytest suite. Both declare a read-only token (`permissions:
contents: read`): requirement tests execute repository code, so the token they can
see grants nothing beyond checkout. The template is generated per adopter by init and
is never a synced mirror of the framework's file.
