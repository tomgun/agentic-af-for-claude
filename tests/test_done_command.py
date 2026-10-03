"""F-011 R1-R5: the /af:done surfaces. Every node is a labeled content
TRIPWIRE (the F-009 pattern): it pins that the instructions exist and stay —
never that a session obeys them. Firing is the activation checkpoint's; the
merge-time verdict/freshness enforcement is F-003's gate (test_gate.py owns
it, not re-claimed here); content truth is the verifier + the human merge.
One deliberate exception: two COMPATIBILITY round-trips through the real
F-003 parser (plan C1/C7) — "the format the verifier writes is the format
the gate reads" is a testable claim, not a behavioral one. Real-repo budget
assertions are DELTAS, never a global == [] (F-007 C10)."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from af_lib import checks, gate, init  # noqa: E402
from tests.test_checks import feature  # noqa: E402
from tests.test_gate import OWNED, OWNED_FILES, branch, gated, grepo, snap  # noqa: E402
from tests.test_checks import write  # noqa: E402

ROUTER = (REPO / "commands" / "done.md").read_text(encoding="utf-8")
SKILL = (REPO / "skills" / "completing" / "SKILL.md").read_text(encoding="utf-8")
VERIFIER = (REPO / "agents" / "verifier.md").read_text(encoding="utf-8")


def ws(text):
    """Collapse whitespace so line-wrapped pins match; case preserved."""
    return re.sub(r"\s+", " ", text)


def test_runs_check_and_tests_first():
    # R1: checks-first ordering asserted on the router TEXT (index compare,
    # the F-009 save-before-review pattern) — that a session actually runs
    # them first is checkpoint + verifier territory, not pytest's.
    r = ws(ROUTER)
    check_at = r.index("./bin/af check --all --strict")
    spawn_at = r.index("spawn the `verifier` subagent")
    assert check_at < spawn_at
    assert "relay VERBATIM and STOP" in r
    assert "no fix loop" in r
    assert "/af:build" in r  # names the fix loop's real home (F-012 shipped;
    # retro 2026-08-30 corrected this from an "until F-012 ships" future-tense
    # hedge to a plain present-tense fact)
    assert "status is `in-progress`" in r  # precondition: state, not position
    assert "working tree is CLEAN (`git status --porcelain` empty)" in r
    s = ws(SKILL)
    assert s.index("af check --all --strict") < s.index("spawn the `verifier`")
    assert "STOP" in s
    assert "status is `in-progress`" in s


def test_verifier_writes_acceptance_review():
    # R2: the agent definition exists with the pinned contract; the session
    # side carries the one-writer rule. Whether a real verifier obeys is
    # checkpoint + human territory.
    assert re.search(r"^name: verifier$", VERIFIER, re.M)
    assert re.search(r"^tools: Read, Grep, Glob, Bash, Edit$", VERIFIER, re.M)
    v = ws(VERIFIER)
    assert "Fresh context" in v
    assert "mismatch by default" in v
    assert "Self-enforced discipline" in v  # honest label on the wide grant
    assert "EXACTLY ONE target" in v  # the single-Edit-target license
    assert "replaced WHOLESALE" in v  # one review per feature, latest wins
    assert "write NOTHING" in v  # abort stance: dirty tree / SHA mismatch
    assert "`git status --porcelain` must be empty" in v
    assert "match|mismatch" in v  # verdict grammar
    assert "reviewed-sha:" in v
    # one-writer rule on both session surfaces
    assert "The session NEVER writes or edits `verdict:` or `reviewed-sha:`" \
        in ws(ROUTER)
    assert "ONLY writer of `verdict:` and `reviewed-sha:`" in ws(SKILL)
    # F-017 co-change (content tripwire): the verifier reviews implementations
    # against docs/CODE_QUALITY.md and cites violated concepts by name; the
    # positional + full assertions live in tests/test_code_quality_doc.py
    # (F-017 owns them).
    assert "docs/CODE_QUALITY.md" in v
    assert "cite any violated concept by name" in v
    # F-019 co-change (content tripwire): the verifier also reviews against
    # docs/SECURITY_PRINCIPLES.md — the Security bullet mirrors the
    # Code-quality bullet's shape, so the pinned phrase appears in BOTH
    # bullets. Positional + full assertions live in
    # tests/test_security_principles.py (F-019 owns them).
    assert "docs/SECURITY_PRINCIPLES.md" in v
    # F-023 co-change: the Feature lenses bullet is the third bullet carrying
    # the pinned phrase (tests/test_lenses.py owns the positional pins).
    assert v.count("cite any violated concept by name") == 3

    # C1 round-trip: the exact example block pinned in the agent file must
    # parse through the REAL gate parser — format drift on either side goes
    # red here, not at the shipped flip's CI run.
    block = re.search(r"```\n(## Acceptance review\n.*?)```", VERIFIER, re.S)
    assert block, "pinned example block missing from agents/verifier.md"
    verdict, sha = gate._review(block.group(1))
    assert verdict == "match"
    assert sha == "3f2a9c1"


def test_refuses_mismatch_or_stale_sha(tmp_path):
    # R3, session half: mismatch and staleness paths pinned as text. The
    # structural half (verdict: match required, reviewed-sha ancestry,
    # two-part freshness) is F-003's gate, enforced at merge and asserted in
    # test_gate.py — these tripwires are NOT that enforcement.
    for name, t in (("router", ws(ROUTER)), ("skill", ws(SKILL))):
        assert "STAYS in-progress" in t, name
        assert "acceptance review (mismatch)" in t, name
        # staleness mechanic: two LITERAL commands, not sentiment (plan C2)
        assert "must still equal the recorded head SHA" in t, name
        assert ("`git status --porcelain` must list exactly ONE path — "
                "the feature file") in t, name
        assert "discard the flip" in t, name
        assert "post-review fixes force a re-run" in t, name
    assert "commit the review as evidence" in ws(SKILL)
    assert "ABORTED → relay its reason verbatim" in ws(ROUTER)  # plan C5

    # C7 round-trip: a committed mismatch review on an in-progress feature is
    # INERT for the gate on a range that doesn't flip it — verified against
    # the real gate, not assumed.
    review = ("\n## Acceptance review\n\n- verdict: mismatch\n"
              "- reviewed-sha: deadbeef\n- R1: not there yet\n")
    root = grepo(tmp_path, {
        "product/features/F-100-x.md":
            feature("F-100", "in-progress", **OWNED) + review,
        **OWNED_FILES})
    branch(root, "s1")
    write(root, "src/a.py", "a = 2\n")
    write(root, "tests/test_a.py", "def test_a(): assert True\n")
    write(root, "docs/a.md", "a2\n")
    snap(root, "wip")
    assert gated(root, "s1") == []


def test_manual_requirements_recorded():
    # R4: the manual protocol pinned — asked BEFORE the verifier spawn,
    # relayed verbatim, unconfirmed → mismatch, never auto-confirmed (the
    # F-013 headless consequence stated where sessions read it).
    r = ws(ROUTER)
    manual_at = r.index("manual: true")
    spawn_at = r.index("spawn the `verifier` subagent")
    assert manual_at < spawn_at
    assert "auto-confirmed" in r
    assert "unconfirmed" in r
    s = ws(SKILL)
    assert "BEFORE the verifier spawn" in s
    assert "auto-confirmed" in s
    assert "F-013" in s  # headless consequence named
    v = ws(VERIFIER)
    assert "RN (manual): human confirmed — <outcome>" in v
    assert "unconfirmed → verdict: mismatch" in v


def test_flip_rides_in_feature_pr():
    # R5: one commit, same PR, never a state-flush commit; the post-flip red
    # consequence; the no-auto-commit line; shipped ≠ accepted.
    for name, t in (("router", ws(ROUTER)), ("skill", ws(SKILL))):
        assert "ONE commit" in t, name
        assert "never a separate state commit, never a separate PR" in t, name
        assert ("acceptance review (verifier: match @ <sha>) "
                "+ shipped flip") in t, name
        assert "the flip is UNSOUND" in t, name  # plan C4: no silent red
        assert "proposed to the human" in t, name  # plan C8: no auto-commit
        assert "accepts by merging" in t, name  # shipped ≠ accepted

    # budget DELTAS on the real repo (counts are plan-time facts, never
    # asserted exactly — plan C6): no budgets finding names commands /
    # skills / CLAUDE.md / LOC; agents are censused with NO cap (F-007 C7).
    fnds = checks.check_budgets(REPO)
    assert not [f for f in fnds if "commands" in f.message
                or "skills" in f.message or "CLAUDE.md" in f.message
                or "LOC" in f.message], fnds
    assert (REPO / "commands" / "done.md").is_file()
    assert (REPO / "skills" / "completing" / "SKILL.md").is_file()
    assert (REPO / "agents" / "verifier.md").is_file()


def test_harvest_route_and_unwatched():
    """F-020 R7 co-change TRIPWIRES (R7 is manual — text only; the gate half is
    tests/test_gate.py's harvest round-trip). Break seen: the router without the harvest
    route (no gate-bearing-CI precondition, so a `.new` left unapplied could ship flips
    the PR's CI never gates) and the verifier without the unwatched bullet, so af retro's
    list and a feature's own review could disagree."""
    r = ws(ROUTER)
    h = r[r.index("Harvest route"):]
    assert "`/af:done --harvest`" in h
    assert "`af check --all --strict --gate`" in h
    assert "no `.github/workflows/ci.yml.new` exists" in h
    assert "`origin/main` when an `origin` remote exists, else `main`" in h
    assert ('git ls-tree -r --name-only "$(git merge-base BASE HEAD)" -- '
            "product/features") in h and "prints nothing" in h
    assert "`git status --porcelain` empty" in h
    assert "any `in-progress` → stop naming it" in h
    assert "`backlog → shipped`" in h and "STAYS backlog" in h
    assert ("chore(F-00N): harvest acceptance review (verifier: match @ <sha>) "
            "+ shipped flip") in h
    assert "reviewed-sha" in h and "feature file is absent" in h
    assert "chore(F-001): retire starter — harvest shipped" in h
    # F-024 R6: the graduating precondition, the skip line in the one shape the
    # activation checkpoint greps for, and the next line built from the finish constant
    assert '`product/af.json` carries `"phase": "graduating"`' in h
    assert "not in the graduating phase" in h
    assert ("skipped F-00N: queued for hardening (owns.tests <empty|names tests/… which does "
            "not exist yet>)") in h and "`git ls-files -- <glob>` prints nothing" in h
    assert "next: /af:build <top of queue> or /af:auto N over the hardening queue" in h
    assert f"finish with {init.GRADUATE_CMD} when af status shows open 0" in h
    assert "./bin/af check --all --strict --gate BASE...HEAD" in h
    # the route sits AFTER the formal sequence, so the first-index pins above still
    # compare the formal steps
    assert r.index("spawn the `verifier` subagent") < r.index("Harvest route")
    hv = ws(SKILL)
    hv = hv[hv.index("## Harvest variant (F-020)"):]
    assert "new-at-shipped" in hv and "genuine-adoption range" in hv
    assert "WIP is untouched" in hv
    # F-024 R6: the skip is the skill's rule, not a mismatch
    assert "queued for hardening" in hv and "never reaches the verifier here" in hv
    assert "check_tests" in hv  # honest label: backlog nodes do not run at step 1
    v = ws(VERIFIER)
    assert "- unwatched: owns.tests empty — co-change is silent for this feature" in v
    assert "`owns.tests` is empty" in v
