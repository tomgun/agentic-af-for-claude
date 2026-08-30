"""F-014 R1/R2/R5: af_lib.retro. Fixtures are tmp_path git repos with real
history (same scratch-repo style as tests/test_init.py / tests/test_gate.py);
the real repo is never touched. R3/R4 (router-text tripwires) live in the
commit-2 work unit, once commands/retro.md exists."""
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import retro  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.email=t@e.co", "-c", "user.name=t", *args],
                   cwd=cwd, capture_output=True, check=True, text=True)


def out(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True,
                          text=True, check=True).stdout.strip()


def snap(root, *msgs):
    git(root, "add", "-A")
    args = []
    for m in msgs or ("c",):
        args += ["-m", m]
    git(root, "commit", "-q", *args)


def grepo(tmp_path, files=None):
    root = mini_repo(tmp_path, files or {})
    git(root, "init", "-q")
    snap(root, "base")
    return root


def test_counts_waivers_and_skips(tmp_path):
    root = grepo(tmp_path)
    main = out(root, "symbolic-ref", "--short", "HEAD")

    write(root, "scratch.txt", "1\n")
    snap(root, "c1", "Sync-Waived: F-100 tests: first reason")
    write(root, "scratch.txt", "2\n")
    snap(root, "c2", "Sync-Waived: F-100 tests: second reason")
    write(root, "scratch.txt", "3\n")
    snap(root, "c3", "Sync-Waived: refactor: mechanical rename pass")
    write(root, "scratch.txt", "4\n")
    snap(root, "c4", "Rule-Skipped: two-round-panel-cap: reason one")

    # a commit on a branch NEVER checked out again — proves `git log --all`
    # reach beyond just the currently-checked-out branch
    git(root, "checkout", "-q", "-b", "side")
    write(root, "scratch.txt", "5\n")
    snap(root, "c5", "Rule-Skipped: two-round-panel-cap: reason two")
    git(root, "checkout", "-q", main)

    assert retro.count_waivers(root) == {"F-100 tests": 2, "refactor": 1}
    assert retro.count_skips(root) == {"two-round-panel-cap": 2}

    # malformed trailers are silently not counted (no new gate, per Scope)
    write(root, "scratch.txt", "6\n")
    snap(root, "c6", "Rule-Skipped: no colon reason here")
    assert retro.count_skips(root) == {"two-round-panel-cap": 2}


def test_promotion_threshold(tmp_path):
    root = grepo(tmp_path)
    msgs = [
        "Sync-Waived: F-100 tests: r1",
        "Sync-Waived: F-100 tests: r2",
        "Sync-Waived: F-100 tests: r3",
        "Sync-Waived: F-100 docs: r1",
        "Sync-Waived: F-100 docs: r2",
    ]
    for i, msg in enumerate(msgs):
        write(root, "scratch.txt", f"{i}\n")
        snap(root, f"c{i}", msg)

    # real threshold boundary: 3 occurrences appear, 2 don't
    cands = retro.promotion_candidates(root, threshold=3)
    assert cands == [{"key": "F-100 tests", "count": 3, "kind": "waiver"}]

    # raising the second key to 3 occurrences makes it appear too
    write(root, "scratch.txt", "5\n")
    snap(root, "c5", "Sync-Waived: F-100 docs: r3")
    cands = retro.promotion_candidates(root, threshold=3)
    assert {c["key"] for c in cands} == {"F-100 tests", "F-100 docs"}
    assert all(c["count"] == 3 and c["kind"] == "waiver" for c in cands)

    # a Rule-Skipped key at threshold is labeled kind "skip", not "waiver"
    for i, msg in enumerate([
        "Rule-Skipped: two-round-panel-cap: s1",
        "Rule-Skipped: two-round-panel-cap: s2",
        "Rule-Skipped: two-round-panel-cap: s3",
    ]):
        write(root, "scratch.txt", f"skip{i}\n")
        snap(root, f"skip{i}", msg)
    skip_cands = [c for c in retro.promotion_candidates(root, threshold=3)
                 if c["kind"] == "skip"]
    assert skip_cands == [{"key": "two-round-panel-cap", "count": 3, "kind": "skip"}]


def test_deletion_candidates(tmp_path):
    root = grepo(tmp_path, {
        "product/features/F-100-x.md": feature(
            "F-100", "shipped",
            code="[src/a.py, src/b.py, src/c.py]", tests="[]", docs="[]"),
        "src/a.py": "a = 1\n",
        "src/b.py": "b = 1\n",
        "src/c.py": "c = 1\n",
        "docs/note.md": "see src/c.py for details\n",
    })
    since = out(root, "rev-parse", "HEAD")  # the cutoff

    # b.py touched after the cutoff -> excluded on freshness alone;
    # a.py and c.py stay untouched after the cutoff
    write(root, "src/b.py", "b = 2\n")
    snap(root, "touch b")

    # a.py: untouched + unreferenced anywhere but its own owning feature file
    #   -> a real candidate
    # b.py: touched since the cutoff -> excluded
    # c.py: untouched, but named in docs/note.md's own prose -> excluded
    assert retro.deletion_candidates(root, since) == ["src/a.py"]

    # round-1 C6 negative path: a since_ref that doesn't resolve raises
    with pytest.raises(RuntimeError, match="does not resolve"):
        retro.deletion_candidates(root, "deadbeef0000")

    # round-1 C6 negative path: a since_ref that resolves but isn't an
    # ancestor of HEAD raises rather than silently narrowing the window
    git(root, "checkout", "-q", "-b", "side", since)
    write(root, "src/a.py", "a = 2\n")
    snap(root, "side commit")
    side_sha = out(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "-")
    with pytest.raises(RuntimeError, match="not an ancestor"):
        retro.deletion_candidates(root, side_sha)
