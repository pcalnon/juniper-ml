#!/usr/bin/env python3
"""
List every live Claude Code session on this host: the task it was started on, what it did last, and its running agents.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-11-30
Status: ad-hoc -- investigation (is a concurrent session already working this session's tasks?)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-29_run-tests-rollout-cascor-client-and-worker-landed-engine-0-10-1-next.md

Why a script: on 2026-11-30 a session was started on a handoff two generations stale while the arc's owner was
live, and the Overtoad asked it to ensure no concurrent session was working its tasks. Answering took a dozen
manual steps, and the command guard refuses an inline heredoc that reads files outside the worktree.

Sources, all under ``~/.claude``:

* ``sessions/<pid>.json``: one per live session, with ``name`` (the name ListAgents shows), ``sessionId``,
  ``cwd`` and ``status`` (``busy`` or ``idle``).
* ``projects/*/<sessionId>.jsonl``: the transcript. Its first user prompt that is not a harness block is
  usually the handoff the session was started on.
* ``projects/*/<sessionId>/subagents/agent-*.meta.json``, beside each agent's ``.jsonl``: the session's
  subagents, with ``agentType`` and ``description``. A ``busy`` session whose own transcript has gone quiet
  may be waiting on these; a recent write to an agent's ``.jsonl`` means that agent is still working.

For each session it prints the first prompt (and the next one when the first is a short greeting such as
"Hello World, Claude!"), the last ``--texts`` assistant texts and ``--tools`` tool calls
(UTC), the subagents written to within ``--agent-minutes``, and, for each ``--grep PATTERN`` (repeatable), how
many transcript lines match and the newest match's time. The session running the scan is marked; it is found
from ``CLAUDE_CODE_SESSION_ID``, else from the parent-process chain (Linux ``/proc``).

For one transcript in depth (its last texts and any open AskUserQuestion), use
``util/ad-hoc/2026-10-30_transcript_last_assistant_texts.py``.

Usage::

    python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py
    python3 util/ad-hoc/2026-11-30_peer_session_task_scan.py --grep 'run_tests|ci-tools-v0\\.10' --only squid

Read-only: writes nothing. Exit 0 always, unless the arguments are bad.
"""

import argparse
import datetime
import glob
import json
import os
import re
import sys
import time

CLAUDE_DIR = os.path.join(os.path.expanduser("~"), ".claude")
SESSIONS_DIR = os.path.join(CLAUDE_DIR, "sessions")
PROJECTS_DIR = os.path.join(CLAUDE_DIR, "projects")
PROMPT_CHARS = 700
TEXT_CHARS = 600
TOOL_CHARS = 200
# A first prompt shorter than this ("Hello World, Claude!") is a greeting, so the next prompt is shown as well.
GREETING_CHARS = 80


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def mtime_of(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return None


def stamp(epoch, now):
    if epoch is None:
        return "?"
    text = datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return "%s (%d min ago)" % (text, max(0, int((now - epoch) // 60)))


def pid_running(pid):
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def ancestor_pids():
    """This process and its ancestors, from Linux ``/proc``; only this process where ``/proc`` is absent."""
    seen = set()
    pid = os.getpid()
    while pid > 1 and pid not in seen:
        seen.add(pid)
        try:
            with open("/proc/%d/stat" % pid, encoding="utf-8") as fh:
                stat = fh.read()
        except OSError:
            break
        # The command name (field 2) may hold spaces and parentheses: ppid is the 2nd field after the LAST ")".
        try:
            pid = int(stat.rsplit(")", 1)[1].split()[1])
        except (IndexError, ValueError):
            break
    return seen


def block_texts(content):
    if isinstance(content, str):
        return [content]
    out = []
    for block in content or []:
        if isinstance(block, dict) and block.get("type") == "text":
            out.append(block.get("text", ""))
    return out


def is_task_prompt(text):
    """A user prompt, not a harness block (system reminders, command echoes, task notifications)."""
    return bool(text) and (not text.startswith("<") or text.startswith("<pasted_content"))


def tool_summary(block):
    inp = block.get("input") or {}
    for key in ("description", "command", "prompt", "file_path", "query", "to"):
        value = inp.get(key)
        if value:
            return "%s=%s" % (key, str(value).replace("\n", " ")[:TOOL_CHARS])
    return ""


def scan(transcript, texts_n, tools_n, patterns):
    """(prompts, texts, tools, hits): prompts = the first task prompt, plus the next when the first is a greeting."""
    prompts = []
    texts = []
    tools = []
    compiled = [(p, re.compile(p)) for p in patterns]
    hits = {p: [0, None] for p in patterns}
    with open(transcript, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                rec = None
            if not isinstance(rec, dict):
                rec = None
            for p, rx in compiled:
                if rx.search(line):
                    hits[p][0] += 1
                    if rec is not None and rec.get("timestamp"):
                        hits[p][1] = rec["timestamp"]
            if rec is None:
                continue
            msg = rec.get("message") or {}
            when = rec.get("timestamp", "")
            if rec.get("type") == "user" and not rec.get("isMeta") and (not prompts or (len(prompts) == 1 and len(prompts[0][1]) < GREETING_CHARS)):
                text = " ".join(block_texts(msg.get("content"))).strip()
                if is_task_prompt(text):
                    prompts.append((when, text[:PROMPT_CHARS]))
            elif rec.get("type") == "assistant":
                for block in msg.get("content") or []:
                    if not isinstance(block, dict):
                        continue
                    if block.get("type") == "text" and block.get("text", "").strip():
                        texts.append((when, block["text"].replace("\n", " | ")[:TEXT_CHARS]))
                    elif block.get("type") == "tool_use":
                        tools.append((when, block.get("name"), tool_summary(block)))
    return prompts, texts[-texts_n:] if texts_n else [], tools[-tools_n:] if tools_n else [], hits


def subagents(transcript, minutes, now):
    """(recent, older): recent = sorted (mtime, agentType, description) written to within ``minutes``."""
    folder = transcript[: -len(".jsonl")]
    recent = []
    older = 0
    for meta_path in glob.glob(os.path.join(folder, "subagents", "agent-*.meta.json")):
        written = mtime_of(meta_path[: -len(".meta.json")] + ".jsonl") or mtime_of(meta_path)
        if written is None or now - written > minutes * 60:
            older += 1
            continue
        meta = load_json(meta_path) or {}
        recent.append((written, meta.get("agentType", "?"), meta.get("description", "?")))
    return sorted(recent), older


def matches(rec, wanted):
    hay = " ".join(str(rec.get(k, "")) for k in ("name", "sessionId", "cwd"))
    return any(w in hay for w in wanted)


def main():
    parser = argparse.ArgumentParser(description=(__doc__ or "Scan live Claude sessions.").strip().splitlines()[0])
    parser.add_argument("--texts", type=int, default=2, help="assistant texts to show per session (default 2)")
    parser.add_argument("--tools", type=int, default=5, help="tool calls to show per session (default 5)")
    parser.add_argument("--agent-minutes", type=int, default=60, help="show subagents written to within this many minutes (default 60)")
    parser.add_argument("--grep", action="append", default=[], help="regex to count per transcript (repeatable)")
    parser.add_argument("--only", action="append", default=[], help="substring of the name, session id or cwd to include (repeatable)")
    parser.add_argument("--all", action="store_true", help="include idle sessions too")
    args = parser.parse_args()
    for pattern in args.grep:
        try:
            re.compile(pattern)
        except re.error as exc:
            parser.error("bad --grep %r: %s" % (pattern, exc))

    now = time.time()
    own_id = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    own_pids = ancestor_pids()
    records = [r for r in (load_json(p) for p in glob.glob(os.path.join(SESSIONS_DIR, "*.json"))) if isinstance(r, dict) and r.get("sessionId")]
    records.sort(key=lambda r: r.get("startedAt") or 0)
    shown = 0
    for rec in records:
        if args.only and not matches(rec, args.only):
            continue
        if not args.all and rec.get("status") != "busy":
            continue
        shown += 1
        sid = rec["sessionId"]
        marks = []
        if sid == own_id or rec.get("pid") in own_pids:
            marks.append("(this session)")
        if not pid_running(rec.get("pid")):
            marks.append("(pid not running)")
        print("=" * 110)
        print("%s  [%s]  status=%s  pid=%s %s" % (rec.get("name", "?"), sid, rec.get("status"), rec.get("pid"), " ".join(marks)))
        print("  cwd: %s" % rec.get("cwd"))
        found = glob.glob(os.path.join(PROJECTS_DIR, "*", sid + ".jsonl"))
        if not found:
            print("  (no transcript found)")
            continue
        transcript = max(found, key=lambda p: mtime_of(p) or 0)
        print("  transcript last written: %s" % stamp(mtime_of(transcript), now))
        prompts, texts, tools, hits = scan(transcript, args.texts, args.tools, args.grep)
        if not prompts:
            print("  FIRST PROMPT: (none)")
        for label, (when, text) in zip(("FIRST PROMPT", "NEXT PROMPT"), prompts):
            print("  %s %s: %s" % (label, when, text.replace("\n", " | ")))
        for when, text in texts:
            print("  TEXT %s: %s" % (when, text))
        for when, name, summary in tools:
            print("  TOOL %s: %s %s" % (when, name, summary))
        recent, older = subagents(transcript, args.agent_minutes, now)
        for written, kind, description in recent:
            print("  AGENT last written %s: %s -- %s" % (stamp(written, now), kind, description))
        if older:
            print("  (%d older subagent(s), not written to within %d min)" % (older, args.agent_minutes))
        for pattern, (count, last) in hits.items():
            print("  GREP %r: %d line(s), newest %s" % (pattern, count, last or "-"))
    if not shown:
        print("no %ssession matched" % ("" if args.all else "busy "))
    return 0


if __name__ == "__main__":
    sys.exit(main())
