#!/usr/bin/env bash
# PreToolUse(Bash) guard (F-006 R2/R3): denies casual gate bypass. Fail
# direction: fail-CLOSED — rc 0 allows, rc 2 denies (reason on stderr), ANY
# other rc (crash, python3 missing/127) maps to deny. No `set -e`: the
# wrapper must capture rc. Grammar + honest limits: docs/hooks.md.
set -u
python3 -c '
import json, re, shlex, sys

def deny(msg):
    sys.stderr.write("guard: " + msg + "\n")
    sys.exit(2)

try:
    data = json.load(sys.stdin)
except Exception:
    deny("unreadable hook input")
cmd = None
if isinstance(data, dict) and isinstance(data.get("tool_input"), dict):
    cmd = data["tool_input"].get("command")
if not isinstance(cmd, str):
    sys.exit(0)  # command-less valid JSON: odd/non-Bash event, not corruption
try:  # shlex respects quotes, so a -n / --no-verify INSIDE a message is one token
    toks = shlex.split(cmd)
except ValueError:
    toks = cmd.split()
norm = " ".join(toks)
# .githooks tampering fires on rm/mv/chmod directly (the one non-git category)
if any(t in ("rm", "mv", "chmod") for t in toks) and any(".githooks" in t for t in toks):
    deny("rm/mv/chmod touching .githooks removes the commit/push gates")
if "git" not in toks:
    sys.exit(0)  # deny grammar is git-scoped: prose/echo/grep passes
if "core.hookspath" in cmd.lower() and norm != "git config core.hooksPath .githooks":
    deny("core.hooksPath tampering — only exactly: git config core.hooksPath .githooks")
if re.search(r"--no-verify\b", cmd):  # raw: denies even inside a quoted msg (C5)
    deny("--no-verify bypasses the git hooks")
if "commit" in toks and "-n" in toks:  # -n is now only a real token (quoted msgs excluded)
    deny("git commit -n is --no-verify in short form")
if "push" in toks:
    def names_main(r):
        dst = r.lstrip("+").split(":")[-1]  # destination side of a src:dst refspec
        if dst.startswith("refs/heads/"):
            dst = dst[len("refs/heads/"):]
        return dst == "main"
    def is_force(t):
        return (t in ("--force", "-f", "--force-with-lease")
                or t.startswith(("--force-with-lease=", "--force=")))
    tail = toks[toks.index("push") + 1:]
    if any(t.startswith("+") and names_main(t) for t in tail):
        deny("plus-refspec force-push to main")
    force = any(is_force(t) for t in toks)
    refspecs = [t for t in tail if not t.startswith("-")][1:]
    if force and any(names_main(r) for r in refspecs):
        deny("force-push to main")
    if force and not refspecs:
        deny("bare force-push — name the branch explicitly")
sys.exit(0)
'
rc=$?
case "$rc" in
  0) exit 0 ;;
  2) exit 2 ;;
  *) echo "pretool guard failed (fail-closed): fix hooks/pretool_guard.sh" >&2; exit 2 ;;
esac
