#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_scripts/fs_lstree_table.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 0 open() closed; renamed: typ -> _typ.
"""Lane 16P-R34B, fork f_scripts: tabulate the lstree_<commit>.txt files of this directory.

Prints one row per commit, in the order given below (the order the juniper-ml primary's
HEAD stood on them), with the short blob id of each of five paths, or '-' when absent.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = [
    "f694a450", "a03680c8", "b47b07d1", "068c2859", "9cfa9ab0", "68f9ebcd", "cd112c04",
    "0b256139", "684c9751", "658d1aa1", "688b1e68", "348777f4", "187e3258", "7df08611",
    "15b5d9bb", "a15be81b", "1fd192b5", "85ed0bad", "d29eeeb9", "3d823aca", "9238be21",
    "origin_main", "96c54b9f", "60f59c29", "1e5ac104",
]
PATHS = [
    ("stack", "util/isolated_stack.bash"),
    ("reaper", "util/reap_pytest_orphans.bash"),
    ("leg", "util/ad-hoc/2026-09-04_canopy_verify_instance.bash"),
    ("preflight", "util/recurrence_env_preflight.bash"),
    ("repo_tmp", "util/juniper_repo_tmp.bash"),
]


def main() -> int:
    print("commit       " + " ".join(f"{k:>10s}" for k, _ in PATHS))
    for c in ORDER:
        fn = os.path.join(HERE, f"lstree_{c}.txt")
        got = {}
        with open(fn, encoding="utf-8") as fh:
            for line in fh:
                meta, _, path = line.rstrip("\n").partition("\t")
                mode, _typ, sha = meta.split()
                got[path] = (mode, sha)
        row = []
        for _, p in PATHS:
            if p in got:
                mode, sha = got[p]
                row.append(f"{sha[:8]}{'x' if mode == '100755' else ' '}")
            else:
                row.append("-        ")
        print(f"{c:12s} " + " ".join(f"{r:>10s}" for r in row))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
