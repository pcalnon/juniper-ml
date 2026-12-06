#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 14, Lane 16P-R14A (replay and re-derivation of round 13's pass, records, probes, the G5 tool's three new refusals and the archive of round 12's rebuild check) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_stale_defaults.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R14A p10: util/ad-hoc/ files that default to /tmp/juniper-e2e at c77b7be5 (ext/c77b) and at #2360's head
96c54b9f (ext/96c5), against the orchestrator's list (tmp/phase16-round13/orch/stale_default_files.txt), and each
one's G-TMP literal lines at the head against #2360's baseline there (ext/96c5/conf/tmp_path_literal_baseline.json),
counted with #2360's own checker (ext/96c5/util/tmp_path_literal_check.py, imported). Also prints
e2e_seg17_topology_driver.py:122 at c77b7be5."""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE.parents[2]
C77 = HERE / "ext" / "c77b"
H96 = HERE / "ext" / "96c5"
ORCH_LIST = WT / "tmp" / "phase16-round13" / "orch" / "stale_default_files.txt"

spec = importlib.util.spec_from_file_location("gtmp", H96 / "util" / "tmp_path_literal_check.py")
gtmp = importlib.util.module_from_spec(spec)
sys.modules["gtmp"] = gtmp
spec.loader.exec_module(gtmp)


def hits(root):
    out = {}
    for p in sorted((root / "util" / "ad-hoc").iterdir()):
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        lines = [i for i, ln in enumerate(t.splitlines(), 1) if "juniper-e2e" in ln and ("/tmp" in ln or "gettempdir" in ln or "TMPDIR" in ln)]
        if lines:
            out[p.relative_to(root).as_posix()] = lines
    return out


def main():
    base = json.loads((H96 / "conf" / "tmp_path_literal_baseline.json").read_text(encoding="utf-8"))["files"]
    c77, h96 = hits(C77), hits(H96)
    orch = [ln.strip() for ln in ORCH_LIST.read_text(encoding="utf-8").splitlines() if ln.strip()]
    print(f"c77b7be5: {len(c77)} util/ad-hoc files name juniper-e2e beside /tmp, gettempdir or TMPDIR")
    for rel, lines in c77.items():
        changed = (C77 / rel).read_bytes() != (H96 / rel).read_bytes() if (H96 / rel).exists() else "absent at head"
        n_head = len(gtmp.literal_lines((H96 / rel).read_bytes())) if (H96 / rel).exists() else None
        allowed = base.get(rel)
        print(f"  {rel}: lines {lines[:6]}; changed by #2360={changed}; G-TMP lines at head={n_head}; baseline={allowed}; in orch list={rel in orch}")
    print("in the orchestrator's list but not found here:", [r for r in orch if r not in c77])
    print("at #2360's head, still naming it:", len(h96), sorted(h96))
    seg = (C77 / "util/ad-hoc/e2e_seg17_topology_driver.py").read_text(encoding="utf-8").splitlines()
    print("seg17 :122 at c77b7be5:", seg[121].strip()[:160])


if __name__ == "__main__":
    main()
