# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p20_baseline_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Split #2360's G-TMP baseline's `files` map: all keys and lines, keys under util/ad-hoc/, keys whose path begins
util/ad-hoc/YYYY-MM-DD_ (dated subdirectories included), and those that are files directly in util/ad-hoc/.

Usage: python3 p20_baseline_split.py <baseline.json>
"""

import json
import re
import sys
from pathlib import Path

data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
files = data["files"] if "files" in data else data
adhoc = {k: v for k, v in files.items() if k.startswith("util/ad-hoc/")}
dated = {k: v for k, v in adhoc.items() if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)}
flat = {k: v for k, v in dated.items() if "/" not in k[len("util/ad-hoc/"):]}
print(f"keys {len(files)}, lines {sum(files.values())}")
print(f"util/ad-hoc/ keys {len(adhoc)}, lines {sum(adhoc.values())}")
print(f"dated (prefix) keys {len(dated)}, lines {sum(dated.values())}; directly in util/ad-hoc/ {len(flat)}")
