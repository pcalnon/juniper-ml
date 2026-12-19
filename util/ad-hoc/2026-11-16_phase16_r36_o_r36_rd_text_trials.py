# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_rd_text_trials.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 36's drafting fork: fill the record's two parts (joined), the archive section's template and the pass's
docstring source with a values JSON (the build's four figures given dummy values: ONUM 100, OEXCL 0, PRPATHS 2,900,
LINKFILES 1,900), wrap the record and the archive section by round 19's ``r19_wrap_items.py`` at 118 and the docstring
by ``o/r36_wrap_q.py --paras`` at 118, as ``o/r36_build_pass.py`` does, into ``fork_rd/<name>_{record,archive,doc}_*.txt``,
and print each output's line count, every line over 118 characters and every line with an odd number of backticks.
Run from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/orch/fork_rd/rd_text_trials.py <values.json> <name>
"""

import json
import re
import subprocess  # nosec B404 - runs the round's wrap tools with fixed argv
import sys
from pathlib import Path

ORCH = Path("tmp/phase16-round36/orch")
D = ORCH / "fork_rd"
DUMMY = {"ONUM": "100", "OEXCL": "0", "PRPATHS": "2,900", "LINKFILES": "1,900"}


def fill(text, values):
    for k, v in {**DUMMY, **values}.items():
        text = text.replace(f"@@{k}@@", str(v))
    left = sorted(set(re.findall(r"@@[A-Z0-9]+@@", text)))
    if left:
        sys.exit(f"left unfilled: {left}")
    return text


def check(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    print(f"{path.name}: {len(lines)} lines")
    for n, ln in enumerate(lines, 1):
        if len(ln) > 118:
            print(f"  OVER {n}: {len(ln)}: {ln[:90]}…")
        if ln.count("`") % 2:
            print(f"  ODD-BACKTICKS {n}: {ln[:90]}…")


def main():
    values = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    name = sys.argv[2]
    rec = fill((ORCH / "r36_record_part1.txt").read_text(encoding="utf-8") + (ORCH / "r36_record_part2.txt").read_text(encoding="utf-8"), values)
    arc = fill((ORCH / "r36_archive_src_tmpl.txt").read_text(encoding="utf-8"), values)
    doc = fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values)
    for kind, text, tool in (("record", rec, "items"), ("archive", arc, "items"), ("doc", doc, "q")):
        src = D / f"{name}_{kind}_filled.txt"
        out = D / f"{name}_{kind}_wrapped.txt"
        src.write_text(text, encoding="utf-8")
        if tool == "items":
            r = subprocess.run([sys.executable, "-B", "tmp/phase16-round19/o/r19_wrap_items.py", str(src), "118", str(out)],
                               capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        else:
            r = subprocess.run([sys.executable, "-B", "tmp/phase16-round36/o/r36_wrap_q.py", "--paras", str(src), "118"],
                               capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
            out.write_text(r.stdout, encoding="utf-8")
        if r.returncode or r.stderr.strip():
            print(f"{kind}: exit {r.returncode}: {r.stderr.strip()[:300]}")
        check(out)


if __name__ == "__main__":
    main()
