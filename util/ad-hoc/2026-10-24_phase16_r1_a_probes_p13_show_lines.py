# Archived 2026-10-24: Phase 16 review, round 1, Lane 16P-A (replay and re-derivation) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'probes/p13_show_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-A probe 13: print cited line ranges from extracted canopy files, side by side where a pair is given.

Usage: p13_show_lines.py <cn dir> <spec> [<spec> ...]
  spec = FILEKEY:a-b              print lines a..b of that file
  spec = FILEKEY:a-b=FILEKEY2:c-d print both ranges and say whether their text is identical
"""
import sys
from pathlib import Path

CN = Path(sys.argv[1])
FILES = {
    "dm25": "dm_25c.py", "dmaf": "dm_afe.py", "dm4f": "dm_4f6.py", "dm081": "dm_v081.py", "dm080": "dm_v080.py", "dm070": "dm_v070.py",
    "mp25": "mp_25c.py", "main25": "main_25c.py", "cc25": "cc_25c.py", "ccaf": "cc_afe.py", "um25": "um_25c.md", "umaf": "um_afe.md",
    "cl25": "cl_25c.md", "claf": "cl_afe.md", "dqaf": "dq_afe.md", "bc25": "bc_25c.py", "demo25": "demo_25c.py", "binit25": "binit_25c.py",
    "set25": "settings_25c.py",
}
cache = {}


def lines(key):
    if key not in cache:
        cache[key] = (CN / FILES[key]).read_text(encoding="utf-8").splitlines()
    return cache[key]


def rng(spec):
    key, r = spec.split(":")
    a, _, b = r.partition("-")
    a = int(a)
    b = int(b) if b else a
    return key, a, b


def show(key, a, b, mark=""):
    L = lines(key)
    for i in range(a, b + 1):
        print(f"{mark}{key}:{i}: {L[i-1][:170] if i-1 < len(L) else '<EOF>'}")


for spec in sys.argv[2:]:
    if "=" in spec:
        s1, s2 = spec.split("=")
        k1, a1, b1 = rng(s1)
        k2, a2, b2 = rng(s2)
        t1 = lines(k1)[a1 - 1:b1]
        t2 = lines(k2)[a2 - 1:b2]
        print(f"=== {s1} vs {s2}: identical={t1 == t2}")
        show(k1, a1, b1, "  A ")
        if t1 != t2:
            show(k2, a2, b2, "  B ")
    else:
        k, a, b = rng(spec)
        print(f"=== {spec}")
        show(k, a, b, "  ")
