#!/usr/bin/env python3
# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24B (adversarial on round 23's changes: the demo legs' copies and their keeping, the legs' control stream and its REST fallback, O13's citing files and seconds, round 22's corrected record, the outputs rule's report logs, #2360's third conflict, the banners, the G5 account, the records and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p09_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24B p09: list line-number citations into the seven files round 23 changed.

For each document given, join paragraphs and find every backticked `:N` or `:N-M` whose nearby preceding text (within
120 characters) names one of: the ledger (ledger, this ledger, `:1xxxx` five-digit), h1025, the parent (parent, O13's
file), the PR body draft, probe_archive_runs / archive record, r21rp / round-21 handoff, r22rp / round-22 handoff.
Prints doc:paragraph-line, the matched target guess, the cited span and context. A first-pass lead list only."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from p08_para_sweep import paragraphs  # noqa: E402

TARGETS = [
    ("ledger", re.compile(r"(ledger|EVIDENCE\.md|Consensus record|item 29|item 35)", re.I)),
    ("h1025", re.compile(r"(h1025|items-35-37-next)", re.I)),
    ("parent", re.compile(r"(parent|canopy-consolidated|O13)", re.I)),
    ("prbody", re.compile(r"(PR body|pr_body_draft)", re.I)),
    ("archive", re.compile(r"(archive record|probe_archive_runs)", re.I)),
    ("r21rp", re.compile(r"(r21rp|round-21 handoff|round21-reports-in)", re.I)),
    ("r22rp", re.compile(r"(r22rp|round-22 handoff|round22-reports-in)", re.I)),
]
CITE = re.compile(r"`:(\d{1,5})(?:-(\d{1,5}))?`")


def main():
    for doc in sys.argv[1:]:
        name = Path(doc).name
        for ln, para in paragraphs(Path(doc).read_text(errors="replace")):
            for m in CITE.finditer(para):
                pre = para[max(0, m.start() - 120): m.start()]
                hits = [t for t, rx in TARGETS if rx.search(pre)]
                n = int(m.group(1))
                if n >= 10000:
                    hits = hits or ["ledger?"]
                if not hits:
                    continue
                print(f"{name}:{ln}: {','.join(hits)} :{m.group(1)}{'-' + m.group(2) if m.group(2) else ''} | ...{pre[-90:]}`{m.group(0)[1:-1]}`{para[m.end(): m.end() + 40]}...")


if __name__ == "__main__":
    main()
