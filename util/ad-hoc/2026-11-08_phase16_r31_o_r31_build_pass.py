# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 31's pass: fill the record's and the archive section's figures BEFORE wrapping them, wrap both by round
19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r31_wrap_q.py``, build the spec with
``r31_spec_build.py`` (round 30's builder, its docstring's round words moved and its paragraph on that move
rewritten), assemble the template, run round 15's generator, and check the pass. Round 30's ``r30_build_pass.py`` with
its paths, its file constants (the ten the spec uses: round 30's seven plus the parent, whose O13 and C6 round 31
extends, and the round-29 frozen and round-30 reports-in handoffs, whose banners it corrects) and its names moved to
round 31. Run from the juniper-ml worktree root:
    python3 tmp/phase16-round31/o/r31_build_pass.py <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
"""

import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round31/o")
ORCH = Path("tmp/phase16-round31/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"H_R25F={D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",
    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",
    f"H_R29RP={D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",
    f"H_R29F={D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",
    f"H_R30RP={D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
]
SOURCES = ("r31_src_h1025.txt", "r31_src_ledger.txt", "r31_src_rest.txt")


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
    # Round 31's own figures (the final facts and lane o's label and fixes) are filled in the sources by hand before
    # the final build; any left unfilled stop the build.
    left += sorted(set(tok for tok in text.split("@@")[1::2] if tok and tok.isupper() and f"@@{tok}@@" in text))
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return text


def main():
    prpaths, linkfiles, onum, oexcl = sys.argv[1:5]
    values = {"@@PRPATHS@@": prpaths, "@@LINKFILES@@": linkfiles, "@@ONUM@@": onum, "@@OEXCL@@": oexcl}
    for name in ("r31_record", "r31_archive"):
        filled = ORCH / f"{name}_src_filled.txt"
        filled.write_text(fill((ORCH / f"{name}_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
        run(WRAP_ITEMS, filled, 118, ORCH / f"{name}_wrapped.txt")
    (ORCH / "r31_spec_src.txt").write_text("".join((ORCH / s).read_text(encoding="utf-8") for s in SOURCES), encoding="utf-8")
    run(O / "r31_spec_build.py", ORCH / "r31_spec_src.txt", ORCH / "r31_spec.txt", *FILES)
    record = (ORCH / "r31_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    archive = (ORCH / "r31_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    # The docstring too is filled, then wrapped by the builder's rule, so no figure is filled after a hand wrap.
    (ORCH / "template_doc_filled.txt").write_text(fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
    run(O / "r31_wrap_q.py", "--paras", ORCH / "template_doc_filled.txt", 118, out=ORCH / "template_doc_wrapped.txt")
    mid = (ORCH / "template_doc_wrapped.txt").read_text(encoding="utf-8") + "\n" + (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8")
    mid += 'R31_RECORD = """\n' + record + '"""\n\nR31_ARCHIVE = """\n' + archive + '"""\n'
    template = (ORCH / "template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r31_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r31_spec.txt", ORCH / "pass_r31_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
