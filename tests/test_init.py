"""F-005 R1-R5: af_lib.init. Fixtures are tmp_path git repos (init/commit/config
inside tmp_path only); the real repo is never state-changed. run_init/self_verify
are called in-process (capsys); the vendored bin/af runs via subprocess."""
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, gate, init, spec  # noqa: E402
from tests.test_checks import write  # noqa: E402

BASELINE_SKIP = "skip: no HEAD yet (commit first, rerun af init)"


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.email=t@e.co", "-c", "user.name=t", *args],
                   cwd=cwd, capture_output=True, check=True, text=True)


def out(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, check=True).stdout.strip()


def commit_all(root, msg="c"):
    git(root, "add", "-A")
    git(root, "commit", "-qm", msg)
    return out(root, "rev-parse", "HEAD")


def brownfield(tmp_path):
    """Pre-existing unowned code + CLAUDE.md, one commit X — no af anywhere."""
    root = tmp_path
    write(root, "legacy/app.py", "app = 1\n")
    write(root, "CLAUDE.md", "# my project\nhouse rules\n")
    git(root, "init", "-q")
    return root, commit_all(root, "X: pre-adoption")


def snapshot(root):
    return {p: p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}


def test_scaffold_and_wiring(tmp_path, capsys):
    root, _x = brownfield(tmp_path)
    old_claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert init.run_init(root) == 0
    first = capsys.readouterr().out

    # R1 deliverables: scaffold incl. a VALID starter feature file
    for rel in ("product/plans", "product/features", "product/decisions/LOG.md",
                "product/BACKLOG.md", "product/features/F-001-adopt-af.md"):
        assert (root / rel).exists(), rel
    feats, errs = spec.load_features(root)
    assert not errs and len(feats) == 1 and spec.validate(feats[0]) == []
    assert feats[0].id == "F-001" and feats[0].status == "backlog"
    # git hooks installed, executable, and hooksPath set to the exact value
    for name in ("pre-commit", "pre-push"):
        hook = root / ".githooks" / name
        assert hook.is_file() and os.access(hook, os.X_OK)
        assert "set -euo pipefail" in hook.read_text(encoding="utf-8")
        assert "./bin/af check --fast --changed" in hook.read_text(encoding="utf-8")
    assert out(root, "config", "core.hooksPath") == ".githooks"
    assert "did: git config core.hooksPath .githooks" in first
    # adopter ci.yml: wall + gates + status step, no pytest (framework-only)
    ci = (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "fetch-depth: 0" in ci and "./bin/af check --all --strict" in ci
    assert '--gate "${BASE}...HEAD"' in ci and "af status" in ci
    assert "pytest" not in ci
    assert "permissions:" in ci and "contents: read" in ci  # read-only token, 2026-09-13 scan
    # CLAUDE.md: exactly 5 appended lines, marker INLINE in appended line 1
    new_claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert new_claude.startswith(old_claude)
    appended = new_claude[len(old_claude):].splitlines()
    assert len(appended) == 5 and "<!-- af -->" in appended[0]

    # second run: byte-idempotent, everything skips (self-verify is the one did:)
    before = snapshot(root)
    assert init.run_init(root) == 0
    second = capsys.readouterr().out
    assert snapshot(root) == before
    dids = [ln for ln in second.splitlines() if ln.startswith("did:")]
    assert dids == [ln for ln in dids if "self-verify" in ln] and len(dids) == 1


def test_baseline_grandfathering(tmp_path, capsys):
    root, x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    # R2: baseline = HEAD at init time = the adoption commit's parent
    assert json.loads((root / "product" / "baseline.json").read_text()) == {"commit": x}
    a = commit_all(root, "A: adopt af")

    # THE C1 regression: the full adoption commit passes its own gate on X...A —
    # pre-existing files grandfathered, installed framework footprint exempt
    assert gate.run_gate(root, f"{x}...{a}", strict=True) == []

    # modify a pre-existing (baseline) file -> grandfathered, no finding
    write(root, "legacy/app.py", "app = 2\n")
    b = commit_all(root, "B: touch legacy")
    assert gate.run_gate(root, f"{a}...{b}", strict=True) == []
    # a NEW unowned file post-baseline blocks
    write(root, "rogue.py", "rogue = 1\n")
    c = commit_all(root, "C: rogue")
    fnds = gate.run_gate(root, f"{b}...{c}", strict=True)
    assert [f.path for f in fnds if f.check == "reverse_ownership"] == ["rogue.py"]

    # budgets skipped in adopter mode: 61-line CLAUDE.md + baseline -> no finding
    big = "\n".join(f"line {i}" for i in range(61)) + "\n"
    adopter = tmp_path / "bud-adopter"
    write(adopter, "CLAUDE.md", big)
    write(adopter, "product/baseline.json", '{"commit": "abc"}\n')
    assert checks.check_budgets(adopter) == []
    framework = tmp_path / "bud-framework"
    write(framework, "CLAUDE.md", big)
    assert any("61 lines > 60" in f.message for f in checks.check_budgets(framework))
    # a garbage baseline never disables budgets (fail-closed, diff-critic D1b)
    garbage = tmp_path / "bud-garbage"
    write(garbage, "CLAUDE.md", big)
    write(garbage, "product/baseline.json", "{not json")
    assert any("61 lines > 60" in f.message for f in checks.check_budgets(garbage))
    write(garbage, "product/baseline.json", '{"commit": "abc", "extra": 1}\n')
    assert any("61 lines > 60" in f.message for f in checks.check_budgets(garbage))


def test_vendored_checker(tmp_path, capsys):
    root, _x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    # R3: byte-identical copies of bin/af + every af_lib/*.py
    assert (root / "bin" / "af").read_bytes() == (REPO / "bin" / "af").read_bytes()
    assert os.access(root / "bin" / "af", os.X_OK)
    srcs = sorted((REPO / "af_lib").glob("*.py"))
    assert srcs and sorted(p.name for p in (root / "af_lib").glob("*.py")) \
        == [p.name for p in srcs]
    for p in srcs:
        assert (root / "af_lib" / p.name).read_bytes() == p.read_bytes(), p.name

    # offline/pinned is structural: the hook command runs with a PATH holding
    # ONLY python3 — no git, no network, no package manager
    bindir = tmp_path / "minpath"
    bindir.mkdir()
    (bindir / "python3").symlink_to(sys.executable)
    proc = subprocess.run([str(root / "bin" / "af"), "check", "--fast"],
                          cwd=root, env={"PATH": str(bindir)},
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, (proc.stdout, proc.stderr)
    assert "af check: ok" in proc.stdout


def test_self_verified_activation(tmp_path, capsys):
    root, _x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    capsys.readouterr()
    # healthy install -> exit 0
    assert init.self_verify(root) == 0
    capsys.readouterr()

    # R4: each partial install fails loudly, naming the missing piece
    git(root, "config", "--unset", "core.hooksPath")
    assert init.self_verify(root) == 1
    assert "core.hooksPath" in capsys.readouterr().out
    git(root, "config", "core.hooksPath", ".githooks")

    (root / ".githooks" / "pre-commit").unlink()
    assert init.self_verify(root) == 1
    assert ".githooks/pre-commit missing" in capsys.readouterr().out
    write(root, ".githooks/pre-commit", init.HOOK_T.format(name="pre-commit"))
    (root / ".githooks" / "pre-commit").chmod(0o755)

    (root / ".github" / "workflows" / "ci.yml").unlink()
    assert init.self_verify(root) == 1
    assert ".github/workflows/ci.yml missing" in capsys.readouterr().out
    write(root, ".github/workflows/ci.yml", init.CI_YML)

    # F-007 R5 pull-check: the missing plugin entry is a partial install too
    # (behavioral R5 cases live in test_plugin.py — this is the probe only)
    (root / ".claude" / "settings.json").unlink()
    assert init.self_verify(root) == 1
    assert "settings.json" in capsys.readouterr().out
    init._plugin_ref(root)
    capsys.readouterr()

    (root / "bin" / "af").chmod(0o644)
    assert init.self_verify(root) == 1
    assert "bin/af not executable" in capsys.readouterr().out
    (root / "bin" / "af").chmod(0o755)

    # CRASHED CHECKER (C4): a broken vendored module is a WIRING failure, not a
    # pass — even though the hook exits 1 like a findings run would
    (root / "af_lib" / "checks.py").unlink()
    assert init.self_verify(root) == 1
    crashed = capsys.readouterr().out
    assert "wiring" in crashed and "finding(s)" not in crashed
    write(root, "af_lib/checks.py",
          (REPO / "af_lib" / "checks.py").read_text(encoding="utf-8"))
    assert init.self_verify(root) == 0
    capsys.readouterr()

    # fresh adoption, unborn HEAD: baseline skip message is EXACT, and the probe
    # passes on a findings-summary exit (repo state, not wiring)
    nb = tmp_path / "nohead"
    lines = [f"line {i}" for i in range(61)]
    lines[0] += " <!-- af -->"  # marker present -> append skipped, count stays 61
    write(nb, "CLAUDE.md", "\n".join(lines) + "\n")
    git(nb, "init", "-q")
    assert init.run_init(nb) == 0
    got = capsys.readouterr().out
    assert BASELINE_SKIP in got
    assert not (nb / "product" / "baseline.json").exists()
    assert "af check: 1 finding(s)" in got and "not wiring" in got
    # unborn-HEAD fallback: --changed degrades to staged ∪ untracked, no crash
    proc = subprocess.run([sys.executable, str(nb / "bin" / "af"),
                           "check", "--fast", "--changed"], cwd=nb,
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 1, (proc.stdout, proc.stderr)
    assert "af check: 1 finding(s)" in proc.stdout
    assert "internal error" not in proc.stderr
    # ...and the instructed rerun-after-commit actually writes the baseline
    # (--no-verify: this fixture's budget finding blocks the freshly wired
    # pre-commit hook — the wall already works before the baseline exists)
    git(nb, "add", "-A")
    git(nb, "commit", "-qm", "adopt af", "--no-verify")
    head = out(nb, "rev-parse", "HEAD")
    assert init.run_init(nb) == 0
    assert json.loads((nb / "product" / "baseline.json").read_text()) \
        == {"commit": head}


def test_gitignore_scaffolded(tmp_path, capsys):
    root, _x = brownfield(tmp_path)
    assert init.run_init(root) == 0
    capsys.readouterr()
    gi = root / ".gitignore"
    assert gi.is_file()
    text = gi.read_text(encoding="utf-8")
    assert "__pycache__/" in text and "*.pyc" in text

    # R1 (round-1 C2): prove git ITSELF ignores the exact path class that
    # caused the observed breakage — not just that the right bytes were
    # written to a file
    pyc_dir = root / "af_lib" / "__pycache__"
    pyc_dir.mkdir(parents=True, exist_ok=True)
    (pyc_dir / "x.pyc").write_bytes(b"\x00")
    porcelain = out(root, "status", "--porcelain")
    assert "__pycache__" not in porcelain and "x.pyc" not in porcelain
    subprocess.run(["git", "check-ignore", "-q", "af_lib/__pycache__/x.pyc"],
                   cwd=str(root), check=True)


def test_gitignore_not_overwritten(tmp_path, capsys):
    root, _x = brownfield(tmp_path)
    custom = "custom-ignore-me/\n"
    write(root, ".gitignore", custom)
    assert init.run_init(root) == 0
    got = capsys.readouterr().out
    assert (root / ".gitignore").read_text(encoding="utf-8") == custom
    assert "skip: .gitignore (exists)" in got


def test_upgrade_to_new_files(tmp_path, capsys):
    root, _x = brownfield(tmp_path)
    assert init.run_init(root) == 0
    capsys.readouterr()
    # local customizations on managed files
    ci = root / ".github" / "workflows" / "ci.yml"
    ci.write_text(ci.read_text(encoding="utf-8") + "# local tweak\n", encoding="utf-8")
    vend = root / "af_lib" / "spec.py"
    vend.write_text(vend.read_text(encoding="utf-8") + "# local tweak\n", encoding="utf-8")
    modified = {p: p.read_bytes() for p in (ci, vend)}

    assert init.run_init(root, upgrade=True) == 0
    got = capsys.readouterr().out
    # R5: .new staged with current template/source content + diff instructions
    assert (root / ".github/workflows/ci.yml.new").read_text(encoding="utf-8") == init.CI_YML
    assert (root / "af_lib" / "spec.py.new").read_bytes() \
        == (REPO / "af_lib" / "spec.py").read_bytes()
    assert "diff .github/workflows/ci.yml .github/workflows/ci.yml.new" in got
    assert "diff af_lib/spec.py af_lib/spec.py.new" in got
    # originals byte-unchanged; untouched managed files get no .new
    for p, blob in modified.items():
        assert p.read_bytes() == blob
    assert not (root / "bin" / "af.new").exists()
    assert not (root / ".githooks" / "pre-commit.new").exists()

    # C7: a stale .new is a staging artifact — the next --upgrade overwrites it
    (root / "af_lib" / "spec.py.new").write_text("stale\n", encoding="utf-8")
    assert init.run_init(root, upgrade=True) == 0
    assert (root / "af_lib" / "spec.py.new").read_bytes() \
        == (REPO / "af_lib" / "spec.py").read_bytes()
    for p, blob in modified.items():
        assert p.read_bytes() == blob


def test_formal_init_phase_unaware(tmp_path, capsys):
    # F-020: the formal path writes no phase (no af.json without --mode, a
    # mode-only af.json with it), scaffolds no VISION, and reads none back;
    # its ci.yml carries no test anchor, so expected_ci — the template
    # --upgrade and graduation compare against — is the bare wall
    root, _x = brownfield(tmp_path / "plain")
    assert init.run_init(root) == 0
    assert not (root / "product" / "af.json").exists()
    assert not (root / "product" / "VISION.md").exists()
    assert init.read_phase(root) is None
    assert init.discovery_test_command(root) is None
    assert init.expected_ci(root) == init.CI_YML
    assert (root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8") \
        == init.CI_YML
    claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert init.CLAUDE_BLOCK in claude and init.DISCOVERY_BLOCK_PREFIX not in claude
    moded, _x = brownfield(tmp_path / "moded")
    assert init.run_init(moded, mode="visionary") == 0
    assert json.loads((moded / "product" / "af.json").read_text()) == {"mode": "visionary"}
    assert init.read_phase(moded) is None
    capsys.readouterr()

    # _stage: the ONE staging convention (--upgrade and graduation share it) —
    # <path>.new beside a byte-untouched original, plus the diff instruction
    ci = root / ".github" / "workflows" / "ci.yml"
    before = ci.read_bytes()
    init._stage(root, ci, b"new bytes\n")
    assert ci.read_bytes() == before
    assert (root / ".github" / "workflows" / "ci.yml.new").read_bytes() == b"new bytes\n"
    assert capsys.readouterr().out.strip() == (
        "did: staged .github/workflows/ci.yml.new — review with: "
        "diff .github/workflows/ci.yml .github/workflows/ci.yml.new")
