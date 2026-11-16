# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f2/f2_banners.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F2 of Lane 16P-R36A (round 36): reproduce round 35's two SUPERSEDED banners independently of r35_banners.py.

For h1115f and h1115r: fill orch/banner_<key>_src.txt with the values file's FINALMAIN, FINALT and NPR (the keys the
last fill passed), collapse whitespace, wrap with the round-35 spec builder's wrap() at 117 with "> " on every line,
retrying narrower while a continuation line opens a block (the builder's opens()); compare the filled text with
orch/banner_<key>_filled.txt, the lines with orch/banner_<key>_q.txt and with orch/banner_run1/<handoff>'s banner
(the first insertion), and check that the frozen handoff equals the pre-banner copy with the lines and one blank line
inserted after its line 2. Also print the widths. Read-only.

Usage: python3 -B f2_banners.py <builder copy> <r35 orch dir> <values.json> <frozen h1115f> <frozen h1115r>
"""

import importlib.util
import json
import re
import sys
from pathlib import Path

NAMES = {
    "h1115f": "HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md",
    "h1115r": "HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md",
}


def main():
    builder, orch, values_path, ff, fr = sys.argv[1:6]
    spec = importlib.util.spec_from_file_location("bcopy", builder)
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    orch = Path(orch)
    values = json.loads(Path(values_path).read_text(encoding="utf-8"))
    frozen = {"h1115f": Path(ff), "h1115r": Path(fr)}
    for key in ("h1115f", "h1115r"):
        src = (orch / f"banner_{key}_src.txt").read_text(encoding="utf-8")
        for k in ("FINALMAIN", "FINALT", "NPR"):
            src = src.replace(f"@@{k}@@", values[k])
        left = re.findall(r"@@([A-Z][A-Z0-9_]*)@@", src)
        text = re.sub(r"\s+", " ", src).strip()
        width, lines = None, None
        for w in range(117, 106, -1):
            out = b.wrap(text, w, "> ", "> ")
            if not any(b.opens(ln[2:], "> ") for ln in out[1:]):
                width, lines = w, out
                break
        filled_kept = (orch / f"banner_{key}_filled.txt").read_text(encoding="utf-8")
        q_kept = (orch / f"banner_{key}_q.txt").read_text(encoding="utf-8")
        before = (orch / f"{key}_before_banner.md").read_text(encoding="utf-8")
        rows = before.split("\n")
        expect = "\n".join(rows[:2] + lines + [""] + rows[2:])
        got = frozen[key].read_text(encoding="utf-8")
        run1 = (orch / "banner_run1" / NAMES[key]).read_text(encoding="utf-8").split("\n")
        run1_banner = run1[2:2 + len(run1) - len(rows) - 1]
        print(f"{key}: unfilled {left}; width {width}; {len(lines)} lines; widest {max(map(len, lines))}; last {len(lines[-1])}")
        print(f"   filled text == kept _filled.txt: {text + chr(10) == filled_kept}")
        print(f"   wrapped == kept _q.txt: {chr(10).join(lines) + chr(10) == q_kept}")
        print(f"   frozen handoff == pre-banner copy + banner + blank at line 3: {got == expect}")
        print(f"   frozen line count {len(got.split(chr(10)))} = pre-banner {len(rows)} + {len(lines)} + 1: {len(got.split(chr(10))) == len(rows) + len(lines) + 1}")
        print(f"   banner_run1's banner == final banner: {run1_banner == lines} (run1 banner {len(run1_banner)} lines)")
        print(f"   any banner line over 117: {any(len(ln) > 117 for ln in lines)}")


if __name__ == "__main__":
    main()
