# Archived 2026-11-07: Phase 16 review, round 29, The orchestrator of round 29 (its report and lane archives with their excludes, the excluded files' byte comparison, its re-derivation of round 29's findings, of the primaries' reflogs and pulls, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its short-line check, its building of the round-29 pass, and its hand archives of round 28's one-off and of the gate script) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r29_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 29's copied tools one round on, as the round-29 reports-in handoff's step 4 lists them: the pass builder
(its docstring, ``PASS``, ``FILES`` with the round-28 reports-in handoff, whose banner round 29 corrects, and the
``R29_RECORD`` / ``R29_ARCHIVE`` constants), the spec builder's docstring, the builder test (T1 round 28's spec on
``c5e1a1bb``'s nine files, T2 round 27's on round 28's ``tree_bec1/``, T2b round 25's, T5 against round 28's
builder), the gate script (base ``2c433c1b``, the replay copy ``pass_r29.py``, the OVER filter on round 29's report
archive), and the facts scripts' docstrings, PR and reflog dates. Each old text must occur exactly once in its file,
or nothing is written. The pass is named by its creation date, 2026-11-07, where the handoff expected 2026-11-06.
Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round29/o/r29_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round29/o")
D = "prompts/thread-handoff_automated-prompts"

MOVES = [
    # the pass builder
    ("r29_build_pass.py", '"""Build round 28\'s pass:', '"""Build round 29\'s pass:'),
    ("r29_build_pass.py", "build the spec with\n``r29_spec_build.py`` (round 27's builder, its docstring's round words moved and its paragraph on that move\nrewritten), assemble the template, run round 15's generator, and check the pass. Round 27's ``r27_build_pass.py`` with\nits paths, its file constants (the nine the spec uses: round 27's eight plus the round-27 reports-in handoff, whose\nbanner round 28 extends) and its names moved to round 28.",
     "build the spec with\n``r29_spec_build.py`` (round 28's builder, its docstring's round words moved and its paragraph on that move\nrewritten), assemble the template, run round 15's generator, and check the pass. Round 28's ``r28_build_pass.py`` with\nits paths, its file constants (the ten the spec uses: round 28's nine plus the round-28 reports-in handoff, whose\nbanner round 29 corrects) and its names moved to round 29."),
    ("r29_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py")'),
    ("r29_build_pass.py", '    f"H_R27RP={D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n]',
     '    f"H_R27RP={D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n    f"H_R28RP={D}/HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md",\n]'),
    ("r29_build_pass.py", "# Round 28's own figures", "# Round 29's own figures"),
    ("r29_build_pass.py", "mid += 'R28_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR28_ARCHIVE = \"\"\"\\n'", "mid += 'R29_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR29_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r29_spec_build.py", '"""Build round 28\'s spec for', '"""Build round 29\'s spec for'),
    ("r29_spec_build.py", "Round 28's builder is round 27's, its docstring's round words moved to round 28 and this paragraph rewritten, as round\n27's was round 26's; round 27's paragraph had corrected round 26's \"and nothing else\" (Lane 16P-R27A's NIT 8). The\ncode is round 27's, which is round 26's.",
     "Round 29's builder is round 28's, its docstring's round words moved to round 29 and this paragraph rewritten, as round\n28's was round 27's and round 27's round 26's; round 27's paragraph had corrected round 26's \"and nothing else\" (Lane\n16P-R27A's NIT 8). The code is round 28's, which is round 27's and round 26's."),
    # the builder test
    ("r29_test_builder.py", '"""Test round 28\'s spec builder before use (the round-28 reports-in handoff\'s step 3), against round 27\'s, 26\'s, 25\'s\nand 22\'s. Round 27\'s test moved one round on: T1 rebuilds round 27\'s spec, T2 round 26\'s, and T2b keeps round 27\'s T2,\nround 25\'s spec, because it is the only spec with a ``max end`` window (neither round 26\'s nor round 27\'s build printed\none); T5 compares against round 27\'s builder.',
     '"""Test round 29\'s spec builder before use (the round-29 reports-in handoff\'s step 4), against round 28\'s, 27\'s, 25\'s\nand 22\'s. Round 28\'s test moved one round on: T1 rebuilds round 28\'s spec, T2 round 27\'s, and T2b keeps round 25\'s\nspec, because it is the only spec with a ``max end`` window (none of rounds 26 to 28 printed one); T5 compares against\nround 28\'s builder.'),
    ("r29_test_builder.py", "- T1, regression: run on round 27's own source spec (``tmp/phase16-round27/orch/r27_spec_src.txt``) with its 8 files\n  as they were at ``bec1f529`` (extracted to ``tmp/phase16-round29/orch/tree_bec1/``), it must write round 27's spec\n  byte for byte, and every window's stop it prints must be the one round 27's own build printed\n  (``tmp/phase16-round27/orch/r27_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 26's source spec with its 8 files at ``1956d8d9`` (round 27's\n  ``tmp/phase16-round27/orch/tree_1956/``), it must write round 26's spec byte for byte, every stop the one round\n  26's build printed (``tmp/phase16-round26/orch/r26_build_stdout.txt``).",
     "- T1, regression: run on round 28's own source spec (``tmp/phase16-round28/orch/r28_spec_src.txt``) with its 9 files\n  as they were at ``c5e1a1bb`` (extracted to ``tmp/phase16-round29/orch/tree_c5e1/``), it must write round 28's spec\n  byte for byte, and every window's stop it prints must be the one round 28's own build printed\n  (``tmp/phase16-round28/orch/r28_build_stdout.txt``), through the builder's own ``main()``.\n"
     + "- T2, regression: run on round 27's source spec with its 8 files at ``bec1f529`` (round 28's\n  ``tmp/phase16-round28/orch/tree_bec1/``), it must write round 27's spec byte for byte, every stop the one round\n  27's build printed (``tmp/phase16-round27/orch/r27_build_stdout.txt``)."),
    ("r29_test_builder.py", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 27's,", "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 28's,"),
    ("r29_test_builder.py", 'R27 = Path("tmp/phase16-round27")\n', 'R27 = Path("tmp/phase16-round27")\nR28 = Path("tmp/phase16-round28")\n'),
    ("r29_test_builder.py", '    H_R26RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",\n)\n\n\ndef load',
     '    H_R26RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md",\n)\nFILES28 = dict(\n    FILES27,\n    H_R27RP=f"{D}/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md",\n)\n\n\ndef load'),
    ("r29_test_builder.py", 'new = load(BUILDER, "b28")', 'new = load(BUILDER, "b29")'),
    ("r29_test_builder.py", '    fails += regression("T1", 27, R27, scratch / "tree_bec1", FILES27, scratch)\n    fails += regression("T2", 26, R26, R27 / "orch/tree_1956", FILES26, scratch)',
     '    fails += regression("T1", 28, R28, scratch / "tree_c5e1", FILES28, scratch)\n    fails += regression("T2", 27, R27, R28 / "orch/tree_bec1", FILES27, scratch)'),
    ("r29_test_builder.py", '    for name, mod in (("round 28", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 29", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r29_test_builder.py", 'fails += (not ok) if name == "round 28" else', 'fails += (not ok) if name == "round 29" else'),
    ("r29_test_builder.py", '    for name, mod in (("round 28", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 29", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r29_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 28" else', 'fails += (bad or len(out) < 2) if name == "round 29" else'),
    ("r29_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R27 / "o/r27_spec_build.py")\n    print(f"T5 round 28\'s builder\'s code equals round 27\'s',
     '    equal = code_tree(BUILDER) == code_tree(R28 / "o/r28_spec_build.py")\n    print(f"T5 round 29\'s builder\'s code equals round 28\'s'),
    # the gate script
    ("r29_rebuild_and_gate.bash", "# Round 28 (orchestrator): restore the pass's 9 files from c5e1a1bb, rebuild with the measured figures, reapply,\n# replay on c5e1a1bb's files, and rerun the fast gates. Round 27's r27_rebuild_and_gate.bash moved one round on: its",
     "# Round 29 (orchestrator): restore the pass's 10 files from 2c433c1b, rebuild with the measured figures, reapply,\n# replay on 2c433c1b's files, and rerun the fast gates. Round 28's r28_rebuild_and_gate.bash moved one round on: its"),
    ("r29_rebuild_and_gate.bash", "BASE=c5e1a1bb", "BASE=2c433c1b"),
    ("r29_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py", "P=util/ad-hoc/2026-11-07_phase16_ledger_round29_corrections.py"),
    ("r29_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r28.py"', 'cp "$P" "$RP/pass_r29.py"'),
    ("r29_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r28.py > ../r29_replay_run.txt 2>&1 && ! python3 -B pass_r28.py >', '(cd "$RP" && python3 -B pass_r29.py > ../r29_replay_run.txt 2>&1 && ! python3 -B pass_r29.py >'),
    ("r29_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round28.md"', 'grep -v "validator_reports_phase16_port_round29.md"'),
    # the facts scripts
    ("r29_fill_facts.py", '"""Fill round 28\'s own figures', '"""Fill round 29\'s own figures'),
    ("r29_facts.py", '"""Round 28\'s facts since the freeze, read in one run so that the re-read right before the final build (the round-28\nreports-in handoff\'s step 3) takes every fact at one time:',
     '"""Round 29\'s facts since the freeze, read in one run so that the re-read right before the final build (the round-29\nreports-in handoff\'s step 4) takes every fact at one time:'),
    ("r29_facts.py", "#2360's and #2467's state; today's HEAD and ``origin/main`` reflogs", "#2360's and #2498's state; 2026-11-06's and 2026-11-07's HEAD and ``origin/main`` reflogs"),
    ("r29_facts.py", '"r29_head_reflogs.py"), "2026-11-06"], f"reflogs_head_{sfx}.txt")', '"r29_head_reflogs.py"), "2026-11-06", "2026-11-07"], f"reflogs_head_{sfx}.txt")'),
    ("r29_facts.py", '"r29_head_reflogs.py"), "2026-11-06", "--ref"', '"r29_head_reflogs.py"), "2026-11-06", "2026-11-07", "--ref"'),
    ("r29_facts.py", 'for pr in ("2360", "2467"):', 'for pr in ("2360", "2498"):'),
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
