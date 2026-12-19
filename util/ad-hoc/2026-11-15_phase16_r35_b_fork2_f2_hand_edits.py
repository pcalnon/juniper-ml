# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork2/f2_hand_edits.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Fork F2: for each hand-edited G5 file copied into ``hand/``, print the line numbers its marker names, what those
lines now hold in outline (whether they use ``Path.home()`` or a ``~/`` path), every other line holding ``~/`` or
``Path.home()``, and whether any home-directory needle remains. Prints no line holding ``@``.

    python3 -B f2_hand_edits.py hand/*.py
"""

import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


NEEDLE = "/home/" + "pcalnon"
for path in sys.argv[1:]:
    lines = _p16_read(path, encoding="utf-8").split("\n")
    marker = next((l for l in lines[:8] if l.startswith("# Edited ") and "by hand for gate G5" in l), "")
    cited = sorted({int(n) for n in re.findall(r"\blines? (\d+)", marker)} | {int(n) for n in re.findall(r"\band (\d+)\b", marker.split(" (the rewrite")[0])})
    print(f"== {path.rsplit('/', 1)[-1]}: marker {'found' if marker else 'MISSING'}; cites lines {cited}")
    print(f"   marker says: {marker[:150]}")
    for n in cited:
        if 1 <= n <= len(lines):
            t = lines[n - 1]
            kind = []
            if "Path.home()" in t:
                kind.append("Path.home()")
            if "~/" in t:
                kind.append("~/")
            if NEEDLE in t:
                kind.append("NEEDLE")
            print(f"   :{n} uses {kind or ['neither']}")
    others = [i + 1 for i, t in enumerate(lines) if ("~/" in t or "Path.home()" in t) and (i + 1) not in cited and not t.startswith("# Edited ")]
    print(f"   other lines with ~/ or Path.home(): {others[:12]}")
    print(f"   needle left: {sum(NEEDLE in t for t in lines)}")
