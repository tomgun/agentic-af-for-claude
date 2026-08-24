# Plan: F-009 — Plan review panel (/af:plan)

Feature: `product/features/F-009-plan-review-panel.md` (R1–R5, evolved 2026-08-24
at /af:spec — see the feature's Notes: honest test split, zero-backend decision).
Founding context: Phase 3, second loop command (founding plan §"Plan review —
dialectical panel via native subagents"). The one mechanism the old repo's
empirical record says worked, kept exactly: fresh-context critic + advocate,
synthesized under a rule that guards against review-fix accretion — the pattern
that killed the old framework and was caught happening to the founding plan
itself in its own round 2.

## Goal

`/af:plan F-NNN` drafts an implementation plan, saves it to
`product/plans/F-NNN-plan.md` BEFORE any review runs, spawns critic + advocate
subagents in parallel with fresh context (plan + feature file + VISION +
ANTIPATTERNS), and synthesizes under "accept findings, judge fixes, preserve
intent" into a `## Review` section with a findings-disposition table. Max 2
rounds. `--panel <personas>` extends the panel. Zero backend code — the command
is pure orchestration knowledge; pytest pins the instructions (tripwires), the
activation checkpoint proves firing, the verifier and human own content truth.

## Scope (= F-009 requirements)

R1 save-before-review + plan template (## Design / ## Tests / ## Commits /
## Review) · R2 critic/advocate agent definitions with the exact four-input
contract, spawned parallel + fresh · R3 the synthesis rule carried verbatim ·
R4 ## Review contract: disposition table, per-reviewer verdicts, max 2 rounds ·
R5 --panel extension, default panel critic+advocate, CI budget deltas.

NOT in scope: /af:build, /af:done, /af:groom, /af:auto (F-010–F-013 own those);
any `af plan` backend subcommand (zero-backend decision in the feature's Notes —
save ordering is LLM behavior no scaffold can enforce; LOC 1932/3000 preserved
for F-011/F-012); persona-consumption machinery (founding decision: optional
fields earn machinery via retro evidence); CI-run panel (named escalation via
the promotion rule only if ## Review self-attestation is abused); verifier.md
(F-011 owns the /af:done agent).

## Design

### commands/plan.md — thin router (~22 lines, spec.md's shape)

Route by argument:
1. `F-NNN`/`NFR-NNN` → plan mode: load the `planning` skill and follow it.
   Refuse a missing/unknown ID by stopping and asking — never invent a feature.
   (NFR-NNN is a real scheme in this repo — NFR-001 exists; the NFR plan
   filename is pinned as `product/plans/NFR-NNN-plan.md` — C4.)
2. `--panel <personas>` (appended after the ID) → same flow; each named persona
   becomes one additional reviewer subagent alongside critic + advocate (never
   replacing them).

Hard lines (mirroring spec.md's honesty pattern):
- SAVE the draft to `product/plans/F-NNN-plan.md` before spawning any reviewer —
  plans are git-tracked artifacts, never conversation state (ANTIPATTERNS §6:
  session-local plans were lost repeatedly after approval).
- Spawn critic + advocate IN PARALLEL (one message, multiple Agent calls), each
  with fresh context and exactly four inputs: the plan file, the feature file,
  product/VISION.md, docs/ANTIPATTERNS.md — nothing else (small batches,
  essential context).
- NEVER edit BACKLOG.md — queue changes ride only in groom commits.
- Max 2 rounds; unresolved disagreement after round 2 → `blocked:` on the
  feature, never a round 3.
- After any write run `./bin/af check --fast --changed`; relay findings VERBATIM.

### agents/critic.md — adversarial reviewer (fresh-context subagent definition)

Frontmatter: `name: critic`, `description`, tools: Read, Grep, Glob — no Bash,
no write tools (C3: a write-capable toolset must never be labeled read-only).
Body contract:
- Inputs are exactly the four files named in the spawn prompt; judge the PLAN,
  not the feature's worth. Honest label (C8): the tools permit reading more —
  the four-input restriction is self-enforced discipline, and reading beyond it
  voids the fresh-context premise; the body states this plainly.
- Treat every ANTIPATTERNS rule as a structural check — a plan violating one is
  repeating a failure that already killed a framework.
- Findings numbered C1..Cn, each with severity (blocker | major | minor), the
  concrete failure scenario, and — separately labeled — a *suggested* fix.
  Findings and fixes are different claims: the planner accepts findings and
  judges fixes (ANTIPATTERNS §8).
- Ends with `verdict:` one line (shippable | shippable-once-fixed | reject).

### agents/advocate.md — intent guardian (fresh-context subagent definition)

Same frontmatter shape (`name: advocate`, same Read/Grep/Glob toolset and C8
honest label). Body contract:
- Protect the feature's original intent and the framework's budgets against
  review-fix accretion (ANTIPATTERNS §9): every cut or addition the review
  causes must name what it replaces, deletes, or defers.
- Findings numbered A1..An; explicitly output a *protect set* — the
  load-bearing design elements no accepted fix may remove.
- Challenge scope creep AND scope cowardice (cutting the capability that
  motivated the feature is optimizing for "no risk" over right tradeoffs).
- Ends with `verdict:` one line (yes | qualified yes | no).

### skills/planning/SKILL.md — the planning knowledge (~90 lines)

- Plan file template: title line, feature + founding context pointer, ## Goal,
  ## Scope (= requirements, plus NOT-in-scope), ## Design, ## Tests,
  ## Commits (small batches, 5–10 files), ## Review — saved before review with
  ## Review holding a placeholder until the panel returns.
- Panel protocol: parallel spawn, four inputs each. Personas from `--panel`
  (C2): each persona reviewer is spawned with the SAME four inputs plus a
  one-line persona lens, findings numbered `P1..Pn` prefixed by the persona
  name, ends with the critic's verdict vocabulary; persona findings enter the
  same disposition table and require dispositions like any other.
- Synthesis rule — THE single pinned string lives here and only here (A5;
  other surfaces paraphrase freely): **accept findings, judge fixes, preserve
  intent — every accepted fix states what it replaces or defers**. The
  critic's diagnosis is reliable; the critic's treatment is not (empirical
  record). A fix that only adds is incomplete.
- ## Review section contract: one round paragraph per round with per-reviewer
  verdicts recorded inline + a findings-disposition table (`| # | Finding
  (severity) | Disposition |`) covering EVERY finding — accepted, rejected, or
  deferred, never silently dropped.
- Round-2 contract, pinned (C1 — never improvised at build time): round 2 runs
  only when round 1 produced a blocker or contested finding; reviewers are
  RE-SPAWNED as fresh instances with the same four inputs, the plan file now
  carrying the revision plus the round-1 ## Review; they are explicitly asked
  to verify the round-1 dispositions were honest; round-2 findings gain rows
  in the same disposition table. Max 2 rounds. Escalation is concrete (C9):
  any reviewer verdict of `reject`/`no` still standing after round 2 →
  `blocked:` on the feature, no planner override; softer disagreement is
  planner judgment, self-attested like the rest of ## Review.
- Activation-ordering note: plans for framework features follow the F-007/F-008
  precedent — an activation checkpoint between the docs commit and the shipped
  flip whenever the feature adds session-loaded surfaces.

### docs/workflow.md — /af:plan section (same file, F-008 precedent)

Adds `## /af:plan — plan review panel (F-009)` after the /af:spec material:
mode table (plan / --panel), the honest split (pytest pins instructions;
checkpoint proves firing; verifier + human own whether a synthesis actually
followed the rule), round-cap semantics, the self-attestation residual trust
stated plainly (founding plan: verifier cross-check + human merge review;
promotion rule escalates to a CI-run panel only on observed abuse), the
`--panel` runtime honesty label (C2: the persona path is best-effort until its
first real use — the checkpoint proves the default panel, not the extension;
first real `--panel` use is its activation proof, recorded as [Discovered]
when it happens), and the self-hosting ratchet extension: from F-009-shipped
onward, framework plans are made via /af:plan — F-010's plan is the first
mandatory in-repo use. The ratchet is a behavioral commitment, so it is also
recorded as a dated [Discovered] entry on the feature in the docs commit
(C10 — spec-visible, never plan-only).

## Tests — tests/test_plan_command.py (5 nodes, all content tripwires + deltas)

Labeled honestly in the module docstring: these pin that the instructions exist
and stay — they are tripwires, never activation proof (the checkpoint owns
firing, the verifier owns content truth). Same C6/C11 pattern as
test_spec_command.py's R4 leg.

- `test_plan_saved_before_review` (R1): router text index of the save
  instruction < index of the spawn instruction; save target is
  `product/plans/` + `F-NNN-plan.md`; SKILL.md template names all four sections
  ## Design / ## Tests / ## Commits / ## Review.
- `test_panel_fresh_context_inputs` (R2): agents/critic.md and
  agents/advocate.md exist, nonempty, frontmatter carries `name:` matching the
  filename; each body names ALL FOUR inputs (plan, feature file, VISION.md,
  ANTIPATTERNS.md); router carries "IN PARALLEL" and "fresh"; critic carries
  C-numbering + severity vocabulary and a verdict line; advocate carries
  A-numbering + protect set + verdict line.
- `test_synthesis_rule` (R3): THE pinned rule string quoted exactly from
  SKILL.md (A5 — one canonical phrasing, one pin: "accept findings, judge
  fixes, preserve intent — every accepted fix states what it replaces or
  defers"); skill requires dispositions for EVERY finding.
- `test_review_section_and_round_cap` (R4): SKILL.md pins `## Review`, the
  disposition-table header row, per-reviewer verdicts recorded inline (C5),
  "max 2 rounds" (case-insensitive), the round-2 re-spawn contract (C1: a
  string pin on fresh re-spawn + verify-round-1-dispositions), and the
  concrete escalation (C9: standing `reject`/`no` after round 2 → `blocked:`,
  no planner override).
- `test_optional_panel_personas` (R5): router documents `--panel`; default
  panel critic + advocate stated; budget DELTAS per the F-007/F-008 precedent —
  `check_budgets` yields no finding naming commands/skills/CLAUDE.md/LOC, and a
  census asserts commands/plan.md and skills/planning/SKILL.md are present
  (agents censused as nonempty files, NO cap asserted — no agents budget exists
  in CI and none is invented).

Full-suite + `af check --all --strict` stay green; LOC unchanged (1932/3000 —
markdown and tests are outside the counter).

## Commits (small batches, 5–10 files)

1. feat(F-009): /af:plan surfaces — commands/plan.md, agents/critic.md,
   agents/advocate.md, skills/planning/SKILL.md + tests/test_plan_command.py
   (R1–R5); feature status → in-progress in the same commit (dead-glob rule:
   every owns glob matches a file created here; docs/workflow.md already
   exists).
2. docs(F-009): workflow.md /af:plan section + the ratchet and checkpoint
   findings as [Discovered] entries on the feature via the backend (C10).
3. chore: acceptance review + shipped flip.

ORDERING GATE (F-007/F-008 precedent): between commit 2 and commit 3 sits the
ACTIVATION CHECKPOINT — a fresh Claude session must load /af:plan from the
dogfooded plugin and run it against the SCRATCH REPO's own feature (the
F-008-checkpoint scratch repo pattern — C6/A8: the plan file saves under the
scratch repo's product/plans/, zero artifacts land in this repo, nothing to
clean): draft saved BEFORE the panel, critic + advocate actually spawned in
parallel with the four inputs, synthesis + ## Review disposition table
written, round cap respected. The `--panel` path is NOT in the checkpoint —
deliberately budgeted as best-effort until first real use (C2, §7: stated,
never silent). Only the human can start the fresh session — the session
pauses with `blocked:` and asks rather than proceeding. Verifier pass and any
`verdict: match` come AFTER the checkpoint passes (pytest covers file content,
not that the router routes, the agents spawn, or the skill fires). Fallback if
routing/spawning fails: fix-forward on the branch (plugin loading is
F-007-proven; agent-definition loading is the one new wiring unknown — if
plugin agents/ do not resolve as subagent types in this Claude Code version,
the named fallback is spawning general-purpose subagents with the agent file's
body as the prompt, recorded as a [Discovered] entry, never a silent skip —
protected verbatim per A2).

## Review

Round 1, 2026-08-24 — critic (C1–C10, verdict: shippable-once-fixed) ∥ advocate
(A1–A9, verdict: yes; protect set: save-before-review, four-input fresh panel,
pinned synthesis rule, full disposition table, round cap + escalation, zero
backend, honest test split + checkpoint ordering incl. the general-purpose
fallback, no invented agents budget). Findings converged, none contested — no
round 2 (trigger: blocker or contested finding; neither occurred). All
dispositions applied to the Design/Tests/Commits sections above.

| # | Finding (severity) | Disposition |
|---|---|---|
| C1 | Round-2 mechanics unpinned — would be improvised at build time (major) | Accepted — round-2 contract pinned in SKILL.md (fresh re-spawn, same four inputs with revision + round-1 Review in the plan file, verify round-1 dispositions, same table) + R4 tripwire |
| C2 | --panel ships without activation proof; persona spawn/output contract unspecified (major) | Accepted, fix judged — contract pinned in SKILL.md (same four inputs + lens, P-numbering, critic verdict vocabulary, dispositions required); checkpoint NOT extended: runtime half explicitly labeled best-effort until first real use in workflow.md (§7 — budgeted, not silent), first real use = its activation proof |
| C3 | "read-only tools" mislabel — Bash is write-capable (minor) | Accepted — Bash dropped; reviewer agents get Read/Grep/Glob only |
| C4 | NFR-NNN routing unverified / plan filename unpinned (minor) | Accepted — scheme verified real (NFR-001 exists); NFR plan filename pinned `product/plans/NFR-NNN-plan.md`; widening recorded as [Discovered] in the docs commit |
| C5 | R4 test misses the per-reviewer-verdict pin the spec claims (minor) | Accepted — verdict-inline string pin added to the R4 test node |
| C6 | Scratch feature in product/ risks §6 residue; F-010 exists as a real target (minor) | Accepted, fix judged — checkpoint targets the SCRATCH REPO's own feature (F-008 checkpoint pattern): zero artifacts in this repo, nothing to delete; F-010's plan stays the first mandatory in-repo use rather than checkpoint material (keeps one-feature-one-PR clean); supersedes A8 |
| C7 | "NEVER edit BACKLOG.md" could be a dead reference (minor) | Verified moot — product/BACKLOG.md exists and the identical hard line already ships verifier-approved in commands/spec.md; line kept unchanged |
| C8 | "exactly four inputs" is instruction-only while tools can read more — unlabeled tier (minor) | Accepted — agent bodies state the restriction is self-enforced discipline and reading beyond voids the fresh-context premise |
| C9 | blocked-escalation trigger judgment-shaped, planner self-attests (minor) | Accepted — concrete condition pinned: standing reject/no after round 2 → blocked:, no planner override; softer disagreement stays judgment (residual trust, stated) |
| C10 | Self-hosting ratchet smuggled via docs, spec-invisible (minor) | Accepted — recorded as dated [Discovered] on the feature in the docs commit |
| A1 | Zero-backend held; backend scaffolding would be §9 accretion | Honored — protect item, unchanged |
| A2 | General-purpose-subagent fallback is the only §5 recovery path | Honored — protected verbatim in the ordering gate |
| A3 | Checkpoint before shipped flip is load-bearing | Honored — ordering gate unchanged |
| A4 | Reject any finding re-introducing pytest claims over LLM behavior | Honored — no such fix accepted (C1/C5/C9 pins are content tripwires, not behavior claims) |
| A5 | Two near-identical rule phrasings invite brittle pin or silent drift | Accepted — SKILL.md carries THE single pinned string (R3's exact sentence); test quotes it; other surfaces paraphrase |
| A6 | No scope cowardice: --panel, cap, table, verdicts all at full strength | Honored |
| A7 | Round-2 trigger condition is inside R4's intent; don't expand into machinery | Honored — trigger kept, no scheduling machinery added |
| A8 | Scratch artifacts need explicit cleanup before commit 3 | Superseded by C6 disposition — scratch repo outside this repo, no residue possible |
| A9 | Nothing compensates for agent behavior; budgets intact | Honored — commands 3/12, skills 2/8, hooks untouched, LOC unchanged |
