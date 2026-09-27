"""`af status` (F-004): the derived, zero-state dashboard. Everything is
computed live from frontmatter + plan files + git + (optionally) gh PRs;
nothing is ever written. Fail-soft lives in the CLI status handler, not here
(dashboard reports, gates block). Output contract: docs/status.md."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from af_lib import backlog, checks, init, spec

GH_TIMEOUT = 3
_DECISION_RE = re.compile(r"^- \d{4}-\d{2}-\d{2} ")
_ANSWERED = ("~~", "[x]")  # struck or checked, after any list marker
_REVIEW_RE = re.compile(r"^##\s+Review\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)


def _git(root, *args) -> str:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True, timeout=10)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {args[0]} failed")
    return proc.stdout.strip()


def _head_line(root) -> str:
    try:
        return (f"af status @ {_git(root, 'rev-parse', '--abbrev-ref', 'HEAD')} "
                f"{_git(root, 'rev-parse', '--short', 'HEAD')}")
    except Exception:
        return "af status @ (no git)"


def _gh_prs(root):
    """The formal render's ONLY gh touchpoint (the discovery render has _ci_line). Open PRs as gh's --json dicts; None = unavailable
    (missing gh, nonzero exit, timeout, bad JSON). gh caps files at 100/PR."""
    try:
        proc = subprocess.run(
            ["gh", "pr", "list", "--json", "number,headRefName,files",
             "--limit", "20"],
            cwd=str(root), capture_output=True, text=True, timeout=GH_TIMEOUT)
        if proc.returncode != 0:
            return None
        prs = json.loads(proc.stdout)
        return prs if isinstance(prs, list) else None
    except Exception:
        return None


def _plan_position(root, fid):
    """planned / plan-approved / None. Approval = a verdict: token inside the
    plan's ## Review section — a '(panel pending)' placeholder is NOT approval."""
    if not isinstance(fid, str):
        return None
    p = Path(root) / "product" / "plans" / f"{fid}-plan.md"
    if not p.is_file():
        return None
    try:
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return "planned"
    m = _REVIEW_RE.search(text)
    if m and "verdict:" in m.group(1).lower():
        return "plan-approved"
    return "planned"


def _pr_number(root, f, prs):
    rel = checks._rel(f.path, root)
    globs = [g for _, g in checks._owns_globs(f)]
    for pr in prs:
        files = pr.get("files") if isinstance(pr, dict) else None
        for entry in files or []:
            p = entry.get("path") if isinstance(entry, dict) else None
            if isinstance(p, str) and (
                    p == rel or any(checks.glob_hits(g, p) for g in globs)):
                return pr.get("number")
    return None


def _position(root, f, prs):
    """Pinned total precedence: awaiting-human > awaiting-merge > building >
    plan-approved > planned > counts-only. PR rule scoped to non-shipped/retired."""
    if f.blocked is not None:
        return "awaiting-human", None
    if f.status in ("shipped", "retired"):
        return None, None
    if prs:
        n = _pr_number(root, f, prs)
        if n is not None:
            return "awaiting-merge", n
    if f.status == "in-progress":
        return "building", None
    if f.status == "backlog":
        return _plan_position(root, f.id), None
    return None, None


def _queue_line(doc, kinds):
    """First live ## Queue entry — parsing and grammar live in af_lib.backlog
    (F-010: ONE parser, status only renders); empty vs missing-section are
    distinct — drift is visible, never silent."""
    if not doc.has_queue:
        return "queue: no ## Queue section in BACKLOG.md"
    for e, k in zip(doc.queue, kinds):
        if k == "live":
            return f"queue top: {e.id} — {_line(e.title)}"
    return "queue: empty (all stale, malformed, or none)"


def _health_line(doc, kinds):
    """One fail-soft BACKLOG-health line (F-010 C4): dead references and
    malformed ## Queue lines need a groom — the blocking exit codes live in
    `af backlog`, the dashboard only reports. Stale is designed-normal
    (sweep exists for it) and never triggers; healthy -> no line at all."""
    dead = [e.id for e, k in zip(doc.queue, kinds) if k == "dead"]
    parts = [f"{len(dead)} dead ({', '.join(dead)})"] if dead else []
    if doc.malformed:
        parts.append(f"{len(doc.malformed)} malformed")
    return f"backlog: {', '.join(parts)} — groom needed" if parts else None


def _hooks_line(root, features):
    """Existence-level probe, reports only. Legs (F-007 R6): (1) hooksPath;
    (2) hooks/hooks.json parses IF PRESENT — the framework repo carries it,
    adopting repos get their Claude hooks inside the installed plugin, so
    absence is their correct state, while a present-but-corrupt file still
    trips; (3) .claude/settings.json ENABLES the plugin (the specific
    enabledPlugins["af@agentic-af"] entry). Leg 3 is registration intent, a
    knowingly weaker claim than the pre-F-007 settings hooks block (one
    install confirmation stands between intent and firing — docs/status.md).
    Pending-suffix derived from F-006's loaded status (C6)."""
    try:
        hookspath = _git(root, "config", "core.hooksPath")
    except Exception:
        hookspath = ""
    wired = hookspath == ".githooks"
    hooks_json = Path(root) / "hooks" / "hooks.json"
    if wired and hooks_json.exists():
        try:
            json.loads(hooks_json.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            wired = False
    if wired:
        try:
            settings = json.loads((Path(root) / ".claude" / "settings.json")
                                  .read_text(encoding="utf-8"))
            enabled = settings.get("enabledPlugins") \
                if isinstance(settings, dict) else None
            wired = isinstance(enabled, dict) \
                and enabled.get("af@agentic-af") is True
        except (OSError, ValueError):
            wired = False
    if wired:
        return "hooks: wired"
    f6 = next((f.status for f in features if f.id == "F-006"), "shipped")
    return "hooks: not wired" + ("" if f6 == "shipped" else " (F-006 pending)")


_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _line(text) -> str:
    """Repository-derived text (blocked:, queue titles, finding messages) reaches
    the agent as session context via the SessionStart hook: one line, no control
    characters, so file content cannot imitate the dashboard's own structure."""
    return _CTRL.sub("", " ".join(str(text).split()))


def _feature_line(f, p) -> str:
    o = f.owns if isinstance(f.owns, dict) else {}
    counts = "/".join(str(len(o[k])) if isinstance(o.get(k), list) else "0"
                      for k in ("code", "tests", "docs"))
    return f"{f.id} {f.status} {p or '-'} owns {counts}"


def _proto_plans(root) -> list:
    """(date, slug, path) newest first over checks.PROTO_GLOB, the one proto-plan grammar."""
    plans = sorted(Path(root).glob(checks.PROTO_GLOB), key=lambda p: p.name, reverse=True)
    return [(p.name[:10], p.name[17:-3], p) for p in plans]


def _uncommitted(root) -> set:
    """Repo-relative paths under product/plans that are untracked or modified."""
    try:
        porcelain = _git(root, "status", "--porcelain", "--", "product/plans")
    except Exception:
        return set()
    return {ln[3:].split(" -> ")[-1].strip('"') for ln in porcelain.splitlines() if ln}


def _section_lines(path, heading) -> list:
    """Non-blank lines under `heading` (to the next `## ` or EOF), skipping fenced
    blocks and answered lines (struck `~~`, checked `- [x]`)."""
    out, on, fenced = [], False, False
    for ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("## "):
            on = ln.strip() == heading
            continue
        if not on:
            continue
        if ln.lstrip().startswith("```"):
            fenced = not fenced
            continue
        text = ln.strip()
        if text[:2] in ("- ", "* "):
            text = text[2:].lstrip()  # a question is a question, bulleted or not
        if fenced or not text or text.startswith(_ANSWERED):
            continue
        out.append(text)
    return out


def _ci_line(root) -> str:
    """Session-start PULL check on CI: render-only, never an exit code or build-route input."""
    try:
        branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
        head = _git(root, "rev-parse", "HEAD")
    except Exception:
        return "CI      unknown (no commits yet)"
    branch = _line(branch)
    try:
        proc = subprocess.run(["gh", "run", "list", "--branch", branch, "--limit", "1",
                               "--json", "status,conclusion,url,headSha"],
                              cwd=str(root), capture_output=True, text=True,
                              timeout=GH_TIMEOUT)
    except FileNotFoundError:
        return "CI      unknown (gh not installed)"
    except subprocess.TimeoutExpired:
        return "CI      unknown (gh timed out)"
    if proc.returncode != 0:
        return f"CI      unknown (gh exit {proc.returncode} — run gh auth status)"
    runs = json.loads(proc.stdout)  # gh --json; garbage here degrades the dashboard, loudly
    if not isinstance(runs, list) or not runs or not isinstance(runs[0], dict):
        return f"CI      no runs for {branch} (workflow runs on main pushes/PRs)"
    run = runs[0]
    verdict = _line(run.get("conclusion") or run.get("status") or "unknown")
    where = "HEAD" if run.get("headSha") == head else "behind: not HEAD"
    return f"CI      last run on {branch}: {verdict} ({where}) → {_line(run.get('url', ''))}"


def _hooks_row(root) -> str:
    """core.hooksPath is local git config: a clone or second machine has the hook file unwired."""
    hook = Path(root) / ".githooks" / "pre-commit"
    if hook.is_file() and hook.read_text(encoding="utf-8") != init.DISCOVERY_HOOK_T:
        return "Hooks   trace hook NOT armed: .githooks/pre-commit is not af's (docs/adoption.md)"
    armed = os.access(hook, os.X_OK) and init.local_hooks_path(root) == ".githooks"
    return "Hooks   trace hook " + ("armed" if armed else "NOT armed → ./bin/af init --discovery")


def _discovery_status(root) -> str:
    """R3/R10: phase, recent work, WIP, open questions, the Untested ledger, trail, the
    walls, how to graduate — never feature counts, queue or PRs (no features exist)."""
    plans = _proto_plans(root)
    wip = _uncommitted(root)
    groups = [[_head_line(root) + " — DISCOVERY phase",
               "  no specs, no owns gates · walls: tests-pass CI + the trace check"]]
    if plans:
        groups.append(["Recent work"] + [f"  {d}  {_line(slug)}" for d, slug, _ in plans[:3]])
    building = [f"  {d}  {_line(slug):<28} (uncommitted)" for d, slug, p in plans
                if p.relative_to(root).as_posix() in wip]
    if building:
        groups.append(["WIP"] + building)
    ledger = {title: [f"  {_line(slug)}: {_line(q)}" for _, slug, p in plans
                      for q in _section_lines(p, heading)]
              for heading, title in (("## Open", "Open for you"), ("## Untested", "Untested"))}
    groups += [[title] + rows for title, rows in ledger.items() if rows]
    log = Path(root) / checks.LOG_PATH
    decisions = sum(1 for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()
                    if _DECISION_RE.match(ln)) if log.is_file() else 0
    test_cmd = init.discovery_test_command(root)
    test_gap = ("marker missing — see docs/adoption.md" if test_cmd is None
                else "unset → ./bin/af init --discovery --test CMD"
                if test_cmd == init.PLACEHOLDER_TEST else None)
    findings, _ = checks.run_checks(root, mode="fast")
    block = [f"Trail   proto-plans {len(plans)} · decisions {decisions} · ideas "
             f"{len(backlog.parse(root).ideas)} · open {len(ledger['Open for you'])} · "
             f"untested {len(ledger['Untested'])}",
             f"CI      test command {test_gap}" if test_gap else _ci_line(root),
             "Test    " + (test_gap or _line(test_cmd)), _hooks_row(root),
             f"Checks  {len(findings)} finding(s)" if findings else "Checks  ok"]
    block += [f"  {f.check}: {checks._rel(f.path, root)}: {_line(f.message)}"
              for f in findings[:3]]
    groups += [block, [f"Graduate when ready: {init.GRADUATE_CMD}"]]
    return "\n\n".join("\n".join(g) for g in groups)


def build_status(root, verbose=False) -> str:
    root = Path(root)
    phase = init.read_phase(root)
    if phase == "discovery":
        return _discovery_status(root)
    features, errors = spec.load_features(root)
    prs = _gh_prs(root)
    derived = [(f,) + _position(root, f, prs) for f in features]

    def ids(pos):
        return [f.id for f, p, _ in derived if p == pos]

    # INVALID af.json is routed as formal (strict) but announced, never silent
    out = [_head_line(root) + (" — phase: INVALID af.json" if phase is init.INVALID else "")]
    blocked = [f for f, p, _ in derived if p == "awaiting-human"]
    if blocked:
        out.append(f"blocked ({len(blocked)}):")
        out += [f"  {f.id}: {_line(f.blocked)}" for f in blocked]
    building = ids("building")
    if building:
        out.append(f"building ({len(building)}): " + ", ".join(building))
    merging = [(f.id, n) for f, p, n in derived if p == "awaiting-merge"]
    if merging:
        out.append(f"awaiting-merge ({len(merging)}): "
                   + ", ".join(f"{fid} (#{n})" for fid, n in merging))
    plan_parts = [f"{pos}: " + ", ".join(ids(pos))
                  for pos in ("planned", "plan-approved") if ids(pos)]
    if plan_parts:
        out.append(" · ".join(plan_parts))
    out.append(" · ".join(
        f"{s} {sum(1 for f in features if f.status == s)}" for s in spec.STATUSES))
    doc = backlog.parse(root)
    kinds = backlog.classify(doc, features)
    out.append(_queue_line(doc, kinds))
    health = _health_line(doc, kinds)
    if health:
        out.append(health)
    findings, _ = checks.run_checks(root, mode="fast")
    if findings:
        out.append(f"checks: {len(findings)} finding(s)")
        out += [f"  {f.check}: {checks._rel(f.path, root)}: {_line(f.message)}"
                for f in (findings if verbose else findings[:3])]
    else:
        out.append("checks: ok")
    out.append(_hooks_line(root, features))
    if prs is None:
        out.append("prs: unavailable")
    if errors:
        out.append(f"unparseable ({len(errors)}):")
        out += [f"  {checks._rel(e.path, root)}: {_line(e.message)}" for e in errors]
    if verbose:
        out.append(f"features ({len(features)}):")
        pos = {id(f): p for f, p, _ in derived}
        groups = backlog.group_by_area(features)
        if any(a != backlog.NO_AREA for a in groups):
            # >=1 feature carries area: -> grouped portfolio view (F-010 R5)
            for area, fs in groups.items():
                out.append(f"  {area} ({len(fs)}):")
                out += [f"    {_feature_line(f, pos[id(f)])}" for f in fs]
        else:  # zero areas: flat view, byte-identical to pre-F-010
            out += [f"  {_feature_line(f, p)}" for f, p, _ in derived]
        if prs:
            out.append(f"prs ({len(prs)}):")
            out += [f"  #{pr.get('number')} {pr.get('headRefName')}" for pr in prs]
    return "\n".join(out)
