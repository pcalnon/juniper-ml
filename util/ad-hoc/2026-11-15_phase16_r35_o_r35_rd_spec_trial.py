# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_rd_spec_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 35's drafting fork: fill the three spec templates (``orch/r35_src_{h1025,ledger,rest}_tmpl.txt``) with the
values of one JSON file, refusing a template placeholder left unfilled, concatenate them into
``fork_rd/spec_src_<tag>.txt``, and run round 34's builder (``tmp/phase16-round34/o/r34_spec_build.py``, whose code
round 35's equals, its test's T5) on it with the six file constants of round 35's pass, writing
``fork_rd/spec_<tag>.txt`` and keeping its stdout and stderr as ``fork_rd/spec_<tag>_stdout.txt``; prints the
stdout's WARNING lines and its last line. Round 34's fork's ``rd_spec_trial.py`` with the fill added and the file
constants given here. Writes only under ``fork_rd/``. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round35/orch/fork_rd/rd_spec_trial.py <tag> <values.json>
"""

import json
import re
import subprocess  # nosec B404 - runs round 34's builder with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round35/orch")
D = ORCH / "fork_rd"
BUILDER = "tmp/phase16-round34/o/r34_spec_build.py"
P = "prompts/thread-handoff_automated-prompts"
CONSTS = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={P}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_PARENT={P}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"H_R34RP={P}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",
]
TEMPLATES = ("r35_src_h1025_tmpl.txt", "r35_src_ledger_tmpl.txt", "r35_src_rest_tmpl.txt")
PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")


def main():
    tag, values_path = sys.argv[1], sys.argv[2]
    values = json.loads(Path(values_path).read_text(encoding="utf-8"))
    parts = []
    for name in TEMPLATES:
        text = (ORCH / name).read_text(encoding="utf-8")
        for key, val in values.items():
            text = text.replace(f"@@{key}@@", val)
        left = sorted(set(PLACEHOLDER.findall(text)))
        if left:
            sys.exit(f"{name}: unfilled {left}")
        parts.append(text)
    src = D / f"spec_src_{tag}.txt"
    src.write_text("".join(parts), encoding="utf-8")
    argv = [sys.executable, "-B", BUILDER, str(src), str(D / f"spec_{tag}.txt"), *CONSTS]
    r = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    out = r.stdout + r.stderr
    (D / f"spec_{tag}_stdout.txt").write_text(out, encoding="utf-8")
    for ln in out.splitlines():
        if "WARNING" in ln or "occurs" in ln or "not prefixed" in ln or "unique" in ln or "no width" in ln:
            print(ln[:300])
    last = out.strip().splitlines()[-1][:300] if out.strip() else ""
    print(f"exit {r.returncode}; last: {last}")


if __name__ == "__main__":
    main()
