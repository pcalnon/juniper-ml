# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_prescreen_kinds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): summarise a CodeQL prescreen output (``path:line: kind: message`` lines) by
alert kind and by lane (``_r33_a_`` / ``_r33_b_`` / ``_r33_o_``), with each kind's files, so that the archive section
names the 47 predicted alerts in 37 probes by what they were. Reads one prescreen output; writes nothing. Usage:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_prescreen_kinds.py <prescreen output>
"""

import re
import sys
from collections import defaultdict
from pathlib import Path

LINE = re.compile(r"^(?P<path>\S+\.py):(?P<line>\d+): (?P<kind>[a-z-]+): ")


def main():
    by_kind = defaultdict(list)
    for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        m = LINE.match(ln)
        if m:
            by_kind[m.group("kind")].append((m.group("path"), int(m.group("line"))))
    files = set()
    for kind, hits in sorted(by_kind.items()):
        lanes = defaultdict(set)
        for path, _n in hits:
            lane = re.search(r"_r\d+_([abo])_", path)
            lanes[lane.group(1) if lane else "?"].add(path)
            files.add(path)
        names = sorted({re.sub(r"^.*_r\d+_", "", Path(p).stem) for p, _ in hits})
        print(f"{kind}: {len(hits)} alerts in {len(set(p for p, _ in hits))} files; by lane " + ", ".join(f"{k} {len(v)}" for k, v in sorted(lanes.items())))
        print("   " + ", ".join(names))
    print(f"TOTAL {sum(len(v) for v in by_kind.values())} alerts in {len(files)} files")


if __name__ == "__main__":
    main()
