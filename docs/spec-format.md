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
