# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_fill_runs.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: list, in the given transcripts, each Bash command that runs ``r34_fill_json.py``, with
its session, line, time, the values file it names and whether it passes ``--banner`` and ``--banner-check``; and each
that runs the gate script, with the four figures it passes and the output file it writes. Prints no other command text.
Reads only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_fill_runs.py <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path

FILL = re.compile(r"r34_fill_json\.py (\S+)( --banner (\S+))?( --banner-check)?")
GATE = re.compile(r"r34_rebuild_and_gate\.bash (\S+) (\S+) (\S+) (\S+) > (\S+)")


def main():
    for name in sys.argv[1:]:
        path = Path(name)
        with path.open(encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if '"Bash"' not in line or ("r34_fill_json" not in line and "r34_rebuild_and_gate.bash" not in line):
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                content = (rec.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for part in content:
                    if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                        cmd = (part.get("input") or {}).get("command", "")
                        for m in FILL.finditer(cmd):
                            print(f"FILL {path.stem[:8]} line {n} {rec.get('timestamp')}: values {m.group(1).rsplit('/', 1)[-1]} banner {m.group(3) or '-'} check {bool(m.group(4))}")
                        for m in GATE.finditer(cmd):
                            print(f"GATE {path.stem[:8]} line {n} {rec.get('timestamp')}: figures {m.group(1)} {m.group(2)} {m.group(3)} {m.group(4)} -> {m.group(5).rsplit('/', 1)[-1]}")


if __name__ == "__main__":
    main()
