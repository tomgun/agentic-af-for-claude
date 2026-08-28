---
description: Groom the backlog — sweep stale queue entries via af backlog, intake tagged ideas, reorder by judgment; the ONLY flow whose commits may change BACKLOG.md
---

Groom is THE one flow allowed to change BACKLOG.md, in its own commits.
`--area <X>` scopes the view via the backend filter (`af backlog next --area`,
area-grouped `af status`).

1. `./bin/af backlog sweep` — deterministic stale-entry sweep; relay its
   output verbatim. A dead or malformed line blocks (exit 1): fix the named
   line by hand in this groom session, never delete it blind.
2. Intake: new bugs/feedback/ideas land via
   `./bin/af backlog idea --tag <bug|feedback|idea> "text"` — free-form
   Ideas ADDITIONS are never hand-written.
3. Ordering + epic breakdown: direct `## Queue` edits, judgment-shaped —
   propose the new order and get human approval before committing. Epics use
   the `parent:` field on features (exists since F-001).
4. Promoting an idea to a feature → route to /af:spec (never mint feature
   files here). Removing a promoted or resolved Ideas line is a sanctioned
   direct edit in groom commits — the never-hand-write rule is scoped to
   intake additions.

Hard lines:
- BACKLOG.md changes ride ONLY groom commits (`groom:` prefix) — NEVER
  inside a feature PR.
- After any write run `./bin/af check --fast --changed`; relay findings
  VERBATIM.
