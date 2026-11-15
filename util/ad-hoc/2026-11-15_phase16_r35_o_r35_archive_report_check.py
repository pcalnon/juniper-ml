# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_archive_report_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35 (orchestrator, session 74ae8526): check the report archive against the read copies. Rewritten for round 35
from round 34's copied form (``tmp/phase16-round35/orch/pre_hand/r35_archive_report_check.py.copied.txt``): its two
lanes' agents, the sha256 the read tool printed for each transcript text, and the read copies' paths. For each lane, cut
the archived report's text out of the archive (the lines between its ``*agent `<id>` …*`` line and the ``---`` that
ends its section, the blank line on each side dropped), and print its length, its sha256, the sha256 recorded when the
report was read (``tmp/phase16-round35/orch/reports_read/*_as_read_stdout.txt``), the read copy's sha256 with its one
final newline dropped, and whether all three are equal. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_archive_report_check.py <report archive>
"""

import hashlib
import sys
from pathlib import Path

LANES = {
    "a2c862c09f4c78b06": ("f9ebfa1f0781bde64d88690525efbe41f965b9c1b8f6494079833c5bb9787735",
                          "tmp/phase16-round35/orch/reports_read/lane16PR35A_report_as_read.md"),
    "a0d3d3b782316f964": ("c19a0c7bbe234d5b7465e0a9898a362a8acbe1327930e424590c3e14b6671c22",
                          "tmp/phase16-round35/orch/reports_read/lane16PR35B_report_as_read.md"),
}


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
    ok = True
    for aid, (recorded, copy) in LANES.items():
        start = next(i for i, ln in enumerate(lines) if ln.startswith(f"*agent `{aid}`"))
        end = next(i for i in range(start + 1, len(lines)) if lines[i] == "---" and lines[i - 1] == "")
        text = "\n".join(lines[start + 2:end - 1])
        read = Path(copy).read_text(encoding="utf-8")
        read = read[:-1] if read.endswith("\n") else read
        same = sha(text) == recorded == sha(read)
        ok = ok and same
        print(f"{aid}: {len(text)} chars, archived {sha(text)[:12]}…, recorded {recorded[:12]}…, read copy {sha(read)[:12]}…, {'EQUAL' if same else 'DIFFER'}")
    print("ALL EQUAL" if ok else "NOT ALL EQUAL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
