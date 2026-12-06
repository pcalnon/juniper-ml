# Archived 2026-11-09: Phase 16 review, round 32, The orchestrator of round 32 (its report and lane archives with their excludes, the excluded files' comparison by blob and by bytes, two banners' writers' versions, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 32's findings, its citation sweep by phrase class, its building of the round-32 pass and its banners, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r32_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 32's copied tools one round on, as the round-32 reports-in handoff's step 3 asks: the pass builder (its
docstring, ``PASS``, ``FILES``, nine now: round 31's ten less the round-29 reports-in, round-29 frozen and round-30
reports-in handoffs, which round 32 leaves, plus the round-30 frozen and round-31 reports-in handoffs, whose banners it
corrects, and the ``R32_RECORD`` / ``R32_ARCHIVE`` constants), the spec builder's docstring (its round words, its
paragraph on that move, and its account of where a ``GROW`` window stops growing, corrected for Lane 16P-R32A's NIT
13), the builder test (T1 round 31's spec on ``36f40700``'s ten files, T2 round 30's on round 31's ``tree_6312/``, T2b
round 25's, T5 against round 31's builder; ``R29``, which T2 no longer reads, dropped), the gate script (base
``1067347f``, the replay copy ``pass_r32.py``, the OVER filter on round 32's report archive) and the fill tool's
docstring. Round 31's ``r31_move_tools.py`` with its moves rewritten for round 32, written whole by the session that
writes round 32's pass (its copied form is ``tmp/phase16-round32/orch/pre_hand/r32_move_tools.py.txt``); round 31's
form also moved lane ``o``'s archive tool's docstring, which the session that ran round 32 had already moved by hand,
so that entry is dropped. Each old text must occur exactly once in its file, in order, or nothing is written. The
pass is named by its creation date, 2026-11-09. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round32/o/r32_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round32/o")
D = "prompts/thread-handoff_automated-prompts"

OLD_FILES = (
    'FILES = [\n'
    '    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",\n'
    '    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",\n'
    '    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",\n'
    '    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",\n'
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R25F={D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",\n'
    '    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n'
    '    f"H_R29RP={D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n'
    '    f"H_R29F={D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",\n'
    '    f"H_R30RP={D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",\n'
    ']'
)
NEW_FILES = (
    'FILES = [\n'
    '    "LEDGER=notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md",\n'
    '    f"H_1025={D}/HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md",\n'
    '    "PR_DRAFT=reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md",\n'
    '    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",\n'
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R25F={D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",\n'
    '    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n'
    '    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    f"H_R31RP={D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",\n'
    ']'
)

MOVES = [
    # the pass builder
    ("r32_build_pass.py",
     '"""Build round 31\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by round\n'
     "19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r32_wrap_q.py``, build the spec with\n"
     "``r32_spec_build.py`` (round 30's builder, its docstring's round words moved and its paragraph on that move\n"
     "rewritten), assemble the template, run round 15's generator, and check the pass. Round 30's ``r30_build_pass.py`` with\n"
     "its paths, its file constants (the ten the spec uses: round 30's seven plus the parent, whose O13 and C6 round 31\n"
     "extends, and the round-29 frozen and round-30 reports-in handoffs, whose banners it corrects) and its names moved to\n"
     "round 31. Run from the juniper-ml worktree root:\n",
     '"""Build round 32\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by round\n'
     "19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r32_wrap_q.py``, build the spec with\n"
     "``r32_spec_build.py`` (round 31's builder, its docstring's round words moved, its paragraph on that move rewritten\n"
     "and its account of where a window stops growing corrected), assemble the template, run round 15's generator, and\n"
     "check the pass. Round 31's ``r31_build_pass.py`` with its paths, its file constants (the nine the spec uses: round\n"
     "31's ten less the round-29 reports-in, round-29 frozen and round-30 reports-in handoffs, which round 32 leaves, plus\n"
     "the round-30 frozen and round-31 reports-in handoffs, whose banners it corrects) and its names moved to round 32.\n"
     "Run from the juniper-ml worktree root:\n"),
    ("r32_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-09_phase16_ledger_round32_corrections.py")'),
    ("r32_build_pass.py", OLD_FILES, NEW_FILES),
    ("r32_build_pass.py", "# Round 31's own figures", "# Round 32's own figures"),
    ("r32_build_pass.py", "mid += 'R31_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR31_ARCHIVE = \"\"\"\\n'", "mid += 'R32_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR32_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r32_spec_build.py", '"""Build round 31\'s spec for', '"""Build round 32\'s spec for'),
    ("r32_spec_build.py",
     "Round 31's builder is round 30's, its docstring's round words moved to round 31 and this paragraph rewritten, as round\n"
     "30's was round 29's and each round's from 27 to 29 its predecessor's; round 27's paragraph had corrected round 26's\n"
     "\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 30's, which is that of rounds 26 to 29.",
     "Round 32's builder is round 31's, its docstring's round words moved to round 32, this paragraph rewritten and its\n"
     "account of where a ``GROW`` window stops growing corrected (Lane 16P-R32A's NIT 13): the next block that limits it is\n"
     "the next ``GROW``, ``WIN`` or ``SUBLINES`` block in the same file, an ``EXACT`` block being no limit, and a line\n"
     "indented deeper than ``rest`` stops it too, as the code has done since round 21. Each round's builder from 27 to 31\n"
     "was its predecessor's, its round words moved and its paragraph rewritten; round 27's paragraph had corrected round\n"
     "26's \"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 31's, which is that of rounds 26 to 30."),
    ("r32_spec_build.py",
     "  ``width``, the window takes the file's next line, if it has the ``rest`` prefix, has text after it, opens no list\n"
     "  item, heading, table row, quote, code fence or HTML start, and lies before the next block's first line in the\n"
     "  same file (or at or before the optional maximum end line). If a\n"
     "  continuation line would open a block, the wrap is retried 1 to 10 characters narrower. It is emitted as an EXACT\n",
     "  ``width``, the window takes the file's next line, if it has the ``rest`` prefix and no deeper indent, has text\n"
     "  after it, opens no list item, heading, table row, quote, code fence or HTML start, and lies before the first line\n"
     "  of the next ``GROW``, ``WIN`` or ``SUBLINES`` block in the same file, an ``EXACT`` block being no limit (or at or\n"
     "  before the optional maximum end line). If a continuation line would open a block, the wrap is retried 1 to 10\n"
     "  characters narrower. It is emitted as an EXACT\n"),
    # the builder test
    ("r32_test_builder.py",
     '"""Test round 31\'s spec builder before use (the round-31 reports-in handoff\'s step 3), against round 30\'s, 29\'s, 25\'s\n'
     "and 22's. Round 30's test moved one round on: T1 rebuilds round 30's spec, T2 round 29's, and T2b keeps round 25's\n"
     "spec, because it is the only spec with a ``max end`` window (none of rounds 26 to 30 printed one); T5 compares against\n"
     "round 30's builder.",
     '"""Test round 32\'s spec builder before use (the round-32 reports-in handoff\'s step 3), against round 31\'s, 30\'s, 25\'s\n'
     "and 22's. Round 31's test moved one round on: T1 rebuilds round 31's spec, T2 round 30's, and T2b keeps round 25's\n"
     "spec, because it is the only spec with a ``max end`` window (none of rounds 26 to 31 printed one); T5 compares against\n"
     "round 31's builder."),
    ("r32_test_builder.py",
     "- T1, regression: run on round 30's own source spec (``tmp/phase16-round30/orch/r30_spec_src.txt``) with its 7 files\n"
     "  as they were at ``63129d40`` (extracted to ``tmp/phase16-round32/orch/tree_6312/``), it must write round 30's spec\n"
     "  byte for byte, and every window's stop it prints must be the one round 30's own build printed\n"
     "  (``tmp/phase16-round30/orch/r30_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 29's source spec with its 8 files at ``2c433c1b`` (round 30's\n"
     "  ``tmp/phase16-round30/orch/tree_2c43/``), it must write round 29's spec byte for byte, every stop the one round\n"
     "  29's build printed (``tmp/phase16-round29/orch/r29_build_stdout.txt``).",
     "- T1, regression: run on round 31's own source spec (``tmp/phase16-round31/orch/r31_spec_src.txt``) with its 10 files\n"
     "  as they were at ``36f40700`` (extracted to ``tmp/phase16-round32/orch/tree_36f4/``), it must write round 31's spec\n"
     "  byte for byte, and every window's stop it prints must be the one round 31's own build printed\n"
     "  (``tmp/phase16-round31/orch/r31_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 30's source spec with its 7 files at ``63129d40`` (round 31's\n"
     "  ``tmp/phase16-round31/orch/tree_6312/``), it must write round 30's spec byte for byte, every stop the one round\n"
     "  30's build printed (``tmp/phase16-round30/orch/r30_build_stdout.txt``)."),
    ("r32_test_builder.py", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 30's,", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 31's,"),
    ("r32_test_builder.py", 'R29 = Path("tmp/phase16-round29")\nR30 = Path("tmp/phase16-round30")\n', 'R30 = Path("tmp/phase16-round30")\nR31 = Path("tmp/phase16-round31")\n'),
    ("r32_test_builder.py", '    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n)\n\n\ndef load',
     '    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n)\n# Round 31\'s ten: the five common files, and five handoffs.\n'
     + 'FILES31 = dict(\n    COMMON,\n    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",\n'
     + '    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n'
     + '    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n'
     + '    H_R29F=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",\n'
     + '    H_R30RP=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",\n)\n\n\ndef load'),
    ("r32_test_builder.py", 'new = load(BUILDER, "b31")', 'new = load(BUILDER, "b32")'),
    ("r32_test_builder.py", '    fails += regression("T1", 30, R30, scratch / "tree_6312", FILES30, scratch)\n    fails += regression("T2", 29, R29, R30 / "orch/tree_2c43", FILES29, scratch)',
     '    fails += regression("T1", 31, R31, scratch / "tree_36f4", FILES31, scratch)\n    fails += regression("T2", 30, R30, R31 / "orch/tree_6312", FILES30, scratch)'),
    ("r32_test_builder.py", '    for name, mod in (("round 31", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 32", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r32_test_builder.py", 'fails += (not ok) if name == "round 31" else', 'fails += (not ok) if name == "round 32" else'),
    ("r32_test_builder.py", '    for name, mod in (("round 31", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 32", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r32_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 31" else', 'fails += (bad or len(out) < 2) if name == "round 32" else'),
    ("r32_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R30 / "o/r30_spec_build.py")\n    print(f"T5 round 31\'s builder\'s code equals round 30\'s',
     '    equal = code_tree(BUILDER) == code_tree(R31 / "o/r31_spec_build.py")\n    print(f"T5 round 32\'s builder\'s code equals round 31\'s'),
    # the gate script
    ("r32_rebuild_and_gate.bash", "# Round 31 (orchestrator): restore the pass's 10 files from 36f40700, rebuild with the measured figures, reapply,\n# replay on 36f40700's files, and rerun the fast gates. Round 30's r30_rebuild_and_gate.bash moved one round on: its",
     "# Round 32 (orchestrator): restore the pass's 9 files from 1067347f, rebuild with the measured figures, reapply,\n# replay on 1067347f's files, and rerun the fast gates. Round 31's r31_rebuild_and_gate.bash moved one round on: its"),
    ("r32_rebuild_and_gate.bash", "BASE=36f40700", "BASE=1067347f"),
    ("r32_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py", "P=util/ad-hoc/2026-11-09_phase16_ledger_round32_corrections.py"),
    ("r32_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r31.py"', 'cp "$P" "$RP/pass_r32.py"'),
    ("r32_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r31.py > ../r32_replay_run.txt 2>&1 && ! python3 -B pass_r31.py >', '(cd "$RP" && python3 -B pass_r32.py > ../r32_replay_run.txt 2>&1 && ! python3 -B pass_r32.py >'),
    ("r32_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round31.md"', 'grep -v "validator_reports_phase16_port_round32.md"'),
    # the fill tool
    ("r32_fill_facts.py", '"""Fill round 31\'s own figures', '"""Fill round 32\'s own figures'),
]


def main():
    check = "--check" in sys.argv[1:]
    texts = {}
    for name, _old, _new in MOVES:
        texts.setdefault(name, (O / name).read_text(encoding="utf-8"))
    for k, (name, old, new) in enumerate(MOVES):
        n = texts[name].count(old)
        if n != 1:
            sys.exit(f"move {k} ({name}): old text occurs {n} times: {old[:80]!r}")
        texts[name] = texts[name].replace(old, new, 1)
    over = [(name, i + 1, len(ln)) for name, text in texts.items() for i, ln in enumerate(text.splitlines()) if len(ln) > 512]
    if over:
        sys.exit(f"lines over 512 after the moves: {over}")
    if check:
        print(f"all {len(MOVES)} moves match once, in order, in {len(texts)} files")
        return
    for name, text in texts.items():
        (O / name).write_text(text, encoding="utf-8")
    print(f"moved {len(MOVES)} texts in {len(texts)} files: {', '.join(sorted(texts))}")


if __name__ == "__main__":
    main()
