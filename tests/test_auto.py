"""F-013 R1-R2: the /af:auto local-mode surfaces. Every node is a labeled
content TRIPWIRE (the F-009/F-012 pattern): it pins that the instructions
exist and stay — never that a session obeys them. /af:auto ships no new
backend module; firing is the ACTIVATION CHECKPOINT's job (scenarios (i) and
(ii)), content truth is the auto-reviewer's + the human merge review. This
file covers R1/R2 only (`commands/auto.md` + `agents/auto-reviewer.md`) —
R3/R4 (`.github/workflows/auto.yml`) land in a later commit that also
extends the never-merges grep to that third file; it does not exist yet, so
it is deliberately not checked here (honest label, not an oversight)."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks  # noqa: E402

ROUTER = (REPO / "commands" / "auto.md").read_text(encoding="utf-8")
REVIEWER = (REPO / "agents" / "auto-reviewer.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_local_queue_loop():
    # R1: `af backlog next` drives the loop; step order preserved (index
    # compare, the F-009/F-012 pattern): blocked-check before spec-check
    # before /af:plan before /af:build before /af:done; the PR-open point
    # pinned at "first content commit"; STOP present at every step;
    # /af:plan, /af:build, /af:done invoked UNMODIFIED (no re-description of
    # their internal mechanics — e.g. the implementer-spawn phrasing that
    # belongs to /af:build's own router, never restated here).
    r = ws(ROUTER)
    assert "af backlog next" in r

    blocked_at = r.index("`blocked` is not null")
    spec_at = r.index("Spec-check: `requirements` is a non-empty list")
    plan_at = r.index("`/af:plan <id>`")
    build_at = r.index("`/af:build <id>`")
    done_at = r.index("`/af:done <id>`")
    assert blocked_at < spec_at < plan_at < build_at < done_at

    assert "first content commit" in r

    # STOP present at every one of the six loop steps
    assert "STOP, relay the backend's message verbatim, done" in r  # step 1
    assert r.count("STOP THE RUN") >= 5  # steps 2-6

    # /af:plan, /af:build, /af:done invoked unmodified — no restatement of
    # the implementing skill's own internal implementer-spawn mechanic
    assert "spawn a fresh implementer" not in r
    assert "Load the `implementing` skill" not in r  # that's /af:build's own
    assert "the `implementing` skill, unmodified" in r
    assert "the `completing` skill, unmodified" in r
    assert "the `planning` skill, unmodified" in r

    # C1: agents/auto-reviewer.md exists with the pinned frontmatter and the
    # verdict grammar (same round-trip-style existence check
    # test_done_command.py uses for agents/verifier.md)
    assert re.search(r"^name: auto-reviewer$", REVIEWER, re.M)
    assert re.search(r"^tools: Read, Grep, Glob, Bash$", REVIEWER, re.M)
    rv = ws(REVIEWER)
    assert "verdict: approve | reject" in rv
    assert "Fresh context" in rv

    # the substitution is named explicitly at both the step-5 and step-6
    # commit points, and the plan-file-commit exemption is stated so a
    # reader can't mistake it for a gap
    assert "**Autonomous commit approval** (see subsection below" in r
    assert ("The shipped-flip commit ALSO goes through autonomous commit "
            "approval (the `auto-reviewer` subagent, same as step 5)") in r
    assert ("needs NO additional `auto-reviewer` pass at either the step-5 "
            "or the step-6 commit point") in r

    # round-2 C3: the fail-closed default line, present verbatim
    assert ("/af:auto treats ANYTHING other than a literal `verdict: "
            "approve` line — a crash, a timeout, truncated or malformed "
            "output, or a missing verdict line entirely — as `reject`") in r


def test_skips_blocked_human_merges():
    # R2: blocked-check ordered first (before spec-check); "skip, surfaced,
    # STOP THE RUN" present for the blocked case; the human-merges summary
    # line present. `gh pr merge` (and `--auto`/`--admin` merge flags)
    # absent from commands/auto.md AND agents/auto-reviewer.md — the two
    # files this commit creates; .github/workflows/auto.yml gets the same
    # grep extended to it in the commit that creates that file.
    r = ws(ROUTER)
    blocked_at = r.index("`blocked` is not null")
    spec_at = r.index("Spec-check: `requirements` is a non-empty list")
    assert blocked_at < spec_at
    assert ("`blocked` is not null → skip, surfaced: print `id` and the "
            "`blocked` text verbatim to the run report, skip, surfaced, "
            "STOP THE RUN") in r
    assert "human review + merge next" in r

    for name, text in (("commands/auto.md", ROUTER),
                        ("agents/auto-reviewer.md", REVIEWER)):
        assert "gh pr merge" not in text, name
        assert "--auto" not in text, name
        assert "--admin" not in text, name

    assert "never merges a PR" in r
    assert "never merge a pull request" in ws(REVIEWER)

    # budget deltas (F-011/F-012 precedent, never exact global counts):
    # commands/auto.md + agents/auto-reviewer.md fall outside the
    # custom-LOC scope (bin/ af_lib/ .githooks/ hooks/); /af:auto is the
    # 7th command against a <=12 budget — under budget, no finding.
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "auto.md").is_file()
    assert (REPO / "agents" / "auto-reviewer.md").is_file()
