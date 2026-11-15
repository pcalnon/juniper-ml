# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkF2/start_bounds.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; dropped import(s): re (from `import re`).
"""For each GROW window that starts on a continuation line (indent == rest), print, at 57ab577a, the line before it
(its length, whether it is in the same paragraph) and the new first token's length, and whether the token would fit.
For each window, print the line after it in 57ab577a: its kind and whether its first token would fit on the window's
last line."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import win_check as W  # noqa: E402


def main():
    src, spec = W.parse_src(W.SRC), W.parse_spec(W.SPEC)
    for i, (s, t) in enumerate(zip(src, spec), 1):
        if s["head"][0] != "GROW":
            continue
        const = s["head"][1]
        first, rest, width = W.pfx(s["head"][4]), W.pfx(s["head"][5]), int(s["head"][6])
        L = W.NEW[const].split("\n")
        ns, _ = W.find_line(W.NEW[const], t["new"])
        ne = ns + len(t["new"]) - 1
        prev, nxt = L[ns - 2], (L[ne] if ne < len(L) else "")
        tok0 = W.toks(t["new"][0][len(first):].strip())[0]
        kind_prev = "blank" if not prev.strip() else ("opener" if W.opens(prev.lstrip(" ") if rest != "> " else prev[2:], rest) else f"text@{len(prev) - len(prev.lstrip(' '))}")
        start = ""
        if first == rest:
            fits = len(prev) + 1 + len(tok0) <= width
            start = f"START prev {ns - 1} ({len(prev)}, {kind_prev}) + tok {len(tok0)} -> {'FITS' if fits else 'no'}"
        body = nxt[len(rest):] if nxt.startswith(rest) else None
        if body is None or not body.strip():
            kn = "blank/other-prefix"
            fit2 = ""
        elif body.startswith(" "):
            kn = "deeper"
            fit2 = ""
        elif W.opens(body, rest):
            kn = "opener"
            fit2 = ""
        else:
            kn = "continuation"
            t1 = W.toks(body.strip())[0]
            fit2 = "FITS" if len(t["new"][-1]) + 1 + len(t1) <= width else "no"
        print(f"[{i}] {const} 57ab {ns}-{ne}: {start} | END last {len(t['new'][-1])}, next {ne + 1} {kn} {fit2}")


if __name__ == "__main__":
    main()
