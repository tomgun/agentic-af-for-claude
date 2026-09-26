---
summary: "af init — one-command adoption: the 10 idempotent steps, adopter mode, baseline semantics, plugin reference, vendoring/upgrade contract, self-verified activation; the discovery phase (--discovery, --test, --setup) and graduation (--graduate) — the prototype-first lifecycle"
---

# Adopting af (`af init`)

`af init` is one command that leaves the walls actually **standing** in an adopting
repo — not merely present. Every step is idempotent (already done → a `skip:` line),
so re-running is always safe; init never overwrites an existing file (only
`--upgrade` writes updates, and only to `<path>.new`) — with one provable exception:
graduation may replace a file every byte of which init itself wrote (below). The exit
code is the self-verify verdict: 0 means the wiring demonstrably fires.

A repo that is still a prototype starts in the **discovery phase** instead
(`af init --discovery`, the last section of this page): no specs, no gates, a
tests-only CI, and one command — `af init --graduate` — to arrive at the formal
adoption below when the product turns real.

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
| 3 | CI | `.github/workflows/ci.yml` (adopter template) | skip-on-exists — never overwritten; `--upgrade` stages `.new`; the one exception is graduation replacing an init-owned discovery ci.yml (below) |
| 4 | CLAUDE.md | appends exactly 5 lines, the `<!-- af -->` marker inline in appended line 1; absent file → created with the 5 lines | marker anywhere in the file → skip |
| 5 | plugin reference (F-007) | entry-level merge into `.claude/settings.json`: `extraKnownMarketplaces["agentic-af"]` (github source) + `enabledPlugins["af@agentic-af"] = true` — sibling entries preserved | per-entry skip-on-exists; an explicit `false` is user intent, never re-enabled; an unparseable/non-object file is reported and **never overwritten**. Teammate onboarding truth: on clone + trust the marketplace registers and Claude Code surfaces a **one-step install** — never a silent auto-install (see [plugin](plugin.md)) |
| 6 | `--mode` only (F-007) | merges `{"mode": <tech-lead\|visionary\|autonomous>}` into `product/af.json` (ADR-002 preset; consumed by F-013) | no flag → no write (absent mode IS tech-lead); same mode → skip; the af.json **commit** needs a decisions line (gate rule) |
| 7 | baseline | `product/baseline.json` = `{"commit": "<HEAD sha>"}` | written iff baseline absent AND no feature files beyond the scaffolded starter AND HEAD exists; no HEAD → `skip: no HEAD yet (commit first, rerun af init)` |
| 8 | vendoring | `bin/af` (+x) + `af_lib/*.py`, byte-copied from the running checker's own source | target == source (self-hosting) → skip; existing identical → skip; existing **differing** → skip with an `--upgrade` hint |
| 9 | `--upgrade` only | `<path>.new` for each differing managed file + one `diff <path> <path>.new` line each | identical/absent targets skipped; originals never touched; a later `--upgrade` may overwrite a stale `.new` |
| 10 | self-verify | nothing — probes (incl. the specific `enabledPlugins["af@agentic-af"]` entry — mere key presence would pass a silent non-install; and a CLAUDE.md still opening the af block with the discovery phase's first line while the repo is formal → `self-verify: FAIL — CLAUDE.md still carries the discovery block; replace it with the formal 5 lines, then rerun ./bin/af init` — prose merely mentioning the phase never trips it), then **executes** the pre-commit hook | always runs; the exit code |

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
`af_lib/*.py`) that differ from the current templates/source — for `ci.yml`, the
adopter template plus the carried project-test job whenever the `# af-test-command`
anchor exists, so a graduated repo is never perpetually staged — are staged as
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

## Prototype first: the discovery phase

Products rarely start as products. A repo whose design pivots daily gets nothing
from specs, a review panel and a verifier — but it still deserves the code-quality
and security lenses, a test-first rule and a decision trail, so that the day it
becomes real is cheap. The discovery phase is that: **lightness in content, never
in enforcement**. Three gate-free artifacts (`product/VISION.md`,
`product/decisions/LOG.md`, `product/BACKLOG.md` Ideas) plus dated proto-plans,
a spec-less `/af:build "<task>"` that runs the same fresh implementer with the
same lenses, and a CI whose one job runs the project's tests. The phase is one
committed fact — `"phase": "discovery"` in `product/af.json` (an absent key IS
the formal phase; `"formal"` is never a value) — read by `af check`, `af status`
and the gate's schema check through the one reader `af_lib.init.read_phase`.

### Starting in discovery

```
git init my-game && cd my-game
<path-to-framework>/bin/af init --discovery \
    --setup 'pip install pytest' \
    --test 'python3 -m pytest -q || [ $? -eq 5 ]'
git add -A && git commit -m "start in discovery"
```

`--test CMD` is the CI test command and `--setup CMD` the dependency-install line:
each is exactly one non-empty shell line (argparse exit 2 otherwise; both require
`--discovery`). They are run by GitHub's `run:` and, once, by init — a shell line
by contract, never argv-split (feature `test:` nodes are the argv-split ones, see
[checks](checks.md)). pytest exits 5 with nothing collected, so a first prototype
typically wants the `|| [ $? -eq 5 ]` form above. `--mode` combines with
`--discovery`.

| Step | Writes | Skip / refusal rule |
|---|---|---|
| vision | `product/VISION.md` — a rough template with `## What & why`, `## Who`, `## Not now` (graduation harvests from it) | skip-on-exists |
| trail | `product/decisions/LOG.md`, `product/BACKLOG.md` (`## Queue`, `## Ideas`), `product/plans/`, `.gitignore` | skip-on-exists |
| CI | `.github/workflows/ci.yml`: the same read-only-token head as the adopter template (`permissions: contents: read`) and ONE job, `tests` — checkout, the `--setup` line, the `--test` line; **no `af` step**. Each command sits in a `run: \|` block scalar directly under its anchor comment, `# af-setup-command` / `# af-test-command`, so a command holding `: `, `#` or quotes cannot break the YAML, and `af_lib.init.discovery_test_command` reads the first non-blank line after the anchor's `run: \|` — the one grammar `af status` renders as `Test` and `/af:build` reads; nothing re-parses ci.yml by eye. Without a flag the slot holds a placeholder: the test placeholder is `echo "af: set this project's test command — af init --discovery --test CMD" && exit 1` (red until set — never a vacuous green), the setup placeholder is `true  # af: dependency install — af init --discovery --setup CMD` | skip-on-exists. A rerun with `--test`/`--setup` replaces exactly the placeholder line (`did: ci.yml test command set`); a command already set wins over the flag — `skip: ci.yml test command already set (<current command>) — --test not applied; edit .github/workflows/ci.yml by hand` |
| CLAUDE.md | appends the 5-line **discovery** block, marker inline in line 1; it names `/af:build "<task>"` and the graduation commands on purpose — the route IS the phase's value | marker anywhere → skip |
| plugin reference | as formal step 5 | as formal step 5 |
| phase | merges `{"phase": "discovery"}` (+ `"mode"` with `--mode`) into `product/af.json` | `skip: product/af.json (phase already discovery)` |
| vendoring | as formal step 8 | as formal step 8 |
| self-verify | nothing — probes af.json's phase, ci.yml, the plugin entry, `bin/af` +x, the af block; then **executes** `./bin/af check --fast` and requires exit 0 (a `no features found` red here means the vendored checker did not read the phase — existence ≠ activation). Then either `note: CI test command is the placeholder — CI is red until set`, or — only on an invocation that passed `--test` — the command runs ONCE: `note: running test command once (timeout 300 s)`, `bash -e -o pipefail -c CMD` with stdin closed, the last 10 lines of output indented, then `note: test command exited N` (or `note: test command timed out after 300 s`) | always; **init's exit code is the scaffold's verdict, never the suite's** — the note is informational |

Not written, by design: `product/features/`, `product/baseline.json`, `.githooks/`,
`core.hooksPath` — nothing that assumes a spec exists. A rerun writes nothing and
prints the `skip:` lines plus the self-verify report; the suite runs only when
`--test` is passed on that invocation. Refused with `error: already af-managed —
discovery is for a pre-adoption repo (af init wrote nothing)`: any feature file,
a baseline, a `.githooks/` directory, or a CLAUDE.md whose af block is anything
other than the discovery block. The reverse holds too: a plain `af init` in a
discovery repo is refused (`error: repo is in the discovery phase — graduate with
./bin/af init --graduate`), because the formal scaffold would strand the repo
between phases.

### Working in discovery

- `/af:build "<task>"` builds every prototype task ([workflow](workflow.md)):
  the session writes a dated proto-plan `product/plans/YYYY-MM-DD-proto-<slug>.md`
  BEFORE any code, one fresh implementer runs with the full lens set plus a
  test-first rule (the always-on code-quality and security lines; discovery
  has no `lenses:` field, so the Feature lenses line and the specialist
  review are absent), the verify-fix loop runs the CI test command, and one
  `- <date> [proto] <slug>: <decision>` line lands in `product/decisions/LOG.md`
  — plan + tests + code + LOG line as one human-approved commit. `/af:build
  F-NNN` refuses: there are no features to build.
- Later ideas go to `product/BACKLOG.md` Ideas (`af backlog idea`); decisions to
  the LOG. Neither is gated.
- `./bin/af status` is the discovery dashboard ([status](status.md)): recent
  proto-plans, uncommitted ones (`WIP`), every open question, the trail counts,
  the `CI` pull check on the last run (`(behind: not HEAD)` when the run is not
  your HEAD), the `Test` command, `Checks`, and the graduation command.
- `af check --all --strict` passes with zero feature files and fails naming any
  feature file that appears (`graduate first`); budgets are silent.

Two sentences to hold onto. **In discovery ONLY the tests-pass CI enforces**:
no git hook runs, no gate exists, and `af check` has nothing to judge — the
proto-plan-first rule, the test-first rule and the refusal of a unit that
touches none of its proto-plan's "Tests to write" paths are best-effort session
behaviour, observed at the activation checkpoint, never a wall. **An open
question is answered by removing or striking its line** (`~~struck~~`, or
`- [x]` checked) under the proto-plan's `## Open` heading in the commit that
resolves it — `Open for you` on the dashboard is the discovery phase's
`blocked:`.

### Graduating

One human decision turns the prototype into a product. Run it as the **first
commit of a fresh branch off `main`**, so the baseline it mints (= that `main`
tip) is an ancestor of the graduation PR's base; a baseline minted after other
branch commits is the gate's "baseline set inside the range" finding — surfaced,
not special-cased.

```
git switch -c graduate main
./bin/af init --graduate
git add -A && git commit -m "graduate: discovery → formal"
# next: /af:spec --harvest, then /af:done --harvest, then open the PR
```

Refused before any write (`error:` + exit 1; the repo stays in discovery, so a
fixed repo graduates on the rerun): `product/af.json` unparseable or carrying an
unknown phase; not in the discovery phase; any feature file present (remove or
relocate it); an af block in CLAUDE.md that is neither the verbatim 5-line
discovery block nor absent (restore it or delete the block); no commits yet
(`commit the prototype, then rerun ./bin/af init --graduate`).

| # | Step | What happens |
|---|---|---|
| 1 | interruption note | `note: if interrupted after this point, finish with ./bin/af init` — once the key is gone `--graduate` refuses, and the formal, idempotent `af init` completes a half-graduated repo |
| 2 | phase | `phase` is dropped from `product/af.json`; a file left `{}` is deleted (`did: product/af.json (phase dropped — file removed, no keys left)`); a `mode` survives alone |
| 3 | decision line | `product/decisions/LOG.md` gains `- <date> [graduate] discovery → formal; baseline <sha12>; harvest next (/af:spec --harvest, then /af:done --harvest); the graduation PR carries every harvested feature — logged exception to one-feature-one-PR (F-020)` — the gate's decisions-line rule for af.json/baseline.json changes, satisfied structurally |
| 4 | CLAUDE.md | the discovery block is replaced by the formal 5 lines (`did: CLAUDE.md (discovery block → formal block)`); an absent block gets the formal one in step 6 |
| 5 | ci.yml | BOTH paths below |
| 6 | the formal steps | steps 1–10 of the formal table: `product/features/` with the starter (the honest zero-features fix — the graduation commit itself passes the wall), hooks + `core.hooksPath`, ci.yml skipped, CLAUDE.md skipped (marker), plugin reference skipped, `product/baseline.json` = HEAD at graduation (the prototype's last commit — everything in it grandfathered), vendoring, the formal self-verify. Exit = its verdict |

The graduated `ci.yml` is the adopter `wall` job followed by the discovery `tests`
job carried verbatim (its `--setup`/`--test` commands and anchors intact — the
project's tests keep running after graduation, and the anchor keeps
`discovery_test_command` and `--upgrade`'s comparison resolving). Two paths:

1. **Hand-edited ci.yml — staged as `.new`, then applied by you.** Any file that
   is not byte-identical to init's own discovery template with its current
   anchor commands is left untouched; the graduated content is staged as
   `.github/workflows/ci.yml.new` (`did: staged .github/workflows/ci.yml.new —
   review with: diff .github/workflows/ci.yml .github/workflows/ci.yml.new`)
   and init prints `todo: apply ci.yml.new before /af:done --harvest`. Review
   the diff, port your extra steps into the `.new`, `mv` it over `ci.yml`, and
   commit — the graduation PR must run the gate that licenses its flips, so
   `/af:done --harvest` refuses while a `.new` exists.
2. **Init-owned ci.yml — overwritten.** When every byte is init's own (the normal
   state when both commands were set through `--setup`/`--test` rather than by
   hand), the file is replaced with the graduated content (`did: ci.yml
   (discovery → adopter wall + project tests)`): init-owned bytes replacing
   init-owned bytes is not rewriting a human edit. This is the one exception to
   "init never overwrites".

Then the harvest: `/af:spec --harvest` proposes one feature file per observed
capability from the code, the LOG, the proto-plans and the Ideas, and `/af:done
--harvest` lands each one `shipped` with a verifier-written acceptance review —
one review+flip commit per feature, all in the graduation PR. That is the logged
exception to one-feature-one-PR, licensed by the gate running in the PR's CI over
a genuine-adoption range ([gates](gates.md), "Harvested features"); a harvested
feature with empty `owns.tests` is named by `af retro` under `unwatched`
([retro](retro.md)). Graduation is one-way: a repo that wants to prototype again
does it in a new repo, the same rule as "no single PR can downgrade a strict
repo".
