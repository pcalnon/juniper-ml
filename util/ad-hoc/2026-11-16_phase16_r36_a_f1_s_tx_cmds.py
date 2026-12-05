# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/tx_cmds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: the narrow transcript reads the common brief allows, for sessions 74ae8526 and 71f42d9f and their forks.

Usage:
  python3 -B tx_cmds.py <transcript> lines <to ISO> <n> [<n> ...]
      for each line (refused if its timestamp is after <to>): its type and timestamp, and for each tool_use part its
      name, and the command input of a Bash call or the file_path of an Edit / Write call.
  python3 -B tx_cmds.py <transcript> grep <to ISO> <needle> [<needle> ...]
      the line, timestamp and command input of each Bash tool_use part up to <to> whose command holds any needle,
      and the line, timestamp and file_path of each Edit / Write call whose path holds one.
Prints no prompt or assistant text; drops every printed line that holds "@". Writes nothing.
"""

import json
import sys


def parts(rec):
    c = (rec.get("message") or {}).get("content")
    return c if isinstance(c, list) else []


def clean(s):
    return "\n".join(ln for ln in str(s).split("\n") if "@" not in ln)


def main():
    path, mode, hi = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(path, encoding="utf-8", errors="replace") as fh:
        rows = fh.readlines()
    if mode == "lines":
        for n in map(int, sys.argv[4:]):
            rec = json.loads(rows[n - 1])
            ts = rec.get("timestamp") or ""
            if ts and ts > hi:
                print(f"line {n}: {ts} after the bound, not printed")
                continue
            print(f"line {n}: type={rec.get('type')} ts={ts or None}")
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use":
                    inp = p.get("input") or {}
                    if p.get("name") == "Bash":
                        print(f"    Bash: {clean(inp.get('command'))}")
                    elif p.get("name") in ("Edit", "Write"):
                        print(f"    {p.get('name')}: {inp.get('file_path')}")
                    else:
                        print(f"    tool_use {p.get('name')}")
    elif mode == "grep":
        needles = sys.argv[4:]
        for n, row in enumerate(rows, 1):
            if not any(x in row for x in needles):
                continue
            rec = json.loads(row)
            ts = rec.get("timestamp") or ""
            if ts and ts > hi:
                continue
            for p in parts(rec):
                if isinstance(p, dict) and p.get("type") == "tool_use":
                    inp = p.get("input") or {}
                    if p.get("name") == "Bash" and any(x in str(inp.get("command")) for x in needles):
                        print(f"{n} {ts or None} BASH {clean(inp.get('command'))!r}")
                    elif p.get("name") in ("Edit", "Write") and any(x in str(inp.get("file_path")) for x in needles):
                        print(f"{n} {ts or None} {p.get('name')} {inp.get('file_path')}")


if __name__ == "__main__":
    main()
