#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_port_defaults.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: for each extracted script, print the lines that default a port to 8051/8101/8202
and the lines that start a server (uvicorn, python main.py, nohup, Popen/subprocess of a server), with line numbers.

Usage: p02_port_defaults.py <dir of extracted scripts>
Reads files only; runs nothing.
"""
import re
import sys
from pathlib import Path

PORT = re.compile(r"(?<![0-9])(8051|8101|8202)(?![0-9])")
DEFAULT = re.compile(r"(:-|\bdefault\b|=\s*\"?\$\{?[A-Z_]*:-|PORT\s*=|port\s*=|--port)", re.I)
START = re.compile(r"(uvicorn|main\.py|nohup|Popen|subprocess\.(run|call|check_call)|isolated_stack\.bash\s+--up|--up\b|exec\s)")


def main():
    root = Path(sys.argv[1])
    for f in sorted(root.iterdir()):
        if not f.is_file():
            continue
        lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        hits = []
        for i, ln in enumerate(lines, 1):
            s = ln.strip()
            if s.startswith("#") and not PORT.search(s):
                continue
            p = PORT.search(ln)
            st = START.search(ln)
            if (p and DEFAULT.search(ln)) or (st and not s.startswith("#")):
                tag = ("P" if p else "-") + ("S" if st else "-")
                hits.append(f"  {i:4d} {tag} {s[:150]}")
        if hits:
            print(f"== {f.name}")
            print("\n".join(hits[:40]))
            if len(hits) > 40:
                print(f"  ... {len(hits) - 40} more")


if __name__ == "__main__":
    main()
