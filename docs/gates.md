---
summary: "af check --gate — the diff gate on git ranges: checks, waiver grammar, freshness rule, retire semantics, honest limits"
---

# The done gate (`af check --gate BASE...HEAD`)

The gate (F-003, `af_lib/gate.py`) checks a **committed** git range — the PR range
`origin/main...HEAD` in CI, and the full pushed range (`event.before...HEAD`, falling
back to `HEAD^` for first pushes) on every push to main. It never reads the
working tree (the discovery-only `staged` literal reads the index — see
[Discovery phase](#discovery-phase-the-trace-check)). One severity: every finding blocks. Fail-closed: a malformed range,
an unexpected git failure, or an unparseable feature file on **either** side of the
range is a finding or an exit 1, never a skip — base absence is derived only from
diff status letter `A`. Pure renames (`git diff -M100%`) are exempt from co-change
and reverse ownership; a rename with edits is a delete+add and gets gated.

## Checks

| Check | Trigger | Rule | Exemptions / waivers |
|---|---|---|---|
| `feature_files` | a `product/features/**/*.md` is deleted, fails to parse at base or head, or **changes its `id` in place** | finding — retire instead, files are history; unparseable base/head cannot be gated, fix forward; ids are permanent (an in-place id change would strip every shipped protection) | pure renames of feature files (same `id`) |
| `co_change` | diff ∩ `owns.code` of a feature **active (in-progress/shipped) on either side**, owns taken as base∪head union | diff must also intersect that feature's `owns.tests` AND `owns.docs`; empty owns lists demand nothing | `Sync-Waived:` trailer (grammar below); the feature retiring in this diff; pure renames |
| `reverse_ownership` | file added/modified outside the exempt set `product/**`, `.claude/**`, `.gitignore` | must be owned by an **in-progress or shipped** feature (backlog ownership does not satisfy) or by a feature retiring in this diff; unowned code blocks always, unowned `tests/**`, `docs/**`, `*.md` block in `--strict` | files existing at the `product/baseline.json` commit are grandfathered — the baseline commit must be an **ancestor of the gated base** (never minted inside the range), and touching baseline.json needs a decisions-line addition; **adopter mode** (a valid baseline in effect) additionally exempts the af-init-installed framework footprint `bin/af`, `af_lib/`, `.githooks/`, `.github/workflows/ci.yml`, `CLAUDE.md` and the docs the agents read — `docs/ANTIPATTERNS.md`, `docs/lenses/` (the directory, so a lens doc added there is exempt too), `docs/CODE_QUALITY.md`, `docs/SECURITY_PRINCIPLES.md`, `docs/ARCHITECTURE_PRINCIPLES.md`, `docs/spec-format.md` (the list is `af_lib.init.DOC_FOOTPRINT`; the trade-off is stated in [adoption](adoption.md), "Docs the agents read") — installed infrastructure, like `product/**` (this is what lets the adoption commit pass the very gate it installs). **Adopter mode is not self-grantable**: the exemption applies only when the baseline existed at the gated base OR the range is a genuine adoption (zero feature files at base); introducing baseline.json into an af-managed repo is itself a finding — no single PR can downgrade a strict repo (F-005 amendment 3a + diff-critic D1) |
| `budget_raise` | the range changes the value of a `MAX_*` constant line in `af_lib/checks.py` (changed, added or removed; the value stops at a trailing comment, and the range's base is the merge-base, so main's later moves never leak in), or touches `.github/workflows/ci.yml` (edited, deleted, or renamed — a pure rename counts) | `product/decisions/LOG.md` must grow by non-whitespace in the same range — a feature's Notes alone never satisfies it: budgets and the wall are repo-level decisions; one finding per changed constant (`<NAME> changed (<old> -> <new>)`, `absent` for a missing side) and one for the wall (F-002 R8) | adopter mode (the same not-self-grantable boolean as `reverse_ownership`) stands the `MAX_*` leg down — the vendored values enforce nothing there — while the ci.yml leg still runs: the wall is every repo's wall. A `MAX_*` rebinding in a shape the leg's line regex does not read (indented, annotated, augmented) passes — named and accepted; the merging human reads the diff |
| `shipped_requirements` | parsed `requirements:` **or `owns:`** of a feature **shipped at base** differ base→head | the same diff must add non-whitespace content to that file's `## Notes / decisions` section (parsed-section comparison, not hunks) | — |
| `status_flip` | `status:` differs base→head (same file, same id) | the diff must touch ≥1 owned file — the feature's own file subtracted and **exempt-zone paths ineligible** (`product/**` listed in owns is not a flip ticket) | flips to `retired` (check `shipped_flip`); new files have no flip — but new-at-shipped routes to `shipped_flip`; **a flip to `shipped` that passes R5's full freshness evidence** (verdict: match, ancestor reviewed-sha, requirements and owns parsed-identical, zero owned-file drift) **needs no owned-file touch** — R5 already ties that flip to reviewed, landed content (merge-first-done-after flow); **any** freshness finding restores the owned-file-touch demand fail-closed. `shipped_flip` still runs independently and unconditionally on every flip to shipped regardless of this check's outcome. The exemption rests on the constitution interpretation pinned in `product/decisions/LOG.md` (2026-09-06): a single-feature close-out PR carrying the verifier's acceptance review IS the feature's own PR — the forbidden shape is the state-flush |
| `wip_limit` | every gated range | in-progress count **on the head tree** ≤ `wip_limit` (default 2; `product/af.json`, allowed keys — all optional, at least one — `"wip_limit"` (int ≥ 1), `"mode"` (`tech-lead`\|`visionary`\|`autonomous`, the F-007 involvement preset F-013 consumes) and `"phase"` (`discovery` only — an absent key IS the formal phase, so `"formal"` spelled out is a finding; the F-020 lifecycle phase `af check` and `af status` route on, validated with the same predicate `af_lib.init.phase_valid`) and `"models"` (the per-role model map, validated by `af_lib.spec.validate_model_map` — see the `models` row of [checks](checks.md); a bad map's finding appends the validator's message); each validated here so a typo is caught the day it's written — anything else is a finding, and the default limit stays enforced under it); any diff touching af.json needs a decisions-line addition (LOG.md or a feature's Notes) in the same diff. The phase also routes `run_gate` itself — see [Discovery phase](#discovery-phase-the-trace-check) | — |
| `shipped_flip` | a feature is `shipped` at head and wasn't at base (including a new file entering at shipped), or flips to `retired` | shipped: `verdict: match` + two-part freshness (below); retired: a decisions entry in the same diff; owns released; requirement-test deletion allowed | — |

## Waiver grammar (pinned)

```
Sync-Waived: (F|NFR)-NNN (tests|docs|all): <non-empty reason>
Sync-Waived: refactor: <non-empty reason>          # repo-wide
```

Commit-message trailers in the gated range, nothing else. A line starting
`Sync-Waived:` that does not match the grammar, or that names an unknown feature id,
is itself a finding — malformed waivers are loud, never silently inert. Waivers are
cheap to grant and impossible to grant silently; counting them is deferred to F-014.
Squash-merges lose trailers — merge commits are the practice. Any message body line
matching the grammar counts (not just the trailer block), and a waiver on a commit
later reverted within the same range still waives — both visible in `git log`.

"Decisions-line addition" (af.json, baseline.json, retiring) means **non-whitespace
growth** of `product/decisions/LOG.md` or of a feature's `## Notes / decisions`
section — whitespace-only or line-shuffling touches don't qualify. The budget-raise
leg (`budget_raise`) counts LOG.md growth only.

## The freshness rule (shipped flips)

A flip to shipped requires an `## Acceptance review` with `verdict: match` whose
`reviewed-sha` resolves, is an ancestor of the gated head, and satisfies both:

1. the feature's parsed `requirements:` AND `owns:` are **identical** at
   reviewed-sha and head — the spec cannot drift after review;
2. `git diff reviewed-sha..head` restricted to the owns globs **as parsed at
   reviewed-sha** is empty, the feature file itself excluded (only its status line
   and review section may change, guaranteed by 1).

So the review/flip commits sit on top of the reviewed sha and change nothing owned.

### Harvested features (the graduation PR, F-020)

A repo leaving the discovery phase lands every harvested feature as `shipped` in one
graduation PR over a base with **zero feature files** — a genuine adoption range, so
the adopter footprint exemption applies and `product/baseline.json` (= the graduation
base, minted with its decisions line in the same PR) grandfathers the prototype.
Each feature takes two commits: one adds its file at `backlog` (X), the next flips it
to `shipped` carrying the verifier's review (Y). The range shows the file as **new at
shipped**, so `status_flip` has nothing to compare and `shipped_flip` runs the
freshness rule above with `reviewed-sha` = X, that feature's own head before its
review+flip commit: the file exists there, requirements and owns are identical, and
`git diff X..Y` touches nothing owned. Citing the graduation base instead is refused
— `feature file absent at reviewed-sha` — because no harvested file exists at the
base; omitting the review is the plain `shipped_flip` finding. The license for a
`backlog → shipped` flip that never passed `in-progress` is therefore the gate's
evidence, not prose in a command file (`tests/test_gate.py::test_graduation_harvest_round_trip`).

## Discovery phase: the trace check

`run_gate` routes on the phase `af_lib.init.read_phase` reads from the working tree's
`product/af.json`: in the discovery phase (F-020 R12) `--gate` runs one leg, `trace`,
and none of the legs in the table above; an absent key or an INVALID file routes to
the formal legs. The rule itself — what is source, what is a trace, renames and
deletions, the finding text — is the `trace` row of [checks](checks.md); this section
is only the plumbing. The range is `BASE...HEAD` exactly as above (a pushed or PR
range), or the literal `staged`: the index against HEAD (`git diff --cached -M100%
HEAD`), the shape a pre-commit hook needs; an unborn HEAD passes, since the first
commit is always legal. The range is the unit: a multi-commit range needs one trace
anywhere in it, so an untraced commit between two traced ones passes the range check
— the pre-commit hook is what guards the single commit. One implementation for every caller — `./bin/af check --fast
--gate staged` for the index, `--gate BASE...HEAD` for a range — with the classifier
pure in `af_lib.checks.untraced` and the git plumbing in `af_lib.gate._trace`, which
fails closed like every leg; `staged` outside discovery is refused as a malformed range.

## Retire semantics

Deleting a feature file is blocked — flip `status: retired` instead (the file is
history). A retiring diff requires a decisions entry (the feature's Notes or
LOG.md), is exempt from co-change, releases the feature's owns from all gates, and
may delete the feature's requirement tests.

## Honest limits (named, not discovered)

`pull_request` CI runs the PR's **own** ci.yml, so a PR can neuter the gate — the
push-to-main re-gate (the full pushed range, `event.before...HEAD`) turns main red
right after; with branch protection deferred, red-on-main is the loudest available
alarm. A **pure rename** can move a file out of its owner's globs silently — refs and
reverse-ownership catch it on its next modification; a rename that also edits the
file is a delete+add, so renaming a feature file must ride its own no-edit diff
(a rename cannot carry a status flip). **Freshness is blind** to post-review edits of
shared files outside the feature's owns. Two racing PRs can each pass `wip_limit`
and exceed it at merge — the main re-gate catches it right after (the window is the
time between the merges). On **flip-only shipped flips** the pre-existing forgery
residual (a hand-written `verdict: match` passes R5 when the git facts align) is now
the only barrier — unchanged in cost for a forger, but the merging human sees no
content alongside the flip, so merge review carries it alone. Flip-only PRs being a
legitimate shape also makes the known R5 blind spot — post-review edits **outside**
the feature's owns are invisible to freshness — reachable via minimal-context diffs. Owns globs use the shared matcher: `*`/`?` never cross
`/`, `**` does, trailing `/` is the subtree.
