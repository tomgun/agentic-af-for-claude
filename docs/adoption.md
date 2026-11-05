---
summary: "af init — one-command adoption: the 11 idempotent steps, adopter mode, baseline semantics, plugin reference, vendoring/upgrade contract, the docs the agents read (managed, seeded, not shipped), self-verified activation; the discovery phase (--discovery, --test, --setup), the graduating phase it opens and the finish that closes it (--graduate, twice) — the prototype-first lifecycle"
---

# Adopting af (`af init`)

`af init` is one command that leaves the walls actually **standing** in an adopting
repo — not merely present. Every step is idempotent (already done → a `skip:` line),
so re-running is always safe; init never overwrites an existing file (only
`--upgrade` writes updates, and only to `<path>.new`) — with one provable exception:
graduation may replace a file every byte of which init itself wrote (the discovery
ci.yml and pre-commit hook, below). The exit
code is the self-verify verdict: 0 means the wiring demonstrably fires.

Which command comes first: a new product with no vision runs `/af:kickoff`
first (it runs `af init` at its exit); an existing codebase runs `/af:init`.
Kickoff is described in [kickoff.md](kickoff.md).

A repo that is still a prototype starts in the **discovery phase** instead
(`af init --discovery`, the last section of this page): no specs, no owns gates, a
CI running the project's tests, one wall — the trace check, in a pre-commit hook and
in CI — and one command — `af init --graduate` — that opens the **graduating
phase** when the product turns real and, run again once every feature is shipped or
retired and watched, finishes it into the formal adoption below.

## Greenfield walkthrough (brand-new repo)

```
git init my-product && cd my-product
<plugin>/bin/af init                # scaffolds everything; baseline skipped:
                                    #   skip: no HEAD yet (commit first, rerun af init)
git add -A && git commit -m "adopt af"
./bin/af init                       # rerun: writes product/baseline.json (= HEAD)
git add product/baseline.json && git commit -m "baseline"
```

With no HEAD there is no commit to record, so the baseline step prints the skip
above and the rerun — a state-based condition, not a workflow position — writes it.
In this flow the baseline is the adoption commit itself (nothing predates it).
`<plugin>` is the installed plugin's directory (`/af:init` runs its `bin/af`): the
first run and every `--upgrade` need the plugin's binary, because the docs it installs
are read from the `docs/` beside it ([Docs the agents read](#docs-the-agents-read));
the vendored `./bin/af init` reruns everything else.

## Brownfield walkthrough (existing code)

```
cd existing-repo                    # HEAD = X, no product/ yet
<plugin>/bin/af init                # all 11 steps; baseline.json -> {"commit": X}
git add -A && git commit -m "adopt af"   # the adoption commit A
```

The baseline value is **the adoption commit's parent** (HEAD at init time): every
file already in the tree at X is grandfathered — only files added or modified after
the baseline need an owner. The gate additionally requires the baseline commit to be
an ancestor of any gated range's base, so a baseline can never be minted inside the
range it excuses (see [gates](gates.md)).

## The 11 steps

| # | Step | Writes | Idempotence / skip rule |
|---|---|---|---|
| 1 | scaffold | `product/{features,plans}/`, `product/decisions/LOG.md`, `product/BACKLOG.md`, `.gitignore` (`__pycache__/`, `*.pyc`), starter feature `product/features/F-001-adopt-af.md` | each artifact skip-on-exists; the starter is created only when **no** feature files exist |
| 2 | git hooks | `.githooks/pre-commit`, `.githooks/pre-push` (+x), then exactly `git config core.hooksPath .githooks` | files skip-on-exists (exec bit re-ensured); config skipped when the repo-local value (`git config --local`) is already `.githooks` |
| 3 | CI | `.github/workflows/ci.yml` (adopter template) | skip-on-exists — never overwritten; `--upgrade` stages `.new`; the one exception is graduation replacing an init-owned discovery ci.yml (below) |
| 4 | CLAUDE.md | appends exactly 5 lines, the `<!-- af -->` marker inline in appended line 1; absent file → created with the 5 lines | marker anywhere in the file → skip |
| 5 | plugin reference (F-007) | entry-level merge into `.claude/settings.json`: `extraKnownMarketplaces["agentic-af"]` (github source) + `enabledPlugins["af@agentic-af"] = true` — sibling entries preserved; with `--statusline` the same merge adds `statusLine = {"type": "command", "command": "./bin/af statusline"}` (`did:` + `note:`, or one of the two `skip:` lines), without it a `hint:` line when none is wired ([the status bar](#the-status-bar-af-init---statusline)) | per-entry skip-on-exists; an explicit `false` is user intent, never re-enabled; an unparseable/non-object file is reported and **never overwritten**. Teammate onboarding truth: on clone + trust the marketplace registers and Claude Code surfaces a **one-step install** — never a silent auto-install (see [plugin](plugin.md)) |
| 6 | `--mode` only (F-007) | merges `{"mode": <tech-lead\|visionary\|autonomous>}` into `product/af.json` (ADR-002 preset; consumed by F-013) | no flag → no write (absent mode IS tech-lead); same mode → skip; the af.json **commit** needs a decisions line (gate rule) |
| 7 | baseline | `product/baseline.json` = `{"commit": "<HEAD sha>"}` | written iff baseline absent AND no feature files beyond the scaffolded starter AND HEAD exists; no HEAD → `skip: no HEAD yet (commit first, rerun af init)` |
| 8 | vendoring | `bin/af` (+x) + `af_lib/*.py`, byte-copied from the running checker's own source | target == source (self-hosting) → skip; one copy/skip/differ protocol per file (shared with the managed docs): absent → written; identical → counted (`skip: vendored checker (0 copied, N identical)`); **differing** → `skip: <path> (differs from source — af init --upgrade stages <path>.new)` |
| 9 | docs | the docs the agents read, from the plugin's `docs/` beside `bin/af` ([below](#docs-the-agents-read)): **managed** `docs/CODE_QUALITY.md`, `docs/SECURITY_PRINCIPLES.md`, `docs/ARCHITECTURE_PRINCIPLES.md`, `docs/spec-format.md` (the generic body); **seeded** `docs/ANTIPATTERNS.md` (the review-loop rules 8–10) and every lens starter under `docs/lenses/` (`## Project specifics` reset to `<fill at the first /af:plan>`) | source `docs/` missing (a vendored copy run in a repo that has no `docs/`) → `error: … missing — run af init from the plugin's bin/af (its docs/ is the source)`; target `docs/` == source (self-hosting: the framework repo, or a vendored copy's rerun) → `skip: docs (target is the checker's own source tree)`; managed docs follow step 8's protocol (`did\|skip: managed docs (N copied, M identical)`); seeds are skip-on-exists and **never byte-compared** (`did\|skip: seeded docs (N written, M present)`) |
| 10 | `--upgrade` only | `<path>.new` for each differing managed file (`ci.yml`, the hooks, the vendored checker, the four managed docs) + one `diff <path> <path>.new` line each; `CLAUDE.md.new` when the af block on disk differs from the current block, with **only that block replaced** | identical/absent targets skipped; seeds never staged; originals never touched — `CLAUDE.md` itself is never written by `--upgrade`; a later `--upgrade` may overwrite a stale `.new`; a marker that is not on a `## ` heading line → `skip: CLAUDE.md (af marker is not on the block's heading line — nothing staged)` |
| 11 | self-verify | nothing — probes (incl. the specific `enabledPlugins["af@agentic-af"]` entry — mere key presence would pass a silent non-install; every managed and seeded doc by name — `self-verify: FAIL — docs/<name> missing — run af init from the plugin's bin/af`; and a CLAUDE.md still opening the af block with the discovery phase's first line while the repo is formal → `self-verify: FAIL — CLAUDE.md still carries the discovery block; replace it with the formal 5 lines, then rerun ./bin/af init` — prose merely mentioning the phase never trips it), then **executes** the pre-commit hook | always runs; the exit code |

An already-adopted repo that predates the `.gitignore` step — or the docs step —
picks it up on its next plain `af init` (or `--upgrade`) re-run from the plugin's
binary — no flag needed, since every step runs unconditionally on every invocation. This only stops NEW bytecode from being
tracked going forward; a repo whose tree keeps re-dirtying from ALREADY-TRACKED
`__pycache__`/`*.pyc` needs a one-time, human-run `git rm --cached -r <path>` for
those specific files — this feature doesn't retroactively untrack git history.

## Adopter mode

A schema-valid `product/baseline.json` = adopter mode, pinned across the checker
and gate:

- the gate's `reverse_ownership` exempts the installed framework footprint
  (`bin/af`, `af_lib/`, `.githooks/`, `.github/workflows/ci.yml`, `CLAUDE.md`, and
  the docs the agents read: `docs/ANTIPATTERNS.md`, `docs/lenses/`,
  `docs/CODE_QUALITY.md`, `docs/SECURITY_PRINCIPLES.md`,
  `docs/ARCHITECTURE_PRINCIPLES.md`, `docs/spec-format.md` — the list is
  `af_lib.init.DOC_FOOTPRINT`, read by the gate) — it is installed infrastructure,
  like `product/**`. This is what makes the adoption commit pass the very gate it
  installs; the trade-off for the docs is stated [below](#docs-the-agents-read).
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
bytes you adopted. Upgrades: run `af init --upgrade` from the newer **plugin's**
`bin/af` (the vendored copy has no source docs beside it — run from it, the docs step
takes the self-hosting skip and stages no doc). Managed files (`ci.yml`,
`.githooks/*`, `bin/af`, `af_lib/*.py`, and the four managed docs) that differ from
the current templates/source — for `ci.yml`, the adopter template plus the carried
project-test job whenever the `# af-test-command` anchor exists, so a graduated repo
is never perpetually staged — are staged as `<path>.new` with a printed `diff`
instruction; you merge deliberately and delete the `.new`. The af block in `CLAUDE.md`
is upgraded the same way: when the block on disk differs from the current one,
`CLAUDE.md.new` is staged with only that block replaced (step 10's window rule) and
`CLAUDE.md` itself is never written. Seeds (`docs/ANTIPATTERNS.md`, `docs/lenses/`)
are yours from the first write: `--upgrade` never stages them; a seed you delete is
restored by any later run, a seed you edit is never compared. Originals are **never**
touched by `--upgrade`; `.new` files are staging artifacts and a later `--upgrade` may
overwrite a stale one.

An adopter from before the docs step reruns its own `./bin/af init` and sees one of
two outcomes, both saying the same thing: with no `docs/` directory, `error:
<repo>/docs missing — run af init from the plugin's bin/af (its docs/ is the source)`;
with one, `skip: docs (target is the checker's own source tree)` and a red self-verify
naming each missing doc with the same hint. Run the plugin's `bin/af init` once; the
docs arrive with no flag.

## Self-verified activation (existence ≠ activation)

After the steps, self-verify fails loudly (exit 1, each missing piece named) if any
of: `core.hooksPath` ≠ `.githooks`; a hook file is missing or not executable;
`ci.yml` is absent; `bin/af` is absent or not executable; a managed doc, the seeded
`docs/ANTIPATTERNS.md` or a lens starter is missing (one line per doc, each ending
`— run af init from the plugin's bin/af`). It then **executes**
`.githooks/pre-commit`. Pass = hook exit 0, or exit 1 whose output ends with the
recognized `af check: N finding(s)` summary — repo-state findings are your next
steps, printed as such. Any other outcome (`af: internal error`, a traceback, a
crashed vendored module, wrong output shape) is a **wiring failure** and exits 1:
a crashed checker is a partial install, never a pass.

## The status bar (`af init --statusline`)

`af statusline` prints the Claude Code status bar: one line, refreshed by Claude Code
after every assistant message.

```
Fable 5.1 | agentic-af-for-claude:main* | ctx: 8% | 5h:18% 7d:63% used | af: F-020 in-progress · blocked 1
```

Segments, in order: the model; `<repo>:<branch>` with `*` when the tree is dirty (the
repo is the git top-level's folder name, so a linked worktree shows its own folder; a
detached HEAD shows the short sha in the branch slot; outside git, the bare folder name);
`ctx: NN%`, the context window **used**; `5h:NN% 7d:NN% used`, the rate-limit windows
used, only the windows present; the af segment. A segment whose data is missing or
malformed is gone — never `unknown`. The af segment reads files only: `af: idle` when
nothing is in progress; the in-progress IDs sorted, the first three then ` +N`, and
`· blocked N` when features are blocked (any status); in discovery `af: DISCOVERY ·
proto-plans N · open N`; outside an af repo (neither `product/af.json` nor
`product/features/`) no af segment.

`af init --statusline` wires it on any init path but `--upgrade` (which refuses the
pairing and never touches the key), through the step-5 merge:

- `did: statusLine (.claude/settings.json)`, then
  `note: restart the Claude Code session — the bar stays blank until the folder is trusted (docs/adoption.md)`
- `skip: statusLine (exists)` — af's own entry is already there
- `skip: statusLine (exists, not af's: <value> — edit .claude/settings.json by hand)` —
  another statusLine is wired; `<value>` is its command, so a foreign command is visible
- plain `af init` without the flag prints
  `hint: af init --statusline wires the bar into .claude/settings.json` on every run until
  a statusLine is wired, and nothing once one is — never a prompt

Never overwritten: an existing statusLine of any value stays — edit
`.claude/settings.json` by hand to switch, delete the key to turn the bar off.

- **Preview:** `echo '{}' | ./bin/af statusline` (or `./bin/af statusline` at a terminal,
  which reads no stdin) prints the repo and af segments.
- **Trust gate:** the line stays blank until the folder passes Claude Code's
  workspace-trust dialog; restart the session after wiring.
- **Precedence:** the committed project key outranks the user's own
  `~/.claude/settings.json` statusLine — a teammate with a personal bar sees this one in
  this repo, so committing the key is a project-wide choice.
- **Sandbox or container:** the command is project-relative (`./bin/af statusline`), so it
  runs wherever Claude Code runs, a sandbox or container included, with the repo's own
  vendored checker — the plugin's install path never appears. In a container whose bind
  mount belongs to another uid, git refuses the repo as "dubious ownership" and the bar
  shows the bare folder name until `git config --global --add safe.directory <path>`.
- **An older vendored checker** (the key wired by hand before `af init --upgrade`) has no
  `statusline` subcommand: it exits 2 and the bar stays blank, no crash; `--upgrade`
  stages the newer checker.
- **What runs:** the repo's own `bin/af` and `af_lib/`, after every assistant message,
  under the trust dialog — the same exposure as the committed git hooks; the key's value
  is visible in every PR diff.

## Docs the agents read

The plugin's agents, skills and commands name their inputs by repo-relative path —
`docs/CODE_QUALITY.md` for the implementer's lenses, `docs/ANTIPATTERNS.md` for the
plan-review panel, `docs/lenses/<slug>.md` for each specialist, `docs/spec-format.md`
for the lens catalog — so an adopter needs those files in its own tree, never in the
plugin install path (a GitHub-source install's path is not a repo path). Framework
development and adopter usage are distinct, so the docs travel in three classes:

| Class | Files | Copy rule | `--upgrade` | Self-verify probe |
|---|---|---|---|---|
| MANAGED (framework-maintained, generic body) | `docs/CODE_QUALITY.md`, `docs/SECURITY_PRINCIPLES.md`, `docs/ARCHITECTURE_PRINCIPLES.md`, `docs/spec-format.md` — the source doc minus its `<!-- af:framework -->` … `<!-- /af:framework -->` spans (the framework's own closed-list, budget and test governance), each span and its trailing blank line | absent → written; identical → counted; differing → `skip: <path> (differs from source — af init --upgrade stages <path>.new)` | staged as `<path>.new` when differing | each by name |
| SEEDED (written once, then yours) | `docs/ANTIPATTERNS.md` — the framework's review-loop rules 8–10 under their framework numbers behind an adopter head (add your own as `P1`, `P2`, …); `docs/lenses/<slug>.md` for every starter the plugin ships, each `## Project specifics` value reset to `<fill at the first /af:plan>` (your first `/af:plan` naming the lens fills them) | absent → written; present → counted, never compared | never staged | each by name; the lens list is the plugin's starter directory |
| NOT SHIPPED | the framework's own `docs/ANTIPATTERNS.md` as written (rules 1–7 and 11–14 govern building the framework), the marker spans, `docs/domain/` (platform docs are researched into your repo at plan time), this page and every other framework doc | nothing | nothing | nothing |

Copying refuses rather than guesses: an unbalanced, nested or inline marker in a source
doc stops the managed copy with `error: af:framework markers unbalanced, nested or not
on their own lines — managed docs not copied; fix the source doc`, so a span can never
silently remove or keep rules in every adopter's copy. The adopter's own `af check`
asserts nothing about these docs' shape or size — that is the framework's own test
suite; in your repo a lens doc's shape is PR-review territory.

**Run from the plugin's binary.** The sources are read at copy time from the `docs/`
beside the running `bin/af` — no second copy is committed anywhere — so `af init` and
`af init --upgrade` are run from the plugin (`/af:init` does); the vendored
`./bin/af init` finds its own `docs/` as the source and skips the step. A seed you
deleted comes back by rerunning the plugin's `af init` (idempotent), never by a hand
copy. Whoever runs the plugin's `bin/af` in your working tree writes these files;
every write lands in the working tree or a `.new` file and reaches git only through
your commit and PR.

**The gate's trade-off.** In adopter mode the six doc paths are footprint, like the
vendored checker: adding or editing any file under `docs/lenses/`, or editing the
five named docs — reviewer instructions included — raises no `reverse_ownership`
finding, so a PR that changes what your reviewers read is caught by the people who
review the PR, not by the gate. That is the same trust every in-repo lens doc already
rides; the alternative (flagging the managed four) would push you to own framework
docs with a feature file for no new control, since merging a `.new` is the ordinary
way a managed doc changes.

**The probe's limit.** Self-verify probes the four managed docs and `docs/ANTIPATTERNS.md`
by fixed name from either binary, but the lens list comes from the running binary's
own `docs/lenses/` — run from the vendored copy that is your directory, so that half
of the probe only proves that what exists exists. Accepted debt with no scheduled
exit; the exit, if ever needed, is a vendored lens manifest.

**The af block.** Step 4 appends these five lines (`--upgrade` stages `CLAUDE.md.new`
when yours differ); every session reads them, so they route by intent and name only
commands the plugin ships:

```
## Agentic AF <!-- af --> — spec-driven development, checked by the vendored `af`
Run `./bin/af status` first each session; state is derived from specs + git, never logged.
Route by intent: an in-progress feature → continue its build with /af:build F-NNN; a queued feature → /af:build F-NNN; a new capability → /af:spec first; a fix inside a shipped feature's owns → /af:spec F-NNN (evolve) then /af:build — never a bare edit.
Shipped = code + tests + docs match the spec, verified by /af:done; plan review, lenses and the gate run by default.
Escalate via `blocked:` in the feature file; waive sync gaps with `Sync-Waived:` trailers.
```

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
and security lenses, a test wherever the code is testable and a decision trail, so
that the day it becomes real is cheap. The discovery phase is that: **lightness in
content, never in whether the loop runs**. Three gate-free artifacts
(`product/VISION.md`, `product/decisions/LOG.md`, `product/BACKLOG.md` Ideas) plus
dated proto-plans, a light loop every coding turn runs unasked (its heavy form, a
spec-less `/af:build "<task>"`, runs the same fresh implementer with the same
lenses), and one wall: the **trace check** — a commit or range that changes
source must also add or change a proto-plan or the LOG — run by a pre-commit hook
and by the CI job that runs the project's tests. The phase is one
committed fact — `"phase": "discovery"` in `product/af.json` (an absent key IS
the formal phase; `"formal"` is never a value; `"graduating"` is the one other
value, [below](#graduating)) — read through the one reader
`af_lib.init.read_phase` ([checks](checks.md), `phase`).

### How it works: from a plain request to a traced commit

Nothing intercepts a prompt. A plain "add a scoring function" reaches the loop
through text the session is guaranteed or likely to read, and one deterministic
check makes sure the result leaves a trace whatever the session did.

| Piece | Lives in | What it does | Tier |
|---|---|---|---|
| CLAUDE.md block | 5 lines `af init --discovery` appends | Read by every session. Line 3 names the loop's steps and points at the implementing skill, so the loop survives a session that never loads the skill | prose |
| implementing skill | plugin `skills/implementing/SKILL.md`, `### The light loop` | Its description matches any coding turn in a discovery repo; the body carries the recipe and the code-quality and security lens lines | prose |
| build router | plugin `commands/build.md`, discovery route | The canonical steps: proto-plan template, test where testable else `## Untested`, step 3b review, `[proto]` LOG line, one commit. `/af:build "<task>"` runs the same steps with a fresh implementer subagent and a max-3 fix loop | prose |
| discovery reviewer | plugin `agents/auto-reviewer.md`, `target: discovery` | A fresh context reads the diff against the proto-plan, VISION and the pasted lens lines; numbered findings, one verdict line; the human decides on reject | prose |
| dashboard | plugin SessionStart hook → `./bin/af status` | Injected into every session's context: the phase, open questions, the `## Untested` ledger and whether the trace hook is armed on this clone; informs, never blocks | derived |
| trace hook | `.githooks/pre-commit` → `./bin/af check --fast --gate staged` | Refuses a commit whose staged source change carries no proto-plan or LOG change | wall |
| CI trace step | `.github/workflows/ci.yml`, after the project tests | The same check over the PR or pushed range: the backstop for `--no-verify`, merges and unwired clones | wall |
| harvest | plugin `commands/spec.md` + `skills/spec-writing/SKILL.md` | At graduation, reads every `## Untested` line and never proposes a passing test for an untested behaviour | prose |

The three prose homes carry one loop line, pinned identical by
`tests/test_discovery.py`, so the texts cannot drift apart silently. The walls
guarantee only the trace: a stub proto-plan satisfies them, and whether a session
really plans, tests and reviews is observed at the activation checkpoint, never
enforced. If plain sessions skip the loop, the named next step is a structural
reminder (a Stop hook, F-006's evolution), not more prose.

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
| CI | `.github/workflows/ci.yml`: the same read-only-token head as the adopter template (`permissions: contents: read`) and ONE job, `tests` — checkout with `fetch-depth: 0` (the range needs history), the `--setup` line, the `--test` line, then the trace step under its `# af-trace-check` anchor: `./bin/af check --fast --gate "$BASE...HEAD"`, the only `af` step. `BASE` is `github.event.pull_request.base.sha` on a `pull_request` event (the whole PR range on every opened, reopened and synchronize), else `github.event.before` on a `push` (the pushed range — a developer committing straight to the default branch still meets a CI wall), and `origin/<default branch>` (`github.event.repository.default_branch`, never a hard-coded `main`) when `before` is empty or all zeros (a branch-creation push). Each command sits in a `run: \|` block scalar directly under its anchor comment, `# af-setup-command` / `# af-test-command`, so a command holding `: `, `#` or quotes cannot break the YAML, and `af_lib.init.discovery_test_command` reads the first non-blank line after the anchor's `run: \|` — the one grammar `af status` renders as `Test` and `/af:build` reads; nothing re-parses ci.yml by eye. Without a flag the slot holds a placeholder: the test placeholder is `echo "af: set this project's test command — af init --discovery --test CMD" && exit 1` (red until set — never a vacuous green), the setup placeholder is `true  # af: dependency install — af init --discovery --setup CMD` | skip-on-exists. A rerun with `--test`/`--setup` replaces exactly the placeholder line (`did: ci.yml test command set`); a command already set wins over the flag — `skip: ci.yml test command already set (<current command>) — --test not applied; edit .github/workflows/ci.yml by hand` |
| CLAUDE.md | appends the 5-line **discovery** block, marker inline in line 1 (which ends `the trace is the wall`); line 3 points every coding turn at the light loop — `see the implementing skill` — and names its steps (proto-plan first, lenses inline, test where testable else `## Untested`, fresh review, one LOG line) because every session reads the block while a skill loads only when the model chooses it; it names `/af:build "<task>"` as the heavy form for auth/data/security/hard-to-undo work, and the graduation commands on purpose — the loop IS the phase's value | marker anywhere → skip |
| plugin reference | as formal step 5 | as formal step 5 |
| phase | merges `{"phase": "discovery"}` (+ `"mode"` with `--mode`) into `product/af.json` | `skip: product/af.json (phase already discovery)` |
| vendoring | as formal step 8 | as formal step 8 |
| docs | as formal step 9 — the light loop applies the code-quality and security lenses by pointer to `docs/CODE_QUALITY.md` and `docs/SECURITY_PRINCIPLES.md`, so a discovery repo carries the managed docs; the seeds ride too (one install step, one probe set, nothing to add at graduation) | as formal step 9 |
| hook | `.githooks/pre-commit` (+x), exactly the discovery template — `exec ./bin/af check --fast --gate staged`, the trace check over the index — then `git config core.hooksPath .githooks`. No `pre-push`: the commit already proved the trace, and the CI step is the push-time wall | file skip-on-exists (exec bit re-ensured); config skipped when the repo-local value is already `.githooks` — only `git config --local` is read, so a global `core.hooksPath` (husky or lefthook setups) is not this repo's and never refuses |
| self-verify | nothing — probes af.json's phase, ci.yml, the plugin entry, `bin/af` +x, every managed and seeded doc by name (as formal step 11), the af block, `.githooks/pre-commit` +x (`self-verify: FAIL — .githooks/pre-commit missing or not executable`); then **executes** `./bin/af check --fast` and requires exit 0 (a `no features found` red here means the vendored checker did not read the phase — existence ≠ activation); then **executes** `.githooks/pre-commit` (stdin closed, timeout 300 s): exit 0 → `did: self-verify (vendored checker reads the discovery phase; pre-commit trace hook fires)`; exit 1 whose output carries a `trace:` finding → the finding, then `did: self-verify (…; pre-commit trace hook fires — it refused the staged untraced change, as designed)` — the wall refusing a pre-staged source file IS the firing proof, and init exits 0; any other exit → `self-verify: FAIL — .githooks/pre-commit exited N: <last line>` and init exits 1 (a broken `./bin/af` shows here as its own error). A ci.yml without the `# af-trace-check` line adds `note: ci.yml lacks the af-trace-check step — see docs/adoption.md (repos initialised before the trace wall)` (below). Then either `note: CI test command is the placeholder — CI is red until set`, or — only on an invocation that passed `--test` — the command runs ONCE: `note: running test command once (timeout 300 s)`, `bash -e -o pipefail -c CMD` with stdin closed, the last 10 lines of output indented, then `note: test command exited N` (or `note: test command timed out after 300 s`) | always; **init's exit code is the scaffold's verdict, never the suite's** — the note is informational |

Not written, by design: `product/features/`, `product/baseline.json`,
`.githooks/pre-push` — nothing that assumes a spec exists. A rerun writes nothing and
prints the `skip:` lines plus the self-verify report; the suite runs only when
`--test` is passed on that invocation. Refused before any write, each with its own
message (`error:` + exit 1):

- any feature file, a baseline, a `.githooks/pre-push`, or a CLAUDE.md whose af block
  is anything other than the discovery block → `error: already af-managed —
  discovery is for a pre-adoption repo (af init wrote nothing)`;
- a `.githooks/pre-commit` that is not byte-identical to the discovery template →
  `error: .githooks/pre-commit exists and is not af's — add "./bin/af check --fast
  --gate staged" to it or move it aside (docs/adoption.md); af init wrote nothing`;
- a repo-local `core.hooksPath` set to anything but `.githooks` → `error:
  core.hooksPath is <value> — af init --discovery would repoint your hooks; unset it
  or wire the trace check into your own pre-commit (docs/adoption.md); af init wrote
  nothing`.

The reverse holds too: a plain `af init` in a
discovery repo is refused (`error: repo is in the discovery phase — graduate with
./bin/af init --graduate`), because the formal scaffold would strand the repo
between phases.

### The trace wall

One check, two callers: the pre-commit hook runs it over the index (`--gate staged`),
the CI step over the PR or pushed range. The rule — what counts as source, what
counts as a trace — is the `trace` row of [checks](checks.md); the plumbing is
[gates](gates.md#discovery-phase-the-trace-check). A refused commit names the first
untraced path; stage a proto-plan (a stub is a trace) or a LOG line with it. Named
limits:

- `git commit --amend` diffs the index against the pre-amend HEAD, so an amend adding
  only source to an already-traced commit is refused — touch the LOG or stage the
  plan again.
- `git merge` fires `pre-merge-commit`, not `pre-commit`: merges are the CI step's job.
- `--no-verify` bypasses any git hook — which is why the CI step exists.
- A push whose `before` commit is not in the fetched history (a force push) cannot be
  diffed: the step exits 1 with `af: internal error: …`, never a silent pass.
- The first push of the default branch has no base: `before` is all zeros, the
  fallback `origin/<default branch>` is the pushed commit itself, and the range is
  empty. History before `af init` is legitimately untraced, and every commit since
  went through the hook, so the gap is only commits made with `--no-verify` before
  that first push. Later pushes of the default branch and every pull request get a real
  range; the workflow does not run on pushes of other branches, so a branch is traced
  when its PR opens, not before.
- An INVALID `product/af.json` stops every commit
  ([why](gates.md#discovery-phase-the-trace-check)); `./bin/af check --fast` names the
  cause — the `phase` finding on `product/af.json`. An ABSENT `product/af.json` in a
  repo still wired to the discovery trace hook also stops every commit (the formal
  route refuses `staged`), and `./bin/af check --fast` then only says no features were
  found: restore `{"phase": "discovery"}` or graduate.
- `core.hooksPath` is local git config: a fresh clone, a second machine or another
  worktree has the hook file but not the wiring — rerun `./bin/af init --discovery`
  there.

**Repos initialised before the trace wall.** Such a repo carries the older CLAUDE.md
block — line 3 `Build every prototype task with /af:build "<task>"` — which is no
longer byte-identical to the discovery block, so `af init --discovery` treats the repo
as already af-managed and refuses a rerun before writing anything (`error: already
af-managed …`); the dashboard's `Hooks   trace hook NOT armed → ./bin/af init
--discovery` hint meets the same refusal. Upgrade in this order:

1. **Replace the block first.** Delete the five-line block (the rerun appends the
   current one), or paste the current lines 1 and 3 over the old ones.
2. **Rerun `af init --discovery`.** It now writes the hook and wires
   `core.hooksPath`, but skips the existing ci.yml, so the CI step does not arrive —
   self-verify prints `note: ci.yml lacks the af-trace-check step`.
3. **Bring the CI step.** Delete `.github/workflows/ci.yml` and rerun passing
   `--setup`/`--test` again (the commands are re-read from nothing), or paste the
   `# af-trace-check` step and the `fetch-depth: 0` lines by hand. The first leaves an
   init-owned file that graduation overwrites; a pasted file is a hand edit and
   graduates through the `.new` path below.

A repo initialised at this version reruns to nothing.

### Working in discovery

- Every coding request runs the light loop, no command needed
  ([workflow](workflow.md)): the session writes a dated proto-plan
  `product/plans/YYYY-MM-DD-proto-<slug>.md` (Task, Approach, Tests to write,
  Touches, Untested, Open) BEFORE any code, applies the code-quality and
  security lenses while coding, writes a test where the code is testable — else
  one line under the proto-plan's `## Untested` naming what is untested and why,
  never a token test — has the diff reviewed in a fresh context, and lands one
  `- <date> [proto] <slug>: <decision>` line in `product/decisions/LOG.md` —
  plan + tests + code + LOG line as one human-approved commit.
- `/af:build "<task>"` is the loop's heavy form, recommended for tasks touching
  authentication, stored user data, security boundaries or anything hard to
  undo: one fresh implementer runs with the always-on code-quality and security
  lines (discovery has no `lenses:` field, so the Feature lenses line and the
  specialist review are absent) plus the test-where-testable rule, and the
  verify-fix loop runs the CI test command. `/af:build F-NNN` refuses: there
  are no features to build.
- Later ideas go to `product/BACKLOG.md` Ideas (`af backlog idea`); decisions to
  the LOG. Neither is gated.
- `./bin/af status` is the discovery dashboard ([status](status.md)): recent
  proto-plans, uncommitted ones (`WIP`), every open question, the trail counts,
  the `CI` pull check on the last run (`(behind: not HEAD)` when the run is not
  your HEAD), the `Test` command, `Checks`, and the graduation command.
- `af check --all --strict` passes with zero feature files and fails naming any
  feature file that appears (`graduate first`); budgets are silent.
- Every commit passes the trace hook, every push and PR the CI trace step (above).

Three sentences to hold onto. **In discovery the tests-pass CI and the trace wall
enforce, nothing else**: no owns gate exists, and the light loop, the
proto-plan-first rule, the `## Untested` ledger and the review are best-effort
session behaviour, observed at the activation checkpoint, never a wall. **The wall guarantees the trace, not the
route**: a source change lands with a proto-plan or a LOG line, and a stub plan
satisfies it — what the plan says is the session's and the dashboard's to show.
**An open
question is answered by removing or striking its line** (`~~struck~~`, or
`- [x]` checked) under the proto-plan's `## Open` heading in the commit that
resolves it — `Open for you` on the dashboard is the discovery phase's
`blocked:`.

### Graduating

One human decision turns the prototype into a product — graduation hardens the
prototype through the backlog. `af init --graduate` is one command with two
meanings, dispatched on the phase it reads: in a discovery repo it is the
**opening** (this section), which moves the repo into the committed **graduating
phase**; in a graduating repo it is the **finish** ([below](#finishing)), which
drops the phase only when every feature is shipped or retired and no shipped
feature is unwatched.

Run the opening as the **first commit of a fresh branch off `main`**, so the
baseline it mints (= that `main` tip) is an ancestor of the graduation PR's base;
a baseline minted after other branch commits is the gate's "baseline set inside
the range" finding — surfaced, not special-cased.

```
git switch -c graduate main
./bin/af init --graduate
git add -A && git commit -m "graduate: discovery → graduating"
# next: /af:spec --harvest, then /af:done --harvest, then open the PR;
#       /af:build or /af:auto over the hardening queue; finish: ./bin/af init --graduate
```

Refused before any write (`error:` + exit 1 on stderr; the repo stays where it
was, so a fixed repo graduates on the rerun): `error: product/af.json is
unparseable or carries an unknown phase — fix the file; af init wrote nothing`;
`error: not in the discovery or graduating phase — nothing to graduate or finish;
af init wrote nothing` (a formal repo — absent file or absent key); in a discovery
repo additionally any feature file present (`error: feature files exist in a
discovery repo — remove or relocate them, then rerun`), an af block in CLAUDE.md
that is neither the verbatim 5-line discovery block nor absent (`error: the af
block in CLAUDE.md was edited — restore the 5-line discovery block or delete the af
block, then rerun`) and no commits yet (`error: no commits yet — commit the
prototype, then rerun ./bin/af init --graduate`).

| # | Step | What happens |
|---|---|---|
| 1 | interruption note | `note: if interrupted after this point, rerun ./bin/af init (completes the opening's formal steps)` — the graduating phase is formal to plain `af init`, so its idempotent steps complete a half-opened repo; a rerun of `--graduate` is also a supported recovery ([Finishing](#finishing), step 1) |
| 2 | phase | `product/af.json` gains `"phase": "graduating"` (`did: product/af.json phase = graduating`); a `mode` survives beside it (`{"mode": "visionary", "phase": "graduating"}`) and the file is never removed here — the key stays on, read through the one reader `af_lib.init.read_phase` ([checks](checks.md), `phase`) |
| 3 | decision line | `product/decisions/LOG.md` gains `- <date> [graduate] discovery → graduating; baseline <sha12>; harvest next (/af:spec --harvest, then /af:done --harvest); the graduation PR carries every harvested feature — logged exception to one-feature-one-PR (F-020); finish: ./bin/af init --graduate once every feature is shipped or retired and watched (F-024)` (`did: product/decisions/LOG.md (+1 [graduate] line)`) — the gate's decisions-line rule for af.json/baseline.json changes, satisfied structurally |
| 4 | CLAUDE.md | the discovery block is replaced by the formal 5 lines (`did: CLAUDE.md (discovery block → formal block)`); an absent block gets the formal one in step 7 |
| 5 | ci.yml | BOTH paths below |
| 6 | pre-commit hook | the same two paths: an init-owned discovery hook (every byte the discovery template) is overwritten with the formal pre-commit (`did: .githooks/pre-commit (discovery trace hook → formal wall)`); any other content is left untouched, the formal hook is staged as `.githooks/pre-commit.new` and init prints `todo: apply .githooks/pre-commit.new — the formal pre-commit runs af check --fast --changed`. The formal self-verify then executes the hook left in place — one that still runs `--gate staged` fails there (`--gate range must be BASE...HEAD`) and init exits 1 until the `.new` is applied. No hook (a repo from before the trace wall) → step 7 writes it |
| 7 | the formal steps | steps 1–11 of the formal table: `product/features/` with the starter (the honest zero-features fix — the graduation commit itself passes the wall), `pre-push` (the pre-commit skips — step 6 handled it) + `core.hooksPath`, ci.yml skipped, CLAUDE.md skipped (marker), plugin reference skipped, `product/baseline.json` = HEAD at graduation (the prototype's last commit — everything in it grandfathered), vendoring, the docs (present since discovery — all skip), the formal self-verify. Exit = its verdict |

The graduated `ci.yml` is the adopter `wall` job followed by the discovery `tests`
job carried over (its `--setup`/`--test` commands and anchors intact — the
project's tests keep running after graduation, and the anchor keeps
`discovery_test_command` and `--upgrade`'s comparison resolving; the full-history
checkout and the trace step are discovery's and are dropped, the wall's gate takes
over). Two paths:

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
   "init never overwrites", with two instances: this ci.yml and the discovery
   pre-commit hook (step 6).

Then the harvest: `/af:spec --harvest` mints tested and untested proposals and
queues the untested ones; `/af:done --harvest` ships the tested ones — one
review+flip commit per feature, all in the graduation PR — and skips the rest by
name; the rows of [workflow](workflow.md). The graduation PR is the logged
exception to one-feature-one-PR, licensed by the gate running in the PR's CI over
a genuine-adoption range ([gates](gates.md), "Harvested features"). While the
phase is on, `af spec new` without `--harvest` is refused — a queue that grows
faster than it is paid would never finish; the three messages are verbatim in
[workflow](workflow.md). `./bin/af status` leads with the debt — `hardened N of M
· open K: …` — and ends with the finish command ([status](status.md)). Graduation
is one-way: a repo that wants to prototype again does it in a new repo, the same
rule as "no single PR can downgrade a strict repo".

### Finishing

`./bin/af init --graduate` in a graduating repo is the finish. Its order is
fixed, and nothing of the finish is written before the last step:

1. The idempotent formal steps and the formal self-verify run first — an
   interrupted opening completes here, and a red self-verify exits with the
   phase intact. Stdout is the formal steps' own, unchanged; the refusal below
   goes to stderr.
2. The debt is read through the one predicate `af_lib.init.finish_debt` — the
   same one the dashboard's `hardened` line renders ([status](status.md)), so
   `open 0` on the dashboard and a refusal here never coexist. An unparseable
   feature file refuses before anything is judged: `error: graduation unfinished
   — unparseable: <path>: <message>` (every such file, `; `-joined).
3. Any feature not `shipped` or `retired`, or any shipped feature with empty
   `owns.tests`, refuses — stderr, exit 1, one line of this shape:
   `error: graduation unfinished — not shipped or retired: F-002 (backlog), F-004 (in-progress); unwatched (owns.tests empty): F-003 — harden through the queue (/af:build or /af:auto), then rerun ./bin/af init --graduate`
   An absent half is omitted with its label. The phase key stays `graduating`,
   af.json is not removed, no LOG line is appended. The starter counts: until
   the harvest retires it the finish names `F-001 (backlog)`, so a repo whose
   harvest never ran is refused by name, never finished vacuously.
4. Otherwise the key is dropped — `did: product/af.json (phase dropped)`, or
   `did: product/af.json (phase dropped — file removed, no keys left)` when
   `phase` was the only key (a `mode` survives alone) — and
   `product/decisions/LOG.md` gains
   `- <date> [graduated] graduating → formal; every feature shipped or retired, none unwatched (F-024)`
   (`did: product/decisions/LOG.md (+1 [graduated] line)`). Exit 0. From here
   `./bin/af status` is the formal dashboard and `--graduate` meets the formal
   repo's refusal above.

"Unwatched" is exactly `/af:retro`'s definition — a shipped feature whose
`owns.tests` is empty ([retro](retro.md)) — and not wider, because `check_refs`
already makes a shipped feature whose `owns.tests` glob matches no tracked file a
`refs` finding in every `af check` run (the pre-commit hook, the wall, the gate's
CI job), so the finish never meets that state in a gated repo; the same check
exempts `backlog` features entirely, which is what lets the harvest mint a backlog
feature whose `owns.tests` names the test file the hardening plan will create
([checks](checks.md), `refs`).

Which of this is enforced, stated plainly: **deterministic (F-024 R1–R4)** — the
opening and its phase key, the `af spec new` refusal, the finish's order and
refusal line, and the GRADUATING dashboard render are exit codes and pytest-pinned
behaviour; **session prose observed at the activation checkpoint (R5–R6)** — that
`/af:spec --harvest` sorts proposals by evidence and proposes the groom commit, and
that `/af:done --harvest` skips untested features by name, are route text
([workflow](workflow.md)), proven by the checkpoint and the human, never by a gate.
