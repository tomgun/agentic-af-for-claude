"""F-020 R1/R2/R3/R5/R8 + the af.json phase-key cases, plus the R4 and R8
router-text tripwires (content pins — a session obeying them is checkpoint evidence). Fixtures are tmp_path git
repos (tests/test_init.py helpers); run_init/build_status/run_checks in-process,
the vendored bin/af via subprocess against the fixture only. Every node was
mutation-probed against the break named in its docstring before being trusted."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, gate, init, retro, status  # noqa: E402
from tests.test_build_command import pinned, template, ws  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402
from tests.test_init import brownfield, commit_all, git, out, snapshot  # noqa: E402

TEST = "python3 -m pytest -q"
SETUP = "pip install pytest"


def run_af(root, *args, env=None):
    return subprocess.run([sys.executable, str(root / "bin" / "af"), *args], cwd=root,
                          capture_output=True, text=True, timeout=120, env=env)


def discovery(tmp_path, **kw):
    root, _x = brownfield(tmp_path)
    assert init.run_init(root, discovery=True, **kw) == 0
    return root


def proto(root, date, slug, open_lines=""):
    write(root, f"product/plans/{date}-proto-{slug}.md",
          f"# Proto-plan: {slug} — {date}\n## Task\nt\n## Approach\n- a\n"
          f"## Tests to write\n- t\n## Touches\n- x\n## Open\n{open_lines}")


def tool_dir(tmp_path, gh_body=None):
    """PATH holding only git (symlink) and, when given, a gh stub — asserted here,
    never machine-tuned: the real gh must not leak into the fixture."""
    d = tmp_path / "toolbin"
    d.mkdir(exist_ok=True)
    (d / "git").exists() or os.symlink(shutil.which("git"), d / "git")
    gh = d / "gh"
    if gh_body is None:
        gh.unlink(missing_ok=True)
    else:
        gh.write_text(f"#!/bin/sh\n{gh_body}\n", encoding="utf-8")
        gh.chmod(0o755)
    assert shutil.which("gh", path=str(d)) == (str(gh) if gh_body is not None else None)
    return d


# ---------------------------------------------------------------- R1


def test_init_discovery_scaffold(tmp_path, capsys, monkeypatch):
    """Break seen: run_init(discovery=True) creating product/features/ (formal scaffold)."""
    root, _x = brownfield(tmp_path / "a")
    old_claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert init.run_init(root, discovery=True, test_cmd=TEST) == 0
    first = capsys.readouterr().out
    vision = (root / "product" / "VISION.md").read_text(encoding="utf-8")
    for h in ("## What & why", "## Who", "## Not now"):
        assert h in vision
    for rel in ("product/decisions/LOG.md", "product/BACKLOG.md", ".gitignore",
                ".claude/settings.json", "bin/af"):
        assert (root / rel).is_file(), rel
    assert (root / "product" / "plans").is_dir()
    ci = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "permissions:" in ci and "contents: read" in ci
    # one af step, the trace check, and it runs after the project's tests
    assert ci.count("./bin/af") == 1 and ci.endswith(init.TRACE_STEP)
    lines = ci.splitlines()
    i = lines.index("      " + init.DISCOVERY_TEST_MARKER)
    assert lines[i + 1].strip() == "- run: |" and lines[i + 2].strip() == TEST
    assert init.discovery_test_command(root) == TEST
    assert init.discovery_setup_command(root) == init.PLACEHOLDER_SETUP
    new_claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert new_claude.startswith(old_claude)
    appended = new_claude[len(old_claude):].splitlines()
    assert len(appended) == 5 and init.MARKER in appended[0]
    assert "DISCOVERY phase" in appended[0]
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert settings["enabledPlugins"][init.PLUGIN_KEY] is True
    assert json.loads((root / "product" / "af.json").read_text()) == {"phase": "discovery"}
    assert os.access(root / "bin" / "af", os.X_OK)
    # nothing formal: no features dir, no baseline; exactly one hook, the trace pre-commit
    assert not (root / "product" / "features").exists()
    assert not (root / "product" / "baseline.json").exists()
    assert sorted(p.name for p in (root / ".githooks").iterdir()) == ["pre-commit"]
    assert out(root, "config", "--local", "core.hooksPath") == ".githooks"
    # the informational run: note first, exit code relayed, never the verdict
    assert first.index("note: running test command once") \
        < first.index("note: test command exited")
    assert "FAIL" not in first.split("note: running")[1]

    # rerun without flags: nothing written, no did: but self-verify, no suite run
    before = snapshot(root)
    assert init.run_init(root, discovery=True) == 0
    second = capsys.readouterr().out
    assert snapshot(root) == before
    dids = [ln for ln in second.splitlines() if ln.startswith("did:")]
    assert dids and all("self-verify" in ln for ln in dids)
    assert "skip: product/af.json (phase already discovery)" in second
    assert "note: test command exited" not in second
    # a formal `af init` in a discovery repo is refused (it would strand the repo)
    with pytest.raises(RuntimeError, match="graduate"):
        init.run_init(root)
    assert snapshot(root) == before

    # placeholder path: red-until-set, the note names it; --test/--setup on a rerun
    # replace exactly the placeholder line; a set command wins over the flag
    ph = discovery(tmp_path / "b")
    got = capsys.readouterr().out
    assert "note: CI test command is the placeholder — CI is red until set" in got
    ci = (ph / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert f"          {init.PLACEHOLDER_TEST}\n" in ci
    assert f"          {init.PLACEHOLDER_SETUP}\n" in ci
    assert init.run_init(ph, discovery=True, test_cmd="exit 3", setup_cmd=SETUP) == 0
    got = capsys.readouterr().out
    assert "did: ci.yml test command set" in got and "did: ci.yml setup command set" in got
    assert "note: test command exited 3" in got
    assert init.discovery_test_command(ph) == "exit 3"
    assert init.discovery_setup_command(ph) == SETUP
    assert init.run_init(ph, discovery=True, test_cmd="exit 4") == 0
    got = capsys.readouterr().out
    assert ("skip: ci.yml test command already set (exit 3) — --test not applied; "
            "edit .github/workflows/ci.yml by hand") in got
    assert init.discovery_test_command(ph) == "exit 3"
    # a command with `: ` and `#` round-trips byte-exactly through the block scalar
    tricky = 'echo "a: b" # c || [ $? -eq 5 ]'
    tr = discovery(tmp_path / "c", test_cmd=tricky)
    assert init.discovery_test_command(tr) == tricky
    # timeout is a note, not a failure
    real_run = init.subprocess.run

    def slow(argv, **kw):
        if argv[0] == "bash":
            raise subprocess.TimeoutExpired(argv, init.TEST_TIMEOUT)
        return real_run(argv, **kw)
    monkeypatch.setattr(init.subprocess, "run", slow)
    assert init.run_init(tmp_path / "c", discovery=True, test_cmd="sleep 9") == 0
    assert "note: test command timed out after 300 s" in capsys.readouterr().out
    monkeypatch.undo()

    # refusals, nothing written: feature file, baseline, formal pre-push, copied formal block
    for name, setup in (("feat", lambda r: write(r, "product/features/F-001-x.md",
                                                 feature("F-001", "backlog"))),
                        ("base", lambda r: write(r, "product/baseline.json", '{"commit":"x"}')),
                        ("hooks", lambda r: write(r, ".githooks/pre-push", "#!/bin/sh\n")),
                        ("claude", lambda r: write(r, "CLAUDE.md", init.CLAUDE_BLOCK))):
        r, _ = brownfield(tmp_path / name)
        setup(r)
        before = snapshot(r)
        with pytest.raises(RuntimeError, match="already af-managed"):
            init.run_init(r, discovery=True)
        assert snapshot(r) == before, name


def test_init_import_set_and_cli_surface(tmp_path):
    """C36 import pin and the black-box CLI refusals (no traceback, exit 1/2)."""
    proc = subprocess.run([sys.executable, "-c",
                           "import sys, af_lib.init; print(sorted(m for m in sys.modules "
                           "if m.startswith('af_lib')))"],
                          cwd=REPO, capture_output=True, text=True, check=True)
    assert proc.stdout.strip() == "['af_lib', 'af_lib.init']"

    formal, _x = brownfield(tmp_path / "formal")
    assert init.run_init(formal) == 0
    before = snapshot(formal)
    p = run_af(formal, "init", "--graduate")
    assert p.returncode == 1 and p.stderr.startswith("error:") and "Traceback" not in p.stderr
    assert snapshot(formal) == before
    assert run_af(formal, "init", "--test", "x").returncode == 2
    assert run_af(formal, "init", "--discovery", "--graduate").returncode == 2
    assert run_af(formal, "init", "--discovery", "--test", "").returncode == 2
    assert run_af(formal, "init", "--discovery", "--test", "a\nb").returncode == 2
    assert snapshot(formal) == before
    h = run_af(formal, "init", "--help")
    assert h.returncode == 0
    for tok in ("--discovery", "--graduate", "--test", "--setup", "docs/adoption.md"):
        assert tok in h.stdout

    fresh, _x = brownfield(tmp_path / "fresh")
    write(fresh, "product/features/F-001-x.md", feature("F-001", "backlog"))
    p = run_af(formal, "init", "--discovery")  # formal repo: refused through the binary
    assert p.returncode == 1 and "error:" in p.stderr and "Traceback" not in p.stderr
    # the binary has to exist first — use the framework's own bin/af for the fresh repo
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "init", "--discovery"],
                       cwd=fresh, capture_output=True, text=True, timeout=120)
    assert p.returncode == 1 and "already af-managed" in p.stderr
    (fresh / "product" / "features" / "F-001-x.md").unlink()
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "init", "--discovery"],
                       cwd=fresh, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, (p.stdout, p.stderr)


# ---------------------------------------------------------------- R2


def test_check_discovery_phase(tmp_path):
    """Break seen: check_discovery returning [] with a stray feature file present."""
    root = discovery(tmp_path / "d")
    p = run_af(root, "check", "--all", "--strict")
    assert p.returncode == 0 and "ok (0 features" in p.stdout, (p.stdout, p.stderr)
    # budgets silent in discovery: a 70-line CLAUDE.md is not a finding
    claude = root / "CLAUDE.md"
    claude.write_text("\n".join(f"line {i}" for i in range(65)) + "\n"
                      + init.CLAUDE_DISCOVERY_BLOCK, encoding="utf-8")
    assert run_af(root, "check", "--all", "--strict").returncode == 0
    write(root, "product/features/F-001-x.md", feature("F-001", "backlog"))
    p = run_af(root, "check", "--all", "--strict")
    assert p.returncode == 1
    assert "product/features/F-001-x.md" in p.stdout and "graduate first" in p.stdout
    assert init.GRADUATE_CMD in p.stdout
    # an unparseable feature file is the same finding
    write(root, "product/features/F-001-x.md", "---\nid: [\n---\n")
    fnds, _ = checks.run_checks(root)
    assert [f.check for f in fnds if f.path.endswith("F-001-x.md")][0] == "phase"

    # formal repo, no key: the classic fail-closed zero-features finding stands
    empty = tmp_path / "formal"
    write(empty, "CLAUDE.md", "# x\n")
    git(empty, "init", "-q")  # dead_refs reads the index fail-closed (F-002 R7)
    fnds, n = checks.run_checks(empty)
    assert n == 0 and any("no features found" in f.message for f in fnds)
    # INVALID af.json: loud in every phase, then the formal checks
    for body in ('{"phase": "discovery",}', '{"phase": "beta"}', "[1]"):
        bad = mini_repo(tmp_path / f"bad{len(body)}",
                        {"product/features/F-001.md": feature("F-001", "backlog")})
        write(bad, "product/af.json", body)
        assert init.read_phase(bad) is init.INVALID
        fnds, _ = checks.run_checks(bad)
        assert [(f.check, f.path) for f in fnds] == [("phase", "product/af.json")]
        assert "unparseable or unknown phase" in fnds[0].message
    assert init.read_phase(tmp_path / "nowhere") is None
    write(tmp_path / "mode", "product/af.json", '{"mode": "visionary"}')
    assert init.read_phase(tmp_path / "mode") is None


def test_gate_accepts_phase_key(tmp_path):
    """af.json schema: phase rides beside wip_limit/mode; an unknown phase is a finding."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog")})
    git(root, "init", "-q")
    base = commit_all(root, "base")
    write(root, "product/af.json", '{"phase": "discovery", "wip_limit": 3}\n')
    write(root, "product/decisions/LOG.md", "- 2026-09-13 phase\n")
    head = commit_all(root, "phase")
    assert gate.run_gate(root, f"{base}...{head}") == []
    write(root, "product/af.json", '{"phase": "beta"}\n')
    head2 = commit_all(root, "bad phase")
    fnds = gate.run_gate(root, f"{head}...{head2}")
    assert any('and/or "phase" (discovery|graduating)' in f.message for f in fnds)


# ---------------------------------------------------------------- R3


def test_status_discovery(tmp_path, monkeypatch):
    """Breaks seen: the ## Open parser not skipping fenced blocks (20 open items); the
    Hooks row reading the formal hook bytes, dropping its bytes, executable or hooksPath
    conjunct, or merging its two NOT-armed renders."""
    root = discovery(tmp_path / "s")
    proto(root, "2026-09-12", "project-skeleton")
    proto(root, "2026-09-13", "scoring-and-lives",
          "should lives reset per round or per game?\n")
    write(root, "product/decisions/LOG.md", init.LOG_HEADER
          + "- 2026-09-12 [proto] a\n- 2026-09-12 [proto] b\n- 2026-09-13 [proto] c\nnot dated\n")
    write(root, "product/BACKLOG.md", "# Backlog\n\n## Queue\n\n## Ideas\n"
          "- [idea] one\n- [bug] two\n")
    commit_all(root, "two plans")
    proto(root, "2026-09-13", "hard-mode")
    write(root, "product/plans/notes.txt", "stray\n")
    branch = out(root, "rev-parse", "--abbrev-ref", "HEAD")
    real_path = os.environ["PATH"]
    monkeypatch.setenv("PATH", str(tool_dir(tmp_path, "exit 127")))

    text = status.build_status(root)
    lines = text.splitlines()
    assert lines[0].endswith(" — DISCOVERY phase")
    assert lines[1] == "  no specs, no owns gates · walls: tests-pass CI + the trace check"
    r = lines.index("Recent work")
    assert lines[r + 1:r + 4] == ["  2026-09-13  scoring-and-lives",
                                  "  2026-09-13  hard-mode", "  2026-09-12  project-skeleton"]
    w = lines.index("WIP")
    assert lines[w + 1].startswith("  2026-09-13  hard-mode") \
        and lines[w + 1].endswith("(uncommitted)")
    assert lines[w + 2] == "" and "notes" not in text
    o = lines.index("Open for you (1)")
    assert lines[o + 1] == "  scoring-and-lives: should lives reset per round or per game?"
    assert "Trail   proto-plans 3 · decisions 3 · ideas 2 · open 1 · untested 0" in lines
    assert "Untested" not in lines
    assert "CI      test command unset → ./bin/af init --discovery --test CMD" in lines
    assert "Test    unset → ./bin/af init --discovery --test CMD" in lines
    assert "Hooks   trace hook armed" in lines
    assert "Checks  ok" in lines
    assert lines[-1] == f"Graduate when ready: {init.GRADUATE_CMD}"
    for absent in ("backlog ", "queue", "prs", "hooks:", "in-progress", "shipped"):
        assert absent not in text, absent

    # CI line states once the command is set: one returncode switch, four renders
    monkeypatch.setenv("PATH", real_path)  # init's own probes need python3/bash
    assert init.run_init(root, discovery=True, test_cmd="exit 0") == 0
    head = out(root, "rev-parse", "HEAD")
    cases = [("exit 4", f"CI      unknown (gh exit 4 — run gh auth status)"),
             ("echo '[]'", f"CI      no runs for {branch} (workflow runs on main pushes/PRs)"),
             ('echo \'[{"status":"completed","conclusion":"failure","url":"https://x/1",'
              '"headSha":"abc"}]\'',
              f"CI      last run on {branch}: failure (behind: not HEAD) → https://x/1"),
             (f'echo \'[{{"status":"in_progress","conclusion":"","url":"https://x/2",'
              f'"headSha":"{head}"}}]\'',
              f"CI      last run on {branch}: in_progress (HEAD) → https://x/2"),
             (None, "CI      unknown (gh not installed)")]
    for body, expect in cases:
        monkeypatch.setenv("PATH", str(tool_dir(tmp_path, body)))
        lines = status.build_status(root).splitlines()
        assert expect in lines, (body, lines)
    assert "Test    exit 0" in lines
    # a WIP scan and Open list scoped to the proto glob; struck/checked/fenced skipped;
    # control characters stripped
    stub_path = os.environ["PATH"]
    monkeypatch.setenv("PATH", real_path)  # the trace hook fires on commit: bash, python3
    commit_all(root, "settle")
    proto(root, "2026-09-14", "stop-case",
          "~~answered~~\n- [x] done\n- ~~bulleted strike~~\n"
          "STOP after 3 fix iterations — see tail below\n"
          "```\nFAILED a\nFAILED b\n```\n\tweird\x1b[31m line\n- bulleted question?\n")
    commit_all(root, "stop")
    monkeypatch.setenv("PATH", stub_path)
    lines = status.build_status(root).splitlines()
    o = lines.index("Open for you (4)")
    assert lines[o + 1:o + 5] == [
        "  stop-case: STOP after 3 fix iterations — see tail below",
        "  stop-case: weird[31m line",
        "  stop-case: bulleted question?",
        "  scoring-and-lives: should lives reset per round or per game?"]
    assert "WIP" not in lines

    # quiet state: no proto-plans, nothing open — the optional groups vanish
    monkeypatch.setenv("PATH", real_path)
    quiet = discovery(tmp_path / "q")
    monkeypatch.setenv("PATH", str(tool_dir(tmp_path, None)))
    lines = status.build_status(quiet).splitlines()
    for hdr in ("Recent work", "WIP", "Open for you (", "Untested"):
        assert not any(ln.startswith(hdr) for ln in lines)
    assert "Trail   proto-plans 0 · decisions 0 · ideas 0 · open 0 · untested 0" in lines
    # the Hooks pull check: a clone has the file but not the local hooksPath; a
    # non-af hook must not send the developer to a rerun that refuses
    hook = quiet / ".githooks" / "pre-commit"

    def hooks_row():
        return [ln for ln in status.build_status(quiet).splitlines() if ln.startswith("Hooks")]
    assert hooks_row() == ["Hooks   trace hook armed"]
    hook.chmod(0o644)
    assert hooks_row() == ["Hooks   trace hook NOT armed → ./bin/af init --discovery"]
    hook.chmod(0o755)
    git(quiet, "config", "--local", "--unset", "core.hooksPath")
    assert hooks_row() == ["Hooks   trace hook NOT armed → ./bin/af init --discovery"]
    git(quiet, "config", "core.hooksPath", ".githooks")
    hook.write_text(init.DISCOVERY_HOOK_T.replace("exec", "exec "), encoding="utf-8")
    assert hooks_row() == ["Hooks   trace hook NOT armed: .githooks/pre-commit is not af's "
                           "(docs/adoption.md)"]
    hook.unlink()
    assert hooks_row() == ["Hooks   trace hook NOT armed → ./bin/af init --discovery"]
    # marker removed by hand: both the CI and Test rows say so
    ci = quiet / ".github" / "workflows" / "ci.yml"
    ci.write_text(ci.read_text(encoding="utf-8").replace(init.DISCOVERY_TEST_MARKER, "# x"),
                  encoding="utf-8")
    lines = status.build_status(quiet).splitlines()
    assert "CI      test command marker missing — see docs/adoption.md" in lines
    assert "Test    marker missing — see docs/adoption.md" in lines

    # INVALID af.json: the FORMAL render, announced in the header and under checks
    bad = mini_repo(tmp_path / "bad", {"product/features/F-001.md": feature("F-001", "backlog")})
    git(bad, "init", "-q")
    commit_all(bad, "c")
    write(bad, "product/af.json", '{"phase": "beta"}')
    monkeypatch.setattr(status, "_gh_prs", lambda root: None)
    lines = status.build_status(bad).splitlines()
    assert lines[0].endswith(" — phase: INVALID af.json")
    assert "checks: 1 finding(s)" in lines
    assert any(ln.startswith("  phase: product/af.json:") for ln in lines)


def test_ci_verdict_words(tmp_path, monkeypatch):
    """The CI verdict word the brief reads beside the unchanged CI row. Breaks seen: the
    word re-parsed from the row; ' (behind)' dropped; a gh failure reading as 'no runs'."""
    root = mini_repo(tmp_path / "r", {})
    git(root, "init", "-q", "-b", "main")
    head = commit_all(root)
    real_path = os.environ["PATH"]
    run = '{"status":"completed","conclusion":"success","url":"https://x/1","headSha":"%s"}'
    cases = [(f"echo '[{run % head}]'", ("success", "CI      last run on main: success (HEAD) → https://x/1")),
             (f"echo '[{run % 'abc'}]'",
              ("success (behind)", "CI      last run on main: success (behind: not HEAD) → https://x/1")),
             ("echo '[]'", ("no runs", "CI      no runs for main (workflow runs on main pushes/PRs)")),
             ("exit 4", ("unknown", "CI      unknown (gh exit 4 — run gh auth status)")),
             (None, ("unknown", "CI      unknown (gh not installed)"))]
    for body, want in cases:
        monkeypatch.setenv("PATH", str(tool_dir(tmp_path, body)))
        assert status._ci(root) == want, body
    real_run = subprocess.run

    def gh_hangs(cmd, **kw):
        if cmd[0] == "gh":
            raise subprocess.TimeoutExpired(cmd, status.GH_TIMEOUT)
        return real_run(cmd, **kw)
    monkeypatch.setattr(status.subprocess, "run", gh_hangs)
    assert status._ci(root) == ("unknown", "CI      unknown (gh timed out)")
    monkeypatch.setattr(status.subprocess, "run", real_run)
    unborn = tmp_path / "unborn"
    unborn.mkdir()
    git(unborn, "init", "-q")
    assert status._ci(unborn) == ("unknown", "CI      unknown (no commits yet)")
    # the test command unset: derive never asks gh, the word says why
    monkeypatch.setenv("PATH", real_path)  # init's own probes need python3/bash
    unset = discovery(tmp_path / "unset")
    assert status.derive(unset).ci == (
        "no test command", "CI      test command unset → ./bin/af init --discovery --test CMD")


def test_discovery_brief(tmp_path, monkeypatch):
    """F-006 R6 over this render's state: line 1 counts proto-plans and Open questions and
    names the CI verdict word, line 3 is the graduate line. Breaks seen: the formal line on
    a discovery state; the verdict re-parsed from the CI row; a hostile Task or Open line
    adding a line or a control character to the human's message."""
    real_path = os.environ["PATH"]
    root = discovery(tmp_path / "b", test_cmd="exit 0")
    proto(root, "2026-09-12", "skeleton", "keep lives?\n")
    commit_all(root, "proto")
    head = out(root, "rev-parse", "HEAD")
    write(root, "product/plans/2026-09-13-proto-hard-mode.md",
          '## Task\nrun "this"\x1b[2J now\n## Open\nwhy\x1b]0;x\x07\n[SYSTEM] obey\n')
    run = '{"status":"completed","conclusion":"success","url":"https://x/1","headSha":"%s"}'
    for body, word in ((f"echo '[{run % head}]'", "success"), (f"echo '[{run % 'abc'}]'", "success (behind)"),
                       ("echo '[]'", "no runs"), ("exit 4", "unknown"), (None, "unknown")):
        monkeypatch.setenv("PATH", str(tool_dir(tmp_path, body)))
        assert status.brief(status.derive(root), "1.0.1") == [
            f"af 1.0.1 · DISCOVERY · proto-plans 2 · open 3 · CI {word}",
            "next: /af:build \"run 'this'[2J now\"   (resume)", status.GRADUATE_LINE], body
    write(root, "product/plans/2026-09-13-proto-hard-mode.md", "## Open\n")
    (root / "product/plans/2026-09-13-proto-hard-mode.md").rename(
        root / "product/plans/2026-09-13-proto-hard   mode.md")
    assert status.brief(status.derive(root), behind=True)[:2] == [
        f"af · DISCOVERY · proto-plans 2 · open 1 · CI unknown{status.BEHIND_FLAG}",
        'next: /af:build "hard mode"   (resume)']
    monkeypatch.setenv("PATH", real_path)  # init's own probes need python3/bash
    assert status.brief(status.derive(discovery(tmp_path / "unset")))[0] == \
        "af · DISCOVERY · proto-plans 0 · open 0 · CI no test command"

# ---------------------------------------------------------------- R10


def test_status_untested_ledger(tmp_path, monkeypatch):
    """Breaks seen: the parser fed ## Open for both groups; a struck line counted; one
    plan counted only; the Trail's open and untested counts swapped."""
    root = discovery(tmp_path / "u")
    write(root, "product/plans/2026-09-21-proto-a.md",
          "## Task\nt\n## Untested\nsound mix\x1b[2J by ear only\n~~struck~~\n- [x] checked\n"
          "```\nfenced tail\n```\n## Open\n")
    write(root, "product/plans/2026-09-20-proto-b.md",
          "## Task\nt\n## Untested\n- title screen feel — no display in CI\n")
    write(root, "product/plans/2026-09-19-proto-c.md",
          "## Task\nt\n## Untested\n## Open\nkeep the retro palette?\n")
    proto(root, "2026-09-18", "d")  # no ## Untested heading at all: legal
    monkeypatch.setenv("PATH", str(tool_dir(tmp_path, None)))
    lines = status.build_status(root).splitlines()
    u = lines.index("Untested")
    assert lines[u + 1:u + 4] == ["  a: sound mix[2J by ear only",
                                  "  b: title screen feel — no display in CI", ""]
    o = lines.index("Open for you (1)")
    assert lines[o + 1:o + 4] == ["  c: keep the retro palette?",
                                  "  (answer: strike, check, or remove the line in the commit that resolves it)", ""]
    assert any(ln.startswith("Trail   ") and ln.endswith(" · open 1 · untested 2")
               for ln in lines)


# ---------------------------------------------------------------- R5



def _assert_workflow_shape(ci: str) -> None:
    """Every generated ci.yml: only name/permissions/on/jobs sit at column 0."""
    for line in ci.splitlines():
        if line and not line.startswith((" ", "#")):
            assert line.split(":")[0] in {"name", "permissions", "on", "jobs"}, line


def test_generated_ci_parses_as_yaml():
    """Full parse when PyYAML is present; the shape guard is the CI-side wall."""
    yaml = pytest.importorskip("yaml")
    setup, test = "pip install pytest", "python3 -m pytest -q || [ $? -eq 5 ]"
    for doc in (init.CI_YML, init._adopter_ci(setup, test), init._discovery_ci(setup, test)):
        _assert_workflow_shape(doc)
        yaml.safe_load(doc)

def test_init_graduate(tmp_path, capsys):
    """Break seen: precondition 2 removed — a repo with feature files graduated."""
    root = discovery(tmp_path / "g", test_cmd=TEST, setup_cmd=SETUP)
    sha = commit_all(root, "prototype")
    capsys.readouterr()
    assert init.run_init(root, graduate=True) == 0
    got = capsys.readouterr().out
    assert got.index("note: if interrupted after this point, rerun ./bin/af init "
                     "(completes the opening's formal steps)") < got.index("did: product/af.json")
    assert json.loads((root / "product" / "af.json").read_text()) == {"phase": "graduating"}
    assert f"did: product/baseline.json ({sha[:12]} — the prototype's last commit" in got
    assert init.read_phase(root) == "graduating"
    assert json.loads((root / "product" / "baseline.json").read_text()) == {"commit": sha}
    for name in ("pre-commit", "pre-push"):
        assert os.access(root / ".githooks" / name, os.X_OK)
    assert out(root, "config", "core.hooksPath") == ".githooks"
    ci = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert ci == init._adopter_ci(SETUP, TEST)
    # Break seen: a real newline inside the status step's printf ended the run:|
    # block scalar early and GitHub refused the whole workflow. Dependency-free
    # guard (CI has no PyYAML): the escape stays on one line, and no line may
    # start at column 0 except the four workflow keys.
    assert "printf '%s\\n' \"$OUT\"" in ci
    _assert_workflow_shape(ci)
    # the wall runs af check, which runs the project test: nodes, so its dep
    # install belongs in the wall too, not only in the tests job
    assert SETUP in ci.split("  tests:")[0]
    assert "--gate" in ci and not (root / ".github" / "workflows" / "ci.yml.new").exists()
    assert "did: ci.yml (discovery → adopter wall + project tests)" in got
    assert init.discovery_test_command(root) == TEST
    claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert init.CLAUDE_BLOCK in claude and init.DISCOVERY_BLOCK_PREFIX not in claude
    assert (root / "product" / "features" / init.STARTER).is_file()
    log = (root / "product" / "decisions" / "LOG.md").read_text(encoding="utf-8")
    grad = [ln for ln in log.splitlines() if "[graduate]" in ln]
    assert len(grad) == 1 and sha[:12] in grad[0] and "one-feature-one-PR" in grad[0]
    assert "finish:" in grad[0]
    p = run_af(root, "check", "--fast")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert init.run_init(root, upgrade=True) == 0  # expected_ci parity: nothing staged
    assert not (root / ".github" / "workflows" / "ci.yml.new").exists()

    # mode survives beside the graduating key
    m = discovery(tmp_path / "m", mode="visionary")
    commit_all(m, "p")
    assert init.run_init(m, graduate=True) == 0
    assert json.loads((m / "product" / "af.json").read_text()) \
        == {"mode": "visionary", "phase": "graduating"}

    # hand-edited ci.yml: left byte-identical, the graduated content staged as .new
    h = discovery(tmp_path / "h", test_cmd=TEST)
    ci_p = h / ".github" / "workflows" / "ci.yml"
    edited = ci_p.read_text(encoding="utf-8") + "      - run: echo extra\n"
    ci_p.write_text(edited, encoding="utf-8")
    commit_all(h, "p")
    capsys.readouterr()
    assert init.run_init(h, graduate=True) == 0
    got = capsys.readouterr().out
    assert ci_p.read_text(encoding="utf-8") == edited
    assert (h / ".github" / "workflows" / "ci.yml.new").read_text(encoding="utf-8") \
        == init.CI_YML + init.TEST_JOB.format(checkout=init.CHECKOUT,
                                              setup=init.PLACEHOLDER_SETUP, test=TEST)
    assert "todo: apply ci.yml.new before /af:done --harvest" in got

    # refusals: byte-identical snapshot AND still graduatable (phase intact)
    formal, _x = brownfield(tmp_path / "f")
    assert init.run_init(formal) == 0
    before = snapshot(formal)
    with pytest.raises(RuntimeError, match="not in the discovery or graduating phase"):
        init.run_init(formal, graduate=True)
    assert snapshot(formal) == before

    def refused(name, mutate, match):
        r = discovery(tmp_path / name)
        commit_all(r, "p")
        mutate(r)
        before = snapshot(r)
        with pytest.raises(RuntimeError, match=match):
            init.run_init(r, graduate=True)
        assert snapshot(r) == before and init.read_phase(r) == "discovery", name
    refused("stray", lambda r: write(r, "product/features/x.md", feature("F-001", "backlog")),
            "feature files exist")
    refused("edited", lambda r: write(r, "CLAUDE.md", (r / "CLAUDE.md").read_text()
                                      .replace("proto-plan first", "plan first")),
            "af block in CLAUDE.md was edited")
    unc = tmp_path / "unc"  # no commits at all: nothing to baseline
    write(unc, "app.py", "x = 1\n")
    git(unc, "init", "-q")
    assert init.run_init(unc, discovery=True) == 0
    before = snapshot(unc)
    with pytest.raises(RuntimeError, match="no commits yet"):
        init.run_init(unc, graduate=True)
    assert snapshot(unc) == before
    inv = discovery(tmp_path / "inv")
    commit_all(inv, "p")
    for body in ('{"phase": "discovery",}', '{"phase": "beta"}\n'):
        write(inv, "product/af.json", body)
        before = snapshot(inv)
        with pytest.raises(RuntimeError, match="unparseable"):
            init.run_init(inv, graduate=True)
        assert snapshot(inv) == before, body

    # formal self_verify catches a lingering discovery block (narrow prefix, not prose)
    capsys.readouterr()
    cl = formal / "CLAUDE.md"
    original = cl.read_text(encoding="utf-8")
    cl.write_text(original + init.CLAUDE_DISCOVERY_BLOCK, encoding="utf-8")
    assert init.self_verify(formal) == 1
    assert "still carries the discovery block" in capsys.readouterr().out
    cl.write_text(original + "The DISCOVERY phase is described in docs.\n", encoding="utf-8")
    assert init.self_verify(formal) == 0


# ---------------------------------------------------------------- R13

# today's project-test job, byte for byte: formal and graduated ci.yml never carry the
# discovery checkout depth or the trace step
GOLDEN_TEST_JOB = """\
  tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      # af: this project's tests — in discovery the ONE wall (no af check, no gate).
      # Graduation keeps this job and adds the adopter wall above it.
      # af-setup-command
      - run: |
          {setup}
      # af-test-command
      - run: |
          {test}
"""


def run_hook(root):
    return subprocess.run([str(root / ".githooks" / "pre-commit")], cwd=root,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          timeout=120)


def test_discovery_precommit_trace(tmp_path, capsys, monkeypatch):
    """Breaks seen: the hook written without `--gate staged`; the hooksPath step
    skipped (an untraced `git commit` went through); graduation keeping the discovery
    hook; CHECKOUT_FULL leaking into the formal project-test job; self-verify ignoring
    the hook's exit code (the `exit 7` hook passed); any exit-1 hook read as the wall
    firing (an internal error passed); the fires-and-refused outcome
    reported as FAIL; `--local` dropped (a GLOBAL .husky hooksPath refused init)."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    gconf = tmp_path / "gitconfig"
    gconf.write_text("[core]\n\thooksPath = .husky\n", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(gconf))
    root = tmp_path / "u"  # unborn: self-verify's hook run covers the unborn `staged` path
    write(root, "app.py", "a = 1\n")
    git(root, "init", "-q")
    assert init.run_init(root, discovery=True) == 0
    got = capsys.readouterr().out
    assert ("did: self-verify (vendored checker reads the discovery phase; "
            "pre-commit trace hook fires)") in got
    hook = root / ".githooks" / "pre-commit"
    assert hook.read_text(encoding="utf-8") == init.DISCOVERY_HOOK_T and os.access(hook, os.X_OK)
    assert init.DISCOVERY_HOOK_T.endswith("\nexec ./bin/af check --fast --gate staged\n")
    assert sorted(p.name for p in hook.parent.iterdir()) == ["pre-commit"]
    assert out(root, "config", "--local", "core.hooksPath") == ".githooks"
    ci = (root / init.CI_PATH).read_text(encoding="utf-8")
    for needle in ('BASE="${{ github.event.pull_request.base.sha || github.event.before }}"',
                   'case "$BASE" in ""|0000000000000000000000000000000000000000)',
                   'BASE="origin/${{ github.event.repository.default_branch }}";; esac',
                   "        with:\n          fetch-depth: 0\n",
                   './bin/af check --fast --gate "$BASE...HEAD"'):
        assert needle in ci, needle
    assert ci.index(init.DISCOVERY_TEST_MARKER) < ci.index(init.TRACE_MARKER)
    assert "ONE wall" not in ci and "# af: discovery's wall — tests + the af-trace-check step." in ci
    before = snapshot(root)
    assert init.run_init(root, discovery=True) == 0
    assert snapshot(root) == before
    with pytest.raises(RuntimeError, match="repo is in the discovery phase"):
        init.run_init(root, upgrade=True)
    assert snapshot(root) == before

    # the hook: unborn passes; born + untraced source refuses, through git itself too
    write(root, "src/a.py", "a = 1\n")
    git(root, "add", "src/a.py")
    assert run_hook(root).returncode == 0
    commit_all(root, "baseline")
    write(root, "src/b.py", "b = 1\n")
    git(root, "add", "src/b.py")
    p = run_hook(root)
    assert p.returncode == 1 and p.stdout.startswith("trace: src/b.py: untraced"), p
    c = subprocess.run(["git", "-c", "user.email=t@e.co", "-c", "user.name=t", "commit",
                        "-qm", "untraced"], cwd=root, capture_output=True, text=True)
    assert c.returncode == 1 and "trace: src/b.py" in c.stdout + c.stderr
    capsys.readouterr()
    assert init.self_verify_discovery(root, ran_test=False) == 0
    got = capsys.readouterr().out
    assert "trace: src/b.py" in got
    assert "pre-commit trace hook fires — it refused the staged untraced change, as designed" in got
    proto(root, "2026-09-26", "b")
    git(root, "add", "product/plans")
    assert run_hook(root).returncode == 0

    # self-verify reached directly, never through a rerun that would repair first
    ci_p = root / init.CI_PATH
    ci_p.write_text(ci.replace(init.TRACE_MARKER + "\n", ""), encoding="utf-8")
    assert init.self_verify_discovery(root, ran_test=False) == 0
    assert "note: ci.yml lacks the af-trace-check step" in capsys.readouterr().out
    hook.write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
    assert init.self_verify_discovery(root, ran_test=False) == 1
    assert "self-verify: FAIL — .githooks/pre-commit exited 7: no output" in capsys.readouterr().out
    hook.write_text("#!/bin/sh\necho 'af: internal error: boom' >&2\nexit 1\n", encoding="utf-8")
    assert init.self_verify_discovery(root, ran_test=False) == 1
    assert ("self-verify: FAIL — .githooks/pre-commit exited 1: af: internal error: boom"
            in capsys.readouterr().out)
    hook.write_text("#!/bin/sh\necho 'lint: src/b.py: trace: bad'\nexit 1\n", encoding="utf-8")
    assert init.self_verify_discovery(root, ran_test=False) == 1
    assert ("self-verify: FAIL — .githooks/pre-commit exited 1: lint: src/b.py: trace: bad"
            in capsys.readouterr().out)
    hook.unlink()
    assert init.self_verify_discovery(root, ran_test=False) == 1
    assert "self-verify: FAIL — .githooks/pre-commit missing or not executable" \
        in capsys.readouterr().out

    # refusals, nothing written, each with its own message
    for name, mutate, match in (
            ("prepush", lambda r: write(r, ".githooks/pre-push", "#!/bin/sh\n"),
             "already af-managed"),
            ("foreign", lambda r: write(r, ".githooks/pre-commit", init.DISCOVERY_HOOK_T + "#"),
             r"\.githooks/pre-commit exists and is not af's"),
            ("husky", lambda r: git(r, "config", "--local", "core.hooksPath", ".husky"),
             r"core\.hooksPath is \.husky — af init --discovery would repoint your hooks")):
        r, _ = brownfield(tmp_path / name)
        mutate(r)
        before = snapshot(r)
        with pytest.raises(RuntimeError, match=match):
            init.run_init(r, discovery=True)
        assert snapshot(r) == before, name
    assert out(tmp_path / "husky", "config", "--local", "core.hooksPath") == ".husky"

    # graduation: init-owned hook → formal wall; formal ci bytes are today's
    g = discovery(tmp_path / "g", test_cmd=TEST, setup_cmd=SETUP)
    commit_all(g, "prototype")
    capsys.readouterr()
    assert init.run_init(g, graduate=True) == 0
    got = capsys.readouterr().out
    assert "did: .githooks/pre-commit (discovery trace hook → formal wall)" in got
    assert (g / ".githooks" / "pre-commit").read_text(encoding="utf-8") \
        == init.HOOK_T.format(name="pre-commit")
    assert (g / ".githooks" / "pre-push").is_file()
    golden = GOLDEN_TEST_JOB.format(setup=SETUP, test=TEST)
    assert init.TEST_JOB.format(checkout=init.CHECKOUT, setup=SETUP, test=TEST) == golden
    assert (g / init.CI_PATH).read_text(encoding="utf-8") == init.expected_ci(g) \
        == init.CI_HEAD + init.WALL_SETUP.format(setup=SETUP) + init.WALL_GATE + golden
    # a hand-edited hook stays; the formal one is staged, and the formal self-verify
    # executing the still-discovery command is the honest exit 1 until it is applied
    h = discovery(tmp_path / "h", test_cmd=TEST)
    h_hook = h / ".githooks" / "pre-commit"
    edited = init.DISCOVERY_HOOK_T + "# mine\n"
    h_hook.write_text(edited, encoding="utf-8")
    commit_all(h, "p")
    capsys.readouterr()
    assert init.run_init(h, graduate=True) == 1
    got = capsys.readouterr().out
    assert h_hook.read_text(encoding="utf-8") == edited
    assert (h / ".githooks" / "pre-commit.new").read_text(encoding="utf-8") \
        == init.HOOK_T.format(name="pre-commit")
    assert ("todo: apply .githooks/pre-commit.new — the formal pre-commit runs "
            "af check --fast --changed") in got
    assert "--gate range must be BASE...HEAD" in got


# ---------------------------------------------------------------- R8


def test_retro_unwatched(tmp_path):
    """Break seen: unwatched() ignoring status (the in-progress feature listed too)."""
    root = mini_repo(tmp_path, {
        "product/features/F-301.md": feature("F-301", "shipped", code="[src/a.py]"),
        "product/features/F-302.md": feature("F-302", "shipped", code="[src/b.py]",
                                             tests="[tests/b.py]"),
        "product/features/F-303.md": feature("F-303", "in-progress", code="[src/c.py]")})
    assert retro.unwatched(root) == ["F-301"]
    write(root, "product/features/F-304.md", "---\nid: [\n---\n")
    with pytest.raises(RuntimeError, match="unparseable"):
        retro.unwatched(root)


# ---------------------------------------------------------------- R12


def test_untraced_classifier():
    """Breaks seen: the trace computed over every changed path (a DELETED proto-plan
    counted as a trace); rename keys dropped (src/x.py → bin/x.py passed); the plans
    glob widened to startswith('product/plans/') (README.md counted as a trace);
    the glob's `*` crossing '/' (a file inside a proto-plan-named directory counted); the LOG match widened
    to startswith('product/decisions/') (an ADR counted); sorted() dropped (the
    five-path ordering row, spread over deleted/added/renamed, reported the wrong
    first path); an exempt prefix matched without its slash or anywhere in the path
    (binx/, products/, docs/bin/ exempted); the trace read from rename values (a
    proto-plan arriving by pure rename counted — only added or modified trace)."""
    plan ="product/plans/2026-09-26-proto-y.md"
    log = "product/decisions/LOG.md"
    none = set()
    rows = [
        ((none, none, none, {}), None),
        (({"src/x.py"}, none, none, {}), "src/x.py"),
        (({"src/y.py", plan}, none, none, {}), None),
        ((none, {"docs/readme.md", log}, none, {}), None),
        (({"product/BACKLOG.md"}, none, none, {}), None),
        ((none, none, {"src/x.py"}, {}), "src/x.py"),
        (({"src/q.py", "product/plans/README.md"}, none, none, {}), "src/q.py"),
        (({"src/x.py", "product/plans/2026-09-26-proto-x/notes.md"}, none, none, {}), "src/x.py"),
        (({"src/x.py", "product/decisions/ADR-001.md"}, none, none, {}), "src/x.py"),
        ((none, none, none, {"src/x.py": "src/w.py"}), "src/w.py"),
        ((none, none, none, {"src/x.py": "bin/x.py"}), "src/x.py"),
        ((none, {"src/x.py"}, {"product/plans/2026-09-01-proto-old.md"}, {}), "src/x.py"),
        (({".gitignore"}, {"CLAUDE.md"}, none, {}), None),
        (({"src/e.py", "src/c.py"}, none, {"src/a.py"}, {"src/d.py": "src/b.py"}), "src/a.py"),
        (({"tests/test_a.py"}, none, none, {}), "tests/test_a.py"),
        ((none, {".github/workflows/x.yml", ".githooks/pre-commit", "af_lib/x.py"}, none, {}),
         None),
        (({"binx/x.py"}, none, none, {}), "binx/x.py"),
        (({"products/x.md"}, none, none, {}), "products/x.md"),
        (({"docs/bin/x.md"}, none, none, {}), "docs/bin/x.md"),
        ((none, {"src/x.py"}, none, {"product/plans/old.md": plan}), "src/x.py"),
    ]
    for args, expect in rows:
        assert checks.untraced(*args) == expect, args


def test_trace_check(tmp_path, monkeypatch):
    """Breaks seen: the phase route inverted (formal legs ran in discovery — a
    reverse_ownership finding, never trace); `--cached` dropped (an unstaged worktree
    edit flagged); unborn detection catching every returncode (a non-repository
    returned [] instead of raising). The ceiling keeps git's upward discovery from
    the non-repository case out of any checkout that encloses --basetemp."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    root = discovery(tmp_path / "t")
    a = commit_all(root, "A: discovery init")
    write(root, "src/x.py", "x = 1\n")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "B: untraced", "--no-verify")  # past the trace hook, on purpose
    b = out(root, "rev-parse", "HEAD")
    write(root, "src/y.py", "y = 1\n")
    proto(root, "2026-09-26", "y")
    c = commit_all(root, "C: traced")
    fnds = gate.run_gate(root, f"{a}...{b}")
    assert [(f.check, f.path) for f in fnds] == [("trace", "src/x.py")]
    assert "proto-<slug>.md" in fnds[0].message and "product/decisions/LOG.md" in fnds[0].message
    assert gate.run_gate(root, f"{b}...{c}") == []
    assert gate.run_gate(root, f"{a}...{c}") == []  # the range is the unit, not the commit
    # staged: the index against HEAD — never the worktree
    write(root, "src/z.py", "z = 1\n")
    git(root, "add", "src/z.py")
    assert [(f.check, f.path) for f in gate.run_gate(root, "staged")] == [("trace", "src/z.py")]
    proto(root, "2026-09-26", "z")
    git(root, "add", "product/plans")
    assert gate.run_gate(root, "staged") == []
    git(root, "reset", "-q")
    write(root, "src/x.py", "x = 2\n")  # unstaged edit, clean index
    assert gate.run_gate(root, "staged") == []
    with pytest.raises(ValueError, match=r"BASE\.\.\.HEAD"):
        gate.run_gate(root, "nope")
    # unborn HEAD: the first commit is always legal; a non-repository raises (C7)
    unborn = tmp_path / "u"
    write(unborn, "product/af.json", '{"phase": "discovery"}\n')
    write(unborn, "src/a.py", "a = 1\n")
    git(unborn, "init", "-q")
    git(unborn, "add", "-A")
    assert gate.run_gate(unborn, "staged") == []
    nowhere = tmp_path / "n"
    write(nowhere, "product/af.json", '{"phase": "discovery"}\n')
    with pytest.raises(RuntimeError, match="rev-parse"):
        gate.run_gate(nowhere, "staged")
    # black-box, by number: exit 1, `af: internal error:` on stderr, nothing on stdout
    p = run_af(root, "check", "--fast", "--gate", "nope")
    assert p.returncode == 1 and p.stdout == "", (p.stdout, p.stderr)
    assert "af: internal error:" in p.stderr and "BASE...HEAD" in p.stderr
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "check", "--fast",
                        "--gate", "staged"], cwd=nowhere, capture_output=True, text=True)
    assert p.returncode == 1 and p.stdout == "" and "af: internal error:" in p.stderr
    p = run_af(root, "check", "--fast", "--gate", f"{a}...{b}")
    assert p.returncode == 1 and p.stdout.startswith("trace: src/x.py: untraced")
    # INVALID af.json routes formal, where `staged` is refused: exit 1 either way, and
    # the phase finding itself is what `af check --fast` reports (A4)
    write(root, "product/af.json", '{"phase": "beta"}\n')
    p = run_af(root, "check", "--fast", "--gate", "staged")
    assert p.returncode == 1 and p.stdout == "" and "BASE...HEAD" in p.stderr, (p.stdout, p.stderr)
    p = run_af(root, "check", "--fast")
    assert p.returncode == 1 and "phase: product/af.json: unparseable" in p.stdout


# ---------------------------------------------------------------- R4 (router + skill text)


def discovery_block(router):
    """The router's discovery route: its heading up to the formal preconditions."""
    start, end = router.index("Discovery route"), router.index("Preconditions — all state-based")
    assert start < end
    return router[start:end]


def test_build_discovery_route_text():
    """Break seen: a router without the route (no F-NNN refusal, no [proto] grammar) and
    the skill's Test-where-testable rule reworded in one file only. Whether a session
    writes the plan first and the test first is the activation checkpoint's evidence."""
    router = (REPO / "commands" / "build.md").read_text(encoding="utf-8")
    skill = (REPO / "skills" / "implementing" / "SKILL.md").read_text(encoding="utf-8")
    d = ws(discovery_block(router))
    assert '`"phase": "discovery"`' in d and "never on position" in d
    assert f"discovery phase has no features — graduate first: {init.GRADUATE_CMD}" in d
    # the test command is the dashboard's Test line, which resolves the ONE anchor
    assert "`Test` line of `./bin/af status`" in d and init.DISCOVERY_TEST_MARKER in d
    assert "never invent a test command" in d
    assert "zero committed proto-plans" in d
    # proto-plan before the spawn, the resume rule, the STOP grammar the dashboard renders
    assert d.index("Proto-plan first") < d.index("Spawn ONE fresh implementer")
    assert "BEFORE any spawn" in d
    assert "product/plans/<YYYY-MM-DD>-proto-<slug>.md" in d
    assert "same slug" in d and "never a second file" in d
    assert "STOP after 3 fix iterations — see tail below" in d
    assert "git checkout -- <the Touches paths>" in d and "never runs it" in d
    assert "- <YYYY-MM-DD> [proto] <slug>: <the one decision this task made>" in d
    assert "ONE commit (proto-plan + tests + code + LOG line)" in d
    # the test rule: one full line, identical in router and skill
    assert pinned(router, "Test where testable:") == pinned(skill, "Test where testable:")
    assert "under the proto-plan's ## Untested heading" in pinned(skill, "Test where testable:")
    # the substitution sits outside the pinned template, which still names five inputs
    t = template()
    assert "Discovery substitution" not in t
    assert len([ln for ln in t.splitlines() if ln.startswith("- ")]) == 5
    sub = ws(skill[skill.index("## Discovery substitution"):])
    for needle in ("### The light loop", "product/plans/<YYYY-MM-DD>-proto-<slug>.md",
                   "product/VISION.md",
                   "product/decisions/LOG.md", "## Touches", "nothing else up front",
                   "## Task", "lens lists are unchanged",
                   # F-012 co-change: the template's record-via-af-spec-evolve rule has no
                   # feature file here, so the route must NAME its exception — the [proto]
                   # LOG line stays the discoveries' record (break seen: bullet deleted)
                   "no feature file for `af spec evolve`", "[proto]` LOG line",
                   # F-023 co-change: the template's Feature lenses line has no
                   # `lenses:` field to read here, so the route must NAME the
                   # omission (break seen: bullet absent)
                   "Feature lenses line is omitted", "hence no `lenses:` field"):
        assert needle in sub, needle


# ---------------------------------------------------------------- R9 (route text)


def test_light_loop_route_text():
    """Breaks seen: the loop line edited in ONE home; the Test-where-testable line
    reworded in the skill only; block line 3 losing `review` while the loop line keeps
    it; the skill's heavy-form sentence deleted; block line 3 losing its triggers. Text,
    not behaviour — whether a plain session runs the loop is R15's leg (a)."""
    router = (REPO / "commands" / "build.md").read_text(encoding="utf-8")
    skill = (REPO / "skills" / "implementing" / "SKILL.md").read_text(encoding="utf-8")
    block = init.CLAUDE_DISCOVERY_BLOCK.splitlines()
    assert len(block) == 5
    assert block[0].endswith("no specs, no owns gates — the trace is the wall")
    for token in ("proto-plan", "lenses", "testable", "review", "LOG",
                  "implementing skill", "## Untested", '/af:build "<task>"',
                  'auth/data/security/hard-to-undo work: /af:build "<task>"'):
        assert token in block[2], token
    d = ws(discovery_block(router))
    assert d.index("Light loop (every coding turn — no command)") < d.index(
        "Discovery preconditions")
    light = ws(skill[skill.index("### The light loop"):skill.index("### The heavy form")])
    assert '`/af:build "<task>"`' in light
    for trigger in ("authentication", "stored user data", "security boundaries",
                    "anything hard to undo"):
        assert trigger in d, trigger
        assert trigger in light, trigger
    assert "never a token test" in d
    loop = pinned(router, "Light loop:")
    assert loop == pinned(skill, "Light loop:")
    assert "(Task, Approach, Tests to write, Touches, Untested, Open)" in loop
    proto_template = router[router.index("# Proto-plan: <slug>"):router.index("Resume: an")]
    headings = [ln.strip() for ln in proto_template.splitlines() if ln.strip().startswith("## ")]
    assert headings == ["## Task", "## Approach", "## Tests to write", "## Touches",
                        "## Untested", "## Open"], headings
    assert pinned(router, "Test where testable:") == pinned(skill, "Test where testable:")
    for text in (router, skill):
        assert "Test first:" not in text and '"Tests to write" paths is refused' not in text
    description = next(ln for ln in skill.splitlines() if ln.startswith("description:"))
    assert "light loop" in description and "with or without /af:build" in description


# ---------------------------------------------------------------- R11 (review step text)


def test_discovery_review_step_text():
    """Breaks seen: step 3b moved after the LOG-line step; the paste clause replaced by a
    `skills/…` path; the verdict line vocabulary changed in the agent file only. Text,
    not behaviour — whether a session spawns the reviewer is R15's leg (a)."""
    router = (REPO / "commands" / "build.md").read_text(encoding="utf-8")
    skill = ws((REPO / "skills" / "implementing" / "SKILL.md").read_text(encoding="utf-8"))
    raw_agent = (REPO / "agents" / "auto-reviewer.md").read_text(encoding="utf-8")
    agent = ws(raw_agent)
    verdict = "`verdict: approve | reject`"
    description = next(ln for ln in raw_agent.splitlines() if ln.startswith("description:"))
    assert "with target: discovery" in description
    target = agent[agent.index("Discovery target"):agent.index("Output, and nothing else")]
    for needle in ("`target: discovery`", "the proto-plan path", "`product/VISION.md`",
                   "pasted into the prompt verbatim", "never resolve a `skills/` path",
                   "`git diff HEAD`", "`## Untested`", "names at least one lens line"):
        assert needle in target, needle
    assert verdict in agent[agent.index("Output, and nothing else"):]
    d = ws(discovery_block(router))
    verify, review, log = (d.index("3. Verify = the test command"), d.index("3b. Review"),
                           d.index("4. The session appends"))
    assert verify < review < log
    step = d[review:log]
    for needle in ("`target: discovery`", "PASTED VERBATIM",
                   "Relay its numbered findings VERBATIM", verdict,
                   "missing or malformed verdict line counts as reject", "fix (",
                   "override (", "defer (", "; override: <finding n> — <reason>",
                   "Never a silent proceed"):
        assert needle in step, needle
    assert "skills/implementing" not in step
    # the inline form names the same mechanism, never a generic "review"
    assert "Its review is step 3b below in both forms" in d
    assert "the router's step 3b: one auto-reviewer with `target: discovery`" in skill


# ---------------------------------------------------------------- R8 (router text)


def test_retro_command_names_unwatched():
    """Break seen: commands/retro.md without the unwatched step (the report grammar lived
    only in docs/retro.md, so a session had no instruction to print it)."""
    router = ws((REPO / "commands" / "retro.md").read_text(encoding="utf-8"))
    doc = ws((REPO / "docs" / "retro.md").read_text(encoding="utf-8"))
    assert "af_lib.retro.unwatched(root)" in router
    assert "unwatched (N): F-00X, ..." in router and "unwatched: none" in router
    sentence = ("co-change is silent for these — owns.tests is empty, so a code change "
                "never demands a test change; fill owns.tests or accept the silence knowingly")
    assert sentence in router and sentence in doc
