# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/partition_sim.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A windows fork: every split of round 32's four long windows into consecutive groups of their pairs.

For each long window, tries every partition of its phrase pairs (in file order) into consecutive groups, each group a
sub-window from the line where its first phrase begins (the window's own first line for the first group, and also the
phrase's own line) to the line where its last phrase ends, grown by the builder's rule (check_windows.grow) up to the
next group's first line. A partition is VALID if no two groups overlap and no touching pair leaves a seam (the earlier
group's last line could take the later group's first token) and no group starts with a start seam. For each valid
partition it prints the groups' ranges, whether it gives the same file as the one window, and the lines it rewrites.

Usage (from the lane's f_windows directory): python3 -B partition_sim.py
"""

import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cw", HERE / "check_windows.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)

LONG = [("H_1025", 202), ("LEDGER", 17001), ("H_PARENT", 585), ("ARCHIVE_RUNS", 1389)]


def main():
    src = cw.parse_src()
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--all":
        # every GROW window with two or more pairs, the "would touch" comments' windows among them
        todo = [(s["head"][1], int(s["head"][2])) for s in src if s["head"][0] == "GROW" and len(s["pairs"]) > 1]
    else:
        todo = LONG
    for const, a0 in todo:
        L = (HERE / "t1067" / f"{const}.md").read_text(encoding="utf-8").split("\n")
        blk = next(s for s in src if s["head"][0] == "GROW" and s["head"][1] == const and int(s["head"][2]) == a0)
        a, b = int(blk["head"][2]), int(blk["head"][3])
        first, rest, width = cw.pref(blk["head"][4]), cw.pref(blk["head"][5]), int(blk["head"][6])
        starts = sorted(int(s["head"][2]) for s in src if s["head"][0] in ("GROW", "WIN", "SUBLINES") and s["head"][1] == const)
        nexts = [x for x in starts if x > a]
        limit = min(nexts) - 1 if nexts else len(L)
        text = cw.joined(L, a, b, first, rest)
        for po, pn in blk["pairs"]:
            text = text.replace(po, pn, 1)
        end1, out1, stop1, _ = cw.grow(L, a, b, first, rest, width, text, limit, "next block")
        one = list(L)
        one[a - 1:end1] = out1
        parts = [L[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in L[a:end1]]
        offs, pos = [], 0
        for p in parts:
            offs.append(pos)
            pos += len(p) + 1
        full = " ".join(parts)

        def line_of(i):
            k = 0
            for j, o in enumerate(offs):
                if o <= i:
                    k = j
            return a + k

        spans = []
        for po, pn in blk["pairs"]:
            i = full.find(po)
            spans.append((line_of(i), line_of(i + len(po) - 1), po, pn))
        n = len(spans)
        print(f"== {const} one window {a}-{end1} ({stop1}); {n} pairs at lines {[(s[0], s[1]) for s in spans]}")
        valid = 0
        for cuts in itertools.product([0, 1], repeat=n - 1):
            groups, cur = [], [spans[0]]
            for k in range(1, n):
                if cuts[k - 1]:
                    groups.append(cur)
                    cur = [spans[k]]
                else:
                    cur.append(spans[k])
            groups.append(cur)
            for first_at_a in (True, False):
                wins = []
                for k, g in enumerate(groups):
                    s_line = a if (k == 0 and first_at_a) else g[0][0]
                    fst = first if s_line == a else rest
                    wins.append([s_line, max(x[1] for x in g), fst, [(x[2], x[3]) for x in g]])
                if any(wins[k + 1][0] <= wins[k][1] for k in range(len(wins) - 1)):
                    continue
                res, bad = [], []
                for k, (s_line, e_line, fst, prs) in enumerate(wins):
                    lim = wins[k + 1][0] - 1 if k + 1 < len(wins) else limit
                    t = cw.joined(L, s_line, e_line, fst, rest)
                    okp = True
                    for po, pn in prs:
                        if t.count(po) != 1:
                            okp = False
                        t = t.replace(po, pn, 1)
                    if not okp:
                        bad.append(f"phrase split at {s_line}")
                        break
                    end, out, stop, _ = cw.grow(L, s_line, e_line, fst, rest, width, t, lim, "next block")
                    res.append((s_line, end, out, stop, fst))
                if bad:
                    continue
                for k, (s_line, end, out, stop, fst) in enumerate(res):
                    if fst == rest and s_line > 1:
                        prev = L[s_line - 2] if not (k and res[k - 1][1] == s_line - 1) else res[k - 1][2][-1]
                        t0 = cw.toks(out[0][len(fst):])[0]
                        same = prev.startswith(rest) and prev[len(rest):].strip() and prev[len(rest):][0] != " " and not cw.opener(prev[len(rest):], rest)
                        if same and len(prev) + 1 + len(t0) <= width:
                            bad.append(f"seam before {s_line}")
                if bad or (len(groups) == 1 and first_at_a):
                    continue
                valid += 1
                new = list(L)
                for s_line, end, out, stop, fst in reversed(res):
                    new[s_line - 1:end] = out
                same_file = new == one
                rewritten = sum(end - s_line + 1 for s_line, end, out, stop, fst in res)
                desc = ", ".join(f"{s}-{e} ({st})" for s, e, o, st, f in res)
                print(f"   VALID groups {[len(g) for g in groups]} first_at_a={first_at_a}: {desc}; old lines rewritten {rewritten} (one window: {end1 - a + 1}); same file as one window: {same_file}")
        print(f"   valid splits other than the one window as built: {valid}\n")


if __name__ == "__main__":
    main()
