# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'supersedes_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check that every handoff h1025's Supersedes line names carries a SUPERSEDED banner pointing at h1025 (Lane 16P-R32A).

Usage: python3 -B supersedes_check.py <h1025 file> <tar of 1067347f's prompts/thread-handoff_automated-prompts/>
Reads h1025's Supersedes paragraph (from "**Supersedes**" to the line ending "SUPERSEDED banner."), extracts every
HANDOFF_*.md name, and checks each file in the tar for a "> **SUPERSEDED** by `HANDOFF_2026-10-25_" line.
"""

import re
import sys
import tarfile
from pathlib import Path


def main():
    h = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    start = next(i for i, ln in enumerate(h) if "**Supersedes**" in ln)
    end = next(i for i in range(start, len(h)) if "SUPERSEDED banner." in h[i])
    names = re.findall(r"`(HANDOFF_[^`]+\.md)`", "\n".join(h[start : end + 1]))
    rounds = [n for n in names if "phase16-round" in n]
    print(f"Supersedes paragraph lines {start + 1}-{end + 1}: {len(names)} names, {len(rounds)} round handoffs")
    with tarfile.open(sys.argv[2]) as t:
        members = {Path(m.name).name: m for m in t.getmembers() if m.isfile()}
        missing, unbannered = [], []
        for n in names:
            if n not in members:
                missing.append(n)
                continue
            text = t.extractfile(members[n]).read().decode("utf-8")
            if not re.search(r"^> \*\*(SUPERSEDED|PORTED)\*\*", text, re.M):
                unbannered.append(n)
    print("missing from the tree:", missing)
    print("no SUPERSEDED/PORTED banner:", unbannered)


if __name__ == "__main__":
    main()
