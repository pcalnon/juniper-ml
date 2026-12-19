# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p26_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: ctx -> _ctx.
"""Lane 16P-R23A probe 26: every line-number citation (`:N`, `:N-M`, `file:N`) in the text round 22's pass inserted
(token-level insertions of its 37 substitutions), with 70 characters of context before it, de-duplicated.
    python3 p26_cites.py
"""

import difflib
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pass22", HERE / "pass_r22.py")
pass22 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pass22)
NAMES = {getattr(pass22, k): k for k in dir(pass22) if k.isupper() and isinstance(getattr(pass22, k), str) and "/" in getattr(pass22, k)}
CITE = re.compile(r"`?[\w./-]*:\d+(?:[-–]\d+)?`?")
seen = set()
for k, (path, old, new) in enumerate(pass22.SUBS):
    a, b = old.split(), new.split()
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op not in ("insert", "replace"):
            continue
        ins = " ".join(b[j1:j2])
        _ctx = " ".join(b[max(0, j1 - 12):j2])
        for m in CITE.finditer(ins):
            tok = m.group(0)
            if re.fullmatch(r"`?\d\d:\d\d(:\d\d)?`?", tok) or re.search(r"\d\d:\d\d:\d\dZ", ins[max(0, m.start() - 3):m.end() + 3]):
                continue  # a clock time, not a line
            if re.fullmatch(r"`?(https?|http)?:?\d+`?", tok) and tok.strip("`").startswith(":8"):
                pass
            key = (NAMES[path], tok)
            if key in seen:
                continue
            seen.add(key)
            pos = ins.find(tok)
            before = ins[max(0, pos - 90):pos]
            print(f"[{k:2d}] {NAMES[path]:12s} {tok:40s} …{before[-90:]}")
