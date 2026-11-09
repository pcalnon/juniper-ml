# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_shape/narrowed.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: i_old -> _i_old.
"""For each GROW window of round 31's spec, find the width the builder wrapped it at and why (Lane 16P-R32A fork, item 7 (3)).

Usage: python3 -B narrowed.py <r31_spec_src.txt> <r31_spec.txt> <archived spec builder copy>

Imports the archived builder (by path) for ``wrap``, ``opens``, ``tokens`` and ``prefix``. For each GROW source block
(zipped in order with the spec's emitted blocks), joins the emitted new lines' text, re-wraps it at the nominal width
and 1 to 10 narrower, reports the first width at which no continuation line opens a block (the builder's choice), whether
that wrap equals the emitted lines, and, when narrowed, the continuation line(s) that open a block at the nominal width.
Then lists each emitted line that could take the next line's first token at the NOMINAL width, with whether that is
explained by the narrowing.
"""

import importlib.util
import sys
from pathlib import Path


def load(path):
    spec = importlib.util.spec_from_file_location("b31", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def blocks(path):
    out, cur = [], None
    for line in Path(path).read_text(encoding="utf-8").split("\n"):
        if line.startswith("@@ "):
            cur = {"head": line[3:].partition(" | ")[0].split(), "body": []}
            out.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return out


def main():
    src = blocks(sys.argv[1])
    spec = blocks(sys.argv[2])
    b = load(sys.argv[3])
    assert len(src) == len(spec), (len(src), len(spec))
    for s, e in zip(src, spec):
        if s["head"][0] != "GROW":
            continue
        const, a = s["head"][1], s["head"][2]
        first, rest, width = b.prefix(s["head"][4]), b.prefix(s["head"][5]), int(s["head"][6])
        body = e["body"]
        _i_old, i_new = body.index("<<<"), body.index(">>>")
        new = [ln for ln in body[i_new + 1:] if not (ln.startswith("{{+ ") and ln.endswith("}}"))]
        while new and new[-1] == "":
            new.pop()
        text = " ".join([new[0][len(first):].strip()] + [ln[len(rest):].strip() for ln in new[1:]])
        chosen = None
        for w in range(width, width - 11, -1):
            out = b.wrap(text, w, first, rest)
            if not any(b.opens(ln[len(rest):], rest) for ln in out[1:]):
                chosen = w
                break
        same = b.wrap(text, chosen, first, rest) == new
        note = ""
        if chosen != width:
            nom = b.wrap(text, width, first, rest)
            bad = [ln[len(rest):][:24] for ln in nom[1:] if b.opens(ln[len(rest):], rest)]
            note = f" NARROWED from {width}: at {width} a continuation line opens a block: {bad}"
        print(f"{const} {a}: wrapped at {chosen}, equals emitted: {same}{note}")
        # short lines against the nominal width inside the window
        for k in range(len(new) - 1):
            ln, nxt = new[k], new[k + 1]
            tok = b.tokens(nxt[len(rest):].strip())[0]
            if len(ln) + 1 + len(tok) <= width:
                print(f"    line {k + 1} of the window ({len(ln)}) could take {tok!r} at {width} (at {chosen}: {'fits' if len(ln) + 1 + len(tok) <= chosen else 'does not fit'})")


if __name__ == "__main__":
    main()
