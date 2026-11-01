# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p06_gtmp_count_2391.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R21B probe p06: G-TMP literal lines in juniper-ml#2391's in-scope files, before (4a513dcf) and after
(2e2a65cc), by #2360's checker's own PATTERN and PRAGMA at 96c54b9f (copied here, not imported). Prints counts only.

Usage: python3 -I p06_gtmp_count_2391.py <dir with old/ and new/ extractions>
"""
import re
import sys
from pathlib import Path

PATTERN = re.compile(r"(?<![\w.~$})\]/])/(?:var/|private/)?tmp(?![\w-])")  # util/tmp_path_literal_check.py:98 at 96c54b9f
PRAGMA = "tmp-path-literal: allow"  # its :99

NAMES = {
    "t_rekey.py.txt": "tests/test_backup_rekey_real_path.py",
    "t_wrapper.py.txt": "tests/test_duplicati_wrapper_contract.py",
    "t_wmsk.py.txt": "tests/test_write_matched_settings_key.py",
    "a_hand.bash.txt": "util/ad-hoc/2026-10-03_password_init_hand_start.bash",
    "a_rekey.bash.txt": "util/ad-hoc/2026-10-03_rekey_settings_key.bash",
    "a_pimc.py.txt": "util/ad-hoc/2026-10-29_password_init_env_mutation_check.py",
    "a_wmsk.py.txt": "util/ad-hoc/2026-10-29_write_matched_settings_key.py",
    "a_wmskmc.py.txt": "util/ad-hoc/2026-10-29_write_matched_settings_key_mutation_check.py",
}


def count(p):
    if not p.exists():
        return None
    n = 0
    for raw in p.read_bytes().split(b"\n"):
        if b"tmp" not in raw:
            continue
        t = raw.decode("utf-8", "replace")
        if PATTERN.search(t) and PRAGMA not in t:
            n += 1
    return n


def main():
    base = Path(sys.argv[1])
    tot_old = tot_new = 0
    for short, path in NAMES.items():
        o, n = count(base / "old" / short), count(base / "new" / short)
        tot_old += o or 0
        tot_new += n or 0
        print(f"{path}: before {o if o is not None else 'absent'}, after {n}")
    print(f"total literal lines: before {tot_old}, after {tot_new}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
