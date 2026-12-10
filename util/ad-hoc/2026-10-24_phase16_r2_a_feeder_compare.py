#!/usr/bin/env python3
# Archived 2026-10-25 (under round 1's date prefix): Phase 16 review, round 2, Lane 16P-R2A (replay and re-derivation of round 1's pass) (lane 'a').
# Its own probe, copied from the lane's tmpfs scratch path 'feeder_compare.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R2A: extract the status-bar feeder's registration (the decorator block above
`def update_unified_status_bar`) and its handler (`_update_unified_status_bar_handler` or similar) from several
dashboard_manager.py copies, and report whether each equals the reference copy's (whitespace-normalised).

Usage: feeder_compare.py REF OTHER [OTHER ...]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def block(lines, start_pat, stop_pat=r"^\s{0,8}def |^\s{0,4}@|^\s{8}@self\.app\.callback"):
    """Return the lines from the decorator above `start_pat` through the next sibling def."""
    for i, ln in enumerate(lines):
        if re.search(start_pat, ln):
            # walk back to the decorator
            j = i
            while j > 0 and "@self.app.callback" not in lines[j]:
                j -= 1
            if i - j > 40:
                j = i
            k = i + 1
            indent = len(ln) - len(ln.lstrip())
            while k < len(lines):
                s = lines[k]
                if s.strip() and (len(s) - len(s.lstrip())) <= indent and not s.lstrip().startswith(")"):
                    break
                k += 1
            return j, k, lines[j:k]
    return None, None, []


def handler(lines, name):
    for i, ln in enumerate(lines):
        if re.match(rf"^\s+def {name}\(", ln):
            indent = len(ln) - len(ln.lstrip())
            k = i + 1
            while k < len(lines):
                s = lines[k]
                if s.strip() and (len(s) - len(s.lstrip())) <= indent:
                    break
                k += 1
            return i, k, lines[i:k]
    return None, None, []


def norm(ls):
    return [" ".join(x.split()) for x in ls if x.strip()]


ref = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
rj, rk, rreg = block(ref, r"def update_unified_status_bar\(")
hname = None
for ln in rreg:
    m = re.search(r"self\.(_\w*status_bar\w*handler)\(", ln)
    if m:
        hname = m.group(1)
print("ref", sys.argv[1].split("/")[-1], "registration lines", rj + 1, "-", rk, "handler", hname)
rh = handler(ref, hname) if hname else (None, None, [])
print("   handler lines", (rh[0] or -1) + 1, "-", rh[1])
for path in sys.argv[2:]:
    other = _p16_read(path, encoding="utf-8").split("\n")
    oj, ok_, oreg = block(other, r"def update_unified_status_bar\(")
    oh = handler(other, hname) if hname else (None, None, [])
    print(path.split("/")[-1], "registration", "SAME" if norm(oreg) == norm(rreg) else "DIFFERS", f"({oj + 1 if oj is not None else None}-{ok_})",
          "handler", "SAME" if norm(oh[2]) == norm(rh[2]) else "DIFFERS", f"({(oh[0] or -1) + 1}-{oh[1]}, {len(norm(oh[2]))} vs {len(norm(rh[2]))} lines)")
    if norm(oreg) != norm(rreg):
        import difflib
        for d in difflib.unified_diff(norm(rreg), norm(oreg), lineterm="", n=0):
            print("     REG", d[:200])
    if norm(oh[2]) != norm(rh[2]):
        import difflib
        n = 0
        for d in difflib.unified_diff(norm(rh[2]), norm(oh[2]), lineterm="", n=0):
            print("     H", d[:200])
            n += 1
            if n > 40:
                print("     H ...")
                break
