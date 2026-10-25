#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/check_rows.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): for every relocation row, show the attributed file's lines at the attributed revision,
and for MOVED/UNCHANGED rows check that the content at the new range (afed03f0) equals the old range (25c5c887)."""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
C = D / "canopy"
BLOBS = {
    ("dashboard_manager.py", "25c5c887"): "dm_25c5c887.py",
    ("dashboard_manager.py", "4f69524b"): "dm_4f69524b.py",
    ("dashboard_manager.py", "v0.8.1"): "dm_v081.py",
    ("metrics_panel.py", "25c5c887"): "mp_25c5c887.py",
    ("metrics_panel.py", "4f69524b"): "mp_4f69524b.py",
    ("main.py", "25c5c887"): "main_25c5c887.py",
    ("base_component.py", "25c5c887"): "bc_25c5c887.py",
    ("demo_mode.py", "25c5c887"): "demo_25c5c887.py",
    ("src/backend/__init__.py", "25c5c887"): "backend_init_25c5c887.py",
    ("settings.py", "25c5c887"): "settings_25c5c887.py",
    ("canopy_constants.py", "25c5c887"): "cc_25c5c887.py",
    ("canopy_constants.py", "4f69524b"): "cc_4f69524b.py",
    ("docs/USER_MANUAL.md", "25c5c887"): "manual_25c5c887.md",
    ("docs/demo/DEMO_MODE_QUICK_START.md", "25c5c887"): "dqs_25c5c887.md",
    ("CHANGELOG.md", "25c5c887"): "cl_25c5c887.md",
    ("test_poll_gating.py", "25c5c887"): "tpg_25c5c887.py",
}
NEW = {
    "dashboard_manager.py": "dm_afed03f0.py",
    "docs/USER_MANUAL.md": "manual_afed03f0.md",
    "CHANGELOG.md": "cl_afed03f0.md",
    "test_poll_gating.py": "tpg_afed03f0.py",
}
cache = {}


def lines_of(name):
    if name not in cache:
        cache[name] = (C / name).read_text(encoding="utf-8").splitlines()
    return cache[name]


def norm(f):
    return "dashboard_manager.py" if f and f.endswith("dashboard_manager.py") else f


rows = [json.loads(x) for x in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
only = set(int(x) for x in sys.argv[2:]) if len(sys.argv) > 2 else None
mism = []
for i, r in enumerate(rows):
    if only is not None and i not in only:
        continue
    f = norm(r.get("file"))
    if f is None or f.endswith(".js"):
        continue
    rev = r.get("rev")
    if rev not in ("25c5c887", "4f69524b", "v0.8.1"):
        rev = "25c5c887"
    key = (f, rev)
    a, b = r["old"]
    print(f"[{i:3d}] {r['status']:9s} {f}:{a}-{b} @ {rev}")
    print(f"      ctx: {r['context'][:220]}")
    if key not in BLOBS:
        print("      (no blob)")
        continue
    L = lines_of(BLOBS[key])
    if b > len(L):
        print(f"      OUT OF RANGE: file has {len(L)} lines")
        mism.append((i, "out of range", f, a, b, len(L)))
        continue
    seg = L[a - 1:b]
    show = seg if len(seg) <= 4 else seg[:2] + ["   ..."] + seg[-2:]
    for k, s in enumerate(show):
        print(f"      | {s.strip()[:150]}")
    if r["status"] in ("MOVED", "UNCHANGED") and r.get("new") and f in NEW:
        na, nb = r["new"]
        NL = lines_of(NEW[f])
        if NL[na - 1:nb] != seg:
            print(f"      !! CONTENT DIFFERS at afed03f0 {na}-{nb}")
            mism.append((i, "content differs", f, a, b, na, nb))
        else:
            print(f"      == same content at afed03f0 {na}-{nb}")
print("MISMATCHES:", mism)
