# Rewritten 2026-10-24 for gate G5 (decision D12) by util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py: its home-directory path constants derive from Path.home(); --reverse restores the archived text.
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check round 31's fill (Lane 16P-R32A item 2).

Usage (from the lane's scratch directory):
    python3 -B fill_check.py setup <fillroot> <archived fill tool>
    python3 -B fill_check.py compare <fillroot>

setup: copies the two templates to <fillroot>/tmp/phase16-round31/orch/, the archived fill tool to
<fillroot>/tmp/phase16-round31/o/r31_fill_facts.py, and writes <fillroot>/argv.txt (one KEY=value per line, from
r31_fill_values_final.json) for the run; also reports whether part1 + part2 == the record's template, and every
placeholder each template holds.
compare: compares the fill's outputs with round 31's r31_{record,archive}_src.txt byte for byte.
"""

import json
import re
import shutil
import sys
from pathlib import Path

WT = Path.home() / "Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke"
ORCH = WT / "tmp/phase16-round31/orch"


def main():
    mode, root = sys.argv[1], Path(sys.argv[2])
    if mode == "setup":
        tool = Path(sys.argv[3])
        if root.exists():
            shutil.rmtree(root)
        (root / "tmp/phase16-round31/orch").mkdir(parents=True)
        (root / "tmp/phase16-round31/o").mkdir(parents=True)
        for n in ("r31_record_src_tmpl.txt", "r31_archive_src_tmpl.txt"):
            shutil.copy2(ORCH / n, root / "tmp/phase16-round31/orch" / n)
        shutil.copy2(tool, root / "tmp/phase16-round31/o/r31_fill_facts.py")
        p1 = (ORCH / "r31_record_part1.txt").read_bytes()
        p2 = (ORCH / "r31_record_part2.txt").read_bytes()
        tm = (ORCH / "r31_record_src_tmpl.txt").read_bytes()
        print("part1 + part2 == r31_record_src_tmpl.txt:", p1 + p2 == tm, len(p1), len(p2), len(tm))
        if p1 + p2 != tm:
            print("  part1+part2 + '\\n' == tmpl:", p1 + b"\n" + p2 == tm)
        vals = json.loads((ORCH / "r31_fill_values_final.json").read_text(encoding="utf-8"))
        (root / "argv.json").write_text(json.dumps([f"{k}={v}" for k, v in vals.items()]), encoding="utf-8")
        for n in ("r31_record_src_tmpl.txt", "r31_archive_src_tmpl.txt"):
            t = (ORCH / n).read_text(encoding="utf-8")
            keys = re.findall(r"@@([A-Z0-9]+)@@", t)
            print(n, "placeholders:", keys)
        print("values:", sorted(vals))
        return
    for n in ("r31_record_src.txt", "r31_archive_src.txt"):
        a = (root / "tmp/phase16-round31/orch" / n).read_bytes()
        b = (ORCH / n).read_bytes()
        print(("IDENTICAL " if a == b else "DIFFERENT ") + n, len(a), len(b))


if __name__ == "__main__":
    main()
