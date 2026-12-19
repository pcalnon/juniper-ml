#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rebuild61.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: header_rounds -> _header_rounds.
"""Rebuild round 28's 61 archived .py files from their sources: strip the archiver's three header lines (after a
shebang, if any), compare the body with the lane's scratch file the header names, compare the archived file with the
CodeQL fixer's pre-fix copy, and print the fixer's edits (a unified diff) where they differ.

    python3 rebuild61.py <dir holding the archived files>
"""
import difflib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
R28 = WT / "tmp/phase16-round28"
arch = Path(sys.argv[1])
SRC = {"a": R28 / "lane16PR28A", "b": R28 / "lane16PR28B", "o": R28 / "o"}
PRE = {"a": R28 / "orch/pre_codeql", "b": R28 / "orch/pre_codeql", "o": R28 / "orch/pre_codeql_o"}
counts = {"a": 0, "b": 0, "o": 0}
fixed = []
problems = []
_header_rounds = set()
for f in sorted(arch.glob("2026-11-06_phase16_r28_[abo]_*.py")):
    lane = f.name.split("_")[3]
    counts[lane] += 1
    lines = f.read_text(encoding="utf-8").split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    h1, h2, h3 = lines[k:k + 3]
    if not (h1.startswith("# Archived 2026-11-06: Phase 16 review, round 28, ") and h3 == "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."):
        problems.append(f"{f.name}: header shape")
    m = re.match(r"# Its own probe, copied from the lane's scratch path '([^']+)'; content unchanged below this header\.$", h2)
    if not m:
        problems.append(f"{f.name}: header line 2")
        continue
    body = "\n".join(lines[:k] + lines[k + 3:])
    src = SRC[lane] / m.group(1)
    if not src.exists():
        problems.append(f"{f.name}: source {src} missing")
        continue
    src_text = src.read_text(encoding="utf-8")
    pre = PRE[lane] / f.name
    pre_text = pre.read_text(encoding="utf-8") if pre.exists() else None
    arch_text = f.read_text(encoding="utf-8")
    pre_body_ok = None
    if pre_text is not None:
        pl = pre_text.split("\n")
        kp = 1 if pl[0].startswith("#!") else 0
        pre_body_ok = "\n".join(pl[:kp] + pl[kp + 3:]) == src_text
    body_eq_src = body == src_text
    arch_eq_pre = arch_text == pre_text
    if not pre_body_ok:
        problems.append(f"{f.name}: pre-fix copy's body != source ({src.relative_to(R28)})")
    if not arch_eq_pre:
        fixed.append(f.name)
        print(f"== {f.name}: the fixer's edits (pre-fix -> archived):")
        for d in difflib.unified_diff(pre_text.split("\n"), arch_text.split("\n"), n=0, lineterm=""):
            if d.startswith(("---", "+++")):
                continue
            print("   " + d[:170])
    elif not body_eq_src:
        problems.append(f"{f.name}: archived body != source but equals its pre-fix copy")
print("counts", counts, "total", sum(counts.values()))
print("fixed (archived != pre-fix):", len(fixed), [n.split("_r28_")[1] for n in fixed])
print("problems:", problems if problems else "none")
