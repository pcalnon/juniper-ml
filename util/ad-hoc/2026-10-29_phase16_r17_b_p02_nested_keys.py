# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17B (adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_nested_keys.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17B probe 2: which util/ad-hoc/ baseline keys at 96c54b9f sit in subdirectories.

h1025 defines the dated count as the keys "named util/ad-hoc/YYYY-MM-DD_*". Read as a prefix test that is
260; read as a shell glob (where * stops at a slash) it would leave out any nested file. This prints the
nested keys' top-level directories, how many of them are dated, and the count each reading gives.
"""
import collections
import fnmatch
import json
import re
import sys
from pathlib import Path

files = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["files"]
adhoc = [k for k in files if k.startswith("util/ad-hoc/")]
nested = [k for k in adhoc if k.count("/") > 2]
tops = collections.Counter(k.split("/")[2] for k in nested)
print(f"nested keys: {len(nested)} under {len(tops)} directories")
for top, n in tops.most_common():
    print(f"  {n:4d}  util/ad-hoc/{top}/")
prefix = [k for k in adhoc if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)]
# fnmatch's * crosses '/', so emulate a shell glob: the part after util/ad-hoc/ must hold no slash.
glob_flat = [k for k in adhoc if "/" not in k[len("util/ad-hoc/"):] and re.match(r"\d{4}-\d{2}-\d{2}_", k[len("util/ad-hoc/"):])]
print(f"dated by prefix test: {len(prefix)}; dated by a shell glob util/ad-hoc/YYYY-MM-DD_* (no slash): {len(glob_flat)}")
print(f"under util/ad-hoc/ by prefix: {len(adhoc)}; directly in util/ad-hoc/ (no subdirectory): {sum(1 for k in adhoc if k.count('/') == 2)}")
print(f"fnmatch check: {len(fnmatch.filter(adhoc, 'util/ad-hoc/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*'))}")
