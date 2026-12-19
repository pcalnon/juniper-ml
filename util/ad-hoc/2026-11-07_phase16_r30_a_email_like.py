# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'email_like.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Report lines holding an email-like string, with the string itself redacted: prints file, line number, the match's
length and its domain's last label only, and the line with every match replaced by <EMAIL>. Never prints an address.

Usage: python3 -I email_like.py <file> [<file> ...]
"""

import re
import sys
from pathlib import Path

RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")


def main():
    for f in sys.argv[1:]:
        for n, ln in enumerate(Path(f).read_text(encoding="utf-8", errors="replace").split("\n"), 1):
            ms = RX.findall(ln)
            if ms:
                tld = [m.rsplit(".", 1)[-1] for m in ms]
                print(f"{f}:{n}: {len(ms)} match(es), lengths {[len(m) for m in ms]}, tld {tld}: {RX.sub('<EMAIL>', ln)[:160]}")


if __name__ == "__main__":
    main()
