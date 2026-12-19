# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p09_builder_tests.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: warn -> _warn.
"""Lane 16P-R22A probe 09: round 21's spec builder against round 20's on known inputs.

Loads both archived builders by path (each has a 3-line archive header) and runs:
  T1 the q wrap's first space; T2 the # test (body and column 0); T3 '>  ' lines in a q window's asked lines;
  T4 the window-end rule (grows past 80% while the next token fits); T5 the stated last line (maxend);
  T6 the window-start warning; T7 what growth does at a list item, a table row, a heading, a fence and a deeper
  indent; T8 the STOPS label of a maxend stop.

Usage: python3 p09_builder_tests.py <round-20 builder> <round-21 builder>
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


def try_grow(mod, lines, a, b, first, rest, width, pairs=(), limit=None):
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            end, out = mod.grow(lines, a, b, first, rest, width, list(pairs), limit or len(lines))
        return end, out, buf.getvalue().strip()
    except SystemExit as e:
        return None, [f"SystemExit: {e}"], buf.getvalue().strip()


def main():
    b20, b21 = load(sys.argv[1], "b20"), load(sys.argv[2], "b21")
    q = "> "
    print("T1 q wrap:")
    for name, m in (("r20", b20), ("r21", b21)):
        print(f"   {name}: {m.wrap('alpha beta gamma', 117, q, q)!r}; spaces-first: {m.wrap('alpha beta', 117, '   ', '   ')!r}")
    print("T2 # test (OPENS.match / opens):")
    for body in ("#2360's auto", "# Heading", "## x", "#", "####### x", "#\tx"):
        r20 = bool(b20.OPENS.match(body))
        r21 = b21.opens(body, "     ")
        r21c0 = b21.opens(body, "")
        print(f"   {body!r:16s} r20={r20} r21(rest=5)={r21} r21(col0)={r21c0}")
    print("T3 '>  ' in a q window's asked lines:")
    lines = [">  alpha beta", "> gamma delta", ""]
    for name, m in (("r20", b20), ("r21", b21)):
        print(f"   {name}: {try_grow(m, lines, 1, 2, q, q, 117)}")
    print("T4 window end (width 20):")
    cases = {
        "next token fits (18 + 1 + 1 = 20)": ["aaaa bbbb cccc ddd", "e ffff gggg", "hh", ""],
        "next token does not fit (19 + 1 + 2 > 20)": ["aaaa bbbb cccc dddd", "ee ffff", ""],
        "under 80% (10), grows": ["aaaa bbbb", "cccc dddd eeee", ""],
    }
    for label, ls in cases.items():
        for name, m in (("r20", b20), ("r21", b21)):
            print(f"   {label} {name}: {try_grow(m, ls, 1, 1, '', '', 20)}")
    print("T5 stated last line (r21 maxend via limit):")
    ls = ["aaaa", "bbbb", "cccc", "dddd", ""]
    print(f"   r21 limit 2: {try_grow(b21, ls, 1, 1, '', '', 40, limit=2)}; STOPS[-1]={b21.STOPS[-1]!r}")
    print("T6 window-start warning (r21):")
    ls = ["   short", "   alpha beta gamma", "   delta", ""]
    print(f"   {try_grow(b21, ls, 2, 3, '   ', '   ', 40)}")
    print("T7 growth stops (width 118, short first line):")
    for label, nxt in (("list item", "- item"), ("table row", "| a | b |"), ("heading", "## H"), ("fence", "```bash"),
                       ("tilde fence", "~~~"), ("deeper indent", " deeper"), ("quote, no space", ">x"), ("html", "<div>")):
        ls = ["alpha beta", nxt, "after", ""]
        for name, m in (("r20", b20), ("r21", b21)):
            end, out, _warn = try_grow(m, ls, 1, 1, "", "", 118)
            print(f"   {label:16s} {name}: end={end} out={out}")
    print("T8 the label of a maxend stop is 'next block':", b21.STOPS)
    print("T9 window-start warning after a list item's FIRST line (prefix '  - ', continuation '    '):")
    ls = ["  - alpha beta", "    gamma delta", ""]
    print(f"   r21: {try_grow(b21, ls, 2, 2, '    ', '    ', 40)}  (14 + 1 + len('gamma') = 20 <= 40: a seam, no warning)")
    ls = ["    alpha beta", "    gamma delta", ""]
    print(f"   r21, same text after a continuation line: {try_grow(b21, ls, 2, 2, '    ', '    ', 40)}")


if __name__ == "__main__":
    main()
