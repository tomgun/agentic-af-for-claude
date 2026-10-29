"""F-002 R1-R4: af_lib.checks. Fixtures are tmp_path mini-repos; real-repo
assertions are library-level only (never subprocess `af check --all` at root)."""
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, cli, init, spec  # noqa: E402

GREEN_CLAUDE = "# CLAUDE.md\nrules\n"


def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def feature(fid, status, code="[]", tests="[]", docs="[]", reqs=None):
    reqs = reqs if reqs is not None else [("R1", "does a thing", "true")]
    lines = ["---", f"id: {fid}", f"title: feature {fid}", f"status: {status}",
             "owns:", f"  code: {code}", f"  tests: {tests}", f"  docs: {docs}",
             "requirements:"]
    for rid, must, test in reqs:
        lines += [f"  - id: {rid}", f'    must: "{must}"']
        lines += ["    manual: true"] if test == "MANUAL" else [f'    test: "{test}"']
    lines += ["---", "## Why", "body"]
    return "\n".join(lines) + "\n"


def mini_repo(tmp_path, files):
    """A git repository, unborn and unstaged unless the caller stages: dead_refs (F-002
    R7) reads the index fail-closed, so a fixture that runs the checks must be a repo."""
    write(tmp_path, "CLAUDE.md", GREEN_CLAUDE)
    if not (tmp_path / ".git").exists():
        subprocess.run(["git", "init", "-q", "-b", "main"], cwd=tmp_path, check=True)
    (tmp_path / "product" / "features").mkdir(parents=True, exist_ok=True)
    for rel, text in files.items():
        write(tmp_path, rel, text)
    return tmp_path


def lens_docs(root):
    """A minimal docs/lenses/<slug>.md for every project-default lens (F-023 R7): a
    code-owning in-progress/shipped feature resolves its effective set fail-closed,
    so a fixture that asserts anything else about `checks:` carries these. Kept out
    of mini_repo on purpose — the doc-less repo is R7's own red fixture. Returns
    root so it composes with the repo builders: repo(lens_docs(tmp_path), files)."""
    for slug in checks.DEFAULT_LENSES:
        write(root, f"docs/lenses/{slug}.md", "\n".join([
            "---", f"lens: {slug}", "intent: i", "generated: 2026-10-03", "model: m",
            'sources: ["s"]', "---", f"# {slug} — lens", "", "## Plan-time",
            "- q1?", "- q2?", "- q3?", "Self-report: n", ""]))
    return root


def test_schema_validation_all_files(tmp_path):
    # real repo, library-level: every feature file parses and validates clean
    feats, errs = spec.load_features(REPO)
    assert feats and not errs
    assert checks.check_schema(feats, errs) == []
    assert checks.check_nonempty(REPO, feats, errs) == []

    # schema violation -> finding naming path + field
    bad = mini_repo(tmp_path / "bad", {
        "product/features/F-100-x.md": feature("F-100", "bogus-status")})
    feats, errs = spec.load_features(bad)
    fnds = checks.check_schema(feats, errs)
    assert any("F-100-x.md" in f.path and "status" in f.message for f in fnds)

    # a ParseError (broken frontmatter) is a finding too
    corrupt = mini_repo(tmp_path / "corrupt", {
        "product/features/F-101-y.md": "---\nid: [unclosed\n---\nbody\n"})
    feats, errs = spec.load_features(corrupt)
    fnds = checks.check_schema(feats, errs)
    assert errs and any(f.check == "schema" and "F-101-y.md" in f.path for f in fnds)

    # zero feature files must never pass vacuously
    empty = mini_repo(tmp_path / "empty", {})
    feats, errs = spec.load_features(empty)
    fnds = checks.check_nonempty(empty, feats, errs)
    assert len(fnds) == 1 and "no features found" in fnds[0].message

    # wiring: the composed run_checks pipeline surfaces both finding families
    fnds, _ = checks.run_checks(bad, mode="fast")
    assert any(f.check == "schema" and "status" in f.message for f in fnds)
    fnds, _ = checks.run_checks(empty, mode="fast")
    assert any("no features found" in f.message for f in fnds)


def test_status_scoped_refs(tmp_path):
    # backlog: dead owns refs and a failing test command stay fully green
    r1 = mini_repo(tmp_path / "backlog", {
        "product/features/F-100-b.md": feature(
            "F-100", "backlog", code="[nope/missing.py]", tests="[tests/none.py]",
            reqs=[("R1", "later", "false")])})
    feats, _ = spec.load_features(r1)
    assert checks.check_refs(r1, feats) == []
    assert checks.check_tests(r1, feats) == []

    # retired with dead refs: also green
    r2 = mini_repo(tmp_path / "retired", {
        "product/features/F-101-r.md": feature(
            "F-101", "retired", code="[gone/old.py]", reqs=[("R1", "was", "false")])})
    feats, _ = spec.load_features(r2)
    assert checks.check_refs(r2, feats) == []
    assert checks.check_tests(r2, feats) == []

    # shipped: tests execute; pass green / fail -> finding with req id + command;
    # manual: true skipped
    r3 = mini_repo(tmp_path / "shipped", {
        "src/x.py": "x = 1\n", "tests/test_x.py": "def test_x(): pass\n",
        "docs/x.md": "x\n",
        "product/features/F-102-s.md": feature(
            "F-102", "shipped", code="[src/x.py]", tests="[tests/test_x.py]",
            docs="[docs/x.md]",
            reqs=[("R1", "ok", "true"), ("R2", "bad", "false"),
                  ("R3", "human", "MANUAL")])})
    feats, _ = spec.load_features(r3)
    assert checks.check_refs(r3, feats) == []
    fnds = checks.check_tests(r3, feats)
    assert len(fnds) == 1 and "R2" in fnds[0].message and "false" in fnds[0].message

    # in-progress: refs enforced (dead glob + empty owns), tests run in --all scope
    r4 = mini_repo(tmp_path / "inprog", {
        "src/y.py": "y = 1\n",
        "product/features/F-103-i.md": feature(
            "F-103", "in-progress", code="[src/y.py]", tests="[tests/missing.py]",
            reqs=[("R1", "wip", "false")]),
        "product/features/F-104-e.md": feature("F-104", "in-progress")})
    feats, _ = spec.load_features(r4)
    ref_fnds = checks.check_refs(r4, feats)
    assert any("F-103" in f.message and "tests/missing.py" in f.message for f in ref_fnds)
    assert any("F-104" in f.message and "all empty" in f.message for f in ref_fnds)
    fast, _ = checks.run_checks(r4, mode="fast")
    assert not any(f.check == "tests" for f in fast)  # --fast never executes tests
    assert any(f.check == "refs" for f in fast)       # wiring: refs reach the pipeline
    allf, _ = checks.run_checks(r4, mode="all")
    assert any(f.check == "tests" and "F-103" in f.message for f in allf)

    # lenses (F-023): an in-progress feature naming a lens with no
    # docs/lenses/<slug>.md is a `lenses` finding in the --fast pipeline
    r8 = mini_repo(tmp_path / "lenses", {
        "src/v.py": "v = 1\n",
        "product/features/F-108-l.md": feature(
            "F-108", "in-progress", code="[src/v.py]").replace(
            "status: in-progress\n", "status: in-progress\nlenses: [ghost]\n")})
    fast, _ = checks.run_checks(r8, mode="fast")
    assert any(f.check == "lenses" and "ghost" in f.message for f in fast)

    # trailing "/" = subtree match; a bare directory does not satisfy a file glob
    r6 = mini_repo(tmp_path / "subtree", {
        "pkg/a/b.py": "b = 1\n",
        "product/features/F-106-d.md": feature(
            "F-106", "in-progress", code="[pkg/]", tests="[emptydir]",
            reqs=[("R1", "x", "true")])})
    (r6 / "emptydir").mkdir()
    feats, _ = spec.load_features(r6)
    fnds = checks.check_refs(r6, feats)
    assert not any("pkg/" in f.message for f in fnds)
    assert any("emptydir" in f.message for f in fnds)

    # timeout = failure, finding mentions the timeout
    r5 = mini_repo(tmp_path / "slow", {
        "src/z.py": "z = 1\n",
        "product/features/F-105-t.md": feature(
            "F-105", "shipped", code="[src/z.py]", reqs=[("R1", "slow", "sleep 3")])})
    feats, _ = spec.load_features(r5)
    fnds = checks.check_tests(r5, feats, timeout=1)
    assert len(fnds) == 1 and "timeout" in fnds[0].message and "F-105" in fnds[0].message

    # test: is an argv, never a shell script — operators are a finding and
    # nothing runs; a quoted literal containing ';' is just an argument
    r7 = mini_repo(tmp_path / "argv", {
        "src/w.py": "w = 1\n",
        "product/features/F-107-a.md": feature(
            "F-107", "shipped", code="[src/w.py]",
            reqs=[("R1", "chain", "true; touch pwned"),
                  ("R2", "pipe", "true | true"),
                  ("R3", "subst", "echo $(id)"),
                  ("R4", "literal", "true 'a; b'"),
                  ("R5", "missing", "no-such-command-af-test")])})
    feats, _ = spec.load_features(r7)
    fnds = checks.check_tests(r7, feats)
    hit = {rid for f in fnds for rid in ("R1", "R2", "R3", "R4", "R5") if f" {rid}:" in f.message}
    assert hit == {"R1", "R2", "R3", "R5"}, [f.message for f in fnds]
    assert sum("shell operators" in f.message for f in fnds) == 3
    assert any("cannot run" in f.message and "R5" in f.message for f in fnds)
    assert not (r7 / "pwned").exists()


def test_duplicate_id_and_fail_closed(tmp_path, monkeypatch, capsys):
    # duplicate id anywhere under product/features/ is a blocking finding
    root = mini_repo(tmp_path, {
        "product/features/F-100-a.md": feature("F-100", "backlog"),
        "product/features/sub/F-100-b.md": feature("F-100", "backlog")})
    feats, _ = spec.load_features(root)
    fnds = checks.check_duplicate_id(feats)
    assert len(fnds) == 1 and "F-100" in fnds[0].message
    allf, _ = checks.run_checks(root, mode="fast")
    assert any(f.check == "duplicate_id" for f in allf)

    # fail-closed: an internal exception exits 1 — never 0, never a crash
    def boom(*args, **kwargs):
        raise RuntimeError("boom")
    monkeypatch.setattr(checks, "run_checks", boom)
    rc = cli.main(["check"])
    assert rc == 1
    assert "boom" in capsys.readouterr().err


def test_budget_checks(tmp_path):
    # 61-line CLAUDE.md blocks; wiring: the finding reaches run_checks
    r1 = mini_repo(tmp_path / "lines", {})
    write(r1, "CLAUDE.md", "x\n" * 61)
    assert any("lines" in f.message for f in checks.check_budgets(r1))
    fnds, _ = checks.run_checks(r1, mode="fast")
    assert any(f.check == "budgets" for f in fnds)

    # byte cap is exact: 6144 bytes at cap is clean, 6145 blocks
    r2 = mini_repo(tmp_path / "bytes", {})
    write(r2, "CLAUDE.md", "x" * 6143 + "\n")
    assert not any("bytes" in f.message for f in checks.check_budgets(r2))
    write(r2, "CLAUDE.md", "x" * 6144 + "\n")
    assert any("bytes" in f.message for f in checks.check_budgets(r2))

    # missing CLAUDE.md blocks
    r3 = tmp_path / "noclaude"
    (r3 / "product" / "features").mkdir(parents=True)
    assert any("missing" in f.message for f in checks.check_budgets(r3))

    # LOC counter: blank + comment lines excluded; shebang extensionless file
    # included; extensionless file without shebang excluded
    r4 = mini_repo(tmp_path / "loc", {})
    write(r4, "bin/tool", "#!/usr/bin/env python3\n\n# comment\nx = 1\ny = 2\n")
    write(r4, "bin/README", "not code\nstill not\n")
    write(r4, "af_lib/mod.py", '"""doc"""\n\n# c\na = 1\n')
    write(r4, "bin/helper.bash", "#!/bin/bash\necho hi\n")  # shebang counts, any ext
    write(r4, "hooks/guard.sh", "#!/bin/bash\nexit 2\n")  # hooks/ in scope (F-006)
    files = [p.name for p in checks.loc_files(r4)]
    assert "tool" in files and "mod.py" in files and "helper.bash" in files
    assert "guard.sh" in files
    assert "README" not in files
    assert checks.count_loc(write(r4, "scratch.txt", "").read_text()) == 0
    assert checks.total_loc(r4) == 6  # tool: 2, mod.py: 2 (docstring), helper: 1, guard: 1

    # LOC cap is exact: MAX_LOC at cap is clean, one over blocks (r4 already holds 6)
    write(r4, "af_lib/big.py", "x = 1\n" * (checks.MAX_LOC - 6))
    assert not any("custom LOC" in f.message for f in checks.check_budgets(r4))
    write(r4, "af_lib/big.py", "x = 1\n" * (checks.MAX_LOC - 5))
    assert any("custom LOC" in f.message for f in checks.check_budgets(r4))

    # hooks budget: 3 command entries in hooks/hooks.json blocks; bad JSON blocks
    r5 = mini_repo(tmp_path / "hooks", {})
    write(r5, "hooks/hooks.json",
          '{"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "a"},'
          ' {"type": "command", "command": "b"}]}],'
          ' "PostToolUse": [{"hooks": [{"type": "command", "command": "c"}]}]}}')
    assert any("hook command entries" in f.message for f in checks.check_budgets(r5))
    write(r5, "hooks/hooks.json", "{not json")
    assert any("unparseable" in f.message for f in checks.check_budgets(r5))

    # skills and commands caps block past 8 / 12
    r8 = mini_repo(tmp_path / "counts", {})
    for n in range(9):
        write(r8, f"skills/s{n}/SKILL.md", "s\n")
    assert any("skills" in f.message for f in checks.check_budgets(r8))
    r9 = mini_repo(tmp_path / "cmds", {})
    for n in range(13):
        write(r9, f"commands/c{n}.md", "c\n")
    assert any("commands" in f.message for f in checks.check_budgets(r9))

    # features budget: 26 F-*.md files blocks, 25 passes
    r6 = mini_repo(tmp_path / "many", {
        f"product/features/F-{n:03d}-f.md": feature(f"F-{n:03d}", "backlog")
        for n in range(100, 126)})
    assert any("features" in f.message for f in checks.check_budgets(r6))
    r6b = mini_repo(tmp_path / "atcap", {
        f"product/features/F-{n:03d}-f.md": feature(f"F-{n:03d}", "backlog")
        for n in range(100, 125)})
    assert not any("features" in f.message for f in checks.check_budgets(r6b))
    # green mini-repo passes budgets clean
    r7 = mini_repo(tmp_path / "green", {
        "product/features/F-100-g.md": feature("F-100", "backlog")})
    assert checks.check_budgets(r7) == []


def test_phase_aware_pipeline(tmp_path):
    # F-020: the repo phase (product/af.json, read by af_lib.init) reshapes the
    # pipeline, not the checks. Discovery: zero feature files is the healthy
    # state and budgets do not run at all — check_budgets itself is unchanged
    disc = tmp_path / "disc"
    write(disc, "CLAUDE.md", "x\n" * 61)
    write(disc, "product/af.json", '{"phase": "discovery"}\n')
    assert checks.run_checks(disc, mode="all") == ([], 0)
    assert any("lines" in f.message for f in checks.check_budgets(disc))
    assert checks.check_discovery([], []) == []
    # any feature file — parsed or not — is a `phase` finding naming its path
    # and the graduation command; the vacuous-gate finding never appears
    write(disc, "product/features/F-100-x.md", feature("F-100", "backlog"))
    write(disc, "product/features/F-101-y.md", "---\nid: [unclosed\n---\nbody\n")
    fnds, n = checks.run_checks(disc, mode="fast")
    assert n == 1
    phase = [(f.check, Path(f.path).name) for f in fnds if f.check == "phase"]
    assert phase == [("phase", "F-100-x.md"), ("phase", "F-101-y.md")]
    assert fnds[:2] == [f for f in fnds if f.check == "phase"]
    assert all("graduate first" in f.message and init.GRADUATE_CMD in f.message
               for f in fnds[:2])
    assert not any("no features found" in f.message for f in fnds)

    # formal (no file, or a mode-only key): the vacuous-gate finding stands
    formal = mini_repo(tmp_path / "formal", {})
    write(formal, "product/af.json", '{"mode": "visionary"}\n')
    fnds, _ = checks.run_checks(formal, mode="fast")
    assert any("no features found" in f.message for f in fnds)
    assert not any(f.check == "phase" for f in fnds)
    # INVALID af.json ("formal" is never a value): the phase finding leads,
    # then the formal checks run unchanged — routed strict, never silently
    write(formal, "product/af.json", '{"phase": "formal"}\n')
    fnds, _ = checks.run_checks(formal, mode="fast")
    assert (fnds[0].check, fnds[0].path) == ("phase", "product/af.json")
    assert "unparseable or unknown phase" in fnds[0].message
    assert any("no features found" in f.message for f in fnds[1:])


DEAD_CMDS = {"plan", "spec"}
DEAD_VERBS = {"check": {}, "status": {}, "spec": {"new": {}, "lenses": {}}}
NOPE = "line 1: /af:nope names no commands/nope.md"


def stage(root, *paths):
    subprocess.run(["git", "add", "--", *paths], cwd=root, check=True, capture_output=True)


def test_dead_refs(tmp_path):
    # pure grammar over one file's bytes: each row is (text, expected messages)
    for text, want in [
            ("/af:nope", [NOPE]), ("/af:plan", []),
            ("ok\n/af:nope", ["line 2: /af:nope names no commands/nope.md"]),
            ("<!-- /af:framework -->", []),
            ('re.compile(r"^<!-- af:framework -->\\n.*?^<!-- /af:framework -->\\n")', []),
            ("<!--  /af:framework -->",  # the literal is exempt, never a pattern near it
             ["line 1: /af:framework names no commands/framework.md"]),
            ("`af retro`", ["line 1: `af retro` is not a registered subcommand"]),
            ("`af spec nope`", ["line 1: `af spec nope` is not a registered `af spec` subcommand"]),
            ("`af spec` backend", []), ("bin/af status manually", []), ("`af spec, then`", []),
            ('"af check"', []), ("./bin/af spec new", []), ("`af spec lenses F-001`", []),
            ("naf check", []), ("- af check", []), ("naf nope", []), ("- af nope", [])]:
        got = [f.message for f in checks.scan_file("d.md", text.encode(), DEAD_CMDS, DEAD_VERBS)]
        assert got == want, text
    assert all(f.check == "dead_refs" and f.path == "d.md"
               for f in checks.scan_file("d.md", b"/af:nope `af retro`", DEAD_CMDS, DEAD_VERBS))
    # not UTF-8 is exactly one finding, nothing else from the file
    got = checks.scan_file("b.bin", b"/af:nope\n\xff\xfe", DEAD_CMDS, DEAD_VERBS)
    assert [f.message for f in got] == ["not UTF-8 (invalid start byte at byte 9)"]
    # nothing registered is loud, never a silent skip
    assert [f.message for f in checks.scan_file("d.md", b"`af check`", DEAD_CMDS, {})] == [
        "line 1: `af check` is not a registered subcommand"]
    # hostile input is bounded by count: one finding per token
    assert len(checks.scan_file("d.md", b"/af:nope " * 10000, DEAD_CMDS, DEAD_VERBS)) == 10000

    # the index, never a walk: product/ and tests/ exempt, unstaged unread, a tracked path
    # deleted from the working tree skipped, a symlink never followed, a control-character
    # name a finding (repr'd) whose file is never read
    evil = "docs/evil\x1b[2J.md"
    root = mini_repo(tmp_path / "r", {
        "product/plans/p.md": "/af:nope\n", "tests/t.py": "# /af:nope\n",
        "docs/real.md": "/af:nope\n`af retro`\n/af:plan\n", "docs/gone.md": "/af:nope\n",
        "docs/unstaged.md": "/af:nope\n", "commands/plan.md": "x\n", evil: "/af:nope\n"})
    write(tmp_path, "outside.md", "/af:nope\n")
    (root / "docs" / "link.md").symlink_to(tmp_path / "outside.md")
    stage(root, "product", "tests", "commands", "docs/real.md", "docs/gone.md",
          "docs/link.md", evil)
    (root / "docs" / "gone.md").unlink()
    want = [(repr(evil), "path contains control characters"), ("docs/real.md", NOPE),
            ("docs/real.md", "line 2: `af retro` is not a registered subcommand")]

    def found(fnds):
        return sorted((f.path, f.message) for f in fnds if f.check == "dead_refs")
    assert found(checks.check_dead_refs(root, DEAD_VERBS)) == want
    # adopter mode stands down; a garbage baseline never does (fail-closed)
    write(root, "product/baseline.json", '{"commit": "abc"}')
    assert checks.check_dead_refs(root, DEAD_VERBS) == []
    write(root, "product/baseline.json", '{"commit": 1}')
    assert found(checks.check_dead_refs(root, DEAD_VERBS)) == want
    # wiring: the --fast pipeline surfaces it and --changed scoping never hides it
    assert found(checks.run_checks(root, mode="fast", verbs=DEAD_VERBS)[0]) == want
    assert found(checks.run_checks(root, changed={"elsewhere.md"}, verbs=DEAD_VERBS)[0]) == want
    # discovery phase: the framework's own reference wall stands down with budgets
    disc = mini_repo(tmp_path / "disc", {"product/af.json": '{"phase": "discovery"}\n',
                                         "docs/x.md": "/af:nope\n"})
    stage(disc, "docs/x.md")
    assert found(checks.check_dead_refs(disc, DEAD_VERBS)) == [("docs/x.md", NOPE)]
    assert found(checks.run_checks(disc, mode="fast", verbs=DEAD_VERBS)[0]) == []
    # empty index: a fresh repository with nothing staged has nothing to scan
    fresh = mini_repo(tmp_path / "fresh", {"docs/x.md": "/af:nope\n"})
    assert checks.check_dead_refs(fresh, DEAD_VERBS) == []
    # no repository at all: fail-closed exit 1 naming the git call, never an empty scan
    plain = tmp_path / "plain"
    write(plain, "CLAUDE.md", GREEN_CLAUDE)
    p = subprocess.run([sys.executable, str(REPO / "bin" / "af"), "check"], cwd=plain,
                       capture_output=True, text=True, timeout=60,
                       env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(tmp_path)))
    assert p.returncode == 1 and "af: internal error: git ls-files: " in p.stderr, p.stderr
    # the registry is the built parser's tree, never a hand list
    assert cli.subcommands() == {
        "check": {}, "init": {}, "status": {}, "statusline": {},
        "spec": {"next-id": {}, "new": {}, "evolve": {}, "lenses": {}},
        "backlog": {"sweep": {}, "idea": {}, "next": {}, "queue": {}}}


BUDGET_PAIRS = (
    ("CLAUDE.md lines", r"CLAUDE\.md ≤(\d+) lines", checks.MAX_CLAUDE_LINES),
    ("CLAUDE.md KB", r"≤(\d+)KB", checks.MAX_CLAUDE_BYTES // 1024),
    ("hooks", r"hooks = (\d+)", checks.MAX_HOOKS),
    ("skills", r"skills ≤(\d+)", checks.MAX_SKILLS),
    ("commands", r"commands ≤(\d+)", checks.MAX_COMMANDS),
    ("custom LOC", r"custom LOC ≤(\d+)", checks.MAX_LOC),
    ("features", r"features ≤(\d+)", checks.MAX_FEATURES))


def budgets_drift(heading, body):
    """CLAUDE.md's Budgets heading and its two body lines against the MAX_* constants:
    each pair matched exactly once at its value, no other number on the body, and the
    heading stating R8's raise rule. One message per drift, led by what drifted."""
    out = [f"{label}: {re.findall(rx, body)} != [{want}]" for label, rx, want in BUDGET_PAIRS
           if re.findall(rx, body) != [str(want)]]
    numbers = Counter(re.findall(r"\d+", body))
    expected = Counter(str(want) for _, _, want in BUDGET_PAIRS)
    if numbers != expected:
        out.append(f"numbers: {sorted((numbers - expected).elements())} not a budget, "
                   f"{sorted((expected - numbers).elements())} missing")
    out += [f"heading: no {word}" for word in ("MAX_*", "ci.yml", "LOG") if word not in heading]
    return out


def test_claude_budgets_line_pinned():
    # R9: CLAUDE.md restates every budget by hand; each number is pinned to the
    # constant it restates, and the heading to R8's raise rule
    lines = (REPO / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
    at = [i for i, line in enumerate(lines) if line.startswith("## Budgets")]
    assert len(at) == 1, "CLAUDE.md carries exactly one ## Budgets heading"
    heading, body = lines[at[0]], "\n".join(lines[at[0] + 1:at[0] + 3])
    assert checks.MAX_CLAUDE_BYTES % 1024 == 0, "the KB spelling is true only at a multiple"
    assert budgets_drift(heading, body) == []
    # a drifted number names its pair (and leaves the multiset short of the constant)
    drift = budgets_drift(heading, body.replace(f"≤{checks.MAX_LOC}", "≤3610"))
    assert [d.split(":")[0] for d in drift] == ["custom LOC", "numbers"], drift
    # two numbers swapped keep the multiset but fail both pairs, by value
    swapped = budgets_drift(heading, body.replace(
        f"skills ≤{checks.MAX_SKILLS}", "skills ≤@").replace(
        f"commands ≤{checks.MAX_COMMANDS}", f"commands ≤{checks.MAX_SKILLS}").replace(
        "skills ≤@", f"skills ≤{checks.MAX_COMMANDS}"))
    assert [d.split(":")[0] for d in swapped] == ["skills", "commands"], swapped
    # a stray historical number fails the multiset alone
    stray = budgets_drift(heading, body.replace(
        f"features ≤{checks.MAX_FEATURES}", f"features ≤{checks.MAX_FEATURES} (20 at v1.0)"))
    assert stray == ["numbers: ['0', '1', '20'] not a budget, [] missing"], stray
    # the heading tripwire: R8's rule names both triggers and the LOG
    assert budgets_drift(heading.replace("ci.yml", "workflow"), body) == ["heading: no ci.yml"]
