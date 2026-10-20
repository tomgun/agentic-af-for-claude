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
- 2026-10-18 [Discovered] Activation checkpoint, leg (a) (2026-10-18; Fable 5.1 operating, the hook probe on Haiku 5.5): the session that asked for the checkpoint had been launched from the main checkout without a plugin flag, so its own /clear ran the installed plugin's hook — which Claude Code reads from the directory-source marketplace at the main checkout (debug log: 'Read hooks.json for plugin af … /Users/tomas/code/agentic-af-for-claude/hooks/hooks.json'; that tree's session_start.sh is byte-identical to the 1.0.0 cache copy at e4b11a2 and has no af_lib/hook.py), a pre-evolution hook that proves nothing (plan §14, C1); for this self-hosting repo the evolution therefore activates on merge to main, no cache refresh needed. The build head was loaded with the session-scoped launch flag `claude --help` offers, `--plugin-dir <worktree>`, in a headless `claude -p --model haiku --max-turns 1` session from this worktree at c85251a: the debug log reads 'Plugin "af" from --plugin-dir overrides installed version' and 'Registered 2 hooks from 5 plugins', the SessionStart line names the loaded script as '<worktree>/hooks/session_start.sh (plugin af@inline) finished with status 0 (1016ms)', and the session transcript holds a hook_system_message entry of exactly 'af 1.0.0 · worktree-f-006-claude-hooks c85251a · in-progress 0 · shipped 25 · queue empty' / 'next: /af:groom   (71 ideas waiting) · /af:spec F-006 · git push to run CI on c85251a' / 'help: /af:spec · /af:plan F-NNN · /af:build F-NNN · /af:done F-NNN · ./bin/af status' — no checker-behind flag (self-hosting) — beside one hook_additional_context entry with the delimited dashboard (302 chars, byte-identical to the hook run by hand from the worktree). Asked directly, the model quoted the dashboard's first line from inside the delimited block and answered NONE for any 'af 1.0', 'next:' or 'help:' text outside it: the agent does not see systemMessage (§13's observation, recorded in docs/hooks.md). Not observed here: the interactive rendering of these three lines as 'SessionStart:clear says: …' — the mechanism was verified 2026-09-13 with a probe plugin; the human sees this build's lines with `claude --plugin-dir .claude/worktrees/f-006-claude-hooks` from the worktree, then /clear.
- 2026-10-18 [Discovered] Activation checkpoint, leg (b) (2026-10-18): a throwaway repo (git init, one commit) adopted with the worktree's own bin/af init as the plugin root (the 1.0.0 cache predates the build, so it could not stand in for the plugin): 12 vendored files identical to the plugin's, the plugin enabled in its .claude/settings.json; the worktree's hooks/session_start.sh run from that repo — fresh, line 1 'af 1.0.0 · main 3076807 · in-progress 0 · shipped 0 · queue empty' without the flag; one byte appended to its af_lib/spec.py, line 1 ends ' · checker behind plugin → af init --upgrade'; the byte reverted, the flag is gone; its bin/af and af_lib/ replaced by the pre-evolution checker (the 1.0.0 cache copy at e4b11a2), the vendored 'af status --hook' exits 2 and the plugin's own checker renders the full dashboard beside the three lines, line 1 carrying the flag. Every path exited 0 with both JSON fields; the directory was machine-local scratch, nothing committed. Observed beside it, a follow-up for the next /af:groom (no requirement): the fresh adopter's dashboard reads 'queue: empty · unqueued F-001 → /af:groom' while the brief's second line reads 'next: queue empty' — R7 has no row for an unqueued backlog feature, so the first session's one paste-able command is missing from the brief.
- 2026-10-19 [Discovered] Coordinated F-002 edit (2026-10-19): R7's dead_refs grammar collides with the hook hint 'bin/af exited nonzero'; reworded to 'the checker exited nonzero' in docs/hooks.md now, with hooks/session_start.sh and tests/test_hooks.py's NONZERO following in the next commit (one literal, three homes)

## Acceptance review

- verdict: match
- reviewed-sha: 50066a8
- date: 2026-10-19
- R1: test_session_start_injection genuinely asserts the injection — probe: `hook.CLOSE`
  changed to `[end]` in a scratch copy → red (`ctx.rstrip().endswith("[end af status]")`);
  behaviour: the hook run by hand from this worktree at head emits both JSON fields, the
  context delimited and ending `[end af status]`, exit 0; the no-`bin/af` path returns the
  one-line hint in both fields; "Run `af status` first" present in CLAUDE.md and
  docs/hooks.md. untested essentials: the `git rev-parse --show-toplevel` root fallback
  (every fixture sets CLAUDE_PROJECT_DIR); a `bin/af` that exits 127 (python3 absent) is
  covered only by the generic nonzero branch (`exit 1` fixture).
- R2: test_pretool_denials genuinely asserts the denials — probe: the two `--no-verify`
  deny lines deleted → red on `git commit --no-verify`; `hooks/pretool_guard.sh` is not in
  the PR diff (byte-identical to origin/main), and the guard fired live in this session on
  the verifier's own `sed … .githooks` probe command (category e, reason on stderr) — firing
  evidence at head, not a file on disk. untested essentials: a bare `--force-with-lease`
  token (only `=` forms are fixtures); the `exec`/`command`/`env` prefixes (only `sudo`
  is a fixture); the shlex ValueError fallback (`text.split()`) on an unbalanced quote.
- R3: test_hookspath_allowlist genuinely asserts the exact-match allowlist — probe: the
  allowlist literal changed to `.githooksX` → red (exact command denied with
  `core.hooksPath tampering`). untested essentials: none.
- R4: test_exactly_two_hooks genuinely asserts the count — probe: a third `Stop` hook
  declared in a scratch hooks.json → red (`assert 3 == 2`); the same `_hook_entries`
  counter CI runs; `af check --fast` ok at head. untested essentials: none.
- R5: test_wiring_probe_in_status genuinely asserts the probe — probe: `_hooks_line`
  returning `hooks: wired` unconditionally → red on the partial fixtures; the real
  dashboard reads `hooks: wired` at head. untested essentials: a hooksPath set to a value
  other than exactly `.githooks` (the Notes 2026-10-18 recurrence: an absolute-path form)
  — only "never set" is a fixture; the probe-names-the-value candidate stays a follow-up.
- R6: test_system_message_dashboard genuinely asserts the two renders from one run — two
  probes: `hooks/session_start.sh` line 9 duplicated (two `af status` runs) → red on the
  shim log (`['run', 'run'] == ['run']`); the formal brief's third line swapped to
  GRADUATE_LINE → red on the exact three-line list. Byte-identity: `hook.OPEN`/`CLOSE`
  equal the two delimiter lines of origin/main's `session_start.sh`, the body is the
  render the same `derive` fed, stderr excluded (`2>/dev/null`, and the vendored
  `bin/af status` run directly asserts stderr `""`), the formal and discovery line formats
  match the must and docs/status.md's table, every fragment passes `status._line`
  (hostile fixture), the unavailable path carries the same hint in both fields. Live at
  head: `af 1.0.0 · worktree-f-006-claude-hooks 50066a8 · in-progress 0 · shipped 25 ·
  queue empty` / `next: /af:groom   (71 ideas waiting) · /af:spec F-006 · git push to run
  CI on 50066a8` / the help line. Code quality (Fail fast and loud): `hook.payload`'s two
  broad `except Exception` are the documented SessionStart fail direction (valid JSON, exit
  0) and surface a loud `status: degraded — <error>` in the field that failed — a named
  design acceptance, not a swallow. Testing lens: one node carries many behaviours (the
  repo's one-node-per-must convention; a failure stops at the first assertion), and the
  in-process oracle vs the hook's run tolerates only the day-granular `_age` tick (named
  in the test). untested essentials: the `cd "$root"` failure with a present `bin/af`;
  the discovery brief against a real gh verdict (gh is stubbed to `exit 1` → `unknown`).
- R7: test_next_line_precedence (tests/test_status.py, F-004 co-change) genuinely asserts
  the precedence — probe: `_ROUTE_ORDER` with building and awaiting-merge swapped → red
  (`merge PR #7 (F-102)` expected). All nine rows table-tested over hand-built state and
  re-run through real repos (blocked, PR, in-progress, plan-approved, planned, worktree
  `/add-dir`, bare `git worktree add .claude/worktrees/f-150 b`, backlog-without-plan
  skipped, queue top, ideas, `/af:spec` hint, discovery `(resume)` with the Task line and
  the slug); hostile branch/file/id records skipped with the scan surviving. Documented
  narrowing: the ` · /af:spec F-NNN` suffix fires only when the Ideas id names a feature
  present on the checkout (security hardening, docs/status.md row 8) — within the must's
  intent, named here. untested essentials: a worktree-backed backlog record with a plan at
  the ref is table-tested only (hand-built tuple), never through a real scan; a struck or
  checked `## Task` first line in the discovery resume case.
- R8: test_ideas_count_on_queue_top (tests/test_status.py, F-004 co-change) genuinely
  asserts the fragment — probe: the ` · ideas N` fragment disabled → red; N = 0 omits it,
  the empty-queue line unchanged, one `kinds` walk owns the live top; live at head the
  empty queue reads `queue: empty · ideas 71 → /af:groom` (F-004 R8 form). untested
  essentials: none.
- R9: test_plugin_version_and_upgrade_flag genuinely asserts the version and the byte
  compare — probe: the `!=` byte compare inverted → red (the flag shows on an identical
  vendored tree). Plugin root = the script's own directory one level up (no
  `$CLAUDE_PLUGIN_ROOT`, no machine-local file read); self-hosting judged by manifest
  `name`, the claimable exemption named in docs/hooks.md Honest limits; the tripwire pins
  `hook._pairs` to `init._vendor_pairs`. Code quality (Functional core, imperative shell):
  `is_behind` does the byte reads itself — accepted in part at plan r2-code-quality-2,
  `_pairs` is the seam; (One source of truth): the vendored-file rule has two homes
  (`init._vendor_pairs`, `hook._pairs`), pinned by the tripwire — the plan's A2 calls it a
  logged tactical tradeoff, see notes. untested essentials: an unreadable vendored file
  (OSError from `read_bytes`) raising out of `is_behind` into payload's second guard.
- R10: test_next_line_push_hint (tests/test_status.py, F-004 co-change) genuinely asserts
  the hint — probe: `facts.ahead > 0` → `>= 0` → red on the not-ahead table row. Upstream,
  then counterpart, then no-ref-with-remote; detached, unborn and git-failure → `""`;
  `gh` never called (asserted via a stub tripwire); the sha is the header's own `%h`
  (Notes 2026-10-18). untested essentials: an upstream configured whose remote-tracking
  ref is gone (`@{u}` fails → counterpart lookup → remotes>0 → hint) — reasoned, not run.
- R11: test_context_truncation_marker genuinely asserts the cap — probe: the room's `- 3`
  → `- 2` → red on the fits-by-0/overflows-by-1 boundary; the exact-8000 case, a first line
  too long (marker only), and a real >8000 dashboard through the hook (whole lines, in
  order, marker then delimiter, systemMessage three lines intact). untested essentials:
  none.
- R12: test_description_tax_documented genuinely asserts the figure — probe: `≈5.0k` →
  `≈4.4k` in docs/SESSION_HYGIENE.md → red; measured 5,001 chars over 19 descriptions
  (re-measured by the verifier) rounds to ≈5.0k; the ECC baseline sentence, the
  `skills ≤8` / `commands ≤12` budgets from `checks.MAX_*` and the docs/checks.md home are
  pinned. untested essentials: none (a doc requirement).
- docs: docs/hooks.md claims checked against behaviour — JSON shape, both delimiters, the
  plugin-root rule, the R9 flag conditions and `--upgrade` staging `.new` (init.py:621),
  the cap and marker, every fallback-table row (no root, rc 2 → the plugin's checker, rc
  nonzero, Python degraded both ways), `--hook` internal failure exits 1 never 2
  (tests/test_cli.py::test_status_hook_flag), `--hook`/`--where` mutually exclusive
  (argparse group), the exactly-two layers (the ==2 test, the budgets counter,
  `check_refs` over a shipped feature's `owns.code` glob — `checks.ACTIVE` includes
  `shipped`), the deny/allow grammar unchanged since 2026-09-13 — all true. docs/status.md
  (F-004's, pointed at by hooks.md) chased for the brief and `next:` formats — match the
  code. docs/SESSION_HYGIENE.md (NFR-001's) figure matches the measurement.
- plan: `## Review` ends `outcome: converged (round 2)`; round 2's inline verdicts
  (shippable-once-fixed ×4, shippable, qualified yes) are all in their accepting sets, no
  reject/no beneath the outcome; every `accepted` disposition's named artefact is present
  in the plan section it cites (two guards §7, `_pairs`/`_manifest` §6, `_route_cmd` and
  the charset/`fullmatch` guards §4, `refs/heads/` and `--end-of-options`, the rounding
  §9, sketch C §12, the cache path and `gitCommitSha` §14, `test_discovery_brief`,
  `bin/af.real`, fits-by-0/overflows-by-1 in Tests). Unapplied at head: the plan's Commit
  8 LOG decision line (A2's "logged tactical tradeoff" for the two-homes pair rule; the
  C12/A5 and r2C7 `/af:groom` hand-offs of the wiring-probe recurrence and row 6 for
  shipped evolutions; the leg-(b) unqueued-feature follow-up) — the LOG at head carries only
  the three budget lines (2026-10-18 ×2, 2026-10-19), whose deletion list covers (c),
  the `--verbose` block and category (e) but not the tradeoff or the two Ideas hand-offs;
  the plan places that line on the /af:done commit, which follows this review.
- notes: platforms: none named — nothing to resolve. Lenses (code-quality, security,
  simplicity, testing — all project defaults, each doc present and loaded): security —
  no concept violated: the composed `next:` commands pass the id and charset guards,
  brief fragments pass `_line` (C0/C1 and bidi stripped), the JSON is `json.dumps`-escaped,
  the plugin path is passed quoted as an argument, the repo's own checker writing the hook
  JSON is the named accepted limit; simplicity — 1 new module, 1 CLI flag, 3 constants,
  0 new hooks, deletion (c) executed (`(F-006 pending)` absent from status.py). Code
  quality, further named notes: `hook.py` reads the private `status._line` (C13, the
  convention named in plan §2); `cmd_status` takes the root as `Path.cwd()` (Explicit
  dependencies — the CLI's standing convention, the hook `cd`s first). Module size:
  hook.py, session_start.sh, pretool_guard.sh, hooks.json and tests/test_hooks.py
  reviewed whole; af_lib/status.py (711 lines) reviewed from fragments (1–170, 236–242,
  270–300, 315–348, 458–640) — its co-change hunks are verified, the rest is not claimed.
  Activation: the leg-(a) checkpoint at c85251a (`--plugin-dir`, debug log, transcript
  `hook_system_message`) is evidence for the owned code at head — `git diff --stat
  c85251a HEAD` touches only CLAUDE.md, checks.py, docs/checks.md, docs/hooks.md, LOG and
  this file; the human-facing `SessionStart:clear says:` rendering of this build stays
  recorded as not observed. Budgets: custom LOC 3608 of 3610 (`checks.total_loc`),
  CLAUDE.md and docs/checks.md both read ≤3610, `af check --fast` ok. Co-changed owners
  carry dated Notes lines (F-002, F-004, F-020, NFR-001); F-007's conditional edit was
  not triggered (docs/plugin.md names no version line). Probes ran in scratch copies
  under /home/agent/.claude/jobs/fc7d021b/tmp, never in the worktree.
