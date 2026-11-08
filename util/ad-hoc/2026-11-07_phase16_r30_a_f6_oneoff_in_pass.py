# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/oneoff_in_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check that each new text of round 28's one-off (tmp/phase16-round28/orch/r28_main_3_edits.py) occurs in round 28's
frozen pass (a copy extracted from 63129d40), comparing with whitespace and the quote prefix '> ' collapsed, so a
wrapped occurrence counts. Prints each new text's first words and whether it is found.

Usage: python3 -I oneoff_in_pass.py <one-off .py> <round 28's pass copy>
"""

import ast
import re
import sys
from pathlib import Path


def norm(s):
    s = re.sub(r"\n\s*>\s?", " ", s)
    return re.sub(r"\s+", " ", s)


def main():
    src = Path(sys.argv[1]).read_text(encoding="utf-8")
    pass_text = norm(Path(sys.argv[2]).read_text(encoding="utf-8").replace("``", "`"))
    edits = None
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "EDITS":
            edits = ast.literal_eval(node.value)
    for name, pairs in edits.items():
        for _old, new in pairs:
            probe = norm(new.replace("``", "`"))
            print(f"{name}: {'FOUND' if probe in pass_text else 'MISSING'}: {new[:70]!r}")


if __name__ == "__main__":
    main()
