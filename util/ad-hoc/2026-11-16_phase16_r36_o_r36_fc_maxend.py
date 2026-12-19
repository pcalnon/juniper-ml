# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_maxend.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 36 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 36's lane-o archive had run.
"""Round 36's check fork (session 5c37c94e): list every GROW block of round 36's three spec sources
(``tmp/phase16-round36/orch/r36_src_{h1025,ledger,rest}_tmpl.txt``) that gives a maximum end line, with its file, its
window, the max end and whether the line after the max end, at ``b35c3e5e``, holds ``/tmp`` (the reason the record
gives for each cap). The file constants come from ``orch/template_mid_consts.txt``. Read-only. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_check/fc_maxend.py
"""

import re
import subprocess  # nosec B404 - read-only git show with fixed argv
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
GROW = re.compile(r"^@@ GROW (\w+) (\d+) (\d+) (\d+) (\d+) (\d+)(?: (\d+))? \|")


def main():
    consts = dict(re.findall(r'^(\w+) = "([^"]+)"', (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8"), re.M))
    cache = {}
    n = 0
    for src in ("r36_src_h1025_tmpl.txt", "r36_src_ledger_tmpl.txt", "r36_src_rest_tmpl.txt"):
        for line in (ORCH / src).read_text(encoding="utf-8").splitlines():
            m = GROW.match(line)
            if not m or not m.group(7):
                continue
            const, start, end, maxend = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(7))
            path = consts[const]
            if path not in cache:
                cache[path] = subprocess.run(["git", "show", f"b35c3e5e:{path}"], capture_output=True, text=True, check=True).stdout.split("\n")  # nosec B603 B607 - fixed argv
            lines = cache[path]
            nxt = lines[maxend] if maxend < len(lines) else ""
            n += 1
            print(f"{src}: {const} {start}-{end} max end {maxend}; line {maxend + 1} holds /tmp: {'/tmp' in nxt}; title: {line.split('|', 1)[1].strip()[:90]}")
    print(f"TOTAL capped windows {n}")


if __name__ == "__main__":
    main()
