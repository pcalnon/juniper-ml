# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21A (replay and re-derivation of round 20's generated pass, its spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21A probe 7: does each of round 20's 37 archived files equal its scratch source under the archiver's
header, with only its recorded edits? Prints, per file, the header lines (other than the standard three), whether the
body below the header equals the source byte for byte, and otherwise a unified diff of body against source.
Also compiles each archived file.

Usage: python3 p07_rebuild_archive.py <dir of archived files> <lane a src> <lane b src> <lane o src>
"""

import difflib
import re
import sys
from pathlib import Path

arch = Path(sys.argv[1])
srcs = {"a": Path(sys.argv[2]), "b": Path(sys.argv[3]), "o": Path(sys.argv[4])}
STD = ("# Archived 2026-10-30: Phase 16 review, round 20, ", "# Its own probe, copied from the lane's scratch path ", "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.")
n_same = n_diff = 0
for f in sorted(arch.iterdir()):
    m = re.match(r"2026-10-30_phase16_r20_([abo])_(.+\.py)$", f.name)
    lane, rest = m.group(1), m.group(2)
    text = f.read_text(encoding="utf-8")
    try:
        compile(text, str(f), "exec")
        comp = "compiles"
    except SyntaxError as e:
        comp = f"SYNTAX ERROR {e}"
    lines = text.split("\n")
    hdr = []
    i = 0
    while i < len(lines) and lines[i].startswith("# ") and i < 8:
        hdr.append(lines[i])
        i += 1
    std_ok = len(hdr) >= 3 and all(hdr[k].startswith(STD[k]) for k in range(3))
    named = re.search(r"scratch path '([^']+)'", hdr[1]).group(1) if len(hdr) > 1 and "scratch path '" in hdr[1] else None
    body = "\n".join(lines[i:])
    src_name = named or rest
    src = srcs[lane] / src_name
    extra = [h for h in hdr[3:]] if std_ok else hdr
    if not src.exists():
        print(f"{f.name}: SOURCE MISSING {src}")
        continue
    s = src.read_text(encoding="utf-8")
    if body == s:
        n_same += 1
        print(f"{f.name}: {comp}; std header {std_ok}; extra header lines {len(extra)}; body == source")
    else:
        n_diff += 1
        print(f"{f.name}: {comp}; std header {std_ok}; extra header lines {len(extra)}; body DIFFERS from source {src_name}")
        for h in extra:
            print("    header+:", h[:300])
        for d in difflib.unified_diff(s.split("\n"), body.split("\n"), "source", "archived", n=0, lineterm=""):
            print("    " + d[:300])
print(f"same {n_same}, differ {n_diff}")
