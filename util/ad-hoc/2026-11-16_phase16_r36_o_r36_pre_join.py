# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_pre_join.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34, pre-launch pass (the orchestrator's fork): print a line window of a file as the spec builder joins it
(``r36_spec_build.py``'s ``grow()``: the first line's text after its prefix, stripped, then each later line's text
after the rest prefix, stripped, one space between), so that a ``<<<`` phrase of a ``GROW`` block can be copied from
the file's own text and never typed. With ``--from`` and ``--to`` it prints only the part of the joined text from the
first anchor through the second, both included, each having to occur exactly once. Usage, from the juniper-ml worktree
root:
    python3 -B tmp/phase16-round36/o/r36_pre_join.py <file> <first> <last> <indent> <rest> [--from TEXT] [--to TEXT]
``indent`` and ``rest`` are a number of spaces, or ``q`` for ``> ``, as in a ``GROW`` head. It prints the text and
one newline; it writes nothing.
"""

import sys
from pathlib import Path


def prefix(tok):
    return "> " if tok == "q" else " " * int(tok)


def main():
    args = sys.argv[1:]
    start = end = None
    if "--from" in args:
        k = args.index("--from")
        start = args[k + 1]
        del args[k : k + 2]
    if "--to" in args:
        k = args.index("--to")
        end = args[k + 1]
        del args[k : k + 2]
    path, a, b, first, rest = args[0], int(args[1]), int(args[2]), prefix(args[3]), prefix(args[4])
    lines = Path(path).read_text(encoding="utf-8").split("\n")
    for k in range(a, b + 1):
        want = first if k == a else rest
        if not lines[k - 1].startswith(want):
            sys.exit(f"line {k}: not prefixed {want!r}: {lines[k - 1][:60]!r}")
    text = " ".join([lines[a - 1][len(first) :].strip()] + [ln[len(rest) :].strip() for ln in lines[a:b]])
    if start is not None:
        if text.count(start) != 1:
            sys.exit(f"--from occurs {text.count(start)} times")
        text = text[text.index(start) :]
    if end is not None:
        if text.count(end) != 1:
            sys.exit(f"--to occurs {text.count(end)} times")
        text = text[: text.index(end) + len(end)]
    print(text)


if __name__ == "__main__":
    main()
