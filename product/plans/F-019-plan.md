# Plan: F-019 — Security principles and scheduled scan

See `product/features/F-019-security-principles-and-scheduled-scan.md` for the
founding context: security is the one a–f expectation with no home in
F-016/F-017/F-018. The feature file's `## Notes / decisions` carries the
complete per-concept rules (2026-08-31 [Discovered]) as the content source —
this plan cites and structures it, never re-derives it. The second Notes entry
promotes the 2026-08-31 LOG playbook-review note (scheduled security-review
scan, one new workflow file, auto.yml's cron pattern) into R4.

## Goal

Ship `docs/SECURITY_PRINCIPLES.md` (five concepts, each heading paired with
the concrete rules from F-019's Notes) and wire it at the same two altitudes
F-017 proved: write-time (five security standing-instruction lens lines
INSIDE the implementing skill's pinned spawn template) and review-time
(`agents/verifier.md` names the doc as a per-requirement review input) — plus
a THIRD altitude its siblings don't have: calendar-time, a scheduled GitHub
Actions workflow (`.github/workflows/security-scan.yml`) that periodically
runs the security-review skill over the repo and lands a findings report a
human reviews. F-019 owns the doc, the workflow, and their test. The wiring
edits are coordinated cross-feature edits to F-011's surface
(`agents/verifier.md`) and F-012's surface (`skills/implementing/SKILL.md`),
each with the dated-Notes-entry-plus-honest-co-change mechanic F-017 applied —
and, deliberately, NO reword of any shipped requirement: F-012's R1 ("ONLY …
five … nothing else") stays true by the same recorded reading F-017 pinned
(lenses are instructions riding the template, never a sixth input). The scan
finds, humans judge, nothing auto-merges.

## Scope

Covers F-019's R1–R5.

**Not in scope, and where it lives instead:**
- Platform-specific security concerns (keychain rules for mobile, web
  injection surface, and the like) — F-018's domain docs, cross-referencing
  this doc, never restating it (one source of truth per fact; pinned in
  F-019's Why).
- Code-quality and architecture lenses — F-017 (shipped) and F-016 (shipped).
- Any change to the implementer's five context INPUTS or to F-012's R1
  must-text — F-017's Sketch A was rejected on recorded reasoning
  (F-017-plan Design-it-twice + its rC2 interpretation, carried in F-012's
  Notes); the security lenses ride the same chosen mechanism (Sketch B),
  so a "make it a sixth input" review fix meets that recorded reasoning.
- Any change to the verifier's one-writer contract, spawn prompt, or example
  block — the verifier reads the doc itself under its existing license; one
  new bullet only.
- Auto-remediation, auto-created issues or PRs from the scan, or any merge
  path — the scan is report-only (R5: humans judge). auto.yml's recorded
  no-tracking-issue stance carries over.
- Prompt-surface scanning (`skills/`, `commands/`, `agents/`, `tests/`) —
  deliberately excluded from the scan's fixed surface list: the scanned set
  is the executable/CI surface the ≤3000-LOC budget bounds; expanding it is
  a future /af:groom decision, with this recorded reasoning to meet (rA6).
- A new always-on session surface — the doc loads on demand (lens lines and
  the verifier bullet point to it; the scan prompt names it), NOT as a
  sixth panel input; no session-surface activation checkpoint applies (R5's
  checkpoint is the scan's real fire instead).
- Scan-result metrics in /af:retro — the LOG's other deferred playbook item,
  still deferred, /af:groom territory.

## Design

### Design it twice (scan scope & cadence — the load-bearing choice)

**Sketch A — daily diff-window scan.** Cron daily (auto.yml's "0 6 * * *"
verbatim); each run reviews only the commits merged since the previous run
(fetch-depth 0, date-window math in shell). Interface: the workflow must know
window bookkeeping (what if a run is skipped or fails — silent gaps), most
runs are no-ops on quiet days (token spend for nothing), and latent issues in
already-merged code are NEVER seen — but a scheduled scan's whole point over
the per-PR verifier bullet is catching what already slipped through.

**Sketch B — weekly full scan (chosen).** Cron `"0 5 * * 1"` (Mondays 05:00
UTC, an hour clear of auto.yml's daily 06:00) plus `workflow_dispatch`; each
run reviews the SAME fixed surface list every time: `bin/`, `af_lib/`,
`.githooks/`, `hooks/`, `.github/workflows/`, `.claude-plugin/` — the repo's
executable and CI surface. Interface: no window state at all (each run is
independent and idempotent), latent issues are in scope by construction, and
the full scan stays bounded FOREVER by the CI-enforced ≤3000 custom-LOC
budget — the anti-accretion budget is what makes full-scan-every-time
sustainable. Cost: re-reviewing unchanged code weekly; accepted, that
re-review IS drift detection (VISION problem 3), and the budget caps it.

B wins on narrower interface (zero bookkeeping), honest coverage (latent +
new), and predictable cost. Cadence note, stated so the panel meets it: the
feature's Notes say "riding auto.yml's existing daily-cron pattern" — this
plan reads "pattern" as the mechanism borrowed (schedule + workflow_dispatch
+ pinned claude-code-action + OAuth secret), not the cadence; weekly is
pinned here because a full scan daily multiplies token spend ~7× (VISION
foundation 3) for a repo whose weekly merge count is small. R4's must-text
("runs on a cron schedule") is satisfied by any cron.

### Report landing (judged choice, alternatives named)

The findings report lands in the workflow run's step summary, in two moves
(rC1 — the agent cannot resolve `$GITHUB_STEP_SUMMARY` itself: it is an env
var, the Write tool needs a concrete path, and Bash is git-scoped): the
prompt instructs the scan to WRITE its full report to the fixed workspace
path `scan-report.md` at the repo root (`contents: read` keeps it out of the
repo), and a plain shell step after the action publishes it —
`cat scan-report.md >> "$GITHUB_STEP_SUMMARY"` — and EXITS NONZERO when the
file is missing or empty (rC3: a run that produced no report fails visibly;
GitHub emails scheduled-workflow failures, a free notification channel — no
fail-open silence, ANTIPATTERNS 7). The step runs `if: always()` so a
partial report from a capped run still surfaces before the red. Honest
labels: the "human reads the weekly summary" expectation is BEST-EFFORT and
budgeted as such (the structural signal is the nonzero exit, the durable
record is R5's Notes entry); step summaries expire with run retention (~90
days) — accepted. Alternatives rejected: a GitHub issue per run (grows
`issues: write` permission and re-opens the tracking-issue design auto.yml
explicitly declined) and a committed report file in-repo (a machine-written
artifact churning git history weekly; scan reports are review artifacts like
PR comments, not agent-instructing knowledge — the human JUDGMENT lands in
git as R5's dated Notes entry, the report itself lives with the run).

### `docs/SECURITY_PRINCIPLES.md` (new; F-019 owns)

Frontmatter in house style (`title`, `purpose`, `status: normative`,
`audience: [implementer subagents, fix subagents, verifiers, scheduled
security scans, humans]`). Content written FRESH per the Notes (role
backported from the old repo's universal security knowledge file, content
regenerated — never copied). Preamble carries: the closed-list-at-five
statement (a sixth concept = deliberate F-019 spec evolution, never a review
side effect); a 6144-byte cap asserted in R1's test (five concepts vs
F-016's eight at 8192 and F-017's ten at 10240 — same ~1KB/concept
proportion with preamble headroom); and the loading rationale (on-demand via
the template's lens lines, the verifier bullet, and the scan prompt — NOT
always-on; the contrast with ARCHITECTURE_PRINCIPLES' fixed-panel-input role
stated in one sentence so a future "make it always-on" fix meets the
recorded reasoning). One line noting F-018 domain docs cross-reference this
doc rather than restating it.

Five `##` headings, pinned exact text so pytest asserts by substring:
`## Trust-boundary validation`, `## Secrets handling`,
`## Injection and OWASP awareness`, `## Least privilege`,
`## Dependency risk`.

Each section: one paragraph of why, then the concrete rules from the Notes
entry. Pinned rule substrings per section (R1's test needles, fixed here so
build time improvises nothing — the enumerated list IS the spec, F-017 rC6
precedent): "entry point to use" and "typed values inward" under
Trust-boundary validation; "code, logs, error messages, or version control"
and "rotated, never quietly re-hidden" under Secrets handling;
"parameterized queries", "context-aware escaping", and "OWASP top ten by
name" under Injection and OWASP awareness; "minimum that works" and "logged
decision" under Least privilege; "pin versions" and "lockfile diff" under
Dependency risk.

### `.github/workflows/security-scan.yml` (new; F-019 owns)

Zero budget impact (workflows are outside the custom-LOC counter; no skill,
command, or hook is added). Pinned mechanics:

- `name: security-scan`; `on:` = `workflow_dispatch` (no inputs) +
  `schedule: [cron: "0 5 * * 1"]`. Honest label carried as a workflow
  comment (rC4): GitHub auto-disables scheduled workflows after ~60 days of
  repo inactivity — the cron can stop firing with the YAML intact and every
  test green; awareness is the mitigation (this repo's daily auto.yml
  activity makes it unlikely, and no polling mechanism is added for it).
- `permissions: contents: read` — least privilege applied to the security
  feature itself: the scan writes nothing to the repo, opens nothing.
- One job, `runs-on: ubuntu-latest`, `timeout-minutes: 30`, checkout at
  auto.yml's CURRENT ref verbatim (today `actions/checkout@v4`; same
  copy-current-pin preflight rule as the action SHA below). Honest label
  (rC7): `@v4` is a mutable tag — accepted deliberately for consistency
  with auto.yml, whose surface this feature may not edit; tightening both
  is a future decision, not a one-sided drift here. Shallow checkout — no
  history math needed under Sketch B.
- `anthropics/claude-code-action` pinned to the exact commit SHA auto.yml
  carries (currently `a874e9ecd7bb36efdad65429c6b35815f5a08f10` # v1.0.210)
  — never a floating ref; build preflight re-reads auto.yml's current pin
  and matches it, and R4's test asserts the two files' `uses:` SHAs are
  EQUAL (the pin can't be derived in YAML, so the test makes the duplication
  drift-visible — one source of truth enforced by tripwire).
- `claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` and
  `github_token: ${{ secrets.GITHUB_TOKEN }}` (auto.yml's existing secrets;
  nothing new to provision).
- NO `plugin_marketplaces`/`plugins` inputs — the security-review skill is a
  Claude Code BUILT-IN, not a repo plugin; the F-013 headless plugin lesson
  does not apply to built-ins. Honest labels, BOTH assumptions named (rC2):
  (a) whether headless agent mode resolves the built-in, and (b) whether a
  skill designed around pending-changes review accepts a directory-scoped
  full-repo audit on a clean checkout, are unverified platform assumptions —
  exactly what R5's real fire must discriminate, not merely survive (see the
  checkpoint's which-path determination). The /af:auto incident's signature
  (`num_turns: 0`, false success) is the named failure for (a); a
  "nothing to review" answer is the named failure for (b).
- `prompt:` (pinned in structure; exact prose finalized at build): the
  headless preamble (auto.yml's run_in_background: false paragraph, carried
  in case the skill spawns subagents), then: this is a scheduled read-only
  security audit of a clean checkout, no pending changes — run
  `/security-review` over the fixed surface list (`bin/`, `af_lib/`,
  `.githooks/`, `hooks/`, `.github/workflows/`, `.claude-plugin/`),
  reviewing against `docs/SECURITY_PRINCIPLES.md`'s five concepts BY NAME
  (trust-boundary validation, secrets handling, injection and OWASP
  awareness, least privilege, dependency risk); write the full findings
  report — or "No findings", plus what was scanned either way — to
  `scan-report.md` at the repo root (rC1: a concrete path the Write tool
  can reach); report only: never edit repo files, never commit, never open
  PRs or issues. Naming the doc and the five concepts inline is deliberate
  defense-in-depth: if the slash command ever fails to resolve headlessly,
  the surrounding instructions still drive a real review against the same
  doc rather than a silent no-op — with the blinding risk this creates for
  the checkpoint handled by R5's which-path determination (rC2), never by
  removing the fallback (rA7 protected).
- `claude_args: --max-turns 60 --max-budget-usd 3 --allowedTools
  "Read,Grep,Glob,Bash(git *),Write"` — Write is present solely for
  `scan-report.md` (`contents: read` means nothing written can reach the
  repo); `Bash(git *)` is retained because the built-in security-review
  skill's own flow runs git commands (rA8 — justified, not habitual).
  Syntax rule (rC8/rC9): the `--allowedTools` permission-rule syntax and
  every claude_args flag are copied at build preflight from what auto.yml
  CURRENTLY carries in production (auto.yml already runs `Bash(git *)` and
  `--max-budget-usd` live on this repo) — the same copy-current-pin rule as
  the action SHA, never this plan's snapshot if they differ; a flag with no
  auto.yml equivalent is labeled an unverified platform assumption
  discriminated at R5.
- Post-action publish step (rC1+rC3, replacing the rejected
  agent-writes-summary-directly mechanic), `if: always()`:
  `cat scan-report.md >> "$GITHUB_STEP_SUMMARY"` when the file is nonempty;
  missing or empty → append a one-line "scan produced no report" notice and
  `exit 1` — the silent-success case is the one this step exists to kill.

### `skills/implementing/SKILL.md` (F-012 owns.code — coordinated edit)

Inside the pinned spawn-prompt template (between its code fences), AFTER the
existing ten code-quality lens lines and BEFORE the ambiguity-STOP sentence,
insert the security lens block — pinned heading line
`Security lenses — apply while coding; each names docs/SECURITY_PRINCIPLES.md for depth:`
followed by exactly five lines, one per concept, each carrying its pinned
keyword and the doc path:

- `Trust-boundary validation: validate and normalize external input at the boundary, once; pass typed values inward (docs/SECURITY_PRINCIPLES.md)`
- `Secrets handling: secrets never in code, logs, error messages, or version control; report any new secret-shaped value and where it lives (docs/SECURITY_PRINCIPLES.md)`
- `Injection awareness: parameterized queries and context-aware escaping wherever untrusted data meets an interpreter — SQL, shell, HTML, paths (docs/SECURITY_PRINCIPLES.md)`
- `Least privilege: request the minimum token scope, file permission, or access that works; broadening one is a reported, logged decision (docs/SECURITY_PRINCIPLES.md)`
- `Dependency risk: pin versions and treat the lockfile diff as part of the change; report any new dependency added (docs/SECURITY_PRINCIPLES.md)`

Pinned keywords (R3's test needles): `Trust-boundary`, `Secrets`,
`Injection`, `Least privilege`, `Dependency`. Counting rule pinned (F-017
rC5 precedent): lens lines = `- `-prefixed lines inside the template block
containing `docs/SECURITY_PRINCIPLES.md` — exactly five; the heading line
has no `- ` prefix and the code-quality lines carry a different path, so
neither inflates the count. The five-inputs sentences and the R1-boundary
paragraph are NOT touched (grep-verified at build preflight); F-012's R1
stays true under the same recorded interpretation F-017's Notes entry
already carries ("on-demand reads under a template instruction are not
context inputs") — this plan adds no new reading, it rides the existing one.
Token cost: six lines per spawn (VISION foundation 3 — same order as
F-017's accepted twelve).

### `agents/verifier.md` (F-011 owns.code — coordinated edit)

In the `Per requirement:` list, immediately AFTER the existing Code quality
bullet and BEFORE the "Then: docs truthfulness" paragraph, insert one bullet
(pinned, deliberately parallel to the code-quality bullet's shape):
"- Security: check the implementation against docs/SECURITY_PRINCIPLES.md's
concepts; cite any violated concept by name in that requirement's note. A
violation that breaks the `must:` is a mismatch; one that does not is still
a named note — never silently dropped." Nothing else in the file changes;
the one-writer contract and example block are untouched.

### Companion test + doc edits (the tripwired surfaces)

- `tests/test_build_command.py` — the template-block regex still matches
  (the block only gained interior lines); the EXACTLY-five-inputs assertion
  stays as-is and passing. Add beside the existing F-017 co-change pin: the
  security-lens heading line is present inside the extracted template block
  (content tripwire for R3's activation path — the lines must be in what
  actually gets SENT, not elsewhere in the file); full lens assertions live
  in F-019's own test. Honest F-012 owns.tests co-change.
- `tests/test_done_command.py` — extend the existing
  `test_verifier_writes_acceptance_review` node: `agents/verifier.md`
  contains `docs/SECURITY_PRINCIPLES.md` and the pinned phrase "cite any
  violated concept by name" now appears in BOTH bullets (assert the doc path
  + the Security bullet's presence). Honest F-011 owns.tests co-change,
  labeled a content tripwire. Pre-authorized fallback (rA5): if build
  preflight finds the shipped Code-quality bullet phrased differently than
  this plan's snapshot, the both-bullets assertion narrows to the Security
  bullet only as a logged deviation — F-011's shipped text is NEVER reworded
  to satisfy a test.
- `docs/workflow.md` — the `/af:build` row's lens clause extends to "…ten
  code-quality lenses (docs/CODE_QUALITY.md) and five security lenses
  (docs/SECURITY_PRINCIPLES.md), read on demand, never a sixth input"; the
  `/af:done` row's verifier parenthetical extends to "…reviews against
  docs/CODE_QUALITY.md and docs/SECURITY_PRINCIPLES.md concepts". Honest
  owns.docs co-change for BOTH F-011 and F-012 (shared docs surface).
- `tests/test_security_principles.py` (new; F-019 owns) — four nodes
  matching R1–R4's `test:` commands exactly; substring-pin style matching
  `test_auto.py` (no YAML parser dependency).

### Self-report (architecture lenses, applied while drafting)

- New dependencies gained: implementer spawns and the verifier gain a
  read-on-demand reference to docs/SECURITY_PRINCIPLES.md (no code
  dependency); security-scan.yml is a SECOND workflow importing the
  claude-code-action vendor pin — named tradeoff (GitHub workflows cannot
  share a boundary module), mitigated by the SHA-equality tripwire in R4's
  test.
- One idea touches 12 files across two commits — three owned surfaces, two
  wiring altitudes plus their tripwire pins, the shared workflow doc, two
  cross-feature Notes entries, one LOG line; each touch is demanded by a
  requirement, a co-change rule, or a tripwire — none is drive-by.
- What each surface hides: the doc hides the full rules behind five one-line
  lenses; the workflow hides scan mechanics (cadence, scope, budget, report
  plumbing) behind a cron and a dispatch button; verifier.md hides review
  method from /af:done's router.
- Deletion drill: `rm docs/SECURITY_PRINCIPLES.md
  .github/workflows/security-scan.yml tests/test_security_principles.py`,
  delete the verifier Security bullet, delete the five-line lens block,
  revert the two companion test asserts and the two workflow.md clauses.
  Notes and LOG entries stay as history. No other feature's behavior
  changes; no feature depends on F-019.
- Tactical vs. strategic: no shortcuts taken; the one accepted
  understandability cost (vendor pin duplicated across two workflows) is
  named above and tripwired.

## Tests

- **R1** — `test_doc_covers_five_concepts`: exists, nonempty, ≤6144 bytes,
  all five pinned headings present, and the enumerated rule substrings
  scoped under their matching heading (index-ordered against the heading
  markers) — exactly as listed in Design, no more, no fewer; plus the
  closed-at-five statement present. Substring presence only — structural,
  never prose grading; content fidelity beyond pins is verifier + human.
- **R2** — `test_verifier_names_doc`: `agents/verifier.md` contains
  `docs/SECURITY_PRINCIPLES.md` and the Security bullet's pinned phrase,
  positioned inside the `Per requirement:` region (index-ordered against
  the section markers, the F-017 pattern). Honest label: pytest asserts the
  text exists where pinned; that a real verifier applies it is the next
  /af:done loop + human territory.
- **R3** — `test_implementing_skill_carries_security_lines`: the pinned
  template block (extracted with the same regex test_build_command.py uses)
  contains the security-lens heading and all five pinned keywords, each
  lens line naming `docs/SECURITY_PRINCIPLES.md`; exactly five lens lines
  by the pinned counting rule; the code-quality block's count is untouched.
  Honest label: pytest cannot assert an implementer applies them — F-017's
  still-open R4 checkpoint is already watching THIS feature's build/done
  loop for exactly that evidence.
- **R4** — `test_scan_workflow_scheduled`: `.github/workflows/security-scan.yml`
  exists and contains `schedule:`, `cron:`, `workflow_dispatch`,
  `/security-review`, `docs/SECURITY_PRINCIPLES.md`, `scan-report.md`,
  `$GITHUB_STEP_SUMMARY`, `contents: read`, the cost guardrails
  `timeout-minutes` and `max-budget` (rC6 — what keeps the weekly full scan
  sustainable must be drift-visible), `.claude-plugin/` (rC10 — one
  representative needle so the scanned surface list cannot quietly shrink;
  one needle, not six, keeps the accretion at zero), and a
  `uses: anthropics/claude-code-action@<sha>` whose SHA equals auto.yml's
  (both extracted by regex, compared). Honest label, named tripwire: pytest
  asserts the workflow TEXT; that GitHub actually fires it and the skill
  resolves headlessly is R5's job — existence ≠ activation.
- **R5** — manual (ACTIVATION CHECKPOINT below). Pass = a real
  scheduled-or-dispatched run completes, the step summary carries a real
  findings report (or an explicit "No findings" naming what was scanned), a
  human reviews it, AND the Notes entry records WHICH path drove the review
  (rC2): the run log inspected firsthand for the security-review skill
  actually resolving — `num_turns: 0` alone does not cover
  resolved-but-degraded, a "nothing to review" answer means the skill's
  diff-shaped design rejected the audit framing, and tool-permission
  DENIALS in the run log are on the watch list too (rC8 — a denied-git run
  cannot count as which-path evidence). An ambiguous run log is TREATED as
  fallback-driven — the conservative default, entering the same
  logged-deviation path (rA15). Fallback-driven review =
  the run is evidence the WORKFLOW fires but NOT that R4's must ("invokes
  the security-review skill") is true — a logged deviation with a decision:
  fix the invocation or amend R4's must-text by spec evolution, never a
  silently-untrue must.

**Build preflight (F-016 C7 / F-017 precedent)**: before editing, re-grep
every pinned string above — the template regex and the ten code-quality
lens lines' position (the security block inserts after them, before the
STOP sentence), the five-inputs sentences, the verifier's Code quality
bullet and "Then: docs truthfulness" marker, `test_done_command.py`'s
`test_verifier_writes_acceptance_review` node, `docs/workflow.md`'s
`/af:build` and `/af:done` row clauses, and auto.yml's CURRENT
claude-code-action SHA, checkout ref, `--allowedTools` syntax, and
claude_args flags (rC7/rC8/rC9: copy what's there, never this plan's
snapshot if they differ — then note the drift). Any mismatch is a logged plan deviation
in F-019's Notes, never a silent adaptation. **Cap-collision path (F-017
rC8 precedent)**: if the drafted doc exceeds 6144 bytes, first compress the
why-paragraphs; if still over, RAISE the cap as a logged deviation with a
Notes rationale. Dropping a Notes-sourced rule is excluded entirely — R1's
must demands the Notes rules. Green-wall sequencing is designed-in: the
status flip in commit 1 activates R1–R4's test commands at once
(`check_tests` runs every non-manual requirement test of an in-progress
feature), so commit 1 must land all four tested surfaces atomically — it
does by construction.

## Commits

**Same-diff mechanic, pinned (F-017 C1 precedent, verbatim mechanics)**:
"same diff" is the PR's BASE...HEAD range — the gate's co_change and
shipped_requirements evaluate ranges, never single commits, and the two
commits below ride ONE PR the human merges atomically; an unmerged branch
dying between commits leaves nothing on main. NO waiver trailers expected:
F-011's and F-012's requirements and owns lists are untouched (so
`shipped_requirements` never triggers), and their owns.tests/owns.docs are
honestly co-touched within the PR range.

1. `feat(F-019): add security principles doc, wire lenses + verifier input,
   add scheduled scan` — `docs/SECURITY_PRINCIPLES.md`,
   `tests/test_security_principles.py` (all four nodes),
   `.github/workflows/security-scan.yml`, `skills/implementing/SKILL.md`,
   `agents/verifier.md`, `docs/workflow.md`, and F-019's own file
   (`backlog → in-progress` riding its first content commit; dead-glob
   satisfied — all three owned files land here). 7 files, headroom of 3
   under the ceiling for preflight discoveries; an extra surface beyond
   that headroom → `blocked:` + logged deviation, never a silent overrun.
2. `chore(F-019): tripwire pins + notes on F-011/F-012/F-019, log security
   wiring` — `tests/test_build_command.py` (security-lens heading pin) and
   `tests/test_done_command.py` (verifier Security-bullet pin): the
   tripwire co-changes, green immediately since commit 1 landed the
   surfaces; F-011's file (dated Notes entry: verifier gained the security
   review input, coordinated F-019 edit, tests updated same diff); F-012's
   file (dated Notes entry: pinned template gained the five security lens
   lines; R1's five-input contract unchanged and still true under the
   recorded F-017 interpretation); F-019's own file (rC5 — dated
   `[Discovered]` Notes entry pinning the cadence reading ON THE SPEC OF
   RECORD: "daily-cron pattern" = the mechanism borrowed, not the cadence;
   weekly chosen for token economics; R4's must satisfied by any cron — so
   a future reader of the Notes meets the reasoning, not a contradiction);
   `LOG.md` (one line: security wired at three altitudes by F-019 —
   write-time lenses, review-time verifier input, calendar-time weekly
   scan; weekly-over-daily and step-summary-over-issue decisions recorded;
   the weekly human read named best-effort, the nonzero-exit signal named
   structural). 6 files.
3. ACTIVATION CHECKPOINT (human-observed; R5): after the PR merges,
   manually dispatch the workflow (`gh workflow run security-scan.yml`) —
   R5's must-text accepts "scheduled or manually dispatched", so the
   dispatch is valid evidence and next Monday's cron fire is not a
   blocker. Verify firsthand: the run completes green, the step summary
   carries the findings report, the human reads and judges it, and the run
   log is inspected for WHICH path drove the review (rC2 — skill resolved
   vs prompt-fallback; the per-path consequences are pinned in Tests R5).
   Named failure signatures to watch: the /af:auto incident's
   `num_turns: 0` false success (headless command resolution), a
   "nothing to review" answer (the skill's diff-shaped design rejecting
   the audit framing), and a budget/turn-cap exit before the report write
   (now a RED run via the publish step's nonzero exit, never a silent
   pass) — each is a logged deviation → fix and re-dispatch. Outcome lands
   as `chore(F-019): record R5 scan checkpoint` — F-019's file only: dated
   Notes entry (run URL, what the report found, the human's judgment, the
   which-path record) + any `blocked:` cleared. `/af:done F-019` only after that entry exists.
   Side observation for the human, not a gate of this feature: F-017's
   open R4 checkpoint is watching THIS feature's build/done loop for lens
   evidence — its Notes entry is F-017's own commit, never mixed into
   F-019's.

## Review

**Round 1 (2026-09-07).** Critic and advocate spawned fresh, in parallel,
each with exactly the five pinned inputs. Critic verdict:
`shippable-once-fixed` (C1–C7: one blocker, two major, four minor).
Advocate verdict: `qualified yes` (A1–A10 plus an explicit protect set: the
scheduled scan itself as the feature's third altitude; Sketch B — weekly
full scan, fixed surface list, boundedness anchored to the LOC budget; the
report-only posture with `contents: read` and step-summary landing; lenses
riding the template under F-017's recorded reading, no reword of F-012 R1
or F-011 shipped text; closed-at-five + the raise-don't-drop cap path; the
SHA-equality tripwire; R5 as a real checkpoint with named failure
signatures; the same-diff/one-PR no-waiver mechanic). All dispositions
applied to the plan's own sections above, tagged rC1–rC7/rA5–rA8 in place.
C1 was a blocker → round 2 runs per the skill's rule, verifying these
dispositions were honest. Synthesis under "accept findings, judge fixes,
preserve intent — every accepted fix states what it replaces or defers."

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | blocker — the agent cannot write to `$GITHUB_STEP_SUMMARY` (env var, not a resolvable path; Bash is git-scoped) — the pinned report mechanic fails on every run | Accepted, critic's shell-step fix applied (it REPLACES the agent-writes-summary-directly mechanic): agent writes `scan-report.md` at the repo root; a plain post-action shell step (`if: always()`) appends it to `$GITHUB_STEP_SUMMARY`; R4's needles updated (`scan-report.md` added; `$GITHUB_STEP_SUMMARY` still matched — it now lives in the shell step) |
| C2 | major — two stacked unverified assumptions (headless resolution of the built-in; a diff-shaped skill accepting a clean-checkout audit), and the defense-in-depth fallback blinds R5 to their failure | Accepted, fix applied as suggested with rA7 preserved (the fallback stays): both assumptions now named in Design; R5's pass criteria gain a which-path determination from the run log, recorded in the Notes entry; fallback-driven review = logged deviation + a decision (fix invocation or amend R4's must by spec evolution), never a silently-untrue must |
| C3 | major — after the one-time R5 fire, a report-less run exits green forever: push mechanism with no pull check, fail-open by silence | Accepted, fix merged into the C1 step (one step serves both — no accretion): missing/empty `scan-report.md` → nonzero exit → scheduled-failure email, the free notification channel; the weekly human read explicitly budgeted best-effort in the Report-landing section and the LOG line |
| C4 | minor — GitHub auto-disables crons after ~60 days of repo inactivity; can stop firing with all tests green | Accepted, fix applied: honest-label workflow comment + plan line; awareness is the mitigation, no polling mechanism added (the critic's own scoping) |
| C5 | minor — the weekly-vs-"daily-cron pattern" reading lives only in plan + LOG; the spec of record would contradict it | Accepted, fix applied: commit 2 gains a dated `[Discovered]` Notes entry on F-019's own file pinning the pattern-not-cadence reading (commit 2 is now 6 files) |
| C6 | minor — R4's needles omit the cost guardrails that make weekly full-scan sustainable | Accepted, fix applied: `timeout-minutes` and `max-budget` added as needles |
| C7 | minor — `actions/checkout@v4` mutable tag inside a security feature whose own lens says pin versions | Accepted, both suggested halves applied: checkout matches auto.yml's current ref verbatim under the same copy-current-pin preflight rule, and the tag is honest-labeled as a deliberate consistency tradeoff (auto.yml is not this feature's surface to tighten) |
| A1 | endorsement — Notes-as-sole-content-source discipline | Preserved untouched |
| A2 | endorsement — weekly-over-daily reasoning is honest work; resist cadence reverts without token math | Preserved; C5's fix moves the reasoning onto the spec of record, strengthening it |
| A3 | endorsement — the scan IS the motivating capability; "ship the doc, defer the scan" would be scope cowardice | Preserved; protect-set item 1; no fix touched R4/R5 scope |
| A4 | endorsement — report-only least privilege with recorded rejections | Preserved; C1/C3's shell step stays inside `contents: read` and adds no write permission |
| A5 | risk — the both-bullets done-test assertion snapshots F-017's shipped text | Accepted, fix applied as suggested: fallback pre-authorized (narrow to the Security bullet as a logged deviation; never reword F-011's shipped text). Planner note: the Code-quality bullet's phrase was grep-verified present at plan time, so the fallback is insurance, not expectation |
| A6 | honesty gap — the scan surface's exclusion of prompt-surfaces is undocumented | Accepted, fix applied: Not-in-scope line added naming the exclusion and its reasoning (/af:groom territory) |
| A7 | endorsement — defense-in-depth prompt over a synthetic headless pre-test; the real dispatch IS the test | Preserved; C2's fix adds discrimination at the checkpoint, not machinery before it — reconciled WITH this guard |
| A8 | risk — `Bash(git *)` unjustified under the plan's own least-privilege lens | Accepted, judged fix (keep, justify — not drop): the built-in skill's flow runs git commands, and dropping the grant would sabotage assumption (b) that R5 exists to test; one justification line added, no permission subsystem grown |
| A9 | endorsement — cap-collision path (raise, never drop a Notes rule) | Preserved untouched |
| A10 | verification — budgets, blast radius, accretion check all pass | No change needed; commit 2's growth to 6 files stays inside 5–10 |

**Round 2 (2026-09-07).** Fresh critic and advocate instances, same five
inputs, explicitly tasked to verify the round-1 dispositions were honest.
Both independently audited all twelve dispositions against the plan body and
confirmed every claimed fix applied, none silently weakening intent. Critic
verdict: `shippable-once-fixed` (C8–C10: one major, two minor — all
revision-visible refinements, no blocker, no contested finding; fixes
applied below and self-attested per the skill's rule, residual trust with
the verifier cross-check and human merge review). Advocate verdict: `yes`
(A11–A16; protect set restated and amended — the publish step's nonzero
exit is now protect-set item 4, load-bearing against C3's fail-open). Max
2 rounds — this table is final.

| # | Finding (severity) | Disposition |
|---|---|---|
| C8 | major — the pinned `--allowedTools` syntax is unverified; a permission-denied degraded run writes a plausible nonempty report, exits green, and evades both named R5 signatures | Accepted, fix applied as suggested: the allowedTools syntax (and every claude_args flag) is copied at build preflight from auto.yml's CURRENT production-verified text — same copy-current-pin rule as the SHA (auto.yml already runs `Bash(git *)` live, so the snapshot is expected to match); tool-permission denials added to R5's which-path watch list — a denied-git run cannot count as which-path evidence |
| C9 | minor — `--max-budget-usd` pinned verbatim but never preflight-verified; a bad flag burns the first R5 dispatch on a knowable mismatch | Accepted, fix merged into C8's rule: claude_args joins the copy-from-auto.yml preflight list (auto.yml carries `--max-budget-usd` in production); any flag without an auto.yml equivalent is labeled an unverified platform assumption discriminated at R5 |
| C10 | minor — the load-bearing six-directory scan surface has no R4 needle; it could quietly shrink with all tests green | Accepted, fix applied at the critic's own scope (one needle, not six — rule-9 kept at zero): `.claude-plugin/` added to R4's needle list as the representative surface pin |
| A11 | verification — all twelve round-1 dispositions traceable in the plan body | No change needed |
| A12 | verification — net mechanism delta is one replacing shell step; accretion check passes | No change needed |
| A13 | verification — protect set intact item-by-item | No change needed |
| A14 | honesty note — a degenerate-but-nonempty report exits green; ongoing report QUALITY is inside the budgeted best-effort human read | Accepted as recorded reasoning, deliberately NOT fixed — a report-quality gate would be prose-grading accretion; flagged so a future round doesn't "fix" it |
| A15 | minor gap — an ambiguous run log leaves the which-path determination unpinned | Accepted, fix applied as suggested: ambiguous log = treated as fallback-driven (conservative default), reusing the existing logged-deviation branch |
| A16 | intent check — the motivating capability survived both rounds; the R4-must amendment branch is legitimate spec evolution provided a real scan requirement survives | Preserved; protect-set item 1 now carries the proviso explicitly |
