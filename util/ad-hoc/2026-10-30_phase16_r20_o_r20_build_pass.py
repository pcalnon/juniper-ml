# Archived 2026-10-30: Phase 16 review, round 20, The orchestrator of round 20 (its assembly of the round-20 common brief, its runs of the report and lane archives with their excludes, the prescreen and one hook on a path list, its re-derivation of #2360's conflicts with main, the branch's overlap with main and the primaries' reflogs, and its building of the round-20 pass from a span-safe spec) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r20_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 20's pass: fill the record's and the archive section's figures BEFORE wrapping them (round 19 filled
them after, which left short lines: Lane 16P-R20A's NIT 2), wrap both by round 19's ``r19_wrap_items.py``, build the
spec with ``r20_spec_build.py``, assemble the template, run round 15's generator, and check the pass.
Run from the juniper-ml worktree root:
    python3 tmp/phase16-round20/o/r20_build_pass.py <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
"""

import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round20/o")
ORCH = Path("tmp/phase16-round20/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-10-30_phase16_ledger_round20_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_R12F={D}/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md",
    f"H_R12P={D}/HANDOFF_2026-10-27_canopy-phase16-round12-reports-in-pass-next.md",
    f"H_R13F={D}/HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md",
    f"H_R18F={D}/HANDOFF_2026-10-29_canopy-phase16-round18-frozen-round19-next.md",
]
SOURCES = ("r20_src_h1025.txt", "r20_src_ledger.txt", "r20_src_parent.txt", "r20_src_rest.txt")


def run(*argv):
    print("+", " ".join(str(a) for a in argv))
    r = subprocess.run([sys.executable, *map(str, argv)], check=False)  # nosec B603 - fixed argv, no shell
    if r.returncode:
        sys.exit(f"exit {r.returncode}")


def fill(text, values):
    for key, val in values.items():
        text = text.replace(key, val)
    left = [k for k in ("@@PRPATHS@@", "@@LINKFILES@@", "@@ONUM@@", "@@OEXCL@@") if k in text]
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return text


def main():
    prpaths, linkfiles, onum, oexcl = sys.argv[1:5]
    values = {"@@PRPATHS@@": prpaths, "@@LINKFILES@@": linkfiles, "@@ONUM@@": onum, "@@OEXCL@@": oexcl}
    for name in ("r20_record", "r20_archive"):
        filled = ORCH / f"{name}_src_filled.txt"
        filled.write_text(fill((ORCH / f"{name}_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
        run(WRAP_ITEMS, filled, 118, ORCH / f"{name}_wrapped.txt")
    (ORCH / "r20_spec_src.txt").write_text("".join((ORCH / s).read_text(encoding="utf-8") for s in SOURCES), encoding="utf-8")
    run(O / "r20_spec_build.py", ORCH / "r20_spec_src.txt", ORCH / "r20_spec.txt", *FILES)
    record = (ORCH / "r20_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    archive = (ORCH / "r20_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    mid = fill((ORCH / "template_mid_static.txt").read_text(encoding="utf-8"), values)
    mid += 'R20_RECORD = """\n' + record + '"""\n\nR20_ARCHIVE = """\n' + archive + '"""\n'
    template = (ORCH / "template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r20_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r20_spec.txt", ORCH / "pass_r20_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
