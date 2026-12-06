# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/g5_statements.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Find every statement of the G5 account (counts of probes rewritten/refused for gate G5) in a tree's living documents.

Prints file:line and a 200-char excerpt for each line that names G5 and a count near it, or that matches the account's
phrasings ("archived probes", "by the tool", "by hand", "G5 account").

Usage: python3 -B g5_statements.py <tree root> [files...]
"""

import re
import sys
from pathlib import Path

PATS = [
    re.compile(r"G5 account"),
    re.compile(r"refused \d+ archived probes"),
    re.compile(r"\b(9[0-9])\b[^.]{0,60}(by the tool|by hand)"),
    re.compile(r"\((9[0-9]) by the tool"),
    re.compile(r"G5 rewrite[^.]{0,80}\b(9[0-9])\b"),
    re.compile(r"\b(9[0-9]) probes\b"),
    re.compile(r"\bat (9[0-9])\b"),
    re.compile(r"\bto (9[0-9])\b[^.]{0,40}G5"),
]


def main():
    root = Path(sys.argv[1])
    for rel in sys.argv[2:]:
        lines = (root / rel).read_text(encoding="utf-8").splitlines()
        for i, ln in enumerate(lines, 1):
            ctx = " ".join(lines[max(0, i - 2) : i + 1])
            if any(p.search(ln) for p in PATS) and ("G5" in ctx or "by the tool" in ln or "archived probes" in ln):
                print(f"{rel.split('/')[-1][:40]}:{i}: {ln.strip()[:230]}")


if __name__ == "__main__":
    main()
