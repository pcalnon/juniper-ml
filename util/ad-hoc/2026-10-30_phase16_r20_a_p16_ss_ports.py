# Archived 2026-10-30: Phase 16 review, round 20, Lane 16P-R20A (replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p16_ss_ports.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R20A probe p16: from a saved ``ss -ltnpH`` output, print for each named port whether it has a listener and
the listener's pids (no process name, no command line).

Usage: python3 p16_ss_ports.py <ss output> <port> [<port> ...]
"""

import re
import sys
from pathlib import Path

rows = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
for port in sys.argv[2:]:
    hits = [r for r in rows if re.search(r"[:\]]" + port + r"\s", r)]
    pids = sorted({int(p) for r in hits for p in re.findall(r"pid=(\d+)", r)})
    print(f":{port} listening={bool(hits)} pids={pids}")
