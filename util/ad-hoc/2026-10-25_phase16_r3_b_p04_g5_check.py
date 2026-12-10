#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_g5_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: check the G5 rewrite's second version against its stated history.

- which 2026-10-10 lane probes carry the marker at 5b6fdb57, and how many there are;
- reverse() of each at 5b6fdb57 against its blob at 3050eaec and at 1c38266a;
- the marker's position (above the 2026-10-10 header?), the header split (unmodified / CodeQL);
- every rewritten assignment's value on this host against its archived literal;
- what 486e05ba's first rewrite changed that 5b6fdb57's does not (the trailing-slash pair).
"""
import ast
import importlib.util
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
T = {tag: BASE / f"tree_{tag}" / "util" / "ad-hoc" for tag in ("5b6f", "486e", "3050", "1c38")}
spec = importlib.util.spec_from_file_location("g5", T["5b6f"] / "2026-10-24_phase16_home_path_literal_rewrite.py")
g5 = importlib.util.module_from_spec(spec)
sys.modules["g5"] = g5
spec.loader.exec_module(g5)
NEEDLE = g5.NEEDLE
PROBE = re.compile(r"^2026-10-10_phase12_r[0-9][^/]*_.*\.py$")
probes = sorted(p.name for p in T["5b6f"].iterdir() if PROBE.match(p.name))
print("probes matching 2026-10-10_phase12_r[0-9]*_*.py at 5b6f:", len(probes))
marked = [n for n in probes if g5.MARKER in (T["5b6f"] / n).read_text(encoding="utf-8")]
print("carrying the marker:", len(marked))
needle_left = [n for n in probes if NEEDLE in (T["5b6f"] / n).read_text(encoding="utf-8")]
print("still holding the needle at 5b6f:", len(needle_left), needle_left[:5])

rev_eq_3050 = rev_eq_1c38 = 0
bad_rev = []
hdr_unmod = hdr_cq = hdr_other = 0
marker_above_header = marker_first_line = marker_after_shebang = 0
shebang = 0
marker_counts = []
assign_total = 0
value_mismatch = []
first_version_changed = []
for n in marked:
    t5 = (T["5b6f"] / n).read_text(encoding="utf-8")
    t3 = (T["3050"] / n).read_text(encoding="utf-8")
    t1 = (T["1c38"] / n).read_text(encoding="utf-8")
    r = g5.reverse(t5)
    if r == t3:
        rev_eq_3050 += 1
    else:
        bad_rev.append(n)
    if r == t1:
        rev_eq_1c38 += 1
    lines = t5.splitlines(keepends=True)
    marker_counts.append(t5.count(g5.MARKER))
    mi = lines.index(g5.MARKER)
    if lines[0].startswith("#!"):
        shebang += 1
        if mi == 1:
            marker_after_shebang += 1
    elif mi == 0:
        marker_first_line += 1
    # the 2026-10-10 header: the first line mentioning "unmodified" or "modified 2026-10-10"
    hi = None
    for i, ln in enumerate(lines):
        if "unmodified" in ln or "modified 2026-10-10" in ln:
            hi = i
            break
    if hi is not None and mi < hi:
        marker_above_header += 1
    joined = t3
    if "only for CodeQL" in joined:
        hdr_cq += 1
    elif "unmodified" in joined:
        hdr_unmod += 1
    else:
        hdr_other += 1
    # values: pair each archived needle line with its rewritten line (same order)
    old_lines = [ln for ln in t3.splitlines() if NEEDLE in ln]
    new_lines = [ln for ln in t5.splitlines() if "Path.home()" in ln and "=" in ln and not ln.lstrip().startswith("#")]
    if len(old_lines) != len(new_lines):
        value_mismatch.append((n, "count", len(old_lines), len(new_lines)))
        continue
    for o, w in zip(old_lines, new_lines):
        assign_total += 1
        ov = ast.literal_eval(o.split("=", 1)[1].split("#")[0].strip().replace("Path(", "").rstrip(")")) if "Path(" in o else ast.literal_eval(o.split("=", 1)[1].split("#")[0].strip())
        expr = w.split("=", 1)[1].split("#")[0].strip()
        nv = eval(expr, {"Path": Path, "str": str})  # nosec - our own extracted constants, Path/str only
        if "Path(" in o:
            ok = Path(ov) == nv
        else:
            ok = ov == nv
        if not ok:
            value_mismatch.append((n, o.strip(), w.strip(), repr(nv)))
    # what the first rewrite (486e) changed relative to the archived text
    t4 = (T["486e"] / n).read_text(encoding="utf-8")
    for o, w in zip(old_lines, [ln for ln in t4.splitlines() if "Path.home()" in ln and "=" in ln and not ln.lstrip().startswith("#")]):
        expr = w.split("=", 1)[1].split("#")[0].strip()
        nv = eval(expr, {"Path": Path, "str": str})  # nosec
        if "Path(" in o:
            ov = Path(o.split('Path("', 1)[1].split('")', 1)[0])
            if ov != nv:
                first_version_changed.append((n, o.strip(), repr(nv)))
        else:
            ov = ast.literal_eval(o.split("=", 1)[1].split("#")[0].strip())
            if ov != nv:
                first_version_changed.append((n, o.strip()[:90], repr(nv)[-30:]))

print("reverse(5b6f) == 3050eaec blob:", rev_eq_3050, "of", len(marked), "bad:", bad_rev[:5])
print("reverse(5b6f) == 1c38266a blob:", rev_eq_1c38, "of", len(marked))
print("headers at 3050: unmodified", hdr_unmod, "CodeQL", hdr_cq, "other", hdr_other)
print("marker count per file:", sorted(set(marker_counts)))
print("files with a shebang:", shebang, "marker after shebang:", marker_after_shebang, "marker on line 1 (no shebang):", marker_first_line)
print("marker above the 2026-10-10 header line:", marker_above_header, "of", len(marked))
print("rewritten assignments:", assign_total, "value mismatches on this host:", len(value_mismatch))
for v in value_mismatch[:10]:
    print("  ", v)
print("first version (486e) changed values:", len(first_version_changed))
for v in first_version_changed:
    print("  ", v)
