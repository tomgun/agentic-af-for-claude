"""F-005 R10, R11: af_lib.bar — the Claude Code status bar. Each spec-named node is
parametrized over cases named by the clause they prove, so `pytest
tests/test_bar.py::test_bar_segments` selects every R10 case. Fixture repos live under
tmp_path with HOME and the global git config pointed at an empty dir and the hook-set
GIT_* variables removed; the real repo is only read, by the one bin/af smoke spawn."""
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import bar, checks, cli, spec, status  # noqa: E402
from tests.test_checks import feature, write  # noqa: E402

# the documented payload: docs/adoption.md shows the line it renders, never the payload
PAYLOAD = {"model": {"display_name": "Fable 5.1"},
           "context_window": {"used_percentage": 8.4},
           "rate_limits": {"five_hour": {"used_percentage": 18},
                           "seven_day": {"used_percentage": 63}}}
FULL = ["Fable 5.1", "repo:main", "ctx: 8%", "5h:18% 7d:63% used"]
HOSTILE = "bad\x1b[2Jname\n"


@pytest.fixture(autouse=True)
def git_env(tmp_path, monkeypatch):
    """Every git call — the fixture's and bar's own — sees no user config and no hook-set repo."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / "gitconfig"))
    for var in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
        monkeypatch.delenv(var, raising=False)


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.email=t@e.co", "-c", "user.name=t",
                           "-c", "commit.gpgsign=false", *args], cwd=cwd,
                          capture_output=True, check=True, text=True).stdout.strip()


def repo(path, files=None):
    """A clean git repo on main with one commit."""
    path.mkdir(parents=True, exist_ok=True)
    git(path, "init", "-q", "-b", "main")
    for rel, text in (files or {"README": "r\n"}).items():
        write(path, rel, text)
    git(path, "add", "-A")
    git(path, "commit", "-qm", "init")
    return path


def feat(fid, st, blocked=None):
    text = feature(fid, st)
    return text.replace(f"status: {st}\n", f'status: {st}\nblocked: "{blocked}"\n', 1) \
        if blocked is not None else text


def run_line(payload, cwd, monkeypatch):
    """bar.line over a payload (bytes as given, anything else JSON-encoded), process cwd set."""
    monkeypatch.chdir(cwd)
    raw = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    return bar.line(io.BytesIO(raw))


def elsewhere(tmp_path):
    d = tmp_path / "elsewhere"
    d.mkdir(exist_ok=True)
    return d


def with_dir(payload, d):
    return dict(payload, workspace={"current_dir": str(d)})


# ---------------------------------------------------------------------------- R10

# pure: (payload, af segment) -> segments beside the fixed repo segment "repo:main"
PURE = {
    "full-payload-in-order": (PAYLOAD, None, FULL),
    "af-segment-last": ({}, "af: idle", ["repo:main", "af: idle"]),
    "model-not-object": (dict(PAYLOAD, model="x"), None, FULL[1:]),
    "display-name-not-str": (dict(PAYLOAD, model={"display_name": 5}), None, FULL[1:]),
    "display-name-empty": (dict(PAYLOAD, model={"display_name": ""}), None, FULL[1:]),
    "display-name-blank": (dict(PAYLOAD, model={"display_name": " \t"}), None, FULL[1:]),
    "display-name-hostile-one-line": (dict(PAYLOAD, model={"display_name": "x\x1b[2J\ny"}), None,
                                      ["x[2J y"] + FULL[1:]),
    "rate-seven-day-only": ({"rate_limits": {"seven_day": {"used_percentage": 63}}}, None,
                            ["repo:main", "7d:63% used"]),
    "rate-bool-window-omitted": ({"rate_limits": {"five_hour": {"used_percentage": False},
                                                  "seven_day": {"used_percentage": 63}}}, None,
                                 ["repo:main", "7d:63% used"]),
    "rate-neither-window": ({"rate_limits": {}}, None, ["repo:main"]),
}
for _label, _value in (("null", None), ("bool", True), ("str", "9"), ("nan", float("nan")),
                       ("infinity", float("inf")), ("overflow-drops-ctx-only", 10 ** 400)):
    PURE[f"ctx-{_label}-omitted"] = (dict(PAYLOAD, context_window={"used_percentage": _value}),
                                     None, [FULL[0], FULL[1], FULL[3]])
for _value, _shown in ((8.5, "8%"), (8.6, "9%"), (0.4, "0%"), (100, "100%")):
    PURE[f"ctx-rounds-{_value}"] = ({"context_window": {"used_percentage": _value}}, None,
                                    ["repo:main", f"ctx: {_shown}"])
# format_repo(top, branch, dirty, directory) -> the repo segment
FORMAT = {"format-repo-clean": (("/x/repo", "main", False, "/d"), "repo:main"),
          "format-repo-dirty": (("/x/repo", "main", True, "/d"), "repo:main*"),
          "format-repo-no-branch": (("/x/repo", None, False, "/d"), "repo:"),
          "format-repo-outside-git": ((None, None, True, "/t/plain"), "plain"),
          "format-repo-hostile-folder": ((None, None, False, "/t/" + HOSTILE), "bad[2Jname"),
          "format-repo-root-dir": ((None, None, False, "/"), "af"),
          "format-repo-hostile-branch": (("/x/repo", "a\u202eb\u009b2J", False, "/d"), "repo:ab2J")}
R10 = {}  # the cases that need a repo, a seam or the CLI


def r10(name):
    def register(fn):
        R10[name] = fn
        return fn
    return register


@r10("non-object-stdin-reads-as-empty-at-process-cwd")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    for raw in (b"", b"not json", b"[]", b"null", b"123", b'"x"', b"\xff\xfe{", b"[" * 100000):
        assert run_line(raw, root, monkeypatch) == "repo:main", raw[:10]


@r10("nan-through-json-dropped-alone")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    raw = b'{"model": {"display_name": "M"}, "context_window": {"used_percentage": NaN}}'
    assert run_line(raw, root, monkeypatch) == "M | repo:main"


@r10("current-dir-judged-not-process-cwd")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    assert run_line(with_dir(PAYLOAD, root), elsewhere(tmp_path), monkeypatch) == " | ".join(FULL)


@r10("dirty-tree-marked")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    write(root, "new.txt", "x\n")
    assert run_line(with_dir({}, root), elsewhere(tmp_path), monkeypatch) == "repo:main*"


@r10("detached-head-short-sha")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    git(root, "checkout", "-q", "--detach")
    sha = git(root, "rev-parse", "--short", "HEAD")
    assert run_line(with_dir({}, root), elsewhere(tmp_path), monkeypatch) == f"repo:{sha}"


@r10("linked-worktree-own-folder")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    git(root, "worktree", "add", "-q", "-b", "feat", str(tmp_path / "wt"))
    assert run_line(with_dir({}, tmp_path / "wt"), elsewhere(tmp_path), monkeypatch) == "wt:feat"


@r10("sub-directory-reads-top-level")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo", {"product/features/F-001-a.md": feat("F-001", "in-progress"),
                                    "sub/dir/x": "x\n"})
    assert run_line(with_dir({}, root / "sub" / "dir"), elsewhere(tmp_path), monkeypatch) == \
        "repo:main | af: F-001 in-progress"


@r10("outside-git-bare-folder-no-af")
def _(tmp_path, monkeypatch):
    plain = tmp_path / "plain"
    plain.mkdir()
    assert run_line(with_dir({}, plain), elsewhere(tmp_path), monkeypatch) == "plain"


def _seam(tmp_path, monkeypatch, fake):
    root = repo(tmp_path / "repo")
    real = subprocess.run
    monkeypatch.setattr(bar.subprocess, "run", lambda argv, **kw: fake(real, argv, **kw))
    return run_line(with_dir({}, root), elsewhere(tmp_path), monkeypatch)


def _raise(exc):
    raise exc


@r10("seam-git-missing-bare-folder")
def _(tmp_path, monkeypatch):
    assert _seam(tmp_path, monkeypatch,
                 lambda real, argv, **kw: _raise(FileNotFoundError("git"))) == "repo"


@r10("seam-symbolic-ref-timeout-falls-to-sha")
def _(tmp_path, monkeypatch):
    def fake(real, argv, **kw):
        if "symbolic-ref" in argv:
            raise subprocess.TimeoutExpired(argv, 5)
        return real(argv, **kw)
    got = _seam(tmp_path, monkeypatch, fake)
    sha = git(tmp_path / "repo", "rev-parse", "--short", "HEAD")
    assert got == f"repo:{sha}"


@r10("seam-branch-calls-timeout-empty-slot")
def _(tmp_path, monkeypatch):
    def fake(real, argv, **kw):
        if "symbolic-ref" in argv or "--short" in argv:
            raise subprocess.TimeoutExpired(argv, 5)
        return real(argv, **kw)
    assert _seam(tmp_path, monkeypatch, fake) == "repo:"


@r10("seam-rc-128-everywhere-bare-folder")
def _(tmp_path, monkeypatch):
    assert _seam(tmp_path, monkeypatch, lambda real, argv, **kw:
                 SimpleNamespace(returncode=128, stdout="", stderr="dubious ownership")) == "repo"


@r10("segments-raising-fallback-through-line")
def _(tmp_path, monkeypatch):
    hostile = tmp_path / HOSTILE
    hostile.mkdir()
    monkeypatch.setattr(bar, "segments", lambda *a: _raise(RuntimeError("boom")))
    got = run_line(with_dir(PAYLOAD, hostile), elsewhere(tmp_path), monkeypatch)
    assert got == "bad[2Jname" and "\x1b" not in got and "\n" not in got
    assert run_line(with_dir(PAYLOAD, "/"), elsewhere(tmp_path), monkeypatch) == "af"


@r10("af-segment-raising-keeps-the-rest")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo", {"product/features/F-001-a.md": feat("F-001", "shipped")})
    monkeypatch.setattr(bar, "af_segment", lambda root: _raise(RuntimeError("boom")))
    assert run_line(with_dir(PAYLOAD, root), elsewhere(tmp_path), monkeypatch) == " | ".join(FULL)


@r10("repo-segment-raising-bare-folder")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    monkeypatch.setattr(bar, "repo_segment", lambda d: _raise(RuntimeError("boom")))
    assert run_line(with_dir(PAYLOAD, root), elsewhere(tmp_path), monkeypatch) == \
        " | ".join(["Fable 5.1", "repo"] + FULL[2:])


@r10("git-argv-no-optional-locks")
def _(tmp_path, monkeypatch):
    root, calls, real = repo(tmp_path / "repo"), [], subprocess.run
    git(root, "checkout", "-q", "--detach")  # the sha fallback's rev-parse --short joins the argv
    monkeypatch.setattr(bar.subprocess, "run",
                        lambda argv, **kw: calls.append(argv) or real(argv, **kw))
    run_line(with_dir({}, root), elsewhere(tmp_path), monkeypatch)
    run_line(with_dir({}, elsewhere(tmp_path)), root, monkeypatch)
    assert calls and all(a[:2] == ["git", "--no-optional-locks"] for a in calls)
    assert {a[2] for a in calls} == {"rev-parse", "symbolic-ref", "status"}


@r10("cli-invalid-utf8-exit-0-one-line")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    monkeypatch.chdir(root)
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"\xff\xfe{")))
    out = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", SimpleNamespace(buffer=out))
    assert cli.main(["statusline"]) == 0
    assert out.getvalue() == b"repo:main\n"


@r10("cli-terminal-stdin-never-read")
def _(tmp_path, monkeypatch):
    root = repo(tmp_path / "repo")
    monkeypatch.chdir(root)
    tty = SimpleNamespace(isatty=lambda: True, read=lambda *a: _raise(AssertionError("read")))
    monkeypatch.setattr(sys, "stdin", SimpleNamespace(buffer=tty))
    out = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", SimpleNamespace(buffer=out))
    assert cli.main(["statusline"]) == 0
    assert out.getvalue() == b"repo:main\n"


@r10("bin-af-spawn-smoke")
def _(tmp_path, monkeypatch):
    proc = subprocess.run([str(REPO / "bin" / "af"), "statusline"], cwd=REPO,
                          stdin=subprocess.DEVNULL, capture_output=True)
    lines = proc.stdout.decode().splitlines()
    assert proc.returncode == 0 and len(lines) == 1 and lines[0].strip()
    assert b"\x1b" not in proc.stdout


@pytest.mark.parametrize("case", list(PURE) + list(FORMAT) + list(R10))
def test_bar_segments(case, tmp_path, monkeypatch):
    """R10. Breaks seen red: the ' | ' joiner changed; round dropped (8.4 → '8.4%'); the
    ' used' suffix per window; the dirty mark inverted; a bool or NaN percentage rendered;
    _line skipped on the display name, the basename, the fallback or the branch; the per-segment guard
    removed (an overflowing ctx kills the line); the af_segment try removed;
    --no-optional-locks dropped; the TTY check dropped (the stub's read raises)."""
    if case in PURE:
        payload, af, expected = PURE[case]
        assert bar.segments(payload, "repo:main", af) == expected
    elif case in FORMAT:
        args, expected = FORMAT[case]
        assert bar.format_repo(*args) == expected
    else:
        R10[case](tmp_path, monkeypatch)


# ---------------------------------------------------------------------------- R11

R11 = {}


def r11(name):
    def register(fn):
        R11[name] = fn
        return fn
    return register


def formal_mix(root):
    """Created in a deliberately unsorted order; load_features reads in filename order."""
    for rel, text in (("F-010-j.md", feat("F-010", "in-progress")),
                      ("F-002-b.md", feat("F-002", "in-progress")),
                      ("F-001-a.md", feat("F-001", "shipped", blocked="x")),
                      ("F-003-c.md", feat("F-003", "in-progress", blocked="why")),
                      ("F-004-d.md", feat("F-004", "backlog")),
                      ("F-005-broken.md", "---\nid: [unclosed\n---\n"),
                      ("F-9-hostile.md", feat("F-9\x1b[2J", "in-progress"))):
        write(root, f"product/features/{rel}", text)
    return root


def discovery_repo(root):
    write(root, "product/af.json", '{"phase": "discovery"}\n')
    write(root, "product/plans/2026-09-12-proto-a.md", "## Task\nt\n## Open\nq1?\n- q2?\n~~done~~\n")
    write(root, "product/plans/2026-09-13-proto-b.md", "## Open\nq3?\n## Untested\nu\n")
    return root


@r11("formal-sorted-any-status-blocked-hostile-dropped")
def _(tmp_path, monkeypatch):
    got = bar.af_segment(formal_mix(tmp_path))
    assert got == "af: F-002, F-003, F-010 in-progress · blocked 2"


@r11("more-than-three-ids-capped")
def _(tmp_path, monkeypatch):
    for n in range(2, 7):
        write(tmp_path, f"product/features/F-00{n}.md", feat(f"F-00{n}", "in-progress"))
    assert bar.af_segment(tmp_path) == "af: F-002, F-003, F-004 +2 in-progress"


@r11("idle-no-blocked-zero")
def _(tmp_path, monkeypatch):
    write(tmp_path, "product/features/F-001.md", feat("F-001", "shipped"))
    assert bar.af_segment(tmp_path) == "af: idle"


@r11("discovery-counts")
def _(tmp_path, monkeypatch):
    assert bar.af_segment(discovery_repo(tmp_path)) == "af: DISCOVERY · proto-plans 2 · open 3"


@r11("garbage-af-json-formal")
def _(tmp_path, monkeypatch):
    write(tmp_path, "product/af.json", "{not json")
    write(tmp_path, "product/features/F-001.md", feat("F-001", "in-progress"))
    assert bar.af_segment(tmp_path) == "af: F-001 in-progress"


@r11("af-json-alone-formal")
def _(tmp_path, monkeypatch):
    write(tmp_path, "product/af.json", "{}\n")
    assert bar.af_segment(tmp_path) == "af: idle"


@r11("features-dir-without-af-json")
def _(tmp_path, monkeypatch):
    (tmp_path / "product" / "features").mkdir(parents=True)
    assert bar.af_segment(tmp_path) == "af: idle"


@r11("outside-af-repo-omitted")
def _(tmp_path, monkeypatch):
    (tmp_path / "product").mkdir()
    assert bar.af_segment(tmp_path) is None


@r11("progress-sorts-and-filters-literals")
def _(tmp_path, monkeypatch):
    fs = [spec.Feature(id="F-010", status="in-progress"), spec.Feature(id="F-002", status="in-progress"),
          spec.Feature(id="F-003", status="in-progress", blocked="why"),
          spec.Feature(id="F-001", status="shipped", blocked="x"),
          spec.Feature(id="F-9\x1b[2J", status="in-progress")]
    assert status.progress(fs) == (["F-002", "F-003", "F-010"], 2)


def _offline(monkeypatch):
    monkeypatch.setattr(status, "_gh_prs", lambda root: None)
    monkeypatch.setattr(checks, "run_checks", lambda *a, **kw: ([], 0))


def _line_keeps_model_and_repo(tmp_path, root, monkeypatch):
    got = run_line(with_dir(PAYLOAD, root), elsewhere(tmp_path), monkeypatch)
    assert got.startswith(f"Fable 5.1 | {root.name} | ctx: 8%") and "af:" not in got


@r11("progress-shared-with-brief")
def _(tmp_path, monkeypatch):
    root = formal_mix(tmp_path / "f")
    _offline(monkeypatch)
    assert " · in-progress 3 · " in status.brief(status.derive(root))[0]
    monkeypatch.setattr(status, "progress", lambda fs: _raise(RuntimeError("progress")))
    with pytest.raises(RuntimeError, match="progress"):
        status.brief(status.derive(root))
    with pytest.raises(RuntimeError, match="progress"):
        bar.af_segment(root)
    _line_keeps_model_and_repo(tmp_path, root, monkeypatch)


@r11("blocked-shared-with-dashboard-rows")
def _(tmp_path, monkeypatch):
    root = formal_mix(tmp_path / "f")
    _offline(monkeypatch)
    assert "\nblocked (2):\n  F-001: x\n  F-003: why\n" in status.render(status.derive(root))
    monkeypatch.setattr(status, "blocked", lambda f: _raise(RuntimeError("blocked")))
    with pytest.raises(RuntimeError, match="blocked"):
        status.render(status.derive(root))
    with pytest.raises(RuntimeError, match="blocked"):
        bar.af_segment(root)
    _line_keeps_model_and_repo(tmp_path, root, monkeypatch)


@r11("discovery-state-shared-with-open-ledger")
def _(tmp_path, monkeypatch):
    root = discovery_repo(tmp_path / "d")
    _offline(monkeypatch)
    assert status.derive(root).ledger["Open for you"] == ["  b: q3?", "  a: q1?", "  a: q2?"]
    real = status.discovery_state  # a planted answer reaches both callers, so neither re-reads
    monkeypatch.setattr(status, "discovery_state", lambda r: (real(r)[0], [("z", "planted")]))
    assert status.derive(root).ledger["Open for you"] == ["  z: planted"]
    assert bar.af_segment(root) == "af: DISCOVERY · proto-plans 2 · open 1"
    monkeypatch.setattr(status, "discovery_state", lambda r: _raise(RuntimeError("discovery")))
    with pytest.raises(RuntimeError, match="discovery"):
        status.derive(root)
    with pytest.raises(RuntimeError, match="discovery"):
        bar.af_segment(root)
    _line_keeps_model_and_repo(tmp_path, root, monkeypatch)


@r11("file-reads-only-forbidden-callers")
def _(tmp_path, monkeypatch):
    calls = []
    for name in ("derive", "_gh_prs", "build_status"):
        monkeypatch.setattr(status, name, lambda *a, **kw: _raise(AssertionError("forbidden")))
    monkeypatch.setattr(checks, "run_checks", lambda *a, **kw: _raise(AssertionError("checks")))
    monkeypatch.setattr(subprocess, "run", lambda argv, **kw: calls.append(argv) or _raise(
        AssertionError(f"spawned {argv}")))
    assert bar.af_segment(formal_mix(tmp_path / "f")) == \
        "af: F-002, F-003, F-010 in-progress · blocked 2"
    assert bar.af_segment(discovery_repo(tmp_path / "d")) == \
        "af: DISCOVERY · proto-plans 2 · open 3"
    assert calls == []


@pytest.mark.parametrize("case", list(R11))
def test_af_segment_file_reads_only(case, tmp_path, monkeypatch):
    """R11. Breaks seen red: blocked counted on in-progress only ('blocked 1'); ids in file
    order ('F-010, F-002, …' via the literal progress case); '· blocked 0' rendered; the
    product/features half of the detector dropped; the +N cap dropped; _ok_id skipped in
    progress (the hostile id shown); brief or _position bypassing the shared helper."""
    R11[case](tmp_path, monkeypatch)
