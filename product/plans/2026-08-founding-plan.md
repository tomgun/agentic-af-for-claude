# Agentic Framework v6 (`agentic-af-for-claude`) — Extract & Rebuild Plan

## Context

The agentic-framework repo (v0.85.3, dormant since 2026-05-16) gives AI coding agents persistent context, spec-driven methodology, and quality guardrails. Its own retrospectives conclude ~90% of the effort compensated for 2025-era agent unreliability. The v5 redesign correctly moved enforcement out of the session, shipped Phase 0, then stalled: the deletion phase never ran, 71% of the final month's commits were `chore(state)` bookkeeping, and exploration found the shipped v5 Python gates **don't even fire** (`core.hooksPath` points at the legacy bash chain and `ag.sh` re-asserts it on every invocation).

Scale of the accidental complexity: ~106k LOC under `.agentic/lib`, 60 `ag` subcommands, 5 overlapping gate implementations, two state-machine definitions plus reconciler code, three sources of feature truth, 209 legacy acceptance files ×2, triplicated skills, a 6,763-line grep script as the only gate-run test, no CI test job.

Two things changed since it was built: models follow instructions far more reliably, and Claude Code absorbed most of the harness natively (skills, hooks, subagents, plugins, plan mode, headless/SDK, GitHub Actions). The essential core is ~2k LOC, not 106k.

### User decisions (fixed)
1. **New repo `agentic-af-for-claude`, extract & rebuild** from specs/lessons — never port code. Old repo becomes read-only design-history archive.
2. **Claude Code–first.** No Cursor/Copilot/Codex parity.
3. **Whole vision carried forward**: specs-driven, tested, docs in sync with specs; plan phase with subagent plan review; verification before commit/push; product backlog and automatic modes; verification loops that auto-fix; DX, product quality, token economics as core values — plus the full historical value inventory (Extraction B1).
4. **All agent-instructing knowledge lives in git** — no machine-local memory as source of truth.
5. **#1 priority**: planning/tracking features + detailed requirements, and keeping tests/code/docs in sync with the product-management docs. **Shipped means code, tests, and docs all match the spec.**
6. Radical simplicity: ~2.5k LOC custom code, one source of truth per fact, no advisory gates, no fail-open. **LLMs get work in small batches with essential context.**
7. No Stop hook in v1 (user-confirmed; promotion rule can add one later on dogfooding evidence).
8. **Monorepo support**: one repo may contain multiple projects (e.g., mobile app, web app, backend, database, devops tools, infra), each with its own requirements plus common/shared requirements spanning them.

### Empirical record (from the old repo's own analysis)
**Worked** → keep the ideas: out-of-session enforcement; small blocking gates with actionable messages; machine-verifiable requirements; dialectical plan review (Critic + Advocate, fresh context); append-only decision journal; promotion rule (behavioral rule skipped 3+ times → structural).
**Failed** → never rebuild: more instruction files/hooks/skills/prompting; advisory gates; fail-open (`|| true` neutered a gate for 14 days); sentinel files; cross-tool parity; hand-maintained mirror files; per-session local state; auto-memory invisible to teammates; agent-authored designs re-anchoring on "more hooks" (user rejected 5 drafts); **review-fix accretion — each fix individually reasonable, collectively fatal** (caught happening to this very plan in review round 2).

---

## Target architecture

**Thesis:** v6 is a *product-management-for-agents* tool packaged as a Claude Code plugin plus one small deterministic checker (`af`, a zero-dependency Python tool vendored by the plugin). Sync is *mechanically checkable* where mechanics can reach, and *review-verified* where they can't — with the boundary stated honestly. Budgets: ~2.5k LOC, 3 CLI subcommands (`af check`, `af status`, `af init`), 8 slash commands, ≤8 skills, exactly 2 Claude Code hooks, ≤12 commands total.

**Definition of shipped (non-negotiable):** a feature is `shipped` only when code, tests, AND docs all *match the spec*. Enforcement splits into two layers:
- **Mechanical (the `af` gate, deterministic):** every requirement links to a test that passes; owned code/tests/docs co-change or carry an explicit waiver; unowned new code is blocked; shipped requirements can't change without a decision entry; the shipped-flip requires a current acceptance review (below).
- **Content review (subagent + human):** mechanics cannot prove a test genuinely asserts its `must:` or that docs are truthful. `/af:done` runs a fresh-context **verifier subagent** that diffs the spec against actual behavior/tests/docs and writes an `## Acceptance review` section with a machine-parseable `verdict: match|mismatch` and the **head SHA it reviewed**. The gate consumes both: no shipped flip on `mismatch`, and no shipped merge whose acceptance-review SHA isn't the PR head (stale reviews after review-fixes force a re-run). The human merge is final acceptance (**shipped ≠ accepted** — agents mark shipped, humans accept by merging).

### Repo layout (framework = plugin = its own first dogfood project)

```
agentic-af-for-claude/
├── CLAUDE.md                      # Constitution, ≤60 lines & ≤6KB, budget-enforced by CI
├── .claude-plugin/plugin.json     # the repo IS a Claude Code plugin ("af")
├── commands/                      # /af:init /af:spec /af:plan /af:build /af:done /af:groom /af:auto /af:retro
├── skills/                        # ≤8 thin skills routing to af CLI + workflow steps
├── agents/                        # critic.md, advocate.md, verifier.md (fresh-context subagents)
├── hooks/hooks.json               # exactly 2 hooks (SessionStart, PreToolUse)
├── bin/af + af_lib/               # single zero-dependency Python tool, ~2k LOC
├── product/                       # ★ the product layer — the #1 priority, dogfooded
│   ├── VISION.md                  # full value inventory (extraction B1)
│   ├── BACKLOG.md                 # ordered Queue (backlog items only) + Ideas/bug intake
│   ├── features/F-NNN-slug.md     # one feature = one file; NFR-NNN same format
│   ├── plans/F-NNN-plan.md        # reviewed plans, git-tracked
│   └── decisions/LOG.md           # append-only decisions; ADR-NNN.md for the significant
├── docs/                          # incl. ANTIPATTERNS.md (constitution appendix)
├── tests/                         # tests for af itself, owned by features
├── .githooks/pre-commit|pre-push  # ~15 lines each: thin mirror of CI fast checks
├── .github/workflows/ci.yml      # primary wall (checkout with fetch-depth: 0 — range gate needs history)
├── .github/workflows/auto.yml    # claude-code-action autonomous mode (Phase 4)
└── .claude/settings.json          # enables the local-path plugin → a teammate's clone is onboarded automatically
```

### Packaging & adoption (incl. brownfield)

- **Distribution, v1**: the plugin installs **from the GitHub repo** (marketplace later); the `af` checker is a zero-dependency Python file tree inside the plugin, and `af init` **vendors the pinned checker into the adopting repo** so hooks and CI run it with no network or package manager. No PyPI, no version-pinning machinery, no 3-way upgrade merges in v1 — upgrade = re-run `af init --upgrade`, which regenerates `ci.yml`/`.githooks`/vendored checker to `*.new` files and prints a diff instruction (never overwrites). PyPI packaging earns its way in when a second external adopter exists (promotion rule; dispositioned in B2, not dropped silently).
- **Adoption**: `claude plugin install` (from repo) → `/af:init` → `af init` scaffolds `product/`, installs hooks, drops `ci.yml`, appends ~5 lines to the project's CLAUDE.md, references the plugin in the project's `.claude/settings.json` (teammates get it on clone+trust), and **self-verifies activation** (probes that hooks fire and CI file exists; fails loudly on partial install — existence ≠ activation).
- **Brownfield**: `af init` on an existing codebase records a **baseline** (adoption commit) in `product/baseline.json`. Ownership checks apply only to files *added or modified after the baseline*; pre-existing unowned files are grandfathered. New features must own their files from the start. (No coverage-ratchet metric in v1 — advocate cut; the baseline alone is the load-bearing part.)

### Spec format — one feature, one Markdown file with YAML frontmatter

Drops the old schema's cruft (`status`+`lifecycle` duplication, scenarios, draft flags, per-assertion status). **Personas and platforms stay as optional PM-metadata fields** (the old failure was mandatory-but-unconsumed); plan review asks a persona-fit question, but no consumption *machinery* ships in v1 — it earns its way in via retro evidence. Prose = the PM half; frontmatter = the machine-checkable half. No FEATURES.md mirror, no separate acceptance files — `product/features/*.md` frontmatter IS the feature index.

```markdown
---
id: F-012                          # F-NNN feature | NFR-NNN cross-cutting constraint
title: Done gate
status: shipped                    # backlog | in-progress | shipped | retired
parent: null                       # epics = parent features (reuse parent, no new entity)
blocked: null                      # or "question for the human" — the HUMAN_NEEDED successor;
                                   #   af status surfaces these first; /af:auto skips blocked features
personas: [maintainer]             # optional
platforms: [macos, linux]          # optional
owns:
  code:  [af_lib/gate.py]          # globs; overlaps allowed, surfaced as info in af status only
  tests: [tests/test_gate.py]
  docs:  [docs/gates.md]
requirements:
  - id: R1
    must: "Commit touching owned code without touching owned tests/docs is blocked unless waived"
    test: "pytest tests/test_gate.py::test_blocks_stale_docs"   # ANY shell command; exit 0 = holds
  - id: R2
    must: "Init on an existing repo never blocks on pre-baseline files"
    manual: true                   # human-verified at /af:done; recorded in Acceptance review
---
## Why
<intent, context, links>

## Notes / decisions
- 2026-08-30 [decision] ...

## Acceptance review
<verifier subagent output at /af:done: verdict: match|mismatch, reviewed-sha, per-requirement notes>
```

- **`test:` is any shell command that must exit 0** — one generic adapter, inherently language-agnostic (`pytest …::node`, `npm test -- -t "…"`, `go test -run …` are all just values). No runner-adapter plumbing in v1.
- **Test checks are scoped by status** (fixes the TDD/backlog contradiction): `backlog` features may reference not-yet-existing tests (planning is exactly when requirements are written before code); `in-progress` features' tests must pass at `/af:done` and at merge-to-main; `shipped` features' tests must pass on every CI run (regression wall).
- **NFRs** = `NFR-NNN` files, same format, cross-cutting `owns`. **ADRs** = `product/decisions/ADR-NNN.md` promoted from LOG entries. **Bugs/feedback** = `BACKLOG.md ## Ideas` with `[bug]`/`[feedback]` tags (GitHub-issue intake deferred).
- **Shipped protection**: changing `requirements` of a `shipped` feature requires a `## Notes / decisions` entry in the same diff.
- **Retired semantics** (defined): the file stays (history); its `owns` are released (excluded from all gates — subsequently touched code needs a new owner, which is correct); its requirement tests may be deleted *in the retiring PR* (gate exempts them); retiring requires a decisions entry.
- **ID allocation**: `/af:spec` mints the next free ID from main (checking open PRs via `gh` when available); the gate has a duplicate-ID check so a rare parallel collision is caught at the second merge and fixed by mechanical rename.

### Monorepo support — areas, not machinery

Multi-project repos (mobile app, web app, backend, database, devops, infra) are handled by composition of mechanisms that already exist, plus one optional field:

- **`area:` frontmatter field** (optional free-form label: `mobile`, `backend`, `infra`, `common`, …). Feature files may be organized in `product/features/<area>/` subfolders — purely organizational; IDs stay unique repo-wide. `af status` and `/af:groom` group and filter by area, giving the product owner one portfolio view across all projects — a monorepo PM benefit, not a burden.
- **Per-project requirements** are just features whose `owns` globs live under that project's paths (`apps/mobile/**`); the done gate is path-based, so it already scopes correctly per project.
- **Common/shared requirements** are `NFR-NNN` files with `area: common` and cross-cutting `owns` globs spanning multiple projects (e.g., an API-contract NFR owning `backend/api/**` + `apps/*/src/api/**`); area-specific NFRs are equally valid.
- **Per-project test runners** need nothing new: `test:` is any shell command run from the repo root, so each area's requirements use their own toolchain (`pytest …`, `pnpm --filter webapp test …`, `./gradlew :app:test …`, `terraform validate`, …).
- **Gate performance at monorepo scale**: on PRs, the requirement-test wall runs tests of features whose `owns` intersect the diff plus all `common` NFRs; the full shipped-regression sweep runs on merge-to-main/nightly. Deterministic scoping, no affected-graph machinery.

### Feature lifecycle — 4 states, main is the source of truth

`backlog → in-progress → shipped → retired`, with `backlog → shipped` in a single PR explicitly allowed (small features never occupy WIP on main). Workflow position is **derived from artifacts** — `af status` shows planned / plan-approved (plan file with `## Review`) / building (in-progress on a branch) / **awaiting human** (`blocked:` set) / awaiting merge (PR open) — without any of it being stored state.

Race-safety rules (deterministic, cheap):
- A PR may change `status:` **only for features whose owned files that PR touches** — no drive-by flips.
- WIP limit: **configurable `wip_limit` (default 2), evaluated against main** — not a hard-coded one-feature rule that would serialize a team; multi-PR features and parallel developers fit within the limit, and raising it is a one-line config change visible in the diff. (`/af:auto` parallelism details live in Phase 4's mini-plan.)

Status changes ride inside feature PRs — the `chore(state)` commit class does not exist in v6.

### Backlog — conflict-tolerant by design

`product/BACKLOG.md`: ordered `## Queue` listing **backlog-status features only**, plus `## Ideas` intake. **Feature PRs never edit BACKLOG.md** — the gate ignores queue entries whose feature is no longer `backlog`, and `/af:groom` sweeps stale entries in its own commits. This kills the every-PR-conflicts-with-every-PR failure; queue order only ever changes in groom commits. `/af:build` with no argument takes the top non-stale entry.

### Requirements elicitation — `/af:spec` (the PM front door)

The missing front half of the loop: `/af:spec "idea"` or `/af:spec F-NNN` runs an interview-style flow (goal → users/personas → acceptance-shaped requirements → owns skeleton → open questions into `blocked:`), creating or evolving the feature file; `[Discovered]` markers during implementation feed back through it. This is the successor to the old `writing-specs` skill and where "detailed requirements" actually get made.

### Docs/tests sync — the done gate (deterministic, diff-based)

`af check --gate <range>`, run by CI on the PR range to main. Local pre-push runs **fast checks only** (schema, dead-refs scoped by status, invariants) so red-test TDD states can be pushed to WIP branches; the full wall fires where it matters — merging to main.
1. For each feature whose `owns.code` intersects the diff: `owns.tests` AND `owns.docs` must also intersect, or a waiver applies. Pure renames/moves (git rename detection) exempt. Retiring-PR exemption per retired semantics.
2. **Reverse check, both directions** (post-baseline): new/changed code owned by no feature → blocked; unowned tests/docs → blocked in `--strict` (CI).
3. `requirements` change on a `shipped` feature → decisions entry in same diff.
4. Requirement tests: shipped features' tests pass on every run; a PR flipping a feature to `shipped` must have all that feature's tests passing and an `## Acceptance review` with `verdict: match` at the PR head SHA.
5. Status-flip rule, `wip_limit`, duplicate-ID check.

**Waivers**: commit trailers only (`Sync-Waived: F-012 docs: <reason>`) — one channel, pure-git, works offline and in CI identically; a single `Sync-Waived: refactor: <reason>` may cover a cross-cutting change. `/af:retro` counts waivers from history; if squash-merge demonstrably eats trailers in practice, PR-body parsing is the named re-entry path. Cheap to grant, impossible to grant silently. Any internal exception in `af check` exits 1 (fail-closed). `af status` (the dashboard, not a gate) fails **soft** — a corrupted frontmatter file after a bad merge is reported as "1 file unparseable: <path>", never a bricked dashboard.

**Honest limit (stated, not hidden):** the gate proves linkage, co-change, and verdict-consumption — not content truth. Content truth is owned by the verifier pass, plan review, and human merge review; `/af:retro` audits shipped features for spec↔reality drift on a cadence. There are no advisory *gates*; informational signals (glob overlap, batch-size, ratchet-style stats) live only in `af status`.

### Enforcement — three walls, all running the same checker

| Wall | Runs | Why |
|---|---|---|
| **CI (primary truth)** | `af check --all --strict` + full test suite + done gate on PR range + budget checks; required status check on protected main; `fetch-depth: 0` | Out-of-session, un-bypassable — holds even on a fresh clone with no local hooks |
| **Local git hooks (thin mirror)** | pre-commit + pre-push: `af check --fast --changed` (<2s; schema, refs, invariants — not full tests) | Fast feedback without blocking TDD branch pushes; same code path as CI |
| **Claude Code hooks (exactly 2)** | SessionStart: inject `af status` dashboard via the hook's context-injection output (`additionalContext`); includes wiring probe. *Mechanism verified in a Phase 3 spike; named fallback: CLAUDE.md line "run `af status` before any work".* PreToolUse(Bash): a small script reading `tool_input.command` that denies `--no-verify`, force-push to main, and hooksPath/`.githooks` tampering, with exact-match allowlist for `git config core.hooksPath .githooks` | SessionStart replaces STATUS.md churn and closes the fresh-clone gap; PreToolUse raises casual-bypass cost; CI catches whatever slips |

Absent by design: Stop hooks, UserPromptSubmit routing, PostToolUse bookkeeping, sentinels, advisory gates.

**Why no Stop hook** (user-confirmed): it guards the wrong boundary — sessions aren't work units; nothing must happen at session end because state is derived and unlanded work sits safely on a branch. The moments that matter (commit/push/merge) have deterministic walls; interrupted sessions are recovered by the next SessionStart dashboard (pull safety net). The old repo's Stop.sh was active during its flagship close-out failure. If dogfooding shows sessions repeatedly abandoning unchecked work, the promotion rule adds one via the governed budget-raise path.

### How work is fed to LLMs — small batches, essential context (first-class design rule)

- **Frontmatter-first specs**: an agent learns a feature from ~15 lines before deciding whether to read prose.
- **Per-task context assembly**: `/af:build F-NNN` loads the feature file, its plan, its `owns` files, VISION, ANTIPATTERNS — nothing else. `af status` replaces exploratory reads.
- **Fresh subagents per unit**: one per feature implementation, per critic/advocate run, per verifier pass; results return as files, not conversation state. Subagents are invoked **explicitly by name from skill instructions via the agent-spawning tool** (platform-verified pattern); the verifier leaves file evidence, so a skipped invocation is detectable.
- **Small batches enforced**: `wip_limit` on main, 5–10 files per commit (info in `af status`; blocking in the gate at 2× the limit), max 2 review rounds, max 3 verify-fix iterations. Oversized work is re-planned into child features (`parent:`).
- **Skills stay thin**: a skill tells the agent the next step and which command computes the answer; it never inlines knowledge a file or command can provide JIT.

### Plan review — dialectical panel via native subagents

`/af:plan F-NNN`: draft (plan mode when interactive; skill-driven inline when headless — plan mode is interactive-only, platform-verified) → save to `product/plans/` → spawn critic + advocate in parallel (fresh context; plan + feature file + VISION + ANTIPATTERNS) → synthesize under the rule *"accept findings, reject the critic's fixes by default; every revision states which findings were accepted and preserves original intent"* → `## Review` section with findings-disposition table. Max 2 rounds; optional `--panel <personas>`. Self-attestation of `## Review` remains accepted residual trust (mitigations: verifier cross-check, human merge review; promotion rule escalates to CI-run panel only if abuse is observed).

### Automatic modes & verification loops — platform-native, no custom engine

- **Verify-and-fix loop**: `/af:build`/`/af:done` end with `af check` + tests → on red, spawn fix subagent from verifier output → re-run → max 3 iterations, then stop and report. Zero custom code.
- **Local autonomous mode**: `/af:auto N` loops the Queue: spec-check → plan → panel → implement in a fresh subagent (own branch/worktree) → verify-fix → PR; skips `blocked:` features and surfaces them. Human merges.
- **CI autonomous mode** (Phase 4, own mini-plan): `auto.yml` with claude-code-action (platform-verified: plugin skills invokable via `claude -p "/af:build F-012"`, permission allowlists via `claude_args`, `--max-turns` budgets) — label-driven or cron on Queue top → headless build → PR. Must design: runner permission allowlist (never blanket skip), token/turn/wall-clock budgets, failure reporting as PR comment, parallel-PR semantics.

### Session continuity & knowledge-in-git

- **No STATUS.md, no session log.** `af status` derives everything live: features by status and derived workflow position, **blocked-on-human items first**, Queue top, failing checks, unwired hooks. Injected at SessionStart. Derived state can't go stale and generates zero commits.
- **Journal → decisions only**: `product/decisions/LOG.md`, append-only, committed with the work; ADR-NNN.md for the significant.
- **All agent-instructing knowledge committed**: CLAUDE.md, ANTIPATTERNS.md, skills, agents — team-visible on every machine. Corrections land in committed files via normal PR. Promotion rule operationalized as `/af:retro`: waivers/skips 3+ times → proposal to become an `af check` rule; too-noisy gates get fixed or deleted.

### Token economics

Survives as architecture, not tooling: ≤60-line CLAUDE.md, JIT skills, fresh subagents, frontmatter-first specs, compact derived dashboard, LLM-optimized file formats. Custom intel/quota/ledger subsystems dropped; native statusline config only.

**Session hygiene, operationalized** (framework does what it can; `docs/SESSION_HYGIENE.md` documents the rest):
- Fresh context per task is the workflow's default shape; `/af:build` on a new feature recommends `/clear` when prior-task context is detected (SessionStart makes starting fresh cheap).
- **`af` is quiet by default**: terse structured output, `--verbose` opt-in; noisy commands (test runners) run in subagents or with quiet flags so logs never accrete in the main conversation. Gate failures print the failing check + fix command, nothing else.
- Context stays auditable: `/context` in a fresh session shows near-zero framework overhead (skill descriptions only — platform-verified); Phase 3 acceptance check.
- Skills instruct @-mentioning / passing exact file paths so context arrives with the message, not via Read roundtrips.
- Documented habits: set `/model` and `/effort` up front (mid-session changes bust the prompt cache); `/compact` before stepping away (caches expire — 1h subscription, 5min API).

---

## Extraction manifest (read-only work in the OLD repo)

| # | Output (new repo) | Sources (old repo) | Method |
|---|---|---|---|
| B1 | `product/VISION.md` (≤2 pages) | `.agentic/lib/PRINCIPLES.md` (all 13 + KISS), `.agentic/OVERVIEW.md`, `docs/CAPABILITY_SPEC.md`, ADR-002, sweep `.agentic/CONTRIBUTIONS.md` | Full value inventory below; drop only D7 (multi-tool parity) |
| B2 | `docs/CAPABILITIES.md` disposition table | `docs/CAPABILITY_SPEC.md` (15 capabilities), FEATURES.md, 46 contracts, **explicitly: `spec/NFR.md`, both ADR dirs, `ISSUES.md`, `FEEDBACK_LOG.md`, `HUMAN_NEEDED.md` (→ `blocked:` field), `UPGRADING.md` (→ deferred PyPI/upgrade machinery), epics/decomposition (→ `parent:`)** | Each capability → **keep** / **native** / **drop/defer** with the v6 home or re-entry path named. Nothing dropped silently; seeds the v6 backlog |
| B3 | `docs/ANTIPATTERNS.md` (~1 page) | `docs/KEY_INSIGHTS.md`, `.agentic/spec/LESSONS.md`, **`.agentic/journal/lessons/` (L-0001…L-0004 incl. instruction-bloat and plan-review-model-selection), `.agentic/conventions.md`**, v5 worked/failed lists | Hard rules: no advisory gates, no fail-open, no sentinels/mirrors, no local session state, hooks budget = 2, "more instructions" is never the fix, findings≠fixes, existence≠activation, silence is permission, review-fix accretion kills frameworks |
| B4 | ~12–18 feature-file seeds | 46 contracts filtered through B2's keep column | Manual rewrite, not conversion: carry description + requirement *intent*; discard lifecycle/scenarios/old `verify:` greps. All start `status: backlog`, empty `owns` |
| B5 | `BACKLOG.md` Ideas entries | `.agentic/TODO.md`, `BACKLOG.json` | Carry ~5 standalone items (T-0029 spec-clarification taxonomy, T-0040 post-PR auto-review, T-0062 verification meta-loop, T-0092 reviewer personas, T-0088's init-verifies-wiring lesson). Everything else dies with the old repo |

Rule: **prose distillation only — no code copied.** Old repo is never a dependency.

### Full value inventory for VISION.md (verified against PRINCIPLES.md v0.77 + OVERVIEW.md)

Beyond the three headline foundations (**developer-friendly experience**, **sustainable quality**, **token & context economics**):

- **KISS meta-principle** — "simpler frameworks get followed, complex ones get ignored."
- **Human–agent partnership** — humans define WHAT, agents HOW; specs readable/editable by both; **shipped ≠ accepted**; agents escalate uncertainty (`blocked:` field); make human review efficient, never eliminate it.
- **Deterministic enforcement + promotion rule** — exit codes, not hope; hard gates for hard rules; a rule skipped 3+ times is misclassified → promote it.
- **Durable artifacts / zero-token human access** — project truth in plain files humans can `cat`; git is the memory.
- **Small batch + acceptance-driven** — one feature at a time within `wip_limit`, 5–10 files per commit; criteria before code but **starting rough is OK** (2–3 bullets valid; specs evolve with `[Discovered]`; human verifies the evolved spec).
- **Living documentation** — same-commit rule; one authoritative location per topic; **accurate > complete**.
- **Anti-hallucination** — never fabricate APIs/behavior; "I don't know" encouraged.
- **No auto-commits without approval (conditional)** — interactive = human approval; autonomous = adversarial critic review of every diff.
- **Check before creating** — search before adding files/tests/docs/utilities.
- **Convention over configuration** — sensible defaults; adoption without a 50-page manual.
- **LLM-optimized file formats** — frontmatter for discovery, consistent field patterns, tables over prose for lookup.
- **Intelligence as core value** — domain knowledge surfaced at the right workflow moment (post-v1: `docs/knowledge/` owned by features, loaded JIT; the 21-file system NOT ported wholesale).
- **Involvement-mode spectrum** (ADR-002) — Tech Lead / Product Visionary / Fully Autonomous as init presets on one settings spectrum.
- **Upgrades preserve customizations** — regenerate-to-`.new` + diff, never overwrite; project-local state strictly under `product/` and `.claude/settings.json`.
- **Dogfooding** — the framework manages its own development from the first commit.
- **Green coding** — one line inside token economics (token efficiency IS the green practice).

## Execution protocol — repo transition & small-batch bootstrapping

### Switching repos (and Claude sessions)

1. **Phase 0 runs from THIS session/repo** (it holds the exploration context and read access to the old repo): create `~/code/agentic-af-for-claude`, `git init` + `gh repo create` (private), write the extraction artifacts (B1–B5), the new CLAUDE.md, the `product/` scaffold, and **this plan** into `product/plans/2026-08-founding-plan.md` — the founding plan lives in the new repo's git, per "knowledge in git".
2. **Close the old repo**: one final commit adding an ARCHIVED banner to its README (pointing at the new repo) + a closing JOURNAL entry. Nothing else changes there, ever.
3. **All later phases run in fresh Claude sessions started in the new repo** (`cd ~/code/agentic-af-for-claude && claude`). This matters: a new session there loads only the new ≤60-line CLAUDE.md — none of the old repo's instruction sprawl ever enters context again. This session's old-repo CLAUDE.md rules (ag workflow etc.) do not apply to the new repo.
4. If an extraction gap is found later, a read-only subagent reads the old repo by absolute path — the old repo never becomes a dependency and its instructions are never loaded.

### Small batches from basics — the bootstrapping ladder (anti-"built a lot, nothing worked")

The old repo's failure mode was building capabilities that were never exercised in reality (inert hook layer while component tests passed; brownfield pipeline never used; coordination never battle-tested). Three rules prevent the repeat:

1. **Self-hosting ratchets up phase by phase — the framework must eat what it just cooked before building more.** After Phase 1, *every* commit to the framework repo passes through `af check` in CI (the wall guards its own construction). After Phase 2, the framework's own features flow through the done gate and status flips. After Phase 3, framework development itself uses `/af:spec` → `/af:plan` → `/af:build` → `/af:done`. Each phase's machinery is validated by being the mandatory path for the next phase's work — not by unit tests alone.
2. **One feature = one PR, from F-001 on.** Every phase decomposes into feature files (F-001 spec format, F-002 frontmatter validation, F-003 CI wall, …), each shipped by its own small PR with its tests and docs, within `wip_limit`. No wave-sized branches, no "Phase 2 PR". The proofs listed per phase are *acceptance requirements in those feature files*, so skipping them is structurally visible.
3. **Reality check is the phase gate.** A phase is done only when its proof ran against reality (CI actually went red on a lying spec; a real brownfield monorepo actually adopted; the bot actually shipped a feature) — existence ≠ activation, tested at every rung. If a proof fails, no new construction until it passes; `/af:retro` at each phase boundary deletes anything built but unused.

## Build phases (each ends dogfooded & green)

- **Phase 0 — Constitution & extraction** (0 LOC): repo init, CLAUDE.md with budgets *as text* (CI enforcement lands in Phase 1), B1–B5 artifacts, `product/` scaffold, F-001 "Feature spec format" written in its own format. Branch protection deferred until the first CI check exists. Final step: archive the old repo (README banner + closing JOURNAL entry; nothing else).
- **Phase 1 — `af check` core + CI wall** (~900 LOC): frontmatter validation, status-scoped ref/test checks (generic command adapter), backlog invariants, baseline, duplicate-ID check, `--fast/--changed/--all`; `ci.yml` (fetch-depth: 0) incl. budget checks (pinned semantics: CLAUDE.md ≤60 lines AND ≤6KB; custom LOC = cloc over `bin/ af_lib/ .githooks/` excl. tests); required check + branch protection ON at end of phase. Proof: CI goes red when F-001's own spec lies.
- **Phase 2 — Done gate + status + hooks** (~800 LOC, slimmed by advocate cuts): diff-based gate with trailer waivers + rename/retire exemptions + status-flip and wip_limit rules, shipped-requirements protection, acceptance-review verdict + head-SHA consumption, `af status` (fail-soft; derived positions; blocked-first), `.githooks` mirror, the 2 Claude hooks, `af init` with baseline + vendoring + self-verified wiring.
- **Phase 3 — Plugin & workflows** (~100 LOC + Markdown/config): plugin.json (installable from the GitHub repo), 8 commands, ≤8 skills, critic/advocate/verifier agents, `/af:spec` interview flow, `/af:plan` panel, `/af:done` acceptance-review pass; **SessionStart context-injection spike** (fallback: CLAUDE.md instruction). Proof: greenfield scratch project AND brownfield adoption (baseline grandfathering verified), each shipping one feature through the full path; `/context` shows near-zero framework overhead.
- **Phase 4 — Autonomy** (own mini-plan when reached; ~300–500 LOC + workflow YAML): verify-fix loop pattern, `/af:auto` (incl. parallel-PR semantics), `auto.yml` with explicit runner permissions, budgets, failure reporting. Proof: one real backlog feature shipped end-to-end by the bot, merged by human.
- **Phase 5 — Hardening & v1.0** (net-negative LOC): `/af:retro`, deletion pass of anything unused since Phase 2, budget audit, tag v1.0 at ≤20 features.

## Multi-agent review record

### Round 1 — Critic (15 findings, all accepted; fixes initially all woven in)
Co-change ≠ content match → mechanical/review split + verifier; brownfield → baseline; weak test evidence → status-scoped pass requirement; distribution → (revised in round 2); PreToolUse self-block → allowlist; branch races → main-is-truth + flip-own-features; self-attested Review → accepted residual; refactor waivers → rename exemption + range waiver; unowned-code hole → closed; NFR/ADR/feedback/epics → homes added; squash waivers → (revised in round 2); headless hand-waving → Phase 4 mini-plan; Phase 0 sequencing → fixed; budget gaming → semantics pinned; glob overlap → info-only.

### Round 2 — panel (Critic ∥ Advocate ∥ Platform reviewer), synthesized per "accept findings, judge fixes"

**Advocate** (verdict: qualified yes; caught round 1 accepting all critic *fixes* wholesale — the accretion pattern that killed the old framework). Cuts applied: PyPI/pinning/3-way-upgrade **deferred** (vendored checker instead); waiver channels reduced to trailers only, no waiver taxonomy; coverage ratchet **cut** (baseline kept); persona/platform consumption machinery **cut** (fields kept); stale-manual-verification tracking **cut** (verifier re-checks at `/af:done`); test adapters reduced to one generic command; parallel-PR reasoning moved to Phase 4. Load-bearing set explicitly protected: reverse ownership check, CI-primary fail-closed walls, 2 hooks + wiring probe, verifier at `/af:done`, derived state, CI-enforced budgets + promotion rule, dialectical panel.

**Critic round 2** (12 findings): team-deadlocking one-in-progress invariant → **configurable `wip_limit` (default 2) + single-PR backlog→shipped allowed**; tests-always-pass blocks TDD/backlog → **status-scoped test checks + fast-only checks on branch pushes, full wall at merge-to-main**; advisory verifier verdict → **gate consumes `verdict: match` + head-SHA binding** (also fixes stale-review-after-review-fixes); BACKLOG.md conflict magnet → **queue lists backlog-only, feature PRs never edit it, groom sweeps stale entries**; no elicitation command → **`/af:spec` added** (budget raised to ≤12 commands, recorded); no human-escalation channel → **`blocked:` frontmatter field, surfaced first in `af status`, skipped by `/af:auto`**; retired semantics → **defined** (owns released, tests deletable in retiring PR, decisions entry required); plugin distribution channel → **named** (GitHub repo; settings.json onboards teammates); `af status` fail-soft → **adopted** (gates stay fail-closed); extraction gaps → **`journal/lessons/` + `conventions.md` added to B3**; 3-way upgrade merge → **replaced with regenerate-to-`.new` + diff**; CI history → **`fetch-depth: 0` pinned**; duplicate-ID gate check added.

**Platform reviewer**: confirmed plugin bundling (commands+skills+agents+hooks, local-path load, `/af:build $ARGUMENTS` syntax), PreToolUse deny via script parsing `tool_input.command`, headless plugin-skill invocation + claude-code-action budgets/allowlists, plan mode interactive-only (design already assumes), near-zero JIT context overhead (Phase 3 acceptance check kept). Two flags adjudicated: SessionStart context injection is supported via the hook's context output — kept, with a Phase 3 spike + named fallback; subagent spawning from skills is done by explicit named invocation via the agent tool — kept, with file-evidence detectability noted.

## Risks and guards

1. **Re-anchoring on "more hooks/instructions"**: budgets are CI-enforced blocking checks — CLAUDE.md ≤60 lines/≤6KB, Claude hooks ≤2, skills ≤8, commands ≤12, custom LOC ≤3,000 (pinned cloc scope), ≤20 features at v1.0. Raising a budget = ci.yml edit + decisions LOG entry. ANTIPATTERNS.md loaded into every critic/advocate run.
2. **Review-fix accretion** (observed happening to this plan): synthesis rule is mandatory — accept findings, judge fixes; every accepted fix must name what it replaces or defers.
3. **Deletion-phase-never-runs** (killed v5): every plan template has a mandatory "What this deletes" section; Phase 5 deletion pass is a tracked feature; `/af:retro` at each phase boundary.
4. **Fail-open regression**: `af check` has a test asserting internal exceptions exit nonzero; hooks `set -euo pipefail`; CI holds even if local hooks rot. (`af status` alone is fail-soft — it's a dashboard, not a gate.)
5. **Porting temptation**: extraction permits Markdown distillation only; any "just copy X" goes through a feature file.
6. **Waiver abuse**: cheap but counted; 3+ waivers of one check → `/af:retro` flags for redesign.
7. **Wiring theater**: `af init` self-verifies activation; SessionStart probes wiring; Phase 3 acceptance = real greenfield + brownfield adoptions.

## Verification

- **Phase 0**: extraction artifacts reviewed by the user; F-001 parses under the schema it describes; B2 has a named disposition for every old capability (incl. NFR/ADR/feedback/epics/upgrade/HUMAN_NEEDED).
- **Phase 1**: unit tests for `af check`; negative tests — lying spec (dead refs on non-backlog features, missing owned file, unowned new code, duplicate ID) turns CI red; internal-exception-exits-nonzero test; backlog-status feature with unwritten tests stays green.
- **Phase 2**: end-to-end gate tests — code-without-tests/docs blocked at merge; trailer waiver unblocks and is surfaced; rename + retire exemptions work; status-flip and wip_limit rules hold; shipped flip without `verdict: match` at head SHA blocked; TDD red push to WIP branch succeeds; corrupted frontmatter degrades `af status` gracefully; `--no-verify`/hooksPath tampering blocked or caught by CI.
- **Phase 3**: greenfield AND brownfield adoptions via plugin install + `/af:init` — the brownfield target is a **monorepo** (multiple projects + a `common` NFR spanning two of them, per-area test commands verified); each ships one feature through `/af:spec` → plan-review → build → done gate → acceptance review; zero `chore(state)`-style commits; `/context` near-zero overhead; SessionStart injection spike passes or fallback documented.
- **Phase 4**: label-driven CI run produces a PR passing the same walls within its budgets.
- Continuous: budget checks green; `af status` matches reality after every merge; `/af:retro` at phase boundaries.
