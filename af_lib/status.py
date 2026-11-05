"""`af status` (F-004): the derived dashboard — one derivation from frontmatter,
plans, git and gh; rendered long for the agent's context or brief for the human's
message. Nothing is ever written. Fail-soft lives in the CLI status handler, not
here (dashboard reports, gates block). Output contract: docs/status.md."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from collections import namedtuple
from pathlib import Path

from af_lib import backlog, checks, cli, init, spec

GH_TIMEOUT = 3
SCAN_BUDGET = GH_TIMEOUT  # the bound gh already earned for the same hang risk
ACTIVE = ("backlog", "in-progress")  # neither shipped nor retired: rendered elsewhere, competes for PRs
NO_BASE = "no main or master branch"  # honest limit: no config key for other defaults
_DECISION_RE = re.compile(r"^- \d{4}-\d{2}-\d{2} ")
_ANSWERED = ("~~", "[x]")  # struck or checked, after any list marker
_REVIEW_RE = re.compile(r"^##\s+Review\s*$(.*?)(?=^##\s|\Z)", re.M | re.S)
# the derived state both renders read; `phase` is set on both so a reader branches on it, never on the type
Formal = namedtuple("Formal", "phase root now head push features errors gh prs positions hardened "
                              "records removable note plan_at_ref doc kinds queue_top spec_hint "
                              "findings hooks")
Discovery = namedtuple("Discovery", "phase root now head push plans wip task ledger decisions "
                                    "ideas test_cmd test_gap ci findings hooks")
Push = namedtuple("Push", "branch sha ref ahead remotes")  # ref: upstream, else counterpart, else None
# a paste-able command carries no shell metacharacter, whitespace or leading '-' (R7's guard)
_SAFE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]*")
_ID = re.compile(spec.ID_PATTERN, re.ASCII)  # ASCII: a non-ASCII digit is no id a command may carry
_ID_TOKEN = re.compile(r"\b" + spec.ID_PATTERN.strip("^$") + r"\b", re.ASCII)
_HINT_WORD = re.compile(r"\b(?:evolution|follow-up)\b", re.I)
# rows 1–5's precedence; `_route_cmd` owns each one's text
_ROUTE_ORDER = ("awaiting-human", "awaiting-merge", "building", "plan-approved", "planned")
# the SessionStart brief's literals (F-006 R6, R9): never passed through _line, so their spacing survives
BEHIND_FLAG = " · checker behind plugin → af init --upgrade"
HELP_LINE = "help: /af:spec · /af:plan F-NNN · /af:build F-NNN · /af:done F-NNN · ./bin/af status"
GRADUATE_LINE = "graduate when ready: " + init.GRADUATE_CMD + " → /af:spec --harvest → /af:done --harvest"


def _ok_id(fid) -> bool:
    return isinstance(fid, str) and _ID.fullmatch(fid) is not None


def blocked(f) -> bool:
    """The awaiting-human predicate, any status: the dashboard's rows and the bar's count."""
    return f.blocked is not None


def progress(features) -> tuple:
    """(sorted in-progress ids, blocked count) — the brief's and the bar's one count; a
    malformed id is a schema finding for `af check`, never a thing to print."""
    return (sorted(f.id for f in features if f.status == "in-progress" and _ok_id(f.id)),
            sum(blocked(f) for f in features))


def _git(root, *args) -> str:
    proc = subprocess.run(["git", *args], cwd=str(root),
                          capture_output=True, text=True, timeout=10)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {args[0]} failed")
    return proc.stdout.strip()


def _age(ts, now) -> str:
    """One coarse unit: m under an hour, h under two days, then d. Negative -> 0m."""
    d = max(0, now - ts)
    return (f"{int(d // 60)}m" if d < 3600 else f"{int(d // 3600)}h" if d < 172800
            else f"{int(d // 86400)}d")


def _head(root) -> tuple:
    """(branch, sha, committer ts, subject) of HEAD; raises when there is no commit to read."""
    branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    sha, ts, subject = _git(root, "log", "-1", "--format=%h%x09%ct%x09%s").split("\t", 2)
    return branch, sha, int(ts), subject


def _head_line(head, now) -> str:
    """`af status @ <branch> <sha> · last <age>: <subject>` over `_head`'s tuple, None ->
    (no git); the fragment stays inside the header so blocked lines still follow it (R2)."""
    if head is None:
        return "af status @ (no git)"
    branch, sha, ts, subject = head
    subject = _line(subject)
    return (f"af status @ {branch} {sha} · last {_age(ts, now)}: "
            + (subject if len(subject) <= 60 else subject[:59] + "…"))


def _worktrees(root) -> list:
    """(path, branch, is_current, is_linked) per checkout on a branch; detached and
    prunable records are skipped, locked ones kept (still the human's to judge)."""
    here = Path(_git(root, "rev-parse", "--show-toplevel"))
    out = []
    for i, block in enumerate(_git(root, "worktree", "list", "--porcelain").split("\n\n")):
        fields = dict((ln.split(" ", 1) + [""])[:2] for ln in block.splitlines())
        if "branch" in fields and not {"detached", "prunable"} & fields.keys():
            out.append((fields["worktree"], fields["branch"][len("refs/heads/"):],
                        Path(fields["worktree"]) == here, i > 0))
    return out


def _branches(root, *args) -> list:
    """(branch, committerdate) newest-first for the given for-each-ref patterns/flags."""
    fmt = "--format=%(refname)%09%(committerdate:unix)"
    return [(ref[len("refs/heads/"):], int(ts)) for ref, ts in (
        ln.split("\t") for ln in _git(root, "for-each-ref", "--sort=-committerdate",
                                      fmt, *args).splitlines())]


def _features_at(root, base, branch) -> list:
    """(file name, id, status) per feature file present at the branch that it adds or
    changes against base, a rename seen as D + A so the new path is always read. A blob
    gone at the ref (the branch deleted the file) is skipped: the file is not there to
    locate. id and status are None when the frontmatter is broken: the file name still
    locates (R7), the render never shows it, and the branch and scan continue (R4)."""
    out = []
    for path in _git(root, "diff", "--name-only", "--no-renames", f"{base}...{branch}",
                     "--", "product/features/").splitlines():
        text = _blob(root, branch, path)
        if text is None:
            continue
        data, err = spec.parse_frontmatter(text)
        ok = err is None and isinstance(data.get("id"), str) and isinstance(data.get("status"), str)
        out.append((Path(path).name, data["id"] if ok else None, data["status"] if ok else None))
    return out


def _blob(root, branch, path):
    """The file at a local branch, None when its blob is gone there; a corrupt object or any
    other show failure raises. refs/heads/ keeps a '-'-leading branch from reading as an option."""
    try:
        return _git(root, "show", f"refs/heads/{branch}:{path}")
    except RuntimeError as exc:
        if not any(s in str(exc) for s in ("does not exist in", "exists on disk, but not in")):
            raise
        return None


def _refs(root):
    """The one git scan behind worktrees:/removable:/--where/next: -> (records, removable,
    note, plans). records = (id, status, branch, worktree path | None, committerdate, file name) per
    feature file on an unmerged local branch other than the current one, worktree-backed first, each group newest-first;
    removable = linked worktree paths on merged branches, newest-first; note = None on a
    complete scan, else why it could not say — never collapsed into "nothing elsewhere";
    plans = {(branch, id): plan-approved | planned | None} per backlog record whose id is
    well-formed, read at the ref under the same budget and failure rule."""
    records, removable, note, plans = [], [], None, {}
    deadline = time.monotonic() + SCAN_BUDGET
    try:
        every = _branches(root, "refs/heads/")
        dates = dict(every)
        base = next((b for b in ("main", "master") if b in dates), None)
        if base is None:
            return records, removable, NO_BASE, plans
        unmerged = [b for b, _ in _branches(root, "refs/heads/", f"--no-merged={base}")]
        worktrees = _worktrees(root)
        current = next((b for _, b, cur, _ in worktrees if cur), None)
        wt_of = {b: p for p, b, _, _ in worktrees}
        linked = {b for _, b, cur, lnk in worktrees if lnk and not cur}
        removable = [wt_of[b] for b, _ in every
                     if b in linked and b != base and b not in unmerged]
        todo = [b for b in unmerged if b != current]
        for i, branch in enumerate(todo):
            if time.monotonic() >= deadline:
                note = f"scan cut after {i} of {len(todo)} branches ({SCAN_BUDGET}s)"
                break
            for name, fid, st in _features_at(root, base, branch):
                records.append((fid, st, branch, wt_of.get(branch), dates[branch], name))
                if st == "backlog" and _ok_id(fid):
                    text = _blob(root, branch, f"product/plans/{fid}-plan.md")
                    plans[(branch, fid)] = None if text is None else _plan_state(text)
    except Exception:
        note = "local branch scan failed"
    return sorted(records, key=lambda r: r[3] is None), removable, note, plans


def _ref_fragment(r) -> str:
    fid, st, branch, path, _, _ = r
    at = _line(path) if path else f"branch {_line(branch)}"
    return f"{_line(fid)} {_line(st)} @ {at}"


def _is_file_of(fid, name, rid) -> bool:
    """R7's one identity rule, here and on branches: the parsed id (None when unparseable)
    or the file name F-NNN.md / F-NNN-*.md, so a corrupt or misnamed file still locates."""
    return rid == fid or name == f"{fid}.md" or name.startswith(f"{fid}-")


def where(root, fid) -> tuple:
    """`af status --where` -> (line, exit code): 0 = located (here first, then an unmerged
    local branch), 1 = not located with a distinct reason. Stable interface for route text."""
    root, raw, fid = Path(root), fid, _line(fid)
    if not _ok_id(raw):  # raw: sanitizing first would turn F-1<ESC>00 into an id
        return f"{fid}: not a feature id (F-NNN or NFR-NNN)", 1
    features, errors = spec.load_features(root)
    here = [(Path(f.path).name, f.id) for f in features] + [(Path(e.path).name, None) for e in errors]
    if any(_is_file_of(fid, name, rid) for name, rid in here):
        try:
            branch = _line(_git(root, "rev-parse", "--abbrev-ref", "HEAD"))
        except Exception:  # the file already located it; an unreadable name must not un-locate it
            branch = "HEAD unknown"
        return f"{fid} @ here [{branch}]", 0
    records, _, note, _ = _refs(root)
    for rid, _, branch, path, _, name in records:
        if _is_file_of(fid, name, rid):
            return (f"{fid} @ {_line(path)} [{_line(branch)}]" if path
                    else f"{fid} @ branch {_line(branch)}"), 0
    if note:
        return f"{fid}: location unknown ({note})", 1
    return f"{fid}: not on this checkout or any unmerged local branch", 1


def _gh_prs(root):
    """The formal derivation's ONLY gh touchpoint (the discovery one has _ci). Open PRs as gh's --json dicts; None = unavailable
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
    return _plan_state(text)


def _plan_state(text) -> str:
    """The one approval rule, here and at a ref."""
    m = _REVIEW_RE.search(text)
    return "plan-approved" if m and "verdict:" in m.group(1).lower() else "planned"


def _attribute(root, features, prs) -> dict:
    """{feature path: PR number} (the path is the identity load_features guarantees;
    an id may be schema-invalid and still render), decided once before precedence
    and only among active features: every one whose own file the PR touches; else
    the sole one whose owns globs hit; globs shared by several attribute to nobody.
    gh's first PR wins. `prs` holds only well-formed entries (derive)."""
    active = [(f, checks._rel(f.path, root), [g for _, g in checks._owns_globs(f)])
              for f in features if f.status in ACTIVE]
    out = {}
    for pr in prs:
        files = {e.get("path") for e in (pr.get("files") or [])
                 if isinstance(e, dict) and isinstance(e.get("path"), str)}
        hits = [f for f, own, _ in active if own in files]
        if not hits:
            hits = [f for f, _, globs in active
                    if any(checks.glob_hits(g, p) for g in globs for p in files)]
            hits = hits if len(hits) == 1 else []
        for f in hits:
            out.setdefault(f.path, pr.get("number"))
    return out


def _position(root, f, pr):
    """Pinned total precedence: awaiting-human > awaiting-merge > building >
    plan-approved > planned > counts-only; `pr` is the number _attribute decided."""
    if blocked(f):
        return "awaiting-human", None
    if f.status not in ACTIVE:
        return None, None
    if pr is not None:
        return "awaiting-merge", pr
    if f.status == "in-progress":
        return "building", None
    return _plan_position(root, f.id), None


def _queue_top(doc, kinds):
    """(id, title) of the first live ## Queue entry, or None — the one owner of the live top."""
    return next(((e.id, e.title) for e, k in zip(doc.queue, kinds) if k == "live"), None)


def _queue_line(doc, top, features):
    """The live top — parsing and grammar live in af_lib.backlog
    (ONE parser, status only renders); empty vs missing-section are
    distinct, and an empty queue names what groom could queue (R8)."""
    if not doc.has_queue:
        return "queue: no ## Queue section in BACKLOG.md"
    if top:
        return (f"queue top: {_line(top[0])} — {_line(top[1])}"
                + (f" · ideas {len(doc.ideas)}" if doc.ideas else ""))
    # no live entry ⇒ no entry names a backlog feature (classify's definition), so all are unqueued
    unqueued = sorted(_line(f.id) for f in features if f.status == "backlog")
    parts = [f"unqueued {', '.join(unqueued[:3])}"
             + (f" +{len(unqueued) - 3}" if len(unqueued) > 3 else "")] if unqueued else []
    if doc.ideas:
        parts.append(f"ideas {len(doc.ideas)}")
    if not parts:
        return "queue: empty (all stale, malformed, or none)"
    return f"queue: empty · {' · '.join(parts)} → /af:groom"


def _health_line(doc, kinds):
    """One fail-soft BACKLOG-health line: dead references and
    malformed ## Queue lines need a groom — the blocking exit codes live in
    `af backlog`, the dashboard only reports. Stale is designed-normal
    (sweep exists for it) and never triggers; healthy -> no line at all."""
    dead = [e.id for e, k in zip(doc.queue, kinds) if k == "dead"]
    parts = [f"{len(dead)} dead ({', '.join(dead)})"] if dead else []
    if doc.malformed:
        parts.append(f"{len(doc.malformed)} malformed")
    return f"backlog: {', '.join(parts)} — groom needed" if parts else None


def _hooks_line(root):
    """Existence-level probe, reports only. Legs: (1) hooksPath;
    (2) hooks/hooks.json parses IF PRESENT — the framework repo carries it,
    adopting repos get their Claude hooks inside the installed plugin, so
    absence is their correct state, while a present-but-corrupt file still
    trips; (3) .claude/settings.json ENABLES the plugin (the specific
    enabledPlugins["af@agentic-af"] entry). Leg 3 is registration intent, a
    knowingly weaker claim than hooks declared in settings (one install
    confirmation stands between intent and firing — docs/status.md)."""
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
    return "hooks: wired" if wired else "hooks: not wired"


# C0 and C1 controls plus the bidi overrides: the brief is read by a human in a terminal
_CTRL = re.compile(r"[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")


def _line(text) -> str:
    """Every repository- or gh-derived fragment (ids, statuses, areas, questions,
    titles, PR fields, finding messages) reaches the agent as session context and the
    human as the brief via the SessionStart hook: one line, no control
    characters, so file content cannot imitate the dashboard's own structure."""
    return _CTRL.sub("", " ".join(str(text).split()))


def _feature_line(f, p) -> str:
    o = f.owns if isinstance(f.owns, dict) else {}
    counts = "/".join(str(len(o[k])) if isinstance(o.get(k), list) else "0"
                      for k in ("code", "tests", "docs"))
    return f"{_line(f.id)} {_line(f.status)} {p or '-'} owns {counts}"


def _hardened_line(root, features) -> str:
    """F-024 R4: the finish debt as the dashboard's second line, read from the ONE
    predicate the finish refuses with, so `open 0` and a refusal can never coexist.
    M excludes the starter (the harvest retires it, nothing hardens it); N = shipped
    and watched. Never capped: a debt list that elides lies by omission."""
    open_, unwatched, errors = init.finish_debt(root)
    if errors:
        return "hardened — unparseable feature file(s), see unparseable below"
    real = [f for f in features if Path(f.path).name != init.STARTER]
    n = sum(1 for f in real if f.status == "shipped" and f.id not in unwatched)
    debt = [_line(o) for o in open_] + [f"{_line(i)} (shipped, unwatched)" for i in unwatched]
    return (f"hardened {n} of {len(real)} · open {len(debt)}"
            + (f": {', '.join(debt)}" if debt else ""))


def _proto_plans(root) -> list:
    """(date, slug, path) newest first over checks.PROTO_GLOB, the one proto-plan grammar."""
    plans = sorted(Path(root).glob(checks.PROTO_GLOB), key=lambda p: p.name, reverse=True)
    return [(p.name[:10], p.name[17:-3], p) for p in plans]


def discovery_state(root) -> tuple:
    """(proto-plans, [(slug, question)] per ## Open line) — the Open ledger's and the bar's one count."""
    plans = _proto_plans(root)
    return plans, [(slug, q) for _, slug, p in plans for q in _section_lines(p, "## Open")]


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


def _ci(root) -> tuple:
    """Session-start PULL check on CI -> (verdict word, dashboard row): render-only, never
    an exit code or build-route input; the brief reads the word, never the row."""
    try:
        branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
        head = _git(root, "rev-parse", "HEAD")
    except Exception:
        return "unknown", "CI      unknown (no commits yet)"
    branch = _line(branch)
    try:
        proc = subprocess.run(["gh", "run", "list", "--branch", branch, "--limit", "1",
                               "--json", "status,conclusion,url,headSha"],
                              cwd=str(root), capture_output=True, text=True,
                              timeout=GH_TIMEOUT)
    except FileNotFoundError:
        return "unknown", "CI      unknown (gh not installed)"
    except subprocess.TimeoutExpired:
        return "unknown", "CI      unknown (gh timed out)"
    if proc.returncode != 0:
        return "unknown", f"CI      unknown (gh exit {proc.returncode} — run gh auth status)"
    runs = json.loads(proc.stdout)  # gh --json; garbage here degrades the dashboard, loudly
    if not isinstance(runs, list) or not runs or not isinstance(runs[0], dict):
        return "no runs", f"CI      no runs for {branch} (workflow runs on main pushes/PRs)"
    run = runs[0]
    verdict = _line(run.get("conclusion") or run.get("status") or "unknown")
    behind = run.get("headSha") != head
    return (verdict + (" (behind)" if behind else ""), f"CI      last run on {branch}: {verdict} "
            f"({'behind: not HEAD' if behind else 'HEAD'}) → {_line(run.get('url', ''))}")


def _hooks_row(root) -> str:
    """core.hooksPath is local git config: a clone or second machine has the hook file unwired."""
    hook = Path(root) / ".githooks" / "pre-commit"
    if hook.is_file() and hook.read_text(encoding="utf-8") != init.DISCOVERY_HOOK_T:
        return "Hooks   trace hook NOT armed: .githooks/pre-commit is not af's (docs/adoption.md)"
    armed = os.access(hook, os.X_OK) and init.local_hooks_path(root) == ".githooks"
    return "Hooks   trace hook " + ("armed" if armed else "NOT armed → ./bin/af init --discovery")


def _discovery_derive(root, head, now, push) -> Discovery:
    plans, open_ = discovery_state(root)
    uncommitted = _uncommitted(root)
    wip = [pl for pl in plans if pl[2].relative_to(root).as_posix() in uncommitted]
    # the newest WIP plan's task, quotes swapped so `/af:build "<task>"` stays one argument
    task = (_line((_section_lines(wip[0][2], "## Task") or [wip[0][1]])[0]).replace('"', "'")
            if wip else None)
    ledger = {"Open for you": [f"  {_line(slug)}: {_line(q)}" for slug, q in open_],
              "Untested": [f"  {_line(slug)}: {_line(q)}" for _, slug, p in plans
                           for q in _section_lines(p, "## Untested")]}
    log = Path(root) / checks.LOG_PATH
    decisions = sum(1 for ln in log.read_text(encoding="utf-8", errors="replace").splitlines()
                    if _DECISION_RE.match(ln)) if log.is_file() else 0
    test_cmd = init.discovery_test_command(root)
    test_gap = ("marker missing — see docs/adoption.md" if test_cmd is None
                else "unset → ./bin/af init --discovery --test CMD"
                if test_cmd == init.PLACEHOLDER_TEST else None)
    findings, _ = checks.run_checks(root, mode="fast", verbs=cli.subcommands())
    ideas = len(backlog.parse(root).ideas)
    ci = ("no test command", f"CI      test command {test_gap}") if test_gap else _ci(root)
    return Discovery(phase="discovery", root=root, now=now, head=head, push=push, plans=plans, wip=wip, task=task, ledger=ledger,
                     decisions=decisions, ideas=ideas, test_cmd=test_cmd, test_gap=test_gap,
                     ci=ci, findings=findings, hooks=_hooks_row(root))


def _discovery_render(s) -> str:
    """F-020 R3/R10: phase, recent work, WIP, open questions, the Untested ledger, trail, the
    walls, how to graduate — never feature counts, queue or PRs (no features exist)."""
    groups = [[_head_line(s.head, s.now) + " — DISCOVERY phase",
               "  no specs, no owns gates · walls: tests-pass CI + the trace check"]]
    if s.plans:
        groups.append(["Recent work"] + [f"  {d}  {_line(slug)}" for d, slug, _ in s.plans[:3]])
    building = [f"  {d}  {_line(slug):<28} (uncommitted)" for d, slug, _ in s.wip]
    if building:
        groups.append(["WIP"] + building)
    open_for = s.ledger["Open for you"]
    if open_for:
        groups.append([f"Open for you ({len(open_for)})"] + open_for + [
            "  (answer: strike, check, or remove the line in the commit that resolves it)"])
    if s.ledger["Untested"]:
        groups.append(["Untested"] + s.ledger["Untested"])
    block = [f"Trail   proto-plans {len(s.plans)} · decisions {s.decisions} · ideas "
             f"{s.ideas} · open {len(open_for)} · untested {len(s.ledger['Untested'])}",
             s.ci[1], "Test    " + (s.test_gap or _line(s.test_cmd)), s.hooks,
             f"Checks  {len(s.findings)} finding(s)" if s.findings else "Checks  ok"]
    block += [f"  {f.check}: {_line(checks._rel(f.path, s.root))}: {_line(f.message)}"
              for f in s.findings[:3]]
    groups += [block, [f"Graduate when ready: {init.GRADUATE_CMD}"]]
    return "\n\n".join("\n".join(g) for g in groups)


def _push_facts(root, head):
    """R10's git reads over `_head`'s tuple -> Push; None without a head or on any git
    failure. `ref` is the upstream, else the counterpart (the first refs/remotes/*/<branch>);
    `ahead` counts HEAD's commits past it, None when there is no ref."""
    if head is None:
        return None
    branch, sha = head[:2]
    try:
        try:
            ref = _git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        except RuntimeError:  # no upstream configured
            ref = next(iter(_git(root, "for-each-ref", "--format=%(refname)",
                                 f"refs/remotes/*/{branch}").splitlines()), None)
        ahead = int(_git(root, "rev-list", "--count", "--end-of-options", f"{ref}..HEAD")) if ref else None
        remotes = len(_git(root, "remote").splitlines())
    except (RuntimeError, OSError, subprocess.SubprocessError):
        return None
    return Push(branch, sha, ref, ahead, remotes)


def _push_decision(facts) -> str:
    """R10: CI has not seen HEAD — ahead of the ref compared against, or no ref while
    a remote exists. Detached or unknown -> "" (never 'unknown')."""
    if facts is None or facts.branch == "HEAD":
        return ""
    due = facts.ahead > 0 if facts.ref else facts.remotes > 0
    return f" · git push to run CI on {_line(facts.sha)}" if due else ""


def _evolution_id(ideas, ids):
    """Row 8's `/af:spec` target: the first Ideas entry naming a present feature's id beside
    the word evolution or follow-up, so a planted line can only point at a real feature."""
    for idea in ideas:
        if _HINT_WORD.search(idea.text):
            hit = next((m.group(0) for m in _ID_TOKEN.finditer(idea.text) if m.group(0) in ids), None)
            if hit:
                return hit
    return None


def derive(root):
    """Every read the dashboard makes, once: frontmatter, plans, git, gh, BACKLOG, checks."""
    root = Path(root)
    phase = init.read_phase(root)
    now = time.time()
    try:
        head = _head(root)
    except Exception:  # unborn HEAD or no repository: the header says (no git)
        head = None
    push = _push_decision(_push_facts(root, head))
    if phase == "discovery":
        return _discovery_derive(root, head, now, push)
    features, errors = spec.load_features(root)
    gh = _gh_prs(root)
    # a PR is a dict with a number, checked once here: nothing else can attribute or list
    prs = [pr for pr in gh or [] if isinstance(pr, dict) and isinstance(pr.get("number"), int)]
    attributed = _attribute(root, features, prs)
    positions = [(f,) + _position(root, f, attributed.get(f.path)) for f in features]
    hardened = _hardened_line(root, features) if phase == "graduating" else None
    records, removable, note, plan_at_ref = _refs(root)
    doc = backlog.parse(root)
    kinds = backlog.classify(doc, features)
    findings, _ = checks.run_checks(root, mode="fast", verbs=cli.subcommands())
    return Formal(phase=phase, root=root, now=now, head=head, push=push, features=features, errors=errors, gh=gh, prs=prs,
                  positions=positions, hardened=hardened, records=records, removable=removable,
                  note=note, plan_at_ref=plan_at_ref, doc=doc, kinds=kinds,
                  queue_top=_queue_top(doc, kinds),
                  spec_hint=_evolution_id(doc.ideas, {f.id for f in features}),
                  findings=findings, hooks=_hooks_line(root))


def _route_cmd(fid, position, blocked=None, pr=None) -> str:
    """The one owner of rows 1–5's command text, local or at a ref (a ref carries neither
    blocked text nor a PR, so only rows 3–5 reach it from there)."""
    return {"awaiting-human": f"{fid} blocked: {_line(blocked)}",
            "awaiting-merge": f"merge PR #{pr} ({fid})",
            "building": f"/af:build {fid} · /af:done {fid} when built",
            "plan-approved": f"/af:build {fid}", "planned": f"/af:plan {fid}"}[position]


def next_line(s) -> str:
    """F-006 R7: the one paste-able next command over derive's state, first matching row
    wins (docs/status.md); pure. Returned without the `next: ` prefix and without the push
    fragment — the SessionStart brief adds both."""
    if s.phase == "discovery":
        return f'/af:build "{s.task}"   (resume)' if s.task is not None else '/af:build "<task>"'
    local = [(_ROUTE_ORDER.index(p), f.id, f.blocked, pr) for f, p, pr in s.positions
             if p in _ROUTE_ORDER and _ok_id(f.id)]
    if local:
        rank, fid, blocked, pr = min(local, key=lambda t: t[:2])
        return _route_cmd(fid, _ROUTE_ORDER[rank], blocked, pr)
    for fid, st, branch, path, _, name in s.records:
        position = "building" if st == "in-progress" else s.plan_at_ref.get((branch, fid))
        stem = name.removesuffix(".md").lower()
        if (position and _ok_id(fid) and _SAFE.fullmatch(branch) and _SAFE.fullmatch(stem)
                and (path is None or _SAFE.fullmatch(path.removeprefix("/")))):
            return (f"/add-dir {path} · then {_route_cmd(fid, position)}" if path
                    else f"git worktree add .claude/worktrees/{stem} {branch}")
    if s.queue_top and _ok_id(s.queue_top[0]):
        return f"/af:plan {s.queue_top[0]}"
    if s.doc.ideas:
        return (f"/af:groom   ({len(s.doc.ideas)} ideas waiting)"
                + (f" · /af:spec {s.spec_hint}" if s.spec_hint else ""))
    return "queue empty"


def brief(s, version="", behind=False) -> list:
    """F-006 R6: the human's three lines over derive's state; pure (docs/status.md)."""
    version = _line(version)
    lead = "af" + (f" {version}" if version else "")
    flag = BEHIND_FLAG if behind else ""
    nxt = f"next: {next_line(s)}{s.push}"
    if s.phase == "discovery":
        return [f"{lead} · DISCOVERY · proto-plans {len(s.plans)} · open "
                f"{len(s.ledger['Open for you'])} · CI {_line(s.ci[0])}{flag}", nxt, GRADUATE_LINE]
    at = f"{_line(s.head[0])} {_line(s.head[1])}" if s.head else "(no git)"
    top = _line(s.queue_top[0]) if s.queue_top and _ok_id(s.queue_top[0]) else "empty"
    shipped = sum(1 for f in s.features if f.status == "shipped")
    return [f"{lead} · {at} · in-progress {len(progress(s.features)[0])} · shipped {shipped} · queue {top}{flag}",
            nxt, HELP_LINE]


def render(s, verbose=False) -> str:
    """The long dashboard over derive's state; reads nothing."""
    if s.phase == "discovery":
        return _discovery_render(s)
    phase, features, positions = s.phase, s.features, s.positions

    def ids(pos):
        return [_line(f.id) for f, p, _ in positions if p == pos]

    # the formal render is a superset: INVALID af.json is routed here (strict) but
    # announced, never silent; graduating is announced and leads with its debt
    out = [_head_line(s.head, s.now) + (" — phase: INVALID af.json" if phase is init.INVALID
                                 else " — GRADUATING phase" if phase == "graduating" else "")]
    if s.hardened is not None:
        out.append(s.hardened)
    blocked = [f for f, p, _ in positions if p == "awaiting-human"]
    if blocked:
        out.append(f"blocked ({len(blocked)}):")
        out += [f"  {_line(f.id)}: {_line(f.blocked)}" for f in blocked]
    building = ids("building")
    if building:
        out.append(f"building ({len(building)}): " + ", ".join(building))
    merging = [(f.id, n) for f, p, n in positions if p == "awaiting-merge"]
    if merging:
        out.append(f"awaiting-merge ({len(merging)}): "
                   + ", ".join(f"{_line(fid)} (#{_line(n)})" for fid, n in merging))
    plan_parts = [f"{pos}: " + ", ".join(ids(pos))
                  for pos in ("planned", "plan-approved") if ids(pos)]
    if plan_parts:
        out.append(" · ".join(plan_parts))
    removable, note = s.removable, s.note
    elsewhere = [r for r in s.records if r[1] in ACTIVE]
    if elsewhere or (note and note != NO_BASE):  # a trunk-default repo gets no line, --where says why
        frags = [_ref_fragment(r) for r in elsewhere[:3]]
        if len(elsewhere) > 3:
            frags.append(f"+{len(elsewhere) - 3} more: af status -v")
        out.append(f"worktrees ({len(elsewhere)}): " + " · ".join(frags + ([note] if note else [])))
        if verbose:
            out += [f"  {_ref_fragment(r)} — {_age(r[4], s.now)}" for r in elsewhere]
    if removable:
        out.append(f"removable ({len(removable)}): " + " · ".join(
            f"{_line(p)} — git worktree remove {_line(p)}" for p in removable))
    out.append(" · ".join(
        f"{st} {sum(1 for f in features if f.status == st)}" for st in spec.STATUSES))
    out.append(_queue_line(s.doc, s.queue_top, features))
    health = _health_line(s.doc, s.kinds)
    if health:
        out.append(health)
    if s.findings:
        out.append(f"checks: {len(s.findings)} finding(s)")
        out += [f"  {f.check}: {_line(checks._rel(f.path, s.root))}: {_line(f.message)}"
                for f in (s.findings if verbose else s.findings[:3])]
    else:
        out.append("checks: ok")
    out.append(s.hooks)
    if s.gh is None:
        out.append("prs: unavailable")
    if s.errors:
        out.append(f"unparseable ({len(s.errors)}):")
        out += [f"  {_line(checks._rel(e.path, s.root))}: {_line(e.message)}" for e in s.errors]
    if verbose:
        out.append(f"features ({len(features)}):")
        pos = {id(f): p for f, p, _ in positions}
        groups = backlog.group_by_area(features)
        if any(a != backlog.NO_AREA for a in groups):
            # >=1 feature carries area: -> grouped portfolio view
            for area, fs in groups.items():
                out.append(f"  {_line(area)} ({len(fs)}):")
                out += [f"    {_feature_line(f, pos[id(f)])}" for f in fs]
        else:  # zero areas: flat view, so repos without areas see no grouping noise
            out += [f"  {_feature_line(f, p)}" for f, p, _ in positions]
        if s.prs:
            out.append(f"prs ({len(s.prs)}):")
            out += [f"  #{_line(pr.get('number'))} {_line(pr.get('headRefName'))}" for pr in s.prs]
    if phase == "graduating":  # last always: the command a session must never have to remember
        out.append(f"finish: {init.GRADUATE_CMD}")
    return "\n".join(out)


def build_status(root, verbose=False) -> str:
    return render(derive(root), verbose)
