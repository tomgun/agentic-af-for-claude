"""F-002 R5: modes + CI workflow. bin/af runs via subprocess ONLY against
tmp_path fixture repos; real-repo assertions read files, never shell out."""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AF = REPO / "bin" / "af"
sys.path.insert(0, str(REPO))

from tests.test_checks import feature, lens_docs, mini_repo, write  # noqa: E402
from tests.test_status import gh_stub  # noqa: E402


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
    lens_docs(root)  # F-101 owns code: its default lens set must resolve (F-023 R7)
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

    # --gate runs the F-003 diff gate on a committed range (empty range = green);
    # a malformed range is fail-closed exit 1
    p = run_af(root, "check", "--gate", "HEAD...HEAD")
    assert p.returncode == 0 and "+gate" in p.stdout, (p.stdout, p.stderr)
    p = run_af(root, "check", "--gate", "junk")
    assert p.returncode == 1 and "BASE...HEAD" in p.stderr
    # a RED range through the CLI: gate findings propagate to exit 1 (D10a —
    # a gate whose findings the CLI drops would green the whole wall)
    git(root, "checkout", "-q", "-b", "redrange")
    write(root, "src/app.py", "app = 3\n")
    git(root, "add", "-A")
    git(root, "-c", "user.email=t@example.com", "-c", "user.name=t",
        "commit", "-qm", "code only")
    p = run_af(root, "check", "--gate", "HEAD~1...HEAD")
    assert p.returncode == 1 and "co_change" in p.stdout, (p.stdout, p.stderr)

    # red fixture: shipped feature with a failing requirement test —
    # --fast exits 0 (no test execution), --all exits 1 with the finding
    red = lens_docs(mini_repo(tmp_path / "red", {
        "src/app.py": "app = 1\n", "tests/test_app.py": "def test_app(): pass\n",
        "docs/app.md": "app\n",
        "product/features/F-200-s.md": feature(
            "F-200", "shipped", code="[src/app.py]", tests="[tests/test_app.py]",
            docs="[docs/app.md]", reqs=[("R1", "broken", "false")])}))
    assert run_af(red, "check", "--fast").returncode == 0
    p = run_af(red, "check", "--all")
    assert p.returncode == 1
    assert "tests:" in p.stdout and "R1" in p.stdout and "finding" in p.stdout

    # --changed scoping: a red feature IN the changed set fails; a committed
    # red feature outside the changed set is scoped OUT (unscoped --all = the wall)
    sc = lens_docs(mini_repo(tmp_path / "scoped", {
        "src/ok.py": "ok = 1\n",
        "product/features/F-300-g.md": feature(
            "F-300", "in-progress", code="[src/ok.py]", reqs=[("R1", "ok", "true")])}))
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

    # the CI wall runs af check --all --strict --gate with full history, job
    # named wall; PRs gate the explicit head sha, pushes to main re-gate the merge
    ci = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "af check --all --strict" in ci
    assert ('--gate "origin/${{ github.base_ref }}'
            '...${{ github.event.pull_request.head.sha }}"') in ci
    # push re-gate covers the FULL pushed range via event.before, with a HEAD^
    # fallback for first pushes/unresolvable before-shas (D3)
    assert 'BASE="${{ github.event.before }}"' in ci
    assert '--gate "${BASE}...HEAD"' in ci
    assert "fetch-depth: 0" in ci
    # read-only token: requirement tests and pytest execute repo code (2026-09-13 scan)
    assert "permissions:" in ci and "contents: read" in ci
    assert "wall:" in ci

    # --strict semantics disclosed in --help (direct exec: bin/af is executable)
    p = subprocess.run([str(AF), "check", "--help"], cwd=tmp_path,
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    assert "also blocks unowned tests and docs" in p.stdout
    fast = " ".join(p.stdout.split("--fast", 2)[2].split("--all")[0].split())
    assert "lenses, dead refs, budgets" in fast, fast


def test_init_subcommand_smoke(tmp_path):
    # F-005: af init through bin/af on a fresh fixture — idempotent, exit 0
    write(tmp_path, "app.py", "x = 1\n")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "-c", "user.email=t@example.com", "-c", "user.name=t",
        "commit", "-qm", "pre-adoption")
    p = run_af(tmp_path, "init")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert "did: self-verify" in p.stdout
    p = run_af(tmp_path, "init")  # rerun: all steps skip, still exit 0
    assert p.returncode == 0, (p.stdout, p.stderr)
    # F-007 R5 CLI passthrough: --mode reaches run_init; bad preset exits 2
    p = run_af(tmp_path, "init", "--mode", "visionary")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert json.loads((tmp_path / "product" / "af.json")
                      .read_text(encoding="utf-8")) == {"mode": "visionary"}
    assert run_af(tmp_path, "init", "--mode", "yolo").returncode == 2


def test_spec_subcommand_registration(tmp_path):
    # F-008 co-change: the spec subparser group registers with its three verbs;
    # F-023 co-change: `lenses` (the effective lens set) is the fourth
    p = subprocess.run([str(AF), "spec", "--help"], cwd=tmp_path,
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    for verb in ("next-id", "new", "evolve", "lenses"):
        assert verb in p.stdout
    # F-024 co-change: the graduating phase's mint flag is on the `new` surface
    assert " --harvest " in subprocess.run([str(AF), "spec", "new", "--help"], cwd=tmp_path,
                                           capture_output=True, text=True, timeout=60).stdout
    # a missing verb is an argparse error (exit 2), never a silent 0
    assert run_af(tmp_path, "spec").returncode == 2
    # backend refusals map to exit 1 through the CLI (fail-closed convention)
    p = run_af(tmp_path, "spec", "evolve", "F-001", "--discovered", "x")
    assert p.returncode == 1 and p.stderr.startswith("af spec:")


def test_status_subcommand_smoke(tmp_path):
    # F-004: the status subcommand renders through bin/af on a green fixture
    root = green_repo(tmp_path)
    p = run_af(root, "status")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert p.stdout.startswith("af status")
    assert "status: degraded" not in p.stdout


def test_status_hook_flag(tmp_path, monkeypatch, capsys):
    # F-006 R6 through F-002's CLI: `status --hook PLUGIN_ROOT` prints the SessionStart
    # payload; exclusive with --where; an internal failure exits 1, never 2 — the hook
    # reads 2 as "this vendored checker predates --hook" and runs the plugin's instead
    p = run_af(tmp_path, "status", "--help")
    assert p.returncode == 0 and "--hook PLUGIN_ROOT" in p.stdout
    root = green_repo(tmp_path / "g")
    p = subprocess.run([sys.executable, str(AF), "status", "--hook", str(REPO)], cwd=root,
                       capture_output=True, text=True, timeout=120,
                       env=dict(os.environ, PATH=gh_stub(tmp_path, "exit 1")))
    assert (p.returncode, p.stderr) == (0, ""), p.stderr
    data = json.loads(p.stdout)
    assert set(data) == {"hookSpecificOutput", "systemMessage"}
    assert data["hookSpecificOutput"]["additionalContext"].split("\n")[1].startswith("af status @ ")
    assert len(data["systemMessage"].split("\n")) == 3
    for args in (("--hook", "x", "--where", "F-001"), ("--hook",)):
        p = run_af(root, "status", *args)
        assert (p.returncode, p.stdout) == (2, ""), args
    assert "not allowed with argument" in run_af(root, "status", "--hook", "x", "--where", "F-001").stderr
    from af_lib import cli, hook

    def payload_breaks(root, plugin_root):
        raise RuntimeError("payload broke")
    monkeypatch.setattr(hook, "payload", payload_breaks)
    assert cli.main(["status", "--hook", str(tmp_path)]) == 1
    assert capsys.readouterr().err == "af: internal error: payload broke\n"
