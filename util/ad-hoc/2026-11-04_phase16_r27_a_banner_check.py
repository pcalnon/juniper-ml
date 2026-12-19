# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: check the five banners round 26 wrote or changed.

For each handoff at bec1f529 (frozen_bec1/): find its banner (the run of '>' lines after the title), check every
line starts '> ' with one space and no more, and that the banner equals the builder's wrap of its own joined text
at 117 with '> ' (the archived round-26 builder's wrap(), loaded from ex/). For the two new handoffs, check the
frozen file equals the writer's version (orch/*_before_banner.md) with only the banner and one blank line inserted
after the title's blank line, and that the banner equals the wrap of orch/banner_*.txt and orch/banner_*_q.txt.
Usage: python3 banner_check.py
"""
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORCH = HERE.parent.parent / "phase16-round26/orch"
H = HERE / "frozen_bec1/prompts/thread-handoff_automated-prompts"
spec = importlib.util.spec_from_file_location("b26", HERE / "ex/arch_r26_spec_build.py")
b26 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b26)

FILES = {
    "r24f": "HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md",
    "r24rp": "HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md",
    "r25rp": "HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md",
    "r25f": "HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    "r26rp": "HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",
}


def banner(lines):
    k = 2
    assert lines[1] == "", "line 2 not blank"
    out = []
    while k < len(lines) and lines[k].startswith(">"):
        out.append(lines[k])
        k += 1
    return 2, k, out


def main():
    for short, name in FILES.items():
        lines = (H / name).read_text(encoding="utf-8").split("\n")
        a, b, ban = banner(lines)
        prefix_ok = all(ln.startswith("> ") and not ln.startswith(">  ") for ln in ban)
        joined = " ".join(ln[2:].strip() for ln in ban)
        rewrap = b26.wrap(joined, 117, "> ", "> ")
        widest = max(len(ln) for ln in ban)
        msg = [f"{short}: banner lines {a + 1}-{b} ({len(ban)}), widest {widest}, prefixes ok {prefix_ok}, rewrap at 117 identical {rewrap == ban}"]
        if lines[b] != "":
            msg.append(f"line after banner not blank: {lines[b][:40]!r}")
        # a line of the banner that could take the next line's first token: wrap() is greedy, so rewrap == ban covers it
        if short in ("r25f", "r26rp"):
            before = (ORCH / f"{short}_before_banner.md").read_text(encoding="utf-8").split("\n")
            expect = before[:2] + ban + [""] + before[2:]
            msg.append(f"frozen == writer's version + banner + one blank: {expect == lines}")
            src = (ORCH / f"banner_{short}.txt").read_text(encoding="utf-8")
            from_src = b26.wrap(re.sub(r"\s+", " ", src).strip(), 117, "> ", "> ")
            q = (ORCH / f"banner_{short}_q.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
            repl = (ORCH / f"banner_{short}_repl.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
            msg.append(f"banner == wrap(banner_{short}.txt): {from_src == ban}; == _q.txt: {q == ban}; _repl.txt == banner + blank + next line: {repl == ban + [''] + [before[2]]}")
        print("; ".join(msg))


if __name__ == "__main__":
    main()
