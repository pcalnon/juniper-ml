#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkA2/a2_minimal_windows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-14 by hand for CodeQL's unused-local, which util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py renames at the flagged line only: `cover_end`, bound at lines 76 and 108 and never read, became `_cover_end` at both; nothing else changed.
"""Fork A2: was a long rewrap needed by the no-seam rule, or could its phrase pairs have had windows of their own?

For each GROW block named, each phrase pair is given the smallest window that holds its old phrase (the old lines it
stands on, at 4963cb52), grown by the builder's rule (a2_windows.py's own wrap and stop tests) with the next pair's
first line as its limit. A pair whose window reaches that limit ("next block") could not have stood apart from the
next one without a seam; one that stops "full" or at the paragraph's end before it could have. Also reports whether
the small window would leave a seam at its start (the line before it could take its first token), in which case the
start is moved up a line at a time, as an author would, until none is left.

usage: a2_minimal_windows.py <block number> [<block number> ...]
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a2_windows as w  # noqa: E402


def lines_of(const):
    return w.OLD[const]


def stand(lines, a, b, first, rest, phrase):
    parts, offs, off = [], [], 0
    for n in range(a, b + 1):
        t = lines[n - 1][len(first if n == a else rest):].strip()
        offs.append((off, n))
        parts.append(t)
        off += len(t) + 1
    text = " ".join(parts)
    i = text.find(phrase)
    j = i + len(phrase) - 1
    return max(n for o, n in offs if o <= i), max(n for o, n in offs if o <= j)


def grow(lines, a, b, first, rest, width, pairs, limit):
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    for po, pn in pairs:
        assert text.count(po) == 1, (a, b, po[:40], text.count(po))
        text = text.replace(po, pn, 1)
    e = b
    while True:
        for wd in range(width, width - 11, -1):
            out = w.wrap(w.toks(text), wd, first, rest)
            if not any(w.OPEN.match(x[len(rest):]) or (not rest and x.startswith("#")) for x in out[1:]):
                break
        nxt = e + 1
        if nxt > limit or nxt > len(lines):
            return e, out, "next block"
        ln = lines[nxt - 1]
        if not w.same_para_next(ln, rest):
            return e, out, "paragraph end"
        if len(out[-1]) >= 0.8 * width and len(out[-1]) + 1 + len(w.toks(ln[len(rest):].strip())[0]) > width:
            return e, out, "full"
        text = text + " " + ln[len(rest):].strip()
        e = nxt


def main():
    src = w.parse_src(HERE / "in" / "r34_pre_spec_src.txt")
    for k in [int(x) for x in sys.argv[1:]]:
        s = src[k - 1]
        const = s["head"][1]
        a, b = int(s["head"][2]), int(s["head"][3])
        first, rest, width = w.pre(s["head"][4]), w.pre(s["head"][5]), int(s["head"][6])
        lines = lines_of(const)
        spans = [stand(lines, a, b, first, rest, po) for po, _pn in s["pairs"]]
        print(f"[{k}] {const} asked {a}-{b}, first {len(first)} rest {len(rest)} width {width}; pairs stand on old lines {spans}")
        i = 0
        _cover_end = 0
        while i < len(s["pairs"]):
            la, lb = spans[i]
            group = [s["pairs"][i]]
            j = i + 1
            # pairs that stand on the same lines, or start on this group's last line, share its window
            while j < len(s["pairs"]) and spans[j][0] <= lb:
                lb = max(lb, spans[j][1])
                group.append(s["pairs"][j])
                j += 1
            while True:
                limit = spans[j][0] - 1 if j < len(s["pairs"]) else len(lines)
                # move the start up while the line before could take the first token (a start seam)
                start = la
                while True:
                    f = first if start == a else rest
                    e, out, why = grow(lines, start, lb, f, rest, width, group, limit)
                    prev = lines[start - 2] if start > 1 else ""
                    t0 = w.toks(out[0][len(f):])[0]
                    seam = start > a and prev.startswith(rest) and prev[len(rest):].strip() and len(prev) + 1 + len(t0) <= width
                    if not seam:
                        break
                    start -= 1
                if why == "next block" and j < len(s["pairs"]):
                    # it ran into the next pair's line: the two must share a window
                    lb = max(lb, spans[j][1])
                    group.append(s["pairs"][j])
                    j += 1
                    continue
                break
            n_old = e - start + 1
            print(f"   pairs {i + 1}..{j}: a window of their own {start}-{e}: {n_old} -> {len(out)} lines, last {len(out[-1])}, stop: {why}")
            _cover_end = e
            i = j
        print(f"   the block as built covers {a}-{a + [x for x in w.parse_built(HERE / 'in' / 'r34_pre_spec.txt')][k - 1]['old'].__len__() - 1}")
        print()


if __name__ == "__main__":
    main()
