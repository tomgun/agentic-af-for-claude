"""F-014 R1/R2/R5: af_lib.retro. Fixtures are tmp_path git repos with real
history (same scratch-repo style as tests/test_init.py / tests/test_gate.py);
the real repo is never touched. R3/R4 (router-text tripwires, the F-009/
F-012/F-013 pattern) pin that commands/retro.md's instructions exist and
stay — never that a session obeys them: pytest cannot assert an LLM's
content-truth judgment (real drift found, a phase boundary actually
observed). Firing/content-truth is the same residual trust as /af:done's
verifier."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import retro  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402

ROUTER = (REPO / "commands" / "retro.md").read_text(encoding="utf-8")
DOC = (REPO / "docs" / "retro.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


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


def test_shipped_drift_audit():
    # R3: router-text tripwire only — pytest cannot assert a spawned
    # subagent actually finds real drift (that's a human/fresh-session
    # content-truth judgment, the same residual trust as /af:done's
    # verifier). Asserts: the per-feature fresh-context spawn is named, the
    # input set is the feature file plus its owns files (round-1 C5 wording
    # — two CATEGORIES, never a literal "three inputs" count since owns can
    # hold 1-3 files), and findings are relayed, never auto-fixed.
    r = ws(ROUTER)
    assert "status: shipped" in r
    assert "ONE fresh-context subagent per feature" in r
    assert "same shape as `/af:build`'s per-unit" in r
    assert ("the feature file, plus its `owns.code`/`owns.tests`/"
            "`owns.docs` files — nothing else") in r
    assert '"three inputs"' in r  # the corrected wording is present, negated
    assert "never literally" in r
    assert "two categories" in r.lower()
    assert "Relay every finding VERBATIM" in r
    assert "/af:retro` never edits anything itself" in r


def test_phase_boundary_run():
    # R4: router-text tripwire — the "before closing a phase... run
    # /af:retro" sentence is present AND explicitly labeled a process
    # convention (never a structural gate, since no `phase:` field exists
    # to key a check off of), AND the router names the single proposed
    # product/decisions/LOG.md line as the structural trace a run happened
    # (round-1 C2's fix for the "docs get ignored" gap).
    r = ws(ROUTER)
    assert ("before marking a phase in `product/plans/2026-08-founding-"
            "plan.md` (or its post-v1.0 successor) as closed, a human runs "
            "`/af:retro --since <the previous phase-closing ref>`") in r
    assert "PROCESS CONVENTION" in r
    assert "explicitly NOT a structural gate" in r
    assert "no `phase:` field exists" in r

    # the single proposed LOG.md line is named as the structural trace
    assert ("a single `product/decisions/LOG.md` line") in r
    assert ("N promotion candidates, M deletion candidates, K drift "
            "findings") in r
    assert "durable, git-committed trace that a run actually happened" in r
    assert "never an auto-commit" in r


def test_unwatched(tmp_path):
    # F-020 R8: shipped features whose owns.tests is empty after the gate's
    # blank-entry filtering — co-change is silent for them. Status is the
    # filter (in-progress/backlog never listed), IDs come back sorted, zero is
    # an empty list, and an unparseable feature file raises instead of
    # narrowing the list
    root = grepo(tmp_path, {
        "product/features/F-104-v.md": feature("F-104", "shipped", code="[src/d.py]",
                                               tests='[" "]'),
        "product/features/F-100-x.md": feature("F-100", "shipped", code="[src/a.py]"),
        "product/features/F-101-y.md": feature("F-101", "shipped", code="[src/b.py]",
                                               tests="[tests/test_b.py]"),
        "product/features/F-102-z.md": feature("F-102", "in-progress", code="[src/c.py]"),
        "product/features/F-103-w.md": feature("F-103", "backlog"),
    })
    assert retro.unwatched(root) == ["F-100", "F-104"]
    write(root, "product/features/F-101-y.md",
          feature("F-101", "shipped", code="[src/b.py]", tests="[tests/test_b.py]"))
    for fid in ("F-100", "F-104"):
        (root / "product" / "features" / f"{fid}-{'x' if fid == 'F-100' else 'v'}.md").unlink()
    assert retro.unwatched(root) == []
    write(root, "product/features/F-105-bad.md", "---\nid: [unclosed\n---\nbody\n")
    with pytest.raises(RuntimeError, match="unparseable"):
        retro.unwatched(root)
