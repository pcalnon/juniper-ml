# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 2, the fill: do the record's two parts make its template, and does the archived fill tool, given
round 32's final values, reproduce both filled sources byte for byte?

Usage (from the lane's scratch directory):
    python3 -B fill_check.py <fillroot> <arch dir>

Copies the two templates and the json into <fillroot>/tmp/phase16-round32/orch/, the archived fill tool into
<fillroot>/tmp/phase16-round32/o/r32_fill_facts.py, runs it from <fillroot> with KEY=value arguments built from
r32_fill_values_final.json (and, as a second check, from the trial values, which must refuse or differ), and compares.
"""

import json
import shutil
import subprocess  # nosec B404 - runs the archived fill tool with a fixed argv
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round32/orch"


def main():
    root, arch = Path(sys.argv[1]), Path(sys.argv[2])
    p1 = (ORCH / "r32_record_part1.txt").read_bytes()
    p2 = (ORCH / "r32_record_part2.txt").read_bytes()
    tmpl = (ORCH / "r32_record_src_tmpl.txt").read_bytes()
    print("part1 + part2 == r32_record_src_tmpl.txt:", p1 + p2 == tmpl, len(p1), len(p2), len(tmpl))
    if p1 + p2 != tmpl:
        print("  part1+'\\n'+part2 ==:", p1 + b"\n" + p2 == tmpl)
    if root.exists():
        shutil.rmtree(root)
    o = root / "tmp/phase16-round32/orch"
    o.mkdir(parents=True)
    for n in ("r32_record_src_tmpl.txt", "r32_archive_src_tmpl.txt"):
        shutil.copy2(ORCH / n, o / n)
    (root / "tmp/phase16-round32/o").mkdir(parents=True)
    shutil.copy2(arch / "fill_facts.py", root / "tmp/phase16-round32/o/r32_fill_facts.py")
    for which in ("final", "trial"):
        vals = json.loads((ORCH / f"r32_fill_values_{which}.json").read_text(encoding="utf-8"))
        args = [f"{k}={v}" for k, v in vals.items()]
        r = subprocess.run([sys.executable, "-B", "tmp/phase16-round32/o/r32_fill_facts.py", *args], cwd=root, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        print(which, "exit", r.returncode, (r.stdout + r.stderr).strip()[:400])
        for n in ("r32_record_src.txt", "r32_archive_src.txt"):
            a = (o / n).read_bytes() if (o / n).exists() else b""
            b = (ORCH / n).read_bytes()
            print(f"  {n} == kept: {a == b} ({len(a)} vs {len(b)})")
        if which == "final":
            for n in ("r32_record_src.txt", "r32_archive_src.txt"):
                shutil.copy2(o / n, root / f"{n}.final")


if __name__ == "__main__":
    main()
