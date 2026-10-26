#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'p02_turing_peer.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R7A probe: booleans only. Does the transcript entry at each archived message's line name the peer
`bridge:session_011j1znxy4Jepp12tWeSU5VT`, and under which key path? Prints no transcript value.

usage: p02_turing_peer.py <transcript.jsonl> <line> [<line> ...]
"""

import json
import sys

PEER = "bridge:session_" + "011j1znxy4Jepp12tWeSU5VT"


def strings(obj, path=()):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, path + (k,))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, path + (i,))


def main():
    tr = sys.argv[1]
    wanted = {int(x) for x in sys.argv[2:]}
    with open(tr, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if n not in wanted:
                continue
            entry = json.loads(line)
            hits = []
            for path, s in strings(entry):
                if s == PEER:
                    hits.append("/".join(str(p) if isinstance(p, str) else "#" for p in path) + " (equal)")
                elif PEER in s:
                    hits.append("/".join(str(p) if isinstance(p, str) else "#" for p in path) + " (contained)")
            print(f"line {n}: peer named at {len(hits)} key paths: {hits}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
