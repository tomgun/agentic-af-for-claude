"""F-009 R1-R5: the /af:plan surfaces. Every node here is a labeled content
TRIPWIRE (the F-008 C6 pattern): it pins that the instructions exist and stay
— never that a session obeys them. The activation checkpoint proves the
surfaces fire; the verifier and human merge own whether a real synthesis
followed the rule. Real-repo budget assertions are DELTAS, never a global
== [] (F-007 C10 precedent)."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks  # noqa: E402

ROUTER = (REPO / "commands" / "plan.md").read_text(encoding="utf-8")
SKILL = (REPO / "skills" / "planning" / "SKILL.md").read_text(encoding="utf-8")
CRITIC = (REPO / "agents" / "critic.md").read_text(encoding="utf-8")
ADVOCATE = (REPO / "agents" / "advocate.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_plan_saved_before_review():
    # R1: the router orders save BEFORE panel spawn, and the skill's template
    # carries the four required sections. Ordering is asserted on the router
    # TEXT — that a session actually saves first is checkpoint + verifier
    # territory, not pytest's.
    r = ws(ROUTER)
    save_at = r.index("SAVE the draft plan to product/plans/ BEFORE spawning")
    spawn_at = r.index("Spawn the critic and advocate subagents IN PARALLEL")
    assert save_at < spawn_at
    assert "product/plans/F-NNN-plan.md" in r
    assert "NFR-NNN-plan.md" in r  # C4: NFR plan filename pinned
    s = ws(SKILL)
    assert "SAVE BEFORE REVIEW" in s
    for section in ("## Goal", "## Scope", "## Design", "## Tests",
                    "## Commits", "## Review"):
        assert section in s, section


def test_panel_fresh_context_inputs():
    # R2: both agent definitions exist with the exact five-input contract and
    # the C8 honest label; the router instructs parallel + fresh. Actual
    # fresh-parallel spawning is activation-checkpoint evidence.
    for name, text in (("critic", CRITIC), ("advocate", ADVOCATE)):
        assert text.strip(), name
        assert re.search(rf"^name: {name}$", text, re.M), name
        assert re.search(r"^tools: Read, Grep, Glob$", text, re.M), name  # C3
        t = ws(text)
        for needle in ("the plan", "the feature file", "product/VISION.md",
                       "docs/ANTIPATTERNS.md",
                       "docs/ARCHITECTURE_PRINCIPLES.md"):
            assert needle in t, (name, needle)
        assert "self-enforced discipline" in t, name  # C8 honest label
        assert "verdict:" in t, name
    c = ws(CRITIC)
    assert "C1..Cn" in c
    assert "blocker | major | minor" in c
    assert "suggested fix:" in c  # findings != fixes, separately labeled
    a = ws(ADVOCATE)
    assert "A1..An" in a
    assert "PROTECT SET" in a
    r = ws(ROUTER)
    assert "IN PARALLEL" in r
    assert "fresh context" in r
    assert "exactly five inputs" in r


def test_synthesis_rule():
    # R3: THE pinned canonical string (A5 — one phrasing, one pin, here only;
    # other surfaces paraphrase). Whether a real synthesis followed it is
    # verifier + human territory.
    s = ws(SKILL)
    assert ("accept findings, judge fixes, preserve intent — every accepted "
            "fix states what it replaces or defers") in s
    assert "covering EVERY finding" in s  # dispositions for all, none dropped


def test_review_section_and_round_cap():
    # R4: the ## Review contract — table header, inline per-reviewer verdicts,
    # the pinned round-2 re-spawn contract (C1), the cap, and the concrete
    # escalation (C9). Round-cap compliance in real plans is verifier-owned.
    s = ws(SKILL)
    assert "| # | Finding (severity) | Disposition |" in s
    assert "per-reviewer verdicts recorded inline" in s  # C5
    assert "max 2 rounds" in s.lower()
    assert "never a round 3" in s
    assert "Re-spawn the reviewers as fresh instances" in s  # C1
    assert "verify the round-1 dispositions" in s  # C1
    assert "reject/no still standing after round 2" in s  # C9
    assert "no planner override" in s  # C9
    assert re.search(r"blocker or contested finding", s)  # round-2 trigger


def test_optional_panel_personas():
    # R5: --panel documented in the router, default panel stated, persona
    # contract pinned in the skill (C2 — the runtime half is best-effort
    # until first real use, labeled in docs/workflow.md, never claimed here).
    r = ws(ROUTER)
    assert "--panel <personas>" in r
    assert "alongside critic + advocate" in r
    assert "never replacing them" in r
    s = ws(SKILL)
    assert "P1..Pn" in s  # C2: persona numbering + same table
    assert "one-line persona lens" in s

    # budget DELTAS on the real repo: no budgets finding names commands /
    # skills / CLAUDE.md / LOC (post-commit-1 counts: 3/12 commands, 2/8
    # skills; agents are censused above with NO cap — none exists in CI and
    # none is invented, F-007 C7 precedent).
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "plan.md").is_file()
    assert (REPO / "skills" / "planning" / "SKILL.md").is_file()
