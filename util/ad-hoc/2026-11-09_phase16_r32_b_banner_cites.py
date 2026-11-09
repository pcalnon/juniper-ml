#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32B (adversarial on round 31's changes: the bounding and the dating, the count #2360 owes, O13 and the 14:25Z pull, the trio route, the G5 account, the banners and r31f, and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'banner_cites.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32B: find line cites into the seven bannered handoffs (r25f, r28rp, r29rp, r29f, r30rp, r30f, r31rp) in
the freeze's documents, and flag each one that is not dated and whose target line, at 1067347f, does not hold the
same text as at the revision the citing text was written against.

A cite is a mention of the handoff (file name or role phrase) followed, within the same clause (up to 160
characters, no sentence end), by backticked `:N`. For each, print the citing file and line, the handoff, N, whether a
dating phrase follows, and the target line at 36f40700 and 1067347f (first 70 characters).

Usage: python3 banner_cites.py <root36> <root10> <file> [<file> ...]
"""
import re
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts/"
H = {
    "r25f": ("HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md", "round-25 frozen handoff"),
    "r28rp": ("HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md", "round-28 reports-in handoff"),
    "r29rp": ("HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md", "round-29 reports-in handoff"),
    "r29f": ("HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md", "round-29 frozen handoff"),
    "r30rp": ("HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md", "round-30 reports-in handoff"),
    "r30f": ("HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md", "round-30 frozen handoff"),
    "r31rp": ("HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md", "round-31 reports-in handoff"),
}
root36, root10 = Path(sys.argv[1]), Path(sys.argv[2])
DATED = re.compile(r"^[^.;]{0,80}?(at `[0-9a-f]{7,8}`|there|as written|with its banner|as archived|as round 31 placed)")


def line_of(root, key, n):
    p = root / D / H[key][0]
    if not p.exists():
        return "(absent)"
    L = p.read_text(encoding="utf-8").splitlines()
    return L[n - 1].strip()[:70] if 0 < n <= len(L) else "(past end)"


for f in sys.argv[3:]:
    text = Path(f).read_text(encoding="utf-8")
    lines = text.splitlines()
    offs = [0]
    for s in lines:
        offs.append(offs[-1] + len(s) + 1)
    flat = text.replace("\n", " ")
    for key, (fname, role) in H.items():
        for m in re.finditer(re.escape(fname) + "|" + re.escape(role) + "|\\b" + key + "\\b", flat):
            seg = flat[m.end():m.end() + 160]
            cut = re.search(r"[.;](\s|$)", seg)
            seg = seg[:cut.start()] if cut else seg
            for c in re.finditer(r"`:(\d+)(?:-\d+)?`", seg):
                n = int(c.group(1))
                after = seg[c.end():]
                dated = bool(DATED.match(after))
                ln = next(i for i, o in enumerate(offs) if o > m.start())
                a, b = line_of(root36, key, n), line_of(root10, key, n)
                same = a == b
                print(f"{Path(f).name}:{ln} {key} :{n} dated={dated} same36vs10={same}")
                if not dated and not same:
                    print(f"    36f4: {a!r}\n    1067: {b!r}")
