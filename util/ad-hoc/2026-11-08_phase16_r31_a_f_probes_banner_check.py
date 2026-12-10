# Archived 2026-11-08: Phase 16 review, round 31, Lane 16P-R31A (replay and re-derivation of round 30's generated pass, its builder, test and template, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the five banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_probes/banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Check the five round-30 banners (two new, three the pass changed): their shape ("> " then a non-space), whether each
reproduces by the archived builder's wrap() at 117 with "> " prefixes (whole banner, and the lines of the banner the
pass changed), whether the two new handoffs equal their writers' copies with only the banner and one blank line
inserted, and whether a blank line precedes **Written**.

Usage: python3 -B banner_check.py <builder.py> <ext dir> <round-30 orch dir>
"""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("b30", sys.argv[1])
b30 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b30)
ext = Path(sys.argv[2])
orch = Path(sys.argv[3])
P = "prompts/thread-handoff_automated-prompts/"
FILES = {
    "r25f": "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "r28rp": "HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    "r29rp": "HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    "r29f": "HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    "r30rp": "HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
}


def banner(lines):
    """First run of '>' lines after the title; returns (start index, end index exclusive)."""
    i = 1
    while i < len(lines) and not lines[i].startswith(">"):
        i += 1
    j = i
    while j < len(lines) and lines[j].startswith(">"):
        j += 1
    return i, j


for key, name in FILES.items():
    new = (ext / "36f40700" / P / name).read_text(encoding="utf-8").split("\n")
    a, b = banner(new)
    bl = new[a:b]
    bad_shape = [a + k + 1 for k, ln in enumerate(bl) if not ln.startswith("> ") or ln[2:3] == " "]
    text = " ".join(ln[1:].strip() for ln in bl)
    rew = b30.wrap(text, 117, "> ", "> ")
    widest = max(len(ln) for ln in bl)
    print(f"{key}: banner lines {a + 1}-{b} ({b - a}); widest {widest}; bad shape {bad_shape}; whole-banner rewrap at 117 equal: {rew == bl}")
    if rew != bl:
        for k, (x, y) in enumerate(zip(rew, bl)):
            if x != y:
                print(f"   first differing banner line {a + k + 1}: rewrap {x[-50:]!r} vs file {y[-50:]!r}")
                break
        print(f"   rewrap has {len(rew)} lines, file {len(bl)}")
    # the line after the banner, and the next nonblank
    after = new[b] if b < len(new) else None
    nxt = next((ln for ln in new[b:] if ln.strip()), "")
    print(f"   line after banner {b + 1}: {after!r}; next nonblank starts {nxt[:12]!r}")
    if (ext / "63129d40" / P / name).exists():
        old = (ext / "63129d40" / P / name).read_text(encoding="utf-8").split("\n")
        oa, ob = banner(old)
        print(f"   at 63129d40: banner lines {oa + 1}-{ob} ({ob - oa}); body outside the banner unchanged: {old[:oa] + old[ob:] == new[:a] + new[b:]}")
        changed = [a + k + 1 for k in range(len(bl)) if k >= len(old[oa:ob]) or bl[k] != old[oa + k]]
        print(f"   banner lines that differ from 63129d40's (by position): {changed}")
    else:
        before = (orch / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
        q = (orch / f"banner_{key}_q.txt").read_text(encoding="utf-8").split("\n")
        if q and q[-1] == "":
            q = q[:-1]
        src = " ".join((orch / f"banner_{key}_src.txt").read_text(encoding="utf-8").split())
        print(f"   source rewrap at 117 equals banner_{key}_q.txt: {b30.wrap(src, 117, '> ', '> ') == q}; banner equals it: {bl == q}")
        print(f"   file == writer's copy[:2] + banner + [''] + writer's copy[2:]: {new == before[:2] + bl + [''] + before[2:]}; inserted after line 2, which is {before[1]!r}")
        print(f"   writer's copy lines {len(before)}, file lines {len(new)}, difference {len(new) - len(before)} = banner {len(bl)} + 1")
