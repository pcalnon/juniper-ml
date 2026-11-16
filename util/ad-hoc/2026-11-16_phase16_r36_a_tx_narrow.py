# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tx_narrow.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R36A probe: narrow reads of a session transcript (JSON lines), printing no prompt or assistant text.

Usage:
  python3 -B tx_narrow.py <transcript> lines <n> [<n> ...]
      for each line: its type, timestamp and top-level keys; for a user record whose message content is a plain
      string, its length, its origin kind (the `origin` key's `kind`, or its type), its isCompactSummary flag and
      whether the string contains "merge approval granted"; for an assistant record, each tool_use part's name and,
      for Agent / SendMessage calls, subagent_type, description and the prompt's or message's length.
  python3 -B tx_narrow.py <transcript> bash <from ISO> <to ISO>
      the line, timestamp and command input of each Bash tool_use part, and the file_path of each Edit / Write call,
      with timestamps in [from, to].
  python3 -B tx_narrow.py <transcript> users <to ISO>
      for each plain-string user record up to <to>: line, timestamp, length, origin kind, isCompactSummary.
Writes nothing.
"""

import json
import sys

PHRASE = "merge approval granted"


def origin_kind(rec):
    o = rec.get("origin")
    if isinstance(o, dict):
        return o.get("kind", "dict:" + ",".join(sorted(o)))
    return type(o).__name__ if o is not None else "-"


def parts(rec):
    msg = rec.get("message") or {}
    c = msg.get("content")
    return c if isinstance(c, list) else []


def main():
    path, mode = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as fh:
        rows = fh.readlines()
    if mode == "lines":
        for n in map(int, sys.argv[3:]):
            rec = json.loads(rows[n - 1])
            out = f"line {n}: type={rec.get('type')} ts={rec.get('timestamp')} keys={sorted(rec)}"
            msg = rec.get("message") or {}
            if rec.get("type") == "user" and isinstance(msg.get("content"), str):
                s = msg["content"]
                out += f" | plain string len={len(s)} origin={origin_kind(rec)} compact={rec.get('isCompactSummary') is True} has_phrase={PHRASE in s}"
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use":
                    inp = p.get("input") or {}
                    out += f" | tool_use {p.get('name')}"
                    if p.get("name") in ("Agent", "Task", "SendMessage"):
                        body = inp.get("prompt") or inp.get("message") or ""
                        out += f" subagent_type={inp.get('subagent_type')} description={inp.get('description')!r} len={len(body) if isinstance(body, str) else '?'}"
            print(out)
    elif mode == "bash":
        lo, hi = sys.argv[3], sys.argv[4]
        for n, row in enumerate(rows, 1):
            rec = json.loads(row)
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
    elif mode == "users":
        hi = sys.argv[3]
        for n, row in enumerate(rows, 1):
            rec = json.loads(row)
            ts = rec.get("timestamp") or ""
            if ts > hi:
                break
            msg = rec.get("message") or {}
            if rec.get("type") == "user" and isinstance(msg.get("content"), str):
                print(f"{n} {ts} len={len(msg['content'])} origin={origin_kind(rec)} compact={rec.get('isCompactSummary') is True}")


if __name__ == "__main__":
    main()
