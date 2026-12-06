# Archived 2026-11-06: Phase 16 review, round 28, Lane 16P-R28A (replay and re-derivation of round 27's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o archived twice, its hand-archived gate script and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'rebuild61.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R28A: rebuild each of round 27's 61 archived .py files from its lane source under the archiver's header and
compare: with the frozen copy, with the pre-CodeQL copy, and (lane o) with the first, set-aside archive run.
Usage: python3 rebuild61.py <arch61 dir> <round-27 tmp dir>
"""

import difflib
import re
import sys
from pathlib import Path

HEAD = re.compile(r"^# Archived (\S+): Phase 16 review, round (\d+), (.*) \(lane '(\w)'\)\.$")
PATH = re.compile(r"^# Its own probe, copied from the lane's scratch path '([^']+)'; content unchanged below this header\.$")
THIRD = "# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py."


def header(date, rnd, lane, label, rel):
    return (
        f"# Archived {date}: Phase 16 review, round {rnd}, {label} (lane '{lane}').\n"
        f"# Its own probe, copied from the lane's scratch path '{rel}'; content unchanged below this header.\n"
        f"{THIRD}\n"
    )


def show_diff(a, b, na, nb, limit=40):
    d = list(difflib.unified_diff(a.splitlines(), b.splitlines(), na, nb, lineterm="", n=0))
    for ln in d[:limit]:
        print("      " + ln)
    if len(d) > limit:
        print(f"      ... {len(d) - limit} more")


def main():
    arch = Path(sys.argv[1]) / "util" / "ad-hoc"
    r27 = Path(sys.argv[2])
    dirs = {"a": r27 / "lane16PR27A", "b": r27 / "lane16PR27B", "o": r27 / "o"}
    labels = {}
    for f in sorted(arch.glob("*.py")):
        if "_r27_" not in f.name:
            continue
        text = f.read_text(encoding="utf-8")
        lines = text.split("\n")
        i = 1 if lines[0].startswith("#!") else 0
        m1, m2 = HEAD.match(lines[i]), PATH.match(lines[i + 1])
        third_ok = lines[i + 2] == THIRD
        if not (m1 and m2):
            print(f"{f.name}: HEADER NOT PARSED")
            continue
        date, rnd, label, lane = m1.groups()
        rel = m2.group(1)
        labels.setdefault(lane, set()).add((label, len(lines[i])))
        src = dirs[lane] / rel
        if not src.exists():
            print(f"{f.name}: SOURCE MISSING {src}")
            continue
        body = src.read_text(encoding="utf-8")
        shebang = ""
        if body.startswith("#!"):
            first, _, body = body.partition("\n")
            shebang = first + "\n"
        rebuilt = shebang + header(date, rnd, lane, label, rel) + body
        same = rebuilt == text
        pre_dir = r27 / "orch" / ("pre_codeql_o" if lane == "o" else "pre_codeql")
        pre = pre_dir / f.name
        pre_txt = pre.read_text(encoding="utf-8") if pre.exists() else None
        pre_same = pre_txt == rebuilt
        out = f"{f.name}: lane {lane} round {rnd} date {date} rel {rel}: rebuilt==frozen {same}; pre-fix copy==rebuilt {pre_same}; third header ok {third_ok}"
        if lane == "o":
            first_arch = r27 / "orch" / "o_archive_first" / "archived" / f.name
            first_pre = r27 / "orch" / "o_archive_first" / "pre_codeql_o" / f.name
            fa = first_arch.read_text(encoding="utf-8") if first_arch.exists() else None
            fp = first_pre.read_text(encoding="utf-8") if first_pre.exists() else None
            out += f"; first-run archived==frozen {fa == text}; first-run pre-fix==pre-fix {fp == pre_txt}"
        print(out)
        if not same:
            show_diff(rebuilt, text, "rebuilt", "frozen")
        if lane == "o" and fa is not None and fa != text:
            print("    first run vs frozen:")
            show_diff(fa, text, "first", "frozen", 12)
    for lane, ls in labels.items():
        for label, n in sorted(ls):
            print(f"lane {lane} label ({len(label)} chars, first header line {n}): {label[:120]}...")


if __name__ == "__main__":
    main()
