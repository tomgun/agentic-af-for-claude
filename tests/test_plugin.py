"""F-007 R1/R2/R5/R6: plugin packaging. Structural truths a test CAN own
(manifests, cross-consistency, single hook registration, init's settings
write) — activation truths (the plugin loader actually firing hooks, /context
overhead, clone+trust onboarding) are R3/R4/R6 manual checks at /af:done."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, cli, init  # noqa: E402

PLUGIN = REPO / ".claude-plugin" / "plugin.json"
MARKET = REPO / ".claude-plugin" / "marketplace.json"
SETTINGS = REPO / ".claude" / "settings.json"
HOOKS = REPO / "hooks" / "hooks.json"


def _load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_installable_from_repo():
    # R1: both manifests parse and cross-reference — the two-command install
    # (/plugin marketplace add <repo>; /plugin install af@agentic-af) needs
    # nothing beyond this repo.
    plugin, market = _load(PLUGIN), _load(MARKET)
    assert plugin["name"] == "af"
    assert market["name"] == "agentic-af"
    entries = {p["name"]: p for p in market["plugins"]}
    assert set(entries) == {"af"}, "self-referencing marketplace lists exactly this plugin"
    assert entries["af"]["source"] == "./"
    # hooks/hooks.json is auto-loaded by the plugin loader from its default
    # location; a manifest.hooks entry pointing at that same file is now a
    # platform-rejected duplicate declaration ("Duplicate hooks file
    # detected"), so plugin.json must NOT repeat the path (2026-08-29 LOG).
    assert "hooks" not in plugin
    assert (REPO / "hooks" / "hooks.json").is_file()
    # the plugin ships its own checker: /af:init's vendoring source
    assert (REPO / "bin" / "af").is_file()
    assert (REPO / "af_lib" / "init.py").is_file()
    # dogfood settings reference the same identifiers, never a drifted alias
    settings = _load(SETTINGS)
    assert settings["enabledPlugins"] == {f"{plugin['name']}@{market['name']}": True}
    assert set(settings["extraKnownMarketplaces"]) == {market["name"]}


def test_bundle_budgets():
    # R2: the counter CI runs is the single census (no hand-rolled mirror) …
    assert checks.check_budgets(REPO) == []
    # … plus only the deltas it doesn't cover: /af:init is present, and agents
    # are census-reported with NO cap asserted (no agents budget exists in CI;
    # the cap question re-enters when F-009/F-011 land agent files).
    commands = {p.name for p in (REPO / "commands").glob("*.md")}
    assert "init.md" in commands
    agents_dir = REPO / "agents"
    census = sorted(p.name for p in agents_dir.glob("*.md")) if agents_dir.is_dir() else []
    for name in census:  # structural only: nonempty files, no count invented
        assert (agents_dir / name).read_text(encoding="utf-8").strip(), name


def _repo(tmp_path):
    tmp_path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    return tmp_path


def test_init_plugin_reference_and_mode(tmp_path, capsys):
    # R5, behavioral home (test_init.py carries only the self_verify probe).
    root = _repo(tmp_path / "fresh")
    init._plugin_ref(root)
    settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert settings["enabledPlugins"] == {init.PLUGIN_KEY: True}
    assert settings["extraKnownMarketplaces"] == {init.MARKETPLACE: init.GH_SOURCE}
    init._plugin_ref(root)  # idempotent: rerun is a skip, not a rewrite
    assert "skip: plugin reference" in capsys.readouterr().out

    # entry-level merge: sibling entries of BOTH maps survive
    root = _repo(tmp_path / "merge")
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.json").write_text(json.dumps({
        "permissions": {"allow": ["Bash(ls:*)"]},
        "extraKnownMarketplaces": {"other": {"source": "./x"}},
        "enabledPlugins": {"foo@other": True}}), encoding="utf-8")
    init._plugin_ref(root)
    merged = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert merged["permissions"] == {"allow": ["Bash(ls:*)"]}
    assert merged["extraKnownMarketplaces"]["other"] == {"source": "./x"}
    assert merged["enabledPlugins"] == {"foo@other": True, init.PLUGIN_KEY: True}

    # explicit user disable is respected, never flipped back
    root = _repo(tmp_path / "disabled")
    (root / ".claude").mkdir()
    (root / ".claude" / "settings.json").write_text(
        json.dumps({"enabledPlugins": {init.PLUGIN_KEY: False}}), encoding="utf-8")
    init._plugin_ref(root)
    assert "not re-enabling" in capsys.readouterr().out
    after = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert after["enabledPlugins"][init.PLUGIN_KEY] is False
    assert init.MARKETPLACE in after["extraKnownMarketplaces"]

    # unparseable or non-object settings: reported, byte-for-byte untouched
    for name, blob in (("garbage", "{nope"), ("array", "[1, 2]")):
        root = _repo(tmp_path / name)
        (root / ".claude").mkdir()
        (root / ".claude" / "settings.json").write_text(blob, encoding="utf-8")
        init._plugin_ref(root)
        assert "fix by hand" in capsys.readouterr().out
        assert (root / ".claude" / "settings.json").read_text(encoding="utf-8") == blob

    # --mode records the preset in product/af.json; rerun same mode is a skip;
    # an existing wip_limit survives the merge
    root = _repo(tmp_path / "mode")
    init._mode(root, "visionary")
    assert json.loads((root / "product" / "af.json").read_text(encoding="utf-8")) \
        == {"mode": "visionary"}
    init._mode(root, "visionary")
    assert "skip: mode (already visionary)" in capsys.readouterr().out
    (root / "product" / "af.json").write_text(
        '{"wip_limit": 3, "mode": "visionary"}', encoding="utf-8")
    init._mode(root, "autonomous")
    assert json.loads((root / "product" / "af.json").read_text(encoding="utf-8")) \
        == {"wip_limit": 3, "mode": "autonomous"}
    init._mode(root, None)  # no flag -> no write, absent mode IS tech-lead
    assert not (tmp_path / "nomode" / "product" / "af.json").exists()

    # an invalid preset never reaches the filesystem: argparse rejects it
    with pytest.raises(SystemExit):
        cli.build_parser().parse_args(["init", "--mode", "yolo"])


def _hook_commands():
    """(event, command) for every "type": "command" entry of hooks/hooks.json, in file
    order — its length is the hook entry count."""
    declared = []

    def walk(event, node):
        if isinstance(node, dict):
            if node.get("type") == "command":
                declared.append((event, node["command"]))
            for v in node.values():
                walk(event, v)
        elif isinstance(node, list):
            for v in node:
                walk(event, v)
    for event, node in _load(HOOKS)["hooks"].items():
        walk(event, node)
    return declared


def test_dogfood_single_hook_registration():
    # R6: the hooks are declared in exactly one place — the plugin. A hooks
    # block reappearing in settings.json would double-fire both hooks.
    settings = _load(SETTINGS)
    assert "hooks" not in settings
    assert settings["enabledPlugins"].get("af@agentic-af") is True
    declared = [cmd for _, cmd in _hook_commands()]
    assert {c.rsplit("/", 1)[-1] for c in declared} == {"session_start.sh",
                                                        "pretool_guard.sh"}
    for cmd in declared:  # plugin loader copies the tree; scripts resolve via its root
        assert "${CLAUDE_PLUGIN_ROOT}" in cmd, cmd


ROSTER_ROWS = ("Commands", "Agents", "Skills", "Hooks")


def _roster_rows(text):
    """docs/plugin.md's bundle table, row name -> sorted backticked names; the Hooks
    row reads `Event` → `script` pairs."""
    rows = {}
    for line in text.splitlines():
        cells = line.split("|")
        if len(cells) > 2 and cells[1].strip() in ROSTER_ROWS:
            name = cells[1].strip()
            pattern = r"`([^`]+)` → `([^`]+)`" if name == "Hooks" else r"`([^`]+)`"
            rows[name] = sorted(re.findall(pattern, cells[2]))
    return rows


def _repo_roster():
    return {
        "Commands": sorted("/af:" + p.stem for p in (REPO / "commands").glob("*.md")),
        "Agents": sorted(p.stem for p in (REPO / "agents").glob("*.md")),
        "Skills": sorted(p.parent.name for p in (REPO / "skills").glob("*/SKILL.md")),
        "Hooks": sorted((event, cmd.rsplit("/", 1)[-1]) for event, cmd in _hook_commands())}


def _roster_drift(text, repo):
    doc = _roster_rows(text)
    return [f"{row}: doc {doc.get(row)} != repo {repo[row]}"
            for row in ROSTER_ROWS if doc.get(row) != repo[row]]


def test_bundle_roster_derived():
    # R9 (F-002): the bundle table lists names only, each row pinned to the repo —
    # a hand-maintained count would be a second home for what the tree already says
    text = (REPO / "docs" / "plugin.md").read_text(encoding="utf-8")
    repo = _repo_roster()
    assert all(repo.values()), repo  # an empty census would pin an empty row vacuously
    assert _roster_drift(text, repo) == []
    assert not re.search(r"at budget|≤\d", text), "a restated limit is back in docs/plugin.md"
    # a renamed name names its row
    renamed = _roster_drift(text.replace("`critic`", "`critics`", 1), repo)
    assert [d.split(":")[0] for d in renamed] == ["Agents"], renamed
    # a swapped hook event names the Hooks row, though the script set is unchanged
    swapped = _roster_drift(text.replace("`SessionStart` →", "`PostToolUse` →", 1), repo)
    assert [d.split(":")[0] for d in swapped] == ["Hooks"], swapped
    # a row dropped from the table is drift, never a vacuous pass
    dropped = _roster_drift("\n".join(l for l in text.splitlines()
                                      if not l.startswith("| Skills |")), repo)
    assert [d.split(":")[0] for d in dropped] == ["Skills"], dropped
