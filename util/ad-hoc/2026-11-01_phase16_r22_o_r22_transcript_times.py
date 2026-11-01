# Archived 2026-11-01: Phase 16 review, round 22, The orchestrator of round 22 (its round-22 common brief, its report and lane archives with their excludes, its re-derivation of round 22's findings and of #2360's conflicts and the branch's overlap with main, its width gate and compile check, and its building of the round-22 pass with the builder's window-start check, block openers and stop label fixed) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r22_transcript_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Print a session transcript's first and last record times and the record types around a /clear, reading only each
record's ``timestamp`` and ``type`` fields (no message text), for the round-22 handoff's banner: which session wrote
round 22's pass, and when it began. Usage, from the juniper-ml worktree root:
    python3 tmp/phase16-round22/o/r22_transcript_times.py <transcript.jsonl> [<transcript.jsonl> ...]
"""

import json
import sys
from pathlib import Path


def main():
    for path in sys.argv[1:]:
        times, types = [], []
        for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(rec, dict) and rec.get("timestamp"):
                times.append(rec["timestamp"])
                types.append(rec.get("type", "?"))
        name = Path(path).name[:8]
        if not times:
            print(f"{name}: no timestamped record")
            continue
        print(f"{name}: {len(times)} timestamped records; first {times[0]} ({types[0]}), last {times[-1]} ({types[-1]})")


if __name__ == "__main__":
    main()
