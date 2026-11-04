# Archived 2026-11-04: Phase 16 review, round 26, Lane 16P-R26A (replay and re-derivation of round 25's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rebuild_archive.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R26A: rebuild each of round 25's archived files from its lane's source under the archiver's header, and
compare. A file the G5 tool rewrote is compared after the tool's ``--reverse``; the file the CodeQL fixer edited is
compared with its pre-fix copy, and the fixer's edit is printed as a unified diff.

Usage: python3 rebuild_archive.py <extracted util/ad-hoc> <round-25 scratch> <g5 tool copy>
"""

import difflib
import importlib.util
import re
import sys
from pathlib import Path

adhoc, scratch, g5path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = importlib.util.spec_from_file_location("g5", g5path)
g5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g5)
G5_HEAD = "# Rewritten 2026-10-24 for gate G5"
LANES = {"a": scratch / "lane16PR25A", "b": scratch / "lane16PR25B", "o": scratch / "o"}
H1 = re.compile(r"^# Archived 2026-11-04: Phase 16 review, round 25, (?P<label>.*) \(lane '(?P<lane>[abo])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '(?P<rel>[^']+)'; content unchanged below this header\.$")


def header(label, lane, rel):
    return (
        f"# Archived 2026-11-04: Phase 16 review, round 25, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )


counts = {"equal": 0, "g5": 0, "codeql": 0, "differ": 0}
for f in sorted(adhoc.glob("2026-11-04_phase16_r25_[abo]_*.py")):
    text = f.read_text(encoding="utf-8")
    kind = "plain"
    if G5_HEAD in text.split("\n", 2)[0] + text.split("\n", 2)[1]:
        text = g5.reverse(text)
        kind = "g5"
    lines = text.split("\n")
    k = 1 if lines[0].startswith("#!") else 0
    m1, m2 = H1.match(lines[k]), H2.match(lines[k + 1])
    if not (m1 and m2):
        print(f"{f.name}: header not recognised")
        counts["differ"] += 1
        continue
    src = LANES[m1["lane"]] / m2["rel"]
    body = src.read_text(encoding="utf-8")
    shebang = ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        shebang = first + "\n"
    rebuilt = shebang + header(m1["label"], m1["lane"], m2["rel"]) + body
    if rebuilt == text:
        counts["g5" if kind == "g5" else "equal"] += 1
        if kind == "g5":
            print(f"{f.name}: equal to its rebuild after the G5 tool's --reverse")
        continue
    # The CodeQL fixer's file: compare the pre-fix copy, then show the fixer's edits.
    pre = scratch / "orch" / "pre_codeql" / f.name
    if pre.exists() and rebuilt == pre.read_text(encoding="utf-8"):
        counts["codeql"] += 1
        print(f"{f.name}: equal to its rebuild before the CodeQL fix; the fixer's edits:")
        for d in difflib.unified_diff(pre.read_text(encoding="utf-8").split("\n"), text.split("\n"), lineterm="", n=0):
            print(f"    {d[:150]}")
        continue
    counts["differ"] += 1
    print(f"{f.name}: DIFFERS from its rebuild ({src})")
    for d in list(difflib.unified_diff(rebuilt.split("\n"), text.split("\n"), lineterm="", n=0))[:12]:
        print(f"    {d[:150]}")
print(counts)
