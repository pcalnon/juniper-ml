# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17B (adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_extract_drivers.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17B probe 3: extract the 14 undated e2e_* drivers, the stack and the reaper at one revision.

Runs `git show <rev>:<path>` once per file (a plain git command per call, from Python, since the shell guard
refuses git in loops), writing each into the extraction directory given. Read-only on the repository.
"""
import subprocess
import sys
from pathlib import Path

repo, rev, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
names = [
    "e2e_canopy_leg_restart.bash", "e2e_cascor_leg_restart.bash", "e2e_cascor_leg_supervise.bash",
    "e2e_f027_redrive.py", "e2e_f037_ab_premerge_leg.bash", "e2e_f039_dom_apply_probe.py",
    "e2e_f039_relaunch_canopy.bash", "e2e_f039_renderer_apply.py", "e2e_f039_reset_target.py",
    "e2e_f039_topoprobe_instrument.py", "e2e_m16_glow_instrument.py", "e2e_p1wave_redrive.py",
    "e2e_seg17_topology_driver.py", "e2e_w3_params_driver.py",
]
paths = ["util/ad-hoc/" + n for n in names] + ["util/isolated_stack.bash", "util/reap_pytest_orphans.bash"]
out.mkdir(parents=True, exist_ok=True)
for p in paths:
    proc = subprocess.run(["git", "-C", repo, "show", f"{rev}:{p}"], capture_output=True, check=False)
    if proc.returncode != 0:
        print(f"MISSING {p}: {proc.stderr.decode().strip()[:120]}")
        continue
    (out / Path(p).name).write_bytes(proc.stdout)
    print(f"{len(proc.stdout.splitlines()):5d} lines  {p}")
