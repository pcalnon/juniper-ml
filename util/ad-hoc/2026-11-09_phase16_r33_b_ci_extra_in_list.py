#!/usr/bin/env python3
# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33B (adversarial on round 32's changes: the settled run classes, O13 without the 14:25Z pull, step 2's check, the landing, the G-TMP wording, the questions as calls, the bound, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'ci_extra_in_list.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R33B probe: are the suites ci.yml's two extra `python3 -m unittest` lines run (the gitleaks RealEngine run
and the macOS host-tooling loop) among its single-suite lines, and among AGENTS.md's / REFERENCE.md's list?

Usage: python3 ci_extra_in_list.py <ci.yml> <REFERENCE.md>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


ci = _p16_read(sys.argv[1], encoding="utf-8")
ref = _p16_read(sys.argv[2], encoding="utf-8")
single = set(re.findall(r"^\s*(?:- )?(?:run: )?python3 -m unittest (?:-v )?(tests/test_\w+\.py)\s*$", ci, re.M))
print("single-suite lines' suites", len(single))
m = re.search(r"HOST_TOOLING_SUITES: >-\n((?:\s{8}.*\n)+?)\s{6}HOST_TOOLING_PATHS", ci)
loop = m.group(1).split()
print("loop suites", len(loop))
for s in loop:
    p = f"tests/test_{s}.py"
    print(" ", p, "in single:", p in single)
g = "tests/test_gitleaks_secret_assignment_rule.py"
print(g, "in single:", g in single)
ref_list = set(re.findall(r"python3 -m unittest (?:-v )?(tests/test_\w+\.py)", ref))
print("REFERENCE.md suites named", len(ref_list))
print("single minus reference", sorted(single - ref_list))
print("reference minus single", sorted(ref_list - single))
