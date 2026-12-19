#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 11, Lane 16P-R11B (adversarial on round 10's changes: the removals under the retention ruling, the TMPDIR bound, the leg restart's command, the reaper check, O13 and the G-TMP step) (lane 'b').
# Its own probe, copied from the lane's scratch path 'probes/p06_line_pin_map.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R11B probe p06: map the artifact's cited lines of three juniper-ml files from f694a450 to juniper-ml#2360.

Old copies: f/new/{reaper,stack,launcher}.bash (git show 6a098df8:<path>, unchanged from f694a450 on this branch).
New copies: dl2360/*.bash.txt (gh api raw at #2360's head 8563b535). Each cited line or range is mapped through
difflib's opcodes: "equal" lines map to their new number, anything else is reported as REWRITTEN (changed) or
DELETED. Also checks whether the ledger's pin "(:557-576 -> :573-592, :599-602 -> :615-618, :608 -> :624)" holds.
"""
import difflib
from pathlib import Path

SCR = Path(__file__).resolve().parent.parent
PAIRS = {
    "reaper": (SCR / "f" / "new" / "reaper.bash", SCR / "dl2360" / "reap_pytest_orphans.bash.txt",
               ["88", "89", "103", "113-117", "161"]),
    "stack": (SCR / "f" / "new" / "stack.bash", SCR / "dl2360" / "isolated_stack.bash.txt",
              ["86-88", "115", "116", "355-360", "361-363", "361-380", "365", "368", "378", "379", "380", "412", "521", "522",
               "556-560", "557-576", "567-570", "572-576", "599-602", "604-607", "608"]),
    "launcher": (SCR / "f" / "new" / "launcher.bash", SCR / "dl2360" / "canopy_verify_instance.bash.txt",
                 ["53", "57-62", "58", "64", "65", "67-70", "77-78", "92-96", "97", "108-109", "109", "113", "114", "122-127", "136-154", "140-150", "154"]),
}


def mapping(old, new):
    m = {}
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                m[i1 + k + 1] = j1 + k + 1
        else:
            for k in range(i1, i2):
                m[k + 1] = None
    return m


for name, (o, n, cites) in PAIRS.items():
    old = o.read_text().split("\n")
    new = n.read_text().split("\n")
    mp = mapping(old, new)
    print(f"== {name}: {len(old)} -> {len(new)} lines")
    for c in cites:
        a, _, b = c.partition("-")
        lo, hi = int(a), int(b or a)
        got = [mp.get(i) for i in range(lo, hi + 1)]
        if all(g is not None for g in got):
            shifts = {g - i for g, i in zip(got, range(lo, hi + 1))}
            contiguous = all(got[k + 1] == got[k] + 1 for k in range(len(got) - 1))
            tgt = f"{got[0]}" if lo == hi else f"{got[0]}-{got[-1]}"
            print(f"   :{c} -> :{tgt}  (shift {sorted(shifts)}{'' if contiguous else ', SPLIT'})")
        else:
            bad = [lo + k for k, g in enumerate(got) if g is None]
            ok = [g for g in got if g is not None]
            print(f"   :{c} -> REWRITTEN/DELETED at {bad}; surviving lines map to {ok[:3]}{'...' if len(ok) > 3 else ''}")
