---
id: F-006
title: Claude Code hooks
status: shipped
parent: null
blocked: null
personas: [maintainer]
owns:
  code: [hooks/hooks.json, hooks/session_start.sh, hooks/pretool_guard.sh, af_lib/hook.py]
  tests: [tests/test_hooks.py]
  docs: [docs/hooks.md]
requirements:
  - id: R1
    must: "The SessionStart hook injects af status output into session context via the hook's additionalContext output; the documented fallback (CLAUDE.md line 'Run `af status` first') exists in docs/hooks.md"
    test: "python3 -m pytest tests/test_hooks.py::test_session_start_injection -q"
  - id: R2
    must: "The PreToolUse(Bash) hook reads tool_input.command and denies --no-verify, force-push to main, and core.hooksPath/.githooks tampering"
    test: "python3 -m pytest tests/test_hooks.py::test_pretool_denials -q"
  - id: R3
    must: "The exact command `git config core.hooksPath .githooks` is allowlisted by exact match, so installing the hooks is never self-blocked"
    test: "python3 -m pytest tests/test_hooks.py::test_hookspath_allowlist -q"
  - id: R4
    must: "hooks/hooks.json declares exactly 2 hooks (SessionStart, PreToolUse) — the hook budget is a checked invariant"
    test: "python3 -m pytest tests/test_hooks.py::test_exactly_two_hooks -q"
  - id: R5
    must: "A wiring probe for these hooks is included in af status output, so unwired hooks are visible on every dashboard"
    test: "python3 -m pytest tests/test_hooks.py::test_wiring_probe_in_status -q"
  - id: R6
    must: "The SessionStart hook's JSON carries a systemMessage of exactly three lines rendered by the same af status process that fills additionalContext — one run per session start, additionalContext byte-identical to the pre-evolution wrapper around that same run's af status stdout (the two delimiter lines unchanged, nothing from stderr, under R11's cap); formal: 'af · <branch> <sha> · in-progress N · shipped N · queue <top id or empty>' / 'next: <R7 command>' / 'help: /af:spec · /af:plan F-NNN · /af:build F-NNN · /af:done F-NNN · ./bin/af status'; discovery: 'af · DISCOVERY · proto-plans N · open N · CI <verdict>' / 'next: <R7 command>' / 'graduate when ready: ./bin/af init --graduate → /af:spec --harvest → /af:done --harvest'; every fragment passes through status._line, never a block; when af status is unavailable the systemMessage is the same one-line hint additionalContext carries"
    test: "python3 -m pytest tests/test_hooks.py::test_system_message_dashboard -q"
  - id: R7
    must: "The next: line names one exact paste-able command, first matching state wins: a blocked feature → 'F-NNN blocked: <text>'; an awaiting-merge feature → 'merge PR #N (F-NNN)'; an in-progress feature → '/af:build F-NNN · /af:done F-NNN when built'; a plan-approved feature → '/af:build F-NNN'; a planned feature → '/af:plan F-NNN'; a feature in any of these states living on another worktree or branch (the F-004 R6 scan: in-progress, or backlog with a plan at the ref — a backlog feature with no plan there is in none of these states and is skipped) → on a worktree '/add-dir <worktree path> · then <its command>' (the launch form 'claude --add-dir <path>' is documented, never rendered), on a bare local branch 'git worktree add .claude/worktrees/<name> <branch>' as the one command (<name> = the feature file's basename without .md, lowercased — the worktree rule's own name, so the route commands find the checkout); never a permissions write; the queue top → '/af:plan F-NNN'; an empty queue with Ideas → '/af:groom   (N ideas waiting)' plus ' · /af:spec F-NNN' when an Ideas entry names an F-NNN evolution or follow-up; otherwise 'queue empty'; discovery: an uncommitted proto-plan → '/af:build \"<task>\"   (resume)' with the task from the plan's Task line, else its slug, otherwise '/af:build \"<task>\"'"
    test: "python3 -m pytest tests/test_status.py::test_next_line_precedence -q"
  - id: R8
    must: "The formal queue line carries ' · ideas N' after a live queue top as well ('queue top: F-NNN — <title> · ideas N'), derived from ## Ideas on the same run; N = 0 omits the fragment and the empty-queue line (F-004 R8) is unchanged"
    test: "python3 -m pytest tests/test_status.py::test_ideas_count_on_queue_top -q"
  - id: R9
    must: "The first systemMessage line names the loaded plugin's version from <plugin root>/.claude-plugin/plugin.json ('af 1.0.1 · …') and, when the repo's bin/af or any af_lib/*.py differs byte-for-byte from the plugin's copy, appends 'checker behind plugin → af init --upgrade'; the plugin root is the hook's own location, no machine-local file is read, and in a self-hosting checkout (af_lib is the plugin's own) the flag never shows"
    test: "python3 -m pytest tests/test_hooks.py::test_plugin_version_and_upgrade_flag -q"
  - id: R10
    must: "When HEAD is ahead of its remote-tracking branch, or the branch has no remote counterpart while a remote exists, the next: line ends with ' · git push to run CI on <short sha>'; derived from git alone, never gh; omitted, never 'unknown', when the repository has no remote or the branch is not ahead"
    test: "python3 -m pytest tests/test_status.py::test_next_line_push_hint -q"
  - id: R11
    must: "The hook caps additionalContext at 8,000 characters: a longer dashboard is cut at a line boundary and ends with the marker line '[af status truncated at 8000 chars — run ./bin/af status]' before the closing delimiter, so a cut is never silent; systemMessage is never truncated"
    test: "python3 -m pytest tests/test_hooks.py::test_context_truncation_marker -q"
  - id: R12
    must: "docs/SESSION_HYGIENE.md states the per-session description tax — every skill, command and agent description loads on each session — with the measured figures for this plugin and the ECC baseline, named as the reason behind the skills ≤8 / commands ≤12 budgets; the plugin figure is re-measured by the build"
    test: "python3 -m pytest tests/test_hooks.py::test_description_tax_documented -q"
---
## Why

Exactly two hooks, by budget: SessionStart replaces state-file churn and closes the fresh-clone
gap; PreToolUse raises the cost of casual bypass (CI catches whatever slips). No Stop hook in v1
(user-confirmed) — the promotion rule can add one later on dogfooding evidence.

## Notes / decisions

- 2026-08-23 seeded from founding plan (Phase 2) / old-repo capability F-023 (Hook-Based
  Enforcement, cut from an 8-layer stack to 2 hooks + CI-as-wall).
- 2026-08-24 [decision] Plan review C1–C12/A1–A7 (record in product/plans/F-006-plan.md):
  probe rewritten to script-path matching, guard fail-closed via wrapper rc-mapping,
  deny grammar git-scoped + C6 additions, hooks.json↔settings.json set-equality asserted,
  LOC scope widened to hooks/. Fallback = CLAUDE.md's existing status-first line, quoted
  in docs/hooks.md.
- 2026-08-24 [decision] Diff-critic round (F1–F5): fixed two in-scope guard bugs on an
  unprotected main — `--force-with-lease=<ref>`/`--force=` forms now count as force (F1),
  and fully-qualified `refs/heads/main` refspecs are caught (F2); `-n` false-deny inside
  quoted commit messages fixed via shlex tokenization (F3). Documented limits: sh -c /
  obfuscation out of scope (F4), whole-command-exact hooksPath allowlist (F5). Regression
  tests added.
- 2026-08-30 [Discovered] /af:retro's first real run (2026-08-30) found R1's must: text quoted a stale CLAUDE.md line ('run af status before any work') that no longer exists anywhere in CLAUDE.md, docs/hooks.md, or the test — all three actually pin 'Run `af status` first'. Corrected the must: text to match; code/tests/docs were already right.
- 2026-09-13 [Discovered] Fix from the first security scan (F-019 R5 checkpoint, 2026-09-13) plus two false positives observed live the same day: the guard now splits the command into simple commands (operators and newlines, quotes preserved), drops sudo/env-style prefixes, and judges each alone -- git categories a-d fire on a basename match (an absolute-path git no longer skips them) within that simple command only, so a neighbouring command's -n or --no-verify never leaks in; hooks-directory tampering (e) widens from three verbs to rm mv chmod cp install truncate sed tee ln at command position plus > and >> redirects, and verbs in prose or quotes pass. The SessionStart hook wraps the dashboard in a data-not-instructions delimiter (sink side of the context-injection Low; the one-line sanitization of feature-derived text is F-004's fix). R1 and R2 test nodes pin the new cases; docs/hooks.md grammar and Honest limits updated, with the accepted noise floor named (a heredoc line beginning with a tampering verb that also names the hooks directory is denied). LOG.md carries the decision.
- 2026-10-18 [Discovered] Human-visible dashboard gap (2026-09-13, F-020 checkpoint sessions): after /clear the agent receives the dashboard as additionalContext while the human sees nothing and re-types the next command from memory; verified 2026-09-13 with a probe plugin that Claude Code renders a SessionStart hook's systemMessage as 'SessionStart:startup says: …' and that /clear fires SessionStart (matcher clear), so the one hook can serve both readers. R6 adds a three-line human mini-dashboard via systemMessage from the SAME af status run, the agent-facing additionalContext byte-identical to today's; the hooks budget is 2 of 2, so nothing new is declared.
- 2026-10-18 [Discovered] Next-command recall (user, 2026-09-26: 'do I have to remember /af:groom then /af:spec? — because I won't'): the dashboard tells state, never the command, so every /clear costs a lookup or a guess. R7 pins the next: line's precedence and the exact paste-able command per state — blocked item, in-progress feature by position, a feature living on another worktree or branch (/add-dir <path> first: the plugin cannot run it and never writes permissions.additionalDirectories, worktree paths being machine-local), queue top, empty queue with Ideas (/af:groom plus /af:spec F-NNN when an Ideas entry names an evolution), discovery WIP proto-plan (/af:build "<task>" (resume), task text from the proto-plan; F-020's precondition-4 stub idea in BACKLOG makes that artifact exist earlier and is no precondition) — composed from F-004's R6/R7/R8 helpers (worktrees scan, --where locator, empty-queue hint), promoted to public names in af_lib/status.py as the F-004 plan reserved for this evolution. R8 shows the ideas count beside a NON-empty queue line too; F-004 R8 covers only the empty queue.
- 2026-10-18 [Discovered] Plugin identity (observed 2026-10-18): a GitHub-source install's plugin root (~/.claude/plugins/cache/agentic-af/af/<version>) is a copy, not a git checkout, and the install SHA lives only in Claude Code's machine-local installed_plugins.json — the DX (1) 'plugin git head' clause cannot be derived from the plugin's own files. Decided by the human 2026-10-18: R9 names the plugin by its .claude-plugin/plugin.json version and flags 'behind' by the byte compare af init's vendoring already does (bin/af and af_lib/*.py against the plugin's copies), pointing at af init --upgrade; no machine-local file is read.
- 2026-10-18 [Discovered] CI blindness after a commit-and-clear (DX (3), 2026-09-13): CI runs on pushes and PRs only and the formal render has no CI line (only the discovery render's gh-backed _ci_line), so a session that commits and clears leaves the human unaware the wall has not seen HEAD. R10: the next: line appends 'git push to run CI on <sha>' when the local branch is ahead of its remote counterpart, derived from git alone, never gh.
- 2026-10-18 [Discovered] Context-cut visibility (ECC review 2026-09-23): the hook injects the whole dashboard and Claude Code documents no size limit on additionalContext, while ECC caps its injection at 8,000 chars — a silent platform cut would hand the agent a partial dashboard that reads as complete. R11 caps the injected context with a visible truncation marker (a few LOC in the hook); R12 records the measured per-session description tax in docs/SESSION_HYGIENE.md (ECC ≈107k chars ≈27k tokens over 292 skills / 94 commands / 68 agents against ours ≈4.4k chars) as the why behind the skills ≤8 / commands ≤12 budgets. R10, R11 and R12 confirmed in scope by the human 2026-10-18 after asking why each would be good.
- 2026-10-18 [Discovered] Budget position at spec time (2026-10-18): custom LOC 3398 of 3400 after F-005's 2026-10-11 raise, hooks 2 of 2, features 25 of 25. Decided by the human 2026-10-18: the plan proposes a MAX_LOC raise through the governed path (af_lib/checks.py, the CLAUDE.md budgets line, the docs/checks.md row, a LOG line) with a deletion list beside it, the number approved at plan review — the LOG 2026-09-26 raise was sized to cover this evolution at +25 and the 2026-10-11 line hands milestone items (4) and (5) their own raise.
- 2026-10-18 [Discovered] Wiring-probe recurrence (2026-10-18): this worktree session opened with the dashboard reading hooks: not wired although the checkout was re-wired on 2026-10-17 and again on 2026-10-18 (F-012 Notes) — the hooks-path git config keeps reverting between sessions to a form the R5 probe rejects, the rewriting process unidentified; reset by hand with the one install command the guard allows. Candidate for the plan, no requirement yet: the probe line names the value it saw beside the exact command, so the fix needs no memory.
- 2026-10-18 [decision] Evolution for the adopter-ready milestone item (4) (LOG 2026-10-10; BACKLOG Ideas 2026-09-13, 2026-09-23, 2026-09-26): R6–R12 added to this shipped feature — the human-visible mini-dashboard (R6) and its next: line (R7) ride the existing SessionStart hook's systemMessage, the ideas count beside a non-empty queue (R8), the plugin version and vendored-checker flag (R9), the push-to-run-CI hint (R10), the truncation marker (R11) and the description-tax line (R12). Human decisions at spec time: plugin identity = plugin.json version plus byte compare, never a machine-local file; all three riders kept after asking why; LOC room = a governed raise proposed by the plan with a deletion list. Co-changed owners, each with a dated line in the build PR: F-004 (af_lib/status.py helpers promoted to public names, tests/test_status.py, docs/status.md), NFR-001 (docs/SESSION_HYGIENE.md), F-007 (docs/plugin.md if the version line changes the install text). Status stays shipped; /af:done re-verifies without a flip (F-012 Notes 2026-09-26). Next: /af:plan F-006.
- 2026-10-18 [Discovered] Plan-time collisions (panel round 1, 2026-10-18; the F-004 2026-09-26 precedent): R6's 'byte-identical' now names what it holds — the wrapper around the same run's af status stdout under the cap — because this PR itself changes the dashboard text (R8's ideas fragment, the deleted '(F-006 pending)' suffix, R11's cut); R7's elsewhere clause now matches only features in R7's own states at the ref (in-progress, or backlog with a plan there) and pins the worktree-add command (.claude/worktrees/<name>, the worktree rule's own name) as the one paste-able step for a bare branch, the launch form 'claude --add-dir' documented and never rendered — the spec named only the worktree path, which a bare branch has not got.
- 2026-10-18 [Discovered] Plan §2 vs reality (Commit 3, 2026-10-18): 'zero test edits' collides with tests pinning the seams §2 re-signatures — tests/test_status.py:843,851 call status._head_line(root) (root in, header out, '(no git)' on unborn) and :948 monkeypatches status._ci_line(root) -> str; a pure render cannot take root, and _ci replaces _ci_line, so either three test lines change or root-taking wrappers survive only for tests. Also §2's field lists omit inputs today's render reads: root (checks._rel, the WIP relative_to), the graduating _hardened_line (init.finish_debt), _hooks_line (git config + files), discovery's ideas count (backlog.parse) and _hooks_row — needed in the tuples to keep every read in derive.
- 2026-10-18 [Discovered] follow-up for F-004: plan Commit 3b listed two suffix assertions to rewrite but R8 also changes tests/test_status.py::test_queue_empty_hint's live-entry literal (its BACKLOG carries 2 ideas) — now 'queue top: F-103 — next · ideas 2', comment updated; the empty-queue literals stay unchanged
- 2026-10-18 [Discovered] Plan §4 vs reality (Commit 4, 2026-10-18): security-3's refs/heads/ prefix was planned for the ref-plan read only, but the R7 refs/heads/-x fixture showed F-004's own scan passing '-x:<path>' to show as an option and failing whole ('local branch scan failed'); the one gone-blob reader _blob(root, branch, path) now serves both _features_at and plan_at_ref with the prefix, so the scan survives and the guard skips the record. A plan read failing other than a gone blob (corrupt object, timeout) raises out of derive and the dashboard degrades loudly — the scan's own rule, never a silent None.
- 2026-10-18 [Discovered] follow-up for F-004: Commit 4 reshaped F-004 internals with render bytes unchanged — the Discovery tuple's wip field now holds the WIP proto-plan triples (computed once in derive, read by the WIP group and by the next: task) instead of the uncommitted-path set; Formal.derived is renamed positions; _age and _head_line take now explicitly (one clock read per derive), so two test_last_line calls pass now=0.
- 2026-10-18 [Discovered] Commit 4 lens-fix (2026-10-18): the plan reads at refs moved inside _refs (keyed (branch, id), backlog records with an ASCII-valid id only), so they share the scan's 3 s budget and its except — a plan read failing other than a gone blob (corrupt object, timeout) now degrades to the scan's 'local branch scan failed' note instead of raising out of derive; this supersedes the last sentence of the Commit 4 'Plan §4 vs reality' line. _push_facts takes _head's tuple, so the push hint's sha is the header's %h (plan §4 said a 7-char rev-parse sha), and reads the counterpart only when no upstream is set.
- 2026-10-18 [Discovered] follow-up for F-001: spec.ID_PATTERN's \d is Unicode-aware, so the schema accepts ids written in non-ASCII digits (spec._ID_RE matches 'F-١٥٠'); status.py's next: guard and Ideas-token match now compile it with re.ASCII (security-2), the schema itself still accepts them
- 2026-10-18 [Discovered] Commit 5 (2026-10-18): af_lib/hook.py added as the one module that knows Claude Code's hook JSON (owns.code gains it in this commit); af status --hook <plugin-root> prints the payload; hooks/session_start.sh resolves roots and falls back (the plugin's own checker on rc 2); brief() and its three constants in status.py; the delimiters moved from the shell into hook.py.
- 2026-10-18 [Discovered] Commit 5 LOC vs plan §10 (2026-10-18): custom LOC measures 3608 against the provisional MAX_LOC 3600 (3523 before this unit, +85: af_lib/hook.py 63 against the estimated 48, status.py brief and constants +17, cli.py +7, session_start.sh -3 since the shell assembly moved); budgets is red on --fast and in tests/test_hooks.py::test_exactly_two_hooks and tests/test_plugin.py::test_bundle_budgets; per §10's fallback no behaviour was trimmed and the cap was not raised — the human chooses a second governed line or a deletion
- 2026-10-18 [Discovered] follow-up for F-004: plan §1's cmd_status reads args.hook, but tests/test_status.py builds argparse.Namespace(where=..., verbose=...) by hand at three call sites (test_quiet_output :411, TestWhereFlag :814 and :821) without a hook field, so those three nodes raise AttributeError; Commit 5's file list does not include tests/test_status.py — either the three Namespaces gain hook=None (an F-004 test edit) or cmd_status defaults the missing field (a default past a missing value); left unresolved for the session to choose
- 2026-10-18 [Discovered] follow-up for F-020: status._uncommitted compares git status --porcelain paths verbatim, but git C-quotes names with non-ASCII or control characters (core.quotePath), so a proto-plan named e.g. 2026-09-13-proto-café.md is never WIP — the WIP group and the next: resume line miss it (verified 2026-10-18 with a scratch repo; -z porcelain or core.quotePath=false would fix it)

## Acceptance review

- verdict: match
- reviewed-sha: 1bf04e8
- date: 2026-08-24
- R1: PASS — SessionStart emits hookSpecificOutput/additionalContext with the
  dashboard; degraded (no bin/af) path independently confirmed valid JSON + exit 0;
  fallback line "Run `af status` first" present in both CLAUDE.md and docs/hooks.md.
- R2: PASS — guard denies --no-verify, commit -n, force-push-to-main (incl. F1
  `--force-with-lease=main` and F2 `refs/heads/main`), core.hooksPath and
  rm/mv/chmod .githooks tampering; benign/error paths correct; python3-absent maps
  to fail-closed deny.
- R3: PASS — exact `git config core.hooksPath .githooks` allows (whitespace-
  normalized), near-miss `.githooks2` and chained/comment variants deny.
- R4: PASS — hooks.json declares exactly 2 command entries and equals the
  .claude/settings.json set (both = session_start.sh + pretool_guard.sh);
  check_budgets green.
- R5: PASS — the _hooks_line probe (hooksPath + parseable hooks.json + both
  scripts registered) covered by fixtures; real repo `af status` reads
  `hooks: wired`.
- docs: PASS — 7 grammar/limit claims spot-checked live (rm .githooks deny, push
  -n dry-run allow, case-insensitive -c core.hookspath deny, whole-command-exact
  allowlist with comment/chain denied, non-main named force allow, git-scoped
  prose allow) — all true.
- notes: dogfood live-wired — real repo reads `hooks: wired`, settings.json ↔
  hooks.json mirror-pair exact. F1/F2/F3 independently reproduced by the verifier.
  LOC_DIRS includes hooks/, CLAUDE.md budget line + LOG entry match.
