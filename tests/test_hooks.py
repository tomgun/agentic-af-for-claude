"""F-006 R1-R5: the two Claude Code hooks. Scripts are plain stdin/stdout
contracts — tests invoke them directly via bash (no Claude Code needed).
Guard payloads go through subprocess input=, never inline shell (the guard
denies git-invoking commands that quote its own patterns — by design)."""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SESSION = REPO / "hooks" / "session_start.sh"
GUARD = REPO / "hooks" / "pretool_guard.sh"
sys.path.insert(0, str(REPO))

from af_lib import checks, status  # noqa: E402
from tests.test_status import feat, git, no_gh, repo  # noqa: E402

SETTINGS_ENABLED = '{"enabledPlugins": {"af@agentic-af": true}}\n'


def run_hook(script, stdin="", env=None):
    return subprocess.run(["/bin/bash", str(script)], input=stdin, env=env,
                          capture_output=True, text=True, timeout=120)


def guard(cmd):
    return run_hook(GUARD, json.dumps({"tool_name": "Bash",
                                       "tool_input": {"command": cmd}}))


def hook_commands(path):
    out = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "command" and isinstance(node.get("command"), str):
                out.append(node["command"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(json.loads(path.read_text(encoding="utf-8")))
    return out


def test_session_start_injection(tmp_path):
    # green: real repo root via $CLAUDE_PROJECT_DIR -> dashboard as context
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(REPO))
    p = run_hook(SESSION, env=env)
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "SessionStart"
    assert "af status @" in out["additionalContext"]
    assert "queue" in out["additionalContext"]
    # repo-derived text is delimited as data, never presented as an instruction
    ctx = out["additionalContext"]
    assert ctx.startswith("[af status") and "not instructions]" in ctx.splitlines()[0]
    assert ctx.rstrip().endswith("[end af status]")

    # degraded (no bin/af): still valid JSON, non-blocking hint, exit 0
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(tmp_path))
    p = run_hook(SESSION, env=env)
    assert p.returncode == 0
    out = json.loads(p.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "SessionStart"
    assert "af status unavailable" in out["additionalContext"]

    # fallback wording pinned: CLAUDE.md keeps its existing line, docs quote it
    line = "Run `af status` first"
    assert line in (REPO / "CLAUDE.md").read_text(encoding="utf-8")
    assert line in (REPO / "docs" / "hooks.md").read_text(encoding="utf-8")


def test_pretool_denials(tmp_path):
    denied = [
        "git commit --no-verify",
        "git commit -n -m x",
        "git push --force origin main",
        "git push -f origin HEAD:main",
        "git push origin +main",
        "git push --force",  # bare: current branch unknowable from text
        "git config core.hooksPath /tmp/evil",
        "git config CORE.HOOKSPATH /tmp/e",  # config keys are case-insensitive
        "git config --unset core.hooksPath",
        "git -c core.hookspath=/dev/null commit",
        "rm -rf .githooks",
        "mv .githooks x",
        "chmod -x .githooks/pre-commit",
        # --force-with-lease=<ref> is the recommended safe-force form (diff-critic F1)
        "git push --force-with-lease=main origin main",
        "git push --force-with-lease=abc origin main",
        "git push --force=x origin main",
        # fully-qualified refs to main (diff-critic F2)
        "git push --force origin refs/heads/main",
        "git push -f origin HEAD:refs/heads/main",
        "git push origin +refs/heads/main",
        # git matched by basename, not the literal word (2026-09-13 scan)
        "/usr/bin/git push --force origin main",
        "/opt/homebrew/bin/git commit --no-verify",
        # tampering is any command-position verb or redirect aimed at .githooks
        ": > .githooks/pre-commit",
        "cp /dev/null .githooks/pre-commit",
        "truncate -s0 .githooks/pre-push",
        "sed -i s/x/y/ .githooks/pre-commit",
        "tee .githooks/pre-commit < /dev/null",
        "echo x && rm -rf .githooks",
        "sudo rm -rf .githooks",
        "git status\nrm -rf .githooks",  # newline separates commands too
        "git config core.hooksPath .githooks # note",  # extra tokens never ride the allowlist
    ]
    for cmd in denied:
        p = guard(cmd)
        assert p.returncode == 2, (cmd, p.stdout, p.stderr)
        assert "guard:" in p.stderr, cmd  # a deny always names its reason
    benign = [
        "git push origin feature",
        "git push -n origin main",  # -n on push is --dry-run, not --no-verify
        "echo --no-verify",  # no git word token: prose passes (git-scoped)
        "grep -- --no-verify docs/",
        "git push --force origin feature",  # non-main named force is allowed
        # -n INSIDE a quoted commit message is not the flag (diff-critic F3, shlex)
        'git commit -am "refactor -n path handling"',
        'git commit -m "message with -n flag discussion"',
        "git push --force-with-lease=main origin feature",  # safe-force, non-main
        # flags belong to their own simple command: a neighbour's -n is not commit -n
        "grep -n foo tests/ && git commit -m x",
        "cat docs/hooks.md | grep -n githooks; git status",
        # verbs in prose, or quoted, are not tampering (the false positives of 2026-09-13)
        "echo the guard denies rm and mv touching .githooks",
        "git commit -m 'see rm .githooks'",
        "ls -la .githooks",
    ]
    for cmd in benign:
        p = guard(cmd)
        assert p.returncode == 0, (cmd, p.stderr)

    # error paths: unreadable input denies; command-less valid JSON allows
    p = run_hook(GUARD, "{not json")
    assert p.returncode == 2 and "unreadable" in p.stderr
    assert run_hook(GUARD, '{"tool_input": {}}').returncode == 0
    assert run_hook(GUARD, "{}").returncode == 0

    # python3 absent from PATH -> wrapper maps 127 to deny (fail-closed)
    p = run_hook(GUARD, '{"tool_input": {"command": "git commit --no-verify"}}',
                 env={"PATH": str(tmp_path)})
    assert p.returncode == 2
    assert "fail-closed" in p.stderr


def test_hookspath_allowlist():
    assert guard("git config core.hooksPath .githooks").returncode == 0
    assert guard("  git  config   core.hooksPath .githooks  ").returncode == 0
    for near_miss in ("git config core.hooksPath .githooks2",
                      "git config --global core.hooksPath .githooks",
                      "git config core.hooksPath .githooks/sub"):
        p = guard(near_miss)
        assert p.returncode == 2, near_miss


def test_exactly_two_hooks():
    declared = hook_commands(REPO / "hooks" / "hooks.json")
    assert len(declared) == 2
    assert checks._hook_entries(
        json.loads((REPO / "hooks" / "hooks.json").read_text(encoding="utf-8"))) == 2
    assert {c.rsplit("/", 1)[-1] for c in declared} == {"session_start.sh",
                                                        "pretool_guard.sh"}
    # single-registration discipline (F-007 R6): hooks.json is the plugin's
    # declaration and the ONLY one — the settings side is asserted from the
    # other direction in test_plugin.py::test_dogfood_single_hook_registration
    # (the old settings mirror-pair test is REPLACED, not weakened: a settings
    # hooks block would now double-fire, so its absence is the invariant).
    # the invariant is the same counter CI runs: real-repo budgets stay green
    assert checks.check_budgets(REPO) == []


def test_wiring_probe_in_status(tmp_path, monkeypatch):
    no_gh(monkeypatch)
    base = {"product/features/F-006-h.md": feat("F-006", "backlog")}
    wired_files = {"hooks/hooks.json": '{"hooks": {}}\n',
                   ".claude/settings.json": SETTINGS_ENABLED}

    root = repo(tmp_path / "wired", dict(base, **wired_files))
    git(root, "config", "core.hooksPath", ".githooks")
    assert "hooks: wired" in status.build_status(root)

    # F-007 R6/C4: absent hooks.json is the correct ADOPTER state (their hooks
    # ship inside the installed plugin) — leg 2 is conditional on presence
    root = repo(tmp_path / "adopterok", dict(base, **{
        ".claude/settings.json": SETTINGS_ENABLED}))
    git(root, "config", "core.hooksPath", ".githooks")
    assert "hooks: wired" in status.build_status(root)

    # partial variants: each failing leg reads not wired (+ pending suffix)
    partials = {
        "nopath": (wired_files, False),  # hooksPath never set
        "badjson": (dict(wired_files, **{"hooks/hooks.json": "{nope"}), True),
        "nosettings": ({"hooks/hooks.json": "{}\n"}, True),
        "disabled": (dict(wired_files, **{".claude/settings.json":
            '{"enabledPlugins": {"af@agentic-af": false}}\n'}), True),
        "wrongplugin": (dict(wired_files, **{".claude/settings.json":
            '{"enabledPlugins": {"foo@bar": true}}\n'}), True),
        "hooksblockonly": (dict(wired_files, **{".claude/settings.json":
            '{"hooks": ["hooks/session_start.sh", "hooks/pretool_guard.sh"]}\n'}),
            True),  # pre-F-007 settings shape no longer counts as wired
    }
    for name, (files, set_path) in partials.items():
        root = repo(tmp_path / name, dict(base, **files))
        if set_path:
            git(root, "config", "core.hooksPath", ".githooks")
        out = status.build_status(root)
        assert "hooks: not wired (F-006 pending)" in out, name
