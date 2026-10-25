#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4B (adversarial on round 3's changes, the provenance refs and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p08_reports_md_long.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4B probe 08: lines over 512 characters in reports/**/*.md, at main's base and on the branch.

Reads the two tars (git archive of reports/ at f694a450 and at 45f3281f) in memory, extracts nothing to disk.
For the base: how many .md files have a line over 512 and are NOT markdownlint-disabled (main runs pre-commit
--all-files on push, so any such file would already be red there if MD013 applied).
For the branch: each changed .md (from branch_names.txt) with a line over 512, and whether it disables markdownlint.
"""
import sys
import tarfile
from pathlib import Path

D = Path(sys.argv[1])
branch = set((D / "branch_names.txt").read_text(encoding="utf-8").split())


def scan(tar_path, only=None):
    out = []
    with tarfile.open(tar_path) as t:
        for m in t.getmembers():
            if not m.isfile() or not m.name.endswith(".md"):
                continue
            if only is not None and m.name not in only:
                continue
            txt = t.extractfile(m).read().decode("utf-8", errors="replace")
            lines = txt.splitlines()
            disabled = any("markdownlint-disable" in ln and "-line" not in ln and "-next-line" not in ln for ln in lines[:3])
            disabled_md013 = "MD013" in txt and "markdownlint-disable" in txt
            longs = [(i, len(ln)) for i, ln in enumerate(lines, 1) if len(ln) > 512]
            out.append((m.name, len(lines), disabled, disabled_md013, longs))
    return out


base = scan(D / "freeze/reports_f694.tar")
bad_base = [r for r in base if r[4] and not r[2] and not r[3]]
print(f"BASE f694a450: {len(base)} reports .md files; {len(bad_base)} have a line > 512 and no markdownlint-disable")
for r in bad_base[:12]:
    print("   ", r[0], "longest:", max(n for _i, n in r[4]), "count:", len(r[4]))
new = scan(D / "freeze/reports_45f3.tar", only=branch)
print(f"BRANCH 45f3281f: {len(new)} changed reports .md files")
for r in new:
    if r[4]:
        print(f"   {'DISABLED ' if (r[2] or r[3]) else 'LINTED   '} {r[0]}  over-512 lines: {r[4][:8]}")
