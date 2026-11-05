"""F-021 R1/R6: the `af backlog queue` writer, the formal-exit ordering pin,
and the /af:kickoff surface tripwires. Honest split (test_plan_command
precedent): pytest pins the backend byte-for-byte and that the instruction
TEXT exists; the activation checkpoint proves the surfaces fire; the verifier
and human merge own whether a session obeyed them. bin/af runs via subprocess
against tmp_path fixtures only; real-repo budget assertions are DELTAS."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
AF = REPO / "bin" / "af"
sys.path.insert(0, str(REPO))

from af_lib import backlog, checks, cli, init, spec  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402
from tests.test_init import commit_all, git  # noqa: E402
from tests.test_spec_command import no_gh_env, run_af as spec_af  # noqa: E402

# pinned fixture (plan C10): two backlog leaves, one backlog parent (F-101 is
# its child), one backlog NFR, one shipped feature
FEATURES = {
    "product/features/F-101-a.md": feature("F-101", "backlog").replace(
        "status: backlog\n", "status: backlog\nparent: F-104\n", 1),
    "product/features/F-102-b.md": feature("F-102", "backlog"),
    "product/features/F-103-c.md": feature("F-103", "shipped"),
    "product/features/F-104-d.md": feature("F-104", "backlog"),
    "product/features/NFR-001-e.md": feature("NFR-001", "backlog")}
PREFIX = "# Backlog\n\nintro prose stays put\n\n## Queue\n\n"
SUFFIX = "\n## Ideas\n\n- [idea] keep me\n"
# the current Queue carries an old order AND a dead entry — dead is replaced,
# never a blocker for a full rewrite (unlike sweep)
QUEUE_BL = PREFIX + "1. F-101 — old order\n2. F-999 — dead ref\n" + SUFFIX
QUEUED = PREFIX + ("1. F-102 — feature F-102\n2. NFR-001 — feature NFR-001\n"
                   "3. F-101 — feature F-101\n") + SUFFIX


def run_af(cwd, *args):
    return subprocess.run([sys.executable, str(AF), *args], cwd=cwd,
                          capture_output=True, text=True, timeout=120)


def test_backlog_queue_writer(tmp_path):
    def repo(sub, text, nl="\n"):
        root = mini_repo(tmp_path / sub, FEATURES)
        bp = root / "product" / "BACKLOG.md"
        bp.write_bytes(text.replace("\n", nl).encode("utf-8"))
        return root, bp

    # (a) exact order, titles from the feature files, edge blank lines and
    # every byte outside the span preserved (prefix/suffix AND wholesale)
    root, bp = repo("a", QUEUE_BL)
    p = run_af(root, "backlog", "queue", "F-102", "NFR-001", "F-101")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert p.stdout.strip() == "queued 3: F-102, NFR-001, F-101"
    got = bp.read_text(encoding="utf-8")
    assert got.startswith(PREFIX) and got.endswith(SUFFIX)
    assert got == QUEUED
    # the writer's lines parse back through THE one parser, in order
    doc = backlog.parse(root)
    assert [(e.number, e.id) for e in doc.queue] == [
        (1, "F-102"), (2, "NFR-001"), (3, "F-101")] and not doc.malformed

    # (b) rerun with the same list: exit 0, no write, says so
    before = bp.read_bytes()
    p = run_af(root, "backlog", "queue", "F-102", "NFR-001", "F-101")
    assert p.returncode == 0 and p.stdout.strip() == "## Queue unchanged"
    assert bp.read_bytes() == before

    # CRLF preserved end-to-end (byte-level)
    root, bp = repo("crlf", QUEUE_BL, nl="\r\n")
    p = run_af(root, "backlog", "queue", "F-102", "NFR-001", "F-101")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_bytes() == QUEUED.replace("\n", "\r\n").encode("utf-8")

    # init's skeleton (the formal exit's real target): an empty section takes
    # the entries right after the heading, its blank line kept (add_idea's shape)
    root, bp = repo("skel", init.BACKLOG_SKEL)
    p = run_af(root, "backlog", "queue", "F-102")
    assert p.returncode == 0, (p.stdout, p.stderr)
    assert bp.read_text(encoding="utf-8") == \
        "# Backlog\n\n## Queue\n1. F-102 — feature F-102\n\n## Ideas\n"

    # (c) refusals: exit 1, stderr names the offender, bytes untouched
    root, bp = repo("c", QUEUE_BL)
    before = bp.read_bytes()
    for ids, needle in ((("F-102", "F-099"), "F-099"),
                        (("F-103",), "F-103 (shipped)"),
                        (("F-102", "F-104"), "not a leaf: F-104"),
                        (("F-102", "F-101", "F-102"), "duplicate id(s): F-102")):
        p = run_af(root, "backlog", "queue", *ids)
        assert p.returncode == 1 and needle in p.stderr, (ids, p.stderr)
        assert "untouched" in p.stderr and bp.read_bytes() == before
    p = run_af(root, "backlog", "queue")  # >=1 id is argparse's contract
    assert p.returncode != 0 and bp.read_bytes() == before
    # a malformed CURRENT line blocks (nothing unparseable is rewritten around)
    root, bp = repo("mal", PREFIX + "1. F-101 — ok\ngarbage entry\n" + SUFFIX)
    before = bp.read_bytes()
    p = run_af(root, "backlog", "queue", "F-102")
    assert p.returncode == 1 and "garbage entry" in p.stderr
    assert bp.read_bytes() == before
    # missing ## Queue: never restructured
    root, bp = repo("noq", "# B\n\nno queue here\n")
    before = bp.read_bytes()
    p = run_af(root, "backlog", "queue", "F-102")
    assert p.returncode == 1 and "## Queue" in p.stderr
    assert bp.read_bytes() == before

    # (d) covered by (a): the dead F-999 entry was replaced, not a blocker —
    # and sweep on the same file still refuses it (the two writers differ here)
    root, bp = repo("d", QUEUE_BL)
    p = run_af(root, "backlog", "sweep")
    assert p.returncode == 1 and "F-999" in p.stderr

    # the parse-back guard: a title the Queue grammar cannot carry is refused
    root, bp = repo("title", QUEUE_BL)
    write(root, "product/features/F-102-b.md",
          feature("F-102", "backlog").replace("title: feature F-102",
                                              'title: "two\\nlines"', 1))
    before = bp.read_bytes()
    p = run_af(root, "backlog", "queue", "F-102")
    assert p.returncode == 1 and "unrenderable" in p.stderr
    assert bp.read_bytes() == before


def test_init_after_vision_keeps_baseline(tmp_path, capsys):
    # C4: the formal exit commits VISION.md first, then runs `af init` — the
    # baseline must still be written, because _pre_adoption looks at feature
    # files only (VISION.md is irrelevant to it). Pinned against F-005 drift.
    root = tmp_path / "vision-first"
    write(root, "product/VISION.md", "# Vision\n\n## What & why\n\nsparred\n")
    git(root, "init", "-q")
    head = commit_all(root, "kickoff: vision")
    assert init.run_init(root) == 0
    got = capsys.readouterr().out
    assert "did: product/baseline.json" in got, got
    assert json.loads((root / "product" / "baseline.json").read_text()) \
        == {"commit": head}
    # formal init never writes VISION.md; the starter feature is init's own
    assert (root / "product" / "VISION.md").read_text(encoding="utf-8") \
        == "# Vision\n\n## What & why\n\nsparred\n"
    assert (root / "product" / "features" / init.STARTER).is_file()


# --- unit B: the /af:kickoff surfaces (R6) and the skill's verbatim payloads (C3)

ROUTER = (REPO / "commands" / "kickoff.md").read_text(encoding="utf-8")
SKILL = (REPO / "skills" / "kickoff" / "SKILL.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_spec_payloads_mint(tmp_path):
    # C3: the skill's EPIC and LEAF payloads are the exact JSON the formal exit
    # pipes through `af spec new --json -` — read from the skill's two fenced
    # blocks and minted through the real backend in a repo holding init's
    # starter F-001, so the epic mints as F-002 and the LEAF's verbatim
    # `parent: F-002` IS the epic's id. Seen failing against: a LEAF whose
    # parent read "F-NNN" (schema refusal) and a skill with a third json block.
    blocks = re.findall(r"```json\n(.*?)\n```", SKILL, re.S)
    assert len(blocks) == 2, "exactly one EPIC and one LEAF payload"
    epic, leaf = (json.loads(b) for b in blocks)
    assert "parent" not in epic and leaf["parent"] == "F-002"
    root = mini_repo(tmp_path, {f"product/features/{init.STARTER}":
                                feature("F-001", "backlog")})
    env = no_gh_env(tmp_path)
    for payload in (epic, leaf):
        p = spec_af(root, "spec", "new", "--json", "-",
                    stdin=json.dumps(payload), env=env)
        assert p.returncode == 0, (p.stdout, p.stderr)
    feats, errs = spec.load_features(root)
    assert not errs, errs
    by_id = {f.id: f for f in feats}
    assert by_id["F-002"].parent is None and by_id["F-003"].parent == "F-002"
    assert by_id["F-002"].requirements == [
        {"id": "R1", "must": epic["requirements"][0]["must"], "manual": True}]
    assert by_id["F-002"].status == by_id["F-003"].status == "backlog"
    assert 2 <= len(by_id["F-003"].requirements) <= 3
    # the minted files pass the vendored fast checks the router runs next
    p = run_af(root, "check", "--fast")
    assert p.returncode == 0, (p.stdout, p.stderr)


def test_command_wiring():
    # R6: both surfaces exist, name the agents and both init exits; the router
    # orders write-before-spawn and init-before-mint and quotes the agents'
    # own verdict grammar; the skill carries the VISION shape and the LOG
    # grammar; budgets are DELTAS on the real repo. Content tripwires only —
    # a session obeying them is checkpoint evidence. Seen failing against: an
    # empty router; the Formal bullet minting before init.
    assert ROUTER.strip() and SKILL.strip()
    r, s = ws(ROUTER), ws(SKILL)
    for name, text in (("router", r), ("skill", s)):
        for needle in ("`critic`", "`advocate`", "af init --discovery",
                       "af init`", "af spec new --json -", "af backlog idea",
                       "af backlog queue", "product/VISION.md"):
            assert needle in text, (name, needle)
    assert "skills/planning/SKILL.md" in r  # C7: referenced, never a third copy
    assert "accept findings, judge fixes, preserve intent" in r
    assert "IN PARALLEL" in r and "fresh context" in r
    assert r.index("Write the draft to `product/VISION.md`") \
        < r.index("spawn the `critic` and `advocate`")
    formal = r[r.index("**Formal**"):]
    assert formal.index("/bin/af init`") < formal.index("af spec new --json -")
    # fail-closed panel (C6): both verdict grammars, quoted from the agents' files
    for agent, line in (("critic", "verdict: shippable | shippable-once-fixed | reject"),
                        ("advocate", "verdict: yes | qualified yes | no")):
        agent_text = (REPO / "agents" / f"{agent}.md").read_text(encoding="utf-8")
        assert line in ws(agent_text) and line in r and line in s, agent
    assert "`groom:`" in r  # A9: every BACKLOG.md write rides a groom commit
    for heading in ("`# Vision`", "`## What & why`", "`## Who`", "`## Not now`",
                    "`## Success looks like`", "`## How to proceed`"):
        assert heading in s, heading
    assert "[kickoff] vision sparred — accepted:" in s
    assert "verdicts: critic <v>, advocate <v>" in s
    # dynamic interview (checkpoint leg (a), 2026-09-22: a scripted bar-order
    # interview invented its own options and never asked how the product
    # works). Seen failing against: a skill without the free-text opener; one
    # batching two questions per turn; one drafting without the reflect-back
    # (or reflecting back only after the draft); a bar without the
    # core-mechanic paragraph; a router posting the exit question on its own.
    assert "Tell me everything you have in mind" in s
    assert "one question per turn" in s and "one question per turn" in r
    assert "PRIVATE checklist" in s
    assert s.index("reflect the idea back") < s.index("showing the FULL draft")
    bar = s[s.index("## Vision bar"):s.index("## VISION.md shape")]
    assert "core mechanic in one paragraph" in bar and "`## What & why`" in bar
    exit_rule = s[s.index("## Exit rule"):s.index("## `af spec new` payloads")]
    assert "core mechanic" in exit_rule and "`## What & why`" in exit_rule
    assert "reflect the idea back before drafting" in r
    assert r.index("SHOW the human the disposition") \
        < r.index("exit question in the SAME message") < r.index("4. Recommend")
    # options timing + provenance (checkpoint leg (b), 2026-09-22: Not-now and
    # success lists came as prose bullets, and the confirm step was a prose
    # prompt answered "ok"). Seen failing against: the first fix's skill text
    # (options only for confirm/amend, the exit and given lists); a skill
    # without the provenance clause; a router whose confirm sentence says
    # "structured" without ruling out the prose prompt; a router that does
    # not name the timing rule.
    assert "until the reflect-back is confirmed" in s
    assert "traceable to the human's words or a foundation document" in s
    assert "never a prose prompt" in s and "never a prose prompt" in r
    assert "until the reflect-back is confirmed" in r
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message], fnds


def test_router_invocations_parse():
    # C3: every `af` invocation the router issues is pinned HERE (Markdown is
    # not parsed for them — brittle) and must (i) appear in the router text
    # modulo placeholders and (ii) parse through the real argparse tree, so a
    # renamed flag or subcommand goes red before a session hits it. Parse
    # only, no execution. Seen failing against: a parser without the `queue`
    # subparser (SystemExit 2).
    r = ws(ROUTER)
    parser = cli.build_parser()
    for needles, argv in (
            (("af init --discovery", "--test CMD", "--setup CMD", "--mode M"),
             ["init", "--discovery", "--test", "X", "--setup", "Y",
              "--mode", "tech-lead"]),
            (("/bin/af init`",), ["init", "--mode", "tech-lead"]),
            (("af spec new --json -",), ["spec", "new", "--json", "-"]),
            (('af backlog idea --tag idea --origin human "',),
             ["backlog", "idea", "--tag", "idea", "--origin", "human", "x"]),
            (("af backlog queue",), ["backlog", "queue", "F-001"]),
            (("af check --fast --changed",), ["check", "--fast", "--changed"])):
        for needle in needles:
            assert needle in r, needle
        ns = parser.parse_args(argv)
        assert ns.command == argv[0]


# --- R7–R8: kickoff after /af:init, and which command comes first

ENTRY_SENTENCE = ("Which command comes first: a new product with no vision runs "
                  "`/af:kickoff` first (it runs `af init` at its exit); an existing "
                  "codebase runs `/af:init`.")


def files_under(d):
    return sorted(p.name for p in d.rglob("*") if p.is_file()) if d.exists() else []


def test_fresh_init_precondition(tmp_path, capsys):
    # R7. Seen failing against: the pre-R7 router (no freshly-initialised
    # shapes); a router with the two step-4 exit pairings swapped; a one-liner
    # whose `!=` reads `==`; an init without the "already af-managed" raise,
    # and one without the discovery-phase refusal of the formal init.
    r, s = ws(ROUTER), ws(SKILL)
    # part 1 — text tripwires: the router owns the shapes and the pairings
    for needle in ("freshly initialised", "holds exactly `F-001-adopt-af.md`",
                   "an empty directory is fine", "a vision exists",
                   "from af_lib.init import VISION_SKEL", '"rb"',
                   "an import error included", "re-run immediately before the write",
                   "state `discovery` → the discovery exit is the only one offered",
                   "state `formal` → the formal exit is the only one offered",
                   "already af-managed", "graduate with ./bin/af init --graduate",
                   "never switch exits on the fly",
                   "skip: starter feature (feature files exist)"):
        assert needle in r, ("router", needle)
    assert re.search(r"holds exactly `([^`]+)`", r).group(1) == init.STARTER
    assert "the init already run names the exit" in s
    kdoc = ws((REPO / "docs" / "kickoff.md").read_text(encoding="utf-8"))
    assert "freshly initialised" in kdoc and "VISION_SKEL" in kdoc, "docs/kickoff.md"
    wdoc = ws((REPO / "docs" / "workflow.md").read_text(encoding="utf-8"))
    assert "freshly initialised" in wdoc, "docs/workflow.md"

    # part 2 — the router's skeleton check, extracted (never retyped) and run
    code = re.search(r"`python3 -c '([^']+)'`", ROUTER).group(1)
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}

    def skeleton_check(root):
        return subprocess.run([sys.executable, "-c", code], cwd=root, env=env,
                              capture_output=True, text=True, timeout=60)

    disc = tmp_path / "disc"
    disc.mkdir()
    git(disc, "init", "-q")
    assert init.run_init(disc, discovery=True) == 0
    vision = disc / "product" / "VISION.md"
    skel = init.VISION_SKEL.encode()
    assert (disc / "af_lib" / "init.py").is_file(), "discovery vendors af_lib"
    assert skeleton_check(disc).returncode == 0, "discovery: untouched skeleton"
    vision.write_bytes(skel[:-1] + b"!")
    assert skeleton_check(disc).returncode != 0, "discovery: one byte changed"
    vision.write_bytes(skel.replace(b"\n", b"\r\n"))
    assert skeleton_check(disc).returncode != 0, "discovery: CRLF"
    bare = tmp_path / "bare"
    bare.mkdir()
    git(bare, "init", "-q")
    write(bare, "product/VISION.md", init.VISION_SKEL)
    assert (bare / "product" / "VISION.md").read_bytes() == skel
    p = skeleton_check(bare)
    assert p.returncode != 0 and "ModuleNotFoundError" in p.stderr, \
        ("no af_lib", p.returncode, p.stderr)

    # part 3 — every shape fact against init's real output, then the init
    # facts in the state kickoff reruns init in (a draft present, no LOG line)
    draft = b"# Vision\n\n## What & why\n\nsparred draft\n"

    def formal_shape(root, label):
        assert files_under(root / "product" / "features") == [init.STARTER], label
        assert files_under(root / "product" / "plans") == [], label
        assert not (root / "product" / "af.json").exists(), label
        assert not (root / "product" / "VISION.md").exists(), label

    formal = tmp_path / "formal"
    write(formal, "app.py", "print('x')\n")
    git(formal, "init", "-q")
    commit_all(formal, "first")
    assert init.run_init(formal) == 0
    formal_shape(formal, "formal")
    assert (formal / "af_lib" / "init.py").is_file(), "formal vendors af_lib"
    (formal / "product" / "VISION.md").write_bytes(draft)
    capsys.readouterr()
    assert init.run_init(formal) == 0
    lines = capsys.readouterr().out.splitlines()
    # the statusLine hint is advice on an opt-in step, not a scaffold write
    assert [ln for ln in lines if not ln.startswith(
        ("skip:", "af check:", "did: self-verify", "hint: af init --statusline"))] \
        == [], lines
    for line in ("skip: starter feature (feature files exist)",
                 "skip: baseline (product/baseline.json exists)"):
        assert line in lines, ("formal rerun", line)
    assert (formal / "product" / "VISION.md").read_bytes() == draft
    with pytest.raises(RuntimeError, match="already af-managed"):
        init.run_init(formal, discovery=True)

    zero = tmp_path / "zero"
    zero.mkdir()
    git(zero, "init", "-q")
    capsys.readouterr()
    assert init.run_init(zero) == 0
    assert "skip: no HEAD yet (commit first, rerun af init)" in capsys.readouterr().out
    assert not (zero / "product" / "baseline.json").exists()
    formal_shape(zero, "formal, zero commits")
    # --no-verify: before a baseline exists the wired hook's dead_refs check
    # refuses init's own vendored files (test_init's unborn-HEAD precedent)
    git(zero, "add", "-A")
    git(zero, "commit", "-qm", "kickoff: adoption scaffold", "--no-verify")
    assert init.run_init(zero) == 0
    assert "did: product/baseline.json" in capsys.readouterr().out

    shape = tmp_path / "shape"
    shape.mkdir()
    git(shape, "init", "-q")
    assert init.run_init(shape, discovery=True) == 0
    assert (shape / "product" / "VISION.md").read_bytes() == skel
    af_json = json.loads((shape / "product" / "af.json").read_text(encoding="utf-8"))
    assert af_json.get("phase") == "discovery", af_json
    assert files_under(shape / "product" / "features") == []
    assert files_under(shape / "product" / "plans") == []
    (shape / "product" / "VISION.md").write_bytes(draft)
    capsys.readouterr()
    assert init.run_init(shape, discovery=True) == 0
    assert "skip: product/VISION.md (exists)" in capsys.readouterr().out.splitlines()
    assert (shape / "product" / "VISION.md").read_bytes() == draft
    with pytest.raises(RuntimeError, match="graduate with"):
        init.run_init(shape)


def test_entry_point_docs():
    # R8: the identical sentence in the three docs an adopter reads first, each
    # at its pinned place — a tripwire on text, not proof an adopter reads it.
    # Seen failing against: the pre-R8 README (sentence absent).
    def doc(rel):
        return ws((REPO / rel).read_text(encoding="utf-8"))

    readme, adoption, kickoff = doc("README.md"), doc("docs/adoption.md"), \
        doc("docs/kickoff.md")
    for name, text in (("README.md", readme), ("docs/adoption.md", adoption),
                       ("docs/kickoff.md", kickoff)):
        assert text.count(ENTRY_SENTENCE) == 1, name
    at = readme.index(ENTRY_SENTENCE)
    install = readme.index("/plugin install af@agentic-af")
    then = readme.index("Then, in the repo you want to adopt it in, run `/af:init`",
                        install)
    assert install < at < then, "README: after the install block, before /af:init"
    assert adoption.index("0 means the wiring demonstrably fires.") \
        < adoption.index(ENTRY_SENTENCE), "docs/adoption.md"
    head = kickoff.index("## Which command comes first")
    assert head < kickoff.index(ENTRY_SENTENCE) < kickoff.index("## ", head + 1), \
        "docs/kickoff.md"
