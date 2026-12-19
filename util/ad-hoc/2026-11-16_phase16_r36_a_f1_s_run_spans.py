# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/run_spans.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: for each Bash command in a transcript (up to a bound) that runs a script by an interpreter word directly
followed by a path, collect the script names matching a regex, with the first and last time each ran (assistant
records only, which carry timestamps), and the overall span. Prints names, counts and times only, never command text.

Usage: python3 -B run_spans.py <transcript> <to ISO> <name regex>
Writes nothing.
"""

import json
import re
import sys


def main():
    path, hi, rx = sys.argv[1], sys.argv[2], re.compile(sys.argv[3])
    run = re.compile(r"(?<![\w./-])(?:python3?(?: -[BIu])*|bash) +(\S+)")
    seen = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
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
                    for m in run.finditer(cmd):
                        target = m.group(1).rsplit("/", 1)[-1]
                        if rx.search(target):
                            s = seen.setdefault(target, [ts, ts, 0, n, n])
                            s[0], s[1] = min(s[0], ts), max(s[1], ts)
                            s[2] += 1
                            s[4] = n
    for k in sorted(seen):
        a, b, c, l1, l2 = seen[k]
        print(f"{k:34s} runs {c:3d}  first {a} (line {l1})  last {b} (line {l2})")
    if seen:
        print("span:", min(v[0] for v in seen.values()), "to", max(v[1] for v in seen.values()), f"({len(seen)} names)")


if __name__ == "__main__":
    main()
