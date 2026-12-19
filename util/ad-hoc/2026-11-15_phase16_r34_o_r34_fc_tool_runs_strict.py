# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'fc_tool_runs_strict.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by hand in round 34 with the header of util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py, after round 34's lane-o archive had run.
"""Check fork of session 65eabfc3: for each script ``r34_tools_run.py`` lists as never run by name, find Bash commands in
the given transcripts that RUN it in another form: an interpreter word (``python3`` or ``python``, any flags, or ``bash``)
directly before a path ending in its name, where the path may be relative (``o/r34_x.py`` from inside
``tmp/phase16-round34/``) or the unprefixed name of a round-34 fork's copy (``…phase16-round34/orch/fork_rd/rd_x.py``,
``orch/fork_rd/rd_x.py``, ``orch/fork_relaunch/rl_x.py``) or #2360's runner (``…/run_regression_step_local.py``).
Prints each run's session, line, time and the matched path only. Reads only. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/orch/fork_check/fc_tool_runs_strict.py <tools_run output> <transcript.jsonl> [...]
"""

import json
import re
import sys
from pathlib import Path


def main():
    never = [ln.split()[1] for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if ln.startswith("NEVER")]
    pats = {}
    for t in never:
        base = t[len("r34_"):]
        alts = [r"(?:\S*/)?" + re.escape(t)]
        if base.startswith("rd_"):
            alts.append(r"(?:\S*phase16-round34/)?orch/fork_rd/" + re.escape(base))
        if base.startswith("rl_"):
            alts.append(r"(?:\S*phase16-round34/)?orch/fork_relaunch/" + re.escape(base))
        if base.startswith("pr2360_"):
            alts.append(r"\S*" + re.escape(base[len("pr2360_"):]))
        pats[t] = re.compile(r"(?<![\w./-])(?:python3?|bash)(?: +-\S+)* +(" + "|".join(alts) + r")(?![\w.])")
    runs = {t: [] for t in never}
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
                        for t, p in pats.items():
                            m = p.search(cmd)
                            if m:
                                runs[t].append((path.stem[:14], n, rec.get("timestamp"), m.group(1)[-70:]))
    for t in never:
        r = runs[t]
        if r:
            print(f"RUN-AS-OTHER {t}: {len(r)} run(s); first {r[0]}; last {r[-1]}")
        else:
            print(f"NO-RUN       {t}")


if __name__ == "__main__":
    main()
