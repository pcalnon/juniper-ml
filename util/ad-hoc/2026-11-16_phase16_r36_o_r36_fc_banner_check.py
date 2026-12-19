# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_banner_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): for h1115g and h1115s, check that the handoff as it now stands is its
pre-banner copy (``orch/h1115{g,s}_before_banner.md``) with the banner inserted at line 3 and one blank line after it,
that the banner lines equal the banner tool's quoted output (``orch/banner_<key>_q.txt``, if present), that the
handoff equals its copy in ``orch/banner_run1/``, and print the banner's line count, widths, and the filled values'
phrases it carries. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_banner_check.py
"""

from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
H = Path("prompts/thread-handoff_automated-prompts")
FILES = {"h1115g": "HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md",
         "h1115s": "HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md"}


def main():
    for key, name in FILES.items():
        now = (H / name).read_text(encoding="utf-8").split("\n")
        pre = (ORCH / f"{key}_before_banner.md").read_text(encoding="utf-8").split("\n")
        run1 = (ORCH / "banner_run1" / name).read_text(encoding="utf-8").split("\n")
        n = len(now) - len(pre) - 1
        banner = now[2:2 + n]
        ok_shape = now[:2] == pre[:2] and now[2 + n] == "" and now[3 + n:] == pre[2:]
        q = ORCH / f"banner_{key}_q.txt"
        qeq = None
        if q.exists():
            qeq = q.read_text(encoding="utf-8").rstrip("\n").split("\n") == banner
        widths = [len(b) for b in banner]
        print(f"{key}: banner {n} lines at line 3; shape {ok_shape}; equals run1 {now == run1}; equals {q.name} {qeq}; "
              f"widest {max(widths)}, last {widths[-1]}; every line starts '> ' {all(b.startswith('> ') for b in banner)}")
        text = " ".join(b[2:] for b in banner)
        for phrase in ("its head still there at the final read", "2026-11-16 08:23:30Z", "were 1 at"):
            print(f"    holds {phrase!r}: {phrase in text}")


if __name__ == "__main__":
    main()
