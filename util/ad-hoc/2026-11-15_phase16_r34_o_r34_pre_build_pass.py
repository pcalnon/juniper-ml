# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_pre_build_pass.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Build round 34's pre-launch pass: fill the record's, the docstring's and the spec sources' figures BEFORE anything
is wrapped, wrap the record by round 19's ``r19_wrap_items.py`` and the docstring by ``r34_wrap_q.py``, build the spec
with ``r34_spec_build.py`` (round 33's builder, unmoved; ``r34_pre_test_builder.py`` checked it first), assemble the
template, run round 15's generator, and check the pass.

Round 33's ``r33_build_pass.py`` cut down to what a pass with no lane archive needs, and with the fill folded in, so
that no figure is filled by a separate step or by hand: there is a record but no archive section, four file
constants (the ledger, h1025, the PR body draft and the parent), and one values file whose keys, with the two the
gate script measures (``PRPATHS`` and ``LINKFILES``), must each occur in at least one source and leave no
``@@NAME@@`` behind. The copied round tools (``r34_build_pass.py``, ``r34_fill_facts.py``, ``r34_fill_json.py``) are
left as the copy tool wrote them, for the session that moves them for round 34's own pass. Run from the juniper-ml
worktree root:
    python3 -B tmp/phase16-round34/o/r34_pre_build_pass.py <values.json> <PR paths> <link-checked files>

Reads, in ``tmp/phase16-round34/orch/``: ``r34_pre_record_part{1,2}.txt``, ``r34_pre_doc_src.txt``,
``r34_pre_src_{h1025,ledger,rest}.txt``, ``r34_pre_template_{head,mid_consts,tail}.txt``. Writes there the filled
copies (``*_filled.txt``), the wrapped record and docstring, the spec source and the spec, and the template; and the
pass itself.

Edited after the pre-launch pass was frozen, by the session that writes round 34's pass, in ``placeholders()`` only:
it read the odd pieces of the text split at ``@@``, so a name after an odd number of other ``@@`` went unseen, and it
now finds every ``@@NAME@@`` by a pattern (Lane 16P-R34A's NIT 21). On the pre-launch pass's filled texts both forms
find none, so no build of that pass changes; the form that built it is
``tmp/phase16-round34/orch/pre_hand/r34_pre_build_pass.py.as_run.txt``.
"""

import json
import re
import subprocess  # nosec B404 - runs repository scripts with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
ORCH = Path("tmp/phase16-round34/orch")
WRAP_ITEMS = Path("tmp/phase16-round19/o/r19_wrap_items.py")
GEN = Path("util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py")
PASS = Path("util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py")
D = "prompts/thread-handoff_automated-prompts"
FILES = [
    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",
    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",
    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",
    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",
]
SOURCES = ("r34_pre_src_h1025", "r34_pre_src_ledger", "r34_pre_src_rest")
RECORD_CONST = "R34_PRE_RECORD"


def run(*argv, out=None):
    print("+", " ".join(str(a) for a in argv) + (f" > {out}" if out else ""))
    r = subprocess.run([sys.executable, *map(str, argv)], check=False, capture_output=bool(out), text=True)  # nosec B603 - fixed argv, no shell
    if r.returncode:
        sys.exit(f"exit {r.returncode}: {r.stderr if out else ''}")
    if out:
        Path(out).write_text(r.stdout, encoding="utf-8")
        print(r.stderr.strip())


def placeholders(text):
    return sorted(set(re.findall(r"@@([A-Z][A-Z0-9_]*)@@", text)))


def main():
    values_path, prpaths, linkfiles = sys.argv[1:4]
    values = json.loads(Path(values_path).read_text(encoding="utf-8"))
    for key in ("PRPATHS", "LINKFILES"):
        if key in values:
            sys.exit(f"{values_path} must not set {key}: the gate script measures it")
    values = dict(values, PRPATHS=prpaths, LINKFILES=linkfiles)
    record_tmpl = "".join((ORCH / f"r34_pre_record_part{n}.txt").read_text(encoding="utf-8") for n in (1, 2))
    (ORCH / "r34_pre_record_src_tmpl.txt").write_text(record_tmpl, encoding="utf-8")
    texts = {"r34_pre_record_src": record_tmpl, "r34_pre_doc_src": (ORCH / "r34_pre_doc_src.txt").read_text(encoding="utf-8")}
    for name in SOURCES:
        texts[name] = (ORCH / f"{name}.txt").read_text(encoding="utf-8")
    used = set()
    for name, text in texts.items():
        for key, val in values.items():
            if f"@@{key}@@" in text:
                used.add(key)
                text = text.replace(f"@@{key}@@", val)
        left = placeholders(text)
        if left:
            sys.exit(f"{name}: unfilled placeholders: {left}")
        (ORCH / f"{name}_filled.txt").write_text(text, encoding="utf-8")
    unused = sorted(set(values) - used)
    if unused:
        sys.exit(f"keys in no source: {unused}")
    print(f"filled {len(used)} keys: {sorted(used)}")
    run(WRAP_ITEMS, ORCH / "r34_pre_record_src_filled.txt", 118, ORCH / "r34_pre_record_wrapped.txt")
    (ORCH / "r34_pre_spec_src.txt").write_text("".join((ORCH / f"{name}_filled.txt").read_text(encoding="utf-8") for name in SOURCES), encoding="utf-8")
    run(O / "r34_spec_build.py", ORCH / "r34_pre_spec_src.txt", ORCH / "r34_pre_spec.txt", *FILES)
    record = (ORCH / "r34_pre_record_wrapped.txt").read_text(encoding="utf-8").rstrip("\n")
    # The docstring too is filled, then wrapped by the builder's rule, so no figure is filled after a hand wrap.
    run(O / "r34_wrap_q.py", "--paras", ORCH / "r34_pre_doc_src_filled.txt", 118, out=ORCH / "r34_pre_doc_wrapped.txt")
    mid = (ORCH / "r34_pre_doc_wrapped.txt").read_text(encoding="utf-8") + "\n" + (ORCH / "r34_pre_template_mid_consts.txt").read_text(encoding="utf-8")
    mid += RECORD_CONST + ' = """\n' + record + '"""\n'
    template = (ORCH / "r34_pre_template_head.txt").read_text(encoding="utf-8") + mid + "\n" + (ORCH / "r34_pre_template_tail.txt").read_text(encoding="utf-8")
    (ORCH / "pass_r34_pre_template.py.txt").write_text(template, encoding="utf-8")
    run(GEN, ORCH / "r34_pre_spec.txt", ORCH / "pass_r34_pre_template.py.txt", PASS, *FILES)
    run(PASS, "--check")


if __name__ == "__main__":
    main()
