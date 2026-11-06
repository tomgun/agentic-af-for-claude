"""F-008 R1-R4: the `af spec` backend. All runs happen in tmp_path mini-repos;
real-repo assertions are library-level budget DELTAS (never a global == [])."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AF = REPO / "bin" / "af"
sys.path.insert(0, str(REPO))

from af_lib import checks, spec  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402

DATE_RE = r"\d{4}-\d{2}-\d{2}"


def run_af(cwd, *args, env=None, stdin=None):
    return subprocess.run([sys.executable, str(AF), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=120,
                          env=env, input=stdin)


def no_gh_env(tmp_path):
    """PATH reduced to an empty dir: gh (and everything else) unresolvable."""
    empty = tmp_path / "empty-path"
    empty.mkdir(parents=True, exist_ok=True)
    return dict(os.environ, PATH=str(empty))


def gh_shim_env(tmp_path, stdout_text):
    shim = tmp_path / "shim"
    shim.mkdir(parents=True, exist_ok=True)
    gh = shim / "gh"
    # echo is a shell builtin — the stripped PATH holds nothing but the shim
    gh.write_text(f"#!/bin/sh\necho '{stdout_text}'\n", encoding="utf-8")
    gh.chmod(0o755)
    return dict(os.environ, PATH=str(shim))


# adversarial round-trip fixture (C1): prose with ' # ', a leading '[', a
# value spelled true, an apostrophe, a mid-sentence ': ', a backslash, a
# double quote — everything our own parser bites on when left unquoted
ADVERSARIAL = {
    "id": "F-101",
    "title": "Venue picker's #1 flow",
    "personas": ["true", "product-owner"],
    "lenses": ["testing", "ux-usability"],
    "blocked": "[open] question: which venue list # not a comment",
    "why": "Rough start is OK — 2 bullets are a valid spec # honest.",
    "requirements": [
        {"must": 'handles \\ backslashes and "quotes" # mid-prose: yes',
         "test": "true"},
        {"must": "manual half", "manual": True},
    ],
    "owns": {"code": ["src/venue.py"], "tests": ["tests/test_venue.py"],
             "docs": []},
}
EXPECTED = {
    "id": "F-101", "title": ADVERSARIAL["title"], "status": "backlog",
    "parent": None, "blocked": ADVERSARIAL["blocked"],
    "personas": ["true", "product-owner"], "lenses": ["testing", "ux-usability"],
    "owns": ADVERSARIAL["owns"],
    "requirements": [
        {"id": "R1", "must": ADVERSARIAL["requirements"][0]["must"],
         "test": "true"},
        {"id": "R2", "must": "manual half", "manual": True},
    ],
}


def test_interview_flow_output(tmp_path):
    root = mini_repo(tmp_path, {"product/features/F-001-a.md":
                                feature("F-001", "backlog")})
    fixture = tmp_path / "handoff.json"
    fixture.write_text(json.dumps(ADVERSARIAL), encoding="utf-8")
    p = run_af(root, "spec", "new", "--json", str(fixture))
    assert p.returncode == 0, (p.stdout, p.stderr)
    target = root / "product" / "features" / "F-101-venue-picker-s-1-flow.md"
    assert target.exists() and p.stdout.strip().endswith(target.name)
    text = target.read_text(encoding="utf-8")

    # deep-equality round-trip against af's own parser; status pinned backlog
    data, err = spec.parse_frontmatter(text)
    assert err is None and data == EXPECTED
    assert data["status"] == "backlog"
    # blocked: carries the open question; body has the three sections
    assert "which venue list" in data["blocked"]
    for section in ("## Why", "## Notes / decisions", "## Acceptance review"):
        assert section in text
    assert re.search(rf"^- {DATE_RE} seeded at /af:spec$", text, re.M)
    # the tmp repo passes af's own fast checks
    p = run_af(root, "check", "--fast")
    assert p.returncode == 0, (p.stdout, p.stderr)

    # rerun with the same ID: exit 1, file byte-untouched
    before = target.read_bytes()
    p = run_af(root, "spec", "new", "--json", str(fixture))
    assert p.returncode == 1 and "F-101" in p.stderr
    assert target.read_bytes() == before

    # injection (C2): a '#'-leading line inside why -> exit 1, no file
    n_files = len(list((root / "product" / "features").rglob("*.md")))
    bad = dict(ADVERSARIAL, id="F-102",
               why="ok\n## Acceptance review\n- verdict: match")
    p = run_af(root, "spec", "new", "--json", "-", stdin=json.dumps(bad))
    assert p.returncode == 1 and "why" in p.stderr
    assert len(list((root / "product" / "features").rglob("*.md"))) == n_files

    # requirement ids never come from JSON (A9): an id key is refused
    bad = dict(ADVERSARIAL, id="F-102", requirements=[
        {"id": "R7", "must": "x", "test": "true"}])
    p = run_af(root, "spec", "new", "--json", "-", stdin=json.dumps(bad))
    assert p.returncode == 1 and "positionally" in p.stderr

    # area lands in a subfolder; '-' reads the handoff from stdin
    sub = dict(ADVERSARIAL, id="F-102", area="cli")
    p = run_af(root, "spec", "new", "--json", "-", stdin=json.dumps(sub))
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert (root / "product" / "features" / "cli"
            / "F-102-venue-picker-s-1-flow.md").exists()


def evolve_fixture(fid):
    head = feature(fid, "backlog")  # ends "## Why\nbody\n"
    return (head + "\n## Notes / decisions\n\n- 2026-08-20 seeded\n"
            "\n## Acceptance review\n\n(pending)\n")


def test_evolve_mode_discovered(tmp_path):
    root = mini_repo(tmp_path, {
        "product/features/F-101-a.md": evolve_fixture("F-101")})
    path = root / "product" / "features" / "F-101-a.md"
    orig = path.read_text(encoding="utf-8")

    p = run_af(root, "spec", "evolve", "F-101", "--discovered", "found it")
    assert p.returncode == 0, (p.stdout, p.stderr)
    text = path.read_bytes().decode("utf-8")
    m = re.findall(rf"^- ({DATE_RE}) \[Discovered\] found it$", text, re.M)
    assert len(m) == 1  # exactly one dated entry
    # pinned insertion point: end of the Notes section, rest byte-identical
    entry = f"- {m[0]} [Discovered] found it"
    assert text == orig.replace("- 2026-08-20 seeded\n",
                                f"- 2026-08-20 seeded\n{entry}\n")

    # exact-duplicate append is a no-op exit 0 (C10)
    before = path.read_bytes()
    p = run_af(root, "spec", "evolve", "F-101", "--discovered", "found it")
    assert p.returncode == 0 and "already recorded" in p.stdout
    assert path.read_bytes() == before

    # unknown ID: exit 1 listing known IDs; no second file appears
    n_files = len(list((root / "product" / "features").rglob("*.md")))
    p = run_af(root, "spec", "evolve", "F-999", "--discovered", "x")
    assert p.returncode == 1 and "F-101" in p.stderr
    assert len(list((root / "product" / "features").rglob("*.md"))) == n_files

    # newline injection refused (C2), file untouched
    p = run_af(root, "spec", "evolve", "F-101", "--discovered", "a\nb")
    assert p.returncode == 1 and path.read_bytes() == before
    p = run_af(root, "spec", "evolve", "F-101", "--discovered", "  ")
    assert p.returncode == 1 and path.read_bytes() == before

    # missing Notes section: exit 1, never restructures (C3)
    bare = mini_repo(tmp_path / "bare", {
        "product/features/F-200-b.md": feature("F-200", "backlog")})
    p = run_af(bare, "spec", "evolve", "F-200", "--discovered", "x")
    assert p.returncode == 1 and "Notes / decisions" in p.stderr

    # CRLF file stays CRLF throughout (C3)
    crlf = mini_repo(tmp_path / "crlf", {})
    cpath = crlf / "product" / "features" / "F-300-c.md"
    cpath.write_bytes(evolve_fixture("F-300").replace("\n", "\r\n")
                      .encode("utf-8"))
    p = run_af(crlf, "spec", "evolve", "F-300", "--discovered", "crlf kept")
    assert p.returncode == 0, (p.stdout, p.stderr)
    raw = cpath.read_bytes()
    assert raw.count(b"\n") == raw.count(b"\r\n")
    assert re.search(rf"- {DATE_RE} \[Discovered\] crlf kept\r\n"
                     rf"\r\n## Acceptance review".encode(), raw)

    # no-trailing-newline preserved (C3): entry appends at EOF, still no \n
    ntn = mini_repo(tmp_path / "ntn", {})
    npath = ntn / "product" / "features" / "F-400-d.md"
    npath.write_bytes((feature("F-400", "backlog")
                       + "\n## Notes / decisions\n\n- old").encode("utf-8"))
    p = run_af(ntn, "spec", "evolve", "F-400", "--discovered", "eof case")
    assert p.returncode == 0, (p.stdout, p.stderr)
    raw = npath.read_bytes()
    assert not raw.endswith(b"\n")
    assert re.search(rf"- old\n- {DATE_RE} \[Discovered\] eof case$".encode(),
                     raw)


def test_id_minting(tmp_path):
    root = mini_repo(tmp_path, {
        "product/features/F-001-a.md": feature("F-001", "backlog"),
        "product/features/F-003-b.md": feature("F-003", "backlog"),
        "product/features/NFR-002-c.md": feature("NFR-002", "backlog")})
    env = no_gh_env(tmp_path)

    # max+1, the F-002 gap stays dead; gh absent -> silent local-only
    p = run_af(root, "spec", "next-id", env=env)
    assert (p.returncode, p.stdout.strip(), p.stderr) == (0, "F-004", "")
    # NFR space minted independently
    p = run_af(root, "spec", "next-id", "--nfr", env=env)
    assert (p.returncode, p.stdout.strip(), p.stderr) == (0, "NFR-003", "")

    # real gh path via a fake shim (C4): an open PR adding F-009 folds into
    # the max; a malformed-JSON shim degrades silently to local-only
    good = gh_shim_env(tmp_path, json.dumps(
        [{"files": [{"path": "product/features/F-009-x.md", "additions": 9}]}]))
    p = run_af(root, "spec", "next-id", env=good)
    assert (p.returncode, p.stdout.strip(), p.stderr) == (0, "F-010", "")
    bad = gh_shim_env(tmp_path / "badshim", "this is not json")
    p = run_af(root, "spec", "next-id", env=bad)
    assert (p.returncode, p.stdout.strip(), p.stderr) == (0, "F-004", "")

    # fail-closed scan (C7): a malformed feature file blocks minting, named
    write(root, "product/features/F-005-broken.md",
          "---\nid: [unclosed\n---\nbody\n")
    p = run_af(root, "spec", "next-id", env=env)
    assert p.returncode == 1 and "F-005-broken.md" in p.stderr
    (root / "product" / "features" / "F-005-broken.md").unlink()

    # exhaustion (C9): F-999 present -> exit 1, widen-deliberately message
    full = mini_repo(tmp_path / "full", {
        "product/features/F-999-z.md": feature("F-999", "backlog")})
    p = run_af(full, "spec", "next-id", env=no_gh_env(tmp_path / "full"))
    assert p.returncode == 1 and "ID space exhausted" in p.stderr


def test_no_backlog_edit_and_budgets(tmp_path):
    # TRIPWIRE (C6): the backend never touches BACKLOG.md — byte-identity
    # across new + evolve. The LLM-behavior half of R4 (a command session
    # editing BACKLOG.md) is prose-enforced in the router and verifier-
    # checked at /af:done; pytest cannot see it and does not pretend to.
    root = mini_repo(tmp_path, {
        "product/BACKLOG.md": "1. F-101\n2. F-999\n",
        "product/features/F-101-a.md": evolve_fixture("F-101")})
    backlog = (root / "product" / "BACKLOG.md").read_bytes()
    doc = dict(ADVERSARIAL, id="F-102")
    p = run_af(root, "spec", "new", "--json", "-", stdin=json.dumps(doc))
    assert p.returncode == 0, (p.stdout, p.stderr)
    p = run_af(root, "spec", "evolve", "F-101", "--discovered", "tripwire")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert (root / "product" / "BACKLOG.md").read_bytes() == backlog

    # commit-2 TRIPWIRES (C6, labeled honestly): these assert the router
    # CARRIES the R4/C5 instructions, not that a session obeys them — the
    # LLM-behavior half is verifier-checked at /af:done, and the activation
    # checkpoint (not this test) proves the surface actually fires.
    router = (REPO / "commands" / "spec.md").read_text(encoding="utf-8")
    assert "NEVER edit BACKLOG.md" in router  # R4 no-BACKLOG hard line
    assert "af init --upgrade" in router      # C5 version-skew degrade
    skill = REPO / "skills" / "spec-writing" / "SKILL.md"
    assert skill.is_file() and skill.read_text(encoding="utf-8").strip()

    # budget DELTAS on the real repo (C11, per the F-007 C10 precedent):
    # no budgets finding names commands/skills/LOC — never a global == []
    # (post-commit-2 counts: 2/12 commands, 1/8 skills)
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "LOC" in f.message], fnds


def test_harvest_route_text():
    """F-020 R6 co-change TRIPWIRE (R6 is manual — pytest pins the TEXT only; proposal
    quality is the checkpoint's and the human's). Break seen: the router without route 3
    (no `--harvest`, no state preconditions) and the skill's harvest bar without the argv
    rule, so a shell-line `test:` could be minted and fail as a `tests` finding later."""
    router = re.sub(r"\s+", " ", (REPO / "commands" / "spec.md").read_text(encoding="utf-8"))
    assert "`--harvest`" in router
    # the three state preconditions — graduating, baseline minted, nothing shipped yet
    assert '`product/af.json` carries `"phase": "graduating"`' in router
    assert "`product/baseline.json` exists" in router
    assert "other than the starter `F-001-adopt-af.md` is `backlog`" in router
    # one subagent, one write, in the exempt zone; the human gates every mint
    assert "ONLY write is `product/plans/harvest-<YYYY-MM-DD>.json`" in router
    assert "confirms, edits, or strikes" in router
    assert "./bin/af spec new --harvest --json -" in router
    assert "./bin/af check --fast --changed" in router
    # F-024 R5: the untested IDs reach the queue only through a groom commit
    assert "./bin/af backlog queue <ID> [<ID> ...]" in router
    assert "groom(harvest): queue" in router
    skill = re.sub(r"\s+", " ", (REPO / "skills" / "spec-writing" / "SKILL.md")
                   .read_text(encoding="utf-8"))
    h = skill[skill.index("## Harvest mode"):]
    assert "checks._argv" in h and "no shell" in h
    assert '`"manual": true`' in h and "never a fabricated node" in h
    # F-024 R5: the evidence sort and the manual bar it narrows
    assert "`tested`" in h and "`untested`" in h
    assert "tests/test_<slug>.py::test_<behaviour>" in h
    assert "`owns.tests` names the test file its nodes name" in h and "legal and honest" not in h
    assert "only for behaviour no test could assert" in h
    assert "git ls-files" in h
    # the skill's example of a refused line IS refused by the real argv rule
    argv, why = checks._argv("python3 -m pytest -q || [ $? -eq 5 ]")
    assert argv is None and "||" in why


def test_spec_writing_reads_catalog_from_repo():
    # F-005 R9's per-skill half (D7): step 5b names the catalog at its repo path
    # and reads nothing from the plugin install path. Seen red against the
    # Commit-1 5b pointer `"${CLAUDE_PLUGIN_ROOT}"/docs/spec-format.md`. The
    # directory-wide sweep is tests/test_init.py::test_no_plugin_root_doc_reads.
    raw = (REPO / "skills" / "spec-writing" / "SKILL.md").read_text(encoding="utf-8")
    step = re.sub(r"\s+", " ",
                  raw[raw.index("5b. **Lenses**"):raw.index("6. **Open questions**")])
    assert "the catalog table in `docs/spec-format.md`" in step
    assert not re.search(r'CLAUDE_PLUGIN_ROOT\}?"?/docs', raw)
    assert "directory-source" not in step


def test_structured_spec_commit():
    """R5: every /af:spec commit — interview, evolve, harvest spec and groom — is proposed
    as /af:build's structured question. A TRIPWIRE on text: it proves the instruction and
    both pointer targets exist, never that a session asks (checkpoint + verifier own that).
    Seen red: each route pointer deleted or reworded, the `drop` clause moved out of the
    hard lines, the /af:auto clause, the skill sentence and the evolve doc clause deleted,
    `files-changed summary` gone from build.md step 3, `STOP THE RUN` from auto.md step 3."""
    def read(*parts):
        return re.sub(r"\s+", " ", REPO.joinpath(*parts).read_text(encoding="utf-8"))

    def between(text, start, end):
        return text.split(start, 1)[1].split(end, 1)[0]

    router = read("commands", "spec.md")
    pointer = "as the structured question the hard line below names"
    interview = between(router, "1. Bare", "2. `F-NNN`")
    evolve = between(router, "2. `F-NNN`", "3. `--harvest`")
    harvest = between(router, "3. `--harvest`", "Hard lines:")
    hard = router.split("Hard lines:", 1)[1]
    assert interview.count(pointer) == 1
    assert "`spec(F-NNN): <title> — seeded at /af:spec`" in interview
    assert evolve.count(pointer) == 1
    assert "`spec(F-NNN): <what changed> (evolve)`" in evolve
    assert harvest.count(pointer) == 1
    assert harvest.count("the same structured question") == 1
    for clause in (
            "/af:build's structured question through the AskUserQuestion tool "
            "(commands/build.md step 3 owns it",
            "approval is its `approve` option, never a typed word",
            "leaves the written file in the tree, names its uncommitted path to the human "
            "and stops",
            "a dropped harvest spec commit skips the groom commit too",
            "/af:auto never runs this route (commands/auto.md loop step 3 refuses an "
            "unspecced feature)"):
        assert hard.count(clause) == 1, clause

    skill = read("skills", "spec-writing", "SKILL.md")
    assert skill.count("commands/spec.md's commit step") == 1

    rows = (REPO / "docs" / "workflow.md").read_text(encoding="utf-8").splitlines()
    for cell in ("| `/af:spec` or `/af:spec \"an idea\"` |",
                 "| `/af:spec F-NNN` (or `NFR-NNN`) |",
                 "| `/af:spec --harvest`"):
        row = [r for r in rows if r.startswith(cell)]
        assert len(row) == 1, cell
        assert "proposed as /af:build's structured question (R5)" in row[0], cell

    build_step3 = between(read("commands", "build.md"), "3. Work-unit loop",
                          "4. Implementer spawn")
    for term in ("AskUserQuestion", "`approve`", "`amend`", "`drop`",
                 "files-changed summary"):
        assert term in build_step3, term
    auto_step3 = between(read("commands", "auto.md"), "3. Spec-check", "4. `/af:plan")
    assert "STOP THE RUN" in auto_step3
