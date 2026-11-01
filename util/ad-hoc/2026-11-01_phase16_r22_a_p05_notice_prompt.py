# Archived 2026-11-01: Phase 16 review, round 22, Lane 16P-R22A (replay and re-derivation of round 21's generated pass, its fixed spec builder and template, its wrapped texts, records, probes, hand edit and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p05_notice_prompt.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# Edited 2026-11-01 by hand for CodeQL (an unused import): line 15 as archived, "from pathlib import Path", is removed (the CodeQL fixer refuses a from-import); lines from 16 on keep their numbers.
"""Lane 16P-R22A probe 05: print ONLY the prompt text of line 77 of the round-20 session's transcript (the
queued_command record holding the stopping session's notice), as the common brief allows, and nothing else.

The prompt is found as the value of any key named ``prompt`` in that one record. If there is none, only the record's
key paths (names, no values) are printed so the script can be corrected.

Usage: python3 p05_notice_prompt.py <transcript.jsonl>
"""

import json
import sys


def prompts(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "prompt" and isinstance(v, str):
                yield path + "/" + k, v
            else:
                yield from prompts(v, path + "/" + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from prompts(v, f"{path}[{i}]")


def keypaths(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield path + "/" + k
            yield from keypaths(v, path + "/" + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from keypaths(v, f"{path}[{i}]")


def main():
    with open(sys.argv[1], encoding="utf-8") as fh:
        for n, raw in enumerate(fh, 1):
            if n == 77:
                rec = json.loads(raw)
                break
        else:
            raise SystemExit("no line 77")
    found = list(prompts(rec))
    if not found:
        print("no prompt key; key paths:", sorted(set(keypaths(rec))))
        return
    for _p, text in found:
        print(text)


if __name__ == "__main__":
    main()
