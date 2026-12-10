# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/agent_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: a transcript's Agent / Task / SendMessage calls up to a bound: line, timestamp, name, subagent_type,
description and the prompt's or message's length (never its text). Writes nothing.

Usage: python3 -B agent_calls.py <transcript> <to ISO>
"""

import json
import sys


def main():
    path, hi = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, row in enumerate(fh, 1):
            if '"Agent"' not in row and '"SendMessage"' not in row and '"Task"' not in row:
                continue
            rec = json.loads(row)
            ts = rec.get("timestamp")
            if not ts or ts > hi or rec.get("type") != "assistant":
                continue
            for p in (rec.get("message") or {}).get("content") or []:
                if isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") in ("Agent", "Task", "SendMessage"):
                    inp = p.get("input") or {}
                    body = inp.get("prompt") or inp.get("message") or ""
                    print(f"{n} {ts} {p.get('name')} type={inp.get('subagent_type')} desc={inp.get('description')!r} to={inp.get('to') or inp.get('agent_id') or inp.get('name')} len={len(body) if isinstance(body, str) else '?'}")


if __name__ == "__main__":
    main()
