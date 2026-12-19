#!/usr/bin/env python3
# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35B (adversarial on round 35's pre-launch pass and round 34's standing changes: the re-pointed cite and its like, the pre-launch conclusion, what the pass recorded, the landing's figures, the record's account of itself and the lines it moved, then h1025's landing, the G-TMP step, step 2's pin, O13, C6, item 37, the recipe, the G5 account, whether round 34 got answered, its record and what lands next) (lane 'b').
# Its own probe, copied from the lane's scratch path 'fork1/f1_linemap.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 (Lane 16P-R35B): check the ledger's "Who, and from what" map of juniper-ml's script lines.

For each of the three scripts the map covers (copies beside this script at f694a450 and 187e3258), builds the
old->new line map from difflib's equal blocks, then checks every arrow the map states (ledger :13498-13509 at
9645cbbc) and the two blanket rules ("every cited line from :361 on +16" for the stack; "every later line +12"
for the launcher). A line with no equal-block image is reported as rewritten or deleted.
"""
import difflib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = {
    "stack": ("isolated_stack_f694.bash", "isolated_stack_187e.bash"),
    "reaper": ("reap_f694.bash", "reap_187e.bash"),
    "launcher": ("launcher_f694.bash", "launcher_187e.bash"),
}


def linemap(old, new):
    a = (HERE / old).read_text().splitlines()
    b = (HERE / new).read_text().splitlines()
    m = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
    return m, len(a), len(b)


MAPS = {k: linemap(*v) for k, v in FILES.items()}

# The map's arrows, as the ledger states them at 9645cbbc :13500-13507.
ARROWS = {
    "reaper": [((88, 88), (110, 110)), ((103, 103), (130, 130)), ((113, 117), (140, 144)), ((161, 161), (196, 196))],
    "stack": [((60, 66), (63, 69)), ((79, 81), (82, 84)), ((82, 88), (89, 95)), ((94, 96), (101, 103)), ((105, 105), (112, 112)), ((112, 112), (119, 119)), ((116, 116), (130, 130)), ((128, 128), (142, 142)), ((213, 224), (227, 238)), ((231, 244), (245, 258)), ((322, 323), (336, 337)), ((379, 379), (395, 395)), ((521, 521), (537, 537)), ((556, 560), (572, 576)), ((572, 576), (588, 592)), ((599, 602), (615, 618)), ((608, 608), (624, 624))],
}
REWRITTEN = {"reaper": [113, 89], "stack": [115] + list(range(355, 361)), "launcher": [53]}

out = {"arrows": [], "rewritten": [], "blanket": {}}
for f, arrows in ARROWS.items():
    m = MAPS[f][0]
    for (o1, o2), (n1, n2) in arrows:
        got = [m.get(i) for i in range(o1, o2 + 1)]
        want = list(range(n1, n2 + 1))
        ok = got == want
        out["arrows"].append(f"{f} :{o1}-{o2} -> :{n1}-{n2}: {'OK' if ok else 'MISMATCH ' + str(got)}")
for f, lines in REWRITTEN.items():
    m = MAPS[f][0]
    out["rewritten"].append(f"{f}: " + ", ".join(f":{i}->{m.get(i)}" for i in lines))
# Blanket rules: stack, every old line >= 361 maps to +16 (where it maps at all); launcher, every old line > 53 maps +12.
for f, start, shift in (("stack", 361, 16), ("launcher", 54, 12), ("reaper", 1, None)):
    m, na, nb = MAPS[f]
    off = {}
    unmapped = []
    for i in range(start, na + 1):
        if i in m:
            off.setdefault(m[i] - i, []).append(i)
        else:
            unmapped.append(i)
    out["blanket"][f] = {"old_len": na, "new_len": nb, "offsets": {str(k): [v[0], v[-1], len(v)] for k, v in sorted(off.items())}, "unmapped_from_start": unmapped}
print(json.dumps(out, indent=1))
(HERE / "out_linemap.json").write_text(json.dumps(out, indent=1))
# Full maps for the cite check.
(HERE / "out_linemap_full.json").write_text(json.dumps({f: {str(k): v for k, v in MAPS[f][0].items()} for f in MAPS}))
