#!/usr/bin/env python3
# Archived 2026-11-14: Phase 16 review, round 34, Lane 16P-R34A (replay and re-derivation, on 1e5ac104, of round 34's pre-launch pass, its build, builder check, fork drafts and orchestrator edits, fill, windows, record and banner on main, then of round 33's pass, builder, test, template, fills, records, archive section, probes, lane o, gate script and six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'forkB/b_banner_structure.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R34A fork B (item 4): compare the bannered relaunch handoff with its writer's version.

usage: b_banner_structure.py <bannered.md> <writer.md> [<other bannered copy> ...]
Prints each file's git blob sha, where the two differ (a pure insertion or not, its first and last line, the count of
inserted lines, whether exactly one of them is blank and it is the last), each inserted line's length, and whether
every non-blank inserted line starts with "> " followed by a non-space.
"""
import difflib
import hashlib
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


ban_p, wr_p = sys.argv[1], sys.argv[2]
ban_b, wr_b = _p16_read(ban_p, "rb"), _p16_read(wr_p, "rb")
print("bannered blob", blob_sha(ban_b), len(ban_b), "bytes")
print("writer   blob", blob_sha(wr_b), len(wr_b), "bytes")
for other in sys.argv[3:]:
    ob = _p16_read(other, "rb")
    print("other copy   ", blob_sha(ob), len(ob), "bytes", other.split("/")[-1], "== bannered" if ob == ban_b else ("== writer" if ob == wr_b else "DIFFERS FROM BOTH"))
ban = ban_b.decode("utf-8").split("\n")
wr = wr_b.decode("utf-8").split("\n")
sm = difflib.SequenceMatcher(None, wr, ban, autojunk=False)
ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
print("non-equal opcodes:", ops)
for tag, i1, i2, j1, j2 in ops:
    if tag != "insert":
        print("NOT A PURE INSERTION:", tag, i1, i2, j1, j2)
        continue
    ins = ban[j1:j2]
    print(f"inserted {len(ins)} lines at bannered lines {j1 + 1}-{j2} (before writer's line {i1 + 1})")
    blanks = [k for k, s in enumerate(ins) if s == ""]
    print("blank inserted lines (index within insertion):", blanks, "-> one blank, and it is the last:", blanks == [len(ins) - 1])
    bad_prefix = [j1 + 1 + k for k, s in enumerate(ins) if s and not (s.startswith("> ") and len(s) > 2 and s[2] != " ")]
    print("non-blank inserted lines not starting '> ' + non-space:", bad_prefix)
    print("line lengths:", [len(s) for s in ins])
    print("max length:", max(len(s) for s in ins))
    print("first inserted:", ins[0][:100])
    print("last non-blank inserted:", ins[-2][:100] if len(ins) > 1 else "")
print("writer's lines 1-4:")
for k in range(4):
    print(f"  {k + 1}: {wr[k][:110]!r}")
print("bannered lines 1-4:")
for k in range(4):
    print(f"  {k + 1}: {ban[k][:110]!r}")
