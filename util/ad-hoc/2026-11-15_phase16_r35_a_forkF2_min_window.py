# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/min_window.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: tail_new -> _tail_new.
"""For each GROW block: re-run the growth rule asking only up to the old line holding the block's last change, and
compare where it stops and what it writes with the built window.  Where the built window is longer, say whether the
extra lines came out identical (a harmless over-ask) or reflowed (words moved that the rule did not need to move)."""
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import win_check as W  # noqa: E402
import first_change as FC  # noqa: E402


def main():
    src, spec = W.parse_src(W.SRC), W.parse_spec(W.SPEC)
    starts = {}
    for b in src:
        if b["head"][0] in ("GROW", "WIN", "SUBLINES"):
            starts.setdefault(b["head"][1], []).append(int(b["head"][2]))
    for i, (s, t) in enumerate(zip(src, spec), 1):
        if s["head"][0] != "GROW":
            continue
        const = s["head"][1]
        a, b = int(s["head"][2]), int(s["head"][3])
        first, rest, width = W.pfx(s["head"][4]), W.pfx(s["head"][5]), int(s["head"][6])
        lines = W.OLD[const].split("\n")
        nexts = [x for x in starts[const] if x > a]
        limit = min(nexts) - 1 if nexts else len(lines)
        if len(s["head"]) > 7 and int(s["head"][7]) < limit:
            limit = int(s["head"][7])
        old, new = t["old"], t["new"]
        ow = " ".join([old[0][len(first):]] + [x[len(rest):] for x in old[1:]]).split()
        nw = " ".join([new[0][len(first):]] + [x[len(rest):] for x in new[1:]]).split()
        ops = [op for op in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes() if op[0] != "equal"]
        la = ops[-1][2] - 1 if ops[-1][2] > ops[-1][1] else max(ops[-1][1] - 1, 0)
        ll = FC.line_of_word(old, first, rest, min(la, len(ow) - 1))
        bmin = a + ll
        built_end = a + len(old) - 1
        if bmin >= b:
            continue
        e2, out2, why2 = W.my_grow(lines, a, bmin, first, rest, width, s["pairs"], limit)
        while out2 is None and bmin < b:
            # a pair's old phrase runs past the line of the last changed word: take the next line
            bmin += 1
            e2, out2, why2 = W.my_grow(lines, a, bmin, first, rest, width, s["pairs"], limit)
        if bmin >= b:
            print(f"[{i}] {const} {a}-{built_end} asked {b}: the pairs need the asked end")
            continue
        if e2 == built_end:
            verdict = "same end"
        else:
            # compare the built window's lines after e2 with the file's: identical means harmless
            _tail_new = new[len(out2):] if new[:len(out2) - 1] == out2[:-1] else None
            verdict = f"rule alone stops at {e2} ({why2}); built goes to {built_end}"
            same_prefix = new[:len(out2)] == out2
            extra_old = lines[e2:built_end]
            extra_new = new[len(out2):]
            verdict += f"; built's first {len(out2)} lines {'equal' if same_prefix else 'differ from'} the minimal wrap; extra old {len(extra_old)} lines vs built's remaining {len(extra_new)}: {'IDENTICAL' if extra_old == extra_new else 'REFLOWED'}"
        print(f"[{i}] {const} {a}-{built_end} asked {b}; last change in old line {ll + 1} (file {bmin}): {verdict}")


if __name__ == "__main__":
    main()
