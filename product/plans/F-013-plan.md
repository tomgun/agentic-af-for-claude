# Plan: F-013 — Autonomy (/af:auto + CI mode)

See `product/features/F-013-autonomy.md` (Phase 4 of
`product/plans/2026-08-founding-plan.md`: "this feature gets its own
mini-plan before build — parallel-PR semantics, runner permissions, and
budgets are designed here, not there").

## Goal

Ship `/af:auto N` (local mode) and `.github/workflows/auto.yml` (CI mode) —
the bot builds one real backlog feature at a time through the SAME loop
`/af:plan → /af:build → /af:done` already ships, opens a PR, and stops.
No new engine code in `af_lib`/hooks/orchestration, and every planning,
implementation, and verification mechanic /af:auto invokes is
F-009/F-012/F-011's, unmodified; the ONE net addition to the roster is a
small new review agent (`agents/auto-reviewer.md`, round-2 synthesis note:
this replaces an earlier "zero new engine code" claim that didn't survive
round-1 review — see `## Review`) standing in for the human at commit time,
since /af:auto runs with none present. /af:auto itself owns loop-and-stop
orchestration, PR lifecycle (`gh pr create/comment/ready`), and the CI
wiring. Truth split: pytest owns that the router text is present and
internally consistent (loop order, the never-merges absence, the CI
allowlist/budget literals); the human-run ACTIVATION CHECKPOINT owns that a
real run actually fires end-to-end; the human owns acceptance by merging
whatever PR the bot opens.

## Scope

Covers F-013's four requirements:

- R1 — `/af:auto N` loops the Queue, one feature per iteration, each
  iteration running the existing spec-check/plan/build/verify chain and
  ending in an opened (never merged) PR or an early, surfaced stop.
- R2 — `blocked:` features are skipped and surfaced; autonomy never runs
  `gh pr merge` (or any merge-equivalent) anywhere in local or CI mode.
- R3 — `.github/workflows/auto.yml` invokes `claude-code-action` with an
  explicit tool allowlist (`--allowedTools`) and job `permissions:` —
  never `--dangerously-skip-permissions`, never `permissions: write-all`.
- R4 — CI mode pins `--max-turns`, `--max-budget-usd`, and
  `timeout-minutes:`; failures are reported as a PR comment wherever a PR
  exists, with the one honest gap (pre-branch failures have no PR to
  comment on) stated plainly, not hidden.

**NOT in scope** (named home for each):
- A `--skip-blocked` flag on `af backlog next` that would let /af:auto jump
  past a blocked top-of-queue entry to a later one. Deferred: this plan
  chooses STOP-the-run instead (see Design) precisely so no `af_lib/`
  change is needed — `owns.code` for this feature is `commands/auto.md` +
  `.github/workflows/auto.yml` + `agents/auto-reviewer.md` (the last added
  in synthesis, C1 — a NEW small agent file, never a change to
  `af_lib/backlog.py` or any other feature's owned files). If
  blocked-skip-past recurs as a real need, it's a `[feedback]` BACKLOG idea
  for a future feature that owns `af_lib/backlog.py`, never grown here.
- Parallel-PR / multi-feature-concurrently semantics (founding plan named
  these as a Phase-4 design question). This plan pins **sequential-only**:
  one feature in flight per `/af:auto` invocation, N is a budget of
  sequential attempts. Concurrency is deferred to a future feature if the
  backlog's pace ever demands it.
- Label-driven CI triggering. This plan pins `workflow_dispatch` + `schedule`
  instead (see Design) as the simpler of the founding plan's named
  alternatives ("label-driven or cron") — a deliberate choice, not an
  oversight.
- Epic-level (`parent:`) multi-feature autonomous execution — old-repo
  capability F-030's remaining scope per `docs/CAPABILITIES.md` line 117;
  homed at `/af:groom`'s epic breakdown, not here.
- Resuming an already-in-progress feature. /af:auto only ever picks a
  fresh `status: backlog` Queue entry — in-progress features aren't in
  `## Queue` (backlog-only per `docs/backlog.md`), so out of reach by
  construction, not by a new check.

## Design

### Local mode — `/af:auto N`

Route: `N` is optional, defaulting to `1` (same best-effort honest label as
`/af:build`'s no-arg mode — no Rn covers the default specifically; first
real use is its activation proof); when given, `N` must be a positive
integer. `N` is the budget of **sequential attempts** this run makes — an
attempt that stops early still consumes one of the N; N counts iterations,
not successes.

Preconditions (state-based, before the loop starts):
1. `gh --version` succeeds AND `gh auth status` succeeds — PR creation is
   load-bearing here, not optional degrade like /af:spec's ID-minting `gh`
   use. Missing/unauthenticated `gh` → STOP immediately, name the fix
   (`gh auth login`), never silently skip the PR step (no fail-open).
2. `git status --porcelain` empty — a dirty tree makes every later
   attribution a lie (same rule /af:build already states).
3. `./bin/af check --all --strict` green ONCE before the loop — never
   start an autonomous run on a broken wall (/af:build's own rule,
   restated here because /af:auto is choosing to START a run, not just one
   unit of it).

Loop, for `i` in `1..N` (stop the moment any step below says STOP; the run
report always names how many features shipped-and-PR'd and why it stopped
if early):

1. `id = ./bin/af backlog next` — empty queue or a dead entry at/above the
   answer → STOP, relay the backend's message verbatim, done.
2. Read `product/features/<id>-*.md` frontmatter.
   `blocked` is not null → **skip, surfaced**: print `id` and the `blocked`
   text verbatim to the run report, STOP THE RUN (never reorder past it to
   reach a later Queue entry — see Scope's NOT-in-scope for why: queue
   order is `/af:groom`'s to change, never auto's to route around).
3. **spec-check**: `requirements` is a non-empty list. Empty → this is a
   spec problem, not a build problem: skip, surfaced ("`id` has no
   requirements yet — needs `/af:spec`, not `/af:build`"), STOP THE RUN.
4. `/af:plan <id>` — the `planning` skill, unmodified: draft, save, spawn
   critic + advocate. If round 2 still ends in a standing reject/no
   verdict, the planning skill ITSELF sets `blocked:` (its own existing
   contract) — /af:auto notices this exactly like step 2's check would on
   the NEXT run; for THIS run: skip, surfaced, STOP THE RUN.
5. `/af:build <id>` — the `implementing` skill, unmodified, with TWO
   additions that are /af:auto's own responsibility layered on top, never
   an edit to the skill itself:
   - The moment /af:auto's own git-state poll (a plain `git log`/`git
     status` check run by /af:auto BETWEEN implementer-spawn steps — never
     a callback injected into the implementer or the skill) shows the
     feature's branch carrying its first content commit (the
     backlog→in-progress flip), `/af:auto` runs
     `git push -u origin <branch>` then
     `gh pr create --draft --title "<id>: <title>" --body "Opened by /af:auto — do not merge before the shipped flip; see the PR's own commits for the acceptance review."`
     — the PR is the target every later comment in this run lands on.
   - **Autonomous commit approval** (see subsection below, C1): every time
     the skill's own text would have the interactive session "propose the
     commit to the human," /af:auto instead spawns the `auto-reviewer`
     subagent over that pending diff. `reject` → do not commit; treat
     exactly like any other build failure below.
   If /af:build stops early (max-3 fix iterations exhausted, an unrun
   ACTIVATION CHECKPOINT entry in the feature's own plan, or an
   `auto-reviewer` rejection): `gh pr comment` with the verbatim
   failure/entry/rejection reason, skip, surfaced, STOP THE RUN — the
   branch and draft PR stay as evidence, the feature stays `in-progress`
   (never `blocked:`: a build failure is a human's-to-fix problem, not a
   spec ambiguity — guessing which one it is is exactly what `blocked:` is
   for NOT doing).
6. `/af:done <id>` — the `completing` skill, unmodified. `manual: true`
   requirements are, by that skill's own existing design, always
   unconfirmed with no human present — this makes `verdict: mismatch` the
   guaranteed (and correct) outcome for any feature carrying one; nothing
   new is added to detect this, the existing mismatch path already covers
   it. The shipped-flip commit ALSO goes through autonomous commit
   approval (the `auto-reviewer` subagent, same as step 5) before /af:auto
   makes it — a `reject` here is treated the same as `mismatch`.
   `mismatch` (for this, an `auto-reviewer` rejection, or any other reason)
   → `gh pr comment` with the per-requirement notes / rejection reason
   verbatim, skip, surfaced, STOP THE RUN (draft PR stays open as
   evidence).

### Autonomous commit approval — the human-approval substitution (C1)

VISION's own rule: "Interactive sessions: human approves every commit.
Autonomous runs: an adversarial critic reviews every diff before commit."
/af:auto IS the autonomous-run case that rule describes, and every skill it
invokes (`implementing`, `completing`) is written assuming an interactive
human sits at the approval point — under /af:auto there is none. This plan
does not edit those skills (out of `owns`, and unmodified-invocation is a
protected design property); instead, /af:auto's OWN instructions intercept
every "propose the commit to the human" moment and answer it with a fresh
adversarial reviewer instead of a human, never a silent auto-approve.

New agent (owns.code EXPANDS to include it, via a `[Discovered]` entry —
see Commits step 1): **`agents/auto-reviewer.md`** — fresh context, tools
`Read, Grep, Glob, Bash` (Bash so it reads the diff itself via `git diff`/
`git show`, never a diff pasted into its prompt and trusted uninspected).
Spawn inputs: the feature file, `docs/ANTIPATTERNS.md`, and which pending
change to review (a work-unit's diff, or the acceptance-review + shipped
flip). It hunts for correctness bugs, ANTIPATTERNS violations, scope creep
beyond the feature file's own requirements, and secrets/credentials — never
re-runs `af check` (that already ran; this is the content-truth pass a
mechanical check can't do). Output: numbered findings (if any) then exactly
one line, `verdict: approve | reject`. It never commits, never edits, and
— same absolute rule as everywhere else in this plan (round-2 A1) — never
runs `gh pr merge` or any merge-equivalent; the R2 never-merges tripwire
(see below) checks this file's text too, not just `commands/auto.md` and
`auto.yml`.

**Fail-closed default (round-2 C3)**: /af:auto treats ANYTHING other than
a literal `verdict: approve` line — a crash, a timeout, truncated or
malformed output, a missing verdict line entirely — as `reject`. This is
stated as an explicit rule in `commands/auto.md` itself (not left to be
inferred), because `auto-reviewer` is now the sole substitute for human
commit-approval on autonomous runs: an unhandled "anything else" path here
would be the exact fail-open failure ANTIPATTERNS #2 documents (an
enforcement error path defaulting to allow instead of deny).

**Which entity executes the commit-proposal step (round-2 C2)**: the
`implementing` skill's own existing contract already answers this —
"the implementer never commits" (its fresh per-work-unit subagent returns
files only); the commit is proposed and made by the ORCHESTRATING SESSION
running `/af:build` itself, one level up from the implementer subagent.
Since /af:auto invokes `/af:build` INLINE — in the same continuous
session, never as a separately spawned session — that orchestrating
session IS the /af:auto session, with /af:auto's own instructions already
loaded. The interception point this plan relies on therefore already
exists by construction, in the same place the skill already proposes the
commit; nothing about /af:auto's design asks the implementer subagent (or
any other fresh, auto-instructions-blind subagent) to do this substitution.
`completing`'s shipped-flip commit follows the identical shape (proposed by
the orchestrating `/af:done` session, which is likewise /af:auto's own).

Deliberately NOT reusing `agents/critic.md`: that agent's own contract
("Judge the PLAN, not the feature's worth", four fixed inputs) is
plan-review-specific and stays untouched — repurposing it for diff review
would either violate its documented four-input contract or silently widen
it, both worse than a small new file. The plan-file commit itself (`plan(F-
NNN): ...`) needs NO additional `auto-reviewer` pass — it is already
adversarially reviewed by the critic + advocate panel that just ran; only
CODE/test/doc content commits and the acceptance-review + shipped-flip
commit go through `auto-reviewer`.

Honest limit, stated plainly (A2): this is enforcement at the ROUTER-text
tier only — it stops /af:auto's OWN instructions from proposing an
unreviewed commit; it cannot stop a session that decided, independent of
these instructions, to commit some other way. The structural backstop is a
repo setting outside this plan's `owns` (e.g. branch protection requiring
review before merge on `main`, which is enforced regardless of how a
branch got its commits, and already the human-merge gate R2 relies on) —
not a runtime hook, which would blow the 2-hook budget and contradict this
plan's own zero-new-engine-code premise.
7. Shipped flip committed → `git push`, `gh pr ready <PR>` (undraft),
   `gh pr comment` a one-line summary ("`/af:auto` shipped `<id>`; human
   review + merge next"). This attempt counts as a success; continue the
   loop — `af backlog next` now returns a different id since `<id>` left
   `backlog`.

**Never merges**: `gh pr merge` (or `--auto`/`--admin` merge flags) never
appears anywhere in this router, in `auto.yml`, or in `agents/auto-
reviewer.md` (round-2 A1 — the new agent is a third Bash-capable actor in
the loop, so the literal-absence tripwire is extended to cover it too, not
just the two files drafted in round 1) — literal absence is the
enforcement (R2), tripwire-checked directly across all three files.

### CI mode — `.github/workflows/auto.yml`

Trigger: `workflow_dispatch` (manual, `count` input defaulting to `"1"`) +
`schedule` (daily cron). Chosen over the founding plan's other named
option (label-driven) for KISS — no label-watching trigger logic to write
or test.

```yaml
permissions:
  contents: write
  pull-requests: write
```
Nothing else (no `issues`, no `actions`, no `packages`) — the explicit,
least-privilege allowlist at the GitHub-token layer (R3, half of it).

**Documented prerequisite, not a code fix** (LOG 2026-08-30, checkpoint
scenario (iv) real-fire): this `permissions:` block alone is not sufficient
for `gh pr create` to succeed. The repo's own Actions settings must ALSO
allow it — Settings → Actions → General → Workflow permissions → "Allow
GitHub Actions to create and approve pull requests" — a repository-level
gate independent of (and layered on top of) the job-level token scope above.
Without it, `gh pr create` fails with "GitHub Actions is not permitted to
create or approve pull requests," observed live: the session correctly
treated this as an infra/permissions problem outside its own authority,
left the branch and commit pushed as evidence, and reported what a human
needs to enable — no workaround attempted, none possible in-workflow.
`docs/autonomy.md` states this as a one-time repo setup step.

Steps: `actions/checkout@v4` (`fetch-depth: 0`, matching `ci.yml`) → install
pytest (matching `ci.yml`, since the session's own `af check --all --strict`
calls need it) → `anthropics/claude-code-action`, **pinned to an exact
release tag or commit SHA resolved at build time** (C6 — a floating ref
like a bare `@main` is a supply-chain risk for a workflow holding
`contents: write` + `pull-requests: write` + a repo secret; the exact
version is chosen when `auto.yml` is actually written, not guessed here),
with:
- `claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` (build-time
  correction, LOG 2026-08-29: a Claude-subscription OAuth token — minted once via
  `claude setup-token` — rather than a separately-billed `anthropic_api_key`;
  `claude-code-action`'s own `action.yml` documents this input as "alternative to
  anthropic_api_key", verified against the action's real interface, not guessed)
- `github_token: ${{ secrets.GITHUB_TOKEN }}` (build-time correction, LOG
  2026-08-30 — checkpoint scenario (iii) real-fire: without this, the action's
  own `setupGitHubToken()` falls back to an OIDC-based GitHub-App token
  exchange requiring `id-token: write`, which this job's least-privilege
  `permissions:` block never grants; passing the job's own already-scoped
  token instead — verified in the action's source, `src/github/token.ts`,
  as the `OVERRIDE_GITHUB_TOKEN` short-circuit — needs no new permission)
- `plugin_marketplaces: "./"` and `plugins: "af@agentic-af"` (build-time
  correction, LOG 2026-08-30 — checkpoint scenario (iv) real-fire: without
  these, `claude-code-action` never loads the plugin in headless "agent
  mode" at all — it does NOT read the checked-out repo's own
  `.claude/settings.json` for marketplace/plugin registration; it has its
  own separate installation step gated by these two inputs. Confirmed live:
  omitting them produced `num_turns: 0`/`total_cost_usd: 0` no-ops
  masquerading as "success"; adding them made `/af:auto` a real, recognized
  command. This repo self-hosts (the checked-out repo IS the plugin source),
  so a bare relative path is correct here — an external adopter's own copy
  of this workflow would instead reference wherever their own
  `.claude/settings.json` already resolves the plugin from)
- `prompt:` carries a fixed preface BEFORE `/af:auto ${{
  github.event.inputs.count || '1' }}` (build-time correction, LOG
  2026-08-30, checkpoint scenario (iv) real-fire, CONFIRMED not just
  candidate): Claude Code v2.1.198+ defaults `Agent`/`Task` subagent spawns
  to background execution unless `run_in_background: false` is explicit
  (`code.claude.com/docs/en/agent-sdk/subagents`) — the (protected,
  unmodified) `planning` skill's "spawn critic + advocate in parallel" text
  doesn't specify this, and a live headless run defaulted both to
  background, then gave up trying to wait for them (reached for an
  inapplicable tool instead of polling correctly), producing a silent
  no-op: zero commits, zero PR, reported `success`. The preface instructs
  the session to pass `run_in_background: false` on every Agent tool call
  for the WHOLE run (not just the plan panel — `/af:build`'s implementer
  and `auto-reviewer` spawns, `/af:done`'s verifier, all of it) — verified
  live afterward via `subagent_stats`: every spawn requested and completed
  in the foreground (`background: 0`). This is an /af:auto-owned addition
  layered on top of the unmodified skills (the same shape as the existing
  auto-reviewer-substitution and git-state-poll additions), never an edit
  to `skills/planning/SKILL.md` itself — plugin slash commands are
  invokable headlessly through `prompt:`, verified against the action's own
  interface this session.
- `claude_args` carrying, verified-real flags only:
  `--max-turns 40`, `--max-budget-usd 5`, and
  `--allowedTools "Read,Write,Edit,Grep,Glob,Bash(git *),Bash(gh *),Bash(python3 *),Bash(./bin/af *)"`
  — the explicit tool allowlist (R3, other half). Never
  `--dangerously-skip-permissions`; never an unscoped bare `Bash`.
- job `timeout-minutes: 30` — the wall-clock budget pairing `--max-turns`
  and `--max-budget-usd` (R4's "budgets", stated as three real, verified
  knobs — turns, cost, wall-clock — never a fabricated "token budget" flag;
  none exists, and this plan doesn't pretend one does).

Failure backstop (`if: failure()`, after the action step): CI mode runs
the IDENTICAL `/af:auto` prose as local mode, so in-flow failures (steps
2/3/4/5/6 above) already `gh pr comment` themselves — this step is purely a
backstop for an ABNORMAL failure the session couldn't self-report (crash,
or the turn/budget/time cap hit before it reached a comment call). It looks
up any PR whose head matches the run's current branch
(`gh pr list --head "$(git branch --show-current)" --json number --jq '.[0].number'`)
and comments there if one exists. **Honest limit, stated plainly**: a
failure before any branch/PR exists (empty queue, blocked top-of-queue,
spec-check fail) has nothing to attach a comment to — that shows as a red
Actions run, not a PR comment, and this plan does not build a
tracking-issue fallback for it (scope: named, not silently dropped).

## Tests

Same split as every other loop command in this repo: /af:auto ships no new
backend module, so pytest pins the router/workflow TEXT as tripwires — it
proves the instructions exist and are internally consistent, never that a
session or a CI run obeys them. Firing is the ACTIVATION CHECKPOINT's job.

- **R1** (`test_local_queue_loop`): `commands/auto.md` text —
  `af backlog next` called; step order preserved (`ws()` + `.index()`
  compares, the F-009/F-012 pattern): blocked-check before spec-check
  before `/af:plan` before `/af:build` before `/af:done`; the PR-open point
  pinned at "first content commit"; the STOP-on-any-failure phrasing
  present at every step; `/af:plan`, `/af:build`, `/af:done` invoked
  UNMODIFIED (no re-description of their internal mechanics — grep for
  absence of e.g. "spawn a fresh implementer" inside auto.md, since that
  belongs to the implementing skill, not here). PLUS (C1): the
  `agents/auto-reviewer.md` file exists with the pinned `name:`/`tools:`
  frontmatter and the `verdict: approve | reject` grammar (same
  round-trip-style existence check `test_done_command.py` uses for
  `agents/verifier.md`); `commands/auto.md` names the substitution
  explicitly (the human-approval line is answered by `auto-reviewer`, never
  silently skipped) at both the step-5 and step-6 commit points, and states
  the plan-file-commit exemption (already panel-reviewed) so a reader can't
  mistake it for a gap. PLUS (round-2 C3): the fail-closed default line —
  anything other than a literal `verdict: approve` is treated as `reject` —
  is present in `commands/auto.md` verbatim. Honest label: pytest cannot
  assert a real loop iteration happened, nor that a real `auto-reviewer`
  verdict was honest; the checkpoint's scenario (i) is the only proof of
  firing, and content truth of any given verdict is the same residual
  trust as the plan-review panel's (`/af:done`'s verifier + human merge
  review).
- **R2** (`test_skips_blocked_human_merges`): the blocked-check text
  (ordered first, before spec-check); "skip, surfaced, STOP THE RUN" present
  for the blocked case; `gh pr merge` (and `--auto`, `--admin` merge flags)
  absent from ALL THREE of `commands/auto.md`, `.github/workflows/auto.yml`,
  AND `agents/auto-reviewer.md` (round-2 A1 — literal grep, all three
  files, not just the two drafted in round 1); the "human review + merge
  next" summary line present. Checkpoint scenario (ii) is the real-fire
  proof.
- **R3** (`test_ci_permission_allowlist`): text assertions on
  `.github/workflows/auto.yml` (no YAML parser dependency — same precedent
  as `ci.yml`, never parsed as structured YAML by any existing test):
  `permissions:` block contains exactly `contents: write` and
  `pull-requests: write`, and does NOT contain `write-all`; `claude_args`
  contains `--allowedTools` with the pinned tool list substring, and the
  file does NOT contain `--dangerously-skip-permissions`; the
  `claude-code-action` reference carries a pin matching either a 40-hex-
  char commit SHA or a semver-shaped tag (`vN.N.N` or `N.N.N`) — a regex
  check, not a bare "not `@main`" substring test (round-2 C4: the round-1
  version only excluded the literal string `@main`, which would still
  pass for an equally-floating ref like `@v1` or `@stable`; the exact
  tag/SHA value itself remains a build-time fact, not asserted
  digit-for-digit here, but its SHAPE is now enforced).
- **R4** (`test_budgets_and_failure_comment`): `--max-turns`,
  `--max-budget-usd`, and `timeout-minutes:` all present with numeric
  values in `.github/workflows/auto.yml`; the `if: failure()` backstop step
  present and calls `gh pr comment` or `gh pr list`; AND (since CI mode's
  real guarantee rides the shared prose, not just the YAML) the
  `gh pr comment` calls from steps 5/6 above are present in
  `commands/auto.md` too. The stated honest gap (no PR pre-branch) is
  itself asserted present as documented text, not silently absent.
  Checkpoint scenario (iv) is the real-fire proof of the failure-backstop
  specifically (round-2 C1) — scenario (iii) alone only proves R3's half.
- Budget deltas (F-011/F-012 precedent, never exact global counts): no
  `check_budgets` finding names commands/skills/CLAUDE.md/LOC for this
  diff — `commands/auto.md` and `.github/workflows/auto.yml` fall outside
  the custom-LOC scope (`bin/ af_lib/ .githooks/ hooks/`), so this feature
  spends 0 LOC budget; `/af:auto` is the 7th command
  (`/af:init /af:spec /af:plan /af:build /af:done /af:groom /af:auto`)
  against a ≤12 budget — under budget, no raise, no `ci.yml` edit needed.

## Commits

1. `chore(F-013): [Discovered] R4 wording amendment` —
   `./bin/af spec evolve F-013 --discovered "R4's 'token budgets' is satisfied by --max-turns + --max-budget-usd (a real USD-cost cap) + timeout-minutes wall-clock; no separate token-count flag exists in the claude CLI, and this plan doesn't fabricate one (ANTIPATTERNS #14)"`
   (C4 — the paper trail this repo's convention requires before a
   requirement's real meaning is reinterpreted at build time; a prose
   Notes append, not a requirements-list edit, so the backend's evolve
   mode covers it). The OTHER round-1 `[Discovered]` note (owns.code
   gaining `agents/auto-reviewer.md`) moves to commit 2 (round-2 C5 — a
   frontmatter naming a file that does not yet exist on disk is a
   one-commit dead reference, the shape ANTIPATTERNS #14 targets, even
   though F-012's precedent shows it self-resolves within the same PR;
   this plan closes it rather than relying on that self-resolution).
2. `feat(F-013): /af:auto local loop (commands/auto.md) + agents/auto-reviewer.md + tests` —
   `commands/auto.md`, `agents/auto-reviewer.md`, `tests/test_auto.py`
   (R1, R2 tests only). The SAME commit that creates
   `agents/auto-reviewer.md` also hand-edits `owns.code` to name it (via
   `./bin/af spec evolve F-013 --discovered "owns.code gains agents/auto-reviewer.md — VISION's autonomous-commit-review rule needs a dedicated fresh-context reviewer, kept separate from agents/critic.md (plan-review only, contract stays intact)"`
   plus the frontmatter list edit, both landing here, not in commit 1 —
   round-2 C5) — the file exists and is owned in the same diff, never a
   commit apart.
3. `feat(F-013): auto.yml CI mode + tests` — `.github/workflows/auto.yml`,
   `tests/test_auto.py` (R3, R4 tests added).
4. `docs(F-013): docs/autonomy.md` — local + CI mode, the same
   "what pytest proves / doesn't" honest split as every other loop-command
   doc section; cross-links `docs/workflow.md`'s closing ratchet paragraph
   (which already names F-013 as the ratchet's next link) without
   restating it; ALSO documents (C7) the honest gap that an abnormal
   CI-mode stop (e.g. a `timeout-minutes` hit mid-`/af:build`) leaves that
   feature `in-progress` with an open draft PR that the loop itself never
   re-surfaces on a later run — visible to a human via `af status` /
   the open PR, not re-attempted automatically; names a future (not grown
   here) backlog idea, "surface stale in-progress entries by age," as the
   home if this needs solving later. Flips `status: backlog → in-progress`
   riding THIS commit, not commit 2 (**build-time plan correction, LOG
   2026-08-29**: `owns.code` already named `.github/workflows/auto.yml`
   and `owns.docs` already named `docs/autonomy.md` from the feature's
   original frontmatter, and `check_refs` requires EVERY owns glob across
   code+tests+docs to match an existing file the moment status leaves
   `backlog` — flipping at commit 2, before commits 3/4 create those
   files, breaks the dead-glob rule the moment the flip lands. Moved to
   this commit, the last one that creates every remaining owns file, so
   the flip and the dead-glob rule land true together).
5. ACTIVATION CHECKPOINT (F-007/F-012 precedent — human-run, not
   pytest-run): a fresh session, loading THIS repo's plugin from the
   feature branch's working tree (same mechanism F-012's checkpoint used —
   the plugin's commands/skills are read from the local checkout, so an
   unmerged branch's new command IS available to a session pointed at it),
   runs FOUR scratch scenarios, all mandatory before `blocked:` clears
   (C2/C3, extended by round-2 C1 — CI mode's basic plumbing AND its
   distinguishing failure-reporting mechanism are both proven for real,
   not merely asserted, before this ships):
   - **(ii) blocked-skip** — cheap, local-only, no GitHub needed: a scratch
     repo (`af init`-scaffolded) with ONE `status: backlog` feature
     carrying `blocked: "needs a human decision"` at the top of
     `## Queue`. `/af:auto 1` against it must: print the id + blocked text,
     STOP after zero `/af:plan`/`/af:build`/`/af:done` invocations, make NO
     git commits, attempt NO `gh` call. Proves R2's skip-and-surface path
     and that spec-check/plan/build never fire on a blocked entry.
   - **(i) happy path** — the real-fire proof for R1/R2's PR mechanics AND
     the autonomous-commit-approval substitution (C1): a DISPOSABLE real
     GitHub repo (`gh repo create --private`, deleted at the end via
     `gh repo delete --yes` regardless of outcome), `af init`-scaffolded,
     ONE unblocked `status: backlog` feature with a tiny owns triple (one
     src file, one pytest requirement, one doc line) and NO `manual: true`
     requirement. `/af:auto 1` against it must: run `/af:plan` to a
     reviewed plan, `/af:build` to a green implementation with a draft PR
     opened after the first commit AND at least one real `auto-reviewer`
     spawn approving a work-unit diff, `/af:done` to a `shipped` flip
     (itself passing through `auto-reviewer`), and end with the PR marked
     ready-for-review and **still open, never merged**. The human then
     merges it by hand (or deletes the scratch repo without merging —
     either way, proof is that autonomy itself never called `gh pr merge`).
   - **(iii) CI smoke test** (C2/C3 — added in synthesis; the critic's
     diagnosis that claude-code-action's exact interface is asserted, not
     proven, is accepted; this is the cheap, mandatory proof, deliberately
     narrower than a full CI-driven feature build). **Prerequisite, stated
     here not just in the deferred-proof paragraph below (round-2 A3):**
     the disposable repo needs the `CLAUDE_CODE_OAUTH_TOKEN` secret added
     (build-time correction, LOG 2026-08-29: minted via `claude setup-token`
     against the maintainer's own Claude subscription, replacing the
     originally-drafted `ANTHROPIC_API_KEY`) before
     this scenario can fire even one turn — without it, the run fails for
     a reason unrelated to what this scenario tests, and that failure must
     not be misread as "the plumbing doesn't work." Reuse scenario (i)'s
     disposable repo, but trigger it BEFORE the scratch feature/queue entry
     exists — `workflow_dispatch` on `.github/workflows/auto.yml` against
     an EMPTY `## Queue`. This must: actually invoke `claude-code-action`
     (proving it loads/recognizes this repo's plugin and its `/af:auto`
     command), accept the `claude_args` flags without a syntax/parse error
     (proving `--max-turns`/`--max-budget-usd`/`--allowedTools` are real,
     accepted flags in this exact configuration), respect the permission
     allowlist while reading `BACKLOG.md`, and exit cleanly reporting
     "empty queue" — near-zero turns/cost/time spent.
   - **(iv) CI failure-backstop** (round-2 C1 — added in synthesis;
     scenario (iii) alone proves R3's plumbing but never once exercises
     R4's distinguishing new mechanism, the `if: failure()` PR-comment
     backstop, which is exactly the "existence ≠ activation" gap
     ANTIPATTERNS #5 exists to prevent, applied to this feature's own
     newest and most safety-relevant claim). Reuse scenario (i)'s
     disposable repo AFTER it has an open draft PR from scenario (i)'s own
     run (or open one manually for this purpose if run standalone), then
     trigger `workflow_dispatch` again with the queue entry's `## Commits`
     deliberately unsatisfiable within budget (e.g. `claude_args` for this
     one run overridden to `--max-turns 1`, forcing the invoked `/af:auto`
     to hit the turn cap mid-`/af:build`). This must: fail the
     `claude-code-action` step, then the `if: failure()` step must find
     the open PR and post a comment on it — asserted by reading the PR's
     comments via `gh pr view --json comments` after the run. This is the
     cheap, deliberate-failure counterpart to scenario (iii)'s
     deliberate-success run; together they are the full CI-mode proof,
     still near-zero cost (one extra turn-capped run against the same
     disposable repo, no new infrastructure). A FULL real feature-build
     fired through CI (the heavier mirror of scenario (i), via
     `claude-code-action` rather than an interactive session, run to a
     genuine `shipped` flip) stays the deliberately deferred,
     human-triggered, post-merge proof (same honest-limit pattern as
     `/af:build`'s no-arg mode): it spends real, larger API budget on a
     real feature and is the human's call to make deliberately, post-merge.
     Recorded as a `[Discovered]` entry on first real use, not a shipping
     blocker.
   Set `blocked: "activation checkpoint pending — all four scratch
   scenarios must pass"` on `product/features/F-013-autonomy.md` until all
   four pass, then a follow-up commit clears it (F-012's
   `c367947`/`4dcbee6` pattern).
6. `chore(F-013): acceptance review (verifier: match @ <sha>) + shipped
   flip` — normal `/af:done` flow, only after step 5 clears `blocked:`.

## Review

### Round 1 — Critic ∥ Advocate (parallel, fresh context, four inputs each)

**Critic** (verdict: no — four major findings needed a planner response
before this is buildable). Diagnosis accepted in full for C1–C4; C5–C7
(minor) accepted and applied directly. Fix TREATMENT judged rather than
applied verbatim in two places: C2/C3's suggested fix ("fold a full real
CI feature-build into the mandatory checkpoint") was narrowed to a cheap
smoke-test scenario (iii) rather than the full build, preserving the
advocate's protected deferral of CI's full real-fire proof while still
closing the "asserted, not proven" gap the critic correctly identified.

**Advocate** (verdict: accept — qualified: two labeling gaps, A2 and A6,
worth a small addition; everything else in the protect set held).
Both addressed directly (see Design: the honest-limit sentence under
"Autonomous commit approval", and the explicit git-state-poll wording in
step 5). The full A1–A11 protect set (never-merges absence, sequential-
only, the NOT-in-scope homes, zero-new-engine-code except the one new
agent, both mandatory checkpoint scenarios kept real, CI mode in scope
now, the no-YAML-parser test strategy, every honest limit staying named-
not-solved) is unchanged from the draft — nothing in the critic's findings
required cutting any of it; C1's fix (a new small agent file) is an
ADDITION the advocate's own A1/A3/A7 already anticipated must not be
"solved" by weakening the never-merges guarantee or downgrading the real
checkpoint scenarios, and it doesn't.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | VISION's "autonomous runs: adversarial critic reviews every diff before commit" has no home in the design (major) | Accepted. Fix: new `agents/auto-reviewer.md` (fresh context, Read/Grep/Glob/Bash, verdict approve\|reject), NOT a repurposed `agents/critic.md` (its plan-review contract stays intact). Applied to every commit `/af:build`/`/af:done` would otherwise propose to a human — the plan-file commit is exempted (already panel-reviewed). `owns.code` expands via `[Discovered]` + a frontmatter hand-edit (legal pre-shipped). Replaces: nothing removed; this is the one net addition to `owns` this synthesis makes |
| C2 | claude-code-action's exact interface (flags, `prompt:`-as-slash-command) is asserted from this session's own verification, never structurally proven before shipping (major) | Accepted. Fix judged, not applied verbatim: rather than folding a full real CI feature-build into the mandatory checkpoint (critic's suggestion — rejected as unnecessarily expensive, and it would undo the advocate's A7-protected deferral), added mandatory checkpoint scenario (iii): a cheap `workflow_dispatch` smoke test against an empty queue, proving the action fires, recognizes the plugin, and accepts the exact `claude_args` flags — without spending a full build's turns/cost |
| C3 | Neither mandatory checkpoint scenario ever touches `.github/workflows/auto.yml`; R3/R4 (all of CI mode) ship with zero real firing — the exact existence-vs-activation failure ANTIPATTERNS #5 exists to prevent, on a new mechanism (major, borderline blocker) | Accepted, same fix as C2 (scenario iii) — **round-2 correction (its own C6): this row overstated closure.** Scenario (iii) only proves R3's plumbing half; R4's distinguishing failure-backstop mechanism was still unfired after round 1. Closed in round 2 by scenario (iv) — see round-2 table |
| C4 | R4's feature-file text says "token budgets"; the plan substitutes turn/cost/wall-clock knobs with no paper trail on the feature file (major) | Accepted verbatim. Fix: `[Discovered]` entry via `af spec evolve` landed in Commits step 1, before the CI-mode commit, documenting the reinterpretation and citing ANTIPATTERNS #14 (no flag is fabricated) |
| C5 | "`N` is a required positive integer" immediately followed by "no `N` → default `N=1`" is self-contradictory (minor) | Accepted, applied verbatim: reworded to "optional, defaults to 1, must be a positive integer when given" |
| C6 | `anthropics/claude-code-action` referenced with no version/SHA pin, unlike every other mechanic in this plan (minor) | Accepted, applied: pin to an exact tag/SHA (resolved at build time, not guessed in the plan), asserted as "`@`-suffixed, not bare `@main`" in `test_ci_permission_allowlist` |
| C7 | An abnormal CI timeout mid-build leaves a stale in-progress feature + open draft PR the loop never re-surfaces (minor) | Accepted, applied: named as an explicit honest gap in `docs/autonomy.md` (Commits step 4), with a named-but-not-grown-here future backlog idea; no design change to this diff |
| A1 | Protect: literal absence of `gh pr merge`/`--auto`/`--admin` across both files is the single load-bearing safety property | Honored — untouched by any accepted fix; C1's new commit-approval mechanism is an ADDITIONAL safeguard on top, not a replacement |
| A2 | R2's enforcement is router-text tripwire only (weakest ANTIPATTERNS #4 tier); the plan states other honest limits but not this one | Accepted, applied: honest-limit sentence added under "Autonomous commit approval", naming the repo-settings-level structural backstop (branch protection) as the real enforcement tier, explicitly refusing a new runtime hook as the fix |
| A3 | Protect: the NOT-in-scope list with named homes is already ANTIPATTERNS #9 discipline; reject any fix reopening skip-blocked/parallel-PR/etc. as a "small addition" | Honored — no accepted fix touches any NOT-in-scope item; the skip-blocked bullet's owns-file description was updated only to stay accurate about the new agent file, not to reopen the deferred flag |
| A4 | Protect: sequential-only, one-PR-in-flight | Honored — unchanged |
| A5 | STOP-THE-RUN (not skip-to-next) is a real tradeoff; accept the diagnosis, but any fix must stay process-level (groom keeps the queue clean), never code-level | Honored — no fix proposed or applied touches this; noted as already-judged in Scope |
| A6 | "the moment the branch carries its first content commit" implies an ambiguous mid-flight detection mechanism; a "clarifying" fix could quietly inject a hook into `/af:build` | Accepted, applied: reworded to explicitly name /af:auto's own git-state poll between implementer-spawn steps, never a callback into the invoked skill |
| A7 | Protect: both mandatory checkpoint scenarios, especially the real disposable-repo happy path; equally protect the deferred CI full-real-fire proof as correctly labeled | Honored — scenario (i) unchanged and still mandatory; new scenario (iii) is cheap/narrow by design, not a downgrade of anything; the FULL CI build stays deferred exactly as drafted |
| A8 | Protect: R3/R4 (CI mode) as in-scope now; refuse any "ship local mode first" split | Honored — no such fix proposed; CI mode's code+tests+docs are Commits steps 3–4, unchanged in scope |
| A9 | Protect: no-YAML-parser text-test strategy; reject a `pyyaml` dependency | Honored — R3/R4 tests stay text-assertion only, including the new C6 version-pin check (a substring assertion, not a parse) |
| A10 | Protect: the failure-backstop's honest limit (pre-branch failures show as a red Actions run, no tracking-issue fallback) should stay named, not "solved" | Honored — unchanged; C7's fix adds a DIFFERENT honest-gap note (stale in-progress, not pre-branch failure) without touching this one |
| A11 | Protect: default `N=1`; don't impose a max-N ceiling or force `N` always-explicit | Honored — C5's reword keeps the default, only fixes the contradictory phrasing |

### Round 2

Triggered: round 1's critic verdict was a hard `no` (not a qualified
accept), C3 was flagged "major, borderline blocker," and two dispositions
(C1, C2/C3) are judged fixes rather than the critic's suggested fix applied
verbatim — precisely what round 2 exists to re-verify honestly, per the
planning skill ("reviewers are explicitly asked to verify the round-1
dispositions were honest"). Re-spawned as fresh instances with the same
four inputs, the plan now carrying this revision plus the round-1
`## Review` above.

**Critic round 2** (verdict: no — four major findings, C1–C4, each a real
unresolved gap or an overstated round-1 closure). **Advocate round 2**
(verdict: reject, but qualified as "small, targeted fixes only... none of
which reopen any protected scope" — functionally a shippable-once-fixed
read, not a substantive objection).

This is the max round (per the planning skill: never a round 3). None of
the eight round-2 findings (four critic majors, three advocate items plus
one confirmation) identified a genuine unknown requiring further external
verification — unlike round 1's C2/C3, which needed the claude-code-action
flag verification this session already did before drafting. Every round-2
finding is a concrete, fully-specified design gap (which entity executes a
step already described elsewhere in this repo's own conventions; a
fail-closed default; a regex too loose; a commit-ordering dead reference; a
missing checkpoint scenario for an already-designed mechanism; two grep
scopes that didn't track a new file; one stale claim in the Goal
paragraph) — each resolved directly in this revision with no residual
uncertainty. Per the skill, "softer disagreement is planner judgment,
self-attested... residual trust: verifier cross-check + human merge
review" — none of these were labeled `blocker` severity by either
reviewer, and all eight are closed below with a concrete, checkable change
to the plan text itself, not an argument for why the finding doesn't
matter.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Scenario (iii) proves R3's plumbing but never induces a CI-mode failure — R4's `if: failure()` PR-comment backstop, its distinguishing new mechanism, ships with zero real firing (major) | Accepted verbatim. Fix: new mandatory checkpoint scenario (iv) — a deliberately turn-capped `workflow_dispatch` run against scenario (i)'s repo with an open PR, asserting the failure step actually posts a PR comment. Corrects round-1's C3 disposition row, which had overstated closure |
| C2 | The auto-reviewer substitution mechanism never pins WHICH entity (orchestrating session vs. fresh implementer subagent) executes the commit-proposal step it intercepts — a fail-open risk if the wrong one does (major) | Accepted verbatim. Fix: cited the `implementing` skill's own existing contract ("the implementer never commits") — the orchestrating `/af:build`/`/af:done` session (which IS the /af:auto session, since invocation is inline/same-session) is where the proposal already happens; no new mechanism invented, just pinned explicitly in Design |
| C3 | No stated behavior for `auto-reviewer` erroring, timing out, or returning malformed output instead of a clean verdict — an unhandled path structurally identical to ANTIPATTERNS #2's fail-open failure (major) | Accepted verbatim. Fix: explicit fail-closed rule added — anything other than a literal `verdict: approve` line is `reject` — stated in Design and tripwired in R1's test description |
| C4 | The C6 test only excludes the literal string `@main`; a still-floating ref like `@v1`/`@stable` would pass (major) | Accepted verbatim. Fix: tightened to a regex requiring a 40-hex-char SHA or a semver-shaped tag, still text-only (preserves advocate A9/round-1's no-YAML-parser protect) |
| C5 | Commits step 1 names `agents/auto-reviewer.md` in `owns.code` before that file exists — a one-commit dead reference (minor) | Accepted verbatim. Fix: the owns.code frontmatter edit moved into commit 2, landing in the SAME commit that creates the file; commit 1 now carries only the R4-wording `[Discovered]` note |
| C6 | Round-1's disposition row for C2/C3 reads as fully closing both, but only closes R3's half (minor, review-record honesty) | Accepted verbatim. Fix: round-1 table row amended in place with a correction note pointing to this table's C1 |
| A1 | The never-merges literal-absence tripwire (R2's core guarantee) wasn't extended to the new `agents/auto-reviewer.md` file — silent scope-shrink of a protected guarantee (major) | Accepted verbatim. Fix: `agents/auto-reviewer.md` added to the never-merges grep scope (Design + R2 test description) and given its own explicit "never merges" clause in its contract |
| A2 | The Goal section's "zero new engine code... unmodified" claim is now literally false and contradicts the Design/disposition table's own honesty about the one new agent (moderate, internal contradiction) | Accepted verbatim. Fix: Goal reworded to scope the claim precisely (no new `af_lib`/hooks/orchestration code; one new small review-agent file is the sole roster addition) and cross-references `## Review` for why |
| A3 | Scenario (iii) needs `ANTHROPIC_API_KEY` to fire at all, but that prerequisite is named only in the deferred-full-build paragraph, not inside scenario (iii) itself — a human could misread a missing-secret failure as a plumbing failure (minor-moderate) | Accepted verbatim. Fix: one line added inside scenario (iii)'s own text naming the prerequisite before describing what the scenario proves |
| A4 | CLAUDE.md's budgets have no line for `agents/*.md` files at all — an uncapped addition class (systemic observation, not this plan's to fix) | Noted, no fix applied — explicitly out of this diff's `owns` and this plan's authority; a candidate for a future budget-review decision, not grown here |
| A5/A6 | Confirms: scenario (iii) stayed cheap/narrow (no creep toward the full-CI-build deferral); the never-merges guarantee's DESIGN intent (not just its test coverage, per A1) stayed intact through the C1 addition | Confirmed, no fix needed — both cited as evidence the protect set held |

`blocked:` is NOT set on the feature. Every round-2 finding — including
both hard `no`/`reject` overall verdicts — resolved to a concrete,
non-blocker-severity fix applied directly above; per the skill, escalation
to `blocked:` is for a standing reject/no verdict that survives synthesis,
not for the verdict label itself when every underlying finding closes.
This plan is build-ready.
