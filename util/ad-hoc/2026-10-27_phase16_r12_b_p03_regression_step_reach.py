#!/usr/bin/env python3
# Archived 2026-10-27: Phase 16 review, round 12, Lane 16P-R12B (adversarial on round 11's changes: the kill rule's narrowed exception, copy-first removals, the G-TMP step under a DIRTY #2360, the leg restart) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p03_regression_step_reach.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R12B probe 03: in a downloaded Regression Tests job log, which suites ran before the step aborted?

The step echoes its script (each `python3 -m unittest <suite>` line) inside the "Run" group, then runs the suites in
that order under `set -e`. Count the listed suites, find the failing one's position, and list the suites after it
(never run) that matter to the G-TMP step: #2360's own new tests and the isolated-stack / reaper suites.
"""

import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()
listed = []
for line in text:
    # The step echoes each suite as `python3 -m unittest -v tests/<file>.py` (between ANSI colour codes).
    m = re.search(r"python3 -m unittest -v (tests/[A-Za-z0-9_./]+\.py)", line)
    if m and m.group(1) not in listed:
        listed.append(m.group(1))
ran = [ln for ln in text if re.search(r"\bRan \d+ tests? in ", ln)]
print(f"suites listed in the step: {len(listed)}; 'Ran N tests' lines: {len(ran)}")
fail_at = next((i for i, s in enumerate(listed) if s == "tests/test_duplicati_scheduled_backup.py"), None)
print(f"duplicati suite position (1-based): {None if fail_at is None else fail_at + 1}")
interest = ("tests/test_tmp_path_literal_check.py", "tests/test_juniper_repo_tmp.py", "tests/test_reap_pytest_orphans.py",
            "tests/test_isolated_stack_script.py", "tests/test_claude_agent_guard.py")
for s in interest:
    pos = listed.index(s) + 1 if s in listed else None
    print(f"  {s}: position {pos}; reached={pos is not None and fail_at is not None and pos <= fail_at + 1}")
if fail_at is not None:
    print(f"suites after the duplicati suite, never run: {len(listed) - fail_at - 1}")
