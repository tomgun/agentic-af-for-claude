"""F-024 R1–R4: the graduating phase — `af init --graduate` opens it from discovery
(the phase key stays, the rest of graduation is unchanged, graduating is formal to every
existing check), `af spec new` is refused in it without --harvest, `af status` leads with
the hardening debt and ends with the finish command, and the finish drops the phase only
when every feature is shipped or retired and none is unwatched. Fixtures are tmp_path git
repos (test_init/test_discovery helpers); run_init/run_checks/run_gate/specgen.run/
build_status in-process, the vendored bin/af by subprocess for one black-box row per
requirement. Rows are parametrized helpers so the `test:` node selects every case; each
docstring names the break it was seen failing against."""
import io
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, cli, gate, init, retro, specgen, status  # noqa: E402
from tests.test_checks import feature, mini_repo, write  # noqa: E402
from tests.test_discovery import SETUP, TEST, discovery, run_af  # noqa: E402
from tests.test_init import brownfield, commit_all, git, snapshot  # noqa: E402

GRADUATING = '{"phase": "graduating"}\n'
NOTE = ("note: if interrupted after this point, rerun ./bin/af init "
        "(completes the opening's formal steps)")
REFUSAL_TAIL = (" — harden through the queue (/af:build or /af:auto), then rerun "
                "./bin/af init --graduate")
GRADUATED_RE = re.compile(r"^- \d{4}-\d{2}-\d{2} \[graduated\] graduating → formal; every "
                          r"feature shipped or retired, none unwatched \(F-024\)$", re.M)
STARTER = f"product/features/{init.STARTER}"
FINISH_LINE = f"finish: {init.GRADUATE_CMD}"
NEW_REFUSED = ("af spec: graduating phase — new specs wait until the hardening queue is paid "
               "(./bin/af status shows what is open); harvest proposals pass --harvest; "
               f"finish: {init.GRADUATE_CMD}\n")
HARVEST_REFUSED = ("af spec: --harvest is the graduating phase's flag — this repo is not "
                   "graduating (./bin/af status shows the phase)\n")
INVALID_REFUSED = ("af spec: product/af.json is unparseable or carries an unknown phase — fix "
                   "it before af spec new (./bin/af check names the error)\n")
HANDOFF = {"id": "F-002", "title": "Observed thing", "why": "the trail",
           "requirements": [{"must": "does x", "test": "python3 -m pytest tests/test_x.py -q"}],
           "owns": {"code": ["src/x.py"], "tests": ["tests/test_x.py"], "docs": []}}


def rows(*fns):
    return pytest.mark.parametrize("row", fns, ids=lambda f: f.__name__)


def af_json(root):
    p = root / "product" / "af.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def log_text(root):
    return (root / "product" / "decisions" / "LOG.md").read_text(encoding="utf-8")


def graduated_lines(root):
    return GRADUATED_RE.findall(log_text(root))


def shipped(fid, name):
    """A shipped feature whose owns globs match files the fixture writes."""
    return {f"product/features/{fid}-{name}.md":
            feature(fid, "shipped", code=f"[src/{name}.py]", tests=f"[tests/test_{name}.py]"),
            f"src/{name}.py": f"{name} = 1\n", f"tests/test_{name}.py": "def test_x():\n    pass\n"}


def unwatched(fid, name):
    return {f"product/features/{fid}-{name}.md":
            feature(fid, "shipped", code=f"[src/{name}.py]"),
            f"src/{name}.py": f"{name} = 1\n"}


def dashboard(root, monkeypatch, verbose=False):
    """build_status with gh stubbed out: the render under test never reaches the network."""
    monkeypatch.setattr(status, "_gh_prs", lambda root: [])
    return status.build_status(root, verbose=verbose).splitlines()


def spec_new(root, monkeypatch, capsys, body, *flags):
    """`af spec new --json -` in-process through the real parser; -> (rc, stderr, stdin)."""
    stdin = io.StringIO(body)
    monkeypatch.chdir(root)
    monkeypatch.setattr(sys, "stdin", stdin)
    capsys.readouterr()
    rc = specgen.run(cli.build_parser().parse_args(["spec", "new", "--json", "-", *flags]))
    return rc, capsys.readouterr().err, stdin


# ---------------------------------------------------------------- R1


def opens_graduating(tmp_path, capsys, monkeypatch):
    """Breaks seen: _phase_key still writing `discovery`; the phase key dropped at the
    opening (read_phase None); the LOG line without the finish command; plain `af init`
    refusing a graduating repo as if it were discovery."""
    root = discovery(tmp_path, test_cmd=TEST, setup_cmd=SETUP)
    sha = commit_all(root, "prototype")
    capsys.readouterr()
    assert init.run_init(root, graduate=True) == 0
    got = capsys.readouterr().out
    assert af_json(root) == {"phase": "graduating"}
    assert init.read_phase(root) == "graduating"
    assert got.index(NOTE) < got.index("did: product/af.json phase = graduating")
    grad = [ln for ln in log_text(root).splitlines() if "[graduate]" in ln]
    assert len(grad) == 1
    assert re.fullmatch(
        r"- \d{4}-\d{2}-\d{2} \[graduate\] discovery → graduating; baseline " + sha[:12]
        + r"; harvest next \(/af:spec --harvest, then /af:done --harvest\); the graduation PR "
        r"carries every harvested feature — logged exception to one-feature-one-PR \(F-020\); "
        r"finish: \./bin/af init --graduate once every feature is shipped or retired and "
        r"watched \(F-024\)", grad[0]), grad[0]
    # today's graduation otherwise: baseline = HEAD, both hooks, the CLAUDE swap, ci.yml
    assert json.loads((root / "product" / "baseline.json").read_text()) == {"commit": sha}
    for name in ("pre-commit", "pre-push"):
        assert os.access(root / ".githooks" / name, os.X_OK)
    claude = (root / "CLAUDE.md").read_text(encoding="utf-8")
    assert init.CLAUDE_BLOCK in claude and init.DISCOVERY_BLOCK_PREFIX not in claude
    assert (root / init.CI_PATH).read_text(encoding="utf-8") == init._adopter_ci(SETUP, TEST)
    assert (root / STARTER).is_file()
    # graduating is formal to run_init: the plain rerun runs the idempotent steps
    before = snapshot(root)
    assert init.run_init(root) == 0
    assert snapshot(root) == before and init.read_phase(root) == "graduating"


def mode_survives_beside_phase(tmp_path, capsys, monkeypatch):
    """Break seen: the opening rewriting af.json to the phase alone."""
    root = discovery(tmp_path, mode="visionary")
    commit_all(root, "prototype")
    assert init.run_init(root, graduate=True) == 0
    assert af_json(root) == {"mode": "visionary", "phase": "graduating"}


def checks_treat_graduating_as_formal(tmp_path, capsys, monkeypatch):
    """Break seen: PHASES left at one value — read_phase INVALID, a phase finding on a
    graduating repo; check_nonempty skipped as in discovery."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog"),
                                "product/af.json": GRADUATING})
    assert init.read_phase(root) == "graduating"
    assert init.phase_valid("graduating")
    fnds, n = checks.run_checks(root)
    assert n == 1 and fnds == []
    (root / "product" / "features" / "F-001.md").unlink()
    fnds, n = checks.run_checks(root)
    assert n == 0 and [(f.check, f.message) for f in fnds] \
        == [("schema", "no features found — wrong root?")]
    write(root, "product/af.json", '{"phase": "discovery"}\n')
    assert checks.run_checks(root)[0] == []


def budgets_run_while_graduating(tmp_path, capsys, monkeypatch):
    """Break seen: run_checks skipping budgets for every phase that is not None."""
    over = "\n".join(f"line {i}" for i in range(checks.MAX_CLAUDE_LINES + 1)) + "\n"
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog"),
                                "product/af.json": GRADUATING, "CLAUDE.md": over})
    fnds, _ = checks.run_checks(root)
    assert [f.message for f in fnds if f.check == "budgets"] \
        == [f"{checks.MAX_CLAUDE_LINES + 1} lines > {checks.MAX_CLAUDE_LINES}"]
    write(root, "product/af.json", '{"phase": "discovery"}\n')
    fnds, _ = checks.run_checks(root)
    assert [f.check for f in fnds] == ["phase"]


def gate_validates_graduating(tmp_path, capsys, monkeypatch):
    """Break seen: the schema message built from a one-value PHASES; `graduating`
    refused by phase_valid at the gate."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog")})
    git(root, "init", "-q")
    base = commit_all(root, "base")
    write(root, "product/af.json", GRADUATING)
    silent = commit_all(root, "phase, no decisions line")
    fnds = gate.run_gate(root, f"{base}...{silent}")
    assert [f.message for f in fnds] == ["af.json changed without a decisions-line addition "
                                         "(LOG.md or a feature's Notes) in the same diff"]
    write(root, "product/decisions/LOG.md", "- 2026-10-03 [graduate] opened\n")
    logged = commit_all(root, "phase + decisions line")
    assert gate.run_gate(root, f"{base}...{logged}") == []
    write(root, "product/af.json", '{"phase": "beta"}\n')
    bad = commit_all(root, "bad phase")
    fnds = gate.run_gate(root, f"{logged}...{bad}")
    assert any('and/or "phase" (discovery|graduating)' in f.message for f in fnds)


def graduate_refused_outside_both_phases(tmp_path, capsys, monkeypatch):
    """Breaks seen: the INVALID arm dropped from the dispatch (a bad af.json fell into
    the `not in … phase` refusal); the None arm reworded without `graduating`."""
    root, _x = brownfield(tmp_path)
    assert init.run_init(root) == 0
    before = snapshot(root)
    with pytest.raises(RuntimeError, match="not in the discovery or graduating phase — nothing "
                                           "to graduate or finish; af init wrote nothing"):
        init.run_init(root, graduate=True)
    assert snapshot(root) == before
    for body in ('{"phase": "beta"}\n', '{"phase": "discovery",}\n'):
        write(root, "product/af.json", body)
        before = snapshot(root)
        with pytest.raises(RuntimeError, match="unparseable or carries an unknown phase"):
            init.run_init(root, graduate=True)
        assert snapshot(root) == before, body


def status_header_graduating(tmp_path, capsys, monkeypatch):
    """Break seen: build_status dispatching every non-None phase to the discovery render."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog"),
                                "product/af.json": GRADUATING})
    text = "\n".join(dashboard(root, monkeypatch))
    assert " — GRADUATING phase" in text.splitlines()[0]
    assert "DISCOVERY" not in text and "Graduate when ready" not in text


@rows(opens_graduating, mode_survives_beside_phase, checks_treat_graduating_as_formal,
      budgets_run_while_graduating, gate_validates_graduating,
      graduate_refused_outside_both_phases, status_header_graduating)
def test_graduate_opens_phase(tmp_path, capsys, monkeypatch, row):
    row(tmp_path, capsys, monkeypatch)


# ---------------------------------------------------------------- R2


def refused_without_flag_before_reading_stdin(tmp_path, monkeypatch, capsys, opened):
    """Breaks seen: the phase check placed after _load_doc (the body's `invalid JSON` won
    the refusal and stdin was consumed); the message without the finish command."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog"),
                                "product/af.json": GRADUATING})
    before = snapshot(root)
    rc, err, stdin = spec_new(root, monkeypatch, capsys, "{not json")
    assert (rc, err) == (1, NEW_REFUSED)
    assert err.startswith("af spec: graduating phase — new specs wait") \
        and "hardening queue" in err and FINISH_LINE in err
    assert stdin.tell() == 0 and snapshot(root) == before


def harvest_mints_while_graduating(tmp_path, monkeypatch, capsys, opened):
    """Break seen: the `and not args.harvest` clause dropped — the flag minted nothing."""
    root = mini_repo(tmp_path, {"product/features/F-001.md": feature("F-001", "backlog"),
                                "product/af.json": GRADUATING})
    rc, err, _ = spec_new(root, monkeypatch, capsys, json.dumps(HANDOFF), "--harvest")
    assert (rc, err) == (0, "")
    assert (root / "product" / "features" / "F-002-observed-thing.md").is_file()


def harvest_refused_outside_graduating(tmp_path, monkeypatch, capsys, opened):
    """Break seen: --harvest licensing a mint in a formal or discovery repo (R2: no phase
    licenses it); both `None` shapes (no af.json, a mode-only one) and discovery named."""
    for i, af in enumerate((None, '{"mode": "visionary"}\n', '{"phase": "discovery"}\n')):
        files = {"product/features/F-001.md": feature("F-001", "backlog")}
        if af is not None:
            files["product/af.json"] = af
        root = mini_repo(tmp_path / str(i), files)
        before = snapshot(root)
        rc, err, stdin = spec_new(root, monkeypatch, capsys, "{not json", "--harvest")
        assert (rc, err) == (1, HARVEST_REFUSED), af
        assert "not graduating" in err and snapshot(root) == before, af
        assert stdin.tell() == 0, af  # the arm runs before _load_doc reads the body


def invalid_af_json_refused(tmp_path, monkeypatch, capsys, opened):
    """Break seen: the INVALID arm dropped — a bad af.json fell through to the formal mint
    (fail-open in the enforcement path), with and without the flag."""
    for i, (af, flags) in enumerate((('{"phase": "beta"}\n', ()), ('{"phase": "beta"}\n', ("--harvest",)),
                                     ('{"phase": "graduating",}\n', ()),
                                     ('{"phase": "graduating",}\n', ("--harvest",)))):
        root = mini_repo(tmp_path / str(i), {"product/features/F-001.md": feature("F-001", "backlog"),
                                             "product/af.json": af})
        before = snapshot(root)
        rc, err, _ = spec_new(root, monkeypatch, capsys, json.dumps(HANDOFF), *flags)
        assert (rc, err) == (1, INVALID_REFUSED), (af, flags)
        assert err.startswith("af spec: product/af.json is unparseable") and snapshot(root) == before


def evolve_unaffected(tmp_path, monkeypatch, capsys, opened):
    """Break seen: the phase check hoisted into run() — a sweep that made evolve refuse too."""
    notes = feature("F-001", "backlog") + "\n## Notes / decisions\n\n- 2026-01-01 seeded\n"
    root = mini_repo(tmp_path, {"product/features/F-001.md": notes, "product/af.json": GRADUATING})
    monkeypatch.chdir(root)
    args = cli.build_parser().parse_args(["spec", "evolve", "F-001", "--discovered", "a finding"])
    assert specgen.run(args) == 0
    text = (root / "product" / "features" / "F-001.md").read_text(encoding="utf-8")
    assert re.search(r"^- \d{4}-\d{2}-\d{2} \[Discovered\] a finding$", text, re.M)


def spec_new_refusal_through_the_binary(tmp_path, monkeypatch, capsys, opened):
    """Black-box: exit 1, the refusal on stderr, stdout empty, the features dir untouched."""
    root = graduating(opened, tmp_path, {})
    before = snapshot(root / "product" / "features")
    p = subprocess.run([sys.executable, str(root / "bin" / "af"), "spec", "new", "--json", "-"],
                       cwd=root, capture_output=True, text=True, timeout=120, input="{}")
    assert (p.returncode, p.stdout, p.stderr) == (1, "", NEW_REFUSED)
    assert snapshot(root / "product" / "features") == before


@rows(refused_without_flag_before_reading_stdin, harvest_mints_while_graduating,
      harvest_refused_outside_graduating, invalid_af_json_refused, evolve_unaffected,
      spec_new_refusal_through_the_binary)
def test_spec_new_refused_while_graduating(tmp_path, monkeypatch, capsys, opened, row):
    row(tmp_path, monkeypatch, capsys, opened)


# ---------------------------------------------------------------- R3


@pytest.fixture(scope="module")
def opened(tmp_path_factory):
    """One discovery repo opened into the graduating phase; rows copy it, never mutate it."""
    root = discovery(tmp_path_factory.mktemp("opened"), test_cmd=TEST, setup_cmd=SETUP)
    commit_all(root, "prototype")
    assert init.run_init(root, graduate=True) == 0
    return root


def graduating(opened, tmp_path, features):
    """A copy of the opened repo with the row's feature files (and their owned files)."""
    root = tmp_path / "g"
    shutil.copytree(opened, root, symlinks=True)
    for rel, text in features.items():
        write(root, rel, text)
    return root


def refused(root, exact):
    """The finish refuses with exactly `exact` and writes nothing — the formal steps all
    skip on these fixtures, so the whole tree is the oracle (a swapped `upgrade=True`
    would stage .new files and a dropped `mode` key would vanish)."""
    before = snapshot(root)
    with pytest.raises(RuntimeError) as e:
        init.run_init(root, graduate=True)
    assert str(e.value) == exact
    assert af_json(root)["phase"] == "graduating" and graduated_lines(root) == []
    assert snapshot(root) == before


def refused_while_starter_open(tmp_path, opened, capsys, monkeypatch):
    """Break seen: the starter filtered out of the open list (the dashboard and the
    finish then disagree); open IDs in ID order instead of path order (the subdirectory
    file sorts after F-003 by path, before it by ID)."""
    root = graduating(opened, tmp_path, {"product/features/F-003-y.md": feature("F-003", "backlog"),
              "product/features/sub/F-002-x.md": feature("F-002", "backlog")})
    refused(root, "graduation unfinished — not shipped or retired: F-001 (backlog), "
                  "F-003 (backlog), F-002 (backlog)" + REFUSAL_TAIL)


def refused_unwatched_only(tmp_path, opened, capsys, monkeypatch):
    """Break seen: the `retro.unwatched` call dropped (a shipped feature with empty
    owns.tests finished); the absent half rendered with its label."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a"),
              **unwatched("F-003", "b")})
    refused(root, "graduation unfinished — unwatched (owns.tests empty): F-003" + REFUSAL_TAIL)


def refused_both_halves(tmp_path, opened, capsys, monkeypatch):
    """Break seen: the halves joined in the wrong order, or without the `; `."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"),
              "product/features/F-002-a.md": feature("F-002", "in-progress", code="[src/a.py]"),
              "src/a.py": "a = 1\n", **unwatched("F-003", "b")})
    refused(root, "graduation unfinished — not shipped or retired: F-002 (in-progress); "
                  "unwatched (owns.tests empty): F-003" + REFUSAL_TAIL)


def unwatched_rendered_sorted(tmp_path, opened, capsys, monkeypatch):
    """Break seen: finish_debt's local sorted() dropped — the message echoed the
    co-owner's order instead of owning its own."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a")})
    monkeypatch.setattr(retro, "unwatched", lambda root: ["F-005", "F-003"])
    refused(root, "graduation unfinished — unwatched (owns.tests empty): F-003, F-005"
                  + REFUSAL_TAIL)


def refused_unparseable_feature(tmp_path, opened, capsys, monkeypatch):
    """Break seen: finish_debt raising through retro's own message (a swappable oracle);
    the path missing from the refusal."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a"),
              "product/features/F-009-bad.md": "---\nid: [\n---\n"})
    with pytest.raises(RuntimeError) as e:
        init.run_init(root, graduate=True)
    assert str(e.value).startswith("graduation unfinished — unparseable: ")
    assert str(root / "product" / "features" / "F-009-bad.md") in str(e.value)
    assert af_json(root) == {"phase": "graduating"} and graduated_lines(root) == []


def finishes_when_phase_is_the_only_key(tmp_path, opened, capsys, monkeypatch):
    """Break seen: the did-line for the removed file lost; two [graduated] lines on a
    rerun path; af.json left behind as `{}`."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a"),
              "product/features/F-004-c.md": feature("F-004", "retired")})
    capsys.readouterr()
    assert init.run_init(root, graduate=True) == 0
    got = capsys.readouterr().out
    assert af_json(root) is None and init.read_phase(root) is None
    assert got.index("did: product/af.json (phase dropped — file removed, no keys left)") \
        < got.index("did: product/decisions/LOG.md (+1 [graduated] line)")
    assert len(graduated_lines(root)) == 1
    assert "graduation unfinished" not in got


def finishes_keeping_mode_then_rerun_refused(tmp_path, opened, capsys, monkeypatch):
    """Break seen: the finish unlinking af.json with a mode key still in it; the
    now-formal `{"mode": …}` shape read as graduating on a rerun."""
    root = discovery(tmp_path / "m", mode="visionary")
    commit_all(root, "prototype")
    assert init.run_init(root, graduate=True) == 0
    assert af_json(root) == {"mode": "visionary", "phase": "graduating"}
    write(root, STARTER, feature("F-001", "retired"))
    for rel, text in shipped("F-002", "a").items():
        write(root, rel, text)
    capsys.readouterr()
    assert init.run_init(root, graduate=True) == 0
    got = capsys.readouterr().out
    assert af_json(root) == {"mode": "visionary"} and "did: product/af.json (phase dropped)" in got
    assert len(graduated_lines(root)) == 1
    before = snapshot(root)
    with pytest.raises(RuntimeError, match="not in the discovery or graduating phase"):
        init.run_init(root, graduate=True)
    assert snapshot(root) == before


def red_self_verify_returns_before_the_predicate(tmp_path, opened, capsys, monkeypatch):
    """Break seen: _run_formal's return not propagated — the finish dropped the phase
    over a broken hook wiring."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a")})
    (root / ".githooks" / "pre-commit").write_text("#!/bin/sh\nexit 7\n", encoding="utf-8")
    before = snapshot(root)
    capsys.readouterr()
    assert init.run_init(root, graduate=True) == 1
    got = capsys.readouterr().out
    assert "self-verify: FAIL — pre-commit hook wiring failure (exit 7)" in got
    assert "graduation unfinished" not in got
    assert af_json(root) == {"phase": "graduating"} and graduated_lines(root) == []
    assert snapshot(root) == before


def interrupted_graduation_completes_then_refuses(tmp_path, opened, capsys, monkeypatch):
    """An opening interrupted before its formal steps (no starter, no pre-push): the finish
    completes them, and the re-created starter is what it then refuses by name. Break seen:
    the predicate evaluated before the formal steps — zero feature files passed vacuously."""
    root = graduating(opened, tmp_path, {})
    (root / STARTER).unlink()
    (root / ".githooks" / "pre-push").unlink()
    capsys.readouterr()
    with pytest.raises(RuntimeError) as e:
        init.run_init(root, graduate=True)
    got = capsys.readouterr().out
    assert f"did: {STARTER}" in got and "did: .githooks/pre-push" in got
    assert str(e.value) == ("graduation unfinished — not shipped or retired: F-001 (backlog)"
                            + REFUSAL_TAIL)
    assert (root / STARTER).is_file() and af_json(root) == {"phase": "graduating"}


def dashboard_names_what_the_finish_refuses(tmp_path, opened, capsys, monkeypatch):
    """The joint starter row: one fixture, one predicate — the hardened line's open list and
    the refusal name the same debt. Break seen: the dashboard filtering the starter out
    of M and open while the finish refused on it (`open 0` beside a refusal)."""
    bare = graduating(opened, tmp_path / "bare", {})
    assert dashboard(bare, monkeypatch)[1] == "hardened 0 of 0 · open 1: F-001 (backlog)"
    root = graduating(opened, tmp_path, shipped("F-002", "a"))
    assert dashboard(root, monkeypatch)[1] == "hardened 1 of 1 · open 1: F-001 (backlog)"
    refused(root, "graduation unfinished — not shipped or retired: F-001 (backlog)" + REFUSAL_TAIL)


def check_refs_guards_both_sides(tmp_path, opened, capsys, monkeypatch):
    """The dependency the finish's `unwatched` rests on, asserted on both sides: a shipped
    feature whose owns.tests names a missing file is red at the wall (so the finish never
    meets a shipped feature that is watched in name only), while a backlog feature naming
    the test file its hardening plan will create passes the wall and the gate (so the
    harvest's mint commit lands). Break seen: check_refs widened to backlog."""
    root = graduating(opened, tmp_path, {STARTER: feature("F-001", "retired"),
                                         "src/a.py": "a = 1\n"})
    git(root, "add", "-A")
    git(root, "commit", "-qm", "prototype source", "--no-verify")
    write(root, "product/features/F-002-a.md",
          feature("F-002", "shipped", code="[src/a.py]", tests="[tests/test_missing.py]"))
    fnds, _ = checks.run_checks(root, mode="fast")
    assert [f.message for f in fnds if f.check == "refs"] \
        == ["F-002: owns.tests glob 'tests/test_missing.py' matches no existing file"]
    # the mint commit carries only the feature file; its owns.tests names the file the
    # hardening plan will create
    write(root, "product/features/F-002-a.md",
          feature("F-002", "backlog", code="[src/a.py]", tests="[tests/test_a.py]"))
    assert [f for f in checks.run_checks(root, mode="fast")[0] if f.check == "refs"] == []
    git(root, "add", "-A")
    git(root, "commit", "-qm", "harvest: mint F-002", "--no-verify")
    assert gate.run_gate(root, "HEAD^...HEAD") == []


def refusal_through_the_binary(tmp_path, opened, capsys, monkeypatch):
    """Black-box: exit 1, the refusal on stderr behind `error:`, stdout only the formal
    steps and the self-verify relay. Break seen: the refusal printed on stdout."""
    root = graduating(opened, tmp_path, {"product/features/F-002-x.md": feature("F-002", "backlog")})
    p = run_af(root, "init", "--graduate")
    assert p.returncode == 1, (p.stdout, p.stderr)
    assert "error: graduation unfinished — not shipped or retired: F-001 (backlog), " \
           "F-002 (backlog)" in p.stderr and "Traceback" not in p.stderr
    assert "graduation unfinished" not in p.stdout
    assert p.stdout.splitlines() and all(
        ln.startswith(("did:", "skip:", "note:", "todo:", "hint:", "af check:"))
        for ln in p.stdout.splitlines() if ln.strip()), p.stdout
    assert af_json(root) == {"phase": "graduating"}


@rows(refused_while_starter_open, refused_unwatched_only, refused_both_halves,
      unwatched_rendered_sorted, refused_unparseable_feature,
      finishes_when_phase_is_the_only_key, finishes_keeping_mode_then_rerun_refused,
      red_self_verify_returns_before_the_predicate, interrupted_graduation_completes_then_refuses,
      dashboard_names_what_the_finish_refuses, check_refs_guards_both_sides,
      refusal_through_the_binary)
def test_graduate_finish(tmp_path, opened, capsys, monkeypatch, row):
    row(tmp_path, opened, capsys, monkeypatch)


# ---------------------------------------------------------------- R4


def hardening_repo(tmp_path, files):
    """A committed graduating repo whose formal lines (queue:, checks:, hooks:) all render."""
    root = mini_repo(tmp_path, {"product/af.json": GRADUATING, "BACKLOG.md": init.BACKLOG_SKEL,
                                **files})
    git(root, "init", "-q", "-b", "main")
    commit_all(root, "graduating")
    return root


def renders_debt_then_formal_lines_then_finish(tmp_path, monkeypatch, capsys):
    """Breaks seen: M counting the starter; the starter omitted from open; `retired` listed
    as open; unwatched before open_ ; the finish line missing."""
    root = hardening_repo(tmp_path, {STARTER: feature("F-001", "backlog"), **shipped("F-002", "a"),
                                     **unwatched("F-003", "b"),
                                     "product/features/F-004-c.md": feature("F-004", "in-progress"),
                                     "product/features/F-005-d.md": feature("F-005", "retired")})
    lines = dashboard(root, monkeypatch)
    assert lines[0].endswith(" — GRADUATING phase")
    assert lines[1] == ("hardened 1 of 4 · open 3: F-001 (backlog), F-004 (in-progress), "
                        "F-003 (shipped, unwatched)")
    assert any(ln.startswith("queue") for ln in lines) and any(ln.startswith("checks:") for ln in lines)
    assert lines[-1] == FINISH_LINE
    text = "\n".join(lines)
    assert "DISCOVERY" not in text and "Graduate when ready" not in text


def open_zero_when_all_hardened(tmp_path, monkeypatch, capsys):
    """Break seen: a trailing `: ` rendered with an empty list."""
    root = hardening_repo(tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a"),
                                     **shipped("F-003", "b")})
    assert dashboard(root, monkeypatch)[1] == "hardened 2 of 2 · open 0"


def blocked_renders_in_the_superset(tmp_path, monkeypatch, capsys):
    """Break seen: a second render function without the formal lines — a hardening
    feature's blocked: hidden."""
    f4 = feature("F-004", "in-progress").replace("status: in-progress\n",
                                                 'status: in-progress\nblocked: "which api"\n', 1)
    root = hardening_repo(tmp_path, {STARTER: feature("F-001", "retired"), **shipped("F-002", "a"),
                                     "product/features/F-004-c.md": f4})
    lines = dashboard(root, monkeypatch)
    assert lines[1] == "hardened 1 of 2 · open 1: F-004 (in-progress)"
    assert lines[2:4] == ["blocked (1):", "  F-004: which api"]


def every_open_id_on_one_line(tmp_path, monkeypatch, capsys):
    """Break seen: the open list capped at three with a `+N more` tail — a debt list that
    elides is a dashboard that lies by omission."""
    ids = [f"F-{i:03d}" for i in range(1, checks.MAX_FEATURES + 1)]
    root = hardening_repo(tmp_path, {f"product/features/{fid}.md": feature(fid, "backlog") for fid in ids})
    assert dashboard(root, monkeypatch)[1] == (
        f"hardened 0 of {len(ids)} · open {len(ids)}: " + ", ".join(f"{fid} (backlog)" for fid in ids))


def finish_line_last_verbose_or_not(tmp_path, monkeypatch, capsys):
    """Break seen: the finish line appended before the verbose features/prs blocks."""
    root = hardening_repo(tmp_path, {STARTER: feature("F-001", "backlog"), **shipped("F-002", "a")})
    for verbose in (False, True):
        lines = dashboard(root, monkeypatch, verbose=verbose)
        assert lines[-1] == FINISH_LINE, verbose
        assert any(ln.startswith("features (") for ln in lines) is verbose


def unparseable_feature_degrades_nothing(tmp_path, monkeypatch, capsys):
    """Break seen: the hardened-line insertion raising through retro's parse error — the
    whole dashboard replaced by `status: degraded`."""
    root = hardening_repo(tmp_path, {STARTER: feature("F-001", "backlog"), **shipped("F-002", "a"),
                                     "product/features/F-009-bad.md": "---\nid: [\n---\n"})
    monkeypatch.setattr(status, "_gh_prs", lambda root: [])
    monkeypatch.chdir(root)
    capsys.readouterr()
    assert cli.main(["status"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "hardened — unparseable feature file(s), see unparseable below"
    at = lines.index("unparseable (1):")
    assert lines[at + 1].startswith("  product/features/F-009-bad.md: ")
    assert lines[-1] == FINISH_LINE and "status: degraded" not in "\n".join(lines)


def formal_and_invalid_renders_untouched(tmp_path, monkeypatch, capsys):
    """Break seen: the two graduating guards in build_status loosened to `!= "discovery"`,
    so every formal and INVALID dashboard grew a hardened line and a finish line."""
    for i, af in enumerate(('{"mode": "visionary"}\n', '{"phase": "beta"}\n')):
        root = mini_repo(tmp_path / str(i), {STARTER: feature("F-001", "backlog"),
                                             **shipped("F-002", "a"), "product/af.json": af})
        lines = dashboard(root, monkeypatch)
        assert not any(ln.startswith("hardened") for ln in lines), af
        assert lines[-1] != FINISH_LINE and "GRADUATING" not in lines[0], af
    assert " — phase: INVALID af.json" in lines[0]


@rows(renders_debt_then_formal_lines_then_finish, open_zero_when_all_hardened,
      blocked_renders_in_the_superset, every_open_id_on_one_line, finish_line_last_verbose_or_not,
      unparseable_feature_degrades_nothing, formal_and_invalid_renders_untouched)
def test_status_graduating(tmp_path, monkeypatch, capsys, row):
    row(tmp_path, monkeypatch, capsys)
