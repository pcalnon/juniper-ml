# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p02_parent_word_changes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 2 open() closed.
"""Lane 16P-R21B probe p02: group a porcelain word diff of the parent into changed runs, with the context words
before each run, so each change can be mapped to the parent's section. Prints only short excerpts.

Usage: python3 -I p02_parent_word_changes.py <porcelain word diff file> <new-file text>
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    lines = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
    new_text = _p16_read(sys.argv[2], encoding="utf-8").split("\n")
    # Walk the porcelain diff: '@@ -a,b +c,d @@' then tokens prefixed ' ', '-', '+', and '~' for newline.
    newline = 0
    runs = []
    cur = None
    ctx = []
    for ln in lines:
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
        if m:
            newline = int(m.group(1))
            if cur:
                runs.append(cur)
                cur = None
            ctx = []
            continue
        if ln.startswith(("diff ", "index ", "--- ", "+++ ")):
            continue
        if ln == "~":
            newline += 1
            continue
        if not ln:
            continue
        tag, body = ln[0], ln[1:]
        if tag == " ":
            if cur:
                runs.append(cur)
                cur = None
            ctx = (ctx + body.split())[-6:]
        elif tag in "+-":
            if cur is None:
                cur = {"line": newline, "ctx": " ".join(ctx), "minus": [], "plus": []}
            (cur["minus"] if tag == "-" else cur["plus"]).append(body)
    if cur:
        runs.append(cur)
    # Find the section heading (### or **X**.) above each run's line in the new text.
    heads = []
    for i, t in enumerate(new_text, 1):
        if t.startswith("#") or re.match(r"^\*\*[A-Z][A-Za-z0-9 ]*[\.\*]", t) or re.match(r"^- \*\*[A-Z][0-9]+\*\*", t) or re.match(r"^- \*\*P[0-9]", t):
            heads.append((i, t[:70]))
    for r in runs:
        h = [t for (i, t) in heads if i <= r["line"]]
        mi = " ".join(r["minus"])[:90]
        pl = " ".join(r["plus"])[:90]
        print(f":{r['line']} [{h[-1] if h else '-'}] ctx='{r['ctx'][-50:]}' -'{mi}' +'{pl}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
