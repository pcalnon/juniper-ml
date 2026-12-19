# Archived 2026-11-03: Phase 16 review, round 24, The orchestrator of round 24 (its round-24 common brief, its report and lane archives with their excludes, its re-derivation of round 24's findings, of the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its word diff of the spec's blocks, its width gate and compile check, and its building of the round-24 pass with its builder's attribution put back) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r24_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 24's pass: fill the record's and the archive section's figures BEFORE wrapping them, wrap both by round
19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r24_wrap_q.py``, build the spec with
``r24_spec_build.py`` (round 23's builder with its comment's attribution put back, Lane 16P-R24A's NIT 2), assemble
the template, run round 15's generator, and check the pass. Round 23's ``r23_build_pass.py`` with its paths, its file
constants (the eight the spec uses) and its names moved to round 24. Run from the juniper-ml worktree root:
    python3 tmp/phase16-round24/o/r24_build_pass.py <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
"""

import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round24/o")
ORCH = Path("tmp/phase16-round24/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-11-03_phase16_ledger_round24_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_R21P={D}/HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md",
    f"H_R23RP={D}/HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md",
    f"H_1103={D}/HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md",
]
SOURCES = ("r24_src_h1025.txt", "r24_src_ledger.txt", "r24_src_parent.txt", "r24_src_rest.txt")


def run(*argv, out=None):
    print("+", " ".join(str(a) for a in argv) + (f" > {out}" if out else ""))
    r = subprocess.run([sys.executable, *map(str, argv)], check=False, capture_output=bool(out), text=True)  # nosec B603 - fixed argv, no shell
    if r.returncode:
        sys.exit(f"exit {r.returncode}: {r.stderr if out else ''}")
    if out:
        Path(out).write_text(r.stdout, encoding="utf-8")
        print(r.stderr.strip())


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
    for name in ("r24_record", "r24_archive"):
        filled = ORCH / f"{name}_src_filled.txt"
        filled.write_text(fill((ORCH / f"{name}_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
        run(WRAP_ITEMS, filled, 118, ORCH / f"{name}_wrapped.txt")
    (ORCH / "r24_spec_src.txt").write_text("".join((ORCH / s).read_text(encoding="utf-8") for s in SOURCES), encoding="utf-8")
    run(O / "r24_spec_build.py", ORCH / "r24_spec_src.txt", ORCH / "r24_spec.txt", *FILES)
    record = (ORCH / "r24_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    archive = (ORCH / "r24_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    # The docstring too is filled, then wrapped by the builder's rule, so no figure is filled after a hand wrap.
    (ORCH / "template_doc_filled.txt").write_text(fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
    run(O / "r24_wrap_q.py", "--paras", ORCH / "template_doc_filled.txt", 118, out=ORCH / "template_doc_wrapped.txt")
    mid = (ORCH / "template_doc_wrapped.txt").read_text(encoding="utf-8") + "\n" + (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8")
    mid += 'R24_RECORD = """\n' + record + '"""\n\nR24_ARCHIVE = """\n' + archive + '"""\n'
    template = (ORCH / "template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r24_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r24_spec.txt", ORCH / "pass_r24_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
