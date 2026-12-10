# Archived 2026-11-04: Phase 16 review, round 27, Lane 16P-R27A (replay and re-derivation of round 26's generated pass, its builder, test and template, its wrapped texts, records, archive section, probes, lane o, its two hand-archived gate scripts and banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'handoff_lists.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R27A: compare the round-handoff lists of h1025's Supersedes line, its Changed list and the PR body draft's
Files (canopy-phase16-round* names), and check each named file exists at bec1f529 with a SUPERSEDED banner.
Usage: python3 handoff_lists.py
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE / "r26paths/prompts/thread-handoff_automated-prompts"
H1025 = P / "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
PR = HERE / "frozen_bec1/reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md"
NAME = re.compile(r"HANDOFF_2026-1[01]-\d\d_canopy-phase16-round[0-9A-Za-z-]+\.md")


def names(text):
    return sorted(set(NAME.findall(text)))


def main():
    h = H1025.read_text(encoding="utf-8").split("\n")
    sup = names("\n".join(h[10:32]))
    k = next(i for i, ln in enumerate(h) if ln.startswith("## Changed by this session"))
    end = next(i for i in range(k + 1, len(h)) if "PORTED banners on" in h[i])
    changed = names("\n".join(h[k:end]))
    pr = PR.read_text(encoding="utf-8").split("\n")
    files_line = [i for i, ln in enumerate(pr) if "SUPERSEDED by it" in ln]
    prn = names("\n".join(pr[max(0, files_line[0] - 25):files_line[0] + 1])) if files_line else []
    print(f"Supersedes: {len(sup)}; Changed: {len(changed)}; PR Files: {len(prn)}")
    print(f"Supersedes == Changed: {sup == changed}; Supersedes == PR Files: {sup == prn}")
    for n in sorted(set(sup) | set(changed) | set(prn)):
        f = P / n
        ok = f.exists()
        ban = ok and f.read_text(encoding="utf-8").split("\n")[2].startswith("> **SUPERSEDED**")
        flags = [x for x, s in (("S", sup), ("C", changed), ("P", prn)) if n in s]
        print(f"  {n}: exists={ok} superseded-banner={ban} in {''.join(flags)}")


if __name__ == "__main__":
    main()
