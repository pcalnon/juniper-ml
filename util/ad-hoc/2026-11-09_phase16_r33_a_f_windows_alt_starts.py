# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/alt_starts.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: could the ledger's :16690 window (1067347f) have closed the "NIT" seam at 118?

Tries every start line from the paragraph's first line to :16691, growing each by the builder's rule (check_windows.grow)
with the block's pairs, and prints the width used, whether line :16690's "NIT" seam survives (a line ending
"Lane 16P-R30B's" followed by one starting "NIT"), any start seam, and the new lines' widths.

Usage (from the lane's f_windows directory): python3 -B alt_starts.py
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
    blk = next(s for s in src if s["head"][0] == "GROW" and s["head"][1] == "LEDGER" and int(s["head"][2]) == 16690)
    rest = cw.pref(blk["head"][5])
    # find the paragraph's first line: walk back while the line is a continuation at rest
    a = 16690
    while L[a - 2].startswith(rest) and L[a - 2][len(rest):][:1] not in ("", " ") and not cw.opener(L[a - 2][len(rest):], rest):
        a -= 1
    para_first = a - 1  # the list item's first line (indent 2)
    print(f"paragraph's first line {para_first}: {L[para_first - 1][:60]!r}")
    for s_line in range(para_first, 16692):
        fst = "  " if s_line == para_first else rest
        if s_line == para_first and not L[s_line - 1].startswith("  - "):
            continue
        t = cw.joined(L, s_line, 16694, fst, rest)
        ok = True
        for po, pn in blk["pairs"]:
            if t.count(po) != 1:
                ok = False
            t = t.replace(po, pn, 1)
        if not ok:
            print(f"   start {s_line}: a phrase is not in the window")
            continue
        end, out, stop, used = cw.grow(L, s_line, 16694, fst, rest, 118, t, len(L), "next block")
        if out is None:
            print(f"   start {s_line}: no width wraps cleanly")
            continue
        seam = any(x.endswith("Lane 16P-R30B's") and out[i + 1][len(rest):].startswith("NIT") for i, x in enumerate(out[:-1]))
        start_seam = ""
        if s_line > para_first:
            prev = L[s_line - 2]
            t0 = cw.toks(out[0][len(fst):])[0]
            if len(prev) + 1 + len(t0) <= 118:
                start_seam = f" START SEAM ({len(prev)} + {t0!r})"
        short = [i + 1 for i in range(len(out) - 1) if len(out[i]) + 1 + len(cw.toks(out[i + 1][len(rest):])[0]) <= 118]
        print(f"   start {s_line}: end {end} ({stop}), width used {used}, NIT seam survives {seam}, lines short at 118 {short}{start_seam}; widths {[len(x) for x in out]}")


if __name__ == "__main__":
    main()
