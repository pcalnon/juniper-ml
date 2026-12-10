# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 33's pass: fill the record's and the archive section's figures BEFORE wrapping them, wrap both by round
19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r33_wrap_q.py``, build the spec with
``r33_spec_build.py`` (round 32's builder, its docstring's round words moved, its paragraph on that move rewritten
and two slips in it corrected), assemble the template, run round 15's generator, and check the pass. Round 32's
``r32_build_pass.py`` with its paths, its file constants (the ten the spec uses: round 32's nine less the round-25
frozen and round-28 reports-in handoffs, which round 33 leaves, plus the round-30 reports-in, round-31 frozen and
round-32 reports-in handoffs, whose banners it corrects), its names and its comment on its own figures moved to
round 33. Run from the juniper-ml worktree root:
    python3 tmp/phase16-round33/o/r33_build_pass.py <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
"""

import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round33/o")
ORCH = Path("tmp/phase16-round33/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"H_R30RP={D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",
    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    f"H_R31RP={D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",
    f"H_R31F={D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    f"H_R32RP={D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",
]
SOURCES = ("r33_src_h1025.txt", "r33_src_ledger.txt", "r33_src_rest.txt")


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
    # Round 33's own figures (the final facts and lane o's label and fixes) are filled into the sources by
    # r33_fill_facts.py before the final build, as round 32's were, though its comment said by hand (Lane 16P-R33A's
    # NIT 3); any left unfilled stop the build.
    left += sorted(set(tok for tok in text.split("@@")[1::2] if tok and tok.isupper() and f"@@{tok}@@" in text))
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return text


def main():
    prpaths, linkfiles, onum, oexcl = sys.argv[1:5]
    values = {"@@PRPATHS@@": prpaths, "@@LINKFILES@@": linkfiles, "@@ONUM@@": onum, "@@OEXCL@@": oexcl}
    for name in ("r33_record", "r33_archive"):
        filled = ORCH / f"{name}_src_filled.txt"
        filled.write_text(fill((ORCH / f"{name}_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
        run(WRAP_ITEMS, filled, 118, ORCH / f"{name}_wrapped.txt")
    (ORCH / "r33_spec_src.txt").write_text("".join((ORCH / s).read_text(encoding="utf-8") for s in SOURCES), encoding="utf-8")
    run(O / "r33_spec_build.py", ORCH / "r33_spec_src.txt", ORCH / "r33_spec.txt", *FILES)
    record = (ORCH / "r33_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    archive = (ORCH / "r33_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    # The docstring too is filled, then wrapped by the builder's rule, so no figure is filled after a hand wrap.
    (ORCH / "template_doc_filled.txt").write_text(fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
    run(O / "r33_wrap_q.py", "--paras", ORCH / "template_doc_filled.txt", 118, out=ORCH / "template_doc_wrapped.txt")
    mid = (ORCH / "template_doc_wrapped.txt").read_text(encoding="utf-8") + "\n" + (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8")
    mid += 'R33_RECORD = """\n' + record + '"""\n\nR33_ARCHIVE = """\n' + archive + '"""\n'
    template = (ORCH / "template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r33_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r33_spec.txt", ORCH / "pass_r33_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
