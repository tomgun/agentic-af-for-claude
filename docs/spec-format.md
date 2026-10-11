---
summary: "Definition of the feature spec format — one feature, one Markdown file with YAML frontmatter"
---

# Feature spec format

One feature = one file in `product/features/` (optionally under an `<area>/` subfolder in
monorepos — organizational only; IDs are unique repo-wide). The YAML frontmatter is the
machine-checkable half (parsed by `af`); the Markdown body is the product-management half.
There is no separate feature index — the frontmatter of `product/features/**/*.md` IS the index.

## Frontmatter schema

| Field | Required | Values / notes |
|---|---|---|
| `id` | yes | `F-NNN` feature or `NFR-NNN` cross-cutting constraint; unique repo-wide (gate-checked) |
| `title` | yes | short noun phrase |
| `status` | yes | `backlog` \| `in-progress` \| `shipped` \| `retired` — the only field that changes over a feature's life |
| `parent` | no | `F-NNN` of the epic this belongs to (epics are just parent features) |
| `blocked` | no | a question for the human; surfaced first by `af status`; `/af:auto` skips blocked features |
| `area` | no | free-form monorepo label (`mobile`, `backend`, `infra`, `common`, …) |
| `personas` | no | PM metadata; plan review asks a persona-fit question |
| `platforms` | no | PM metadata; names `docs/domain/<platform>.md` docs loaded at plan review and acceptance; scopes test expectations |
| `lenses` | no | list of lens entries; the project default set ([Lens docs](#lens-docs)) applies to every feature whose `owns.code` is non-empty, a bare slug adds a lens, an entry `<slug>: off — <reason>` drops a default; each effective slug names `docs/lenses/<slug>.md`, loaded at plan draft, plan review (one `specialist` reviewer per lens), build (Code-time lines in the implementer spawn + per-unit diff review), `/af:done` (diff panel + verifier bullet); `af check` fails closed when an `in-progress`/`shipped` feature's effective set contains a slug with no doc by exact basename — `backlog` exempt because `/af:plan` generates a missing doc JIT. See [Lens docs](#lens-docs) |
| `owns.code` / `owns.tests` / `owns.docs` | yes (may be empty while `backlog`) | path globs from repo root; a trailing `/` means `dir/**`; overlaps between features allowed (surfaced as info) |
| `requirements[]` | yes, ≥1 | see below |

Each requirement: `id` (`R1`, `R2`, …), `must` (one testable sentence), and either
`test` (one command run from repo root as an argument vector — no shell, so no pipes,
chaining or redirects; exit 0 = requirement holds) or `manual: true`
(human-verified at `/af:done`, recorded in the Acceptance review).

## Frontmatter YAML subset (the contract `af_lib/spec.py` parses)

Zero-dependency by design: `af` implements a strict YAML subset, not full YAML.
Supported: `key: value` mappings; nested mappings by indentation (spaces only);
inline lists `[a, b]`; block lists (`- item`); lists of mappings (`requirements:`);
plain scalars (`null`/`~`/empty → null, `true`/`false` → bool; **no int/float
coercion — everything else is a string**); single/double-quoted strings; `#`
comments (full-line, or after whitespace outside a quoted value).

Rejected with a `line N:` error (never silently misread): anchors/aliases (`&`/`*`),
multiline scalars (`|`/`>`), flow mappings (`{}`), tabs in indentation, duplicate
keys, mis-indented block lists under a key (`owns: - x`), bare `-` values,
empty or nested items in inline lists, unterminated quotes/lists.

Deliberate deviations from full YAML: quotes are special only at a value/item start
(an apostrophe in prose is text, so `blocked: what's next? # ask` parses as intended);
unquoted `: ` inside a plain value is accepted (`blocked: use X: or Y?`) even though
strict YAML errors — quote the value if other YAML tooling must read the file.

## Body sections

- `## Why` — intent, context, links. Starting rough is OK: 2–3 bullets are a valid spec;
  mark implementation-time discoveries with `[Discovered]` and evolve the requirements.
- `## Notes / decisions` — dated entries; **required in the same diff whenever the
  `requirements` of a `shipped` feature change** (shipped protection).
- `## Acceptance review` — written by the verifier subagent at `/af:done`: `verdict: match|mismatch`,
  `reviewed-sha: <implementation head>`, per-requirement notes. The gate refuses a shipped
  flip without `verdict: match` at the implementation head; the commit(s) writing the
  review/flip themselves may sit on top of the reviewed sha (exact gate rule lands with
  F-003 — a head that only appends review/flip content to the reviewed sha is valid).

## Lens docs

A lens is one reviewer perspective — its plan-time questions and code-time lines — owned by
the project as `docs/lenses/<slug>.md`, the second gated exception to the panel's five-input
budget after `docs/domain/` platform docs. A feature's effective lens set is the project
default set for any code-owning feature plus the `lenses:` field's bare-slug additions minus
its `<slug>: off — <reason>` drops; each effective slug resolves to `docs/lenses/<slug>.md` by
exact basename equality. Lens docs are resolved and JIT-generated at `/af:plan` under the
platform-doc rules (the planning skill's Load rule, UNCOMMITTED handling and JIT fallback)
but are EXEMPT from the 90-day staleness clause: a project's simplicity or testing questions
do not move on a vendor's schedule, and a hand-tuned lens doc is never re-minted by a plan
run — regeneration is a human's explicit request. Every `docs/lenses/*.md` follows this template
(`tests/test_lenses.py` asserts the shape directory-wide, so a JIT-generated doc fails pytest
the moment it lands off-shape; question quality is human PR-review territory):

```
---
lens: <slug>                       # equals the basename minus .md
intent: <one line — the catalog row's intent, verbatim>
generated: YYYY-MM-DD
model: <exact model id that generated it>
sources: [<key sources consulted; "model knowledge only — <model id>" when no external research ran>]
---
# <Lens name> — lens

## Plan-time
- <question 1>            # 3–7 `- ` lines: thresholded, answerable against a plan
- …
Depth: <existing docs>    # REQUIRED for simplicity and code-quality; optional elsewhere; precedes Self-report
Self-report: <one line the planner answers in the plan's ### Lens self-report — the section's last line>

## Code-time               # OPTIONAL section; MUST be absent for simplicity, architecture,
- <one-liner> (docs/lenses/<slug>.md)     #   product-value, security (the anti-mirror rule)
- …                                       # 3–5 `- ` lines, each ending (docs/lenses/<slug>.md)

## Project specifics      # OPTIONAL section, last; the product facts the lens needs that
- <fact>: <value>         #   have no repo home; `- <fact>: <value>` lines only, `<value>` is
- <fact>: <fill at the first /af:plan>   # the literal placeholder until the project fills it
```

Shape rules: the five frontmatter keys, `sources:` a non-empty inline list; only the three
`## ` headings above, in that order (`## Plan-time` required, `## Code-time` and
`## Project specifics` optional); plan-time questions name a threshold or an observable,
never "is it good?"; exactly one `Self-report:` line, the last non-blank line of
`## Plan-time`, asking for a count or a named thing; Code-time lines are imperative and end
with the depth pointer, the `docs/CODE_QUALITY.md` line format; every `## Project specifics`
line is `- <fact>: <value>` and nothing else sits under that heading — form only, no count
bound: a filled value and the placeholder `<fill at the first /af:plan>` are both on shape,
and a project's first `/af:plan` naming the lens fills the values with the human; ≤ 6144
bytes per doc. A lens backed by existing material carries ONLY what does not exist yet — its
`Depth:` line names the docs, and it has no `## Code-time` that RESTATES lines already riding
every implementer spawn; procedure lines that apply them by heading name (`code-quality`)
are not a copy.

The catalog below is a menu, not a load-out: this repo seeds its starters under
`docs/lenses/` (`tests/test_lenses.py` names which exist). Naming an unseeded
catalog slug is legal — `/af:plan` generates the doc JIT, human-reviewed in that plan's PR —
and so is a project-specific slug outside the catalog, generated the same way. The `default`
column marks the project default set.

| slug | intent | code-time | default |
|---|---|---|---|
| `simplicity` | simplicity as a dedicated perspective: deletion, complexity pulled downward, one source of truth, illegal states, moving-part count; depth in the existing docs | none | yes |
| `code-quality` | the ten docs/CODE_QUALITY.md principles as a dedicated diff reviewer, by pointer; plan-time: module boundaries and seams | yes | yes |
| `ux-usability` | user-facing flow, discoverability, error messages, accessibility, DX for tools | yes | — |
| `resilience` | error handling, failure modes, degradation, retries, idempotency, recovery | yes | yes |
| `testing` | test quality end to end: which essentials (happy path, every error path, boundaries, concurrency) the plan's `## Tests` covers and which `must:` has only a smoke test; tests seen red before green; oracle quality, determinism, flake risk, seams; in diff mode "what change to this code would these tests miss?" — recommended for every feature that owns tests | yes | yes |
| `architecture` | a dedicated reviewer for structurally heavy features, beyond the panel's always-on eight-lens input; depth in ARCHITECTURE_PRINCIPLES | none | — |
| `product-value` | why a user/player chooses this over alternatives; must-have vs. nice; what makes them leave | none | — |
| `security` | plan-time threat questions: trust boundaries, authn/z, data exposure, abuse cases | none | yes |
| `performance` | budgets, hot paths, measure before/after, resource ceilings | yes | yes |
| `type-safety` | typed boundaries, invariants in types, no `Any` leaks, exhaustive matching | yes | yes |
| `data` | models, migrations, integrity, lineage, pipelines, backfills | yes | — |
| `observability` | logs, metrics, traces, runbooks, deploy and rollback | yes | — |
| `api-compat` | contracts, versioning, backward compatibility, deprecation paths | yes | — |
| `privacy` | PII inventory, retention, consent, regulatory constraints | yes | — |

The `none` code-time cells are the anti-mirror rule: those four perspectives' code-time
lines already ride every implementer spawn (`docs/CODE_QUALITY.md`,
`docs/SECURITY_PRINCIPLES.md`, `docs/ARCHITECTURE_PRINCIPLES.md`) or are plan-time only, so
a `## Code-time` section in their doc would be a second copy — the shape test asserts it
absent.

## Status semantics

- Main is the only source of truth; a status committed on a branch means
  "…when this PR merges". A PR may flip `status:` only for features whose owned files it touches.
- `backlog` — may reference not-yet-written tests (planning precedes code).
- `in-progress` — counted against `wip_limit` (default 2, evaluated against main);
  tests must pass at `/af:done` and on **every CI run** (main is always green — an
  in-progress feature on main has passing tests; red TDD states live on branches, where
  only `--fast` checks apply). `backlog → shipped` in one PR is allowed.
- `shipped` — requirement tests pass on **every** CI run (regression wall); requirements
  changes need a decisions entry; code+tests+docs match the spec (verifier-attested, human-accepted).
- `retired` — file stays as history; `owns` are released from all gates; its requirement
  tests may be deleted in the retiring PR; retiring requires a decisions entry.
