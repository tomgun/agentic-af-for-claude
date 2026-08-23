---
title: Capability Disposition — old framework → v6 rebuild
source: /Users/tomas/code/agentic-framework (read-only)
rule: nothing dropped silently — every capability is keep / native / drop / defer with a v6 home or re-entry path
legend:
  keep: rebuilt as a first-class v6 feature
  native: the need is met by Claude Code / git / GitHub primitives or by v6's simpler design — no dedicated feature
  drop: intentionally removed; re-entry path named
  defer: not in v1; named re-entry trigger
  "★": row seeds a v1 feature file in product/features/
counts:
  capability_spec: 15
  features_md: 46 (42 F-* incl. 3 deprecated + 4 DEV-*)
  extras: 16
---

# Capability Disposition Table

## 1. CAPABILITY_SPEC.md — the 15 required capabilities

| # | Old capability | Disposition | v6 home or re-entry path | Note |
|---|----------------|-------------|--------------------------|------|
| 1 | Session Continuity | native ★ | SessionStart dashboard hook + `af status` (derived state) | No STATUS.md/journal churn — state is computed, not maintained |
| 2 | Spec-Driven Development | keep ★ | product/features/*.md frontmatter + `requirements[]` (must + test-shell-command \| manual:true) | One feature = one file; "done" = requirements verified |
| 3 | Atomic Delivery | keep ★ | Done gate: diff-based co-change on `owns.code/tests/docs` globs, trailer waivers | Runs on PR range in CI |
| 4 | Autonomy Profiles | native | Involvement = which commands you run: manual /af:build vs /af:auto vs claude-code-action CI mode | No profile presets/settings matrix; spectrum survives, config doesn't |
| 5 | Configurable Review Points | drop | Fixed points: critic/advocate at /af:plan, verifier at /af:done, human merges PR. Re-entry: plugin config if a second adopter needs knobs | Config matrix (human/agent/skip per checkpoint) removed |
| 6 | Ordered Backlog | keep ★ | BACKLOG.md Queue + Ideas; /af:groom | Queue = committed order, Ideas = capture |
| 7 | Adversarial Plan Review | keep ★ | critic + advocate subagents in /af:plan | Fresh-context review preserved; CI-run review panel deferred |
| 8 | Spec Contracts & Migration | keep ★ | Shipped-requirement protection in `af check` + CI wall; acceptance-review verdict+SHA consumption | Edit to shipped requirement fails check unless reviewed |
| 9 | Autonomous Workflows | keep ★ | /af:auto local; claude-code-action CI mode (Phase 4) | Skill-driven, respects same gates |
| 10 | Context Efficiency | native | Subagents (fresh context), ≤8 skills (just-in-time), derived state (nothing to re-read) | Token-efficient state scripts obsolete — no state files to edit |
| 11 | Multi-Agent Safety | native | git worktrees + Claude Code native subagents | Custom coordination (AGENTS.json, collision detection) dropped |
| 12 | Quality Gates | keep ★ | CI primary: `af check --all --strict` + tests + done gate + budget checks; thin local git hooks (fast checks) | Enforcement moves from 8-layer stack to CI-as-wall |
| 13 | Documentation Co-Evolution | keep | Done gate co-change on `owns.docs` + reverse ownership check | Drift detection becomes structural, not heuristic |
| 14 | Idea-to-Ship Pipeline | keep | Command spine: /af:init → /af:spec → /af:plan → /af:build → /af:done → /af:groom | Each stage still has clear input/output |
| 15 | Project Kickoff | keep ★ | /af:init (adoption + baseline) + /af:spec elicitation into feature files + BACKLOG Queue | Vision → features → ordered backlog, review before commit |

## 2. FEATURES.md — 42 features + DEV-* (grouped by category)

### Core Workflow

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-001 Project Initialization & Profiles | keep ★ | /af:init + `af init` (vendored checker, baseline); no profiles | Adoption + baseline generation is a v1 feature |
| F-002 Spec-Driven Development | keep ★ | product/features/*.md spec format; /af:spec elicitation | ★ covers both spec format and elicitation feature files |
| F-003 Feature Tracking & Lifecycle | keep | `status:` frontmatter (backlog\|in-progress\|shipped\|retired), validated by `af check` | Gated state machine dropped; checker validates instead |
| F-004 Plan & Design Review | keep ★ | critic/advocate agents in /af:plan | DRAFT/APPROVED plan files dropped; verdict lives in session/PR |
| F-005 Feature Hierarchy & Decomposition | native | `parent:` frontmatter field; /af:groom breaks epics down | `ag decompose` command dropped |
| F-006 Backlog & Work Queue | keep ★ | BACKLOG.md Queue+Ideas + /af:groom | BACKLOG.json → human-readable markdown |
| F-031 Spec Overhaul — YAML Contracts | native | Markdown frontmatter `requirements[]` replaces contract YAMLs | Machine-verifiable via test-shell-command; user_input channel dropped |
| F-032 Plan-Derived Work Items | drop | Re-entry: /af:plan output feeds BACKLOG Queue entries manually | Auto work-item extraction removed |
| F-043 Persona & Platform Dimensions | defer | `personas:`/`platforms:` optional frontmatter kept; consumption machinery deferred (named re-entry in v6 deferred list) | Fields survive, generators/coverage don't |

### Quality

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-008 Code Quality Standards (21-file knowledge system, skills marketplace) | defer | Post-v1 docs/knowledge/ (named re-entry: quality-knowledge system) | Marketplace integration dropped with it |
| F-009 Pre-Commit Quality Gates | keep ★ | CI primary (`af check --all --strict` + tests) + thin local git hooks (fast checks only) | 16-check bash hook retired; CI is the wall |
| F-010 Issue & Feedback Tracking | native | BACKLOG.md Ideas with `[bug]` / `[feedback]` tags | ISSUES.md + FEEDBACK_LOG.md files retired |
| F-011 Architecture Decision Records | keep | product/decisions/ADR-NNN.md + append-only decisions/LOG.md | Same idea, fixed home |
| F-012 Documentation Drift & Lifecycle | keep ★ | Done gate diff-based co-change + reverse ownership check + trailer waivers | drift.sh/docs.sh registry replaced by `owns.*` globs |
| F-013 Non-Functional Requirements | keep | NFR-NNN files in product/features/, same frontmatter format | `ag nfr discover` dropped; re-entry: /af:groom prompt |
| F-014 Review Checkpoint Framework | drop | Fixed review points (see cap #5). Re-entry: plugin config if demanded | human/critical_agent/skip matrix removed |

### Design Principles / Session / Recovery

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-007 Development Constraints & Principles | native | Encoded in skills + CI budget checks (batch size etc.) | Structural principle-tests dropped |
| F-015 Session Management | native ★ | SessionStart dashboard hook + `af status` | Context packs, TODO capture, wiring detection all subsumed |
| F-016 Crash Recovery & Work Tracking | native | git status/worktrees + `af status` surface WIP | AGENTS.json intent journal dropped |

### Multi-Agent

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-017 Multi-Agent Coordination | native | git worktrees + native subagents | Custom collision detection/lock-free protocol DROPPED |
| F-018 Coordination Server (HTTP JSON-RPC) | drop | Re-entry: MCP server if real multi-repo/remote-agent demand appears | Native orchestration covers single-repo case |
| F-037 MCP Coordination Server (deprecated) | drop | Same re-entry as F-018 | Was already folded into F-018 |
| F-038 Multi-Repo Umbrella (deprecated) | defer | `area:` frontmatter for monorepos now; true multi-repo re-enters with second adopter | Cross-repo backlog dropped |

### Tooling / Architecture

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-019 Token & Resource Efficiency | native | Derived state = no state-file edits to optimize; intel/token-ledger → native statusline only (deferred) | journal.sh/status.sh script family retired |
| F-020 Framework Upgrade & Versioning | keep | `af init --upgrade` regenerates to `.new` files for diff-and-adopt; PyPI packaging deferred (second adopter) | Replaces upgrade.sh + .upgrade_pending marker |
| F-021 Cross-Platform Compatibility | keep | Zero-dep Python checker `af` — portable by construction | Bash-portability problem dissolves |
| F-022 Framework Architecture & Paths | native | Plugin layout + vendored `af` in adopting repo | Dual-location path resolver unnecessary |
| F-023 Hook-Based Enforcement | keep ★ | Exactly 2 hooks: SessionStart dashboard + PreToolUse(Bash) git-tamper deny | Stop hook deferred (re-entry: promotion rule); integrity baseline replaced by CI-as-wall |
| F-036 Workflow Definition File (workflow.yaml) | drop | Workflow = command spine + gates; no state machine to declare. Re-entry: none foreseen | Data-driven transitions removed with the state machine |

### Git Workflow

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-024 Git Workflow & PR Management | native | Done gate on PR range in CI; `blocked:` frontmatter replaces HUMAN_NEEDED PR tracking | gh-native flow, no `ag merge` wrapper |
| F-035 Protected Main Branch Support | native | CI-primary enforcement assumes PR-only flow by design | Special-casing no longer needed |

### Agent System / Developer Experience

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-025 Agent System & Instructions | native ★ | Claude Code plugin (8 commands, ≤8 skills, 3 agents) — plugin packaging is a v1 feature | Multi-tool (Cursor/Copilot/Codex) support DROPPED; three-layer instruction architecture subsumed |
| F-026 Developer Documentation | keep | Plugin README + docs/, slimmed | Docs-are-code rule enforced by done gate |
| F-027 Emergency Quick Reference | drop | `af status` + plain git recover most scenarios. Re-entry: doc page if incidents recur | EMERGENCY.md retired |
| F-028 User Extensions & Customization | defer | Adopting repos own their CI + can extend checks there. Re-entry: plugin config post-v1 | Component registry dropped |
| F-033 Project-Specific Customization Layer | defer | Same as F-028 | .agentic/local/ overrides + auto-sync dropped |

### Autonomous

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-029 Autonomous Formal Profile | keep ★ | /af:auto (local) + claude-code-action CI mode (Phase 4) — the v1 autonomy feature | Profile → command; human still merges |
| F-030 Autonomous Execution Engine (VerifyLoop) | keep ★ | Verify-fix loop, max 3 iterations, skill-driven | Epic-level execution via parent: + /af:groom |
| F-039 Full Autonomous Scheduling (deprecated) | drop | Re-entry: CI cron on claude-code-action | Capacity-based assignment removed |

### Deployment / Intelligence / Catalog

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| F-040 App Store Publishing (`ag publish`) | defer | BACKLOG.md Ideas entry; re-entry when a mobile adopter needs it | Never shipped in old framework either |
| F-041 Intelligence Engine (patterns, anatomy, token ledger, project memory) | defer | Token/quota reporting → native statusline only; rest re-enters with post-v1 quality-knowledge system | Largest deliberate cut — hook-injected intelligence dropped |
| F-042 Universal Capability Catalog | native | product/features/ IS the catalog; `af status` reports counts | No FEATURES.md/OVERVIEW.md dual-mode |

### Dev Infrastructure (DEV-*)

| Old feature | Disposition | v6 home or re-entry path | Note |
|-------------|-------------|--------------------------|------|
| DEV-001 Framework Dev Infrastructure (meta) | drop | v6 repo organizes its own work via its own BACKLOG.md | Organizational container, nothing to port |
| DEV-002 Testing Infrastructure (validate_framework, LLM tests, QA registry) | keep ★ | v6 repo tests + `af check` self-test + CI wall (part of checker+CI v1 feature) | LLM behavioral tests dropped; plugin eval as re-entry |
| DEV-003 Instruction File Integrity (11-location sync, dogfood drift) | native | Single plugin source of truth — nothing to keep in sync | The problem is deleted, not solved |
| DEV-004 Complexity Tier Experiments (research) | drop | Research concluded; findings already inform v6 design | Time-bounded by definition |

## 3. Named extras

| Old capability | Disposition | v6 home or re-entry path | Note |
|----------------|-------------|--------------------------|------|
| NFR.md (cross-cutting requirements) | keep | NFR-NNN files in product/features/, same frontmatter format | One file per NFR, checkable requirements |
| ADRs (.agentic/spec/adr/, 2 existing) | keep | product/decisions/ADR-NNN.md | Port the 2 old ADRs' relevant content on adoption |
| Decision log (JOURNAL `--decision`, CONTRIBUTIONS.md) | native | decisions/LOG.md append-only | grep-able decision trail preserved |
| STATUS.md / JOURNAL.md state files | native ★ | `af status` derived state + SessionStart dashboard | State-file churn eliminated by design |
| ISSUES.md | native | BACKLOG.md Ideas tagged `[bug]` | Open items migrate on adoption |
| FEEDBACK_LOG.md | native | BACKLOG.md Ideas tagged `[feedback]` | Classification/routing script dropped |
| HUMAN_NEEDED.md | native | `blocked:` frontmatter field on the feature file | Blockers live with the work they block |
| UPGRADING.md + upgrade.sh | keep | `af init --upgrade` regenerates vendored files to `.new`; PyPI packaging deferred (second adopter) | Diff-and-adopt replaces in-place rewrite |
| Epics (`ag decompose`, parent-child) | native | `parent:` frontmatter field | Hierarchy without a command |
| Multi-agent coordination + MCP server (F-017/F-018/F-037) | native | Native worktrees + subagents; custom coordination DROPPED | Re-entry: MCP if remote/multi-repo demand |
| TUI (`ag tui`) / `ag watch` event tail | drop | `af status` + native Claude Code statusline | events.jsonl stream retired with them |
| Publishing (F-040) | defer | BACKLOG.md Ideas entry | Re-entry: first mobile adopter |
| Intel / token-ledger / quota reports (`ag intel report`) | defer | Native statusline only (v6 fixed decision) | Re-entry: post-v1 if statusline insufficient |
| Quality knowledge system (F-008, 21 files) | defer | Post-v1 docs/knowledge/ (named re-entry) | Skills carry the essential guidance until then |
| Learning loop (memory seed, behavioral corrections, insight capture) | keep ★ | /af:retro + promotion rule (retro findings promote into skills/specs); Stop hook deferred behind same rule | The retro/promotion v1 feature |
| Sandbox setup (`ag sandbox`, devcontainer) | drop | Claude Code native sandboxing + user-owned devcontainers. Re-entry: doc recipe if adopters ask | Was tooling around agent unreliability |

## v1 feature-file seeds (all ★ rows)

spec format (F-002) · spec elicitation (F-002/cap 15) · checker + CI wall (F-009/DEV-002/cap 12) · done gate (F-012/cap 3) · status dashboard (F-015/cap 1) · init/adoption + baseline (F-001) · hooks (F-023) · plugin packaging (F-025) · plan review panel (F-004/cap 7) · backlog + groom (F-006/cap 6) · verify-fix loop (F-030) · autonomy (F-029/cap 9) · retro/promotion rule (learning loop) · shipped-requirement protection folds into checker+CI wall (cap 8)
