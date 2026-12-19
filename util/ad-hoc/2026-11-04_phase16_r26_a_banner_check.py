# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: rewrap each handoff's banner blockquote(s) by round 25's builder's rule at 117 with ``> `` and compare.

For each file, every run of consecutive lines starting with ``>`` is one paragraph unless a line is a bare ``>``
(which separates paragraphs). Each paragraph is joined (text after ``>``, stripped, one space between) and rewrapped
by the builder's ``wrap()`` at the width; the result is compared with the file's lines. Also reports lines with more
than one space after ``>``, lines over the width, and odd backtick counts.

Usage: python3 banner_check.py <builder.py> <width> <file> [<file> ...]
"""

import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b25", sys.argv[1])
b25 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b25)


def paragraphs(lines):
    out, cur = [], []
    for n, ln in enumerate(lines, 1):
        if ln.startswith(">"):
            if ln.strip() == ">":
                if cur:
                    out.append(cur)
                cur = []
            else:
                cur.append((n, ln))
        else:
            if cur:
                out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def main():
    width = int(sys.argv[2])
    for path in sys.argv[3:]:
        lines = Path(path).read_text(encoding="utf-8").split("\n")
        print(f"== {Path(path).name}")
        for para in paragraphs(lines):
            nums = [n for n, _ in para]
            text = " ".join(ln[1:].strip() for _, ln in para)
            new = b25.wrap(text, width, "> ", "> ")
            old = [ln for _, ln in para]
            extra = [n for n, ln in para if ln.startswith(">  ")]
            over = [(n, len(ln)) for n, ln in para if len(ln) > width]
            odd = [n for n, ln in para if ln.count("`") % 2]
            same = new == old
            print(f"   lines {nums[0]}-{nums[-1]} ({len(old)}): rewrap at {width} reproduces: {same}; extra space after '>': {extra}; over: {over}; odd backticks: {odd}")
            if not same:
                for k in range(max(len(old), len(new))):
                    o = old[k] if k < len(old) else "<none>"
                    w = new[k] if k < len(new) else "<none>"
                    if o != w:
                        print(f"      first difference at paragraph line {k + 1} (file line {nums[0] + k}):")
                        print(f"        file   ({len(o):3d}): {o[:130]!r}")
                        print(f"        rewrap ({len(w):3d}): {w[:130]!r}")
                        break


if __name__ == "__main__":
    main()
