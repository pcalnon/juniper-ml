# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'tx_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For a session transcript (.jsonl), print for the given line numbers ONLY each record's line number, its `type` and
`timestamp` keys, and, for a `user` record whose message content is a plain string, its length, whether its
`isCompactSummary` key is true and whether the string contains 'merge approval granted'. Prints no prompt or message
text. With --plain, lists every such plain-string user record instead. With --count, prints the line count and the
last record's type and timestamp.

Usage: python3 -I tx_lines.py <transcript> [--plain] [--count] [<line> ...]
"""

import json
import sys
from pathlib import Path


def info(n, rec):
    t, ts = rec.get("type"), rec.get("timestamp")
    out = f"line {n}: type={t} timestamp={ts}"
    if t == "user":
        content = (rec.get("message") or {}).get("content")
        if isinstance(content, str):
            out += f" plain-string len={len(content)} compact={rec.get('isCompactSummary') is True} approval={'merge approval granted' in content}"
    # Nothing else of a record is printed (the common brief allows only these keys); an earlier version also printed
    # tool-use names of assistant records, which it should not have.
    return out


def main():
    path = Path(sys.argv[1])
    args = sys.argv[2:]
    want = {int(a) for a in args if a.isdigit()}
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if "--count" in args:
        last = json.loads(lines[-1])
        print(f"{path.name}: {len(lines)} lines; last type={last.get('type')} timestamp={last.get('timestamp')}")
    for n, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            if n in want:
                print(f"line {n}: not JSON")
            continue
        if n in want:
            print(info(n, rec))
        elif "--plain" in args and rec.get("type") == "user" and isinstance((rec.get("message") or {}).get("content"), str):
            print(info(n, rec))


if __name__ == "__main__":
    main()
