# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p15_builder_cases.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: known-input cases for round 22's and round 23's spec builders (grow() and opens()), on a
'>' followed by a non-space as a growth stop and as a refused continuation line's start, in an indented window and
in a q (banner) window, plus controls a builder must not stop at.

Usage: python3 p15_builder_cases.py <r22 builder> <r23 builder>
"""

import contextlib
import importlib.util
import io
import sys


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(mod, lines, a, b, first, rest, width):
    mod.STOPS.clear()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            end, out = mod.grow(lines, a, b, first, rest, width, [], len(lines))
        except SystemExit as exc:
            return None, [str(exc)], "raised"
    return end, out, mod.STOPS[-1] if mod.STOPS else "?"


CASES = [
    ("indented stop at >=", ["  short", "  >=0.6.0 floors it", "  tail words"], 1, 1, "  ", "  ", 60),
    ("q stop at nested >=", ["> short", "> >=0.6.0 floors it", "> tail words"], 1, 1, "> ", "> ", 60),
    ("q stop at nested > ", ["> short", "> > quoted", "> tail words"], 1, 1, "> ", "> ", 60),
    ("control: mid-line >=", ["  short", "  x >=0.6.0 floors it", "  tail words"], 1, 1, "  ", "  ", 60),
    ("control: line starts '=' not '>'", ["  short", "  =0.6.0 floors it", "  tail words"], 1, 1, "  ", "  ", 60),
    ("wrap refusal indented", ["  aaaa bbbb cccc dddd eeee >=0.6.0 gggg"], 1, 1, "  ", "  ", 30),
    ("wrap refusal q", ["> aaaa bbbb cccc dddd eeee >=0.6.0 gggg"], 1, 1, "> ", "> ", 30),
    ("wrap refusal '>' token alone", ["  aaaa bbbb cccc dddd eeee > gggg"], 1, 1, "  ", "  ", 30),
]


def main():
    b22 = load(sys.argv[1], "b22")
    b23 = load(sys.argv[2], "b23")
    for name, lines, a, b, first, rest, width in CASES:
        for label, mod in (("r22", b22), ("r23", b23)):
            end, out, stop = run(mod, lines, a, b, first, rest, width)
            cont_gt = [ln for ln in out[1:] if ln[len(rest):].startswith(">")] if end is not None else []
            print(f"{name:34s} {label}: end={end} stop={stop!r} out={out} continuation-starts-with->: {bool(cont_gt)}")


if __name__ == "__main__":
    main()
