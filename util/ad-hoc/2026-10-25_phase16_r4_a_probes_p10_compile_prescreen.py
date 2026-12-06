# Archived 2026-10-25: Phase 16 review, round 4, Lane 16P-R4A (replay and re-derivation of round 3's pass and tools) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p10_compile_prescreen.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R4A probe p10: compile every Phase 16 round probe at 45f3281f (round 1's 55, round 2's 51, round 3's 40)
and run the freeze's CodeQL prescreen over all of them in one invocation; it must report nothing.
Non-vacuity: the same prescreen run over a canary (one round-3 fixed probe with its fix undone) must report alerts.
Compiles in memory (compile()), so no .pyc is written."""
import re
import subprocess
import sys
from pathlib import Path

LANE = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/lane16PR4A")
T = LANE / "trees" / "t_45f3281f" / "util" / "ad-hoc"
PRE = T / "2026-10-05_codeql_python_prescreen.py"
groups = {
    "r1": sorted(T.glob("2026-10-2[0-9]_phase16_r1_*.py")),
    "r2": sorted(T.glob("2026-10-2[0-9]_phase16_r2_*.py")),
    "r3": sorted(T.glob("2026-10-2[0-9]_phase16_r3_*.py")),
}
for k, v in groups.items():
    by_lane = {}
    for p in v:
        lane = re.match(r"2026-10-2\d_phase16_r\d_([a-z])_", p.name).group(1)
        by_lane[lane] = by_lane.get(lane, 0) + 1
    print(k, len(v), by_lane, "prefixes:", sorted({p.name[:10] for p in v}))
allf = [p for v in groups.values() for p in v]
bad = []
for p in allf:
    try:
        compile(p.read_text(encoding="utf-8"), str(p), "exec")
    except SyntaxError as e:
        bad.append((p.name, e))
print("compile failures:", len(bad), bad[:3])
r = subprocess.run([sys.executable, "-I", "-B", str(PRE), *map(str, allf)], capture_output=True, text=True)
print("prescreen exit:", r.returncode, "| last line:", r.stdout.strip().splitlines()[-1])
alerts = [ln for ln in r.stdout.splitlines() if re.match(r".+:\d+: [a-z-]+: ", ln)]
print("alert lines:", len(alerts))
for a in alerts[:10]:
    print("   ", a)

# canary: undo the helper on one fixed round-3 probe (replace _p16_read(X) by open(X).read() textually)
fixed = [p for p in groups["r3"] if "# CodeQL fixes by" in p.read_text(encoding="utf-8")]
print("round-3 files carrying a CodeQL-fix header line:", [p.name for p in fixed])
can_dir = LANE / "work" / "prescreen_canary"
can_dir.mkdir(parents=True, exist_ok=True)
can = can_dir / "canary_r3.py"
can.write_text("import os\nimport json\nx = open('a').read()\nprint(x)\n", encoding="utf-8")
rc = subprocess.run([sys.executable, "-I", "-B", str(PRE), str(can)], capture_output=True, text=True)
print("canary prescreen exit:", rc.returncode, "|", rc.stdout.strip().replace("\n", " | ")[:300])
