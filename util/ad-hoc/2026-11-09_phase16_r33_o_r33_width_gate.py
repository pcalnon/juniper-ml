# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_width_gate.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Width gate on added lines (round 20's, as its record states it, run here as a script so it reads exactly the tree it
names: Lane 16P-R21A's NIT 3). For each added line of ``git diff -U0 <base> <target>`` (``<target>`` ``--cached`` for
the index), it reports lines over 118 in the ledger, h1025 and the archive record, over 140 in the parent, over 512 in
any file, and any added Markdown line, fences aside, with an odd count of backticks, and writes the added lines it
read to an output file.
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_width_gate.py <base> <target or --cached> <out file>
"""

import re
import subprocess  # nosec B404 - runs git diff with fixed argv
import sys
from pathlib import Path

D = "prompts/thread-handoff_automated-prompts/"
W118 = {
    "notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    D + "HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
}
W140 = {D + "HANDOFF_2026-10-03_canopy-consolidated.md"}


def main():
    base, target, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    argv = ["git", "diff", "-U0", "--no-color", base] + (["--cached"] if target == "--cached" else [target])
    diff = subprocess.run(argv, capture_output=True, text=True, check=True).stdout  # nosec B603 B607
    path, new_no, added, over, odd = None, 0, [], [], []
    for ln in diff.split("\n"):
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
        elif ln.startswith("@@"):
            new_no = int(re.match(r"@@ -\S+ \+(\d+)", ln).group(1))
        elif ln.startswith("+") and path is not None:
            text = ln[1:]
            added.append(f"{path}:{new_no}[{len(text)}]: {text}")
            limit = 118 if path in W118 else 140 if path in W140 else None
            if (limit and len(text) > limit) or len(text) > 512:
                over.append(f"{path}:{new_no} {len(text)} (limit {limit or 512})")
            # Odd backticks matter only in Markdown prose: a fence line, and a code line, carry their own.
            if path.endswith(".md") and not text.lstrip().startswith("```") and text.count("`") % 2:
                odd.append(f"{path}:{new_no}: {text[:100]}")
            new_no += 1
    out.write_text("\n".join(added) + "\n", encoding="utf-8")
    print(f"{base}..{target}: {len(added)} added lines; over their width: {len(over)}; odd backticks: {len(odd)}")
    for x in over:
        print("  OVER", x)
    for x in odd:
        print("  ODD ", x)


if __name__ == "__main__":
    main()
