# Archived 2026-11-09: Phase 16 review, round 32, Lane 16P-R32A (replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the seven banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f_windows/cite_spot.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R32A fork f_windows: spot-check the dated line cites that round 31's windows insert ("`:N` at `63129d40`,
`:M` at `36f40700`"): print the cited lines of each handoff at both commits (t6312/, t36/) and at 1067347f (t1067/),
and whether the two dated lines hold the same text. Prints at most 100 characters of each line.

Usage: python3 -B cite_spot.py   (from this directory)
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
D = "prompts/thread-handoff_automated-prompts"
R25F = f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md"
R28RP = f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md"
R29RP = f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md"
R29F = f"{D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md"
R30RP = f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md"
PARENT = f"{D}/HANDOFF_2026-10-03_canopy-consolidated.md"
# (file, lines at 63129d40 or None, lines at 36f40700, what)
CITES = [
    (R25F, [93], [96], "Primaries bullet, origin/main at 0368c3a2"),
    (R28RP, [124], [126], "T1/T2 specs as from 10:16:38Z"),
    (R28RP, [209], [211], "the command that rewrote them"),
    (R29RP, [85], [92], "names round 28's one-off's copy"),
    (R29RP, [133], [140], "its lanes' transcripts"),
    (R29RP, [95], [102], "Owed line: becoming 98"),
    (R29RP, [71], [78], "hand-wrapped short line"),
    (R29RP, [40, 41], [47, 48], "code span split across two lines"),
    (R30RP, None, [95], "quotes at :95"),
    (R29F, None, [46, 47], "hand-wrapped / split :46-47"),
    (R29F, None, [65, 66], "hand-wrapped / split :65-66"),
    (R29F, None, [105, 106], "no primary's HEAD moved after 2026-11-06 13:21:41Z"),
    (PARENT, None, [579], "parent's O13 line cited"),
]


def lines(tag, path):
    p = HERE / tag / path
    return p.read_text(encoding="utf-8").split("\n") if p.exists() else None


def main():
    for path, l63, l36, what in CITES:
        name = path.rsplit("/", 1)[1][:60]
        print(f"== {name}: {what}")
        a = lines("t6312", path)
        b = lines("t36", path)
        if l63 and a:
            for n in l63:
                print(f"   63129d40 :{n} ({len(a[n - 1])}) {a[n - 1][:100]!r}")
        for n in l36:
            print(f"   36f40700 :{n} ({len(b[n - 1])}) {b[n - 1][:100]!r}")
        if l63 and a:
            print(f"   same text: {[a[n - 1] for n in l63] == [b[n - 1] for n in l36]}")


if __name__ == "__main__":
    main()
