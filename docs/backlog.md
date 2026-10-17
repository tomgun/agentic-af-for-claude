---
summary: "BACKLOG.md format and semantics (F-010): Queue/Ideas grammar, staleness, the af backlog contracts, area portfolio view, and the honest enforcement split"
---

# The backlog — conflict-tolerant by design

`product/BACKLOG.md` is the ordered work queue plus the single intake channel
for bugs, feedback, and ideas. Its design premise: **feature PRs never edit
it**, so the every-PR-conflicts-with-every-PR failure mode is dead. All
BACKLOG.md writes — backend or judgment-shaped — ride only groom commits
(`groom:` prefix): the `/af:groom` flow's, plus the one `groom:` commit
`/af:kickoff` proposes when it first populates the file (see the
enforcement split below).

`/af:groom` enters a worktree named `groom/<slug>` (branch `worktree-groom/<slug>`) before any write and exits with `keep` after the PR; the rule is in [workflow](workflow.md)'s "The worktree rule (F-012 R6)" section.

## Grammar

- `## Queue` entry: `N. F-NNN — title` (also `NFR-NNN`). Order is the queue
  order; numbers are cosmetic and renumbered by the sweep.
- `## Ideas` entry: `- [tag] text`, tag ∈ `bug` | `feedback` | `idea`
  (successor to ISSUES.md and FEEDBACK_LOG.md).

Parsing lives in exactly one place: `af_lib/backlog.py`. `af status` consumes
the same parser (an anti-drift tripwire in tests keeps it that way).

## Staleness semantics

| Queue entry state | Meaning | Treatment |
|---|---|---|
| live | feature exists, status `backlog` | normal |
| stale | feature exists, status ≠ `backlog` | designed-normal info — `af backlog sweep` removes it; never an error |
| dead | no such feature ID | error — blocks `sweep` and `next`; a typo must be fixed, never silently skipped. `queue` is the one exception: it replaces the whole section, so a dead entry there is overwritten, not a blocker |
| malformed | unparseable non-blank line in `## Queue` | error for Queue writes — blocks `sweep` and `queue`, nothing unparseable is ever rewritten around (`idea` splices only `## Ideas`); `next` reads past it (an unparseable line never enters the queue it scans) |

## The `af backlog` contracts

- `sweep` — rewrites ONLY `## Queue`: stale entries dropped, survivors
  renumbered 1..n, in-section blank lines preserved verbatim, byte-identical
  elsewhere (newline style and trailing-newline preserved). Nothing stale →
  no-op, exit 0. Any dead or malformed line → exit 1 naming it, file
  untouched. One of the two sanctioned automated Queue writers.
- `queue F-A F-B …` — rewrites ONLY `## Queue` to exactly `N. F-A — <title>`
  in the given order (F-021): titles read from the feature files, the
  section's edge blank lines and every byte outside it preserved (newline
  style too); a rerun with the same list prints `## Queue unchanged` and
  writes nothing. Only backlog LEAVES are queued — an entry is buildable
  work `next` may hand to `/af:build`. Refusals, exit 1 with the file
  untouched, the first offender named: a parent (`not a leaf: F-002 has
  children — queue the children; file untouched`), a non-backlog id
  (`not backlog: F-003 (shipped) — only backlog features are queued; file
  untouched`), an id with no feature (`unknown feature id: F-099 — no such
  feature; file untouched`, refused one at a time), a repeated id
  (`duplicate id(s): F-002; file untouched`), a malformed line in the
  current section (as for `sweep`), and a title the Queue grammar cannot
  carry, caught by a parse-back guard before the write (`unrenderable entry
  … — fix the title; file untouched`). Dead entries in the current section
  are NOT a blocker — the section is being replaced, so they go, while
  `sweep` on the same file still refuses them (the two writers differ
  here). An all-blank section (init's skeleton) takes the entries directly
  after the heading with one blank line kept before `## Ideas` — the shape
  `idea` gives an empty Ideas section. The writer behind `/af:kickoff`'s
  formal exit ([kickoff](kickoff.md)); available to `/af:groom` for
  reorders, deferred until a groom session needs it (LOG 2026-09-21).
- `idea --tag <bug|feedback|idea> "text"` (or `-` for stdin) — appends one
  tagged entry at the end of `## Ideas`, byte-identical elsewhere. Unknown
  tag → exit 1 listing the vocabulary; missing `## Ideas` section → exit 1
  (intake never restructures the file); empty text refused.
- `next [--area X]` — prints the top live entry's feature ID (exit 0),
  skipping stale entries. Any dead entry at or above the answer → exit 1
  naming it. Empty queue / no live entry / none in the area → exit 1 with a
  message naming which case. This is the deterministic half `/af:build`
  (F-012) consumes.

## Ideas lifecycle

Intake is backend-only (`af backlog idea`). Promotion routes through
`/af:spec`. Removing a promoted or resolved Ideas line is a sanctioned
judgment-shaped direct edit in groom commits — the never-hand-write rule is
scoped to intake additions.

## Area portfolio view (monorepos)

The optional `area:` frontmatter field groups features. When any feature
carries one, `af status --verbose` renders an area-grouped portfolio view
(flat and byte-identical otherwise), and `af backlog next --area X` filters
the queue. Areas are free-form labels, not machinery.

## The honest enforcement split

BACKLOG.md is deliberately NOT gated by `af check`: gating it would make
every feature PR conflict-prone again, defeating the file's reason to exist.
Instead:

- **Fail-soft surfacing**: `af status` prints one health line
  (`backlog: N dead (…), M malformed — groom needed`) whenever dead or
  malformed entries exist; stale never triggers it.
- **Blocking where it's safe**: the `af backlog` commands themselves exit
  nonzero on dead/malformed content and never write around it.
- **Kickoff's one `groom:` commit**: `/af:kickoff` (F-021) writes BACKLOG.md
  only through `af backlog idea` and `af backlog queue`, and proposes those
  writes as their own `groom:`-prefixed commit — so the "only groom commits"
  rule stays literally true at the moment the file is first populated.
  `/af:groom` remains the flow for every later change.
- **PR discipline is prose**: the never-edit-in-feature-PRs rule lives in the
  command routers (tripwire-tested strings) and is owned by the verifier and
  human merge review. If the record shows sessions editing BACKLOG.md in
  feature PRs, the promotion rule escalates this to a structural gate.
