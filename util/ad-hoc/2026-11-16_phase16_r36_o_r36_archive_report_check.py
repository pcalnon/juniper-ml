# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_archive_report_check.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36 (orchestrator, session 5c37c94e): check the report archive against the read copies. Rewritten for round 36
from round 35's copied form (``tmp/phase16-round36/orch/pre_hand/r36_archive_report_check.py.copied.txt``): its two
lanes' agents, the sha256 the read tool printed for each transcript text, and the read copies' paths. For each lane, cut
the archived report's text out of the archive (the lines between its ``*agent `<id>` …*`` line and the ``---`` that
ends its section, the blank line on each side dropped), and print its length, its sha256, the sha256 recorded when the
report was read (``tmp/phase16-round36/orch/reports_read/*_as_read_stdout.txt``), the read copy's sha256 with its one
final newline dropped, and whether all three are equal. The whole text is compared, so Lane 16P-R36A's opening line,
written before its VERDICT line, is checked with the rest; nothing keys on a VERDICT. Read-only. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_archive_report_check.py <report archive>
"""

import hashlib
import sys
from pathlib import Path

LANES = {
    "a90a12a0655a55864": ("442e39650554e3b815310da46cbb269cd86fdbdac1d6993008d62f09513ca374",
                          "tmp/phase16-round36/orch/reports_read/lane16PR36A_report_as_read.md"),
    "a4ba67e50314046cc": ("da8f4a3c03af47388599f7cdc912fb140bd3229bd85cd0773ba0955ed83898c1",
                          "tmp/phase16-round36/orch/reports_read/lane16PR36B_report_as_read.md"),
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
