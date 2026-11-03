# Archived 2026-11-03: Phase 16 review, round 24, Lane 16P-R24A (replay and re-derivation of round 23's generated pass, its builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R24A probe: rebuild each archived round-23 file (lanes a, b, o) from its scratch source under the
archiver's three-line header, and print, for any that differs, a unified diff (home paths masked). Also compiles
each archived file in memory (compile(), no .pyc written) and reports the header's lane label and source path.

Usage: python3 p07_rebuild_archive.py <dir holding util/ad-hoc/ archived files> <round-23 tmp dir>
"""

import difflib
import re
import sys
from pathlib import Path

HOME_RX = re.compile(r"/home/[A-Za-z0-9_.-]+")


def mask(s):
    return HOME_RX.sub("/home/<u>", s)


def main():
    arch_dir = Path(sys.argv[1]) / "util/ad-hoc"
    r23 = Path(sys.argv[2])
    files = sorted(arch_dir.glob("*_phase16_r23_*.py"))
    print(f"{len(files)} archived files")
    same = differ = compiled = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        try:
            compile(text, str(f), "exec")
            compiled += 1
        except SyntaxError as exc:
            print(f"SYNTAX {f.name}: {exc}")
        lines = text.split("\n")
        hi = next((i for i, ln in enumerate(lines[:6]) if ln.startswith("# Archived ")), None)
        if hi is None:
            print(f"?? {f.name}: no archive header")
            continue
        m = re.search(r"copied from the lane's scratch path '([^']+)'", lines[hi + 1])
        lane = re.search(r"\(lane '([a-z])'\)", lines[hi])
        if not m or not lane:
            print(f"?? {f.name}: header not recognised")
            continue
        if hi:
            print(f"   note {f.name}: {hi} line(s) before the archive header: {[mask(x)[:60] for x in lines[:hi]]}")
        lines = lines[:hi] + ["#HDR1", "#HDR2", "#HDR3"] + lines[hi + 3:]
        lines = lines[:hi] + lines[hi + 3:]
        lines = ["#HDR1", "#HDR2", "#HDR3"] + lines
        src_rel, ln = m.group(1), lane.group(1)
        base = {"a": r23 / "lane16PR23A", "b": r23 / "lane16PR23B", "o": r23 / "o"}[ln]
        src = base / src_rel
        if not src.exists():
            print(f"!! {f.name}: source {src} missing")
            continue
        body = "\n".join(lines[3:])
        orig = src.read_text(encoding="utf-8")
        if body == orig:
            same += 1
            continue
        differ += 1
        print(f"== {f.name} (lane {ln}, source {src_rel}) differs from its source:")
        for d in difflib.unified_diff(orig.split("\n"), lines[3:], "source", "archived-body", n=0, lineterm=""):
            print("   " + mask(d)[:400])
    print(f"same {same}, differ {differ}, compiled {compiled} of {len(files)}")


if __name__ == "__main__":
    main()
