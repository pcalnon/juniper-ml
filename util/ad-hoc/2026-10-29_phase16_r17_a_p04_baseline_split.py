# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04_baseline_split.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R17A probe 04: #2360's G-TMP baseline split, as h1025's G-TMP step (a2c5572e) says to read it.

h1025 says the `util/ad-hoc/` and dated counts "are the keys of the written conf/tmp_path_literal_baseline.json's
files map under util/ad-hoc/, and those of them named util/ad-hoc/YYYY-MM-DD_*". This counts, for a baseline file:
its keys (files), the sum of its values (lines), its keys under util/ad-hoc/, and those named util/ad-hoc/YYYY-MM-DD_*
(also with a looser "starts with a digit" reading, to show whether the wording's pattern is the one that gives 260).

Usage: python3 p04_baseline_split.py <baseline.json>
"""

import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


doc = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))
files = doc["files"]
print("top-level keys:", sorted(doc))
print("files (keys):", len(files))
print("lines (sum of values):", sum(files.values()))
adhoc = [k for k in files if k.startswith("util/ad-hoc/")]
print("keys under util/ad-hoc/:", len(adhoc))
dated = [k for k in adhoc if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)]
print("of them named util/ad-hoc/YYYY-MM-DD_*:", len(dated))
digit = [k for k in adhoc if re.match(r"util/ad-hoc/\d", k)]
print("of them starting with a digit:", len(digit))
nested = [k for k in adhoc if "/" in k[len("util/ad-hoc/"):]]
print("of them in a subdirectory of util/ad-hoc/:", len(nested), nested[:5])
print("lines under util/ad-hoc/:", sum(files[k] for k in adhoc), "dated lines:", sum(files[k] for k in dated))
