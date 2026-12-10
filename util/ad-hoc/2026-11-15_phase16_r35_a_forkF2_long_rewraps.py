# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/long_rewraps.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: firstpair -> _firstpair.
"""For each GROW block: leading/trailing lines identical between old and new, the first pair's position, and the growth
trace from the asked end (last line length and next token length at each step).  Uses win_check's parsers."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import win_check as W  # noqa: E402


def trace(lines, a, b, first, rest, width, pairs, limit):
    text = " ".join([lines[a - 1][len(first):].strip()] + [ln[len(rest):].strip() for ln in lines[a:b]])
    for o, n in pairs:
        text = text.replace(o, n, 1)
    steps = []
    while True:
        for w in range(width, width - 11, -1):
            out = W.gwrap(text, w, first, rest)
            if not any(W.opens(x[len(rest):], rest) for x in out[1:]):
                break
        nxt = b + 1
        if nxt > limit or nxt > len(lines):
            steps.append((b, len(out[-1]), None, "limit"))
            return steps
        ln = lines[nxt - 1]
        body = ln[len(rest):]
        if not ln.startswith(rest) or not body.strip() or body[0] == " " or W.opens(body, rest):
            steps.append((b, len(out[-1]), None, "para end"))
            return steps
        t = len(W.toks(body.strip())[0])
        last = len(out[-1])
        if last >= 0.8 * width and last + 1 + t > width:
            steps.append((b, last, t, "full"))
            return steps
        steps.append((b, last, t, "grow" + (" (<80%)" if last < 0.8 * width else " (token fits)")))
        text = text + " " + body.strip()
        b = nxt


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
        old, new = t["old"], t["new"]
        lead = 0
        while lead < min(len(old), len(new)) and old[lead] == new[lead]:
            lead += 1
        trail = 0
        while trail < min(len(old), len(new)) - lead and old[-1 - trail] == new[-1 - trail]:
            trail += 1
        # line of the first pair's old phrase in the old text
        _firstpair = None
        for o, _n in s["pairs"]:
            for k, ln in enumerate(old):
                if o.split()[0] in ln:
                    pass
        tr = trace(lines, a, b, first, rest, width, s["pairs"], limit)
        grew = len(old) - (b - a + 1)
        print(f"[{i}] {const} {a}-{a + len(old) - 1} asked {b}: {len(old)}->{len(new)}; same leading {lead}, trailing {trail}; grew {grew}")
        if grew or len(new) - len(old) >= 7:
            for (bb, last, tk, why) in tr:
                print(f"      at end {bb}: last {last}, next token {tk}: {why}")


if __name__ == "__main__":
    main()
