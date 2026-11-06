---
summary: "/af:auto (F-013): the local Queue loop and its CI-mode twin — loop order, the never-merges guarantee, auto-reviewer standing in for human commit-approval, CI's permission allowlist + budgets + failure backstop, and the honest gap an abnormal CI stop leaves behind"
---

# Autonomy (`/af:auto` + CI mode)

The fourth link in the loop `/af:spec` → `/af:plan` → `/af:build` → `/af:done`
(CLAUDE.md): `/af:auto` runs that same chain, unmodified, over the Queue —
sequential attempts, one feature in flight at a time, or up to `wip_limit`
with `--parallel`, every attempt ending in
an opened (never merged) PR or an early, surfaced stop. It ships as two
surfaces sharing one set of instructions: a local slash command
(`commands/auto.md`) and a CI workflow
(`.github/workflows/auto.yml`) that runs the identical prose headlessly via
`claude-code-action`. See `docs/workflow.md`'s closing "The self-hosting
ratchet" paragraph for where F-013's own build sits in that ratchet — this
doc doesn't restate it.

## `/af:auto` — local mode

Three state-based preconditions gate the run before the loop starts: `gh`
present and authenticated (PR creation is load-bearing, not an optional
degrade), a clean tree, and `./bin/af check --all --strict` green once —
never start an autonomous run on a broken wall.

| You type | What happens |
|---|---|
| `/af:auto` | `N` defaults to `1` (best-effort label until first real use, same as `/af:build`'s no-arg mode — no `Rn` covers the default specifically) |
| `/af:auto N` | `N` sequential attempts (a budget of iterations, not successes): `af backlog next` → **blocked-check** → **spec-check** → `/af:plan <id>` → `/af:build <id>` → `/af:done <id>`, in that fixed order, every attempt |

That order is fixed and load-bearing: a `blocked:` feature is skipped and
surfaced (id + the `blocked` text verbatim) before spec-check ever runs, and
an empty-`requirements` feature is surfaced as a spec problem ("needs
`/af:spec`, not `/af:build`") before `/af:plan` ever runs. Any step failing —
a blocked entry, a spec-check miss, a plan panel ending in a standing
reject, a build stopping early (fix-loop exhaustion, an unrun ACTIVATION
CHECKPOINT entry, an `auto-reviewer` rejection, a standing lens-review
`reject`), or a `/af:done` mismatch —
**stops the whole run**, never skips ahead to a later Queue entry: queue
order is `/af:groom`'s alone to change, never `/af:auto`'s to route around.
The run report always names how many features shipped-and-PR'd and, on an
early stop, why.

`/af:auto` applies the worktree rule per attempt at loop step 1 and exits with `keep` at attempt end; CI mode takes the rule's own fallback (`git switch -c <name>` in place) — see "The worktree rule (F-012 R6)" in `docs/workflow.md`.

`/af:plan`, `/af:build`, and `/af:done` run as the `planning`, `implementing`,
and `completing` skills, **unmodified** — /af:auto never re-describes their
internal mechanics (e.g. the implementer-spawn detail belongs to `/af:build`
alone). /af:auto's own git-state poll — a plain `git log`/`git status` check
run between implementer-spawn steps, never a callback injected into the
invoked skill — is what detects the feature's branch carrying its first
content commit; that is the moment `/af:auto` pushes the branch and opens the
PR as a draft. Every later comment in the run lands on that same PR.

Sequential by default; `--parallel` runs up to `wip_limit` features at once
(the section below).

### Autonomous commit approval

VISION's rule is "interactive sessions: human approves every commit;
autonomous runs: an adversarial critic reviews every diff before commit."
`/af:auto` *is* that autonomous case, and neither `implementing` nor
`completing` is edited to know it exists (unmodified-invocation is a
protected design property) — instead, every place those skills' own text
would have an interactive session propose a commit to a human, `/af:auto`'s
own instructions intercept the moment and spawn `agents/auto-reviewer.md`
over the pending diff instead. That agent reads the diff itself (`git
diff`/`git show`, never a diff pasted into its prompt and trusted
uninspected), hunts for correctness bugs, ANTIPATTERNS violations, scope
creep beyond the feature file's own requirements, and secrets, and lists
the diff's scope changes, rejecting an unexplained narrowed `must:` or any
other feature's (R5), then emits
numbered findings (if any) and exactly one closing line, `verdict: approve |
reject`. `/af:auto` treats anything other than a literal `verdict: approve`
line — a crash, a timeout, truncated or malformed output, a missing verdict
line entirely — as `reject`: a fail-closed default stated explicitly so this
sole substitute for human approval never becomes the fail-open path
ANTIPATTERNS #2 warns against. A `reject` is handled identically to any
other build/done failure: `gh pr comment` with the reason, skip, surfaced,
stop the run. The `implementing` skill's per-unit lens review (F-023) is
inherited the same way: a specialist `reject` still standing after its one
fix iteration has no human to decide it, so `/af:auto` treats it exactly
like an `auto-reviewer` rejection — comment, skip, surfaced, stop the run.
The plan-file commit is the one exemption — it needs no
`auto-reviewer` pass because it is already adversarially reviewed by the
critic + advocate panel that just ran.

**Honest limit, stated plainly**: this is enforcement at the router-text
tier only. It stops `/af:auto`'s own instructions from proposing an
unreviewed commit; it cannot stop a session that decided, independent of
these instructions, to commit some other way. The structural backstop lives
one level down, in repo settings outside this feature's `owns` — branch
protection requiring review before merge on `main`, enforced regardless of
how a branch got its commits, and already the mechanism the never-merges
guarantee below leans on — never a runtime hook (a third in-session hook
would blow the 2-hook budget).

### The never-merges guarantee

`/af:auto` never merges a PR — the human merges every PR by hand; shipped ≠
accepted, the same rule `/af:done` already states. The enforcement is
literal absence: no `gh pr merge` (or `--auto`/`--admin` merge flag) appears
anywhere across all three files a run can execute code from —
`commands/auto.md`, `.github/workflows/auto.yml`, and
`agents/auto-reviewer.md` (the reviewer agent is a third Bash-capable actor
in the loop, so the tripwire covers it too, not just the router and the
workflow). A shipped flip only opens the PR for review (`gh pr ready`,
undraft) and posts a one-line human-facing summary — the draft PR carries
/af:done's `## Evidence` block when undrafted (R6); it never closes the
loop by merging.

### What pytest proves here — and what it doesn't

Same split as every other loop command in this repo (see `/af:build` and
`/af:done` in `docs/workflow.md`): `/af:auto` ships no new backend module, so
`tests/test_auto.py` pins the router and agent TEXT as tripwires — step
order (blocked-check before spec-check before `/af:plan` before `/af:build`
before `/af:done`), the PR-open point pinned at "first content commit", the
STOP-on-any-failure phrasing at every step, `agents/auto-reviewer.md`'s
frontmatter and `verdict: approve | reject` grammar, the fail-closed default
verbatim, and the never-merges grep across all three files. It never claims
a session obeys them: firing is the ACTIVATION CHECKPOINT's job — a
blocked-skip scenario (local-only, no GitHub needed) and a real disposable-
repo happy-path scenario that must run a genuine `/af:plan` → `/af:build` →
`/af:done` chain, spawn at least one real `auto-reviewer` approval, and end
with the PR open and unmerged. Content truth of any given `auto-reviewer`
verdict is the same residual trust as the plan-review panel's — owned by
the human merge review, not by pytest.

## Parallel mode (`--parallel`)

`/af:auto N --parallel` keeps up to `wip_limit` features (`product/af.json`,
the gate's default when absent) in flight at once so LLM latency stops idling you: each
feature runs the same per-feature attempt in its own fresh subagent and its
own worktree, ending in its own PR. A queued feature whose `owns` overlap a
feature this run started waits until that feature's PR merges — two PRs
never touch the same files — while later disjoint entries go ahead; any stop
admits nothing new and lets the live attempts finish. Background attempts
ask you their permission prompts in the main session, and you merge every
PR, in any order (two PRs that both append the decision LOG conflict at the
second merge, and you resolve it there). CI mode and interactive
`/af:build` stay sequential; the rules are commands/auto.md's parallel
section.

## CI mode — `.github/workflows/auto.yml`

CI mode runs the same `/af:auto` prose headlessly, on a schedule or on
demand, instead of inside an interactive session.

| You type | What happens |
|---|---|
| Manual dispatch (`workflow_dispatch`, `count` input, defaults `"1"`) | `claude-code-action` runs `/af:auto <count>` against this repo's checkout |
| Nothing (`schedule`, daily cron) | The same, with `count` defaulting to `"1"` |

Authentication runs off the maintainer's own Claude subscription, not a
separately-billed API key: `claude_code_oauth_token: ${{
secrets.CLAUDE_CODE_OAUTH_TOKEN }}` — `claude-code-action`'s own `action.yml`
documents this input as "alternative to `anthropic_api_key`." The secret is
minted once, outside this repo, by running `claude setup-token` (the
`claude` CLI's own command for this, requires an active Claude
subscription) and storing the result as the `CLAUDE_CODE_OAUTH_TOKEN` repo
secret.

**One-time repo setup, also required**: `plugin_marketplaces: "./"` and
`plugins: "af@agentic-af"` tell `claude-code-action` to install this repo's
own plugin before invoking Claude — `claude-code-action` does not read a
checked-out repo's `.claude/settings.json` for marketplace/plugin
registration in headless "agent mode" at all; without these two inputs,
`/af:auto` is simply an unrecognized command (observed live as a false
"success": `num_turns: 0`, `total_cost_usd: 0`). This repo self-hosts (the
checkout IS the plugin source), so the bare relative path is correct here;
an external adopter's own copy of this workflow would instead reference
wherever their own `.claude/settings.json` already resolves the plugin
from. Separately, `gh pr create` fails with "GitHub Actions is not
permitted to create or approve pull requests" unless the repo's own Actions
settings explicitly allow it — **Settings → Actions → General → Workflow
permissions → "Allow GitHub Actions to create and approve pull
requests"** — a repository-level gate independent of (and layered on top
of) the job's own `permissions:` block below (which already correctly
grants `pull-requests: write`). Both of these are one-time setup steps a
repo adopting CI mode needs before its first real run, alongside minting
the `CLAUDE_CODE_OAUTH_TOKEN` secret above.

The `claude-code-action` step also passes `github_token: ${{
secrets.GITHUB_TOKEN }}` explicitly — the same token the failure-backstop
step below already uses. Without it, the action's own `setupGitHubToken()`
falls back to exchanging a GitHub OIDC token for a scoped GitHub-App token
via Anthropic's backend, which needs `id-token: write` — a permission this
workflow's least-privilege `permissions:` block (below) deliberately never
grants. Passing the job's own already-scoped token instead short-circuits
that exchange entirely (`OVERRIDE_GITHUB_TOKEN`, verified in the action's
own source, `src/github/token.ts`) and needs no new permission. Caught by
checkpoint scenario (iii)'s real-fire, not by the pre-checkpoint text
verification — see `product/decisions/LOG.md`'s 2026-08-30 entry.

The `claude-code-action` step's `prompt:` is a multi-line block, not the plain
`/af:auto <count>` string alone: it prefaces the command with an explicit
instruction to pass `run_in_background: false` on every `Agent` tool call for
the whole run. This is another build-time correction (LOG 2026-08-30,
checkpoint scenario (iv) real-fire) of the same shape as the `auto-reviewer`
substitution and the git-state-poll addition above — an `/af:auto`-owned
layer on top of an unmodified skill, never an edit to the skill itself.
Claude Code v2.1.198+ defaults `Agent`/`Task` subagent spawns to background
execution unless told otherwise, and the (protected, unmodified) `planning`
skill's own "spawn critic + advocate in parallel" text doesn't say so; a live
headless run defaulted both spawns to background, then gave up waiting for
them, producing a silent no-op — zero commits, zero PR, reported "success."
The preface fixes this for the whole run (`/af:build`'s implementer and
`auto-reviewer` spawns, `/af:done`'s verifier, not just the plan panel),
confirmed live afterward via `subagent_stats` showing `background: 0` for
every spawn.

The job's GitHub-token permissions are an explicit allowlist, never a
blanket grant: `contents: write` and `pull-requests: write`, nothing
else (no `issues`, no `actions`, no `packages`, never `write-all`). The
`claude-code-action` step carries its own explicit tool allowlist —
`--allowedTools "Read,Write,Edit,Grep,Glob,Bash(git *),Bash(gh *),Bash(python3
*),Bash(./bin/af *)"` — never `--dangerously-skip-permissions`, never an
unscoped bare `Bash`. `claude-code-action` itself is pinned to an exact
commit SHA behind a release tag, never a floating ref like `@main`.

Three real budgets bound the run: `--max-turns 80`, `--max-budget-usd 5` (a
real USD-cost cap), and the job's own `timeout-minutes: 30` wall-clock cap.
These are the three real, verified knobs the `claude` CLI actually exposes —
no separate token-count flag exists, and this workflow doesn't pretend one
does.

**Honest limit, stated plainly**: 80 is a starting point, not a calibrated
number — there is no universally-correct `--max-turns` for an arbitrary real
project (feature complexity varies too much to guess precisely; ANTIPATTERNS
#14). It's roughly double the previously shipped default of 40 — raised
because the one real multi-commit data point observed so far, the
checkpoint's own small, 2-work-unit fixture, needed 71 turns for a full
`/af:plan` → `/af:build` → `/af:done` cycle, meaning that old default of 40
would have misclassified that genuinely successful run as failed: a run
that exceeds the configured maximum is classified as a failed step even
when it reported success before the wrapping action noticed. Adopters
should watch their own CI run
turn-counts and raise this further if genuinely successful runs keep
getting misclassified as failed.

**Failure backstop**: CI mode runs the identical `/af:auto` prose as local
mode, so in-flow failures (a blocked entry, a spec-check miss, a plan/build/
done stop) already `gh pr comment` themselves — no CI-specific code is
needed for those. The `if: failure()` step exists purely as a backstop for
an *abnormal* failure the session couldn't self-report: a crash, or the
turn/budget/time cap hit before the session ever reached a comment call. It
looks up any open PR whose head matches the run's branch (`gh pr list
--head "$(git branch --show-current)" ...`) and comments there if one
exists. **Honest limit, stated plainly**: a failure before any branch or PR
exists (empty queue, blocked top-of-queue, spec-check fail) has nothing to
attach a comment to — that shows as a red Actions run, not a PR comment,
and this workflow does not build a tracking-issue fallback for it.

### What pytest proves here — and what it doesn't

`tests/test_auto.py` pins `.github/workflows/auto.yml` as text (no YAML
parser, same precedent as `ci.yml`): the `permissions:` block's exact
contents, the presence of `claude_code_oauth_token` and the absence of
`anthropic_api_key` (locking in the subscription-auth choice above as a
tripwire), the presence of `github_token` and the absence of `id-token:
write` anywhere in the file (locking in the OIDC-avoidance fix above as a
tripwire), the presence of `plugin_marketplaces` and `plugins:` (locking in
the plugin-loading fix above as a tripwire — without these two
`claude-code-action` inputs, `/af:auto` is simply unrecognized in headless
mode), the presence of `run_in_background: false` and `no later turn` in the
`prompt:` block (locking in the foreground-subagent fix above as a
tripwire), the `--allowedTools` string, the absence of
`--dangerously-skip-permissions`, the `claude-code-action` pin's SHAPE (a
40-hex commit SHA or a semver-shaped tag — an equally-floating `@v1` or
`@stable` still fails this), `--max-turns`/`--max-budget-usd`/
`timeout-minutes` all present with numeric values, the `if: failure()` step
calling `gh pr list`/`gh pr comment`, and the honest pre-branch-failure gap
stated as documented text. It never claims the action actually fires,
recognizes this repo's plugin, or accepts these exact flags without a parse
error — that is the ACTIVATION CHECKPOINT's cheap CI smoke-test scenario
(an empty-queue `workflow_dispatch` run) — nor that the failure backstop
actually posts a comment on a real failed run — that is the checkpoint's
separate, deliberately turn-capped failure scenario. A full real feature
build fired through CI end-to-end stays a deliberately deferred,
human-triggered, post-merge proof (the same honest-limit pattern as
`/af:build`'s no-arg mode): it spends real, larger API budget and is the
human's call to make, not a shipping blocker.

## Honest gap: an abnormal CI stop leaves a stale in-progress feature behind

If CI mode's `timeout-minutes` (or `--max-turns`/`--max-budget-usd`) is hit
mid-`/af:build` — or any other abnormal stop the failure backstop catches —
the feature is left `in-progress` with an open draft PR, and the *next*
scheduled or dispatched run does **not** re-attempt it: `af backlog next`
only ever returns a fresh `status: backlog` entry (in-progress features
aren't in `## Queue` — backlog-only, per `docs/backlog.md` — so out of
`/af:auto`'s reach by construction, not by a missing check). Nothing about
this loop re-surfaces that stalled feature automatically.

This is visible to a human, just not automatically re-driven: `af status`
shows it (an open PR whose changed files hit the feature's `owns` globs
ranks as `awaiting-merge`; absent that, `in-progress` alone renders as
`building`), and the draft PR itself sits open with the failure-backstop's
comment (if one landed) or a plain red Actions run as the only trace. A
human notices it the way they'd notice any other stalled PR — by looking —
and resumes it by hand (most simply, a manual `/af:build <id>` continuing
from the existing branch).

Solving this — automatically flagging a stale in-progress entry so a human
(or a future `/af:auto` revision) doesn't have to notice it by eye — is a
named, not-built-here backlog idea: **surface stale in-progress entries by
age**, the natural home for it once/if this recurs enough to earn a feature
of its own. This doc names the gap and its future home; it does not close
it.
