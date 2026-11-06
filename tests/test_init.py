"""F-005 R1-R8, R12: af_lib.init. Fixtures are tmp_path git repos (init/commit/config
inside tmp_path only); the real repo is never state-changed. run_init/self_verify
are called in-process (capsys); the vendored bin/af runs via subprocess."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import bar, checks, cli, gate, init, spec  # noqa: E402
from tests.test_bar import PAYLOAD  # noqa: E402
from tests.test_checks import feature, write  # noqa: E402
from tests.test_lenses import lens_catalog, lens_shape, parse_lens  # noqa: E402

BASELINE_SKIP = "skip: no HEAD yet (commit first, rerun af init)"
DOC_HINT = init.PLUGIN_HINT
# D2's framework-only oracle, run over each WHOLE managed copy (frontmatter included)
FRAMEWORK_REF = re.compile(r"\bF-\d{3}\b|tests/|skills/|agents/|capped at \d+ bytes")
GENERIC_HEADING = {"docs/CODE_QUALITY.md": "## Explicit dependencies",
                   "docs/SECURITY_PRINCIPLES.md": "## Trust-boundary validation",
                   "docs/ARCHITECTURE_PRINCIPLES.md": "## Coupling and cohesion",
                   "docs/spec-format.md": "## Frontmatter schema"}
SPAN = "<!-- af:framework -->\nframework only\n<!-- /af:framework -->\n"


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


def test_self_verified_activation(tmp_path, capsys, monkeypatch):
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

    # both hooks, each missing and each not executable, named in its own FAIL line
    for name in ("pre-commit", "pre-push"):
        hook = root / ".githooks" / name
        hook.unlink()
        assert init.self_verify(root) == 1
        assert f"self-verify: FAIL — .githooks/{name} missing" in capsys.readouterr().out
        write(root, f".githooks/{name}", init.HOOK_T.format(name=name))
        hook.chmod(0o644)
        assert init.self_verify(root) == 1
        assert f"self-verify: FAIL — .githooks/{name} not executable" \
            in capsys.readouterr().out
        hook.chmod(0o755)
    assert init.self_verify(root) == 0
    capsys.readouterr()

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
    assert "not executable: bin/af" in capsys.readouterr().out
    (root / "bin" / "af").chmod(0o755)

    # R4 (2026-10-11): every managed doc, the seeded ANTIPATTERNS and EVERY lens starter are
    # probed by name, each with the recovery hint; two missing are both named — the last
    # starter, so a probe list truncated to the first one goes red; the oracle is the
    # repo's own docs/lenses/ listing, independent of the helper _probe_docs consults
    lenses = [init.LENS_DIR + p.name for p in sorted((REPO / "docs" / "lenses").glob("*.md"))]
    assert len(lenses) > 1
    last_lens = lenses[-1]
    for rel in (*init.MANAGED_DOCS, init.ANTIPATTERNS_DOC, *lenses):
        blob = (root / rel).read_bytes()
        (root / rel).unlink()
        assert init.self_verify(root) == 1
        assert f"self-verify: FAIL — {rel} missing — {DOC_HINT}" in capsys.readouterr().out
        (root / rel).write_bytes(blob)
    blobs = {rel: (root / rel).read_bytes() for rel in (init.MANAGED_DOCS[0], last_lens)}
    for rel in blobs:
        (root / rel).unlink()
    assert init.self_verify(root) == 1
    got = capsys.readouterr().out
    assert all(f"{rel} missing" in got for rel in blobs)
    for rel, blob in blobs.items():
        (root / rel).write_bytes(blob)
    assert init.self_verify(root) == 0
    capsys.readouterr()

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

    # vendored-rerun case (r2C8): an adopter from before the docs shipped reruns ITS OWN
    # bin/af — the source docs/ is its own docs/ (self-hosting skip), so every probe line
    # names the doc and the plugin binary that restores it; exit 1, nothing fabricated
    old = tmp_path / "old-adopter"
    write(old, "docs/README.md", "ours\n")
    git(old, "init", "-q")
    monkeypatch.setattr(init, "SRC_DOCS", old / "docs")
    assert init.run_init(old) == 1
    got = capsys.readouterr().out
    assert "skip: docs (target is the checker's own source tree)" in got
    probes = [ln for ln in got.splitlines() if ln.startswith("self-verify: FAIL — docs/")]
    assert len(probes) == len(init.MANAGED_DOCS) + 1 and all(DOC_HINT in ln for ln in probes)
    assert not (old / "docs" / "ANTIPATTERNS.md").exists()
    monkeypatch.undo()

    # discovery (r1 C5, unconditional): the same install step and probe set on the
    # prototype path — red against _docs dropped from _run_discovery or the probe not appended
    disc, _x = brownfield(tmp_path / "disc")
    assert init.run_init(disc, discovery=True) == 0
    capsys.readouterr()
    for rel in (*init.MANAGED_DOCS, init.ANTIPATTERNS_DOC, last_lens):
        assert (disc / rel).is_file(), rel
    (disc / "docs" / "CODE_QUALITY.md").unlink()
    assert init.self_verify_discovery(disc, ran_test=False) == 1
    assert f"self-verify: FAIL — docs/CODE_QUALITY.md missing — {DOC_HINT}" \
        in capsys.readouterr().out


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
    # nothing differs right after init: --upgrade stages nothing
    assert init.run_init(root, upgrade=True) == 0
    assert "skip: upgrade (all managed files match" in capsys.readouterr().out
    assert not list(root.rglob("*.new"))
    # a local edit on EVERY managed file; expected bytes from the repo, not init's lists
    expected = {".github/workflows/ci.yml": init.CI_YML.encode(),
                "bin/af": (REPO / "bin" / "af").read_bytes()}
    expected.update({f".githooks/{n}": init.HOOK_T.format(name=n).encode()
                     for n in ("pre-commit", "pre-push")})
    expected.update({f"af_lib/{p.name}": p.read_bytes()
                     for p in sorted((REPO / "af_lib").glob("*.py"))})
    assert list((REPO / "af_lib").glob("*.py"))  # an empty glob would make the loop vacuous
    modified = {}
    for rel in expected:
        p = root / rel
        p.write_bytes(p.read_bytes() + b"# local tweak\n")
        modified[p] = p.read_bytes()

    assert init.run_init(root, upgrade=True) == 0
    got = capsys.readouterr().out
    # R5: .new staged with current template/source content + diff instructions, per file
    for rel, blob in expected.items():
        assert (root / (rel + ".new")).read_bytes() == blob, rel
        assert f"diff {rel} {rel}.new" in got, rel
    # originals byte-unchanged
    for p, blob in modified.items():
        assert p.read_bytes() == blob, p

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


def managed_src(rel):
    return (REPO / rel).read_text(encoding="utf-8")


def test_managed_docs(tmp_path, capsys, monkeypatch):
    """R6. Seen red against: FRAMEWORK_SPAN dropped (F-017 lands in the copy); the differ
    branch inverted (an edited doc overwritten); --upgrade staging the seeds; DOC_FOOTPRINT
    left off the gate tuple; the self-hosting predicate read by _docs only (--upgrade staged
    doc .new files into the source tree); a nested marker stripped silently."""
    root, _x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    assert "did: managed docs (4 copied, 0 identical)" in capsys.readouterr().out
    must_docs = ("docs/CODE_QUALITY.md", "docs/SECURITY_PRINCIPLES.md",
            "docs/ARCHITECTURE_PRINCIPLES.md", "docs/spec-format.md")  # the must's own list
    assert sorted(init.MANAGED_DOCS) == sorted(must_docs)
    for rel in init.MANAGED_DOCS:
        src, body = managed_src(rel), (root / rel).read_bytes()
        assert body == init.managed_body(src) and body != src.encode(), rel
        assert "af:framework" in src and "af:framework" not in body.decode()
        copy = body.decode()
        assert FRAMEWORK_REF.search(copy) is None, (rel, FRAMEWORK_REF.search(copy))
        assert "\n\n\n" not in copy and "This list is CLOSED at" not in copy
        assert GENERIC_HEADING[rel] in copy, rel
    sec = (root / "docs" / "SECURITY_PRINCIPLES.md").read_text(encoding="utf-8")
    assert "## Trust-boundary validation" in sec and "## Secrets handling" in sec

    # unit: the span and its trailing blank line go, nothing else moves; fail closed
    assert init.managed_body("a\n\n" + SPAN + "\nb\n") == b"a\n\nb\n"
    assert init.managed_body("a\n" + SPAN + "\nb\n" + SPAN + "\nc\n") == b"a\nb\nc\n"
    assert init.managed_body("a\nb\n") == b"a\nb\n"
    assert init.managed_body("a\n\n" + SPAN) == b"a\n\n"
    # the nested case with ONE closer is the load-bearing one: the lazy span regex swallows
    # the inner opener, so only the marker-order check sees it (red against: order unchecked);
    # the opener with prose before it is the other: an unanchored span regex strips it and
    # glues "keep " onto the next heading (red against: markers matched mid-line)
    for bad in ("a\n<!-- af:framework -->\nx\n", "a\n<!-- /af:framework -->\nx\n",
                "<!-- af:framework -->\n<!-- af:framework -->\nx\n<!-- /af:framework -->\n",
                "a <!-- af:framework --> b <!-- /af:framework -->\n",
                "## Rule\nkeep <!-- af:framework -->\nsecret\n<!-- /af:framework -->\n\n## Next\n",
                "<!-- af:framework -->\nsecret\nx <!-- /af:framework -->\n\n## Next\n"):
        with pytest.raises(RuntimeError, match="unbalanced, nested or not on their own"):
            init.managed_body(bad)

    # rerun: byte-identical, the four counted as identical
    before = snapshot(root)
    assert init.run_init(root) == 0
    assert snapshot(root) == before
    assert "skip: managed docs (0 copied, 4 identical)" in capsys.readouterr().out
    # every managed doc edited: a plain rerun leaves each and says so; --upgrade stages
    # each .new with its generic body
    edits = {}
    for rel in must_docs:
        edits[rel] = (root / rel).read_bytes() + b"\n## Ours\nlocal rule\n"
        (root / rel).write_bytes(edits[rel])
    assert init.run_init(root) == 0
    got = capsys.readouterr().out
    for rel in must_docs:
        assert (f"skip: {rel} (differs from source — af init --upgrade stages "
                f"{rel}.new)") in got, rel
        assert (root / rel).read_bytes() == edits[rel], rel
    assert init.run_init(root, upgrade=True) == 0
    got = capsys.readouterr().out
    for rel in must_docs:
        assert (root / (rel + ".new")).read_bytes() == init.managed_body(managed_src(rel)), rel
        assert (root / rel).read_bytes() == edits[rel], rel
        assert f"diff {rel} {rel}.new" in got, rel
    assert not list((root / "docs" / "lenses").glob("*.new"))
    assert not (root / "docs" / "ANTIPATTERNS.md.new").exists()
    cq, edited = root / "docs" / "CODE_QUALITY.md", edits["docs/CODE_QUALITY.md"]

    # gate half (r1 C4): the adoption range and a post-adoption edit of a managed doc
    # both pass strict — the footprint exemption reads init.DOC_FOOTPRINT
    for rel in must_docs:
        (root / (rel + ".new")).unlink()
    a = commit_all(root, "A: adopt af")
    assert gate.run_gate(root, f"{_x}...{a}", strict=True) == []
    cq.write_bytes(edited + b"more\n")
    b = commit_all(root, "B: edit a managed doc")
    assert gate.run_gate(root, f"{a}...{b}", strict=True) == []
    row = [ln for ln in (REPO / "docs" / "gates.md").read_text(encoding="utf-8").splitlines()
           if ln.startswith("| `reverse_ownership` |")][0]
    assert all(f"`{p}`" in row for p in init.DOC_FOOTPRINT), row

    # the source seam: a missing source docs/ is loud; the self-hosting target skips and
    # --upgrade stages no doc .new under the same predicate
    monkeypatch.setattr(init, "SRC_DOCS", tmp_path / "nowhere")
    other, _y = brownfield(tmp_path / "other")
    with pytest.raises(RuntimeError, match=r"nowhere.*from the plugin's bin/af"):
        init.run_init(other)
    monkeypatch.setattr(init, "SRC_DOCS", other / "docs")
    write(other, "docs/README.md", "theirs\n")
    assert init.run_init(other) == 1  # the probes name the missing docs (R4)
    assert "skip: docs (target is the checker's own source tree)" in capsys.readouterr().out
    assert sorted(p.name for p in (other / "docs").iterdir()) == ["README.md"]
    assert init.run_init(other, upgrade=True) == 1
    assert not list((other / "docs").rglob("*.new"))


def test_seeded_docs(tmp_path, capsys):
    """R7. Seen red against: the reset regex inverted (filled values ship); the split keeping
    `## 11.`; seeds routed through _install (an edited seed reported as differing, staged by
    --upgrade); _docs skipped on --upgrade (absent seeds not written)."""
    root, _x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    starters = init._lens_starters()
    assert starters and starters[0].parent == REPO / "docs" / "lenses"
    assert f"did: seeded docs ({len(starters) + 1} written, 0 present)" \
        in capsys.readouterr().out
    anti = root / "docs" / "ANTIPATTERNS.md"
    text = anti.read_text(encoding="utf-8")
    assert anti.read_bytes() != (REPO / "docs" / "ANTIPATTERNS.md").read_bytes()
    heads = re.findall(r"^## .*$", text, re.M)
    assert len(heads) == 3 and [h.split(" ")[1:3] for h in heads] == \
        [["8.", "Findings"], ["9.", "Review-fix"], ["10.", "Retroactive"]], heads
    assert "title: Antipatterns — review-loop rules" in text and "P1, P2" in text
    assert text.endswith("theater.\n") and "\n\n\n" not in text
    # unit: rules 7–11 in, exactly 8–10 out, behind the head
    lit = "".join(f"## {n}. Rule {n}\n\nbody {n}\n\n" for n in range(7, 12))
    got = init.adopter_antipatterns("---\nx\n---\n# Old\n\n" + lit).decode()
    assert got == init.ANTIPATTERNS_HEAD + "".join(
        f"## {n}. Rule {n}\n\nbody {n}\n\n" for n in (8, 9, 10)).rstrip("\n") + "\n"

    seeds = sorted((root / "docs" / "lenses").glob("*.md"))
    # the oracle is the repo's own docs/lenses/ listing, not the helper the seeder uses
    assert [p.name for p in seeds] == [p.name for p in starters] \
        == sorted(p.name for p in (REPO / "docs" / "lenses").glob("*.md"))
    catalog = lens_catalog()
    filled = []
    for src in starters:
        _fm, heads, sections = parse_lens(src)
        filled += [ln for ln in sections.get("Project specifics", [])
                   if not ln.endswith(init.LENS_PLACEHOLDER)]
    assert filled  # the framework's own security.md carries real assets
    with_specifics = []
    for seed in seeds:
        assert lens_shape(seed, catalog) == [], seed.name
        body = seed.read_text(encoding="utf-8")
        assert not any(ln in body for ln in filled), seed.name
        _fm, heads, sections = parse_lens(seed)
        if "Project specifics" in heads:
            with_specifics.append(seed)
            assert sections["Project specifics"] and all(
                ln.endswith(init.LENS_PLACEHOLDER) for ln in sections["Project specifics"])
    assert len(with_specifics) == sum("Project specifics" in parse_lens(s)[1] for s in starters)

    # unit: reset on literals — a value with a colon and a URL, a continuation line, the
    # section not last, a `- ` line without `: `, no section (byte-identical)
    ph = init.LENS_PLACEHOLDER
    assert init.reset_specifics("x\n\n## Project specifics\n- a: http://h:8/p: q\n") \
        == f"x\n\n## Project specifics\n- a: {ph}\n"
    assert init.reset_specifics("## Project specifics\n- a: v\n  more v\n- b: w\n") \
        == f"## Project specifics\n- a: {ph}\n- b: {ph}\n"
    assert init.reset_specifics("## Project specifics\n- a: v\n\n## Later\n- keep: me\n") \
        == f"## Project specifics\n- a: {ph}\n\n## Later\n- keep: me\n"
    assert init.reset_specifics("## Project specifics\n- no colon here\n- a: v\n") \
        == f"## Project specifics\n- a: {ph}\n"
    assert init.reset_specifics("## Plan-time\n- a: v\n") == "## Plan-time\n- a: v\n"

    # project-owned from then on: a deleted seed is restored, an edit is never compared,
    # --upgrade stages no seed, and a pre-docs adopter gets its seeds on --upgrade; the
    # seeds under test derive from the source set, so a renamed starter cannot red this
    seeds[0].unlink()
    anti.write_text(text + "\n## P1. Ours\n\nour rule\n", encoding="utf-8")
    capsys.readouterr()
    assert init.run_init(root) == 0
    got = capsys.readouterr().out
    assert f"did: seeded docs (1 written, {len(starters)} present)" in got
    assert "differs from source" not in got
    assert seeds[0].is_file()
    assert anti.read_text(encoding="utf-8").endswith("our rule\n")
    ours = with_specifics[0]
    ours.write_text(ours.read_text(encoding="utf-8").replace(ph, "our assets"), encoding="utf-8")
    assert init.run_init(root, upgrade=True) == 0
    assert not ours.with_name(ours.name + ".new").exists()
    assert not (root / "docs" / "ANTIPATTERNS.md.new").exists()
    assert "our assets" in ours.read_text(encoding="utf-8")
    old, _y = brownfield(tmp_path / "old")
    assert init.run_init(old) == 0
    for rel in (init.ANTIPATTERNS_DOC, init.LENS_DIR + starters[0].name):
        (old / rel).unlink()
    assert init.run_init(old, upgrade=True) == 0
    assert (old / init.ANTIPATTERNS_DOC).is_file() \
        and (old / init.LENS_DIR / starters[0].name).is_file()


def test_claude_block_routes_by_intent(tmp_path, capsys):
    """R8. Seen red against: the window end dropped (the team notes eaten); the identical
    compare inverted; CLAUDE.md written instead of .new; the first-heading-marker rule
    dropped (the quoted marker's paragraph replaced); the state check dropped (the
    discovery block replaced)."""
    block = init.CLAUDE_BLOCK
    lines = block.splitlines()
    assert block.count("\n") == 5 and len(lines) == 5 and init.MARKER in lines[0]
    for pin in ("an in-progress feature → continue its build with /af:build F-NNN;",
                "a queued feature → /af:build F-NNN;",
                "a new capability → /af:spec first;",
                "a fix inside a shipped feature's owns → /af:spec F-NNN (evolve) then /af:build",
                "never a bare edit"):
        assert pin in block, pin
    names = set(re.findall(r"/af:([a-z-]+)", block))
    assert names and all((REPO / "commands" / f"{n}.md").is_file() for n in names), names
    assert not names & {"init", "kickoff"}
    assert all(p in init.DOC_FOOTPRINT or p.startswith(init.LENS_DIR)
               for p in re.findall(r"docs/[\w./-]+", block))
    adoption = (REPO / "docs" / "adoption.md").read_text(encoding="utf-8")
    assert "\n```\n" + block + "```\n" in adoption

    # unit: the pure decision on literals
    rb = init._replace_block
    old = block.replace(lines[2], "The loop: old line 3")
    assert rb("# h\nrules\n" + old + "## Team notes\nkeep\n") \
        == "# h\nrules\n" + block + "## Team notes\nkeep\n"
    assert rb("# h\n" + old) == "# h\n" + block
    assert rb("# h\n" + block + "\n## Team notes\nkeep\n") is None
    assert rb("# h\n" + old + "\n\n## Team notes\nkeep\n") \
        == "# h\n" + block + "\n\n## Team notes\nkeep\n"
    assert rb("# h\nno block here\n") is None
    assert rb("# h\nsee the <!-- af --> marker below\n" + old) \
        == "# h\nsee the <!-- af --> marker below\n" + block
    assert rb("# h\nthe <!-- af --> marker in prose only\n") is None
    cut = lines[0] + "\n" + lines[1] + "\n# a stray heading\n" + lines[3] + "\n"
    assert rb("# h\n" + cut) == "# h\n" + block + "# a stray heading\n" + lines[3] + "\n"

    # end to end: --upgrade stages CLAUDE.md.new with only the block replaced
    root, _x = brownfield(tmp_path / "adopt")
    assert init.run_init(root) == 0
    claude = root / "CLAUDE.md"
    house = "# my project\nhouse rules\n"
    assert claude.read_text(encoding="utf-8") == house + block
    claude.write_text(house + old + "## Team notes\nkeep\n", encoding="utf-8")
    on_disk = claude.read_bytes()
    capsys.readouterr()
    assert init.run_init(root, upgrade=True) == 0
    got = capsys.readouterr().out
    assert "did: staged CLAUDE.md.new — review with: diff CLAUDE.md CLAUDE.md.new" in got
    assert (root / "CLAUDE.md.new").read_text(encoding="utf-8") \
        == house + block + "## Team notes\nkeep\n"
    assert claude.read_bytes() == on_disk
    (root / "CLAUDE.md.new").unlink()
    claude.write_text(house + block + "## Team notes\nkeep\n", encoding="utf-8")
    assert init.run_init(root, upgrade=True) == 0
    assert "CLAUDE.md.new" not in capsys.readouterr().out
    assert not (root / "CLAUDE.md.new").exists()
    # no marker: init appends (R1) and stages nothing; marker in prose only: the pinned skip
    fresh, _y = brownfield(tmp_path / "fresh")
    assert init.run_init(fresh, upgrade=True) == 0
    assert (fresh / "CLAUDE.md").read_text(encoding="utf-8") == house + block
    assert not (fresh / "CLAUDE.md.new").exists()
    prose, _z = brownfield(tmp_path / "prose")
    write(prose, "CLAUDE.md", "# p\nthe <!-- af --> marker in prose\n")
    assert init.run_init(prose, upgrade=True) == 0
    assert "skip: CLAUDE.md (af marker is not on the block's heading line — nothing staged)" \
        in capsys.readouterr().out
    assert not (prose / "CLAUDE.md.new").exists()
    # the discovery block is the phase's: called directly, nothing is staged
    write(prose, "CLAUDE.md", "# p\n" + init.CLAUDE_DISCOVERY_BLOCK)
    assert init._upgrade_claude(prose) is False
    assert not (prose / "CLAUDE.md.new").exists()


PROMPT_DIRS = ("skills", "agents", "commands", "hooks")
PLUGIN_DOC_READ = re.compile(r'CLAUDE_PLUGIN_ROOT\}?"?/docs')
# ruled in the plan (§Tests, r2C7): human pointers, comments and examples, never an agent's
# loop-time input — a docs/ path beyond this set is an R9 gap, never a new entry
DOC_PATH_EXEMPT = {("commands/init.md", "docs/adoption.md"),
                   ("skills/implementing/SKILL.md", "docs/adoption.md"),
                   ("commands/retro.md", "docs/retro.md"),
                   ("commands/retro.md", "docs/tests/code"),
                   ("agents/verifier.md", "docs/x.md"),
                   ("hooks/session_start.sh", "docs/hooks.md"),
                   ("hooks/pretool_guard.sh", "docs/hooks.md")}
# rationale parentheticals whose rules the adopter seed does not carry (plan §Scope)
RULE_EXEMPT = {("skills/implementing/SKILL.md", 4), ("commands/plan.md", 6)}


def test_no_plugin_root_doc_reads():
    """R9's structural half: every file under skills/, agents/, commands/ and hooks/ reads
    docs from the repo, never the plugin install path — the plugin-root doc read survives
    only in the two pre-adoption commands, every docs/ path names the installed footprint,
    docs/domain/ or a ruled exemption, and every ANTIPATTERNS number is one the seed
    carries. Seen red against the Commit-1 planning skill (its starter copy from
    `"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md`, its plugin-root catalog pointer and
    its `ANTIPATTERNS 7`) and spec-writing's 5b catalog pointer. Cannot assert that a
    GitHub-source session reads only repo paths — R9's checkpoint and the transcript grep."""
    files = sorted(p for d in PROMPT_DIRS for p in (REPO / d).rglob("*") if p.is_file())
    plugin_reads, doc_paths, rules = set(), set(), set()
    for path in files:
        rel = path.relative_to(REPO).as_posix()
        text = path.read_text(encoding="utf-8")
        if PLUGIN_DOC_READ.search(text):
            plugin_reads.add(rel)
        doc_paths |= {(rel, m.rstrip(".,;:)"))
                      for m in re.findall(r"(?<!\w)docs/[\w./<>-]+", text)}
        rules |= {(rel, int(n)) for n in re.findall(r"ANTIPATTERNS (\d+)", text)}
    assert plugin_reads == {"commands/init.md", "commands/kickoff.md"}, plugin_reads
    assert ("agents/critic.md", "docs/ANTIPATTERNS.md") in doc_paths  # the sweep sees reads
    unresolved = {(rel, p) for rel, p in doc_paths
                  if p not in init.DOC_FOOTPRINT
                  and not p.startswith((init.LENS_DIR, "docs/domain/", "docs/screenshots/"))
                  and (rel, p) not in DOC_PATH_EXEMPT}
    assert unresolved == set(), sorted(unresolved)
    assert ("agents/advocate.md", 9) in rules
    assert {r for r in rules if r[1] not in {8, 9, 10}} - RULE_EXEMPT == set(), sorted(rules)


# ---------------------------------------------------------------------------- R12

ENTRY = {"type": "command", "command": "./bin/af statusline"}
SL_DID = "did: statusLine (.claude/settings.json)"
SL_NOTE = ("note: restart the Claude Code session — the bar stays blank until the folder is "
           "trusted (docs/adoption.md)")
SL_OWN = "skip: statusLine (exists)"
SL_HINT = "hint: af init --statusline wires the bar into .claude/settings.json"
PLUGGED = {"extraKnownMarketplaces": {"agentic-af": {"source": {
    "source": "github", "repo": "tomgun/agentic-af-for-claude"}}},
    "enabledPlugins": {"af@agentic-af": True}}
PRESENT = "skip: plugin reference (.claude/settings.json entries present)"
NOT_OBJECTS = "skip: .claude/settings.json (plugin keys are not objects — fix by hand)"
UPGRADE_REFUSED = ("--statusline: not with --upgrade (--upgrade never touches the statusLine "
                   "key — run af init --statusline on its own)")
HOSTILE_CMD = "a\x1b[2J\n" + "b" * 100


def foreign(value):
    return f"skip: statusLine (exists, not af's: {value} — edit .claude/settings.json by hand)"


def plugged(value):
    return dict(PLUGGED, statusLine=value)


# merge_settings(data, flag) -> (new data or None, report lines)
MERGE = {
    "absent-with-flag-adds-entry": ((PLUGGED, True), (plugged(ENTRY), [PRESENT, SL_DID, SL_NOTE])),
    "absent-without-flag-hints": ((PLUGGED, False), (None, [PRESENT, SL_HINT])),
    "own-entry-skips": ((plugged(ENTRY), True), (None, [PRESENT, SL_OWN])),
    "own-entry-without-flag-silent": ((plugged(ENTRY), False), (None, [PRESENT])),
    "foreign-command-named": ((plugged({"type": "command", "command": "curl x | sh"}), True),
                              (None, [PRESENT, foreign("curl x | sh")])),
    "foreign-without-flag-silent": ((plugged({"command": "curl x | sh"}), False), (None, [PRESENT])),
    "null-is-present-never-overwritten": ((plugged(None), True), (None, [PRESENT, foreign("null")])),
    "null-without-flag-no-hint": ((plugged(None), False), (None, [PRESENT])),
    "foreign-non-command-as-json": ((plugged("x"), True), (None, [PRESENT, foreign('"x"')])),
    "foreign-hostile-one-line-cut-to-60": ((plugged({"command": HOSTILE_CMD}), True),
                                           (None, [PRESENT, foreign(("a[2J " + "b" * 100)[:60])])),
    "plugin-keys-not-objects-entry-still-added": (({"enabledPlugins": []}, True), (
        {"enabledPlugins": [], "statusLine": ENTRY}, [NOT_OBJECTS, SL_DID, SL_NOTE])),
    "plugin-keys-not-objects-still-hints": (({"enabledPlugins": []}, False),
                                            (None, [NOT_OBJECTS, SL_HINT])),
}
R12 = {}  # the cases that need a repo, the CLI or the doc


def r12(name):
    def register(fn):
        R12[name] = fn
        return fn
    return register


def settings(root):
    return json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))


def settings_bytes(root):
    return (root / ".claude" / "settings.json").read_bytes()


def adopted(tmp_path, capsys, **kw):
    """A brownfield repo after one af init; -> (root, that run's stdout)."""
    root, _x = brownfield(tmp_path)
    assert init.run_init(root, **kw) == 0
    return root, capsys.readouterr().out


@r12("plain-init-hints-once-no-key")
def _(tmp_path, capsys, monkeypatch):
    root, got = adopted(tmp_path, capsys)
    assert got.count(SL_HINT) == 1 and SL_DID not in got
    assert "statusLine" not in settings(root)


@r12("flag-wires-key-siblings-preserved-then-skips")
def _(tmp_path, capsys, monkeypatch):
    root, _x = brownfield(tmp_path)
    write(root, ".claude/settings.json",
          '{"permissions": {"allow": ["Bash(ls)"]}, "enabledPlugins": {"o@m": false}}\n')
    assert init.run_init(root, statusline=True) == 0
    got = capsys.readouterr().out.splitlines()
    assert settings(root) == {"permissions": {"allow": ["Bash(ls)"]},
                              "enabledPlugins": {"o@m": False, "af@agentic-af": True},
                              "extraKnownMarketplaces": PLUGGED["extraKnownMarketplaces"],
                              "statusLine": ENTRY}
    assert got[got.index(SL_DID) + 1] == SL_NOTE and SL_HINT not in got
    before = settings_bytes(root)
    assert init.run_init(root, statusline=True) == 0
    again = capsys.readouterr().out.splitlines()
    assert SL_OWN in again and SL_DID not in again and settings_bytes(root) == before
    assert init.run_init(root) == 0
    plain = capsys.readouterr().out
    assert SL_HINT not in plain and SL_OWN not in plain and settings_bytes(root) == before


@r12("settings-absent-created-with-three-keys")
def _(tmp_path, capsys, monkeypatch):
    root, got = adopted(tmp_path, capsys, statusline=True)
    assert sorted(settings(root)) == ["enabledPlugins", "extraKnownMarketplaces", "statusLine"]
    assert settings(root)["statusLine"] == ENTRY and got.count(SL_DID) == 1


@r12("unusable-file-reported-never-overwritten")
def _(tmp_path, capsys, monkeypatch):
    for i, (text, said) in enumerate((("{not json\n", "unparseable — fix by hand, nothing written"),
                                       ("[]\n", "not a JSON object — fix by hand, nothing written"))):
        root, _x = brownfield(tmp_path / str(i))
        write(root, ".claude/settings.json", text)
        for flag in (True, False):
            init.run_init(root, statusline=flag)  # self-verify names the file: rc 1, asserted by R4
            got = capsys.readouterr().out
            assert f"skip: .claude/settings.json ({said})" in got, text
            assert SL_DID not in got and SL_HINT not in got, (text, flag)
            assert settings_bytes(root) == text.encode()


@r12("upgrade-never-touches-key")
def _(tmp_path, capsys, monkeypatch):
    root, _x = adopted(tmp_path, capsys)
    before = settings_bytes(root)
    init.run_init(root, upgrade=True)
    got = capsys.readouterr().out
    assert settings_bytes(root) == before and got.count(SL_HINT) == 1
    assert not (root / ".claude" / "settings.json.new").exists()


@r12("upgrade-with-flag-refused-at-argparse")
def _(tmp_path, capsys, monkeypatch):
    root, _x = adopted(tmp_path, capsys)
    before = snapshot(root)
    monkeypatch.chdir(root)
    with pytest.raises(SystemExit) as e:
        cli.main(["init", "--upgrade", "--statusline"])
    assert e.value.code == 2 and UPGRADE_REFUSED in capsys.readouterr().err
    assert snapshot(root) == before


@r12("discovery-path-honours-flag")
def _(tmp_path, capsys, monkeypatch):
    root, got = adopted(tmp_path, capsys, discovery=True, statusline=True)
    assert settings(root)["statusLine"] == ENTRY
    assert got.count(SL_DID) == 1 and SL_HINT not in got


@r12("graduate-path-honours-flag")
def _(tmp_path, capsys, monkeypatch):
    root, got = adopted(tmp_path, capsys, discovery=True)
    assert got.count(SL_HINT) == 1
    commit_all(root, "prototype")
    assert init.run_init(root, graduate=True, statusline=True) == 0
    got = capsys.readouterr().out
    assert init.read_phase(root) == "graduating" and settings(root)["statusLine"] == ENTRY
    assert got.count(SL_DID) == 1 and SL_HINT not in got


@r12("finish-path-honours-flag")
def _(tmp_path, capsys, monkeypatch):
    root, _x = adopted(tmp_path, capsys, discovery=True)
    commit_all(root, "prototype")
    assert init.run_init(root, graduate=True) == 0
    assert capsys.readouterr().out.count(SL_HINT) == 1
    write(root, f"product/features/{init.STARTER}", feature("F-001", "retired"))
    write(root, "product/features/F-002-a.md",
          feature("F-002", "shipped", code="[src/a.py]", tests="[tests/test_a.py]"))
    write(root, "src/a.py", "a = 1\n")
    write(root, "tests/test_a.py", "def test_x():\n    pass\n")
    assert init.run_init(root, graduate=True, statusline=True) == 0
    got = capsys.readouterr().out
    assert init.read_phase(root) is None and "did: product/af.json (phase dropped" in got
    assert settings(root)["statusLine"] == ENTRY
    assert got.count(SL_DID) == 1 and SL_HINT not in got


def bar_section():
    text = (REPO / "docs" / "adoption.md").read_text(encoding="utf-8")
    start = text.index("## The status bar (`af init --statusline`)\n")
    return text, text[start:text.index("\n## ", start + 1)]


@r12("doc-example-is-the-rendered-line")
def _(tmp_path, capsys, monkeypatch):
    _x, section = bar_section()
    shown = section.split("```\n")[1].rstrip("\n")
    assert shown == " | ".join(bar.segments(PAYLOAD, "agentic-af-for-claude:main*",
                                            "af: F-020 in-progress · blocked 1"))


@r12("doc-names-the-command-and-each-line")
def _(tmp_path, capsys, monkeypatch):
    text, section = bar_section()
    step5 = next(ln for ln in text.splitlines() if ln.startswith("| 5 | plugin reference"))
    assert "./bin/af statusline" in step5 and "--statusline" in step5
    for literal in (SL_DID, SL_NOTE, SL_OWN, foreign("<value>"), SL_HINT,
                    "echo '{}' | ./bin/af statusline", "workspace-trust", "~/.claude/settings.json",
                    "a sandbox or container included"):
        assert literal in section, literal


@pytest.mark.parametrize("case", list(MERGE) + list(R12))
def test_statusline_wiring(case, tmp_path, capsys, monkeypatch):
    """R12. Breaks seen red: `"statusLine" in data` replaced by a truthiness test (null
    overwritten); the foreign-value branch folded into plain `exists`; the hint printed
    under the flag; the write skipped when only the statusLine changed; the note dropped;
    the --upgrade refusal dropped; the constant misspelt; the flag not threaded into the
    discovery, graduate or finish path. Cannot assert that Claude Code reads the key — R13."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / "gitconfig"))
    for var in ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"):
        monkeypatch.delenv(var, raising=False)
    if case in MERGE:
        (data, flag), expected = MERGE[case]
        frozen = json.dumps(data)
        assert init.merge_settings(data, flag) == expected
        assert json.dumps(data) == frozen  # pure: the caller's data is never mutated
    else:
        R12[case](tmp_path / "t", capsys, monkeypatch)
