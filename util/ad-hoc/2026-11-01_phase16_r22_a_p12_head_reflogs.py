# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p12_head_reflogs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: tz -> _tz.
"""Lane 16P-R22A probe 12: the HEAD reflogs of every repository directly under the Juniper directory, read as files
(no git run in them), printing only each entry's old and new sha, its UTC time and its message's first words. The
identity field (name and email) between the shas and the timestamp is never printed.

Usage: python3 p12_head_reflogs.py <Juniper dir> <since, YYYY-MM-DD> <out file>
"""

import datetime as dt
import sys
from pathlib import Path


def main():
    root, since, out_path = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    t0 = dt.datetime.fromisoformat(since).replace(tzinfo=dt.timezone.utc)
    out = []
    for repo in sorted(p for p in root.iterdir() if p.is_dir()):
        log = repo / ".git" / "logs" / "HEAD"
        if not log.is_file():
            continue
        rows = []
        for raw in log.read_text(encoding="utf-8", errors="replace").split("\n"):
            if not raw.strip() or "\t" not in raw:
                continue
            left, msg = raw.split("\t", 1)
            parts = left.split(" ")
            old, new, ts, _tz = parts[0], parts[1], parts[-2], parts[-1]
            when = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc)
            if when < t0:
                continue
            words = " ".join(msg.split()[:7])
            rows.append(f"   {old[:8]} -> {new[:8]}  {when:%Y-%m-%d %H:%M:%SZ}  {words}")
        out.append(f"{repo.name}: {len(rows)} entr{'y' if len(rows) == 1 else 'ies'} since {since}")
        out.extend(rows)
    out_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
