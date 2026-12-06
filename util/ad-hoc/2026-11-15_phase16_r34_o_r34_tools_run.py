# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_tools_run.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 30 (orchestrator): list, for the given session transcripts, which of a round's ``o/`` tools a Bash command
ran (a ``tmp/phase16-round<N>/o/r<N>_<name>.py`` or ``.bash`` named after ``python3``/``bash`` or as the command), with
the first line and time each ran, and which of the round's ``o/`` scripts never ran, for Lane 16P-R30A's NIT 11.
Round 32's copy, by hand: the interpreter must stand as a word of its own, not end another path (``x.bash`` or
``…/python3``), since round 31's pattern counted the gate script from a command that named it only after another
``.bash`` path (Lane 16P-R32A's MAJOR 1); its copied form is ``tmp/phase16-round34/orch/pre_hand/r34_tools_run.py.txt``.
Reads transcripts as files; prints no command text. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_tools_run.py <round> <transcript.jsonl> [<transcript.jsonl> ...]
"""

import json
import re
import sys
from pathlib import Path


def main():
    rnd = sys.argv[1]
    pat = re.compile(r"(?<![\w./-])(?:python3?(?: -B| -I)*|bash) +(?:\S*/)?tmp/phase16-round%s/o/(r%s_[A-Za-z0-9_]+\.(?:py|bash))" % (rnd, rnd))
    first = {}
    for name in sys.argv[2:]:
        path = Path(name)
        with path.open(encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if "tool_use" not in line or f"phase16-round{rnd}/o/" not in line:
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
                        for m in pat.finditer(cmd):
                            first.setdefault(m.group(1), (path.stem[:8], n, rec.get("timestamp")))
    scripts = sorted(p.name for p in Path(f"tmp/phase16-round{rnd}/o").iterdir() if p.suffix in (".py", ".bash"))
    for s in scripts:
        if s in first:
            sess, n, ts = first[s]
            print(f"RAN    {s}  first {sess} line {n} {ts}")
        else:
            print(f"NEVER  {s}")
    print(f"{sum(1 for s in scripts if s in first)} of {len(scripts)} ran")


if __name__ == "__main__":
    main()
