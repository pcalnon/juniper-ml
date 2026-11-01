#!/usr/bin/env python3
# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22B (adversarial on round 21's changes: the trio-stop copies' retention, the bar on the drivers' defaults and the menu, the reply and the stop, diff -q -Z, items 25 and 28 and the legs' backends, the texts once written for a live trio, O13 and its pulls' sweeps, the demo legs' copy, the records, the banners and the landing) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_notice_line77.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R22B p05: print ONLY the prompt text of line 77 of the round-20 session's transcript (the
`queued_command` record holding the stopping session's notice), as the common brief allows. Nothing else is
printed: no other line is parsed, and no other key of the record is shown. Any address-like string is redacted.
Exits 2, printing nothing of the record, if line 77 is not a queued_command record.
"""
import json
import os
import re
import sys

PATH = os.path.expanduser(
    "~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/"
    "eec35eb6-c787-41e9-8d9d-aaa9d6d0d351.jsonl"
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def find_prompts(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "prompt" and isinstance(v, str):
                out.append(v)
            else:
                find_prompts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            find_prompts(v, out)


def main():
    with open(PATH, encoding="utf-8") as fh:
        for i, line in enumerate(fh, 1):
            if i == 77:
                rec = json.loads(line)
                break
        else:
            sys.exit("no line 77")
    text = json.dumps(rec)
    if "queued_command" not in text:
        sys.exit(2)
    prompts = []
    find_prompts(rec, prompts)
    for p in prompts:
        print(EMAIL.sub("<an email address>", p))


if __name__ == "__main__":
    main()
