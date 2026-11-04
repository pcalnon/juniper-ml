#!/usr/bin/env python3
# Archived 2026-11-04: Phase 16 review, round 25, Lane 16P-R25B (adversarial on round 24's changes: the demo copies' records, a restarted leg's copy and the restart recipe, item 35, the bar on the trio's ports, O13, the banners, #2360's new head, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R25B probe: find line-number citations into the files round 24 changed, in the living files at c356c26c,
with paragraphs joined so that a citation split across a wrap is still seen. Prints each citation's source line, its
target name, the cited line(s), whether the clause is dated (a sha or 'at writing' within the sentence), and the
target line's first 100 characters at c356c26c.

Usage: p05_cites.py <name>=<path> ...   (names: ledger h1025 parent prdraft archive r21rp r23rp h1103 r24rp)
"""
import re
import sys
from pathlib import Path

ALIASES = {
    "ledger": [r"ledger(?:'s)?", r"this ledger's", r"the ledger's"],
    "h1025": [r"h1025(?:'s)?"],
    "parent": [r"parent(?:'s)?", r"the parent's"],
    "h1103": [r"h1103(?:'s)?"],
    "r23rp": [r"r23rp(?:'s)?"],
    "r21rp": [r"r21rp(?:'s)?"],
    "r24rp": [r"r24rp(?:'s)?"],
}
SHA = re.compile(r"`[0-9a-f]{7,8}`('s)?|at writing|\bdated\b|as of ")


def paragraphs(lines):
    buf, start = [], None
    for i, ln in enumerate(lines, 1):
        if ln.strip() == "" or ln.startswith("#"):
            if buf:
                yield start, " ".join(s.strip() for s in buf)
            buf, start = [], None
            continue
        if start is None:
            start = i
        buf.append(ln)
    if buf:
        yield start, " ".join(s.strip() for s in buf)


def main():
    files = {}
    for arg in sys.argv[1:]:
        k, v = arg.split("=", 1)
        files[k] = Path(v).read_text(encoding="utf-8").splitlines()
    for src, lines in files.items():
        for start, para in paragraphs(lines):
            for tgt, pats in ALIASES.items():
                if tgt not in files:
                    continue
                for pat in pats:
                    for m in re.finditer(pat + r"\s+`:(\d+)(?:-(\d+))?`", para):
                        n = int(m.group(1))
                        # sentence around the match
                        s0 = para.rfind(". ", 0, m.start()) + 1
                        s1 = para.find(". ", m.end())
                        sent = para[s0: s1 if s1 > 0 else len(para)]
                        dated = bool(SHA.search(sent))
                        tl = files[tgt][n - 1][:100] if 0 < n <= len(files[tgt]) else "<out of range>"
                        print(f"{src}@{start}: {m.group(0)!r} dated={dated}\n    -> {tgt}:{n}: {tl.strip()}")


if __name__ == "__main__":
    main()
