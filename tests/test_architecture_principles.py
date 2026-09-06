"""F-016 R1-R3: docs/ARCHITECTURE_PRINCIPLES.md and its two wiring altitudes.
Every node is a labeled content TRIPWIRE (the F-008 C6 pattern): substring
presence only — structural, never prose-quality grading. Rule fidelity beyond
the pins, and whether planner or panel actually APPLY the principles, are
verifier + human + R4-checkpoint territory, not pytest's.

All three nodes land in one commit with the surfaces they assert (plan,
re-planned Commits 2026-08-31): `af check --all` runs every non-manual
requirement test of an in-progress feature, so a staged landing reds the wall."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOC = REPO / "docs" / "ARCHITECTURE_PRINCIPLES.md"

# The closed list of eight — pinned exact heading text (plan, Design 1).
HEADINGS = (
    "## Coupling and cohesion",
    "## Feature over layer",
    "## Deep modules, narrow interfaces",
    "## Isolate the volatile",
    "## Optimize for deletion",
    "## Tactical vs. strategic",
    "## Design it twice",
    "## General-purpose vs. special-purpose",
)

# Two pinned rule substrings per section, drawn from F-016's Notes — each must
# appear UNDER its own heading, not merely anywhere in the file.
PINS = {
    "## Coupling and cohesion": ("what else would break", "10 imports"),
    "## Feature over layer": ("change together live together",
                              "four-plus files"),
    "## Deep modules, narrow interfaces": ("Write the interface first",
                                           "pass-through"),
    "## Isolate the volatile": ("one boundary module per vendor",
                                "vendor types leak"),
    "## Optimize for deletion": ("deletion drill", "never on each other"),
    "## Tactical vs. strategic": ("no alarm ever fires",
                                  "slightly better than found"),
    "## Design it twice": ("two genuinely different",
                           "not their implementations"),
    "## General-purpose vs. special-purpose": ("one caller's special case",
                                               "up into the caller"),
}


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def sections(text):
    """Map each ## heading line to the body text before the next ## heading."""
    parts = re.split(r"^(## .+)$", text, flags=re.M)
    return {parts[i].strip(): parts[i + 1]
            for i in range(1, len(parts) - 1, 2)}


def test_doc_covers_eight_concepts():
    # R1: the doc exists, is nonempty, stays inside the 8192-byte always-on
    # ceiling (plan round-1 C4/A3 — token-economics budget for a fifth panel
    # input), carries all eight pinned headings, and pairs each heading with
    # two pinned rule substrings from F-016's Notes, scoped per section.
    assert DOC.is_file()
    raw = DOC.read_text(encoding="utf-8")
    assert raw.strip()
    assert len(raw.encode("utf-8")) <= 8192, len(raw.encode("utf-8"))
    body = sections(raw)
    for heading in HEADINGS:
        assert heading in body, heading
        section = ws(body[heading])
        for pin in PINS[heading]:
            assert pin in section, (heading, pin)


def test_five_input_wording_consistent():
    # R2: the review-time altitude — all four wiring surfaces name the doc as
    # the fifth required panel input and say "five inputs", with no stray
    # four-input wording left. Whether a real panel spawn actually passes five
    # inputs is R4-checkpoint + verifier territory, never pytest's.
    for rel in ("agents/critic.md", "agents/advocate.md", "commands/plan.md",
                "docs/workflow.md"):
        text = ws((REPO / rel).read_text(encoding="utf-8"))
        assert "docs/ARCHITECTURE_PRINCIPLES.md" in text, rel
        assert "five inputs" in text, rel
        assert "four inputs" not in text, rel
        assert "four-input" not in text, rel
    # Labeled extra (plan round-1 C5): agents/verifier.md's one-word analogy
    # ("the critic's five-input rule") stays consistent — a repo-prose
    # consistency check ONLY, explicitly not a claim about F-011's verifier
    # behavior.
    v = ws((REPO / "agents" / "verifier.md").read_text(encoding="utf-8"))
    assert "four-input" not in v


# The eight pinned concept keywords for R3's standing-instruction lines, in
# doc order (plan, Design 3c — fixed at plan time so build improvises nothing).
KEYWORDS = ("cohesion", "Feature over layer", "Deep modules", "volatile",
            "deletion", "Tactical", "twice", "special-purpose")


def test_planning_skill_carries_instructions():
    # R3: the write-time altitude — skills/planning/SKILL.md carries the
    # standing-instructions subsection: eight lines, one per concept, each
    # pairing its pinned keyword with the doc path, the three Notes-paired
    # self-report habits riding the first three (doc order: coupling/cohesion,
    # feature-vs-layer, deep modules). Plus round-1 C2: no stray four-input
    # wording anywhere in the skill. Honest label: pytest cannot assert the
    # planner APPLIES the instructions — that is R4 plus verifier/human review.
    raw = (REPO / "skills" / "planning" /
           "SKILL.md").read_text(encoding="utf-8")
    heading = "### Architecture-time standing instructions"
    assert heading in raw
    tail = raw.split(heading, 1)[1]
    # the subsection ends at the next heading or numbered sequence step
    tail = re.split(r"\n\s*#{1,3} |\n\d+\. ", tail)[0]
    items = [ws(item) for item in re.split(r"\n\s*- ", tail)[1:]]
    assert len(items) == 8, len(items)
    for i, (keyword, item) in enumerate(zip(KEYWORDS, items)):
        assert keyword in item, keyword
        assert "docs/ARCHITECTURE_PRINCIPLES.md" in item, keyword
        if i < 3:
            assert "Self-report" in item, keyword
    s = ws(raw)
    assert "four inputs" not in s
    assert "four-input" not in s
