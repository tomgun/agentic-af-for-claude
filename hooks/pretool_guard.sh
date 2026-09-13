#!/usr/bin/env bash
# PreToolUse(Bash) guard (F-006 R2/R3): denies casual gate bypass. Fail
# direction: fail-CLOSED — rc 0 allows, rc 2 denies (reason on stderr), ANY
# other rc (crash, python3 missing/127) maps to deny. No `set -e`: the
# wrapper must capture rc. Grammar + honest limits: docs/hooks.md.
set -u
python3 -c '
import re, json, shlex, sys
from pathlib import PurePosixPath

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

OPS = {";", "&&", "||", "|", "&", "\n"}
PREFIX = {"sudo", "env", "command", "exec", "nohup", "time", "builtin"}
TAMPER = {"rm", "mv", "chmod", "cp", "install", "truncate", "sed", "tee", "ln"}
HOOKS = ".githooks"

def tokens(text):
    # quotes keep a -n or a verb inside a message one token; operators and
    # newlines split off so each simple command is judged on its own
    lex = shlex.shlex(text, posix=True, punctuation_chars=";&|<>\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""  # a trailing "# note" is extra tokens, never ignored
    try:
        return list(lex)
    except ValueError:
        return text.split()

def segments(text):
    segs, cur = [], []
    for t in tokens(text):
        if t in OPS:
            if cur:
                segs.append(cur)
            cur = []
        else:
            cur.append(t)
    if cur:
        segs.append(cur)
    out = []
    for s in segs:
        while s and s[0] in PREFIX:
            s = s[1:]
        if s:
            out.append(s)
    return out

def is_git(t):
    return PurePosixPath(t).name == "git"

def names_main(r):
    dst = r.lstrip("+").split(":")[-1]  # destination side of a src:dst refspec
    if dst.startswith("refs/heads/"):
        dst = dst[len("refs/heads/"):]
    return dst == "main"

def is_force(t):
    return (t in ("--force", "-f", "--force-with-lease")
            or t.startswith(("--force-with-lease=", "--force=")))

for seg in segments(cmd):
    if any(HOOKS in t for t in seg):
        if seg[0] in TAMPER:
            deny(seg[0] + " touching .githooks removes the commit/push gates")
        if any(t in (">", ">>") and HOOKS in seg[i + 1] for i, t in enumerate(seg[:-1])):
            deny("redirect into .githooks removes the commit/push gates")
    if not any(is_git(t) for t in seg):
        continue  # git-scoped grammar: prose, echo, grep segments pass
    raw = " ".join(seg)
    if "core.hookspath" in raw.lower() and raw != "git config core.hooksPath .githooks":
        deny("core.hooksPath tampering — only exactly: git config core.hooksPath .githooks")
    if re.search(r"--no-verify\b", raw):  # denies even inside a quoted msg (C5)
        deny("--no-verify bypasses the git hooks")
    if "commit" in seg and "-n" in seg:  # a real token of THIS command, not a neighbour
        deny("git commit -n is --no-verify in short form")
    if "push" in seg:
        tail = seg[seg.index("push") + 1:]
        if any(t.startswith("+") and names_main(t) for t in tail):
            deny("plus-refspec force-push to main")
        force = any(is_force(t) for t in seg)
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
