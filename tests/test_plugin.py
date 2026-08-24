"""F-007 R1/R2/R5/R6: plugin packaging. Structural truths a test CAN own
(manifests, cross-consistency, single hook registration, init's settings
write) — activation truths (the plugin loader actually firing hooks, /context
overhead, clone+trust onboarding) are R3/R4/R6 manual checks at /af:done."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks  # noqa: E402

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
    # every path plugin.json names must exist (a moved file breaks loudly)
    hooks_ref = plugin["hooks"]
    assert (REPO / hooks_ref).is_file(), hooks_ref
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


def test_dogfood_single_hook_registration():
    # R6: the 2 hooks are declared in exactly one place — the plugin. A hooks
    # block reappearing in settings.json would double-fire both hooks.
    settings = _load(SETTINGS)
    assert "hooks" not in settings
    assert settings["enabledPlugins"].get("af@agentic-af") is True
    declared = []

    def walk(node):
        if isinstance(node, dict):
            if node.get("type") == "command":
                declared.append(node["command"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(_load(HOOKS))
    assert {c.rsplit("/", 1)[-1] for c in declared} == {"session_start.sh",
                                                        "pretool_guard.sh"}
    for cmd in declared:  # plugin loader copies the tree; scripts resolve via its root
        assert "${CLAUDE_PLUGIN_ROOT}" in cmd, cmd
