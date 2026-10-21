"""F-003 R1-R5: af_lib.gate. Fixture repos are tmp_path git repos with real
history (base tag + scenario branches); the real repo is never touched."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import gate, spec  # noqa: E402
from af_lib.init import MODES, PHASES  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402

FEAT = "product/features/F-100-x.md"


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


def grepo(tmp_path, files):
    root = mini_repo(tmp_path, files)
    git(root, "init", "-q")
    snap(root, "base")
    git(root, "tag", "base")
    return root


def branch(root, name):
    git(root, "checkout", "-q", "-b", name, "base")


def gated(root, name, strict=False):
    return gate.run_gate(root, f"base...{name}", strict=strict)


OWNED = dict(code="[src/a.py]", tests="[tests/test_a.py]", docs="[docs/a.md]")
OWNED_FILES = {"src/a.py": "a = 1\n", "tests/test_a.py": "def test_a(): pass\n",
               "docs/a.md": "a\n"}


def test_co_change_and_waiver(tmp_path):
    root = grepo(tmp_path, {FEAT: feature("F-100", "in-progress", **OWNED),
                            **OWNED_FILES})
    # blocked: owned code touched, tests+docs untouched -> two findings
    branch(root, "s1")
    write(root, "src/a.py", "a = 2\n")
    snap(root, "wip")
    fnds = gated(root, "s1")
    assert len(fnds) == 2 and all(f.check == "co_change" for f in fnds)
    assert any("owns.tests" in f.message for f in fnds)
    assert any("owns.docs" in f.message for f in fnds)
    # feature-scoped all-waiver greens it
    branch(root, "s2")
    write(root, "src/a.py", "a = 3\n")
    snap(root, "wip", "Sync-Waived: F-100 all: emergency fix")
    assert gated(root, "s2") == []
    # tests-only waiver leaves the docs half blocked
    branch(root, "s3")
    write(root, "src/a.py", "a = 4\n")
    snap(root, "wip", "Sync-Waived: F-100 tests: covered elsewhere")
    fnds = gated(root, "s3")
    assert len(fnds) == 1 and "owns.docs" in fnds[0].message
    # repo-wide refactor waiver
    branch(root, "s4")
    write(root, "src/a.py", "a = 5\n")
    snap(root, "wip", "Sync-Waived: refactor: mechanical rename pass")
    assert gated(root, "s4") == []
    # malformed trailer, empty reason, unknown id: all loud findings
    branch(root, "s5")
    write(root, "src/a.py", "a = 6\n")
    snap(root, "wip", "Sync-Waived: bogus stuff")
    assert any("malformed" in f.message for f in gated(root, "s5"))
    branch(root, "s6")
    write(root, "src/a.py", "a = 7\n")
    snap(root, "wip", "Sync-Waived: F-100 docs:")
    assert any("malformed" in f.message for f in gated(root, "s6"))
    branch(root, "s7")
    write(root, "src/a.py", "a = 8\n")
    snap(root, "wip", "Sync-Waived: F-999 all: sounds legit")
    fnds = gated(root, "s7")
    assert any("unknown feature F-999" in f.message for f in fnds)
    assert any(f.check == "co_change" and "owns." in f.message for f in fnds)
    # pure rename: exempt (co_change and reverse_ownership)
    branch(root, "s8")
    (root / "src/a.py").rename(root / "src/a2.py")
    snap(root, "mv")
    assert gated(root, "s8", strict=True) == []
    # base-side-owns dodge: narrowing owns.code in the same diff still gates
    branch(root, "s9")
    write(root, "src/a.py", "a = 9\n")
    write(root, FEAT, feature("F-100", "in-progress", code="[]",
                              tests="[tests/test_a.py]", docs="[docs/a.md]"))
    snap(root, "dodge")
    fnds = gated(root, "s9")
    assert sum(f.check == "co_change" for f in fnds) == 2
    # narrowing also orphans the file: reverse_ownership catches the head side
    assert sum(f.check == "reverse_ownership" for f in fnds) == 1
    # retiring in this diff exempts co-change (owned code touched, no tests/docs)
    branch(root, "s11")
    write(root, "src/a.py", "a = 11\n")
    write(root, FEAT, feature("F-100", "retired", **OWNED)
          + "## Notes / decisions\n- 2026-08-23 [decision] retired\n")
    snap(root, "retire with last touch")
    assert gated(root, "s11") == []
    # green: code + tests + docs co-change
    branch(root, "s10")
    write(root, "src/a.py", "a = 10\n")
    write(root, "tests/test_a.py", "def test_a(): assert True\n")
    write(root, "docs/a.md", "a v10\n")
    snap(root, "full")
    assert gated(root, "s10") == []


def test_reverse_ownership(tmp_path):
    # two-commit base: legacy.py exists at the baseline commit, the rest after
    root = mini_repo(tmp_path, {"src/legacy.py": "old = 1\n"})
    git(root, "init", "-q")
    snap(root, "c1")
    c1 = out(root, "rev-parse", "HEAD")
    write(root, FEAT, feature("F-100", "in-progress", code="[src/a.py]"))
    write(root, "product/features/F-101-b.md",
          feature("F-101", "backlog", code="[src/b.py]"))
    write(root, "src/a.py", "a = 1\n")
    write(root, "src/b.py", "b = 1\n")
    write(root, ".gitignore", "*.pyc\n")
    write(root, "product/baseline.json", json.dumps({"commit": c1}))
    snap(root, "c2")
    git(root, "tag", "base")
    # unowned new code blocked; in-progress-owned change green
    branch(root, "r1")
    write(root, "src/new.py", "n = 1\n")
    write(root, "src/a.py", "a = 2\n")
    snap(root)
    fnds = gated(root, "r1")
    assert [f.path for f in fnds] == ["src/new.py"]
    assert fnds[0].check == "reverse_ownership"
    # backlog ownership does NOT satisfy
    branch(root, "r2")
    write(root, "src/b.py", "b = 2\n")
    snap(root)
    assert [f.path for f in gated(root, "r2")] == ["src/b.py"]
    # unowned tests/docs/md: strict-only
    branch(root, "r3")
    write(root, "tests/test_new.py", "def test_n(): pass\n")
    write(root, "docs/new.md", "n\n")
    write(root, "notes.md", "n\n")
    snap(root)
    assert gated(root, "r3") == []
    fnds = gated(root, "r3", strict=True)
    assert len(fnds) == 3 and all("--strict" in f.message for f in fnds)
    # exempt set: product/**, .claude/**, .gitignore
    branch(root, "r4")
    write(root, "product/plans/x.md", "p\n")
    write(root, ".claude/settings.json", "{}\n")
    write(root, ".gitignore", "*.pyc\n*.log\n")
    snap(root)
    assert gated(root, "r4", strict=True) == []
    # baseline grandfathers legacy.py, never new files
    branch(root, "r5")
    write(root, "src/legacy.py", "old = 2\n")
    write(root, "src/new2.py", "n = 2\n")
    snap(root)
    assert [f.path for f in gated(root, "r5")] == ["src/new2.py"]
    # bad baseline.json: finding, and grandfathering is off (fail-closed)
    branch(root, "r6")
    write(root, "product/baseline.json", '{"commit": "zzz", "extra": 1}')
    write(root, "src/legacy.py", "old = 3\n")
    snap(root)
    fnds = gated(root, "r6")
    assert any("schema" in f.message and f.path.endswith("baseline.json")
               for f in fnds)
    assert any(f.path == "src/legacy.py" for f in fnds)

    # self-serve baseline kill switch (D2): a baseline minted INSIDE the range
    # cannot grandfather its own backdoor, and touching baseline.json needs a
    # decisions line
    branch(root, "r7")
    write(root, "src/backdoor.py", "b = 1\n")
    snap(root, "sneak in code")
    inside = out(root, "rev-parse", "HEAD")
    write(root, "product/baseline.json", json.dumps({"commit": inside}))
    snap(root, "bless it")
    fnds = gated(root, "r7")
    assert any("ancestor of the gated base" in f.message for f in fnds)
    assert any("decisions-line" in f.message for f in fnds)
    assert any(f.path == "src/backdoor.py" for f in fnds)

    # retiring feature's base-side owns still satisfy reverse ownership (D8)
    branch(root, "r8")
    write(root, FEAT, feature("F-100", "retired", code="[src/a.py]")
          + "## Notes / decisions\n- 2026-08-23 [decision] retired\n")
    write(root, "src/a.py", "a = 99\n")
    snap(root)
    assert gated(root, "r8", strict=True) == []


NOTES = "## Notes / decisions\n\n- 2026-08-23 seeded\n"


def test_shipped_requirements_protection(tmp_path):
    root = grepo(tmp_path, {
        FEAT: feature("F-100", "shipped", **OWNED) + NOTES, **OWNED_FILES})
    changed = feature("F-100", "shipped", reqs=[("R1", "changed", "true")], **OWNED)
    # blocked bare: requirements changed, notes untouched
    branch(root, "q1")
    write(root, FEAT, changed + NOTES)
    snap(root)
    fnds = gated(root, "q1")
    assert len(fnds) == 1 and fnds[0].check == "shipped_requirements"
    # green with a decisions-line addition
    branch(root, "q2")
    write(root, FEAT, changed + NOTES + "- 2026-08-23 [decision] R1 amended\n")
    snap(root)
    assert gated(root, "q2") == []
    # whitespace-only addition still blocked
    branch(root, "q3")
    write(root, FEAT, changed + NOTES + "\n   \n")
    snap(root)
    assert len(gated(root, "q3")) == 1
    # owns changes of a shipped feature need the same ceremony (D6)
    widened = feature("F-100", "shipped", code="[src/a.py, src/anything/]",
                      tests="[tests/test_a.py]", docs="[docs/a.md]")
    branch(root, "q4")
    write(root, FEAT, widened + NOTES)
    write(root, "src/anything/evil.py", "e = 1\n")
    snap(root, "widen", "Sync-Waived: F-100 all: nothing to see")
    fnds = gated(root, "q4", strict=True)
    assert any(f.check == "shipped_requirements" and "owns" in f.message
               for f in fnds)
    branch(root, "q5")
    write(root, FEAT, widened + NOTES + "- 2026-08-23 [decision] owns widened\n")
    write(root, "src/anything/fine.py", "f = 1\n")
    snap(root, "widen", "Sync-Waived: F-100 all: infra move")
    assert gated(root, "q5", strict=True) == []

    # id-change laundering: in-place id swap strips every protection -> blocked (D1)
    branch(root, "q6")
    write(root, FEAT, feature("F-777", "in-progress",
                              reqs=[("R1", "gutted", "true")], **OWNED) + NOTES)
    write(root, "src/a.py", "a = 666\n")
    write(root, "tests/test_a.py", "def test_a(): pass  # gutted\n")
    write(root, "docs/a.md", "gutted\n")
    snap(root, "launder")
    fnds = gated(root, "q6")
    assert any(f.check == "feature_files" and "ids are permanent" in f.message
               for f in fnds)

    # a base-side feature file that fails to parse is a gate finding
    bad = grepo(tmp_path / "bad", {
        "product/features/F-999-bad.md": "---\nid: [unclosed\n---\nbody\n"})
    branch(bad, "b1")
    write(bad, "product/plans/n.md", "n\n")
    snap(bad)
    fnds = gated(bad, "b1")
    assert any(f.check == "feature_files" and "unparseable at base" in f.message
               for f in fnds)


def test_status_flip_and_wip_limit(tmp_path):
    root = grepo(tmp_path, {
        FEAT: feature("F-100", "backlog", code="[src/a.py]"),
        "product/features/F-101-y.md": feature("F-101", "in-progress",
                                               code="[src/b.py]"),
        "product/features/F-102-z.md": feature("F-102", "backlog",
                                               code="[src/c.py]"),
        "src/a.py": "a = 1\n", "src/b.py": "b = 1\n", "src/c.py": "c = 1\n"})
    # drive-by flip: only the feature's own file touched (subtracted) -> blocked
    branch(root, "w1")
    write(root, FEAT, feature("F-100", "in-progress", code="[src/a.py]"))
    snap(root)
    fnds = gated(root, "w1")
    assert len(fnds) == 1 and fnds[0].check == "status_flip"
    # flip + owned-file touch, wip 2 <= 2: green
    branch(root, "w2")
    write(root, FEAT, feature("F-100", "in-progress", code="[src/a.py]"))
    write(root, "src/a.py", "a = 2\n")
    snap(root)
    assert gated(root, "w2") == []

    def three_wip(name, extra=None):
        branch(root, name)
        write(root, FEAT, feature("F-100", "in-progress", code="[src/a.py]"))
        write(root, "product/features/F-102-z.md",
              feature("F-102", "in-progress", code="[src/c.py]"))
        write(root, "src/a.py", "a = 3\n")
        write(root, "src/c.py", "c = 3\n")
        for rel, text in (extra or {}).items():
            write(root, rel, text)
        snap(root)
        return gated(root, name)

    # 3 in-progress at head > default 2: blocked
    fnds = three_wip("w3")
    assert len(fnds) == 1 and fnds[0].check == "wip_limit" and "3 in-progress" in fnds[0].message
    # af.json raise honored when a decisions line rides along
    fnds = three_wip("w4", {"product/af.json": '{"wip_limit": 3}',
                            "product/decisions/LOG.md": "- 2026-08-23 raised wip\n"})
    assert fnds == []
    # af.json touched without a decisions line: blocked
    fnds = three_wip("w5", {"product/af.json": '{"wip_limit": 3}'})
    assert len(fnds) == 1 and "decisions-line" in fnds[0].message
    # bad af.json (unknown key): schema finding, default limit still enforced
    fnds = three_wip("w6", {"product/af.json": '{"wip_limit": 3, "x": 1}',
                            "product/decisions/LOG.md": "- 2026-08-23 raised wip\n"})
    assert any('optional "wip_limit"' in f.message for f in fnds)
    assert any("3 in-progress" in f.message for f in fnds)
    # F-007 widening: mode rides beside wip_limit; a typo'd mode is a finding
    # the day it's written (F-013 consumes the value later)
    fnds = three_wip("w6m", {"product/af.json":
                             '{"wip_limit": 3, "mode": "visionary"}',
                             "product/decisions/LOG.md":
                             "- 2026-08-24 raised wip, set mode\n"})
    assert fnds == []
    fnds = three_wip("w6b", {"product/af.json": '{"wip_limit": 3, "mode": "yolo"}',
                             "product/decisions/LOG.md":
                             "- 2026-08-24 raised wip\n"})
    assert any('and/or "mode"' in f.message for f in fnds)
    # F-020 widening: phase rides beside both; the only valid value is
    # "discovery" (absent = formal) — "formal" spelled out is a finding, and
    # the default limit stays enforced under it
    fnds = three_wip("w6p", {"product/af.json":
                             '{"wip_limit": 3, "mode": "visionary", "phase": "discovery"}',
                             "product/decisions/LOG.md":
                             "- 2026-09-13 raised wip, phase\n"})
    assert fnds == []
    fnds = three_wip("w6q", {"product/af.json": '{"wip_limit": 3, "phase": "formal"}',
                             "product/decisions/LOG.md":
                             "- 2026-09-13 raised wip\n"})
    assert any('and/or "phase" (discovery|graduating)' in f.message for f in fnds)
    assert any("3 in-progress" in f.message for f in fnds)
    # whitespace-only LOG.md touch is NOT a decisions line (D4)
    fnds = three_wip("w7", {"product/af.json": '{"wip_limit": 3}',
                            "product/decisions/LOG.md": "\n\n\n"})
    assert any("decisions-line" in f.message for f in fnds)
    # wip_limit: 0 and true violate the one-key int>=1 schema
    fnds = three_wip("w8", {"product/af.json": '{"wip_limit": 0}',
                            "product/decisions/LOG.md": "- 2026-08-23 note\n"})
    assert any('optional "wip_limit"' in f.message for f in fnds)
    fnds = three_wip("w9", {"product/af.json": '{"wip_limit": true}',
                            "product/decisions/LOG.md": "- 2026-08-23 note2\n"})
    assert any('optional "wip_limit"' in f.message for f in fnds)
    # F-023 widening: a project-wide lens set rides beside the others, judged by the
    # one list validator (spec.validate_lens_list) — a string, an empty list and a
    # non-slug are each the schema finding naming the key; the limit stays enforced
    fnds = three_wip("wl", {"product/af.json": '{"wip_limit": 3, "lenses": ["testing"]}',
                             "product/decisions/LOG.md": "- 2026-10-03 lenses\n"})
    assert fnds == []
    for n, bad in enumerate(('"testing"', "[]", '["../x"]')):
        fnds = three_wip(f"wl{n}", {"product/af.json": '{"wip_limit": 3, "lenses": %s}' % bad,
                                     "product/decisions/LOG.md": "- 2026-10-03 lenses\n"})
        assert any('and/or "lenses" (non-empty list of slugs)' in f.message for f in fnds), bad
        assert any("3 in-progress" in f.message for f in fnds), bad

    # exempt-zone paths listed in owns are not flip tickets (D5)
    branch(root, "w10")
    write(root, FEAT, feature("F-100", "in-progress",
                              code="[src/a.py]",
                              docs="[product/decisions/LOG.md]"))
    write(root, "product/decisions/LOG.md", "- 2026-08-23 free ticket?\n")
    snap(root)
    fnds = gated(root, "w10")
    assert any(f.check == "status_flip" for f in fnds)

    # R4 amendment (2026-09-06): the drive-by cases above (w1: in-progress
    # flip, w10: exempt-zone touch) stay blocked unchanged — case (c).
    # (a) flip-only PR to shipped with full R5 freshness evidence (verdict
    # match, ancestor reviewed-sha, identical reqs/owns, zero owned-file
    # drift) -> exempt from the owned-file-touch demand, gate fully green
    rsha = out(root, "rev-parse", "base")
    review = (f"## Acceptance review\n- verdict: match\n"
              f"- reviewed-sha: {rsha}\n")
    branch(root, "w11")
    write(root, FEAT, feature("F-100", "shipped", code="[src/a.py]") + review)
    snap(root, "flip only")
    assert gated(root, "w11") == []
    # (b1) fail-closed restore: no acceptance review section at all ->
    # status_flip fires again; check 6 fires independently (duplicate loudness)
    branch(root, "w12")
    write(root, FEAT, feature("F-100", "shipped", code="[src/a.py]"))
    snap(root, "flip only, no review")
    fnds = gated(root, "w12")
    assert any(f.check == "status_flip" for f in fnds)
    assert any(f.check == "shipped_flip" for f in fnds)
    # (b2) fail-closed restore: verdict mismatch
    branch(root, "w13")
    write(root, FEAT, feature("F-100", "shipped", code="[src/a.py]")
          + f"## Acceptance review\n- verdict: mismatch\n- reviewed-sha: {rsha}\n")
    snap(root, "flip only, mismatch")
    assert any(f.check == "status_flip" for f in gated(root, "w13"))
    # (b3) fail-closed restore: an owned file changed after reviewed-sha —
    # the edit landed before the gated base, so the range is still flip-only
    # (owned-file-touch demand unmet), but freshness sees the drift
    branch(root, "w14")
    write(root, "src/a.py", "a = 14\n")
    snap(root, "landed edit after review")
    mid = out(root, "rev-parse", "HEAD")
    write(root, FEAT, feature("F-100", "shipped", code="[src/a.py]") + review)
    snap(root, "flip only")
    fnds = gate.run_gate(root, f"{mid}...w14")
    assert any(f.check == "status_flip" for f in fnds)


def test_shipped_flip_and_retire(tmp_path):
    root = grepo(tmp_path, {FEAT: feature("F-100", "in-progress", **OWNED),
                            **OWNED_FILES})

    def review(sha, verdict="match"):
        return f"## Acceptance review\n- verdict: {verdict}\n- reviewed-sha: {sha}\n"

    def impl(name, n):
        branch(root, name)
        write(root, "src/a.py", f"a = {n}\n")
        write(root, "tests/test_a.py", f"def test_a(): assert {n}\n")
        write(root, "docs/a.md", f"a v{n}\n")
        snap(root, "impl")
        return out(root, "rev-parse", "HEAD")

    # clean flip: verdict match, fresh reviewed-sha, review commit on top
    r = impl("ok", 1)
    write(root, FEAT, feature("F-100", "shipped", **OWNED) + review(r))
    snap(root, "ship")
    assert gated(root, "ok") == []
    # no review at all
    impl("norev", 2)
    write(root, FEAT, feature("F-100", "shipped", **OWNED))
    snap(root, "ship")
    fnds = gated(root, "norev")
    assert len(fnds) == 1 and fnds[0].check == "shipped_flip"
    # verdict mismatch
    r = impl("mism", 3)
    write(root, FEAT, feature("F-100", "shipped", **OWNED) + review(r, "mismatch"))
    snap(root, "ship")
    assert any("verdict: match" in f.message for f in gated(root, "mism"))
    # stale: owned file edited after the review
    r = impl("stale", 4)
    write(root, FEAT, feature("F-100", "shipped", **OWNED) + review(r))
    snap(root, "ship")
    write(root, "src/a.py", "a = 44\n")
    snap(root, "sneaky edit")
    assert any("after review" in f.message for f in gated(root, "stale"))
    # requirements edited post-review -> parsed-identical rule blocks
    r = impl("reqs", 5)
    write(root, FEAT, feature("F-100", "shipped",
                              reqs=[("R1", "different", "true")], **OWNED) + review(r))
    snap(root, "ship")
    assert any("stale" in f.message for f in gated(root, "reqs"))
    # owns narrowed post-review -> same rule blocks
    r = impl("owns", 6)
    write(root, FEAT, feature("F-100", "shipped", code="[src/a.py]",
                              tests="[tests/test_a.py]", docs="[]") + review(r))
    snap(root, "ship")
    assert any("stale" in f.message for f in gated(root, "owns"))
    # unresolvable reviewed-sha
    impl("ghost", 7)
    write(root, FEAT, feature("F-100", "shipped", **OWNED) + review("0" * 40))
    snap(root, "ship")
    assert any("does not resolve" in f.message for f in gated(root, "ghost"))
    # resolvable but not an ancestor of the gated head
    branch(root, "side")
    write(root, "docs/a.md", "side\n")
    snap(root, "side")
    side = out(root, "rev-parse", "HEAD")
    impl("nonanc", 8)
    write(root, FEAT, feature("F-100", "shipped", **OWNED) + review(side))
    snap(root, "ship")
    assert any("not an ancestor" in f.message for f in gated(root, "nonanc"))
    # new file entering at shipped routes through the freshness check
    n_feat = "product/features/F-200-n.md"
    n_owns = dict(code="[src/n.py]", tests="[tests/test_n.py]", docs="[docs/n.md]")
    branch(root, "new")
    write(root, "src/n.py", "n = 1\n")
    write(root, "tests/test_n.py", "def test_n(): pass\n")
    write(root, "docs/n.md", "n\n")
    write(root, n_feat, feature("F-200", "in-progress", **n_owns))
    snap(root, "seed")
    r = out(root, "rev-parse", "HEAD")
    write(root, n_feat, feature("F-200", "shipped", **n_owns) + review(r))
    snap(root, "ship")
    assert gated(root, "new") == []
    branch(root, "newbad")
    write(root, "src/m.py", "m = 1\n")
    write(root, "product/features/F-201-m.md",
          feature("F-201", "shipped", code="[src/m.py]"))
    snap(root, "no review")
    fnds = gated(root, "newbad")
    assert len(fnds) == 1 and fnds[0].check == "shipped_flip"
    # deleting a feature file is blocked - retire instead
    branch(root, "del")
    (root / FEAT).unlink()
    snap(root, "rm")
    fnds = gated(root, "del")
    assert any(f.check == "feature_files" and "retire instead" in f.message
               for f in fnds)
    # retire: decisions entry present, owns released, test deletion allowed
    branch(root, "ret")
    write(root, FEAT, feature("F-100", "retired", **OWNED)
          + "## Notes / decisions\n- 2026-08-23 [decision] retired\n")
    (root / "tests/test_a.py").unlink()
    snap(root, "retire")
    assert gated(root, "ret") == []
    # retire without a decisions entry: blocked
    branch(root, "retbad")
    write(root, FEAT, feature("F-100", "retired", **OWNED))
    snap(root, "retire")
    assert any("decisions entry" in f.message for f in gated(root, "retbad"))
    # fail-closed: nonsense ranges raise (the CLI maps this to exit 1)
    with pytest.raises(Exception):
        gate.run_gate(root, "nonsense...alsobad")
    with pytest.raises(Exception):
        gate.run_gate(root, "no-dots-here")


def test_adopter_footprint_exemption(tmp_path):
    # F-005 amendment 3a + diff-critic D1: the footprint exemption applies only
    # on a genuine adoption range (ZERO feature files at base) or when the
    # baseline predates the range — adopter mode is not self-grantable
    root = grepo(tmp_path, {"legacy.py": "x = 1\n"})  # pre-af: no features at base
    base_sha = out(root, "rev-parse", "HEAD")
    branch(root, "adopt")
    write(root, "product/baseline.json", json.dumps({"commit": base_sha}))
    write(root, "product/decisions/LOG.md", "# Decision log\n- adopted af\n")
    write(root, "product/features/F-001-adopt-af.md", feature("F-001", "backlog"))
    write(root, "bin/af", "#!/usr/bin/env python3\n")
    write(root, "af_lib/checks.py", "x = 1\n")
    write(root, ".githooks/pre-commit", "#!/bin/sh\n")
    write(root, ".github/workflows/ci.yml", "name: ci\n")
    write(root, "CLAUDE.md", "# CLAUDE.md\nrules\naf block\n")
    write(root, "docs/lenses/security.md", "- assets: <fill at the first /af:plan>\n")
    snap(root, "adopt")
    assert gated(root, "adopt", strict=True) == []
    # F-005 R6/D6: the docs the agents read are footprint too — a post-adoption range
    # (baseline at its base) filling a seeded lens's specifics or adding a lens doc raises
    # no reverse_ownership finding; the control is PR review (docs/adoption.md). An unowned
    # doc the framework never installs stays gated (red against: a bare `docs/` prefix in
    # the footprint)
    adopt_sha = out(root, "rev-parse", "HEAD")
    git(root, "checkout", "-q", "-b", "fill", "adopt")
    write(root, "docs/lenses/security.md", "- assets: the ledger\n")
    write(root, "docs/lenses/x.md", "- a: b\n")
    write(root, "docs/CODE_QUALITY.md", "## Ours\n")
    write(root, "docs/other.md", "ours\n")
    snap(root, "fill specifics")
    fnds = gate.run_gate(root, f"{adopt_sha}...fill", strict=True)
    assert [(f.check, f.path) for f in fnds] == [("reverse_ownership", "docs/other.md")]
    assert fnds[0].message.startswith("unowned tests/docs (--strict)")

    # D1 attack regression: an af-managed repo (features at base) cannot be
    # downgraded by minting a baseline + decisions line in the same diff
    attack = grepo(tmp_path / "attack", {FEAT: feature("F-100", "backlog"),
                                         "legacy.py": "x = 1\n"})
    asha = out(attack, "rev-parse", "HEAD")
    branch(attack, "downgrade")
    write(attack, "product/baseline.json", json.dumps({"commit": asha}))
    write(attack, "product/decisions/LOG.md", "# log\n- totally legit\n")
    write(attack, "af_lib/evil.py", "e = 1\n")
    snap(attack, "mint baseline")
    fnds = gated(attack, "downgrade", strict=True)
    assert any("not self-grantable" in f.message for f in fnds)
    assert any(f.path == "af_lib/evil.py" and f.check == "reverse_ownership"
               for f in fnds)
    # without a baseline (the framework repo itself) the same paths stay gated — the
    # docs footprint included (red against: the exemption applied outside adopter mode)
    branch(attack, "nobase")
    write(attack, "bin/af", "#!/usr/bin/env python3\n")
    write(attack, "docs/lenses/x.md", "- a: b\n")
    snap(attack, "no baseline")
    fnds = gated(attack, "nobase", strict=True)
    assert {f.path for f in fnds} == {"bin/af", "docs/lenses/x.md"}
    assert all(f.check == "reverse_ownership" for f in fnds)


def test_staged_refused_outside_discovery(tmp_path):
    # F-020 R12: `staged` is a discovery-only literal. The phase route reads an
    # absent af.json, or one without a phase key, as formal: the range must be
    # BASE...HEAD and the formal legs run — the trace leg never does. Break seen:
    # the route treating an absent key as discovery (the range returned no
    # reverse_ownership finding, only trace)
    root = grepo(tmp_path, {"legacy.py": "x = 1\n",
                            "product/af.json": '{"mode": "visionary"}\n'})
    with pytest.raises(ValueError, match=r"BASE\.\.\.HEAD"):
        gate.run_gate(root, "staged")
    (root / "product" / "af.json").unlink()
    with pytest.raises(ValueError, match=r"BASE\.\.\.HEAD"):
        gate.run_gate(root, "staged")
    git(root, "checkout", "--", "product/af.json")
    branch(root, "s1")
    write(root, "src/new.py", "n = 1\n")
    snap(root)
    fnds = gated(root, "s1")
    assert [(f.check, f.path) for f in fnds] == [("reverse_ownership", "src/new.py")]


def test_graduation_harvest_round_trip(tmp_path):
    # F-020 R7: the graduation PR lands each harvested feature as shipped over a
    # base with ZERO feature files, in two steps — X adds baseline + decisions
    # line + the feature at backlog, Y flips it to shipped citing X. The gate,
    # not prose, licenses that flip: a review citing the graduation base is
    # refused (no feature file exists there), and no review is the plain
    # shipped_flip finding
    root = grepo(tmp_path, {"game/play.py": "score = 0\n"})
    base_sha = out(root, "rev-parse", "HEAD")
    harvested = dict(code="[game/play.py]", tests="[]", docs="[]")

    def harvest(name):
        branch(root, name)
        write(root, "product/baseline.json", json.dumps({"commit": base_sha}))
        write(root, "product/decisions/LOG.md",
              "# log\n- 2026-09-13 [graduate] discovery → formal\n")
        write(root, FEAT, feature("F-100", "backlog", **harvested))
        snap(root, "harvest")
        return out(root, "rev-parse", "HEAD")

    def review(sha):
        return f"## Acceptance review\n- verdict: match\n- reviewed-sha: {sha}\n"

    x = harvest("grad")
    write(root, FEAT, feature("F-100", "shipped", **harvested) + review(x))
    snap(root, "ship")
    assert gated(root, "grad", strict=True) == []
    # reviewed-sha = the graduation base: the file is absent there
    harvest("grad-base")
    write(root, FEAT, feature("F-100", "shipped", **harvested) + review(base_sha))
    snap(root, "ship")
    fnds = gated(root, "grad-base", strict=True)
    assert [f.check for f in fnds] == ["shipped_flip"]
    assert "feature file absent at reviewed-sha" in fnds[0].message
    # no review at all
    harvest("grad-norev")
    write(root, FEAT, feature("F-100", "shipped", **harvested))
    snap(root, "ship")
    fnds = gated(root, "grad-norev", strict=True)
    assert [f.check for f in fnds] == ["shipped_flip"]


def test_budget_raise_co_change(tmp_path):
    # F-002 R8. Section 1, on strings: the MAX_* value diff
    bc = gate.budget_changes
    assert bc("MAX_LOC = 100\n", "MAX_LOC = 120\n") == [("MAX_LOC", "100", "120")]
    assert bc("MAX_LOC = 100  # note\n", "MAX_LOC = 100\n") == []
    assert bc("MAX_LOC = 1\n", "MAX_LOC = 1\nMAX_SKILLS = 8\n") == [("MAX_SKILLS", None, "8")]
    assert bc("MAX_HOOKS = 2\nMAX_LOC = 1\n", "MAX_LOC = 1\n") == [("MAX_HOOKS", "2", None)]
    # the named accepted threat, pinned so a widening of _MAX_RE is deliberate
    assert bc("MAX_LOC = 1\n", "MAX_LOC = 1\n    MAX_LOC = 9\nMAX_LOC: int = 9\n") == []
    assert bc("", "MAX_A = x" + " " * 20000 + "y") == [("MAX_A", None, "x" + " " * 20000 + "y")]
    assert bc("", "MAX_LOC=100\n") == [("MAX_LOC", None, "100")]
    assert bc("", "MAX_LOC = 1\nMAX_HOOKS = 2\n") == [("MAX_HOOKS", None, "2"),
                                                     ("MAX_LOC", None, "1")]

    # Section 2, on a repo: base is the merge-base, evidence is LOG growth alone
    checks_py, ci, log = "af_lib/checks.py", ".github/workflows/ci.yml", "product/decisions/LOG.md"
    notes = feature("F-100", "backlog") + "## Notes / decisions\n- a\n"
    root = grepo(tmp_path, {checks_py: "MAX_LOC = 100\nMAX_HOOKS = 2\nX = 1\n",
                            ci: "name: ci\n", log: "- 2026-10-19 seed\n", FEAT: notes})
    raise_msg = ("MAX_LOC changed (100 -> 120) without a product/decisions/LOG.md "
                 "addition in the same range")
    wall = (ci, "the CI wall changed without a product/decisions/LOG.md addition "
                "in the same range")

    def raises(rng):
        return [(f.path, f.message) for f in gate.run_gate(root, rng)
                if f.check == "budget_raise"]

    def scenario(name, *edits):
        branch(root, name)
        for rel, text in edits:
            write(root, rel, text)
        snap(root)
        return raises(f"base...{name}")

    raised = (checks_py, "MAX_LOC = 120\nMAX_HOOKS = 2\nX = 1\n")
    assert scenario("bare", raised) == [(checks_py, raise_msg)]
    assert scenario("logged", raised, (log, "- 2026-10-19 seed\n- raised\n")) == []
    assert scenario("notes", raised, (FEAT, notes + "- raised\n")) == [(checks_py, raise_msg)]
    assert scenario("ws", raised, (log, "- 2026-10-19 seed\n\n\n")) == [(checks_py, raise_msg)]
    assert scenario("other", (checks_py, "MAX_LOC = 100\nMAX_HOOKS = 2\nX = 2\n")) == []
    assert scenario("ci-edit", (ci, "name: wall\n")) == [wall]
    # changed and changed back inside the range compares equal
    branch(root, "revert")
    write(root, *raised)
    snap(root)
    write(root, checks_py, "MAX_LOC = 100\nMAX_HOOKS = 2\nX = 1\n")
    snap(root)
    assert raises("base...revert") == []
    # deleted and pure-renamed walls are touched walls (-M100% would hide the rename)
    branch(root, "ci-del")
    git(root, "rm", "-q", ci)
    snap(root)
    assert raises("base...ci-del") == [wall]
    branch(root, "ci-mv")
    git(root, "mv", ci, ".github/workflows/off.yml")
    snap(root)
    assert raises("base...ci-mv") == [wall]
    # main moving its own budget after the fork never leaks into the branch's range
    git(root, "checkout", "-q", "-b", "trunk", "base")
    write(root, checks_py, "MAX_LOC = 999\nMAX_HOOKS = 2\nX = 1\n")
    snap(root)
    assert scenario("feat", ("src/x.py", "x = 1\n")) == []
    assert raises("trunk...feat") == []
    # the CLI path
    branch(root, "cli")
    write(root, *raised)
    snap(root)
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "check", "--gate",
                        "base...cli"], cwd=root, capture_output=True, text=True, timeout=120)
    assert p.returncode == 1
    assert f"budget_raise: {checks_py}: {raise_msg}" in p.stdout.splitlines()

    # a baseline introduced by the range itself never stands the MAX_* leg down
    selfadopt = scenario("self-adopt", raised, ("product/baseline.json",
                         json.dumps({"commit": out(root, "rev-parse", "base")})))
    assert (checks_py, raise_msg) in selfadopt

    # adopter (a valid baseline already at base): the MAX_* leg stands down, the wall's does not
    git(root, "checkout", "-q", "base")
    write(root, "product/baseline.json", json.dumps({"commit": out(root, "rev-parse", "HEAD")}))
    snap(root, "baseline")
    git(root, "tag", "-f", "base")
    assert scenario("adopt-raise", raised) == []
    assert scenario("adopt-ci", raised, (ci, "name: wall\n")) == [wall]

    # discovery phase: the gate is trace alone, R8 does not run
    assert scenario("disc", raised, (ci, "name: wall\n"),
                    ("product/af.json", '{"phase": "discovery"}\n')) == []
    assert [f.check for f in gate.run_gate(root, "base...disc")] == []


def test_af_json_models_schema(tmp_path):
    """F-023 R10's gate leg (F-003's schema check): a `models` map rides beside the other
    af.json keys, judged by the one validator spec.validate_model_map — `null` reads as
    absent, a bad value is ONE schema finding naming the offender. Breaks seen red: the
    allowed key set without "models" (the valid case flags an unknown key); the
    validator's message dropped from the finding (the literal)."""
    root = grepo(tmp_path, {FEAT: feature("F-100", "backlog")})
    log = "product/decisions/LOG.md"

    def schema(name, af_json):
        branch(root, name)
        write(root, "product/af.json", af_json)
        write(root, log, f"- 2026-10-21 models {name}\n")
        snap(root)
        return gated(root, name)
    assert schema("valid", '{"models": {"critic": "opus", "specialist.security": "opus"}}') == []
    assert schema("null", '{"models": null}') == []
    shape = {"wip_limit": "int >= 1", "mode": "|".join(MODES), "phase": "|".join(PHASES),
             "lenses": "non-empty list of slugs", "models": "role → model name"}
    keys = " and/or ".join(f'"{k}" ({shape[k]})' for k in spec.AF_JSON_KEYS)
    why = spec.validate_model_map({"critic": ""})
    assert why.endswith("(got critic: '')")
    fnds = schema("empty", '{"models": {"critic": ""}}')
    assert [(f.check, f.path, f.message) for f in fnds] == [
        ("wip_limit", "product/af.json", f"schema: optional {keys} — {why}")]
    assert '"models" (role → model name)' in fnds[0].message
