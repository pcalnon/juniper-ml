# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_sessions/tx_meta.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each transcript: its record count, the first and last `timestamp`, the counts of each record `type`, the last
`relocated` record's line, and each plain-string `user` record's line, timestamp, length, isCompactSummary flag and
whether it contains `merge approval granted` (case-insensitive and exact-case flags). Prints no prompt text
(Lane 16P-R33A, sessions fork; the common brief permits exactly these keys).

Usage: python3 -B tx_meta.py <transcript.jsonl> [...]
"""

import json
import sys
from collections import Counter
from pathlib import Path


def main():
    for path in sys.argv[1:]:
        types, stamps, relocated, plain = Counter(), [], [], []
        n = 0
        with open(path, encoding="utf-8") as fh:
            for n, raw in enumerate(fh, 1):
                try:
                    rec = json.loads(raw)
                except ValueError:
                    types["<unparsed>"] += 1
                    continue
                t = rec.get("type")
                types[t] += 1
                if rec.get("timestamp"):
                    stamps.append((rec["timestamp"], n))
                if t == "relocated":
                    relocated.append(n)
                msg = rec.get("message")
                if t == "user" and isinstance(msg, dict) and isinstance(msg.get("content"), str):
                    s = msg["content"]
                    plain.append((n, rec.get("timestamp"), len(s), bool(rec.get("isCompactSummary")),
                                  "merge approval granted" in s, "merge approval granted" in s.lower()))
        print(f"== {Path(path).name}: {n} records; first ts {min(stamps)[0] if stamps else None}; last ts {max(stamps)[0] if stamps else None} (line {max(stamps)[1] if stamps else None})")
        print(f"   types: {dict(types)}")
        print(f"   relocated: {len(relocated)}; last at line {relocated[-1] if relocated else None} of {n}")
        for p in plain:
            print(f"   plain user line {p[0]} {p[1]} len {p[2]} compact {p[3]} approval(exact) {p[4]} approval(anycase) {p[5]}")


if __name__ == "__main__":
    main()
