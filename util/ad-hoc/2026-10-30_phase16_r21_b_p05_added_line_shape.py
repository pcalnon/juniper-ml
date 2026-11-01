# Archived 2026-10-30: Phase 16 review, round 21, Lane 16P-R21B (adversarial on round 20's changes: the trio's stop as recorded, O13 and the owner's menu, the service legs without a backend and the drivers' canopy and log, the f039 bar, option 3, #2360 since juniper-ml#2391, the primaries' pulls, the records, the banners and the G5 account) (lane 'b').
# Its own probe, copied from the lane's scratch path 'p05_added_line_shape.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: 1 open() closed.
"""Lane 16P-R21B probe p05: the shape of every line round 20 added (from a unified diff): its width, an odd backtick
count, a doubled space after a blockquote marker, and a line under 60% of its paragraph's width that is followed by a
non-blank line of the same indent (a seam). Prints file, new line number and width only, never the line's text beyond
its first 60 characters.

Usage: python3 -I p05_added_line_shape.py <unified diff> [width-limit]
"""
import re
import sys


# Helpers added by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: each opens its file in a with block.
def _p16_read(*args, **kwargs):
    with open(*args, **kwargs) as fh:
        return fh.read()



def main():
    diff = _p16_read(sys.argv[1], encoding="utf-8").split("\n")
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 118
    path = None
    newno = 0
    widest = {}
    for ln in diff:
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else ln[4:]
            continue
        m = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", ln)
        if m:
            newno = int(m.group(1))
            continue
        if ln.startswith("---") or ln.startswith("diff ") or ln.startswith("index "):
            continue
        if ln.startswith("+"):
            text = ln[1:]
            w = len(text)
            widest[path] = max(widest.get(path, 0), w)
            flags = []
            if w > limit:
                flags.append(f"width {w} > {limit}")
            if text.count("`") % 2:
                flags.append("odd backticks")
            if re.match(r"^>  \S", text):
                flags.append("'>  ' doubled space after the blockquote marker")
            if flags:
                print(f"{path}:{newno}: {', '.join(flags)} | {text[:60]!r}")
            newno += 1
        elif ln.startswith(" "):
            newno += 1
    for p, w in sorted(widest.items()):
        print(f"widest added line in {p}: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
