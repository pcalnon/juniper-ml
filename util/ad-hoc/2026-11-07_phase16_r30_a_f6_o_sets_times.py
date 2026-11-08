# Archived 2026-11-07: Phase 16 review, round 30, Lane 16P-R30A (replay and re-derivation of round 29's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script and one-off, and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f6/o_sets_times.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Compare round 29's o/*.py with the 42 archived lane-o files by name; list every *.py / *.bash under
tmp/phase16-round29/o/ and orch/ (and the round's top level) with its mtime (UTC), marking which are archived; and print
the o/ scripts modified after lane o's archive run (09:48:01Z).

Usage (from the juniper-ml worktree root): python3 -I tmp/phase16-round30/lane16PR30A/f6/o_sets_times.py
"""

import datetime as dt
from pathlib import Path

R29 = Path("tmp/phase16-round29")
ARCH = Path("tmp/phase16-round30/lane16PR30A/f6/arch/util/ad-hoc")
ARCHIVE_RUN = dt.datetime(2026, 11, 7, 9, 48, 1, 639950, tzinfo=dt.timezone.utc)


def utc(p):
    return dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc)


def main():
    o_py = sorted(p.name for p in (R29 / "o").glob("*.py"))
    arch_o = sorted(p.name.split("_r29_o_", 1)[1] for p in ARCH.glob("2026-11-07_phase16_r29_o_*.py"))
    print("o/*.py:", len(o_py), "archived lane-o .py:", len(arch_o), "same set:", o_py == arch_o)
    print("in o/ not archived:", sorted(set(o_py) - set(arch_o)), "archived not in o/:", sorted(set(arch_o) - set(o_py)))
    print("\nscripts under round 29's tree outside the lanes' directories (*.py, *.bash), mtime UTC:")
    for p in sorted(R29.rglob("*")):
        if p.suffix not in (".py", ".bash") or not p.is_file():
            continue
        rel = p.relative_to(R29)
        if rel.parts[0] in ("lane16PR29A", "lane16PR29B") or "__pycache__" in rel.parts or rel.parts[0] == "pyc":
            continue
        if rel.parts[0] == "orch" and rel.parts[1] in ("pre_codeql", "pre_codeql_o", "tree_c5e1", "listings", "lanes_as_r14"):
            continue
        if rel.parts[0] == "replay":
            continue
        t = utc(p)
        mark = "archived" if (rel.parts[0] == "o" and p.suffix == ".py" and p.name in arch_o) or p.name == "r29_rebuild_and_gate.bash" else "NOT ARCHIVED"
        late = "  AFTER lane o's archive run" if rel.parts[0] == "o" and t > ARCHIVE_RUN else ""
        print(f"  {t.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]}Z {rel}  [{mark}]{late}")
    print("\npre_codeql/ and pre_codeql_o/ counts:", len(list((R29 / "orch/pre_codeql").glob("*.py"))), len(list((R29 / "orch/pre_codeql_o").glob("*.py"))))
    for d in ("orch/pre_codeql", "orch/pre_codeql_o"):
        ts = sorted(utc(p) for p in (R29 / d).glob("*.py"))
        print(f"  {d}: mtimes {ts[0].strftime('%H:%M:%S.%f')[:-3]}Z .. {ts[-1].strftime('%H:%M:%S.%f')[:-3]}Z")


if __name__ == "__main__":
    main()
