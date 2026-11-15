#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_r33/tx_read.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34B, fork f_r33: the narrow transcript reads the common brief allows, and nothing else.

Modes:
  tx_read.py lines <jsonl> <n,n,...>      for each line: type, timestamp, and for each tool_use part its name and its
                                          `command` input (Bash) or `file_path` input (Edit/Write); no other text.
  tx_read.py bash <jsonl> <until ISO> [pattern]   line, timestamp and command of each Bash tool_use up to <until>;
                                          with a pattern, only commands that contain it (case-sensitive substring).
  tx_read.py types <jsonl> <first> <last>  type and timestamp of each record in the line range.
  tx_read.py prompts <jsonl>              for each `user` record whose content is a plain string: line, timestamp, length,
                                          isCompactSummary, and whether it contains `merge approval granted`. No text.
  tx_read.py count <jsonl>                line count, and the last record's type and timestamp.
Any token that looks like an email address is masked.
"""
import json
import re
import sys

MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
WIDTH = 420


def clean(s):
    s = MAIL.sub("<an email address>", s)
    s = s.replace("\n", " \\n ")
    return s if len(s) <= WIDTH else s[:WIDTH] + f" ...[{len(s)} chars]"


def parts(rec):
    msg = rec.get("message") or {}
    content = msg.get("content")
    if isinstance(content, list):
        for p in content:
            if isinstance(p, dict) and p.get("type") == "tool_use":
                yield p


def show_tool(p):
    name = p.get("name")
    inp = p.get("input") or {}
    if name == "Bash":
        return f"Bash: {clean(str(inp.get('command', '')))}"
    if name in ("Edit", "Write"):
        return f"{name}: file_path={inp.get('file_path')}"
    return f"{name}: (input not printed)"


def main():
    mode, path = sys.argv[1], sys.argv[2]
    if mode == "lines":
        want = set(int(x) for x in sys.argv[3].split(","))
        with open(path, encoding="utf-8") as fh:
            for i, ln in enumerate(fh, 1):
                if i in want:
                    rec = json.loads(ln)
                    print(f"line {i}: type={rec.get('type')} timestamp={rec.get('timestamp')}")
                    for p in parts(rec):
                        print(f"    {show_tool(p)}")
    elif mode == "bash":
        until = sys.argv[3]
        pat = sys.argv[4] if len(sys.argv) > 4 else None
        with open(path, encoding="utf-8") as fh:
            for i, ln in enumerate(fh, 1):
                rec = json.loads(ln)
                ts = rec.get("timestamp") or ""
                if ts and ts > until:
                    continue
                for p in parts(rec):
                    if p.get("name") == "Bash":
                        cmd = str((p.get("input") or {}).get("command", ""))
                        if pat is None or pat in cmd:
                            print(f"{i}\t{ts}\t{clean(cmd)}")
    elif mode == "types":
        a, b = int(sys.argv[3]), int(sys.argv[4])
        with open(path, encoding="utf-8") as fh:
            for i, ln in enumerate(fh, 1):
                if a <= i <= b:
                    rec = json.loads(ln)
                    print(f"line {i}: type={rec.get('type')} timestamp={rec.get('timestamp')}")
    elif mode == "prompts":
        with open(path, encoding="utf-8") as fh:
            for i, ln in enumerate(fh, 1):
                rec = json.loads(ln)
                if rec.get("type") != "user":
                    continue
                content = (rec.get("message") or {}).get("content")
                if isinstance(content, str):
                    print(f"line {i}: timestamp={rec.get('timestamp')} length={len(content)} isCompactSummary={rec.get('isCompactSummary') is True} merge_approval_granted={'merge approval granted' in content}")
    elif mode == "count":
        n = 0
        last = None
        with open(path, encoding="utf-8") as fh:
            for ln in fh:
                n += 1
                last = ln
        rec = json.loads(last) if last else {}
        print(f"{path.rsplit('/', 1)[-1]}: {n} lines; last record type={rec.get('type')} timestamp={rec.get('timestamp')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
