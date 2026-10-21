"""F-010 R1-R7: the `af backlog` backend — parse/classify, sweep with the
Follow-ups move and its counts line, tagged and origin-marked Ideas intake,
next, area grouping — plus the /af:groom router tripwires (labeled: they pin
instruction TEXT; sessions obeying it is verifier/human-owned, per the plan's
honest split). Fixtures are tmp_path mini-repos or in-memory lines through
the pure seams; bin/af runs via subprocess against fixtures only, never the
real repo; real-repo assertions are budget DELTAS (never a global == [])."""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
AF = REPO / "bin" / "af"
sys.path.insert(0, str(REPO))

from af_lib import backlog, checks, spec, status  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402


def run_af(cwd, *args, stdin=None):
    return subprocess.run([sys.executable, str(AF), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=120,
                          input=stdin)


def feat_area(fid, st, area):
    return feature(fid, st).replace(f"status: {st}\n",
                                    f"status: {st}\narea: {area}\n", 1)


def test_queue_backlog_only(tmp_path):
    root = mini_repo(tmp_path, {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/features/F-200-b.md": feature("F-200", "shipped"),
        "product/BACKLOG.md": (
            "# Backlog\n\nintro prose is no section\n\n## Queue\n\n"
            "1. F-101 — live one\n"
            "2. F-200 — stale one\n"
            "3. F-999 — dead ref\n"
            "this line is not an entry\n"
            "\n## Ideas\n\n- [bug] tagged fine\n- untagged line\n")})
    features, errs = spec.load_features(root)
    assert not errs
    doc = backlog.parse(root)
    # Queue order preserved exactly as written (R1)
    assert [(e.number, e.id, e.title) for e in doc.queue] == [
        (1, "F-101", "live one"), (2, "F-200", "stale one"),
        (3, "F-999", "dead ref")]
    # stale is reported, never an error; a nonexistent id is dead (an error)
    assert backlog.classify(doc, features) == ["live", "stale", "dead"]
    # malformed Queue line + untagged Ideas line are findings, not crashes
    assert [doc.lines[i] for i in doc.malformed] == ["this line is not an entry"]
    assert [doc.lines[i] for i in doc.untagged] == ["- untagged line"]
    assert [(i.tag, i.text) for i in doc.ideas] == [("bug", "tagged fine")]

    # ## Follow-ups parses by the Ideas grammar, origin bracket optional;
    # a bare line there is untagged like one in ## Ideas (R1)
    write(root, "product/BACKLOG.md",
          "## Ideas\n\n- [idea][human] mine\n\n## Follow-ups\n\n"
          "- [idea][agent] follow-up for F-101: x\n"
          "- [bug] follow-up for F-101: y\n- bare\n")
    doc = backlog.parse(root)
    assert doc.has_followups
    assert [(i.tag, i.origin, i.text) for i in doc.followups] == [
        ("idea", "agent", "follow-up for F-101: x"),
        ("bug", None, "follow-up for F-101: y")]
    assert [doc.lines[i] for i in doc.untagged] == ["- bare"]
    assert [(i.tag, i.text) for i in doc.ideas] == [("idea", "mine")]

    # empty ## Queue vs missing section vs missing file — never conflated
    write(root, "product/BACKLOG.md", "# B\n\n## Queue\n\n## Ideas\n")
    doc = backlog.parse(root)
    assert doc.has_queue and doc.queue == [] and doc.malformed == []
    write(root, "product/BACKLOG.md", "# B\n\nno sections here\n")
    doc = backlog.parse(root)
    assert doc.exists and not doc.has_queue and not doc.has_ideas
    assert not doc.has_followups and doc.followups == []
    (root / "product" / "BACKLOG.md").unlink()
    doc = backlog.parse(root)
    assert not doc.exists and not doc.has_queue


SWEEP_BL = ("# Backlog\n\nintro prose stays put\n\n## Queue\n\n"
            "1. F-200 — stale a\n"
            "2. F-101 — live a\n"
            "\n"
            "3. F-201 — stale b\n"
            "4. F-102 — live b\n"
            "\n## Ideas\n\n- [idea] keep me\n")
SWEPT_BL = ("# Backlog\n\nintro prose stays put\n\n## Queue\n\n"
            "1. F-101 — live a\n"
            "\n"
            "2. F-102 — live b\n"
            "\n## Ideas\n\n- [idea] keep me\n")


def test_stale_entries_and_groom_sweep(tmp_path):
    # Tripwire half of R2 (labeled honestly: these pin router TEXT — that
    # sessions obey it is verifier/human-owned, never a pytest claim).
    groom = " ".join(
        (REPO / "commands" / "groom.md").read_text(encoding="utf-8").split())
    assert "ONLY groom commits" in groom
    assert "NEVER inside a feature PR" in groom
    # promoted/resolved Ideas removal is sanctioned groom judgment (C6);
    # intake additions stay backend-only
    assert "sanctioned" in groom and "intake additions" in groom
    for other in ("spec.md", "plan.md"):
        txt = (REPO / "commands" / other).read_text(encoding="utf-8")
        assert "NEVER edit BACKLOG.md" in txt, other
    files = {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/features/F-102-b.md": feature("F-102", "backlog"),
        "product/features/F-200-c.md": feature("F-200", "shipped"),
        "product/features/F-201-d.md": feature("F-201", "retired")}
    root = mini_repo(tmp_path / "sweep",
                     dict(files, **{"product/BACKLOG.md": SWEEP_BL}))
    bp = root / "product" / "BACKLOG.md"
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0, (p.stdout, p.stderr)
    # the report, then the counts line LAST, read off the written bytes
    assert p.stdout.splitlines() == [
        "swept 2 stale: F-200, F-201",
        "ideas 1 · human 0 · agent 0 · unmarked 1 · follow-ups 0"]
    # wholesale compare: only stale dropped, survivors renumbered 1..n,
    # in-section blank lines verbatim, byte-identical outside ## Queue (a
    # non-follow-up Ideas line never moves)
    assert bp.read_text(encoding="utf-8") == SWEPT_BL

    # nothing stale, nothing to move -> no-op exit 0, file byte-untouched
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0 and p.stdout.splitlines() == [
        "nothing stale — ## Queue untouched",
        "ideas 1 · human 0 · agent 0 · unmarked 1 · follow-ups 0"]
    assert bp.read_bytes() == before

    # dead entry -> exit 1 naming it, file untouched (never swept around):
    # the follow-up line does not move, and no counts line is printed
    root = mini_repo(tmp_path / "dead", dict(files, **{"product/BACKLOG.md":
        "# B\n\n## Queue\n\n1. F-999 — typo\n2. F-200 — stale\n\n"
        "## Ideas\n\n- [idea][agent] follow-up for F-101: x\n"}))
    bp = root / "product" / "BACKLOG.md"
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 1 and "F-999" in p.stderr
    assert bp.read_bytes() == before and "ideas " not in p.stdout

    # malformed line -> exit 1 naming it, file untouched (C2)
    root = mini_repo(tmp_path / "mal", dict(files, **{"product/BACKLOG.md":
        "# B\n\n## Queue\n\n1. F-200 — stale\ngarbage entry\n"}))
    bp = root / "product" / "BACKLOG.md"
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 1 and "garbage entry" in p.stderr
    assert bp.read_bytes() == before

    # missing ## Queue -> exit 1, sweep never restructures
    root = mini_repo(tmp_path / "noq", dict(files, **{"product/BACKLOG.md":
        "# B\n\nno queue here\n"}))
    bp = root / "product" / "BACKLOG.md"
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 1 and "## Queue" in p.stderr
    assert bp.read_bytes() == before

    # CRLF preserved end-to-end (byte-level)
    root = mini_repo(tmp_path / "crlf", files)
    bp = root / "product" / "BACKLOG.md"
    bp.write_bytes(SWEEP_BL.replace("\n", "\r\n").encode("utf-8"))
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_bytes() == SWEPT_BL.replace("\n", "\r\n").encode("utf-8")

    # no-trailing-newline preserved (byte-level)
    root = mini_repo(tmp_path / "ntn", files)
    bp = root / "product" / "BACKLOG.md"
    bp.write_bytes("## Queue\n1. F-200 — stale\n2. F-101 — live"
                   .encode("utf-8"))
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_bytes() == "## Queue\n1. F-101 — live".encode("utf-8")


def test_ideas_intake_tags(tmp_path):
    base = "# B\n\n## Queue\n\n1. F-101 — live\n\n## Ideas\n\n- [idea] seeded\n"
    root = mini_repo(tmp_path, {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": base})
    bp = root / "product" / "BACKLOG.md"
    # each tag accepted; append lands at the END of ## Ideas, byte-identical
    # elsewhere (wholesale compare, built up entry by entry)
    expect = base
    for tag in ("bug", "feedback", "idea"):
        p = run_af(root, "backlog", "idea", "--tag", tag, "--origin", "human",
                   f"a {tag} entry")
        assert p.returncode == 0, (p.stdout, p.stderr)
        assert p.stdout.strip() == f"recorded [{tag}][human] in product/BACKLOG.md"
        expect += f"- [{tag}][human] a {tag} entry\n"
        assert bp.read_text(encoding="utf-8") == expect

    # mid-file ## Ideas: append lands before the next section, blanks kept;
    # --origin agent renders the agent bracket
    mid = "# B\n\n## Ideas\n\n- [bug] first\n\n## Queue\n\n1. F-101 — live\n"
    root2 = mini_repo(tmp_path / "mid", {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": mid})
    p = run_af(root2, "backlog", "idea", "--tag", "idea", "--origin", "agent",
               "second")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert (root2 / "product" / "BACKLOG.md").read_text(encoding="utf-8") == \
        mid.replace("- [bug] first\n", "- [bug] first\n- [idea][agent] second\n")

    # unknown tag -> exit 1 listing the vocabulary, file untouched
    before = bp.read_bytes()
    p = run_af(root, "backlog", "idea", "--tag", "task", "--origin", "human", "nope")
    assert p.returncode == 1
    assert "bug" in p.stderr and "feedback" in p.stderr and "idea" in p.stderr
    assert bp.read_bytes() == before

    # missing origin -> exit 1 naming the vocabulary (never `[None]`);
    # unknown origin -> exit 1 listing it; file untouched both times
    p = run_af(root, "backlog", "idea", "--tag", "bug", "no origin")
    assert p.returncode == 1 and "origin: required" in p.stderr
    assert "human" in p.stderr and "agent" in p.stderr
    p = run_af(root, "backlog", "idea", "--tag", "bug", "--origin", "bot", "x")
    assert p.returncode == 1 and "vocabulary: human, agent" in p.stderr
    assert bp.read_bytes() == before

    # empty/whitespace text refused; '-' reads stdin like `af spec new`
    p = run_af(root, "backlog", "idea", "--tag", "bug", "--origin", "human", "   ")
    assert p.returncode == 1 and bp.read_bytes() == before
    p = run_af(root, "backlog", "idea", "--tag", "bug", "--origin", "human", "-",
               stdin="from stdin\n")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_text(encoding="utf-8") == \
        before.decode("utf-8") + "- [bug][human] from stdin\n"

    # forge through the text: the flag's origin wins, `[human]` stays text
    p = run_af(root, "backlog", "idea", "--tag", "idea", "--origin", "agent",
               "[human] x")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_text(encoding="utf-8").endswith("- [idea][agent] [human] x\n")
    last = backlog.parse(root).ideas[-1]
    assert (last.origin, last.text) == ("agent", "[human] x")

    # missing ## Ideas -> exit 1, intake never restructures the file
    root3 = mini_repo(tmp_path / "noideas", {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": "# B\n\n## Queue\n\n1. F-101 — live\n"})
    b3 = root3 / "product" / "BACKLOG.md"
    before = b3.read_bytes()
    p = run_af(root3, "backlog", "idea", "--tag", "bug", "--origin", "human", "x")
    assert p.returncode == 1 and "## Ideas" in p.stderr
    assert b3.read_bytes() == before

    # the lint half of R3: untagged lines reported by parse; the legacy
    # shape is an idea with an unmarked origin; an unknown origin bracket is
    # untagged; a space between the brackets makes the second one text
    write(root3, "product/BACKLOG.md",
          "## Ideas\n\n- untagged\n- [bogus] unknown tag\n- [idea][bot] x\n"
          "- [idea] legacy\n- [idea] [human] y\n- [idea][human] z\n")
    doc = backlog.parse(root3)
    assert [doc.lines[i] for i in doc.untagged] == [
        "- untagged", "- [bogus] unknown tag", "- [idea][bot] x"]
    assert [(i.origin, i.text) for i in doc.ideas] == [
        (None, "legacy"), (None, "[human] y"), ("human", "z")]


def test_next_takes_queue_top(tmp_path):
    # HONEST LABEL: this asserts `af backlog next` only — the /af:build
    # consumption of it is F-012's requirement and is NOT claimed here (R4).
    files = {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/features/F-102-b.md": feature("F-102", "backlog"),
        "product/features/F-200-c.md": feature("F-200", "shipped")}

    def bl(sub, text):
        return mini_repo(tmp_path / sub,
                         dict(files, **{"product/BACKLOG.md": text}))

    # stale head skipped, top LIVE entry's id printed
    root = bl("top", "## Queue\n\n1. F-200 — stale\n2. F-101 — live\n"
                     "3. F-102 — also live\n")
    p = run_af(root, "backlog", "next")
    assert (p.returncode, p.stdout.strip()) == (0, "F-101"), p.stderr

    # dead ABOVE the answer -> exit 1 naming it (a typo is never skipped past)
    root = bl("deadabove", "## Queue\n\n1. F-999 — typo\n2. F-101 — live\n")
    p = run_af(root, "backlog", "next")
    assert p.returncode == 1 and "F-999" in p.stderr

    # dead BELOW the answer does not block (the at-or-above rule)
    root = bl("deadbelow", "## Queue\n\n1. F-101 — live\n2. F-999 — typo\n")
    p = run_af(root, "backlog", "next")
    assert (p.returncode, p.stdout.strip()) == (0, "F-101"), p.stderr

    # empty / all-stale -> exit 1 with a message naming which case
    root = bl("empty", "## Queue\n")
    p = run_af(root, "backlog", "next")
    assert p.returncode == 1 and "empty" in p.stderr
    root = bl("allstale", "## Queue\n\n1. F-200 — stale\n")
    p = run_af(root, "backlog", "next")
    assert p.returncode == 1 and "stale" in p.stderr and "sweep" in p.stderr


def test_area_grouping(tmp_path, monkeypatch):
    files = {
        "product/features/F-100-a.md": feature("F-100", "backlog"),
        "product/features/F-101-b.md": feat_area("F-101", "backlog", "cli"),
        "product/features/F-102-c.md": feat_area("F-102", "backlog", "web"),
        "product/features/F-103-d.md": feat_area("F-103", "backlog", "cli")}
    root = mini_repo(tmp_path / "areas", dict(files, **{"product/BACKLOG.md":
        "## Queue\n\n1. F-100 — no-area live\n2. F-101 — cli live\n"
        "3. F-102 — web live\n"}))
    features, errs = spec.load_features(root)
    assert not errs
    # buckets: areas sorted, '(no area)' last, input order kept inside
    groups = backlog.group_by_area(features)
    assert list(groups) == ["cli", "web", "(no area)"]
    assert [f.id for f in groups["cli"]] == ["F-101", "F-103"]
    assert [f.id for f in groups["(no area)"]] == ["F-100"]

    # next --area filters via the feature's area: field
    p = run_af(root, "backlog", "next")
    assert (p.returncode, p.stdout.strip()) == (0, "F-100"), p.stderr
    p = run_af(root, "backlog", "next", "--area", "cli")
    assert (p.returncode, p.stdout.strip()) == (0, "F-101"), p.stderr
    p = run_af(root, "backlog", "next", "--area", "mobile")
    assert p.returncode == 1 and "mobile" in p.stderr

    # status renders the grouped portfolio view when >=1 feature has area:
    monkeypatch.setattr(status, "_gh_prs", lambda root: [])
    out = status.build_status(root, verbose=True).splitlines()
    i = out.index("features (4):")
    assert out[i + 1:i + 8] == [
        "  cli (2):",
        "    F-101 backlog - owns 0/0/0",
        "    F-103 backlog - owns 0/0/0",
        "  web (1):",
        "    F-102 backlog - owns 0/0/0",
        "  (no area) (1):",
        "    F-100 backlog - owns 0/0/0"]

    # zero areas -> flat view byte-identical to the pre-F-010 format
    flat = mini_repo(tmp_path / "flat", {
        "product/features/F-100-a.md": feature("F-100", "backlog"),
        "product/BACKLOG.md": "## Queue\n\n1. F-100 — only\n"})
    out = status.build_status(flat, verbose=True).splitlines()
    assert "  F-100 backlog - owns 0/0/0" in out
    assert not any("(no area)" in ln for ln in out)

    # budget DELTAS on the real repo (F-008 precedent): no budgets finding
    # naming commands/skills/CLAUDE.md/LOC — never a global == []
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "LOC" in f.message
                or "CLAUDE.md" in f.path], fnds
    # census: both owned code surfaces present and nonempty
    assert (REPO / "af_lib" / "backlog.py").is_file()
    for rel in ("commands/groom.md", "docs/backlog.md"):
        assert (REPO / rel).read_text(encoding="utf-8").strip(), rel


FU_A = ("# B\n\n## Ideas\n\n"
        "- [idea][agent] follow-up for F-101: a\n"
        "- [bug] Follow-up for NFR-001 b\n"
        "- [idea][human] F-101 fix follow-up (see follow-up for F-101)\n"
        "- [feedback] follow-ups for F-101\n"
        "\n## Queue\n\n1. F-101 — live\n")
FU_A_OUT = ("# B\n\n## Ideas\n\n"
            "- [idea][human] F-101 fix follow-up (see follow-up for F-101)\n"
            "- [feedback] follow-ups for F-101\n"
            "\n## Follow-ups\n\n"
            "- [idea][agent] follow-up for F-101: a\n"
            "- [bug] Follow-up for NFR-001 b\n"
            "\n## Queue\n\n1. F-101 — live\n")


def sweep_plan(text, features, nl="\n"):
    """The pure seam on in-memory lines: (new text or None, report lines)."""
    doc = backlog._parse_lines(text.split(nl), nl, Path("BACKLOG.md"))
    new, out = backlog._sweep_plan(doc, backlog.classify(doc, features))
    return (None if new is None else nl.join(new)), out


def test_followups_sweep(tmp_path):
    root = mini_repo(tmp_path, {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/features/F-200-b.md": feature("F-200", "shipped"),
        "product/features/F-201-c.md": feature("F-201", "retired"),
        "product/BACKLOG.md": FU_A})
    features, errs = spec.load_features(root)
    assert not errs
    # (a) end to end: the two grammar matches (case-insensitive, legacy kept
    # legacy) move to a new section between Ideas and Queue, verbatim and in
    # order; the mid-text and the plural lines stay. Seen red against: re.I
    # dropped (line 2 stays), .search for .match (line 3 moves).
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert (root / "product" / "BACKLOG.md").read_text(encoding="utf-8") == FU_A_OUT
    assert p.stdout.splitlines() == [
        "nothing stale — ## Queue untouched",
        "moved 2 follow-up(s) to ## Follow-ups",
        "ideas 2 · human 1 · agent 0 · unmarked 1 · follow-ups 2"]
    # (a') no blank line before the next heading: one is inserted
    assert sweep_plan(FU_A.replace("for F-101\n\n## Queue", "for F-101\n## Queue"),
                      features)[0] == FU_A_OUT

    # (b) Ideas last, file ends with a newline: the block lands before the
    # EOF sentinel, exactly one final newline; (b') no final newline: still
    # none. Seen red against: the block inserted at the span end (b gains
    # a double newline).
    eof_in = ("## Queue\n\n1. F-101 — live\n\n## Ideas\n\n- [idea] keep\n"
              "- [idea][agent] follow-up for F-101: x\n")
    eof_out = ("## Queue\n\n1. F-101 — live\n\n## Ideas\n\n- [idea] keep\n"
               "\n## Follow-ups\n\n- [idea][agent] follow-up for F-101: x\n")
    assert sweep_plan(eof_in, features)[0] == eof_out
    assert sweep_plan(eof_in[:-1], features)[0] == eof_out[:-1]

    # (c) existing section with trailing blanks: appended at its content end,
    # blanks kept, its own line never re-moved, the moved line copied
    # byte-for-byte (two spaces after the bracket survive)
    has = ("## Queue\n\n1. F-101 — live\n\n## Ideas\n\n"
           "- [idea]  follow-up for F-101: two spaces\n- [idea] keep\n\n"
           "## Follow-ups\n\n- [bug][agent] follow-up for F-101: old\n\n\n")
    assert sweep_plan(has, features)[0] == (
        "## Queue\n\n1. F-101 — live\n\n## Ideas\n\n- [idea] keep\n\n"
        "## Follow-ups\n\n- [bug][agent] follow-up for F-101: old\n"
        "- [idea]  follow-up for F-101: two spaces\n\n\n")
    # (c') the section sits BEFORE ## Ideas: appended there, no second one
    first = ("## Queue\n\n1. F-101 — live\n\n## Follow-ups\n\n"
             "- [bug] follow-up for F-101: old\n\n## Ideas\n\n- [idea] keep\n"
             "- [idea][agent] follow-up for F-101: new\n")
    assert sweep_plan(first, features)[0] == (
        "## Queue\n\n1. F-101 — live\n\n## Follow-ups\n\n"
        "- [bug] follow-up for F-101: old\n"
        "- [idea][agent] follow-up for F-101: new\n\n"
        "## Ideas\n\n- [idea] keep\n")

    # (d) rerun on (a)'s output: nothing to write, no `moved` line
    assert sweep_plan(FU_A_OUT, features) == (
        None, ["nothing stale — ## Queue untouched"])

    # (e) CRLF kept throughout
    assert sweep_plan(FU_A.replace("\n", "\r\n"), features, nl="\r\n")[0] == \
        FU_A_OUT.replace("\n", "\r\n")

    # (f) the id's edges: a fourth digit or a two-digit id never matches.
    # Seen red against: \b dropped (F-0012 moves).
    assert sweep_plan("## Queue\n\n## Ideas\n\n"
                      "- [idea] follow-up for F-0012: four digits\n"
                      "- [idea] follow-up for F-01: two digits\n", features)[0] is None

    # (g) both halves in one pass, Follow-ups after and before Ideas: the
    # Queue drop above never shifts the move's indexes. Seen red against:
    # the edits applied sequentially on shifting indexes.
    queue = "## Queue\n\n1. F-200 — stale a\n2. F-101 — live\n3. F-201 — stale b\n\n"
    ideas = ("## Ideas\n\n- [idea][agent] follow-up for F-101: one\n- [idea] keep\n"
             "- [bug][agent] follow-up for F-200: two\n")
    moved = ("- [idea][agent] follow-up for F-101: one\n"
             "- [bug][agent] follow-up for F-200: two\n")
    report = ["swept 2 stale: F-200, F-201", "moved 2 follow-up(s) to ## Follow-ups"]
    assert sweep_plan(queue + ideas, features) == (
        "## Queue\n\n1. F-101 — live\n\n## Ideas\n\n- [idea] keep\n\n"
        "## Follow-ups\n\n" + moved, report)
    assert sweep_plan(queue + "## Follow-ups\n\n" + ideas, features) == (
        "## Queue\n\n1. F-101 — live\n\n## Follow-ups\n" + moved
        + "\n## Ideas\n\n- [idea] keep\n", report)

    # (h) all moved: Ideas keeps its heading and blank line, and intake
    # appends under the heading as it does to init's empty skeleton
    bp = root / "product" / "BACKLOG.md"
    bp.write_text("## Queue\n\n1. F-101 — live\n\n## Ideas\n\n"
                  "- [idea][agent] follow-up for F-101: only\n", encoding="utf-8")
    assert backlog.sweep(root, features) == 0
    assert bp.read_text(encoding="utf-8") == (
        "## Queue\n\n1. F-101 — live\n\n## Ideas\n\n"
        "## Follow-ups\n\n- [idea][agent] follow-up for F-101: only\n")
    assert backlog.add_idea(root, "idea", "human", "fresh") == 0
    assert bp.read_text(encoding="utf-8") == (
        "## Queue\n\n1. F-101 — live\n\n## Ideas\n- [idea][human] fresh\n\n"
        "## Follow-ups\n\n- [idea][agent] follow-up for F-101: only\n")


COUNTS_BL = ("## Queue\n\n1. F-101 — live\n\n## Ideas\n\n"
             "- [idea][human] h1\n- [bug][human] h2\n"
             "- [idea][agent] a1\n- [feedback][agent] a2\n- [idea][agent] a3\n"
             "- [idea] legacy\n\n## Follow-ups\n\n"
             "- [idea][agent] follow-up for F-101: f1\n"
             "- [bug] follow-up for F-101: f2\n")
COUNTS_TEMPLATE = "ideas N · human h · agent a · unmarked u · follow-ups f"


def test_sweep_counts_line(tmp_path, capsys):
    root = mini_repo(tmp_path, {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": COUNTS_BL})
    features, errs = spec.load_features(root)
    assert not errs
    bp = root / "product" / "BACKLOG.md"
    # the counts line is the LAST stdout line; a legacy line is unmarked,
    # never agent. Seen red against: legacy counted as agent.
    assert backlog.sweep(root, features) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[-1] == "ideas 6 · human 2 · agent 3 · unmarked 1 · follow-ups 2"
    labels = iter("Nhauf")
    assert re.sub(r"\d+", lambda m: next(labels), out[-1]) == COUNTS_TEMPLATE

    # a typo'd origin bracket is never silent: its 1-based line is named
    # before the unchanged counts line. Seen red against: the line dropped.
    bp.write_text(COUNTS_BL.replace("- [idea] legacy\n",
                                    "- [idea][humna] typo\n- [idea] legacy\n"),
                  encoding="utf-8")
    assert backlog.sweep(root, features) == 0
    assert capsys.readouterr().out.splitlines()[-2:] == [
        "untagged 1: line 12",
        "ideas 6 · human 2 · agent 3 · unmarked 1 · follow-ups 2"]

    # no ## Ideas: zeros, the sweep still runs on ## Queue
    bp.write_text("## Queue\n\n1. F-101 — live\n", encoding="utf-8")
    assert backlog.sweep(root, features) == 0
    assert capsys.readouterr().out.splitlines() == [
        "nothing stale — ## Queue untouched",
        "ideas 0 · human 0 · agent 0 · unmarked 0 · follow-ups 0"]

    # router tripwires (labeled: they pin instruction TEXT — that a groom
    # session relays the line and labels honestly is verifier/human-owned)
    def ws(rel):
        return " ".join((REPO / rel).read_text(encoding="utf-8").split())
    groom, docs = ws("commands/groom.md"), ws("docs/backlog.md")
    for needle in (COUNTS_TEMPLATE, "--origin <human|agent>", "never guess human",
                   "not an authentication", "gains one by hand"):
        assert needle in groom, needle
    for needle in (COUNTS_TEMPLATE, "--origin <human|agent>", "not an authentication"):
        assert needle in docs, needle
    # every documented `af backlog idea --tag` carries --origin; kickoff
    # writes the human's confirmed words. Seen red against: one kickoff site
    # left in the old form.
    site = re.compile(r"af backlog idea --tag \S+( --origin \S+)?")
    for path in sorted(p for d in ("commands", "skills", "docs")
                       for p in (REPO / d).rglob("*.md")):
        for m in site.finditer(ws(path.relative_to(REPO))):
            assert m[1], (path.name, m[0])
    for rel in ("commands/kickoff.md", "skills/kickoff/SKILL.md"):
        assert ws(rel).count("af backlog idea --tag idea --origin human") == 3, rel
