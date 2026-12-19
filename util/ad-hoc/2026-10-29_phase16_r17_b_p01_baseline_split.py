# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17B (adversarial on round 16's changes: #2360's figures from the baseline it writes, the re-arm's commands, the f008 prohibition, the owner's menu with O13, the kill rule's pid stops, and the primaries pulled under the trio) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p01_baseline_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R17B probe 1: #2360's baseline at 96c54b9f, split as h1025's G-TMP step words it.

Reads the baseline JSON extracted with `git show 96c54b9f:conf/tmp_path_literal_baseline.json` and prints:
the files and lines in it; the keys under util/ad-hoc/ (files) and their line sum; the keys named
util/ad-hoc/YYYY-MM-DD_* (files) and their line sum; and other date-shaped names it might count as dated.
It also prints the REFERENCE.md G-TMP line's figures (the two lines given), so the four figures can be
compared with h1025's definitions. Prints no environment value.
"""
import json
import re
import sys
from pathlib import Path

base = Path(sys.argv[1])
ref = Path(sys.argv[2]) if len(sys.argv) > 2 else None
doc = json.loads(base.read_text(encoding="utf-8"))
files = doc["files"]
print(f"baseline: {len(files)} files, {sum(files.values())} lines")
adhoc = {k: v for k, v in files.items() if k.startswith("util/ad-hoc/")}
print(f"util/ad-hoc/ keys: {len(adhoc)} files, {sum(adhoc.values())} lines")
dated_us = {k: v for k, v in adhoc.items() if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)}
print(f"util/ad-hoc/YYYY-MM-DD_* keys: {len(dated_us)} files, {sum(dated_us.values())} lines")
dated_any = {k: v for k, v in adhoc.items() if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}", k)}
print(f"util/ad-hoc/YYYY-MM-DD* (any separator) keys: {len(dated_any)} files, {sum(dated_any.values())} lines")
nested = [k for k in adhoc if k.count("/") > 2]
print(f"nested under util/ad-hoc/ (subdirectories): {len(nested)}")
odd = sorted(set(dated_any) - set(dated_us))
print(f"date-prefixed but not YYYY-MM-DD_: {odd[:10]}")
undated = sorted(set(adhoc) - set(dated_any))
print(f"undated util/ad-hoc/ keys: {len(undated)}; e2e_* among them: {sum(1 for k in undated if k.startswith('util/ad-hoc/e2e_'))}")
if ref is not None:
    lines = ref.read_text(encoding="utf-8").splitlines()
    for n in (3905,):
        text = lines[n - 1]
        idx = text.find("When it landed")
        print(f"REFERENCE.md:{n} figures: {text[idx: idx + 220] if idx >= 0 else re.findall(r'[0-9]{3} [a-z ]+', text)}")
