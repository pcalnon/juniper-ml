# Archived 2026-11-08: Phase 16 review, round 30, The orchestrator of round 30 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 30's findings and of which round-29 tools ran, the primaries' reflogs, the open PRs' paths and #2360's conflicts with main, its tools moved one round on with the banner tool's fix, its citation sweep, its short-line check, its building of the round-30 pass, and its hand archive of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r30_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 30's copied tools one round on, as the round-30 reports-in handoff's step 2 lists them: the pass builder
(its docstring, ``PASS``, ``FILES`` without the parent and the round-27 reports-in handoff and with the round-29
reports-in handoff, whose banner round 30 extends, ``SOURCES`` without the parent's, and the ``R30_RECORD`` /
``R30_ARCHIVE`` constants), the spec builder's docstring, the builder test (T1 round 29's spec on ``2c433c1b``'s eight
files, T2 round 28's on round 29's ``tree_c5e1/``, T2b round 25's, T5 against round 29's builder; ``R27``, which T2
no longer reads, dropped), the gate script (base ``63129d40``, the replay copy ``pass_r30.py``, the OVER filter on
round 30's report archive), the fill tool's docstring, and the banner tool's trailing-blank-line drop (Lane
16P-R30A's NIT 2). Round 29's ``r29_move_tools.py`` with its moves rewritten for round 30. Each old text must occur
exactly once in its file, or nothing is written. The pass is named by its creation date, 2026-11-08. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round30/o/r30_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round30/o")
D = "prompts/thread-handoff_automated-prompts"

MOVES = [
    # the pass builder
    ("r30_build_pass.py", '"""Build round 29\'s pass:', '"""Build round 30\'s pass:'),
    ("r30_build_pass.py", "``r30_spec_build.py`` (round 28's builder,", "``r30_spec_build.py`` (round 29's builder,"),
    ("r30_build_pass.py", "Round 28's ``r28_build_pass.py`` with\nits paths, its file constants (the eight the spec uses: round 28's nine without the round-25 and round-26 reports-in\nhandoffs, whose banners round 29 leaves, plus the round-28 reports-in handoff, whose banner it corrects; cut by hand\nafter ``r30_move_tools.py``) and its names moved to round 29.",
     "Round 29's ``r29_build_pass.py`` with\nits paths, its file constants (the seven the spec uses: round 29's eight without the parent and the round-27\nreports-in handoff, which round 30 leaves, plus the round-29 reports-in handoff, whose banner it extends), its sources\n(the parent's dropped) and its names moved to round 30."),
    ("r30_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py")'),
    ("r30_build_pass.py", '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n', ""),
    ("r30_build_pass.py", '    f"H_R27RP={D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n]',
     '    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n    f"H_R29RP={D}/HANDOFF_2026-11-06_canopy-phase16-round29-reports-in-pass-next.md",\n]'),
    ("r30_build_pass.py", 'SOURCES = ("r30_src_h1025.txt", "r30_src_ledger.txt", "r30_src_parent.txt", "r30_src_rest.txt")', 'SOURCES = ("r30_src_h1025.txt", "r30_src_ledger.txt", "r30_src_rest.txt")'),
    ("r30_build_pass.py", "# Round 29's own figures", "# Round 30's own figures"),
    ("r30_build_pass.py", "mid += 'R29_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR29_ARCHIVE = \"\"\"\\n'", "mid += 'R30_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR30_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r30_spec_build.py", '"""Build round 29\'s spec for', '"""Build round 30\'s spec for'),
    ("r30_spec_build.py", "Round 29's builder is round 28's, its docstring's round words moved to round 29 and this paragraph rewritten, as round\n28's was round 27's and round 27's round 26's; round 27's paragraph had corrected round 26's \"and nothing else\" (Lane\n16P-R27A's NIT 8). The code is round 28's, which is round 27's and round 26's.",
     "Round 30's builder is round 29's, its docstring's round words moved to round 30 and this paragraph rewritten, as round\n29's was round 28's, round 28's round 27's and round 27's round 26's; round 27's paragraph had corrected round 26's\n\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 29's, which is that of rounds 26 to 28."),
    # the builder test
    ("r30_test_builder.py", '"""Test round 29\'s spec builder before use (the round-29 reports-in handoff\'s step 4), against round 28\'s, 27\'s, 25\'s\nand 22\'s. Round 28\'s test moved one round on: T1 rebuilds round 28\'s spec, T2 round 27\'s, and T2b keeps round 25\'s\nspec, because it is the only spec with a ``max end`` window (none of rounds 26 to 28 printed one); T5 compares against\nround 28\'s builder.',
     '"""Test round 30\'s spec builder before use (the round-30 reports-in handoff\'s step 3), against round 29\'s, 28\'s, 25\'s\nand 22\'s. Round 29\'s test moved one round on: T1 rebuilds round 29\'s spec, T2 round 28\'s, and T2b keeps round 25\'s\nspec, because it is the only spec with a ``max end`` window (none of rounds 26 to 29 printed one); T5 compares against\nround 29\'s builder.'),
    ("r30_test_builder.py", "- T1, regression: run on round 28's own source spec (``tmp/phase16-round28/orch/r28_spec_src.txt``) with its 9 files\n  as they were at ``c5e1a1bb`` (extracted to ``tmp/phase16-round30/orch/tree_c5e1/``), it must write round 28's spec\n  byte for byte, and every window's stop it prints must be the one round 28's own build printed\n  (``tmp/phase16-round28/orch/r28_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 27's source spec with its 8 files at ``bec1f529`` (round 28's\n  ``tmp/phase16-round28/orch/tree_bec1/``), it must write round 27's spec byte for byte, every stop the one round\n  27's build printed (``tmp/phase16-round27/orch/r27_build_stdout.txt``).",
     "- T1, regression: run on round 29's own source spec (``tmp/phase16-round29/orch/r29_spec_src.txt``) with its 8 files\n  as they were at ``2c433c1b`` (extracted to ``tmp/phase16-round30/orch/tree_2c43/``), it must write round 29's spec\n  byte for byte, and every window's stop it prints must be the one round 29's own build printed\n  (``tmp/phase16-round29/orch/r29_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 28's source spec with its 9 files at ``c5e1a1bb`` (round 29's\n  ``tmp/phase16-round29/orch/tree_c5e1/``), it must write round 28's spec byte for byte, every stop the one round\n  28's build printed (``tmp/phase16-round28/orch/r28_build_stdout.txt``)."),
    ("r30_test_builder.py", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 28's,", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 29's,"),
    ("r30_test_builder.py", 'R27 = Path("tmp/phase16-round27")\nR28 = Path("tmp/phase16-round28")\n', 'R28 = Path("tmp/phase16-round28")\nR29 = Path("tmp/phase16-round29")\n'),
    ("r30_test_builder.py", '    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n)\n\n\ndef load',
     '    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n)\nFILES29 = dict(\n    COMMON,\n    H_R25F=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md",\n    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n    H_R28RP=f"{D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n)\n\n\ndef load'),
    ("r30_test_builder.py", 'new = load(BUILDER, "b29")', 'new = load(BUILDER, "b30")'),
    ("r30_test_builder.py", '    fails += regression("T1", 28, R28, scratch / "tree_c5e1", FILES28, scratch)\n    fails += regression("T2", 27, R27, R28 / "orch/tree_bec1", FILES27, scratch)',
     '    fails += regression("T1", 29, R29, scratch / "tree_2c43", FILES29, scratch)\n    fails += regression("T2", 28, R28, R29 / "orch/tree_c5e1", FILES28, scratch)'),
    ("r30_test_builder.py", '    for name, mod in (("round 29", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 30", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r30_test_builder.py", 'fails += (not ok) if name == "round 29" else', 'fails += (not ok) if name == "round 30" else'),
    ("r30_test_builder.py", '    for name, mod in (("round 29", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 30", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r30_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 29" else', 'fails += (bad or len(out) < 2) if name == "round 30" else'),
    ("r30_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R28 / "o/r28_spec_build.py")\n    print(f"T5 round 29\'s builder\'s code equals round 28\'s',
     '    equal = code_tree(BUILDER) == code_tree(R29 / "o/r29_spec_build.py")\n    print(f"T5 round 30\'s builder\'s code equals round 29\'s'),
    # the gate script
    ("r30_rebuild_and_gate.bash", "# Round 29 (orchestrator): restore the pass's 8 files from 2c433c1b, rebuild with the measured figures, reapply,\n# replay on 2c433c1b's files, and rerun the fast gates. Round 28's r28_rebuild_and_gate.bash moved one round on: its",
     "# Round 30 (orchestrator): restore the pass's 7 files from 63129d40, rebuild with the measured figures, reapply,\n# replay on 63129d40's files, and rerun the fast gates. Round 29's r29_rebuild_and_gate.bash moved one round on: its"),
    ("r30_rebuild_and_gate.bash", "BASE=2c433c1b", "BASE=63129d40"),
    ("r30_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py", "P=util/ad-hoc/2026-11-08_phase16_ledger_round30_corrections.py"),
    ("r30_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r29.py"', 'cp "$P" "$RP/pass_r30.py"'),
    ("r30_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r29.py > ../r30_replay_run.txt 2>&1 && ! python3 -B pass_r29.py >', '(cd "$RP" && python3 -B pass_r30.py > ../r30_replay_run.txt 2>&1 && ! python3 -B pass_r30.py >'),
    ("r30_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round29.md"', 'grep -v "validator_reports_phase16_port_round30.md"'),
    # the fill tool
    ("r30_fill_facts.py", '"""Fill round 29\'s own figures', '"""Fill round 30\'s own figures'),
    # the banner tool: keep a replacement's trailing blank line (Lane 16P-R30A's NIT 2)
    ("r30_replace_lines.py", '    new = repl.read_text(encoding="utf-8").rstrip("\\n").split("\\n")\n',
     '    text = repl.read_text(encoding="utf-8")\n    # Round 30: drop only the file\'s own last newline, so that a replacement ending in a blank line keeps it, where\n    # round 29\'s ``.rstrip("\\n")`` dropped r29rp\'s banner\'s (Lane 16P-R30A\'s NIT 2).\n    new = (text[:-1] if text.endswith("\\n") else text).split("\\n")\n'),
]


def main():
    check = "--check" in sys.argv[1:]
    texts = {}
    for name, old, _new in MOVES:
        texts.setdefault(name, (O / name).read_text(encoding="utf-8"))
    for k, (name, old, new) in enumerate(MOVES):
        n = texts[name].count(old)
        if n != 1:
            sys.exit(f"move {k} ({name}): expected one match, found {n}: {old[:90]!r}")
        texts[name] = texts[name].replace(old, new, 1)
    if check:
        print(f"all {len(MOVES)} moves match once in {len(texts)} files")
        return
    for name, text in texts.items():
        (O / name).write_text(text, encoding="utf-8")
    print(f"applied {len(MOVES)} moves to {len(texts)} files: {sorted(texts)}")


if __name__ == "__main__":
    main()
