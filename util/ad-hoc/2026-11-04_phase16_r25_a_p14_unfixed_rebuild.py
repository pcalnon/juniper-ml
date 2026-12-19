#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25A (replay and re-derivation of round 24's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p14_unfixed_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25A probe 14: write each of round 24's 31 archived lane probes as the archiver wrote it BEFORE the CodeQL
fixer ran (its scratch source under the archiver's header, the same shebang rule), into an output directory, so that
the prescreen can be run on them to re-derive the fixer's prediction (4 alerts in 4 files).
Usage: python3 p14_unfixed_rebuild.py <arch_dir> <round24 tmp dir> <out_dir>"""
import re
import sys
from pathlib import Path

arch, r24, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
SRC = {"a": r24 / "lane16PR24A", "b": r24 / "lane16PR24B"}
H1 = re.compile(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '([ab])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '(.+)'; content unchanged below this header\.$")
n = 0
for f in sorted(arch.glob("2026-11-03_phase16_r24_[ab]_*.py")):
    lines = f.read_text(encoding="utf-8").split("\n")
    off = 1 if lines[0].startswith("#!") else 0
    m1, m2 = H1.match(lines[off]), H2.match(lines[off + 1])
    date, rnd, label, lane = m1.groups()
    rel = m2.group(1)
    body = (SRC[lane] / rel).read_text(encoding="utf-8")
    shebang = ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    head = (
        f"# Archived {date}: Phase 16 review, round {rnd}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )
    (out / f.name).write_text(shebang + head + body, encoding="utf-8")
    n += 1
print(f"wrote {n} unfixed rebuilds to {out}")
