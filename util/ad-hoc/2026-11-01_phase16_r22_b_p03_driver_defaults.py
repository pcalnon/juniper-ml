#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_driver_defaults.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p03: list every default in the extracted util/ad-hoc/e2e_* drivers that names a Juniper port
or a /tmp path.

Usage: p03_driver_defaults.py <dir with util/ad-hoc/*.txt extractions>
Prints file:line and the matched default only (the line is code, not a log).
"""
import os
import re
import sys

PORTS = ("8051", "8052", "8053", "8058", "8059", "8101", "8202", "8211", "8100", "8201", "8050")
# a default: os.environ.get("X", "..."), os.getenv("X", "..."), ${X:-...}, X="${X:-...}", argparse default=
DEFAULT_RX = re.compile(
    r"""(environ\.get\(\s*["'](?P<v1>[A-Z0-9_]+)["']\s*,\s*(?P<d1>[^)]*)\))"""
    r"""|(getenv\(\s*["'](?P<v2>[A-Z0-9_]+)["']\s*,\s*(?P<d2>[^)]*)\))"""
    r"""|(\$\{(?P<v3>[A-Z0-9_]+):-(?P<d3>[^}]*)\})"""
    r"""|(default\s*=\s*(?P<d4>["'][^"']*["']))"""
)


def main():
    root = os.path.join(sys.argv[1], "util", "ad-hoc")
    for name in sorted(os.listdir(root)):
        if not name.startswith("e2e_"):
            continue
        path = os.path.join(root, name)
        with open(path, encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh, 1):
                for m in DEFAULT_RX.finditer(line):
                    var = m.group("v1") or m.group("v2") or m.group("v3") or "(argparse)"
                    dflt = m.group("d1") or m.group("d2") or m.group("d3") or m.group("d4") or ""
                    if any(p in dflt for p in PORTS) or "/tmp" in dflt:
                        print(f"{name[:-4]}:{i}: {var} -> {dflt.strip()[:120]}")
                # bare literals of a live leg's port, outside a default
                for p in ("8052", "8053", "8058", "8059"):
                    if p in line and not DEFAULT_RX.search(line):
                        s = line.strip()
                        if not s.startswith("#"):
                            print(f"{name[:-4]}:{i}: LITERAL {p}: {s[:140]}")
                        else:
                            print(f"{name[:-4]}:{i}: COMMENT {p}")


if __name__ == "__main__":
    main()
