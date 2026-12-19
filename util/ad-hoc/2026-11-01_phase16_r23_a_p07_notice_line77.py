# Archived 2026-11-01: Phase 16 review, round 23, Lane 16P-R23A (replay and re-derivation of round 22's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edits and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p07_notice_line77.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R23A probe 7: print ONLY the prompt text of line 77 (a queued_command record) of the round-20 session's
transcript, the stopping session's notice; nothing else from the file. Masks any email address.

    python3 p07_notice_line77.py
"""

import json
import re
from pathlib import Path

P = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/eec35eb6-c787-41e9-8d9d-aaa9d6d0d351.jsonl"
with P.open(encoding="utf-8") as fh:
    for n, line in enumerate(fh, 1):
        if n == 77:
            rec = json.loads(line)
            break


def find_prompt(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "prompt" and isinstance(v, str):
                return v
            got = find_prompt(v)
            if got:
                return got
    elif isinstance(obj, list):
        for v in obj:
            got = find_prompt(v)
            if got:
                return got
    return None


text = find_prompt(rec) or "(no prompt key)"
print(re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "<an email address>", text))
