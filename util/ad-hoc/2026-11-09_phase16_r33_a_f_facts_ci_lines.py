# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_facts/ci_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""List ci.yml's `python3 -m unittest` lines and find those beyond the regression list (Lane 16P-R33A facts fork).

Usage: python3 -B ci_lines.py <ci.yml> <AGENTS.md>
Prints the count of lines holding the phrase, the lines that do not name a single tests/ module as the
regression step's lines do, whether each extra line's modules are also named by another line, and the
AGENTS.md "full ordered list of N" figure(s).
"""

import re
import sys
from pathlib import Path


def main():
    ci = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    agents = Path(sys.argv[2]).read_text(encoding="utf-8")
    hits = [(i, ln) for i, ln in enumerate(ci, 1) if "python3 -m unittest" in ln]
    print("unittest lines:", len(hits))
    plain = re.compile(r"^\s*(?:-\s+run:\s+)?python3 -m unittest (?:-v )?tests/test_[A-Za-z0-9_]+\.py\s*$")
    mods_by_line = {}
    for i, ln in hits:
        mods_by_line[i] = re.findall(r"tests/test_[A-Za-z0-9_]+\.py", ln)
    odd = [(i, ln) for i, ln in hits if not plain.match(ln)]
    print("lines not of the plain one-module form:", len(odd))
    for i, ln in odd:
        others = set()
        for j, m in mods_by_line.items():
            if j != i:
                others.update(m)
        mine = mods_by_line[i]
        print(f"  :{i}: {ln.strip()[:150]}")
        print(f"     modules named: {mine}; each also named by another line: {[m in others for m in mine]}")
        # show context lines before
        for k in range(max(1, i - 4), i):
            print(f"     ctx :{k}: {ci[k - 1].strip()[:120]}")
    print("AGENTS.md:", re.findall(r"full ordered list of (\d+)", agents))


if __name__ == "__main__":
    main()
