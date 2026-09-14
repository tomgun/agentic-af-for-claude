---
summary: "/af:retro (F-014): the learning loop closed with git-countable evidence — counting Sync-Waived:/Rule-Skipped: trailers into promotion/demotion candidates, the deletion-candidate heuristic and its honest limit, the R3 drift audit's fresh-context spawn shape, the phase-boundary process convention (R4), and the Rule-Skipped: trailer grammar (when to write it, its naming convention, and its contrast with Sync-Waived:)"
---

# Retro & promotion rule (`/af:retro`)

VISION names the loop this command closes: "a behavioral rule skipped 3+
times is misclassified: promote it to a structural gate. The reverse holds
too: noisy gates get fixed or deleted." `/af:retro` makes skip/waiver
occurrences COUNTABLE from git history instead of living only in someone's
memory of "didn't we see this before?" Two genuinely deterministic
operations — counting trailers, finding dormant owned files — live in
`af_lib/retro.py` (the F-010 `af_lib/backlog.py` precedent for a
generic-command backend); the two content-judgment steps (spec-vs-reality
drift, promote-vs-demote wording) stay a fresh-context session's job, the
same residual-trust split as `/af:done`'s verifier. `/af:retro` never
auto-applies anything — every output is a PROPOSAL a human acts on, the same
discipline `/af:groom`'s human-approved reordering already uses.

| You type | What happens |
|---|---|
| `/af:retro --since <ref>` | Resolves `ref` (validated as an ancestor of `HEAD`; a bad or non-ancestor ref raises rather than silently narrowing the window), prints the resolved SHA/date first, then counts, then candidates, then the drift audit, then proposes one `product/decisions/LOG.md` line |
| `/af:retro` (no `--since`) | Defaults to the previous phase's tag/commit if one exists — this repo has none yet, so the first real run must pass `--since` explicitly (e.g. F-013's shipped-flip commit, for a Phase-4-boundary retro) |

## What each step reports

1. **Counts + promotion candidates** — `count_waivers` and `count_skips`
   read every reachable commit's message (`git log --all`, not just the
   checked-out branch: a waiver or skip can live on an unmerged branch
   too). `promotion_candidates` merges both counts and returns every key at
   or above the threshold (3). The report states BOTH options for every
   candidate — promote it into a structural `af check` rule, or demote/
   delete a gate that is too noisy — and never assumes promotion is always
   the right call.
2. **Deletion candidates** — shipped-feature `owns.code`/`owns.tests`/
   `owns.docs` glob hits that are BOTH untouched since `--since` AND
   unreferenced (by basename, or `/af:<name>` form for `commands/*.md` and
   `skills/*/SKILL.md`) anywhere else in tracked content. The report always
   carries this sentence: **this is a heuristic proxy for "unused" (dormant
   + unreferenced), not a proof of non-use** — a file could be invoked
   without ever being named in another file's text (e.g. picked up by a
   directory-glob convention). Named, not hidden.
3. **Drift audit (R3)** — for every `status: shipped` feature, ONE
   fresh-context subagent per feature (the `/af:build` per-unit-implementer
   shape) with exactly two input CATEGORIES: the feature file, plus its
   `owns.code`/`owns.tests`/`owns.docs` files — nothing else. (Two
   categories, not "three inputs": a feature's owns can hold anywhere from
   one to three actual files.) It reports drift between the spec's `must:`
   text and the files' actual current content; `/af:retro` relays findings
   verbatim and never edits anything itself.
4. **The proposed trace line** — after printing the full summary,
   `/af:retro` proposes exactly one commit for human approval: a single
   `product/decisions/LOG.md` line, `- <date> [retro] /af:retro ran,
   --since <resolved SHA> (<date>): N promotion candidates, M deletion
   candidates, K drift findings`. This is the durable, git-committed proof
   that a run happened and when — closing the gap between R4's "a phase is
   not closed without it" and a prose-only convention nobody can verify
   later. `/af:retro` decides nothing else and files nothing else.

## R4: the phase-boundary process convention

Before marking a phase in `product/plans/2026-08-founding-plan.md` (or its
post-v1.0 successor) as closed, a human runs `/af:retro --since <the
previous phase-closing ref>`. **This is explicitly a documented PROCESS
CONVENTION, not a structural gate** — no `phase:` field exists on any
feature file to key a check off of, so there is nothing for a gate to
enforce against. (The repo-level `"phase"` key in `product/af.json`, F-020,
is the whole repo's lifecycle phase — discovery or formal — not a
founding-plan phase, and no check keys off it here either.) Enforcement is human discipline plus this sentence
existing in `commands/retro.md` and here — the same honest-limit class as
`/af:done`'s "shipped ≠ accepted."

## When to write `Rule-Skipped:`

`Rule-Skipped:` is a brand-new commit-trailer convention (this feature's own
addition) with no producer unless sessions are told when to write one — a
counting mechanism with no input counts zero, forever.

**Write it at the exact moment a session already writes an "Honest label:
..." sentence** into a commit message, a plan file, or `product/decisions/LOG.md`
— the moment it consciously does NOT follow a documented behavioral rule
(anything in `docs/ANTIPATTERNS.md` or CLAUDE.md's Hard rules). Append it to
the commit where the skip happened:

```
Rule-Skipped: <rule-name>: <reason>
```

One worked example:

```
Rule-Skipped: five-input-spawn-template: intentionally passed a sixth
reference file because the implementer needed the shared glob matcher's
own source to avoid re-deriving its edge cases from prose alone
```

### Naming convention: kebab-case, and why it matters

Skip/waiver keys are free-form (never validated — see "No new gate" below),
but they are CONVENTIONALLY kebab-case. This matters because
`count_skips` keys by exact string match: near-identical phrasing of the
SAME rule fragments one real recurring signal into several near-miss keys,
each silently staying under the 3-occurrence threshold. Worked pair:

- `Rule-Skipped: two-round-panel-cap: ...` written consistently three times
  → one key, count 3, appears as a promotion candidate.
- `Rule-Skipped: two round panel cap: ...` (spaces instead of hyphens) on
  even one of those three occurrences → a SECOND, different key at count 1
  or 2 — the real signal (3 skips of the same rule) never crosses the
  threshold, because it was silently split across two keys that read the
  same to a human but not to `count_skips`.

Always use the same kebab-case spelling for the same rule, every time.

## `Rule-Skipped:` vs `Sync-Waived:` — contrast

| | `Sync-Waived:` | `Rule-Skipped:` |
|---|---|---|
| Grammar | `Sync-Waived: (F\|NFR)-NNN (tests\|docs\|all): <reason>` or `Sync-Waived: refactor: <reason>` (see `docs/gates.md`) | `Rule-Skipped: <rule-name>: <reason>` |
| Validated by | `af_lib/gate.py` — a malformed line, or one naming an unknown feature id, is itself a gate FINDING | Nobody. A malformed `Rule-Skipped:` line is silently not counted by `count_skips` — the same silent-skip-of-unparseable-input class `af backlog`'s "malformed" bucket already uses elsewhere |
| Consumed by | The gate itself, at merge time — it EXCUSES a `co_change` finding | Only `/af:retro`'s `count_skips`, later, as a report input |
| Enforcement | Structural (blocks a merge if malformed or referencing an unknown feature) | None — purely self-reported and informational |

This is deliberate, not an oversight: promoting a skipped rule to a
structural check is itself product work with its own spec/plan/build/done
cycle, decided by a human reading `/af:retro`'s report — never something a
new gate infers automatically from trailer counts alone.

## What pytest proves here — and what it doesn't

- **Backend (pytest-asserted, `tests/test_retro.py`)**: `count_waivers`/
  `count_skips` return exact per-key counts from real commit history
  (including a commit on a branch never checked out again, proving `--all`
  reach); malformed `Rule-Skipped:` trailers are silently not counted;
  `promotion_candidates`'s threshold boundary is real (2 occurrences don't
  appear, 3 do); `deletion_candidates` returns the right candidate set
  against two independently-sufficient negative cases (touched-since-cutoff,
  referenced-elsewhere) and raises on an unresolvable or non-ancestor
  `--since` ref rather than silently narrowing the window. Genuinely
  deterministic; these tests assert real behavior, not theater.
- **R3/R4 (router-text tripwires only, `test_shipped_drift_audit` /
  `test_phase_boundary_run`)**: pytest cannot assert an LLM's content-truth
  judgment — that a spawned drift-audit subagent actually finds real drift,
  or that a human genuinely runs `/af:retro` at every phase boundary. These
  tests instead assert the ROUTER TEXT itself: that `commands/retro.md`
  names the per-feature fresh-context spawn and its input set (feature file
  plus owns files, never a literal "three inputs" count), that the
  "before closing a phase... run `/af:retro`" sentence is present AND
  explicitly labeled a process convention (never a structural gate), and
  that the router names the single proposed `product/decisions/LOG.md` line
  as the structural trace a run happened. Honest label: whether a real run's
  drift findings are correct, and whether phase boundaries are actually
  observed in practice, stay a human/fresh-session judgment — the same
  residual trust as `/af:done`'s verifier.
- **No ACTIVATION CHECKPOINT**: `/af:retro` is a leaf command like
  `/af:groom` (F-010), not a framework mechanic other commands or skills
  depend on being loaded correctly — its own pytest tripwires plus the
  `/af:done` verifier's read-the-actual-files pass are the proof, the same
  class as F-010's own build.

## Unwatched shipped features (F-020 R8)

`unwatched(root)` in `af_lib/retro.py` returns the sorted IDs of every
`status: shipped` feature whose `owns.tests` is empty after the gate's own
entry filtering (blank or non-string entries do not count as a test glob —
the same `_owns` reading `af check --gate` uses, so retro and gate agree on
"empty"). Only `shipped` qualifies; `in-progress` and `backlog` features are
never listed. An unparseable feature file raises rather than silently
narrowing the list. Zero candidates is an empty list.

Why it exists: co-change is silent for such a feature — with no `owns.tests`
glob a code change never demands a test change, and after a graduation
harvest (`/af:done --harvest`) a feature can legitimately land shipped with
empty `owns.tests` when the prototype had no tests for that capability. The
report names them so the silence is visible rather than assumed:
`unwatched (N): F-00X, ...` followed by the sentence "co-change is silent for
these — owns.tests is empty, so a code change never demands a test change;
fill owns.tests or accept the silence knowingly"; with zero candidates the
section reads `unwatched: none`. Like every other retro output it is a
report — filling `owns.tests` is that feature's own PR (a shipped feature's
`owns:` change needs a decisions line, see `docs/gates.md`).

Pytest (`tests/test_retro.py::test_unwatched`, `tests/test_discovery.py::
test_retro_unwatched`) asserts the backend: the status filter, the blank-entry
filtering, sorted output, the empty case, and the raise on an unparseable
file.
