"""F-002 R5: modes + CI workflow. bin/af runs via subprocess ONLY against
tmp_path fixture repos; real-repo assertions read files, never shell out."""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AF = REPO / "bin" / "af"
sys.path.insert(0, str(REPO))

from tests.test_checks import feature, mini_repo, write  # noqa: E402


def run_af(cwd, *args):
    return subprocess.run([sys.executable, str(AF), *args],
                          cwd=cwd, capture_output=True, text=True, timeout=120)


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True)


def green_repo(tmp_path):
    root = mini_repo(tmp_path, {
        "src/app.py": "app = 1\n",
        "tests/test_app.py": "def test_app(): pass\n",
        "docs/app.md": "app\n",
        # backlog: dead refs + failing test must stay green in every mode
        "product/features/F-100-b.md": feature(
            "F-100", "backlog", code="[nope/later.py]", reqs=[("R1", "later", "false")]),
        "product/features/F-101-i.md": feature(
            "F-101", "in-progress", code="[src/app.py]", tests="[tests/test_app.py]",
            docs="[docs/app.md]", reqs=[("R1", "works", "true")])})
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "-c", "user.email=t@example.com", "-c", "user.name=t",
        "commit", "-qm", "init")
    return root


def test_modes_and_ci_workflow(tmp_path):
    # green fixture: every mode exits 0
    root = green_repo(tmp_path / "green")
    for args in (("--fast",), ("--all",), ("--changed",), ("--all", "--strict")):
        p = run_af(root, "check", *args)
        assert p.returncode == 0, (args, p.stdout, p.stderr)
        assert "af check: ok (2 features" in p.stdout
    # --changed scopes per-feature work to touched features (untracked file
    # hitting F-101's owns) while global checks still run
    write(root, "src/app.py", "app = 2\n")
    p = run_af(root, "check", "--all", "--changed")
    assert p.returncode == 0, (p.stdout, p.stderr)

    # red fixture: shipped feature with a failing requirement test —
    # --fast exits 0 (no test execution), --all exits 1 with the finding
    red = mini_repo(tmp_path / "red", {
        "src/app.py": "app = 1\n", "tests/test_app.py": "def test_app(): pass\n",
        "docs/app.md": "app\n",
        "product/features/F-200-s.md": feature(
            "F-200", "shipped", code="[src/app.py]", tests="[tests/test_app.py]",
            docs="[docs/app.md]", reqs=[("R1", "broken", "false")])})
    assert run_af(red, "check", "--fast").returncode == 0
    p = run_af(red, "check", "--all")
    assert p.returncode == 1
    assert "tests:" in p.stdout and "R1" in p.stdout and "finding" in p.stdout

    # --changed scoping: a red feature IN the changed set fails; a committed
    # red feature outside the changed set is scoped OUT (unscoped --all = the wall)
    sc = mini_repo(tmp_path / "scoped", {
        "src/ok.py": "ok = 1\n",
        "product/features/F-300-g.md": feature(
            "F-300", "in-progress", code="[src/ok.py]", reqs=[("R1", "ok", "true")])})
    git(sc, "init", "-q")
    git(sc, "add", "-A")
    git(sc, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "i")
    write(sc, "product/features/F-301-r.md", feature(
        "F-301", "shipped", code="[src/ok.py]", reqs=[("R1", "broken", "false")]))
    p = run_af(sc, "check", "--all", "--changed")
    assert p.returncode == 1 and "F-301" in p.stdout
    git(sc, "add", "-A")
    git(sc, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "r")
    write(sc, "notes.txt", "unrelated\n")
    p = run_af(sc, "check", "--all", "--changed")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert run_af(sc, "check", "--all").returncode == 1

    # the CI wall runs af check --all --strict with full history, job named wall
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "af check --all --strict" in ci
    assert "fetch-depth: 0" in ci
    assert "wall:" in ci

    # --strict Phase-1 disclosure in --help (direct exec: bin/af is executable)
    p = subprocess.run([str(AF), "check", "--help"], cwd=tmp_path,
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    assert "reserved for CI; Phase 1: no additional checks" in p.stdout
