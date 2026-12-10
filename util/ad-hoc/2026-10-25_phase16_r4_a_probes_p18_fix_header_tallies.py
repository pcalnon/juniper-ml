# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p18_fix_header_tallies.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p18: tally, per round, the CodeQL-fix header lines of the archived Phase 16 probes at 45f3281f:
files fixed, open() closed, imports dropped, names renamed. probe_archive_runs.md records round 1: 45 in 26 files
(35 open(), 6 imports, 4 renames); round 2: 18 (12 open(), 4 imports, 2 renames); round 3: 3 in 2 files (1, 1, 1)."""
import re
from pathlib import Path

T45 = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A/trees/t_45f3281f/util/ad-hoc")
for rnd in ("r1", "r2", "r3"):
    files = opens = imps = ren = 0
    for p in sorted(T45.glob(f"2026-10-2[0-9]_phase16_{rnd}_*.py")):
        hdr = next((ln for ln in p.read_text(encoding="utf-8").split("\n")[:6] if ln.startswith("# CodeQL fixes by")), None)
        if not hdr:
            continue
        files += 1
        opens += int(re.search(r": (\d+) open\(\) closed", hdr).group(1))
        m = re.search(r"dropped import\(s\): (.*?)(?:; renamed|\.$)", hdr)
        if m:
            imps += len(re.findall(r"(?:^|, )[\w.]+(?= \(from|,|$)", m.group(1)))
        m = re.search(r"renamed: (.*)\.$", hdr)
        if m:
            ren += m.group(1).count("->")
    print(f"{rnd}: fixed files {files}; open() {opens}; imports {imps}; renames {ren}; total {opens + imps + ren}")
