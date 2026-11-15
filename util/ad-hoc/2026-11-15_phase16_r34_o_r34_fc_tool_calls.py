# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_tool_calls.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: for each of lane ``o``'s scripts that ``r34_tools_run.py`` lists as never run by name,
find (a) the ``o/`` scripts whose code names it (a caller, which runs it by subprocess or loads it), and (b) every Bash
command in the given transcripts that names it in another form (its unprefixed name under ``orch/fork_rd/``,
``orch/fork_relaunch/`` or ``tmp/pr2360/``, or ``r34_<name>`` without the round's ``o/`` path), with the first such
command's session, line and time. Prints names, times and counts only, never a command's text. Reads only. Usage,
from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_tool_calls.py <tools_run output> <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")


def main():
    never = [ln.split()[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.startswith("NEVER")]
    sources = {p.name: p.read_text(encoding="utf-8", errors="replace") for p in O.iterdir() if p.suffix in (".py", ".bash")}
    forms = {}
    for t in never:
        base = t[len("r34_"):]
        alts = {t}
        if base.startswith("rd_") or base.startswith("rl_"):
            alts.add(base)
        if base.startswith("pr2360_"):
            alts.add(base[len("pr2360_"):])
        forms[t] = alts
    seen = {t: [] for t in never}
    for name in sys.argv[2:]:
        path = Path(name)
        with path.open(encoding="utf-8", errors="replace") as fh:
            for n, line in enumerate(fh, 1):
                if '"Bash"' not in line:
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
                        for t, alts in forms.items():
                            for a in alts:
                                if re.search(r"(?<![\w])" + re.escape(a) + r"(?![\w])", cmd):
                                    seen[t].append((path.stem[:8], n, rec.get("timestamp"), a, "python3" in cmd or "bash" in cmd))
                                    break
    for t in never:
        callers = sorted(s for s, txt in sources.items() if s != t and t in txt)
        hits = seen[t]
        first = hits[0] if hits else None
        ran_like = [h for h in hits if h[4]]
        print(f"{t}: callers {callers or '-'}; commands naming it {len(hits)} (with an interpreter word {len(ran_like)}); first {first[:4] if first else '-'}")


if __name__ == "__main__":
    main()
