"""F-009 R1-R5 and F-022 R1-R3: the /af:plan surfaces. Every node here is a
labeled content TRIPWIRE (the F-008 C6 pattern): it pins that the instructions
exist and stay — never that a session obeys them. The activation checkpoint
proves the surfaces fire; the verifier and human merge own whether a real
synthesis followed the rule or a real loop converged honestly. Real-repo
budget assertions are DELTAS, never a global == [] (F-007 C10 precedent)."""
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
BUILD = (REPO / "commands" / "build.md").read_text(encoding="utf-8")
VERIFIER = (REPO / "agents" / "verifier.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def verdict_alternatives(agent_text):
    """The reviewer's verdict vocabulary as the agent file states it."""
    m = re.search(r"`verdict: ([^`]+)`", ws(agent_text))
    assert m, "agent file has no `verdict: …` line"
    return {alt.strip() for alt in m.group(1).split("|")}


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


def test_review_section_contract():
    # F-009 R4: the ## Review contract — table header, inline per-reviewer
    # verdicts, fresh re-spawn each round with prior dispositions audited, the
    # concrete escalation with no planner override, and the blocker/contest
    # trigger. The round cap and convergence test are F-022's (below).
    # Compliance in real plans is verifier-owned.
    s = ws(SKILL)
    assert "| # | Finding (severity) | Disposition |" in s
    assert "per-reviewer verdicts recorded inline" in s  # C5
    assert "Spawn EVERY reviewer fresh" in s
    assert "no planner override" in s  # C9
    assert re.search(r"blocker or contested finding", s)


def test_consensus_loop_contract():
    # F-022 R1: the loop's contract as content — the ordered evaluation, the
    # three-clause convergence test, the audit-round rule, the no-progress
    # stop, the fail-closed panel and the blocker-ruling grammar. The accepting
    # sets are asserted AGAINST the agent files' verdict lines (set equality
    # minus the rejecting token) so a renamed verdict goes red in one place.
    # Cannot assert: that a run evaluates in order, waits for a partial panel
    # or treats a missing verdict as reject — R4's checkpoint + the verifier.
    s = ws(SKILL)
    for pin in ("Evaluated IN THIS ORDER",
                "CONVERGED holds when all three hold",
                "shippable | shippable-once-fixed",
                "yes | qualified yes",
                "no blocker-severity finding is disposed as rejected or deferred",
                "no blocker is open",
                "never the converging round",
                "one fresh audit round follows",
                "no-progress stop",
                "accepted zero new findings",
                "lacking its literal verdict line",
                "counts as reject",
                "Synthesis never starts on a partial panel",
                "new or `upholds`",
                "upholds <ID> (blocker)",
                "withdraws <ID>",
                "silence never closes a blocker",
                "every reviewer reported this round"):
        assert pin in s, pin
    sets = re.search(r"specialist reviewer `([^`]+)`, advocate `([^`]+)`", s)
    assert sets, "accepting sets not stated as `critic…`, advocate `…`"
    critic_accepting = {alt.strip() for alt in sets.group(1).split("|")}
    advocate_accepting = {alt.strip() for alt in sets.group(2).split("|")}
    assert critic_accepting == verdict_alternatives(CRITIC) - {"reject"}
    assert advocate_accepting == verdict_alternatives(ADVOCATE) - {"no"}


# Cap wording the loop replaced; kickoff's "never a round 2" is a different,
# correct rule and deliberately absent, as are r2C1-style finding IDs.
FORBIDDEN_CAP_WORDING = ("max 2 rounds", "never a round 3", "after round 2",
                         "round 2 still", "round 2 runs only",
                         "round 2 — only", "round-2 cap")


def swept_surfaces():
    yield REPO / "CLAUDE.md"
    yield from sorted((REPO / "commands").glob("*.md"))
    yield from sorted((REPO / "skills").rglob("*.md"))
    yield from sorted((REPO / "docs").rglob("*.md"))


def test_round_cap_and_escalation():
    # F-022 R2: --rounds in the router (default 3, ceiling 5, --rounds 1
    # semantics), fresh re-spawn with the audit sentence and r<N> IDs, the
    # cap escalation naming standing IDs, re-entry as a new run — then the
    # sweep: no surface still carries the two-round cap. Cannot assert that a
    # run stops at N or that `--rounds 7` is refused.
    r = ws(ROUTER)
    for pin in ("--rounds N", "default 3", "never more than 5 rounds",
                "integer from 1 to 5", "--rounds 1", "no planner override"):
        assert pin in r, pin
    s = ws(SKILL)
    for pin in ("Spawn EVERY reviewer fresh", "all prior `## Review` rounds",
                "verify the prior rounds' dispositions were honest", "r<N>",
                "r2C1", "never more than 5 rounds",
                "naming the standing finding IDs", "starts a NEW RUN",
                "cap counts rounds within a run"):
        assert pin in s, pin
    for path in swept_surfaces():
        text = ws(path.read_text(encoding="utf-8")).lower()
        for pattern in FORBIDDEN_CAP_WORDING:
            assert pattern not in text, (str(path.relative_to(REPO)), pattern)


def test_review_outcome_line():
    # F-022 R3: the closing outcome line in the skill; /af:build's
    # precondition 3 demands the literal `outcome: converged` (asserted on the
    # whitespace-collapsed paragraph — it wraps) and no longer accepts a bare
    # recorded round; the verifier is told what to check in `## Review`
    # (co-change tripwire). Cannot assert a real refusal or a real verifier
    # note — R4 and /af:done.
    s = ws(SKILL)
    for pin in ("ends with exactly one line", "outcome: converged (round N)",
                "outcome: escalated (round N)"):
        assert pin in s, pin
    b = ws(BUILD)
    pre3 = b[b.index("3. `product/plans/<ID>-plan.md` exists"):b.index("4. Prior work")]
    assert "outcome: converged" in pre3
    assert "no converged plan, no build" in pre3
    assert "at least one round recorded" not in b
    v = ws(VERIFIER)
    for pin in ("outcome: converged", "inline verdicts",
                "every disposition marked `accepted`"):
        assert pin in v, pin


def test_specialists_join_default_panel():
    # R5: the router states that specialist reviewers are the feature's
    # effective lens set, join alongside the default panel and
    # never replace it, and that no flag selects them; the skill seats one
    # specialist per effective lens in the same disposition table. The retired
    # persona flag is absent from both surfaces (the full sweep across
    # CLAUDE.md, commands/, skills/, docs/ is F-023's node). Whether a real
    # run spawns them is F-023's checkpoint, never a pytest claim.
    r = ws(ROUTER)
    assert "Specialist reviewers are the effective set" in r
    assert "one `specialist` per effective lens" in r
    assert "alongside critic + advocate" in r
    assert "never replacing them" in r
    assert "there is no flag" in r
    assert "--panel" not in r
    s = ws(SKILL)
    assert "one `specialist` subagent per effective lens" in s
    assert "`<slug>-1..n`" in s
    assert "same disposition table" in s
    assert "--panel" not in s

    # budget DELTAS on the real repo: no budgets finding names commands /
    # skills / CLAUDE.md / LOC (agents are censused above with NO cap — none
    # exists in CI and none is invented, F-007 C7 precedent).
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "plan.md").is_file()
    assert (REPO / "skills" / "planning" / "SKILL.md").is_file()


def test_planning_reads_catalog_and_starters_from_repo():
    # F-005 R9's per-skill half (D7): the planning skill names the catalog at its
    # repo path and routes a missing starter to a reseed by the plugin's `af init`,
    # never to a copy from the plugin install path. Seen red against the Commit-1
    # text (the `"${CLAUDE_PLUGIN_ROOT}"/docs/lenses/<slug>.md` copy clause and its
    # "until F-005 vendors the starters" cost sentence). The directory-wide sweep
    # is tests/test_init.py::test_no_plugin_root_doc_reads.
    s = ws(SKILL)
    assert "the table in `docs/spec-format.md`" in s
    assert "rerun the plugin's `af init`" in s
    assert not re.search(r'CLAUDE_PLUGIN_ROOT\}?"?/docs', SKILL)
    assert "COPIED from the plugin" not in s and "until F-005 vendors" not in s
