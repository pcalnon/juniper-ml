#!/usr/bin/env python
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'reloc/hand_reading.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R2A (reloc fork): an explicit, row-by-row hand reading of the 148 relocation rows.

Each row is assigned by hand (the sets below, from reading every row's context against the port source and the
source at the named revision) to: MERGE (a line of 25c5c887, with its true file), ELSEWHERE (read at another
commit or tag), RENDERER (dash_renderer.dev.js) or PORT. For MERGE rows the true file's range is mapped through
the archived zero-context diff with the relocator's own map_range, to get moved/unchanged/touched.
"""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("reloc486", D / "relocator_486.py")
mod = importlib.util.module_from_spec(spec)
sys.modules["reloc486"] = mod
spec.loader.exec_module(mod)

hunks = mod.parse_diff((D / "port" / "canopy_diff_U0_25c5c887_afed03f0.txt").read_text(encoding="utf-8"))
rows = [json.loads(x) for x in (D / "port" / "relocation_25c5c887_to_afed03f0.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]

DM = "src/frontend/dashboard_manager.py"
MAN = "docs/USER_MANUAL.md"
# Rows whose TRUE file differs from the attributed one but which are lines of the merge.
TRUE_FILE_OVERRIDE = {55: MAN, 67: MAN}
# NOFILE rows that are lines of the merge, with their true file.
NOFILE_MERGE = {37: DM, 38: DM, 61: MAN, 62: MAN, 63: MAN, 70: MAN, 71: MAN}
# Rows read at another commit or tag (by context and by content at that revision).
ELSEWHERE = {
    34: "dm@4f69524b", 35: "dm@4f69524b", 36: "dm@4f69524b", 59: "manual@v0.8.1", 60: "manual@v0.8.1",
    85: "dm@4f69524b", 88: "dm@4f69524b", 106: "dm@4f69524b", 107: "dm@4f69524b", 108: "dm@4f69524b",
    109: "dm@4f69524b", 114: "dm@v0.8.1", 115: "dm@v0.7.0", 116: "dm@v0.8.0", 117: "dm@4f69524b",
    143: "dm@4f69524b", 144: "dm@4f69524b", 145: "dm@4f69524b", 146: "dm@4f69524b",
}
# The contested row: canopy_constants.py:476-491, F-CANOPY-067's Phase 10 citation (canopy 1b2dd438 == parent's file).
CONTESTED = {147: "canopy_constants.py@1b2dd438 (pre-#731)"}

FILEMAP = {
    "dashboard_manager.py": DM, "src/frontend/dashboard_manager.py": DM, "docs/USER_MANUAL.md": MAN,
    "CHANGELOG.md": "CHANGELOG.md", "canopy_constants.py": "src/canopy_constants.py", "settings.py": "src/settings.py",
    "test_poll_gating.py": "src/tests/unit/frontend/test_poll_gating.py",
}


def classify(i, r):
    if r["status"] == "PORT":
        return "PORT", None
    if r.get("file") and r["file"].endswith(".js"):
        return "RENDERER", None
    if i in ELSEWHERE:
        return "ELSEWHERE", ELSEWHERE[i]
    if i in CONTESTED:
        return "CONTESTED", CONTESTED[i]
    if i in NOFILE_MERGE:
        f = NOFILE_MERGE[i]
    elif i in TRUE_FILE_OVERRIDE:
        f = TRUE_FILE_OVERRIDE[i]
    else:
        f = FILEMAP.get(r["file"], r["file"])
    a, b = r["old"]
    if f in hunks:
        new, touched = mod.map_range(hunks[f], a, b)
    else:
        new, touched = (a, b), False
    if touched:
        return "MERGE-TOUCHED", f
    return ("MERGE-UNCHANGED" if list(new) == [a, b] else "MERGE-MOVED"), f"{f} -> {list(new)}"


out = Counter()
disagree = []
for i, r in enumerate(rows):
    c, why = classify(i, r)
    out[c] += 1
    tool = r["status"]
    if c.startswith("MERGE") and tool in ("MOVED", "UNCHANGED") and c.split("-")[1] != tool:
        disagree.append((i, tool, c, why))
    print(f"[{i:3d}] tool={tool:9s} hand={c:16s} {why or ''}")
print("HAND TALLY:", dict(sorted(out.items())))
merge = out["MERGE-MOVED"] + out["MERGE-UNCHANGED"] + out["MERGE-TOUCHED"]
print(f"if the contested row is ELSEWHERE: merge {merge} (moved {out['MERGE-MOVED']}, unchanged {out['MERGE-UNCHANGED']}), "
      f"elsewhere {out['ELSEWHERE'] + out['CONTESTED']}, renderer {out['RENDERER']}, port {out['PORT']}")
print(f"if the contested row is at the MERGE (unchanged): merge {merge + out['CONTESTED']} (moved {out['MERGE-MOVED']}, "
      f"unchanged {out['MERGE-UNCHANGED'] + out['CONTESTED']}), elsewhere {out['ELSEWHERE']}, renderer {out['RENDERER']}")
print("tool vs hand moved/unchanged disagreements among MERGE rows:", disagree)
