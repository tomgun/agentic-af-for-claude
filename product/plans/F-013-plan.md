# Plan: F-013 — Autonomy, evolution R5–R7 (auto-reviewer scope changes; the draft PR's evidence body; parallel mode)

Feature: `product/features/F-013-autonomy.md` (R1–R7; effective lenses: code-quality,
security, simplicity, testing — project defaults; `platforms:` unset). R1–R4 shipped
2026-08-30 under `product/plans/F-013-plan-v1-shipped-2026-08-30.md` (renamed aside by this
plan's commit, the F-005/F-023 precedent); this plan changes R1–R4 nowhere. Founding context:
milestone 2 items 3 and 4 (LOG 2026-11-05) — the F-011/F-012 boundary clause's autonomous
half and the human's `/af:auto` parallel-mode line ("2-3 agents at once so LLM latency stops
idling the developer … the feature is the unit of parallelism … owns globs pairwise disjoint
… an overlapping feature waits until the earlier PR merges … zero engine code"), plus the two
`follow-up for F-013` lines F-011's unit recorded. This branch stacks on F-008's head
019674b, which stacks on F-011's b2c945b and F-012's b33e304 (the LOG 2026-11-05 rule), so
F-011 R7/R8's text (commands/done.md step 7 — the push-and-PR step `/af:done` runs, which
finds an open PR by its head commit and writes the `## Evidence` block; agents/verifier.md's
`scope changes:` bullet) and F-012 R7's commit question are ON this branch: every pointer
below has its target here, the tests assert the targets, and the human merges the stack in
order (A6, C9).

Platform facts this plan rests on (claude-code-guide, 2026-11-06, code.claude.com/docs
sub-agents and worktrees pages; the first three are already on F-013's Notes, the last two
unit 1 records): a subagent spawned with the Agent tool can spawn its own subagents, three
layers below the main conversation by default; a subagent never has AskUserQuestion and
invokes plugin skills through the Skill tool; `isolation: worktree` makes a worktree whose
path and branch naming the docs do not pin, so the SESSION applies the worktree rule itself
and the per-feature subagent enters that worktree by path (F-012 Notes 2026-10-17); a
BACKGROUND subagent's permission prompts surface in the main session, named by subagent, and
the human approves or denies each (auto-denial only under `permissionMode: dontAsk`) — so
parallel mode keeps the human at the permission point and needs no broader allow rules; a
background subagent's result reaches the session as a completion notification in a later
turn, and a nested background child that outlasts its spawner reports to the main
conversation instead — so inside an attempt every nested spawn runs in the FOREGROUND (the
fix F-013's 2026-08-30 Notes already proved in CI); the working directory of a nested
subagent is NOT documented, so every spawn an attempt makes names the worktree's absolute
path in its prompt and the checkpoint asserts the main checkout stays clean. Gate facts:
`wip_limit` lives in product/af.json, `DEFAULT_WIP` in af_lib/gate.py (2 today; the test
compares the router's number with that constant), the check counts in-progress features on
each gated range's head tree; `af_lib.checks.glob_hits(pattern, path)` is the one owns-glob matcher the checks and the gate share and `af_lib.spec.load_features(root)` the loader (returning `(features, errors)`) — the admission rule reuses both through a `python3 -c` one-liner run 2026-11-06 against this repo (F-011/F-012 overlap on docs/workflow.md → exit 3; F-005/F-013 → exit 0; an unknown ID → a traceback, exit 1, which the route reads as a STOP, never as a verdict), never a shell-interpolated glob.

## Goal

Three additions, all text: the auto-reviewer lists what a pending diff did to the spec and
rejects an unexplained narrowing (the boundary clause's autonomous half); the draft PR
/af:auto opens carries /af:done's evidence block when it is undrafted, by letting the
completing route's own push-and-PR step find and fill it; and `/af:auto N --parallel` runs
up to `wip_limit` features at once, each in a fresh per-feature subagent in a worktree the
session made, the feature being the unit of parallelism and owns-disjointness against every
unmerged attempt the admission rule. Zero engine code, zero new files, zero budget change.
Truth ownership is unchanged: the skills run unmodified inside each attempt, the
auto-reviewer stands in for the human at every commit, the human merges every PR and answers
every permission prompt; pytest pins the text and the pointer targets; a human-run checkpoint
on a throwaway GitHub repository proves a parallel run fires; the verifier and the human
merge own content truth.

## Scope

Covered: R5 (auto-reviewer scope changes), R6 (the draft PR's evidence body), R7 (parallel
mode — its `must:` reworded in the plan commit, C11: "a worktree the session makes per the
worktree rule, zero engine code" replaces "the platform's worktree isolation", with a dated
Notes line naming R7, R5's own rule applied to this plan).

NOT in scope, with homes:
- The evidence block's content and the PR-selection rule — F-011 R7 (commands/done.md step 7
  owns them); R6 only says the draft PR is the one that step fills and that /af:auto undrafts
  it afterwards.
- The verifier's scope-changes grammar — F-011 R8; R5 mirrors its shape for the commit-time
  reviewer and points at it.
- Raising `wip_limit` — an af.json edit plus a LOG line when review keeps up (the Ideas
  line's words); this plan reads the value. A hard cap is refused: af.json is human-merged
  and gate-validated, and `N` bounds every run (security-6, accepted with that reason).
- CI mode parallelism — `.github/workflows/auto.yml` keeps `/af:auto <count>` sequential.
- Interactive `/af:build` — stays serial.
- A scheduler, a lock file, a state file for running attempts — refused (ANTIPATTERNS 4, 9,
  no machine-local memory): the running set and the attempted set are the session's own
  lists for this run, and every durable fact (branch, PR, worktree, merge state) is git's and
  GitHub's.
- Re-reading the queue mid-run after a merge — a feature waiting on an unmerged PR stays
  waiting for the rest of the run and is reported so; the next `/af:auto` run re-reads the
  queue (R7's "the queue is re-read" is the next run's first step).
- An `af` helper for owns overlap — the pure decision is one `python3 -c` line over the
  existing `af_lib.checks.glob_hits` (cq-2's second option); a named helper is a later line
  if the one-liner proves brittle.

## Design

### Surface 1 — `agents/auto-reviewer.md` (R5)

The `Hunt for:` list gains one bullet after the lens bullet:

> - Scope changes (F-013 R5, the verifier's F-011 R8 mirror): `git diff HEAD --
>   product/features/` is part of your diff — for the feature under review list every
>   `[Discovered]` Notes line it adds (its date and first clause) and every requirement
>   whose `must:` it changes or removes, as `RN must: changed | removed`; a `changed` or
>   `removed` `must:` with no dated Notes line in the same diff that names that RN (an ID
>   range such as R6–R8 names each ID in it) is a `reject` — the implementer may evolve the
>   spec mid-unit, and a narrowed requirement would otherwise pass unseen; an `added`
>   requirement is listed, never a reject by itself. Any change to another feature's
>   `must:` lines is a `reject` outright (the implementer never touches another feature's
>   file). You check that an explanation exists; whether it justifies the change is the
>   verifier's judgment at /af:done (F-011 R8) and the human's at merge.

The output contract gains one line between the findings and the verdict: "- One line
`scope changes: <the items above, or none>` — always present: commands/auto.md treats a
report without it as no verdict." Pinned: `scope changes:`, `RN must: changed | removed`,
`names that RN (an ID range such as R6–R8 names each ID in it)`, `an \`added\` requirement is
listed, never a reject by itself`, `Any change to another feature's \`must:\` lines is a
\`reject\``, `always present: commands/auto.md treats a report without it as no verdict`; the
bullet sits after the lens bullet and before `Never re-run`; the output line sits before
`Exactly one closing line`.

### Surface 2 — `commands/auto.md` (R5's consumer, R6)

1. The "Fail-closed default" paragraph of "Autonomous commit approval" gains, after "a
   missing verdict line entirely — as `reject`": ", and so is a report without its `scope
   changes:` line (F-013 R5: a review that skipped the check is a non-review)" (C10,
   simplicity-3). Pinned: `a report without its \`scope changes:\` line`.

2. Step 7 ("Shipped flip committed → `git push`, `gh pr ready <PR>` (undraft), `gh pr comment`
   …") becomes:

   > 7. Shipped flip committed → `/af:done`'s push-and-PR step (commands/done.md step 7) has
   >    pushed, found this attempt's draft PR by its head commit and filled it under
   >    `## Evidence` with the evidence block, the draft body kept — /af:auto adds nothing
   >    to the body (R6); then `gh pr ready <PR>` (undraft) and `gh pr comment` a one-line
   >    summary ("`/af:auto` shipped `<id>`; human review + merge next"). …

   The step-5 draft-PR bullet's body text stays byte-identical. Pinned: `found this attempt's
   draft PR by its head commit and filled it under \`## Evidence\``, `/af:auto adds nothing
   to the body`; `human review + merge next` survives.

### Surface 3 — `commands/auto.md`, the parallel route (R7)

The router's first paragraph gains "`--parallel` after `N` selects the parallel mode below".
A new section after the sequential loop's "Attempt end" paragraph and before "### Autonomous
commit approval"; the sequential loop's steps 2–7 are referred to as "the per-feature
attempt" (cq-3) — a label added in one sentence before step 2 of the sequential loop: "Steps
2–7 are the per-feature attempt; parallel mode runs them inside a subagent."

> ### Parallel mode — `/af:auto N --parallel`
>
> The same preconditions, plus `wip_limit` read from `product/af.json` (absent → the gate's
> `DEFAULT_WIP`, 2 today). The feature is the unit of parallelism: one branch, one PR, one
> owns set. The session keeps up to `wip_limit` attempts live at once and never runs a
> skill itself:
>
> 1. Admission: the session reads `## Queue` of `product/BACKLOG.md` once (read-only, the
>    backend's order) and walks it in order, skipping entries this run already attempted;
>    `af backlog next` is unchanged. A Queue entry is a candidate only if its id matches the backend's grammar `(F|NFR)-\d{3}` and `product/features/<id>-*.md` exists — anything else is skipped and reported `queue entry refused: <line>` (the raw line never reaches a command). A candidate starts only when its `owns` do not overlap
>    any OCCUPIED set — the owns of every attempt this run started whose PR is not yet
>    merged, live or ended (`gh pr view <PR> --json state`; R7's "waits until the earlier
>    PR merges"). Overlap is decided by one `python3 -c` line over the vendored matcher,
>    never a shell-interpolated glob:
>    `python3 -c 'import sys; from af_lib import checks, spec; by = {f.id: f for f in spec.load_features(".")[0]}; a, b = (checks._owns_globs(by[i]) for i in sys.argv[1:3]); hit = any(checks.glob_hits(x, y) or checks.glob_hits(y, x) or x == y for _, x in a for _, y in b); sys.exit(3 if hit else 0)' <id A> <id B>`
>    — exit 3 = overlap (a glob of one matching an entry of the other, or an equal entry, so a file neither has created yet still collides), exit 0 = disjoint, any other exit (a traceback exits 1) = STOP the run naming the output — a crash is never read as a verdict; an `owns` entry outside
>    `[A-Za-z0-9_./*-]` is refused: skip, surfaced (`owns entry refused: <entry>`). A
>    waiting candidate does not block later disjoint entries and keeps its queue position;
>    it is re-checked when a live attempt ends or a PR of this run merges. The report names
>    each wait as `waiting: capacity` or `waiting: overlaps <id> (PR #n unmerged)`.
>    `blocked:` and spec-check refusals apply as in the sequential loop (skip, surfaced). A
>    candidate whose branch `worktree-<name>` or worktree already exists is skipped and
>    surfaced as `prior attempt evidence present` — never reused, never removed.
> 2. Worktree: the session applies the worktree rule above for `<name>` (its `git worktree
>    add` branch; `<name>` is the feature file's basename, `[a-z0-9-]` by the rule) — never
>    `isolation: worktree` (the platform's own naming is unpinned; the rule's names keep
>    `af status`'s `removable:` listing and the branch grammar true).
> 3. Attempt: spawn ONE fresh per-feature subagent through the platform's agent tool, in the
>    background, whose prompt names `<id>`, that worktree's absolute path and the
>    per-feature attempt (steps 2–7 above) by reference; its first act is EnterWorktree with
>    that path, its second a check that the Agent and Skill tools are present — otherwise it
>    STOPs the attempt with reason `nesting unavailable`; it runs the per-feature attempt
>    through the Skill tool, every spawn it makes (panels, implementers, the auto-reviewer,
>    the verifier) in the foreground and naming that worktree's absolute path in its prompt;
>    the autonomous commit approval and the unconfirmed-manual rule apply inside it as the
>    per-feature attempt already says (it has no AskUserQuestion; its permission prompts
>    surface in the main session for the human); it ends with ExitWorktree `keep` and a
>    report that names its PR or its STOP reason — an attempt that ends with neither is
>    reported as STOP `silent end`.
> 4. Run end: `N` counts attempts started; the run ends when no attempt is live and either
>    `N` is reached or no candidate can start (every remaining entry attempted or waiting).
>    After any attempt STOPs, no new attempt starts and live attempts finish (the sequential
>    loop's stop-for-a-human property kept). The report lists every attempt: shipped-and-PR'd
>    (PR #n), stopped (why), and every entry left waiting (on whom); a `.lock` error from two
>    worktrees touching the shared `.git` at once is retried once, then a STOP with that
>    reason.
> 5. Merging stays the human's, in any order: each PR's head tree carries only its own
>    in-progress flip, so the gate's `wip_limit` count holds per PR; two attempts that both
>    append `product/decisions/LOG.md` conflict at the second merge — the report says so, and
>    the human resolves at merge (never a rebase by the run). The run needs no allow rule
>    beyond the sequential loop's; `gh pr merge`, `--auto` and `--admin` are never allowed.
>
> Without `--parallel`, and always in CI mode (one runner, one session), the loop above is
> sequential; interactive `/af:build` stays serial.

Pinned strings (test; each inside the parallel slice, whose two markers must each occur
exactly once — cq-5, testing-2; the five step labels `1. Admission`, `2. Worktree`, `3.
Attempt`, `4. Run end`, `5. Merging` index-monotonic): `### Parallel mode — \`/af:auto N
--parallel\``, `absent → the gate's \`DEFAULT_WIP\`, 2 today` (the number compared with
`gate.DEFAULT_WIP`), `walks it in order, skipping entries this run already attempted`, `every
attempt this run started whose PR is not yet merged, live or ended`, `gh pr view <PR> --json
state`, `checks.glob_hits(x, y) or checks.glob_hits(y, x) or x == y`, `never a
shell-interpolated glob`, `outside \`[A-Za-z0-9_./*-]\` is refused`, `does not block later
disjoint entries`, `waiting: capacity`, `waiting: overlaps <id> (PR #n unmerged)`, `queue entry refused: <line>`, `prior attempt evidence present`, `applies the worktree rule above for \`<name>\``, `never
\`isolation: worktree\``, `its first act is EnterWorktree with that path`, `nesting
unavailable`, `in the foreground and naming that worktree's absolute path`, `has no
AskUserQuestion`, `STOP \`silent end\``, `After any attempt STOPs, no new attempt starts and
live attempts finish`, `retried once`, `Merging stays the human's`, `never allowed`, `the loop
above is sequential; interactive \`/af:build\` stays serial`; `Steps 2–7 are the per-feature
attempt` in the sequential slice; `gh pr merge`, `--auto` and `--admin` stay absent from the
whole file (R2's pins).

### Surface 4 — `docs/autonomy.md` (owned doc)

The doc's real structure (the implementer's 2026-11-06 reading): the local-mode table has no step-7 row, the shipped-flip / `gh pr ready` sentence lives in the section "The never-merges guarantee", line 9 says "one feature in flight at a time", and lines 54–57 say "Sequential-only … Parallel-PR semantics are out of scope". Edits: a new section `## Parallel mode (\`--parallel\`)` placed immediately BEFORE `## CI mode` (so the local-mode subsections keep their parent): ONE paragraph for the human (what runs at once, what waits and why, who merges) ending "the rules are commands/auto.md's parallel section" — no table (C14, A7, simplicity-2); line 9's clause becomes "one feature in flight at a time, or up to `wip_limit` with `--parallel`"; the "Sequential-only … out of scope" sentences become "Sequential by default; `--parallel` runs up to `wip_limit` features at once (the section below)"; "The never-merges guarantee" gains, at its `gh pr ready` sentence, "the draft PR carries /af:done's `## Evidence` block when undrafted (R6)"; the autonomous-commit-approval paragraph gains "and lists the diff's scope changes, rejecting an unexplained narrowed `must:` or any other feature's (R5)". Pinned: `## Parallel mode`, `the rules are commands/auto.md's parallel section`, `up to \`wip_limit\` with \`--parallel\``, `R6`, `R5` in their sections, and the absence of `Parallel-PR semantics are out of scope`.

### Surface 5 — `tests/test_auto.py` (three nodes appended)

Determinism: the nodes read only the committed router, reviewer, doc and pointer targets
(agents/verifier.md, commands/done.md, af_lib/gate.py's `DEFAULT_WIP` by import) through the
file's `ROUTER`, `REVIEWER`, `ws()` and `(REPO / …).read_text`; slices use a local three-line
split that asserts each marker occurs exactly once; no clock, network, cwd or environment.
Each node's first docstring line names its requirement.

`test_auto_reviewer_scope_changes` (R5): the Surface 1 strings in the reviewer, the bullet's
and the output line's positions; the Surface 2.1 string in the router's fail-closed
paragraph; the verifier's bullet still carries `RN must: added | changed | removed` (the
mirror's target).

`test_draft_pr_evidence_body` (R6): the Surface 2.2 strings in the step-7 slice (`7. Shipped
flip committed` to `Attempt end`); commands/done.md step 7 still carries `## Evidence` and
`headRefOid` (the pointer's target); the step-5 draft body literal unchanged.

`test_parallel_mode_route` (R7): the Surface 3 strings and step order in the parallel slice;
the router's `DEFAULT_WIP` number equals `gate.DEFAULT_WIP`; the one-liner's three function names exist (`checks.glob_hits`, `checks._owns_globs`, `spec.load_features`) and the one-liner itself, extracted from the router, runs against a `tmp_path` fixture of synthetic feature files (the per-unit testing lens's finding): exit 3 for an equal entry neither feature has created, for a glob of one matching an entry of the other in each direction, 0 for a disjoint pair, and 1 (never 3) for an unknown ID; the reviewer's `changed`/`removed` reject sentence is pinned whole by the R5 node; the
sequential-loop pins of R1 unchanged; `gh pr merge`/`--auto`/`--admin` absent from the whole
router; the doc's section and its pointer sentence exist.

Seen red against (one realistic mutation per node, temporary worktree edits reverted and
reported): R5 — the bullet moved after `Never re-run`; the other-feature clause deleted; the
fail-closed clause deleted. R6 — the old step 7 (`git push`, `gh pr ready`) restored. R7 —
`live or ended` reduced to `live`; the one-liner's `or x == y` deleted; its exit code changed back to 1 (a crash would then read as overlap); `isolation:
worktree` put back; `After any attempt STOPs` clause deleted; the `DEFAULT_WIP` number
changed to 3.

### Lens self-report

- code-quality: files whose one-line job changes: three — commands/auto.md gains a second
  loop shape (a named section; the sequential loop untouched but for one label sentence),
  agents/auto-reviewer.md also audits spec drift (the stand-in for the human at commit time
  is the right party, as the verifier is at /af:done), docs/autonomy.md describes two routes;
  facts with more than one home: the evidence block (F-011 owns it, pointed at), the
  scope-changes grammar (F-011 R8 owns it, mirrored and pointed at), the worktree rule (its
  line owns it, step 2 points at it without re-quoting — cq-4), `DEFAULT_WIP` (gate.py owns
  it, the router quotes "2 today" and the test compares — cq-1). The admission decision is
  the one-liner over `glob_hits` — a named pure seam (cq-2). No volatile dependency beyond
  the platform facts in the header.
- security: trust-boundary crossings added or changed: three — (1) parallel attempts push
  and open PRs from background subagents with the human's `gh` credentials: elevation — the
  human still answers every permission prompt (a documented platform fact), no new allow
  rule is needed, `gh pr merge` never allowed (pinned); spoofing — each attempt's PR is its
  own draft found by head commit (F-011's rule), checkpoint leg (b) checks both PRs against
  their own SHAs; DoS — at most `wip_limit` live attempts and `N` started, `wip_limit` itself
  human-merged and gate-validated (accepted, security-6); (2) feature-file `owns` entries and Queue ids reach the admission check — injection: never shell-interpolated, read by the vendored parser inside one `python3 -c` with the feature IDs as argv, an id admitted only when it matches the backend's `(F|NFR)-\d{3}` grammar and its feature file exists (the per-unit security lens's finding, fixed in the one lens-fix iteration), entries outside `[A-Za-z0-9_./*-]` refused and surfaced (pinned; hostile fixture in leg (a)); `<name>` comes from the worktree rule's `[a-z0-9-]` grammar; (3) the auto-reviewer reads PR-authored
  Notes text into its report — the report is conversation, never the gate-parsed section, so
  no parser control; it checks only that an explanation exists, the verifier (F-011 R8) and
  the human judge it (security-4); any other feature's `must:` change is a reject. New
  destination (security-5): the PR body receives the same `## Evidence` block as F-011's
  interactive route, same readers, no new data class. Threat accepted without a control:
  planted feature, BACKLOG or Notes text steering a background attempt or its reviewer —
  accepted, the gate at merge and the human reading every PR are the backstop, the same as
  the sequential loop's, with the human now also at the permission prompts (security-8).
- simplicity: new moving parts: 0 files, 0 flags in code, 0 hooks, 0 keys, 0 helpers; text:
  one reviewer bullet and one output line, one fail-closed clause, one step-7 rewrite, one
  label sentence, one parallel section of five steps, one doc paragraph and two clauses;
  tests: three nodes; three requirements. Refused smaller designs: `isolation: worktree`
  (unpinned naming breaks the rule's grammar); a lock or state file (machine-local memory);
  a merged node; re-checking a waiting feature when an attempt ends rather than when its PR
  merges (refused — the spec's rule, and the only one that keeps two PRs off the same files;
  simplicity-1). What the plan replaces: step 7's own push-and-undraft becomes a pointer at
  /af:done's step; the doc restates nothing (one paragraph and a pointer).
- testing: 3 of 3 `must:` lines pinned as strings, no branch executed; the one named error
  path with no test at all: a `.lock` error on the shared `.git` (retried once, then STOP —
  prose only); checkpoint-owned paths: admission with an overlap (waits) and with a
  disjoint later entry (starts), the hostile `owns` entry (refused), a STOP inside one
  attempt (no new attempt starts), the evidence block on each undrafted PR against its own
  SHA, the reviewer rejecting a narrowed `must:` and approving an explained one, nested
  panels completing in the foreground, the main checkout staying clean (A9, C5).

## Tests

| Req | Node | Genuinely asserts | Cannot assert (owner) |
|---|---|---|---|
| R5 | `tests/test_auto.py::test_auto_reviewer_scope_changes` | the bullet with its three cases, the other-feature reject, the explanation-exists limit, the always-present output line and the router's fail-closed consumer; positions; the verifier's mirror target | that a reviewer lists and rejects, and approves an explained change (checkpoint legs (c), (e); verifier) |
| R6 | `tests/test_auto.py::test_draft_pr_evidence_body` | step 7 points at /af:done's push-and-PR step and adds nothing; the draft body literal unchanged; done.md's step 7 still holds the block and the head-commit selection | that each undrafted PR ends with its own block (checkpoint leg (b)) |
| R7 | `tests/test_auto.py::test_parallel_mode_route` | the parallel section with its five steps in order and every pinned rule; the `DEFAULT_WIP` number equal to the gate's; the one-liner's functions exist; the sequential pins intact; no merge command anywhere; the doc paragraph | that two attempts run at once, an overlap waits, a later disjoint entry starts, a hostile entry is refused, a STOP admits nothing new, nested spawns complete and the main checkout stays clean (checkpoint legs (a), (d), (f)) |

## Commits

Feature status stays `shipped` throughout (the evolve shape — re-verified at `/af:done`, no
flip). The baseline reads red ONLY on the three absent nodes.

1. **Plan commit** (this file, the v1 rename, R7's reworded `must:` with its dated Notes
   line — C11).
2. **Unit 1 — the whole evolution, one batch (5 files)**: `agents/auto-reviewer.md`,
   `commands/auto.md`, `docs/autonomy.md`, `tests/test_auto.py`, the F-013 feature file — one
   mandated dated `[Discovered]` line: the two platform facts the header added after the
   Notes line of 2026-11-06 (background permission prompts reach the main session; a nested
   background child outlasting its spawner reports to the main conversation, hence the
   foreground rule) — C16: nothing already recorded is repeated. Verify: `./bin/af check
   --all --strict`. Commit: `feat(F-013): the auto-reviewer lists scope changes; the draft PR
   carries /af:done's evidence block; /af:auto N --parallel runs up to wip_limit features at
   once (R5, R6, R7)` with the `Lens-Review:` trailer.
3. **ACTIVATION CHECKPOINT** (human-run; ANTIPATTERNS 5): a throwaway GitHub repository
   af-initialised with four backlog features whose converged plans each have one unit, queued
   F1, F3, F2, F4 — F3's owns overlap F1's on a file neither has created yet, F2 disjoint, F4
   carrying an `owns` entry with a shell metacharacter — `wip_limit` absent, the plugin
   loaded from this worktree (`claude --plugin-dir`): (a) `/af:auto 3 --parallel` starts F1
   and F2 at once, F3 waits with `waiting: overlaps F1 (PR #n unmerged)` while F2 runs, F4 is
   refused and surfaced, and a planted `## Queue` line with a malformed id (`F-001; touch x`)
   and one with a well-formed id but no feature file are each surfaced as `queue entry
   refused: <line>` (the re-spawned security lens's finding); the main checkout's `git status` stays clean throughout; each PR's
   diff touches only its own owns plus LOG.md and its feature file; each PR's plan carries a
   real panel `## Review`; (b) each undrafted PR's body carries `## Evidence` with the block
   for its own head SHA and the kept draft text; (c) a fixture unit whose implementer narrows
   a `must:` with no Notes line → the auto-reviewer's `scope changes:` line names it, verdict
   `reject`, the attempt stops and no new attempt starts (d); (e) a fixture unit whose
   implementer narrows a `must:` with a dated Notes line naming the RN → listed, `approve`;
   (f) a fixture subagent whose prompt is run with the Agent tool withheld → STOP `nesting
   unavailable`. Outcomes as dated `[Discovered]` lines on F-013 with the literals observed;
   `blocked:` while unrun; `/af:done F-013` after.
4. `/af:done F-013` — the evolve route, no flip; its PR stacks on F-008's.

## Review

**Round 1** — critic: shippable-once-fixed (C1–C16: 10 major, 6 minor); advocate: qualified
yes (A1–A9; protect set: zero engine code, files, budget, scheduler or state file; the
feature as the unit of parallelism with owns-disjointness as the admission rule; the session
making each worktree with the rule's own command, never `isolation: worktree`, the rule line
byte-identical; the session never running a skill, each attempt one fresh subagent running
the unchanged skills with the stand-in and the unconfirmed-manual rule; never merges, the
human merging and resolving LOG.md conflicts, never a rebase by the run; CI and interactive
build sequential, the sequential loop and R1 pins untouched; R6 delegating to
commands/done.md step 7, /af:auto adding nothing; R5's always-present line and its reject
rules; the checkpoint with `blocked:` while unrun; one test per requirement with seen-red);
code-quality: shippable-once-fixed (2 major, 3 minor); security: shippable-once-fixed (4
major, 4 minor); simplicity: shippable-once-fixed (1 major, 3 minor); testing:
shippable-once-fixed (3 major, 3 minor). 44 findings, 0 blockers, no contest — the reviewers
converge on the same corrections (wait until the PR merges, overlap by glob not by tracked
file, no new attempt after a STOP, foreground nesting, the permission fact, the doc as a
pointer), applied below; every verdict is in its accepting set. Result: **converged**.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | admission re-checks before the PR merges; no queue re-read (major) | accepted — §Surface 3 step 1: OCCUPIED = every attempt of this run with an unmerged PR, `gh pr view --json state`; the re-read is the next run's (§Scope) |
| C2 | `git ls-files` misses uncreated files (major) | accepted — §Surface 3 step 1: overlap by `glob_hits` both ways or equal entry, through the one-liner; fixture F3 collides on a new file |
| C3 | waiting vs capacity unpinned; head-of-line; `backlog next` exclusion; theater leg (major) | accepted — §Surface 3 step 1: the session walks `## Queue` itself, a waiting entry does not block later ones, two report reasons pinned; leg (a) orders F1, F3, F2 with capacity free |
| C4 | background subagents with no completion signal; nested children abandoned (major) | accepted — §header: the completion notification and the nested-background rule, so every nested spawn is foreground; `silent end` a reported STOP; leg (a) asserts a real panel review per PR |
| C5 | nested agents' working directory unverified (major) | accepted — §header (undocumented), §Surface 3 step 3: every spawn names the worktree's absolute path; leg (a) asserts the main checkout clean and each PR's diff within its owns |
| C6 | no fail-closed path if nesting is unavailable (major) | accepted — §Surface 3 step 3: `nesting unavailable` STOP, pinned; leg (f) |
| C7 | background-subagent permissions unverified (major) | accepted — §header: prompts surface in the main session (documented); §Surface 3 step 5: no allow rule beyond the sequential loop's, merge never allowed; the fact recorded by unit 1 |
| C8 | per-attempt STOP contradicts the sequential loop's stop-for-a-human (major) | accepted (option a) — §Surface 3 step 4: after any STOP no new attempt starts, live ones finish; leg (d) |
| C9 | R5/R6 point at unmerged F-011 text (major) | accepted — §header: the branch stacks on F-011's head, the targets are on this branch and asserted; the skill-vs-command confusion fixed (commands/done.md step 7, the step `/af:done` runs) |
| C10 | the always-present line has no consumer (major) | accepted — §Surface 2.1: a report without it is no verdict → reject, pinned |
| C11 | R7's `must:` still says platform isolation (minor) | accepted — §Scope: reworded in the plan commit with a dated Notes line naming R7 |
| C12 | re-running after a STOP collides with the kept branch (minor) | accepted — §Surface 3 step 1: `prior attempt evidence present`, skip and surface; `<name>` pinned to the rule's grammar |
| C13 | concurrent git locks (minor) | accepted — §Surface 3 step 4: one retry then a STOP; named in the testing self-report |
| C14 | the docs table restates the router (minor) | accepted — §Surface 4: one paragraph and a pointer (with A7, simplicity-2) |
| C15 | an either-or pin (minor) | accepted — §Surface 3 pinned strings are exact phrases (with A8) |
| C16 | a duplicate Notes mandate (minor) | accepted — §Commits 2 mandates only the two new facts |
| A1 | re-check before merge; run-end hole (major) | accepted — with C1; §Surface 3 step 4 ends the run when no attempt is live and nothing can start, leftovers reported |
| A2 | "in order" undefined when a feature waits (major) | accepted — §Surface 3 step 1: a waiting candidate does not block later disjoint entries and keeps its position |
| A3 | an `af backlog next` mode that may not exist (major) | accepted — §Surface 3 step 1: the session reads `## Queue` once; `af backlog next` unchanged |
| A4 | new files slip past disjointness (major) | accepted — with C2 |
| A5 | a STOP no longer stops the run (major) | accepted — with C8 |
| A6 | R5/R6 depend on F-011 (major) | accepted — with C9 |
| A7 | the docs table repeats the command file (minor) | accepted — with C14 |
| A8 | an ambiguous pin (minor) | accepted — with C15 |
| A9 | nested background subagents unnamed as a risk (note) | accepted — §header foreground rule, leg (a) asserts panels completed |
| code-quality-1 | job changes undercounted; `DEFAULT_WIP` restated (major) | accepted — §Lens self-report: three files; the router quotes "2 today" and the test compares with `gate.DEFAULT_WIP` |
| code-quality-2 | admission has no seam; tracked-only resolution (major) | accepted (second option) — §Surface 3 step 1 one-liner over `glob_hits`, a named pure seam; no engine code |
| code-quality-3 | step numbers as a dependency (minor) | accepted — "the per-feature attempt" label sentence in the sequential loop, referenced by name; the subagent skips worktree creation (the session's step 2) |
| code-quality-4 | the worktree command re-quoted (minor) | accepted — §Surface 3 step 2 points at the rule without re-quoting the command |
| code-quality-5 | slices break silently; no seam (minor) | accepted — §Surface 5 markers asserted exactly once; the seam under cq-2 |
| security-1 | `owns` globs reach a shell (major) | accepted — §Surface 3 step 1: never shell-interpolated, parsed by the vendored module with paths as argv, entries outside the character set refused; crossing (2); leg (a) fixture F4 |
| security-2 | background permissions unverified; `gh *` risk (major) | accepted — §header documented fact, §Surface 3 step 5, self-report crossing (1) |
| security-3 | R5 misses other features' files (major) | accepted — §Surface 1: `git diff HEAD -- product/features/`, any other feature's `must:` change a reject |
| security-4 | the explanation is written by the actor checked (minor) | accepted — §Surface 1 last sentence names the verifier and the human as judges |
| security-5 | the PR body destination unwalked (minor) | accepted — self-report: same block, same readers |
| security-6 | no concurrency ceiling (minor) | accepted as "accepted with reason" — §Scope: af.json human-merged and gate-validated, `N` bounds the run |
| security-7 | two controls without a hostile test (minor) | accepted — leg (b) both PRs against their own SHAs; leg (a) the hostile `owns` entry |
| security-8 | the self-report miscounts and names the wrong accepted threat (major) | accepted — rewritten: three crossings, the planted-text threat accepted with its reason |
| simplicity-1 | the wait rule narrowed without a Notes line (major) | accepted (first option) — the spec's rule kept (§Surface 3 step 1); the refusal of the other recorded in the self-report |
| simplicity-2 | the doc table as a second home (minor) | accepted — with C14 |
| simplicity-3 | the always-present line has no reader; pair-naming is bookkeeping (minor) | accepted in part — the reader is the router's fail-closed rule (C10); the LOG-conflict sentence kept as one clause |
| simplicity-4 | step 3 restates the loop's rules (minor) | accepted in part — the attempt referenced by name; the three new rules (tool check, foreground spawns with the path, `silent end`) stay because they are new |
| testing-1 | no seen-red per node (major) | accepted — §Surface 5 "Seen red against" per node, realistic mutations |
| testing-2 | weak substring oracles; fragile slices (major) | accepted — markers exactly once, step order by index, whole-phrase pins |
| testing-3 | boundary clauses unpinned; spec/plan divergence (major) | accepted — the default and the run-end rule pinned; the wait rule aligned with the spec (C1) |
| testing-4 | the range and `added` clauses unpinned (minor) | accepted — §Surface 1 pins both; leg (e) the approve side |
| testing-5 | the R5 leg tests only reject (minor) | accepted — leg (e); outcomes recorded with the literals observed |
| testing-6 | the self-report's form (minor) | accepted — restated in the lens's form with the named error path |

outcome: converged (round 1)
