---
summary: "The two Claude Code hooks (F-006): SessionStart dashboard injection + PreToolUse(Bash) bypass guard — contracts, deny/allow grammar, fail directions, honest limits"
---

# Claude Code hooks

Exactly two in-session hooks, by budget (the in-session tier is the weakest —
ANTIPATTERNS rule 4; CI is the wall). Declared in **one place**: `hooks/hooks.json`,
consumed by the `af` plugin (F-007) via `"${CLAUDE_PLUGIN_ROOT}"/hooks/<script>`
commands. This repo gets them by dogfooding its own plugin
(`.claude/settings.json` enables `af@agentic-af` from the local-path marketplace
`./` — see docs/plugin.md); `.claude/settings.json` carries NO hooks block, since
a settings copy would fire ALONGSIDE the plugin copy (double-fire). The scripts
themselves stay project-oriented: they resolve the *adopting* repo via
`$CLAUDE_PROJECT_DIR`/git-toplevel and run its vendored `./bin/af`. No Stop hook
in v1 (user-decided; see the 2026-08-23 entry in `product/decisions/LOG.md` — the
promotion rule is the re-entry path).

## SessionStart — `hooks/session_start.sh`

Runs `./bin/af status` from the repo root (`$CLAUDE_PROJECT_DIR`, falling back
to `git rev-parse --show-toplevel`) and emits it as
`{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "<dashboard>"}}`
(JSON-escaped via python3). If anything fails — no root, no `bin/af`, nonzero
exit, even python3 missing — it still emits valid JSON with a one-line
`af status unavailable: <hint>` context and exits 0.

**Fallback** if injection is unavailable (contract drift, hook not approved):
CLAUDE.md's session-start rule already covers it — "Run `af status` first" —
so a session without the injected dashboard follows that line manually.

## PreToolUse(Bash) — `hooks/pretool_guard.sh`

A bash wrapper around embedded python3 decision logic reading the hook JSON
from stdin. The wrapper is the fail direction: rc 0 → allow, rc 2 → deny
(reason on stderr), ANY other rc (crash, python3 missing/127) → exit 2 deny.

### Deny/allow grammar

The command is split into **simple commands** (on `;` `&&` `||` `|` `&` and
newlines; quotes keep their contents one token) and each is judged on its own,
after any `sudo`/`env`/`exec`-style prefix. Categories a–d are **git-scoped**:
they fire only in a simple command that has a token whose basename is `git`
(`git`, `/usr/bin/git`) — prose, `echo`, `grep` segments pass, and a flag in a
neighbouring command (`grep -n x && git commit`) is never read as that
command's flag. Category e fires without git: a tampering verb at command
position, or a `>`/`>>` redirect, aimed at a token containing `.githooks`.
Category e remains the named **first-deletion candidate** if it proves noisy in
dogfooding (A1: the grammar is right-sized, not grown).

| # | Denied | Examples |
|---|---|---|
| a | `--no-verify` word in a git simple command | `git commit --no-verify`, `/usr/bin/git push --no-verify` |
| b | standalone `-n` token in the same simple command as `git commit` (short form; `git push -n` = dry-run, allowed) | `git commit -n -m x` |
| c | force-push to main: force flag + ref naming `main`/`HEAD:main`; a `+main`/`+HEAD:main` plus-refspec; or a force flag with NO refspec at all ("name the branch explicitly") | `git push -f origin HEAD:main`, `git push origin +main`, `git push --force` |
| d | `core.hookspath` case-insensitive substring in a git command — config keys are case-insensitive | `git config --unset core.hooksPath`, `git -c core.hookspath=/dev/null commit` |
| e | `rm` `mv` `chmod` `cp` `install` `truncate` `sed` `tee` `ln` at command position, or a `>`/`>>` redirect, with a token containing `.githooks` in that simple command | `rm -rf .githooks`, `chmod -x .githooks/pre-commit`, `: > .githooks/pre-commit`, `echo x && rm -rf .githooks` |

**Allowlist (R3)**: the exact command `git config core.hooksPath .githooks`
(whitespace-normalized) is always allowed — installing the hooks is never
self-blocked. One-character variations are not exempt.

Input edge cases: unparseable stdin → deny (`guard: unreadable hook input`);
valid JSON without `tool_input.command` → allow (odd/non-Bash event, not
corruption). Everything else → allow.

## Fail directions (asymmetry is the design — never harmonize)

| Hook | On its own error | Why |
|---|---|---|
| SessionStart | valid JSON + exit 0 (never blocks) | it injects context; a broken dashboard must not brick a session |
| PreToolUse guard | exit 2 (denies) | enforcement fails closed — ANTIPATTERNS rule 2 |

## Honest limits

- Write/Edit tools can touch `.githooks`/settings unguarded — the guard covers
  Bash only. **CI is the wall**; the guard just raises the cost of casual bypass.
- Determined shell obfuscation (variables, base64, `sh -c` strings, `xargs`,
  `find -exec`) is out of scope by design — chasing it grows the grammar
  without bound.
- Noise floor, accepted: a heredoc or multi-line message whose LINE begins with
  a tampering verb and also names `.githooks` is denied (newlines separate
  commands; the guard cannot tell a heredoc body from a command). Verbs later
  in a line, or inside quotes, pass.
- Self-referential demo caveat: a git-invoking command that merely quotes the
  deny patterns (e.g. piping test JSON inline through the guard) gets denied —
  write demo payloads to a file first.
- The `core.hooksPath` allowlist is whole-command-exact: the install command
  chained with anything else (`git config core.hooksPath .githooks # note`, or
  `… && rm -rf .githooks`) is denied, not allowed — extra tokens never ride the
  allowlist. Only whitespace between the four tokens is normalized.

## Exactly-two enforcement (three layers)

1. `tests/test_hooks.py::test_exactly_two_hooks` asserts **==2** command
   entries in `hooks/hooks.json`;
   `tests/test_plugin.py::test_dogfood_single_hook_registration` asserts the
   settings side from the other direction — NO hooks block in
   `.claude/settings.json` (F-007 R6 replaced the old settings mirror-pair test:
   after the plugin move, a settings copy means double-firing, so its absence is
   the invariant a hidden third hook now trips).
2. `af check`'s budget counter enforces **≤2** entries in `hooks/hooks.json`.
3. `check_refs` blocks deleting `hooks/hooks.json` while F-006 is active.
