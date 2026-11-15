# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_archive_report_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator, session 0fe90bb3): check the report archive against the read copies. For each lane, cut the
archived report's text out of the archive (the lines between its ``*agent `<id>` …*`` line and the ``---`` that ends
its section, the blank line on each side dropped), and print its length, its sha256, the sha256 the launch record
gives for that transcript text, the read copy's sha256 with its one final newline dropped, and whether all three are
equal. Read-only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_archive_report_check.py <report archive>
"""

import hashlib
import sys
from pathlib import Path

LANES = {
    "a4e78eaacb7e0dd1d": ("e3c17c45643f023509ed259fc1cd5c06fe288cd5a5bd793e821a7b798681e228",
                          "tmp/phase16-round34/orch/reports_read/lane16PR34A_report_as_read.md"),
    "a189e900f9e317343": ("cce15199a7b98dc3b7cf8ab16112f3ae628775daf4909cacae55cc17577cfca1",
                          "tmp/phase16-round34/orch/reports_read/lane16PR34B_report_as_read.md"),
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
