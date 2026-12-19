# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_tx.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): the narrow transcript reads the common brief allows, and nothing else.

Usage:
  python3 -B f2_tx.py edits <transcript> <to ISO>
      line, timestamp, tool name and file_path of each Edit / Write / NotebookEdit tool_use part up to <to>.
  python3 -B f2_tx.py bash <transcript> <from ISO> <to ISO>
      line, timestamp and command input of each Bash tool_use part in [from, to]; Edit/Write file_path too.
  python3 -B f2_tx.py agents <transcript> <to ISO>
      line, timestamp, tool name, subagent_type, description and the prompt's or message's LENGTH of each Agent /
      Task / SendMessage tool_use part up to <to>. Never the text.
  python3 -B f2_tx.py users <transcript> <to ISO>
      line, timestamp, origin kind and isCompactSummary flag of each user record whose content is a plain string.
  python3 -B f2_tx.py lastbefore <transcript> <line> <out file>
      write the LAST assistant text record strictly before <line> to <out file>; print its line, time, length and
      sha256 (the drafting fork's last text before its resumption). Prints no text.
Writes nothing but <out file>.
"""

import hashlib
import json
import sys
from pathlib import Path


def origin_kind(rec):
    o = rec.get("origin")
    if isinstance(o, dict):
        return o.get("kind", "dict:" + ",".join(sorted(o)))
    return type(o).__name__ if o is not None else "-"


def parts(rec):
    msg = rec.get("message") or {}
    c = msg.get("content")
    return c if isinstance(c, list) else []


def text_of(rec):
    msg = rec.get("message") or {}
    c = msg.get("content")
    if isinstance(c, str):
        return c
    if not isinstance(c, list):
        return ""
    return "".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")


def rows_of(path):
    with open(path, encoding="utf-8") as fh:
        for n, row in enumerate(fh, 1):
            row = row.strip()
            if row:
                yield n, json.loads(row)


def main():
    mode, path = sys.argv[1], sys.argv[2]
    if mode == "edits":
        hi = sys.argv[3]
        for n, rec in rows_of(path):
            ts = rec.get("timestamp") or ""
            if ts > hi:
                break
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") in ("Edit", "Write", "NotebookEdit"):
                    inp = p.get("input") or {}
                    print(f"{n} {ts} {p.get('name')} {inp.get('file_path') or inp.get('notebook_path')}")
    elif mode == "bash":
        lo, hi = sys.argv[3], sys.argv[4]
        for n, rec in rows_of(path):
            ts = rec.get("timestamp") or ""
            if not (lo <= ts <= hi):
                continue
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use":
                    inp = p.get("input") or {}
                    if p.get("name") == "Bash":
                        print(f"{n} {ts} BASH {inp.get('command')!r}")
                    elif p.get("name") in ("Edit", "Write"):
                        print(f"{n} {ts} {p.get('name')} {inp.get('file_path')}")
    elif mode == "agents":
        hi = sys.argv[3]
        for n, rec in rows_of(path):
            ts = rec.get("timestamp") or ""
            if ts > hi:
                break
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") in ("Agent", "Task", "SendMessage"):
                    inp = p.get("input") or {}
                    body = inp.get("prompt") or inp.get("message") or ""
                    print(f"{n} {ts} {p.get('name')} subagent_type={inp.get('subagent_type')} description={inp.get('description')!r} len={len(body) if isinstance(body, str) else '?'}")
    elif mode == "users":
        hi = sys.argv[3]
        for n, rec in rows_of(path):
            ts = rec.get("timestamp") or ""
            if ts > hi:
                break
            msg = rec.get("message") or {}
            if rec.get("type") == "user" and isinstance(msg.get("content"), str):
                print(f"{n} {ts} origin={origin_kind(rec)} compact={rec.get('isCompactSummary') is True}")
    elif mode == "lastbefore":
        stop, out = int(sys.argv[3]), Path(sys.argv[4])
        last = None
        for n, rec in rows_of(path):
            if n >= stop:
                break
            if rec.get("type") == "assistant":
                t = text_of(rec)
                if t.strip():
                    last = (n, rec.get("timestamp", ""), t)
        if last is None:
            print("none")
            return
        n, ts, t = last
        out.write_text(t if t.endswith("\n") else t + "\n", encoding="utf-8")
        print(f"line {n} ts {ts} len {len(t)} sha256 {hashlib.sha256(t.encode('utf-8')).hexdigest()} -> {out}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
