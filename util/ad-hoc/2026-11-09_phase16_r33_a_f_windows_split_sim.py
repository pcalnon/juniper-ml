# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/split_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: used -> _used.
"""Lane 16P-R33A windows fork: were round 32's four long rewraps needed?

For each of h1025 :202-258, the ledger's :17001-17042, the parent's :585-623 and the archive record's :1389-1433 (all at
1067347f), splits the window into one sub-window per phrase pair (pairs whose old phrases share or abut lines merged),
each starting on the line where its first phrase begins (the window's own first line for the first pair if it starts
there), grows each by the builder's rule with the next sub-window's first line as its limit (check_windows.grow, my own
re-implementation), and reports: each sub-window's range and stop, whether two touch, whether a touch leaves a seam
(the earlier window's last line could take the later one's first token), any window-start seam, and whether the file
the split gives equals the file the one window gives (36ef1019's copy).

Usage (from the lane's f_windows directory): python3 -B split_sim.py
"""

import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

LONG = [("H_1025", 202), ("LEDGER", 17001), ("H_PARENT", 585), ("ARCHIVE_RUNS", 1389)]


def line_of(offsets, pos):
    # offsets[i] is the char offset in the joined text where line a+i's text begins
    k = 0
    for i, o in enumerate(offsets):
        if o <= pos:
            k = i
    return k


def main():
    src = cw.parse_src()
    for const, a0 in LONG:
        L = (HERE / "t1067" / f"{const}.md").read_text(encoding="utf-8").split("\n")
        after = (HERE / "t36ef" / f"{const}.md").read_text(encoding="utf-8")
        blk = next(s for s in src if s["head"][0] == "GROW" and s["head"][1] == const and int(s["head"][2]) == a0)
        a, b = int(blk["head"][2]), int(blk["head"][3])
        first, rest, width = cw.pref(blk["head"][4]), cw.pref(blk["head"][5]), int(blk["head"][6])
        starts = sorted(int(s["head"][2]) for s in src if s["head"][0] in ("GROW", "WIN", "SUBLINES") and s["head"][1] == const)
        nexts = [x for x in starts if x > a]
        limit = min(nexts) - 1 if nexts else len(L)
        # the one window, as built
        text = cw.joined(L, a, b, first, rest)
        for po, pn in blk["pairs"]:
            text = text.replace(po, pn, 1)
        end1, out1, stop1, _ = cw.grow(L, a, b, first, rest, width, text, limit, "next block")
        print(f"== {const} one window {a}-{end1} ({stop1}), {end1 - a + 1} -> {len(out1)} lines, {len(blk['pairs'])} pairs")
        # map each pair's old phrase to lines, in the joined text of the whole grown range
        offs, pos = [], 0
        parts = [L[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in L[a:end1]]
        for p in parts:
            offs.append(pos)
            pos += len(p) + 1
        full = " ".join(parts)
        spans = []
        for po, pn in blk["pairs"]:
            i = full.find(po)
            s_line = a + line_of(offs, i)
            e_line = a + line_of(offs, i + len(po) - 1)
            spans.append([s_line, e_line, [(po, pn)]])
            print(f"   pair at lines {s_line}-{e_line}: {po[:70]!r}")
        # merge spans that overlap or abut
        merged = []
        for s in sorted(spans):
            if merged and s[0] <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], s[1])
                merged[-1][2] += s[2]
            else:
                merged.append(s)
        # the first sub-window starts at the window's own first line if its phrase begins there
        subs = []
        for k, (s_line, e_line, prs) in enumerate(merged):
            fst = first if s_line == a else rest
            subs.append([s_line, e_line, fst, prs])
        new_lines = list(L)
        results = []
        for k, (s_line, e_line, fst, prs) in enumerate(subs):
            lim = subs[k + 1][0] - 1 if k + 1 < len(subs) else limit
            t = cw.joined(L, s_line, e_line, fst, rest)
            for po, pn in prs:
                if t.count(po) != 1:
                    print(f"   !! phrase not wholly in sub-window {s_line}-{e_line}: {po[:50]!r}")
                t = t.replace(po, pn, 1)
            end, out, stop, _used = cw.grow(L, s_line, e_line, fst, rest, width, t, lim, "next block")
            results.append((s_line, end, out, stop, fst))
            print(f"   sub-window {s_line}-{end} (asked {e_line}, limit {lim}): stop {stop!r}, {end - s_line + 1} -> {len(out)} lines, last {len(out[-1])}")
        # touches, seams, start seams
        for k, (s_line, end, out, stop, fst) in enumerate(results):
            if s_line > 1 and fst == rest:
                prev = L[s_line - 2] if k == 0 or results[k - 1][1] != s_line - 1 else results[k - 1][2][-1]
                t0 = cw.toks(out[0][len(fst):])[0]
                same = prev.startswith(rest) and prev[len(rest):].strip() and prev[len(rest):][0] != " " and not cw.opener(prev[len(rest):], rest)
                if same and len(prev) + 1 + len(t0) <= width:
                    print(f"   !! sub-window {s_line}: start seam, line before ({len(prev)}) could take {t0!r}")
            if k + 1 < len(results):
                ns = results[k + 1][0]
                if end + 1 == ns:
                    t0 = cw.toks(results[k + 1][2][0][len(results[k + 1][4]):])[0]
                    seam = len(out[-1]) + 1 + len(t0) <= width
                    print(f"   sub-windows {s_line}-{end} and {ns}-… TOUCH; last line {len(out[-1])}, next first token {t0[:30]!r} fits: {seam}" + ("  -> SEAM" if seam else ""))
        # the file the split gives
        for s_line, end, out, stop, fst in reversed(results):
            new_lines[s_line - 1:end] = out
        split_file = "\n".join(new_lines)
        one = list(L)
        one[a - 1:end1] = out1
        one_file = "\n".join(one)
        print(f"   one window's new lines found in 36ef1019's {const}: {after.count(chr(10).join(out1)) == 1}")
        print(f"   split file == one-window file: {split_file == one_file}")
        if split_file != one_file:
            sl, ol = split_file.split("\n"), one_file.split("\n")
            diff = [i for i in range(min(len(sl), len(ol))) if sl[i] != ol[i]]
            print(f"   lines differ: {len(diff)} (first at {diff[0] + 1 if diff else '-'}), lengths {len(sl)} vs {len(ol)}")
        print()


if __name__ == "__main__":
    main()
