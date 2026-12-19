#!/usr/bin/env python3
# Archived 2026-10-28: Phase 16 review, round 13, Lane 16P-R13B (adversarial on round 12's changes: the trio's stop or restart with its own guard directory, C1 and A9's copy step, the G-TMP step now that #2360 is DIRTY, the leg restart's log copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p07_leg_env_two_vars.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R13B probe p07: the four 2026-10-10 legs' two permitted environment variables, as booleans.

Reads /proc/<pid>/environ for the four leg pids named on the command line, and reports only whether
JUNIPER_CANOPY_DEMO_MODE == "1" and whether JUNIPER_CANOPY_JUNIPER_DATA_URL ends in ":9" or ":8101". Prints no
other variable and no value.
"""
import sys

for arg in sys.argv[1:]:
    port, pid = arg.split("=")
    env = {}
    with open(f"/proc/{pid}/environ", "rb") as fh:
        for item in fh.read().split(b"\0"):
            k, _, v = item.partition(b"=")
            if k in (b"JUNIPER_CANOPY_DEMO_MODE", b"JUNIPER_CANOPY_JUNIPER_DATA_URL"):
                env[k.decode()] = v.decode()
    demo = env.get("JUNIPER_CANOPY_DEMO_MODE") == "1"
    url = env.get("JUNIPER_CANOPY_JUNIPER_DATA_URL", "")
    print(f":{port} pid {pid}: demo_mode_1={demo} data_url_port9={url.endswith(':9')} data_url_port8101={url.endswith(':8101')}")
