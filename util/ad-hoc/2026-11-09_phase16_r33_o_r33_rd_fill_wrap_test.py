# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_rd_fill_wrap_test.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (fork of session 4d06bd18): trial-fill round 33's record (its two parts) and archive section with the
pass1 values (``orch/r33_fill_values_pass1.json``) and test values for the builder's four figures, wrap both by round
19's ``r19_wrap_items.py`` at 118, as the build tool does, and check the wrapped texts: no placeholder left, no line
over 118 but one code span alone, no odd backticks, and no continuation line that begins like an ordered list item
(Lane 16P-R33A's NIT 13's shape) or a bullet. Writes only ``fork_rd/test_{record,archive}_{filled,wrapped}.txt``.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/orch/fork_rd/rd_fill_wrap_test.py
"""

import json
import re
import subprocess  # nosec B404 - runs round 19's wrap tool with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round33/orch")
D = ORCH / "fork_rd"
WRAP = "tmp/phase16-round19/o/r19_wrap_items.py"
TEST = {"PRPATHS": "2,200", "LINKFILES": "1,800", "ONUM": "70", "OEXCL": "0"}
OPENER = re.compile(r"^\s*(\d+[.)]|[*+])\s")  # a "- " sub-item at its own indent is a real item, not flagged


def main():
    values = json.loads((ORCH / "r33_fill_values_pass1.json").read_text(encoding="utf-8"))
    values.update(TEST)
    texts = {
        "record": (ORCH / "r33_record_part1.txt").read_text(encoding="utf-8") + (ORCH / "r33_record_part2.txt").read_text(encoding="utf-8"),
        "archive": (ORCH / "r33_archive_src_tmpl.txt").read_text(encoding="utf-8"),
    }
    bad = 0
    for name, text in texts.items():
        for k, v in values.items():
            text = text.replace(f"@@{k}@@", v)
        left = sorted(set(re.findall(r"@@[A-Z0-9]+@@", text)))
        if left:
            print(f"{name}: unfilled {left}")
            bad += 1
        filled = D / f"test_{name}_filled.txt"
        filled.write_text(text, encoding="utf-8")
        wrapped = D / f"test_{name}_wrapped.txt"
        r = subprocess.run([sys.executable, "-B", WRAP, str(filled), "118", str(wrapped)], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        if r.returncode:
            print(f"{name}: wrap exit {r.returncode}: {r.stderr.strip()[:300]}")
            bad += 1
            continue
        lines = wrapped.read_text(encoding="utf-8").split("\n")
        prev = ""
        for n, ln in enumerate(lines, 1):
            body = ln.strip()
            if len(ln) > 118 and not (body.startswith("`") and body.count("`") == 2):
                print(f"{name}:{n}: over 118 ({len(ln)})")
                bad += 1
            if ln.count("`") % 2:
                print(f"{name}:{n}: odd backticks")
                bad += 1
            # a continuation line (deeper than its item's opener) that itself looks like an opener
            if prev.strip() and OPENER.match(ln) and not ln.lstrip().startswith("- **") and len(ln) - len(ln.lstrip()) > 2:
                print(f"{name}:{n}: continuation shaped like an opener: {ln[:60]!r}")
                bad += 1
            prev = ln
        print(f"{name}: {len(lines)} wrapped lines, widest {max(map(len, lines))}")
    print(f"flagged {bad}")


if __name__ == "__main__":
    main()
