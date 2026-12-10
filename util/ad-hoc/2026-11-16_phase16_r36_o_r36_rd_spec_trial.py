# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_spec_trial.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork: fill a values JSON into the spec's three source templates
(``orch/r36_src_{h1025,ledger,rest}_tmpl.txt``, in the build tool's order), write the joined source as
``fork_rd/spec_src_<name>.txt``, refuse if any ``@@KEY@@`` is left, and run round 35's spec builder
(``tmp/phase16-round35/o/r35_spec_build.py``, code-identical to round 36's) on it with the six file constants, its
stdout kept as ``fork_rd/spec_<name>_stdout.txt`` and its spec as ``fork_rd/spec_<name>.txt``. Then prints, for each
emitted block, every new line over 118 characters (by the file's own width) and any line holding an odd number of
backticks. Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_spec_trial.py <name> <values.json>
"""

import json
import re
import subprocess  # nosec B404 - runs the round's builder with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
D = ORCH / "fork_rd"
P = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={P}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_PARENT={P}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"H_R34F={P}/HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md",
]
WIDTH = {"H_PARENT": 135, "H_R34F": 117}


def main():
    name, values = sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    text = "".join((ORCH / f"r36_src_{k}_tmpl.txt").read_text(encoding="utf-8") for k in ("h1025", "ledger", "rest"))
    for k, v in values.items():
        text = text.replace(f"@@{k}@@", str(v))
    left = sorted(set(re.findall(r"@@[A-Z0-9]+@@", text)))
    if left:
        sys.exit(f"left unfilled: {left}")
    src = D / f"spec_src_{name}.txt"
    src.write_text(text, encoding="utf-8")
    out = D / f"spec_{name}.txt"
    r = subprocess.run([sys.executable, "-B", "tmp/phase16-round35/o/r35_spec_build.py", str(src), str(out), *FILES],
                       capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    (D / f"spec_{name}_stdout.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    print((r.stdout + r.stderr).rstrip())
    print(f"exit={r.returncode}")
    if r.returncode or not out.exists():
        return
    const = None
    in_new = False
    for n, ln in enumerate(out.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"@@ (?:EXACT|WIN|GROW|SUBLINES) (\w+)", ln)
        if m:
            const, in_new = m.group(1), False
            continue
        if ln.startswith(">>>"):
            in_new = True
            continue
        if ln.startswith("<<<"):
            in_new = False
            continue
        if in_new and not ln.startswith("{{+"):
            w = WIDTH.get(const, 118)
            if len(ln) > w:
                print(f"OVER {const} spec:{n} {len(ln)} > {w}: {ln[:80]}…")
            if ln.count("`") % 2:
                print(f"ODD-BACKTICKS {const} spec:{n}: {ln[:80]}…")


if __name__ == "__main__":
    main()
