# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p03_dump_new.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 3: print each of round 22's 37 substitutions' new text with its line numbers in 7be65215's file.

Run from tmp/phase16-round23/lane16PR23A:
    python3 p03_dump_new.py > p03_new_texts.txt
"""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pass22", HERE / "pass_r22.py")
pass22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pass22)
NAMES = {getattr(pass22, k): k for k in dir(pass22) if k.isupper() and isinstance(getattr(pass22, k), str) and "/" in getattr(pass22, k)}

for k, (path, old, new) in enumerate(pass22.SUBS):
    text = (HERE / "frozen7" / path).read_text(encoding="utf-8")
    pos = text.find(new)
    start = text[:pos].count("\n") + 1
    lines = new.split("\n")
    print(f"===== [{k}] {NAMES[path]} frozen :{start}-{start + len(lines) - 1} (x{text.count(new)})")
    for j, ln in enumerate(lines):
        print(f"{start + j:6d} {ln}")
