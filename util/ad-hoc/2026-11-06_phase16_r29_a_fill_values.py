#!/usr/bin/env python3
# Archived 2026-11-06: Phase 16 review, round 29, Lane 16P-R29A (replay and re-derivation of round 28's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'fill_values.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Recover the values r28_fill_facts.py filled, by matching each template against its filled source, then rerun the
archived fill tool in a scratch root with them and compare its outputs with round 28's kept sources byte for byte.

    python3 fill_values.py <scratch root>     (the root gets tmp/phase16-round28/orch/ and the tool's copy)
"""
import re
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
ORCH = WT / "tmp/phase16-round28/orch"
BUILDER = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")
root = Path(sys.argv[1]).resolve()
values = {}
for name in ("r28_record", "r28_archive"):
    tmpl = (ORCH / f"{name}_src_tmpl.txt").read_text(encoding="utf-8")
    src = (ORCH / f"{name}_src.txt").read_text(encoding="utf-8")
    parts = re.split(r"@@([A-Z0-9_]+)@@", tmpl)
    pat, keys = "", []
    for k, part in enumerate(parts):
        if k % 2 == 0:
            pat += re.escape(part)
        else:
            if part in BUILDER:
                pat += re.escape(f"@@{part}@@")
            elif part in keys:
                pat += f"(?P={part})"
            else:
                keys.append(part)
                pat += f"(?P<{part}>.+?)"
    m = re.fullmatch(pat, src, re.S)
    if not m:
        sys.exit(f"{name}: template does not match its filled source")
    for key in keys:
        v = m.group(key)
        if key in values and values[key] != v:
            sys.exit(f"{key}: two values")
        values[key] = v
for key, v in values.items():
    print(f"{key} = {v!r}")
# Rerun the archived tool with these values in a scratch root.
o = root / "tmp/phase16-round28/orch"
o.mkdir(parents=True, exist_ok=True)
for name in ("r28_record_src_tmpl.txt", "r28_archive_src_tmpl.txt"):
    shutil.copyfile(ORCH / name, o / name)
tool = HERE / "arch/r28_fill_facts.py"
r = subprocess.run([sys.executable, "-B", str(tool), *[f"{k}={v}" for k, v in values.items()]], cwd=root,
                   capture_output=True, text=True, check=False)  # nosec B603
print("tool:", r.returncode, r.stdout.strip(), r.stderr.strip())
for name in ("r28_record_src.txt", "r28_archive_src.txt"):
    same = (o / name).read_bytes() == (ORCH / name).read_bytes()
    print(f"{'IDENTICAL' if same else 'DIFFER'} {name}")
