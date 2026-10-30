# Archived 2026-10-29: Phase 16 review, round 17, Lane 16P-R17A (replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p04b_glob_reading.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R17A probe 04b: the two readings of `util/ad-hoc/YYYY-MM-DD_*` on #2360's baseline keys.

A prefix reading counts every key whose path starts util/ad-hoc/YYYY-MM-DD_ (subdirectories included); a shell-glob
reading (fnmatch with '*' not crossing '/', i.e. pathlib's PurePath.match / glob semantics) counts only files directly
in util/ad-hoc/. Also the same two readings of "under util/ad-hoc/".

Usage: python3 p04b_glob_reading.py <baseline.json>
"""

import fnmatch
import json
import re
import sys
from pathlib import PurePosixPath


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


files = json.loads(_p16_read(sys.argv[1], encoding="utf-8"))["files"]
prefix_dated = [k for k in files if re.match(r"util/ad-hoc/\d{4}-\d{2}-\d{2}_", k)]
glob_dated = [k for k in files if PurePosixPath(k).parent == PurePosixPath("util/ad-hoc") and re.match(r"\d{4}-\d{2}-\d{2}_", PurePosixPath(k).name)]
fn_dated = [k for k in files if fnmatch.fnmatch(k, "util/ad-hoc/[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*")]
print("prefix reading (subdirectories included):", len(prefix_dated))
print("glob reading (directly in util/ad-hoc/ only):", len(glob_dated))
print("fnmatch reading ('*' crosses '/'):", len(fn_dated))
direct = [k for k in files if PurePosixPath(k).parent == PurePosixPath("util/ad-hoc")]
print("directly in util/ad-hoc/:", len(direct), "| anywhere under util/ad-hoc/:", len([k for k in files if k.startswith("util/ad-hoc/")]))
