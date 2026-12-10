# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_rd_checks.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34's fork: one run of small read-only checks behind round 34's findings, each printed on its own line:
h1025's G-TMP step's span at ``4963cb52`` and ``1e5ac104``; whether h1025 at ``4963cb52`` foresaw an arm "given no
body"; the banner on ``main``'s relaunch handoff (blob ``d24bde0e``) and its line numbers; round 32's build's window
lines; session ``4d06bd18``'s transcript line 1750; and the flagged calls of the pre-launch window file. Reads git
objects, files and transcripts (only the named fields); writes nothing. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_rd/rd_checks.py
"""

import json
import re
import subprocess  # nosec B404 - fixed git read commands
from pathlib import Path

H1025 = "prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md"
PROJ = Path.home() / ".claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml"


def show(spec):
    return subprocess.run(["git", "show", spec], capture_output=True, text=True, check=False).stdout  # nosec B603 B607


def span(commit):
    lines = show(f"{commit}:{H1025}").splitlines()
    start = next(i + 1 for i, ln in enumerate(lines) if ln.lstrip().startswith("- **Gate G-TMP.**"))
    end = next(i for i, ln in enumerate(lines) if i >= start and ln.lstrip().startswith("- **If no PR exists**"))
    print(f"G-TMP step at {commit}: :{start}-{end} ({end - start + 1} lines); file {len(lines)} lines")


def main():
    span("4963cb52")
    span("1e5ac104")
    t = show(f"4963cb52:{H1025}")
    print("4963cb52 h1025 'given no body':", [m.start() for m in re.finditer("given no body", t)][:3], "| context:", re.findall(r"[^.]{0,60}given no body[^.]{0,80}", t)[:2])
    b = show("d24bde0e").splitlines()
    print("main banner blob d24bde0e: lines", len(b), "| 'line numbers' hits:", [ln.strip()[:160] for ln in b[:40] if "line numbers" in ln])
    print("main banner: numbers after 'line ':", sorted(set(re.findall(r"line (\d+)", "\n".join(b)))))
    rb = Path("tmp/phase16-round32/orch/r32_build_stdout.txt").read_text(encoding="utf-8").splitlines()
    print("r32_build_stdout :13", rb[12][:110], "| :17", rb[16][:110])
    tx = (PROJ / "4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8.jsonl").read_text(encoding="utf-8").splitlines()
    d = json.loads(tx[1749])
    cmd = ""
    for part in (d.get("message") or {}).get("content") or []:
        if isinstance(part, dict) and part.get("type") == "tool_use":
            cmd = json.dumps(part.get("input"))[:200]
    print("4d06bd18 line 1750:", d.get("timestamp"), d.get("type"), "| r33_transcript_grep in command:", "r33_transcript_grep" in cmd)
    w = Path("tmp/phase16-round34/orch/pass_facts/r34_pre_window_cmds_1112_0044h.txt").read_text(encoding="utf-8").splitlines()
    for n in range(13, min(18, len(w))):
        print(f"window cmds :{n + 1}", w[n][:150])


if __name__ == "__main__":
    main()
