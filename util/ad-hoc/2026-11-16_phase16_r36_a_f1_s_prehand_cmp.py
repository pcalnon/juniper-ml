# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/prehand_cmp.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: compare each orch/pre_hand/<name>.copied.txt of a round with o/<name>, and print mtimes (UTC).

Usage: python3 -B prehand_cmp.py <round dir> [<move dir name> ...]
For each copied form: whether o/<name> equals it, the unified diff's +/- line counts, and both files' mtimes.
Also, for each extra directory named (e.g. orch/pre_move), the same against o/. Writes nothing.
"""

import datetime
import difflib
import sys
from pathlib import Path


def ts(p):
    return datetime.datetime.fromtimestamp(p.stat().st_mtime, datetime.timezone.utc).strftime("%H:%M:%SZ")


def report(src, dst):
    a = src.read_text(encoding="utf-8").splitlines()
    b = dst.read_text(encoding="utf-8").splitlines() if dst.exists() else None
    if b is None:
        print(f"  {src.name}: o/ copy MISSING")
        return
    plus = minus = 0
    for ln in difflib.unified_diff(a, b, lineterm="", n=0):
        if ln.startswith("+") and not ln.startswith("+++"):
            plus += 1
        elif ln.startswith("-") and not ln.startswith("---"):
            minus += 1
    state = "EQUAL" if a == b else f"+{plus} -{minus}"
    print(f"  {dst.name:42s} {state:12s} copied {ts(src)}  o/ {ts(dst)}")


def main():
    rd = Path(sys.argv[1])
    print("pre_hand:")
    for p in sorted((rd / "orch" / "pre_hand").glob("*.copied.txt")):
        report(p, rd / "o" / p.name.removesuffix(".copied.txt"))
    for extra in sys.argv[2:]:
        print(f"{extra}:")
        for p in sorted((rd / extra).iterdir()):
            if p.is_file():
                report(p, rd / "o" / p.name)


if __name__ == "__main__":
    main()
