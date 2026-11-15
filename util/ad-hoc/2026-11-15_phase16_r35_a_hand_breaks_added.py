# Archived 2026-11-15: Phase 16 review, round 35, Lane 16P-R35A (replay and re-derivation, on 9645cbbc, of round 35's pre-launch pass, its replay, builder check and spec, values and fills, four gate runs, the slip's evidence, record and figures, then of round 34's pass, its replay, build, two forks and the orchestrator's edits, values and fills, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'hand_breaks_added.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R35A, item 18: hand breaks, over-width lines and odd-backtick lines that fall on lines a diff ADDED.

Runs tools_copy/hand_breaks.py (the archived 2026-11-07_phase16_r30_a_hand_breaks.py) on each file at its width,
parses its three lists, and keeps the entries whose line (or, for a break, the next line) the diff added on its new
side. Usage: python3 -B hand_breaks_added.py <unified diff> <tool> <file=path:width> [...]
"""

import ast
import re
import subprocess  # nosec B404 - runs the archived reader with fixed argv
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def added_lines(diff, name):
    out, cur, new = set(), None, 0
    for ln in _p16_lines(diff, encoding="utf-8"):
        if ln.startswith("+++ b/"):
            cur = ln[6:].rstrip("\n")
            continue
        if cur != name:
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
        if m:
            new = int(m.group(1))
            continue
        if ln.startswith("+"):
            out.add(new)
            new += 1
        elif ln.startswith(" "):
            new += 1
    return out


diff, tool = sys.argv[1], sys.argv[2]
for spec in sys.argv[3:]:
    name, rest = spec.split("=", 1)
    path, width = rest.rsplit(":", 1)
    r = subprocess.run([sys.executable, "-I", tool, "--width", width, path], capture_output=True, text=True, check=False)  # nosec B603
    txt = r.stdout
    breaks = [int(x) for x in re.findall(r"'`:(\d+)`'", txt.split("\n")[0])] if "hand breaks" in txt else []
    over = []
    m = re.search(r"over \d+: (\[.*?\])\n", txt)
    if m:
        over = ast.literal_eval(m.group(1))
    m = re.search(r"odd backticks: (\[.*?\])", txt)
    odd = ast.literal_eval(m.group(1)) if m else []
    add = added_lines(diff, name)
    b = [x for x in breaks if x in add or (x + 1) in add]
    o = [x for x in over if x[0] in add]
    d = [x for x in odd if x in add]
    print(f"{name.rsplit('/', 1)[-1]} (width {width}): added {len(add)}; breaks on added lines {b}; over width {o}; odd backticks {d}")
