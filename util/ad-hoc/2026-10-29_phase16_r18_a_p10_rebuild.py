# Archived 2026-10-29: Phase 16 review, round 18, Lane 16P-R18A (replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p10_rebuild.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild each of round 17's 33 archived files from its source under the archiver's header and compare: exact, or
carrying the CodeQL fixer's header line (to be replayed), or the G5 hand-edit marker. Writes the pre-fix texts of the
28 lane files into <out>/ for a fixer replay. Prints names, booleans and line numbers only.

Usage: python3 p10_rebuild.py <archived util/ad-hoc dir> <round-17 scratch dir> <out dir>
"""

import sys
from pathlib import Path

arch, scratch, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
LANES = {"a": scratch / "lane16PR17A", "b": scratch / "lane16PR17B", "o": scratch / "o"}
ARCHIVER = "2026-10-24_archive_phase16_lane_probes.py"


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/{ARCHIVER}.\n"
    )


counts = {}
labels = {}
for f in sorted(arch.glob("2026-10-29_phase16_r17_*.py")):
    lane = f.name.split("_")[3]
    rel = f.name[len(f"2026-10-29_phase16_r17_{lane}_"):]
    src = LANES[lane] / rel
    a_text = f.read_text(encoding="utf-8")
    first = a_text.split("\n", 1)[0] if not a_text.startswith("#!") else a_text.split("\n")[1]
    pre, _, rest = first.partition("Phase 16 review, round 17, ")
    label = rest.rsplit(f" (lane '{lane}').", 1)[0]
    labels.setdefault(lane, set()).add(label)
    body = src.read_bytes().decode("utf-8", errors="replace")
    shebang = ""
    if body.startswith("#!"):
        first_line, _, body = body.partition("\n")
        shebang = first_line + "\n"
    expected = shebang + header("2026-10-29", 17, lane, label, rel) + body
    if a_text == expected:
        kind = "EXACT"
    else:
        lines = a_text.split("\n")
        k = 4 if shebang else 3
        nxt = lines[k] if len(lines) > k else ""
        if nxt.startswith("# CodeQL fixes by"):
            kind = "FIXER: " + nxt[len("# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py: "):]
        elif nxt.startswith("# Edited ") and "G5" in nxt:
            kind = "G5 HAND EDIT"
        else:
            kind = "DIFFERS (unexplained)"
    counts[(lane, kind.split(":")[0])] = counts.get((lane, kind.split(":")[0]), 0) + 1
    print(f"{lane} {rel}: {kind}; source has shebang: {bool(shebang)}")
    if lane in ("a", "b"):
        (out / f.name).write_text(expected, encoding="utf-8")
print(counts)
for lane, ls in labels.items():
    print(f"labels for lane {lane}: {len(ls)}; begins 'Lane': {all(x.startswith('Lane') for x in ls)}")
    for x in ls:
        print("   ", x[:160])
