#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkG/g_other_round_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R34A, fork G: the scratch tools of OTHER rounds that round 33's lane-o scripts and gate script name by a
tmp/phase16-roundNN/ path (or build with an R<NN> / "o/rNN_x.py" join), and whether a reader of the freeze has each:
its archive name in util/ad-hoc/ at 4963cb52, and whether the archived text below its header lines equals the scratch
file byte for byte (or carries a "# CodeQL fixes" / "# Rewritten" header line).

usage: g_other_round_tools.py <ref_4963 root> <worktree tmp dir>
"""
import re
import sys
from pathlib import Path

REF, TMP = Path(sys.argv[1]), Path(sys.argv[2])
ADHOC = REF / "util" / "ad-hoc"
PFX = "2026-11-09_phase16_r33_o_"
found = {}
for p in sorted(ADHOC.glob(PFX + "*")):
    text = p.read_text(encoding="utf-8")
    for m in re.finditer(r"(?:tmp/)?phase16-round(\d+)/o/(r\d+_[A-Za-z0-9_]+\.(?:py|bash))", text):
        if m.group(1) != "33":
            found.setdefault((int(m.group(1)), m.group(2)), set()).add(p.name[len(PFX):])
    for m in re.finditer(r"""R(\d\d)\s*/\s*["']o/(r\d+_[A-Za-z0-9_]+\.(?:py|bash))["']""", text):
        if m.group(1) != "33":
            found.setdefault((int(m.group(1)), m.group(2)), set()).add(p.name[len(PFX):])
print(f"{len(found)} scratch tools of other rounds named by round 33's lane-o files")
for (rnd, name), users in sorted(found.items()):
    scratch = TMP / f"phase16-round{rnd}" / "o" / name
    cands = sorted(ADHOC.glob(f"*_phase16_r{rnd}_o_{name}"))
    if not cands:
        print(f"  round {rnd} {name}: NO archive copy in the freeze; scratch exists {scratch.is_file()}; named by {sorted(users)}")
        continue
    a = cands[0].read_text(encoding="utf-8").split("\n")
    s = scratch.read_text(encoding="utf-8") if scratch.is_file() else None
    k = 1 if a[0].startswith("#!") else 0
    head = [ln for ln in a[k:k + 6] if ln.startswith(("# Archived", "# Its own probe", "# Paths and ports", "# CodeQL fixes", "# Rewritten", "# shellcheck disable", "# Edited"))]
    body = "\n".join(([a[0]] if k else []) + a[k + len(head):])
    extra = [h.split(":")[0][:40] for h in head[3:]]
    state = "scratch missing" if s is None else ("body == scratch" if body == s else "body != scratch")
    print(f"  round {rnd} {name}: {cands[0].name}: {state}; header lines {len(head)} {extra}; named by {sorted(users)}")
