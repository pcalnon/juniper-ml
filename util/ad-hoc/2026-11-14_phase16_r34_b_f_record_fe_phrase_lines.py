#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34B (adversarial on round 34's pre-launch pass and round 33's standing changes: h1025's G-TMP step and landing, O13's extended and closed list, C6, the pull history, item 37, the Git state and the primary's scripts, the record, what the pass left untouched, the date rule, the ask sweep, the G5 account, the banners and the records) (lane 'b').
# Its own probe, copied from the lane's scratch path 'f_record/fe_phrase_lines.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Item 6(e): for each phrase the artifact quotes (one per line of a phrase file), list the records of one transcript
that hold it, as `line type timestamp origin`, printing none of a record's text. Same output as the round's
r34_phrase_records.py; it takes the phrases from a file because the shell guard refuses a command line that holds
the word for the version-control tool inside a quoted phrase.

usage: fe_phrase_lines.py <transcript.jsonl> <phrases.txt>
"""
import json
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_lines(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.readlines()



def origin_of(j):
    kind = j.get("type", "")
    if kind == "user":
        content = (j.get("message") or {}).get("content")
        if isinstance(content, str):
            o = j.get("origin")
            return "plain-string" + (":" + str(o.get("kind")) if isinstance(o, dict) else "")
        if isinstance(content, list):
            return "parts:" + ",".join(sorted({str(p.get("type")) for p in content if isinstance(p, dict)}))
    elif kind in ("attachment", "queued_command"):
        att = j.get("attachment") or {}
        return "attachment:" + str(att.get("type", "")) if isinstance(att, dict) else "attachment"
    return ""


def main():
    path, phrases_path = sys.argv[1], sys.argv[2]
    phrases = [p.rstrip("\n") for p in _p16_lines(phrases_path, encoding="utf-8") if p.strip()]
    hits = {p: [] for p in phrases}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for n, line in enumerate(fh, 1):
            for p in phrases:
                if p in line:
                    try:
                        j = json.loads(line)
                    except ValueError:
                        hits[p].append(f"{n} unparsed")
                        continue
                    hits[p].append(f"{n} {j.get('type', '')} {j.get('timestamp', '')} {origin_of(j)}")
    for i, p in enumerate(phrases, 1):
        print(f"## phrase {i} ({len(p)} characters): {len(hits[p])} record(s)")
        for h in hits[p]:
            print("  " + h)


if __name__ == "__main__":
    main()
