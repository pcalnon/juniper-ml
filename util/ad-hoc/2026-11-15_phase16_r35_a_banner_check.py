# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R35A, item 17: the five banners.

For each handoff: its banner (the block of lines from line 3 that start with '>'), split into paragraphs at bare '>'
lines; each paragraph re-wrapped greedily at 117 with '> ' before every line, a code span with its touching
punctuation one token (my own tokenizer); prints whether each paragraph reproduces, the widest line, and lines with
more than one space after '>'. With a pre-banner copy: whether the handoff equals it with only the banner and one
blank line inserted at line 3.
Usage: python3 -B banner_check.py <handoff> [<pre-banner copy>]
"""

import sys
from pathlib import Path


def toks(s):
    out, cur, span = [], "", False
    for ch in s:
        if ch == "`":
            span = not span
        if ch == " " and not span:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def wrap(text, width, pre="> "):
    lines, cur, started = [], pre, False
    for t in toks(text):
        if started and len(cur) + 1 + len(t) > width:
            lines.append(cur)
            cur = pre + t
        else:
            cur = (cur + " " + t) if started else (cur + t)
        started = True
    lines.append(cur)
    return lines


h = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
i = 2
while i < len(h) and h[i].startswith(">"):
    i += 1
banner = h[2:i]
print(f"{Path(sys.argv[1]).name}: banner lines 3-{i} ({len(banner)}), line {i + 1} is {'blank' if h[i] == '' else repr(h[i][:30])}")
paras, cur = [], []
for ln in banner:
    if ln.strip() == ">":
        paras.append(cur)
        cur = []
    else:
        cur.append(ln)
paras.append(cur)
for k, p in enumerate(paras):
    if not p:
        continue
    text = " ".join(x[1:].strip() for x in p)
    ok = wrap(text, 117) == p
    extra = [n for n, x in enumerate(p) if x.startswith(">  ")]
    print(f"  para {k}: {len(p)} lines, widest {max(len(x) for x in p)}, reproduces at 117: {ok}, lines with >1 space after '>': {extra}")
    if not ok:
        w = wrap(text, 117)
        for a, b in zip(w, p):
            if a != b:
                print(f"    first difference: mine {a[-40:]!r} / file {b[-40:]!r}")
                break
odd = [n + 3 for n, x in enumerate(banner) if x.count("`") % 2]
print(f"  banner lines with odd backticks: {odd}")
if len(sys.argv) > 2:
    pre = Path(sys.argv[2]).read_text(encoding="utf-8").split("\n")
    rebuilt = h[:2] + h[i + 1:]
    print(f"  equals pre-banner copy with banner + one blank removed: {rebuilt == pre}; blank after banner: {h[i] == ''}")
