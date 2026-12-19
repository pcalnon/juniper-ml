# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_word_diff.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 4: token-level diff of each of round 22's 37 substitutions (old -> new), changed runs only.

Run from tmp/phase16-round23/lane16PR23A:
    python3 p04_word_diff.py > p04_word_diff.txt
"""

import difflib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pass22", HERE / "pass_r22.py")
pass22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pass22)
NAMES = {getattr(pass22, k): k for k in dir(pass22) if k.isupper() and isinstance(getattr(pass22, k), str) and "/" in getattr(pass22, k)}

for k, (path, old, new) in enumerate(pass22.SUBS):
    a, b = old.split(), new.split()
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    print(f"===== [{k}] {NAMES[path]}")
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        ctx_l = " ".join(a[max(0, i1 - 4):i1])
        ctx_r = " ".join(a[i2:i2 + 3])
        print(f"  {op}: ...{ctx_l} [-{' '.join(a[i1:i2])}-] {{+{' '.join(b[j1:j2])}+}} {ctx_r}...")
