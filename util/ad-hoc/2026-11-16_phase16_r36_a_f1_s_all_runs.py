# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/all_runs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: every script path a transcript's Bash commands run with an interpreter (python3 [-B|-I]... / bash
followed by a path ending .py or .bash), up to a bound, grouped by directory, with first time and count. Prints
paths, counts and times only, never command text. Writes nothing.

Usage: python3 -B all_runs.py <to ISO> <transcript> [<transcript> ...]
"""

import collections
import json
import re
import sys
from pathlib import Path

RUN = re.compile(r"(?<![\w./-])(?:python3?(?: -[BIuc]\b)*|bash) +(?:-[a-z]+ +)*(\S+\.(?:py|bash))\b")


def norm(p):
    p = p.strip("'\"")
    k = p.find("/tmp/phase16-round")
    if k >= 0:
        return p[k + 1:]
    k = p.find("util/")
    if k >= 0 and "/util/" in p:
        return p[p.find("/util/") + 1:]
    return p


def main():
    hi = sys.argv[1]
    seen = {}
    for t in sys.argv[2:]:
        tag = Path(t).stem[:14]
        with open(t, encoding="utf-8", errors="replace") as fh:
            for n, row in enumerate(fh, 1):
                if '"Bash"' not in row:
                    continue
                rec = json.loads(row)
                ts = rec.get("timestamp")
                if not ts or ts > hi or rec.get("type") != "assistant":
                    continue
                for p in (rec.get("message") or {}).get("content") or []:
                    if isinstance(p, dict) and p.get("type") == "tool_use" and p.get("name") == "Bash":
                        cmd = (p.get("input") or {}).get("command", "")
                        for m in RUN.finditer(cmd):
                            path = norm(m.group(1))
                            s = seen.setdefault(path, [ts, 0, tag, n])
                            s[1] += 1
                            if ts < s[0]:
                                s[0], s[2], s[3] = ts, tag, n
    groups = collections.defaultdict(list)
    for path, (ts, c, tag, n) in seen.items():
        d = path.rsplit("/", 1)[0] if "/" in path else "."
        groups[d].append((path, ts, c, tag, n))
    for d in sorted(groups):
        print(f"== {d}: {len(groups[d])}")
        if not d.endswith("/o") and not d.startswith("util"):
            for path, ts, c, tag, n in sorted(groups[d]):
                print(f"    {path}  x{c}  first {ts} {tag} line {n}")


if __name__ == "__main__":
    main()
