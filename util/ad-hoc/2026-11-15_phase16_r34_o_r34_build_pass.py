# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 34's pass: fill the record's and the archive section's figures BEFORE wrapping them, wrap both by round
19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r34_wrap_q.py``, build the spec with
``r34_spec_build.py`` (round 33's builder, its docstring's round words moved and its paragraph on that move
rewritten), assemble the template, run round 15's generator, and check the pass. Round 33's ``r33_build_pass.py``
with its paths, its file constants (the eight the spec uses: round 33's ten less the round-30, round-31 and
round-32 reports-in handoffs, which round 34 leaves, plus the round-33 reports-in handoff, whose banner it
corrects), its names and its comment on its own figures moved to round 34, and its test for a figure left unfilled
made whole: it finds every ``@@NAME@@`` by a pattern, where round 33's read only the odd pieces of the text split
at ``@@``, so that a name after an odd number of other ``@@`` went unseen (Lane 16P-R34A's NIT 21, of the
pre-launch pass's builder, whose ``placeholders()`` read the same way). After the move, the session that writes round
34's pass had it fill and check the joined spec source too, whose three parts ``r34_fill_facts.py`` now fills from
their templates (its moved form is ``orch/pre_hand/r34_build_pass.py.moved.txt``). Run from the juniper-ml worktree
root:
    python3 tmp/phase16-round34/o/r34_build_pass.py <PR paths> <link-checked files> <lane o's scripts> <lane o's excluded>
"""

import re
import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
ORCH = Path("tmp/phase16-round34/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",
    f"H_R31F={D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",
    f"H_R33RP={D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",
]
SOURCES = ("r34_src_h1025.txt", "r34_src_ledger.txt", "r34_src_rest.txt")
# Every unfilled name, whatever stands before it (Lane 16P-R34A's NIT 21).
PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")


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
    # Round 34's own figures (the final facts and lane o's label and fixes) are filled into the sources by
    # r34_fill_facts.py before the final build, as round 33's were; any left unfilled stop the build.
    left += sorted(set(PLACEHOLDER.findall(text)))
    if left:
        sys.exit(f"unfilled placeholders: {left}")
    return text


def main():
    prpaths, linkfiles, onum, oexcl = sys.argv[1:5]
    values = {"@@PRPATHS@@": prpaths, "@@LINKFILES@@": linkfiles, "@@ONUM@@": onum, "@@OEXCL@@": oexcl}
    for name in ("r34_record", "r34_archive"):
        filled = ORCH / f"{name}_src_filled.txt"
        filled.write_text(fill((ORCH / f"{name}_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
        run(WRAP_ITEMS, filled, 118, ORCH / f"{name}_wrapped.txt")
    # The spec's sources are filled too, after ``r34_fill_facts.py`` has filled them from their templates, so that a
    # builder figure there is filled and any name left unfilled stops the build (added after the move).
    (ORCH / "r34_spec_src.txt").write_text(fill("".join((ORCH / s).read_text(encoding="utf-8") for s in SOURCES), values), encoding="utf-8")
    run(O / "r34_spec_build.py", ORCH / "r34_spec_src.txt", ORCH / "r34_spec.txt", *FILES)
    record = (ORCH / "r34_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    archive = (ORCH / "r34_archive_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    # The docstring too is filled, then wrapped by the builder's rule, so no figure is filled after a hand wrap.
    (ORCH / "template_doc_filled.txt").write_text(fill((ORCH / "template_doc_src.txt").read_text(encoding="utf-8"), values), encoding="utf-8")
    run(O / "r34_wrap_q.py", "--paras", ORCH / "template_doc_filled.txt", 118, out=ORCH / "template_doc_wrapped.txt")
    mid = (ORCH / "template_doc_wrapped.txt").read_text(encoding="utf-8") + "\n" + (ORCH / "template_mid_consts.txt").read_text(encoding="utf-8")
    mid += 'R34_RECORD = """\n' + record + '"""\n\nR34_ARCHIVE = """\n' + archive + '"""\n'
    template = (ORCH / "template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r34_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r34_spec.txt", ORCH / "pass_r34_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
