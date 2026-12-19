# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/rebuild_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Rebuild every archived round-30 probe from its lane's source under the archiver's header and compare it with the
archived copy (36f40700's, extracted) and with the CodeQL fixer's pre-fix copy.

Usage: python3 -B rebuild_check.py <extracted util/ad-hoc dir> <tmp/phase16-round30 dir>
"""
import difflib
import re
import sys
from pathlib import Path

arch = Path(sys.argv[1])
r30 = Path(sys.argv[2])
SRC = {"a": r30 / "lane16PR30A", "b": r30 / "lane16PR30B", "o": r30 / "o"}
PRE = {"a": r30 / "orch" / "pre_codeql", "b": r30 / "orch" / "pre_codeql", "o": r30 / "orch" / "pre_codeql_o"}
H1 = re.compile(r"^# Archived (\d{4}-\d{2}-\d{2}): Phase 16 review, round (\d+), (.*) \(lane '([a-z])'\)\.$")
H2 = re.compile(r"^# Its own probe, copied from the lane's scratch path '([^']+)'; content unchanged below this header\.$")
H3 = "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."


def header(date, round_no, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {round_no}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's {'tmpfs ' if int(str(round_no).lstrip('r')) <= 7 else ''}scratch path '{rel}'; content unchanged below this header.\n"
        f"# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.\n"
    )


labels = {}
ok = same_pre = 0
problems = []
fixed = []
for f in sorted(arch.glob("*_phase16_r30_*.py")):
    text = f.read_text(encoding="utf-8")
    lines = text.split("\n")
    i = 1 if lines[0].startswith("#!") else 0
    m1, m2 = H1.match(lines[i]), H2.match(lines[i + 1])
    if not (m1 and m2 and lines[i + 2] == H3):
        problems.append((f.name, "header shape"))
        continue
    date, rnd, label, lane = m1.groups()
    rel = m2.group(1)
    labels.setdefault(lane, set()).add(label)
    want_name = f"{date}_phase16_r{rnd}_{lane}_{rel.replace('/', '_')}"
    if want_name != f.name:
        problems.append((f.name, f"name rule gives {want_name}"))
    src = SRC[lane] / rel
    if not src.is_file():
        problems.append((f.name, f"source missing: {src}"))
        continue
    body = src.read_bytes().decode("utf-8", errors="replace")
    sheb = ""
    if body.startswith("#!"):
        first, _, body = body.partition("\n")
        sheb = first + "\n"
    rebuilt = sheb + header(date, rnd, lane, label, rel) + body
    pre = PRE[lane] / f.name
    pre_text = pre.read_text(encoding="utf-8") if pre.is_file() else None
    if pre_text is not None and pre_text == rebuilt:
        same_pre += 1
    elif pre_text is not None:
        problems.append((f.name, "pre-fix copy differs from the rebuild"))
    if rebuilt == text:
        ok += 1
    else:
        d = list(difflib.unified_diff(rebuilt.splitlines(), text.splitlines(), "rebuilt(pre-fix)", "archived", lineterm="", n=0))
        fixed.append((f.name, d))
print(f"files: {ok + len(fixed)} checked by rebuild; equal to the rebuild: {ok}; differing: {len(fixed)}; pre-fix copy equal to the rebuild: {same_pre}")
for lane, ls in sorted(labels.items()):
    for lb in ls:
        print(f"lane {lane} label ({len(lb)} chars): {lb[:160]}{'...' if len(lb) > 160 else ''}")
for name, why in problems:
    print("PROBLEM", name, why)
for name, d in fixed:
    print("DIFF", name)
    for ln in d:
        print("   ", ln[:220])
