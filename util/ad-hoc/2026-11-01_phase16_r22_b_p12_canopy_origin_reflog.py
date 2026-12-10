#!/usr/bin/env python3
# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p12_canopy_origin_reflog.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p12: canopy's origin/main reflog, read as a file (the common brief allows canopy's .git/logs/
files). Prints old and new sha (8), the UTC time and the message's first words for entries from 2026-10-29 on.
The identity in each entry is never printed.
"""
import datetime as dt
from pathlib import Path  # added by 2026-10-24_phase16_home_path_literal_rewrite.py

PATH = str(Path.home()) + "/Development/python/Juniper/juniper-canopy/.git/logs/refs/remotes/origin/main"


def main():
    with open(PATH, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            head, _, msg = line.rstrip("\n").partition("\t")
            parts = head.split()
            when = dt.datetime.fromtimestamp(int(parts[-2]), dt.timezone.utc)
            if when >= dt.datetime(2026, 10, 29, tzinfo=dt.timezone.utc):
                print(f"{when.strftime('%Y-%m-%dT%H:%M:%SZ')} {parts[0][:8]} -> {parts[1][:8]}  {' '.join(msg.split()[:4])}")


if __name__ == "__main__":
    main()
