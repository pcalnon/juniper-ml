# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/narrow_why.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: why did two windows wrap narrower than 118?

For the ledger's :16690-16695 and :16963-16974 (1067347f), wraps the window's text (pairs applied, grown range as built)
at 118 down to the width used, printing for each width the continuation lines that would open a block, and the
line-1 / line-k lengths, so the retry's cause is visible. Also tries starting the :16690 window at :16691.

Usage (from the lane's f_windows directory): python3 -B narrow_why.py
"""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)


def main():
    src = cw.parse_src()
    L = (HERE / "t1067" / "LEDGER.md").read_text(encoding="utf-8").split("\n")
    for a0, end in ((16690, 16695), (16963, 16974)):
        blk = next(s for s in src if s["head"][0] == "GROW" and s["head"][1] == "LEDGER" and int(s["head"][2]) == a0)
        first, rest = cw.pref(blk["head"][4]), cw.pref(blk["head"][5])
        text = cw.joined(L, a0, end, first, rest)
        for po, pn in blk["pairs"]:
            text = text.replace(po, pn, 1)
        print(f"== LEDGER {a0}-{end}")
        for w in range(118, 113, -1):
            out = cw.greedy(text, w, first, rest)
            bad = [(i + 1, ln[len(rest):][:25]) for i, ln in enumerate(out) if i and cw.opener(ln[len(rest):], rest)]
            print(f"   width {w}: {len(out)} lines, openers at {bad}; widths {[len(x) for x in out]}")
    # the :16690 window started at :16691 instead (the phrase's own line)
    blk = next(s for s in src if s["head"][0] == "GROW" and s["head"][1] == "LEDGER" and int(s["head"][2]) == 16690)
    rest = cw.pref(blk["head"][5])
    text = cw.joined(L, 16691, 16695, rest, rest)
    for po, pn in blk["pairs"]:
        text = text.replace(po, pn, 1)
    for w in range(118, 113, -1):
        out = cw.greedy(text, w, rest, rest)
        bad = [(i + 1, ln[len(rest):][:25]) for i, ln in enumerate(out) if i and cw.opener(ln[len(rest):], rest)]
        print(f"   from :16691, width {w}: openers at {bad}; first token {cw.toks(out[0])[0]!r}; line 16690 is {len(L[16689])}")


if __name__ == "__main__":
    main()
