"""F-010 R1-R5: the `af backlog` backend — parse/classify, sweep, tagged
Ideas intake, next, area grouping — plus the /af:groom router tripwires
(labeled: they pin instruction TEXT; sessions obeying it is verifier/human-
owned, per the plan's honest split). Fixtures are tmp_path mini-repos; bin/af
runs via subprocess against fixtures only, never the real repo; real-repo
assertions are budget DELTAS (never a global == [])."""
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

    # empty ## Queue vs missing section vs missing file — never conflated
    write(root, "product/BACKLOG.md", "# B\n\n## Queue\n\n## Ideas\n")
    doc = backlog.parse(root)
    assert doc.has_queue and doc.queue == [] and doc.malformed == []
    write(root, "product/BACKLOG.md", "# B\n\nno sections here\n")
    doc = backlog.parse(root)
    assert doc.exists and not doc.has_queue and not doc.has_ideas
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
    assert "F-200" in p.stdout and "F-201" in p.stdout
    # wholesale compare: only stale dropped, survivors renumbered 1..n,
    # in-section blank lines verbatim, byte-identical outside ## Queue
    assert bp.read_text(encoding="utf-8") == SWEPT_BL

    # nothing stale -> no-op exit 0, file byte-untouched
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 0 and "nothing stale" in p.stdout
    assert bp.read_bytes() == before

    # dead entry -> exit 1 naming it, file untouched (never swept around)
    root = mini_repo(tmp_path / "dead", dict(files, **{"product/BACKLOG.md":
        "# B\n\n## Queue\n\n1. F-999 — typo\n2. F-200 — stale\n"}))
    bp = root / "product" / "BACKLOG.md"
    before = bp.read_bytes()
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 1 and "F-999" in p.stderr
    assert bp.read_bytes() == before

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
        p = run_af(root, "backlog", "idea", "--tag", tag, f"a {tag} entry")
        assert p.returncode == 0, (p.stdout, p.stderr)
        expect += f"- [{tag}] a {tag} entry\n"
        assert bp.read_text(encoding="utf-8") == expect

    # mid-file ## Ideas: append lands before the next section, blanks kept
    mid = "# B\n\n## Ideas\n\n- [bug] first\n\n## Queue\n\n1. F-101 — live\n"
    root2 = mini_repo(tmp_path / "mid", {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": mid})
    p = run_af(root2, "backlog", "idea", "--tag", "idea", "second")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert (root2 / "product" / "BACKLOG.md").read_text(encoding="utf-8") == \
        mid.replace("- [bug] first\n", "- [bug] first\n- [idea] second\n")

    # unknown tag -> exit 1 listing the vocabulary, file untouched
    before = bp.read_bytes()
    p = run_af(root, "backlog", "idea", "--tag", "task", "nope")
    assert p.returncode == 1
    assert "bug" in p.stderr and "feedback" in p.stderr and "idea" in p.stderr
    assert bp.read_bytes() == before

    # empty/whitespace text refused; '-' reads stdin like `af spec new`
    p = run_af(root, "backlog", "idea", "--tag", "bug", "   ")
    assert p.returncode == 1 and bp.read_bytes() == before
    p = run_af(root, "backlog", "idea", "--tag", "bug", "-",
               stdin="from stdin\n")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_text(encoding="utf-8") == \
        before.decode("utf-8") + "- [bug] from stdin\n"

    # missing ## Ideas -> exit 1, intake never restructures the file
    root3 = mini_repo(tmp_path / "noideas", {
        "product/features/F-101-a.md": feature("F-101", "backlog"),
        "product/BACKLOG.md": "# B\n\n## Queue\n\n1. F-101 — live\n"})
    b3 = root3 / "product" / "BACKLOG.md"
    before = b3.read_bytes()
    p = run_af(root3, "backlog", "idea", "--tag", "bug", "x")
    assert p.returncode == 1 and "## Ideas" in p.stderr
    assert b3.read_bytes() == before

    # untagged Ideas lines reported by parse (the lint half of R3)
    write(root3, "product/BACKLOG.md",
          "## Ideas\n\n- untagged\n- [bogus] unknown tag\n")
    doc = backlog.parse(root3)
    assert len(doc.untagged) == 2 and not doc.ideas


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
