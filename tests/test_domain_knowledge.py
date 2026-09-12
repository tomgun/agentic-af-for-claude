"""F-018 R1-R3: docs/domain/ platform knowledge and its wiring altitudes —
the seeded platform docs (R1), the reviewer loading rules in
critic/advocate/verifier (R2), and the planning skill's JIT-fallback and
staleness mechanics (R3) — plus labeled extra guards for the directory-wide
doc shape and the input-budget exception. Every node is a labeled content
TRIPWIRE (the F-016/F-017/F-019 pattern): file, frontmatter, and substring
presence only — structural, never prose-quality grading. Content quality and
currency are human PR-review territory; whether a panel actually LOADS a
matched doc, a JIT pass actually RUNS bounded, or a reviewer actually CITES
a doc's concern is R4-checkpoint + verifier + human territory, not pytest's
— existence is never activation."""
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DOMAIN = REPO / "docs" / "domain"

# The closed seed list — exact basenames pinned by R1's must (human decision
# 2026-09-12: all six platforms from the original ask, not "at least two").
SEEDS = (
    "web-app.md",
    "mobile-app.md",
    "3d-multiplayer-game.md",
    "audio-application.md",
    "batch-job.md",
    "server-software.md",
)

# Pinned per-doc template (plan, Design 1): generation-metadata frontmatter
# keys, exactly these six ## headings, and the 10240-byte cap (F-017's
# precedent for a conditionally-loaded input; raising it is a logged
# deviation, never silent).
FRONTMATTER_KEYS = ("platform:", "generated:", "model:", "sources:")
HEADINGS = (
    "## Correctness",
    "## Performance targets",
    "## Security",
    "## Testing",
    "## Anti-patterns",
    "## Review checklist",
)
BYTE_CAP = 10240


def frontmatter(text):
    """The block between the opening --- pair; empty string when absent."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else ""


def assert_pinned_shape(doc):
    """Shared shape predicate: nonempty, byte cap, the four frontmatter
    keys at line start inside the frontmatter block, all six pinned
    ## headings as whole lines."""
    raw = doc.read_text(encoding="utf-8")
    assert raw.strip(), doc.name
    size = len(raw.encode("utf-8"))
    assert size <= BYTE_CAP, (doc.name, size)
    fm = frontmatter(raw)
    for key in FRONTMATTER_KEYS:
        assert re.search(rf"^{key}", fm, re.M), (doc.name, key)
    for heading in HEADINGS:
        assert re.search(rf"^{re.escape(heading)}$", raw, re.M), (
            doc.name, heading)


def test_seeded_platform_docs_exist():
    # R1: each of the six pinned basenames exists under docs/domain/,
    # nonempty, within the byte cap, carrying the generation-metadata
    # frontmatter and all six pinned headings. Genuinely asserts: the seeds
    # exist with the pinned shape and provenance. Cannot assert: content
    # quality or currency (human PR review owns that).
    for name in SEEDS:
        doc = DOMAIN / name
        assert doc.is_file(), name
        assert_pinned_shape(doc)


def test_all_domain_docs_carry_pinned_shape():
    # Labeled extra guard (round 2 C2; not R-mapped): EVERY docs/domain/*.md
    # — the six seeds and any future JIT doc committed by another feature's
    # plan PR — carries the pinned structural shape. This is what makes the
    # plan's Design-0 claim ("F-018 owns the shape of the directory")
    # enforced rather than asserted: an off-template JIT doc fails pytest
    # from the moment it lands. Genuinely asserts: directory-wide shape.
    # Cannot assert: content quality (human PR review) or that the JIT pass
    # ran bounded (R4 + planner).
    docs = sorted(DOMAIN.glob("*.md"))
    assert docs, "docs/domain/ holds no platform docs"
    for doc in docs:
        assert_pinned_shape(doc)


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_reviewers_document_loading_rule():
    # R2: critic, advocate, and verifier each document the platform-doc
    # loading rule. Critic/advocate carry the pinned spawn-prompt fragment;
    # the verifier carries the self-resolution bullet ("Platform fit:",
    # resolving the `platforms:` field "yourself" — no orchestrator assembly
    # seam to silently break). Genuinely asserts: the rule text is present in
    # all three agent files. Cannot assert: an agent obeys it (R4-checkpoint
    # + verifier + human territory).
    for rel in ("agents/critic.md", "agents/advocate.md"):
        t = ws((REPO / rel).read_text(encoding="utf-8"))
        assert "docs/domain/" in t, rel
        assert "adds `docs/domain/<platform>.md`" in t, rel
    v = ws((REPO / "agents" / "verifier.md").read_text(encoding="utf-8"))
    assert "Platform fit:" in v
    assert "yourself" in v
    assert "docs/domain/" in v


def test_planning_skill_documents_jit_and_staleness():
    # R3: skills/planning/SKILL.md documents the JIT fallback rule (bounded
    # research pass, halt-and-escalate fail path, slug confirmation against
    # existing basenames) and the staleness rule (90-day flag from the pinned
    # git command, UNCOMMITTED handling, no tracking apparatus). Genuinely
    # asserts: the rules are documented where the planner reads. Cannot
    # assert: a real plan run executes them (R4's job).
    raw = (REPO / "skills" / "planning" /
           "SKILL.md").read_text(encoding="utf-8")
    assert "### Platform docs (domain knowledge)" in raw
    s = ws(raw)
    for fragment in (
        "BEFORE panel spawn",                                  # JIT ordering
        "never a silent proceed",                              # C4 fail path
        "existing `docs/domain/` basenames",                   # C5 typo guard
        "older than 90 days",                                  # staleness
        "git log -1 --format=%cs -- docs/domain/<slug>.md",    # pinned cmd
        "UNCOMMITTED",                                         # C6 edge
        "Never a tracking file",                               # no apparatus
    ):
        assert fragment in s, fragment


def test_input_budget_exception_documented():
    # Labeled extra guard (not R-mapped; F-016's labeled-extra precedent):
    # docs/ARCHITECTURE_PRINCIPLES.md carries the C1 amendment — platform
    # docs named as the gated exception to the five-input budget — without
    # dropping the "never stack" rule or violating the doc's own 8192-byte
    # always-on cap. Cannot assert: reviewers reason from it.
    doc = REPO / "docs" / "ARCHITECTURE_PRINCIPLES.md"
    raw = doc.read_text(encoding="utf-8")
    assert len(raw.encode("utf-8")) <= 8192, len(raw.encode("utf-8"))
    s = ws(raw)
    assert "gated exception" in s
    assert "never stack" in s
