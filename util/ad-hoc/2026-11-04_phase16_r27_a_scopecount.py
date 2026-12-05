# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'scopecount.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: count G5's whole scope (tracked files under util/, scripts/, .github/ ending .bash/.sh/.py/.yml,
as util/home_path_literal_check.py's in_scope reads them) and the PR's .py paths, from listings.
Usage: python3 scopecount.py <ls-tree listing> <PR path list>
"""
import sys
from pathlib import Path

SCOPE_DIRS = ("util", "scripts", ".github")
SUF = (".bash", ".sh", ".py", ".yml")
n = 0
links = 0
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    mode, rel = line.split(" ", 1)
    parts = rel.split("/")
    if len(parts) > 1 and parts[0] in SCOPE_DIRS and rel.endswith(SUF):
        n += 1
        links += mode == "120000"
print(f"G5 whole scope: {n} tracked files ({links} symlinks)")
pr = [p for p in Path(sys.argv[2]).read_text(encoding="utf-8").split("\n") if p]
print(f"PR paths: {len(pr)}; .py among them: {sum(p.endswith('.py') for p in pr)}")
