# Archived 2026-11-08: Phase 16 review, round 31, The orchestrator of round 31 (its report and lane archives with their excludes, the excluded files' byte comparison, the primaries' reflogs and the sessions' activity in the windows of their moves, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 31's findings, its citation sweep by phrase class, its building of the round-31 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r31_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 31's copied tools one round on, as the round-31 reports-in handoff's step 3 asks: the pass builder (its
docstring, ``PASS``, ``FILES`` with the parent, whose O13 and C6 round 31 extends, and the round-29 frozen and
round-30 reports-in handoffs, whose banners it corrects, and the ``R31_RECORD`` / ``R31_ARCHIVE`` constants), the spec
builder's docstring, the builder test (T1 round 30's spec on ``63129d40``'s seven files, T2 round 29's on round 30's
``tree_2c43/``, T2b round 25's, T5 against round 30's builder; ``R28``, which T2 no longer reads, dropped), the gate
script (base ``36f40700``, the replay copy ``pass_r31.py``, the OVER filter on round 31's report archive), the fill
tool's docstring and lane ``o``'s archive tool's docstring. Round 30's ``r30_move_tools.py`` with its moves rewritten
for round 31. Each old text must occur exactly once in its file, or nothing is written. The pass is named by its
creation date, 2026-11-08. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round31/o/r31_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round31/o")
D = "prompts/thread-handoff_automated-prompts"

MOVES = [
    # the pass builder
    ("r31_build_pass.py", '"""Build round 30\'s pass:', '"""Build round 31\'s pass:'),
    ("r31_build_pass.py", "``r31_spec_build.py`` (round 29's builder,", "``r31_spec_build.py`` (round 30's builder,"),
    ("r31_build_pass.py", "Round 29's ``r29_build_pass.py`` with\nits paths, its file constants (the seven the spec uses: round 29's eight without the parent and the round-27\nreports-in handoff, which round 30 leaves, plus the round-29 reports-in handoff, whose banner it extends), its sources\n(the parent's dropped) and its names moved to round 30.",
     "Round 30's ``r30_build_pass.py`` with\nits paths, its file constants (the ten the spec uses: round 30's seven plus the parent, whose O13 and C6 round 31\nextends, and the round-29 frozen and round-30 reports-in handoffs, whose banners it corrects) and its names moved to\nround 31."),
    ("r31_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py")'),
    ("r31_build_pass.py", '    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",\n',
     '    "ARCHIVE_RUNS=reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md",\n    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'),
    ("r31_build_pass.py", '    f"H_R29RP={D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n]',
     '    f"H_R29RP={D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n    f"H_R29F={D}/HANDOFF_2026-11-07_canopy-phase16-round29-frozen-round30-next.md",\n    f"H_R30RP={D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",\n]'),
    ("r31_build_pass.py", "# Round 30's own figures", "# Round 31's own figures"),
    ("r31_build_pass.py", "mid += 'R30_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR30_ARCHIVE = \"\"\"\\n'", "mid += 'R31_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR31_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r31_spec_build.py", '"""Build round 30\'s spec for', '"""Build round 31\'s spec for'),
    ("r31_spec_build.py", "Round 30's builder is round 29's, its docstring's round words moved to round 30 and this paragraph rewritten, as round\n29's was round 28's, round 28's round 27's and round 27's round 26's; round 27's paragraph had corrected round 26's\n\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 29's, which is that of rounds 26 to 28.",
     "Round 31's builder is round 30's, its docstring's round words moved to round 31 and this paragraph rewritten, as round\n30's was round 29's and each round's from 27 to 29 its predecessor's; round 27's paragraph had corrected round 26's\n\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 30's, which is that of rounds 26 to 29."),
    # the builder test
    ("r31_test_builder.py", '"""Test round 30\'s spec builder before use (the round-30 reports-in handoff\'s step 3), against round 29\'s, 28\'s, 25\'s\nand 22\'s. Round 29\'s test moved one round on: T1 rebuilds round 29\'s spec, T2 round 28\'s, and T2b keeps round 25\'s\nspec, because it is the only spec with a ``max end`` window (none of rounds 26 to 29 printed one); T5 compares against\nround 29\'s builder.',
     '"""Test round 31\'s spec builder before use (the round-31 reports-in handoff\'s step 3), against round 30\'s, 29\'s, 25\'s\nand 22\'s. Round 30\'s test moved one round on: T1 rebuilds round 30\'s spec, T2 round 29\'s, and T2b keeps round 25\'s\nspec, because it is the only spec with a ``max end`` window (none of rounds 26 to 30 printed one); T5 compares against\nround 30\'s builder.'),
    ("r31_test_builder.py", "- T1, regression: run on round 29's own source spec (``tmp/phase16-round29/orch/r29_spec_src.txt``) with its 8 files\n  as they were at ``2c433c1b`` (extracted to ``tmp/phase16-round31/orch/tree_2c43/``), it must write round 29's spec\n  byte for byte, and every window's stop it prints must be the one round 29's own build printed\n  (``tmp/phase16-round29/orch/r29_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 28's source spec with its 9 files at ``c5e1a1bb`` (round 29's\n  ``tmp/phase16-round29/orch/tree_c5e1/``), it must write round 28's spec byte for byte, every stop the one round\n  28's build printed (``tmp/phase16-round28/orch/r28_build_stdout.txt``).",
     "- T1, regression: run on round 30's own source spec (``tmp/phase16-round30/orch/r30_spec_src.txt``) with its 7 files\n  as they were at ``63129d40`` (extracted to ``tmp/phase16-round31/orch/tree_6312/``), it must write round 30's spec\n  byte for byte, and every window's stop it prints must be the one round 30's own build printed\n  (``tmp/phase16-round30/orch/r30_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 29's source spec with its 8 files at ``2c433c1b`` (round 30's\n  ``tmp/phase16-round30/orch/tree_2c43/``), it must write round 29's spec byte for byte, every stop the one round\n  29's build printed (``tmp/phase16-round29/orch/r29_build_stdout.txt``)."),
    ("r31_test_builder.py", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 29's,", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 30's,"),
    ("r31_test_builder.py", 'R28 = Path("tmp/phase16-round28")\nR29 = Path("tmp/phase16-round29")\n', 'R29 = Path("tmp/phase16-round29")\nR30 = Path("tmp/phase16-round30")\n'),
    ("r31_test_builder.py", '    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n)\n\n\ndef load',
     '    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n)\n# Round 30\'s seven: the four common files but the parent, and three handoffs.\n'
     + 'FILES30 = dict(\n    {c: p for c, p in COMMON.items() if c != "H_PARENT"},\n    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",\n    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n    H_R29RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n)\n\n\ndef load'),
    ("r31_test_builder.py", 'new = load(BUILDER, "b30")', 'new = load(BUILDER, "b31")'),
    ("r31_test_builder.py", '    fails += regression("T1", 29, R29, scratch / "tree_2c43", FILES29, scratch)\n    fails += regression("T2", 28, R28, R29 / "orch/tree_c5e1", FILES28, scratch)',
     '    fails += regression("T1", 30, R30, scratch / "tree_6312", FILES30, scratch)\n    fails += regression("T2", 29, R29, R30 / "orch/tree_2c43", FILES29, scratch)'),
    ("r31_test_builder.py", '    for name, mod in (("round 30", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 31", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r31_test_builder.py", 'fails += (not ok) if name == "round 30" else', 'fails += (not ok) if name == "round 31" else'),
    ("r31_test_builder.py", '    for name, mod in (("round 30", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 31", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r31_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 30" else', 'fails += (bad or len(out) < 2) if name == "round 31" else'),
    ("r31_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R29 / "o/r29_spec_build.py")\n    print(f"T5 round 30\'s builder\'s code equals round 29\'s',
     '    equal = code_tree(BUILDER) == code_tree(R30 / "o/r30_spec_build.py")\n    print(f"T5 round 31\'s builder\'s code equals round 30\'s'),
    # the gate script
    ("r31_rebuild_and_gate.bash", "# Round 30 (orchestrator): restore the pass's 7 files from 63129d40, rebuild with the measured figures, reapply,\n# replay on 63129d40's files, and rerun the fast gates. Round 29's r29_rebuild_and_gate.bash moved one round on: its",
     "# Round 31 (orchestrator): restore the pass's 10 files from 36f40700, rebuild with the measured figures, reapply,\n# replay on 36f40700's files, and rerun the fast gates. Round 30's r30_rebuild_and_gate.bash moved one round on: its"),
    ("r31_rebuild_and_gate.bash", "BASE=63129d40", "BASE=36f40700"),
    ("r31_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py", "P=util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py"),
    ("r31_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r30.py"', 'cp "$P" "$RP/pass_r31.py"'),
    ("r31_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r30.py > ../r31_replay_run.txt 2>&1 && ! python3 -B pass_r30.py >', '(cd "$RP" && python3 -B pass_r31.py > ../r31_replay_run.txt 2>&1 && ! python3 -B pass_r31.py >'),
    ("r31_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round30.md"', 'grep -v "validator_reports_phase16_port_round31.md"'),
    # the fill tool and lane o's archive tool
    ("r31_fill_facts.py", '"""Fill round 30\'s own figures', '"""Fill round 31\'s own figures'),
    ("r31_archive_o.py", '"""Run round 30\'s lane-``o`` archive', '"""Run round 31\'s lane-``o`` archive'),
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
    if check:
        print(f"all {len(MOVES)} moves match once, in order, in {len(texts)} files")
        return
    for name, text in texts.items():
        (O / name).write_text(text, encoding="utf-8")
    print(f"moved {len(MOVES)} texts in {len(texts)} files: {', '.join(sorted(texts))}")


if __name__ == "__main__":
    main()
