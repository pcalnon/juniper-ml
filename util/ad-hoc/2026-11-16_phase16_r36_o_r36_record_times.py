# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_record_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): for one session transcript given by its full path, print its record count and the ``type``
and ``timestamp`` keys of its first and last N records (default 5), with their line numbers, and nothing else, so that
the brief can give a transcript's span without reading its content. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_record_times.py <transcript.jsonl> [N]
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
