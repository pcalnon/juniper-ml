# Archived 2026-10-29: Phase 16 review, round 16, Lane 16P-R16B (adversarial on round 15's changes: the drivers' defaults at the next relaunch, the re-arm with an explicit body, the figures from the regeneration, the trio's log copy, a restarted leg's copy) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_log_holders.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Which readable processes hold a trio or leg log open (readlink of /proc/*/fd only), and how many fd dirs are unreadable."""
import os

TARGETS = ("/tmp/juniper-e2e/",)
me = os.getuid()
holders = {}
unread_own = unread_other = 0
for pid in os.listdir("/proc"):
    if not pid.isdigit():
        continue
    fdd = f"/proc/{pid}/fd"
    try:
        fds = os.listdir(fdd)
    except OSError:
        try:
            uid = os.stat(f"/proc/{pid}").st_uid
        except OSError:
            continue
        if uid == me:
            unread_own += 1
        else:
            unread_other += 1
        continue
    for fd in fds:
        try:
            t = os.readlink(f"{fdd}/{fd}")
        except OSError:
            continue
        if t.startswith(TARGETS) and ".log" in t:
            holders.setdefault(t, []).append(f"{pid}:{fd}")
for t in sorted(holders):
    print(t, sorted(holders[t]))
print("unreadable fd dirs: own", unread_own, "other users", unread_other)
