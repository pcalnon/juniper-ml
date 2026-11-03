# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_para_sweep.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 10: sweep every Phase 16 round handoff at 7be65215 with its paragraphs joined.

For each file under prompts/thread-handoff_automated-prompts/ whose name holds 'canopy-phase16' (and h1025, the parent),
join each paragraph (blank-line separated; a blockquote's '> ' stripped) and report:
  - every paragraph holding '2026-11-06', with the words around it (to check "Owed by 2026-11-06");
  - every paragraph holding a relaunch bar on the drivers' defaults ('driver default' and 'relaunch').
Input: a directory holding 7be65215's prompts/ tree (extracted by git archive into p10_tree/).
    python3 p10_para_sweep.py
"""

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TREE = HERE / "p10_tree/prompts/thread-handoff_automated-prompts"


def paras(text):
    out, cur, start = [], [], None
    for n, ln in enumerate(text.split("\n"), 1):
        s = ln[2:] if ln.startswith("> ") else (ln[1:] if ln.startswith(">") else ln)
        if not s.strip():
            if cur:
                out.append((start, " ".join(x.strip() for x in cur)))
            cur, start = [], None
        else:
            if start is None:
                start = n
            cur.append(s)
    if cur:
        out.append((start, " ".join(x.strip() for x in cur)))
    return out


files = sorted(p for p in TREE.iterdir() if "canopy-phase16" in p.name or "canopy-phase12" in p.name or p.name == "HANDOFF_2026-10-03_canopy-consolidated.md")
print(f"{len(files)} files")
for p in files:
    text = p.read_text(encoding="utf-8")
    for start, para in paras(text):
        for m in re.finditer(r"2026-11-06", para):
            a, b = max(0, m.start() - 70), min(len(para), m.end() + 40)
            print(f"[11-06] {p.name[8:70]} para@:{start}: …{para[a:b]}…")
        if re.search(r"driver default", para, re.I) and re.search(r"relaunch", para):
            m = re.search(r"driver default", para, re.I)
            a, b = max(0, m.start() - 60), min(len(para), m.end() + 80)
            print(f"[bar ] {p.name[8:70]} para@:{start}: …{para[a:b]}…")
