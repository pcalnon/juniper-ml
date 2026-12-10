# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_record_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): for one session transcript given by its full path, print its record count and the ``type``
and ``timestamp`` keys of its first and last N records (default 5), with their line numbers, and nothing else, so that
the brief can give a transcript's span without reading its content. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_record_times.py <transcript.jsonl> [N]
"""

import json
import sys
from pathlib import Path


def main():
    path = Path(sys.argv[1])
    n_show = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    rows = []
    with path.open(encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                rows.append((n, "(unparsed)", ""))
                continue
            rows.append((n, str(rec.get("type")), str(rec.get("timestamp") or "")))
    print(f"{path.name}: {len(rows)} records")
    for n, typ, ts in rows[:n_show]:
        print(f"  first {n} {typ} {ts}")
    for n, typ, ts in rows[-n_show:]:
        print(f"  last  {n} {typ} {ts}")


if __name__ == "__main__":
    main()
