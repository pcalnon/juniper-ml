#!/usr/bin/env python3
# Archived 2026-10-25: Phase 16 review, round 3, Lane 16P-R3B (adversarial on round 2's changes, the handoff chain and the landing) (lane 'b').
# Its own probe, copied from the lane's tmpfs scratch path 'p06_codeql_probes.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R3B: Phase 16's archived round probes and the CodeQL fixer's header lines.

- tally each round's 'CodeQL fixes by' header lines (open() closed, dropped imports, renamed names);
- find any _p16_lines(...) whose result is then used as a file object (a method call on it);
- for round 1's probes, compare 486e05ba with 5b6fdb57 line by line: what did re-archiving and re-fixing change?
"""
import difflib
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
T5 = BASE / "tree_5b6f" / "util" / "ad-hoc"
T4 = BASE / "tree_486e" / "util" / "ad-hoc"
HDR = re.compile(r"^# CodeQL fixes by util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes\.py: (.*)$", re.M)
OLDHDR = re.compile(r"(\d+) open\(\) closed, (\d+) unused import\(s\), (\d+) unread global\(s\) renamed")


def tally(names, tree):
    tot_open = tot_imp = tot_ren = 0
    files_fixed = 0
    ren_names = []
    for n in names:
        t = (tree / n).read_text(encoding="utf-8")
        m = HDR.search(t)
        if not m:
            continue
        files_fixed += 1
        body = m.group(1)
        mo = OLDHDR.search(body)
        if mo:
            tot_open += int(mo.group(1))
            tot_imp += int(mo.group(2))
            tot_ren += int(mo.group(3))
            continue
        o = re.match(r"(\d+) open\(\) closed", body)
        tot_open += int(o.group(1))
        di = re.search(r"dropped import\(s\): ([^;.]+)", body)
        if di:
            tot_imp += len([x for x in di.group(1).split(",") if x.strip()])
        rn = re.search(r"renamed: ([^;]+?)\.$", body)
        if rn:
            items = [x.strip() for x in rn.group(1).split(",") if x.strip()]
            tot_ren += len(items)
            ren_names += [(n, x) for x in items]
    return files_fixed, tot_open, tot_imp, tot_ren, ren_names


for rnd in ("r1", "r2"):
    names = sorted(p.name for p in T5.iterdir() if p.name.startswith(f"2026-10-24_phase16_{rnd}_") and p.suffix == ".py")
    ff, o, i, r, rn = tally(names, T5)
    print(f"{rnd} at 5b6f: {len(names)} probes, {ff} carry a fix header: {o} open() closed, {i} dropped imports, {r} renamed -> total {o + i + r}")
    if rnd == "r2":
        for x in rn:
            print("   renamed", x)
    if rnd == "r1":
        names4 = sorted(p.name for p in T4.iterdir() if p.name.startswith("2026-10-24_phase16_r1_") and p.suffix == ".py")
        ff4, o4, i4, r4, _ = tally(names4, T4)
        print(f"r1 at 486e: {len(names4)} probes, {ff4} carry a fix header: {o4} open, {i4} imports, {r4} renamed -> total {o4 + i4 + r4}")
        changed = [n for n in names if (T4 / n).exists() and (T4 / n).read_bytes() != (T5 / n).read_bytes()]
        only5 = [n for n in names if not (T4 / n).exists()]
        only4 = [n for n in names4 if not (T5 / n).exists()]
        print("   changed between 486e and 5b6f:", len(changed), "new at 5b6f:", only5, "gone at 5b6f:", only4)
        kinds = {}
        for n in changed:
            a = (T4 / n).read_text(encoding="utf-8").splitlines()
            b = (T5 / n).read_text(encoding="utf-8").splitlines()
            d = [ln for ln in difflib.unified_diff(a, b, lineterm="", n=0) if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
            non_hdr = [ln for ln in d if "CodeQL fixes by" not in ln]
            key = "header only" if not non_hdr else "other lines"
            kinds.setdefault(key, []).append((n, non_hdr[:6]))
        for k, v in kinds.items():
            print("  ", k, len(v))
            if k != "header only":
                for n, ex in v:
                    print("     ", n)
                    for ln in ex:
                        print("        ", ln[:150])
# any _p16_lines(...) result used as a file object
for p in sorted(T5.iterdir()):
    if not p.name.startswith("2026-10-24_phase16_r") or p.suffix != ".py":
        continue
    for k, ln in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        for m in re.finditer(r"_p16_lines\(", ln):
            depth, j = 0, m.end() - 1
            while j < len(ln):
                if ln[j] == "(":
                    depth += 1
                elif ln[j] == ")":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            if ln[j + 1:j + 2] == ".":
                print("METHOD ON _p16_lines:", p.name, k, ln.strip()[:120])
