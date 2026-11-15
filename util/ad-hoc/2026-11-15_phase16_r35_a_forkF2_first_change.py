# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/first_change.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""For each GROW block: the old line holding the first changed word and the last changed word (by word diff of old vs
new), against the number of identical leading / trailing lines.  A window whose identical leading lines are fewer than
the lines before its first change rewrapped lines its pairs do not touch."""
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import win_check as W  # noqa: E402


def line_of_word(lines, first, rest, widx):
    n = 0
    for k, ln in enumerate(lines):
        body = ln[len(first if k == 0 else rest):]
        c = len(body.split())
        if widx < n + c:
            return k
        n += c
    return len(lines) - 1


def main():
    src, spec = W.parse_src(W.SRC), W.parse_spec(W.SPEC)
    for i, (s, t) in enumerate(zip(src, spec), 1):
        if s["head"][0] != "GROW":
            continue
        first, rest = W.pfx(s["head"][4]), W.pfx(s["head"][5])
        old, new = t["old"], t["new"]
        ow = " ".join([old[0][len(first):]] + [x[len(rest):] for x in old[1:]]).split()
        nw = " ".join([new[0][len(first):]] + [x[len(rest):] for x in new[1:]]).split()
        ops = [op for op in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes() if op[0] != "equal"]
        fi = ops[0][1]
        la = ops[-1][2] - 1 if ops[-1][2] > ops[-1][1] else ops[-1][1]
        fl = line_of_word(old, first, rest, fi)
        ll = line_of_word(old, first, rest, min(la, len(ow) - 1))
        lead = 0
        while lead < min(len(old), len(new)) and old[lead] == new[lead]:
            lead += 1
        flag = "  <-- reflowed before first change" if lead < fl else ""
        # widths of old lines before the first change vs greedy
        print(f"[{i}] {s['head'][1]} {s['head'][2]}: first change in old line {fl + 1}/{len(old)}, last in {ll + 1}; identical leading {lead}{flag}")
        if flag:
            for k in range(lead, fl + 1):
                print(f"      old {k + 1}: ({len(old[k])}) {old[k][:90]!r}")
                print(f"      new {k + 1}: ({len(new[k])}) {new[k][:90]!r}")


if __name__ == "__main__":
    main()
