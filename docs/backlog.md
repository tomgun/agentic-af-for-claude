---
summary: "BACKLOG.md format and semantics (F-010): Queue/Ideas grammar, staleness, the af backlog contracts, area portfolio view, and the honest enforcement split"
---

# The backlog — conflict-tolerant by design

`product/BACKLOG.md` is the ordered work queue plus the single intake channel
for bugs, feedback, and ideas. Its design premise: **feature PRs never edit
it**, so the every-PR-conflicts-with-every-PR failure mode is dead. All
BACKLOG.md writes — backend or judgment-shaped — ride only groom commits
(`groom:` prefix) made by the `/af:groom` flow.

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
| dead | no such feature ID | error — blocks backend writes and `next`; a typo must be fixed, never silently skipped |
| malformed | unparseable non-blank line in `## Queue` | error for writes — blocks `sweep` and `idea`, nothing unparseable is ever rewritten around; `next` reads past it (an unparseable line never enters the queue it scans) |

## The `af backlog` contracts

- `sweep` — rewrites ONLY `## Queue`: stale entries dropped, survivors
  renumbered 1..n, in-section blank lines preserved verbatim, byte-identical
  elsewhere (newline style and trailing-newline preserved). Nothing stale →
  no-op, exit 0. Any dead or malformed line → exit 1 naming it, file
  untouched. The only sanctioned AUTOMATED Queue writer.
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
- **PR discipline is prose**: the never-edit-in-feature-PRs rule lives in the
  command routers (tripwire-tested strings) and is owned by the verifier and
  human merge review. If the record shows sessions editing BACKLOG.md in
  feature PRs, the promotion rule escalates this to a structural gate.
