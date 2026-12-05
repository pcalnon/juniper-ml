#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 7, Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p04_turing_record_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R7B probe p04: check the turing record's two archived messages against the session transcript.

Reads the transcript line by line and looks ONLY for the two messages the record archives (located by their
first words). For each, prints: the entry timestamp, the entry's type/role, whether the record's verbatim block
equals the message text exactly, and booleans for the recipient/sender address the record names. It prints the
two messages themselves only when they differ from the record (to show the difference). It prints nothing else
from the transcript."""
import json
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()


record_path, transcript_path = sys.argv[1], sys.argv[2]
rec = _p16_read(record_path, encoding="utf-8")
blocks = re.findall(r"```text\n(.*?)\n```", rec, flags=re.S)
assert len(blocks) == 2, len(blocks)
sent_rec, reply_rec = blocks
ADDR = "bridge:session_011j1znxy4Jepp12tWeSU5VT"
SENT_KEY = sent_rec[:60]
REPLY_KEY = reply_rec[:40]


def strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from strings(v, f"{path}[{i}]")


found = {"sent": [], "reply": []}
with open(transcript_path, encoding="utf-8") as fh:
    for lineno, line in enumerate(fh, 1):
        if SENT_KEY not in line and REPLY_KEY not in line:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        ts = e.get("timestamp")
        etype = e.get("type")
        for path, s in strings(e):
            if SENT_KEY in s:
                found["sent"].append((lineno, ts, etype, path, s, e))
            if REPLY_KEY in s:
                found["reply"].append((lineno, ts, etype, path, s, e))

for which, rec_text in (("sent", sent_rec), ("reply", reply_rec)):
    hits = found[which]
    print(f"== {which}: {len(hits)} string hits")
    for lineno, ts, etype, path, s, e in hits:
        exact = s == rec_text
        stripped_exact = s.strip() == rec_text.strip()
        contains = rec_text in s
        # the path tells whether it is a tool_use input, a tool_result, or user text; no content is printed
        print(f"  line {lineno} ts={ts} type={etype} path={path} exact={exact} strip_exact={stripped_exact} record_is_substring={contains} len_s={len(s)} len_rec={len(rec_text)}")
        # recipient / sender address booleans
        blob = json.dumps(e)
        print(f"     entry_mentions_record_address={ADDR in blob}")
        if which == "sent":
            # the SendMessage tool_use input: report its 'to'-like key names and whether they equal ADDR
            for p2, v in strings(e):
                if p2.endswith(".to") or p2.endswith(".recipient") or p2.endswith(".target"):
                    print(f"     {p2} == record address: {v == ADDR}")
        if not contains:
            # show only the differing region, aligned at the message's own first words, so nothing outside the
            # message is printed
            start = s.find(rec_text[:40])
            seg = s[start:start + len(rec_text)]
            i = next((k for k in range(min(len(seg), len(rec_text))) if seg[k] != rec_text[k]), min(len(seg), len(rec_text)))
            print(f"     first difference at char {i} of the message")
            print("     record    :", repr(rec_text[max(0, i - 40):i + 80]))
            print("     transcript:", repr(seg[max(0, i - 40):i + 80]))
        else:
            off = s.find(rec_text)
            print(f"     record text found at offset {off}; chars before it: {off}; chars after it: {len(s) - off - len(rec_text)}")
