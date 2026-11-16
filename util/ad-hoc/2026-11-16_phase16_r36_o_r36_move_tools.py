# Archived 2026-11-16: Phase 16 review, round 36, The orchestrators of round 36 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, the copied tools' dead paths repointed, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r36_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 35's copied tools one round on, as the round-36 reports-in handoff's step 3 asks
(``HANDOFF_2026-11-15_canopy-phase16-round36-prelaunch-frozen-reports-in-archive-next.md``): the pass builder (its
docstring, ``PASS``, ``FILES``, six: round 35's six less the round-34 reports-in handoff, which round 36 leaves, plus
the round-34 frozen handoff, whose banner it corrects; its comment on how its own figures are filled; and the
``R36_RECORD`` / ``R36_ARCHIVE`` constants), the spec builder's docstring (its round words and its paragraph on that
move, whose path to round 35's kept copy the copy tool had moved to a round-36 file this round had not yet made; its
code is not moved), the builder test (T1 round 35's spec on ``9645cbbc``'s six files, which round 36's pre-launch pass
extracted to ``tmp/phase16-round36/orch/tree_9645/``, T2 round 34's on round 35's ``tree_1e5a/``, T2b round 25's, T5
against round 35's builder, T6 with its round words moved, a new ``FILES35``, and its docstring, which now says that
round 35's spec has a ``max end`` window too), the gate script (base ``b35c3e5e``, its pass, the replay copy
``pass_r36.py``, which the copy tool had left ``pass_r35.py``, the OVER filter on round 36's report archive, and its
header; its file count stays six), the fill tool (its round words, its paragraph on round 34's edit rewrapped), the
JSON fill tool's round words, and the G-TMP count tool's docstring (its round words and the same kind of path as the
spec builder's; its code is not moved). Round 35's ``r35_move_tools.py`` with its moves rewritten for round 36,
written whole by the tools fork of session 5c37c94e, which writes round 36's pass (its copied form is
``tmp/phase16-round36/orch/pre_hand/r36_move_tools.py.copied.txt``; the seven tools' pre-move copies are
``tmp/phase16-round36/orch/pre_move/``). Each old text must occur exactly once in its file, in order, or nothing is
written. The pass is named by its creation date, 2026-11-16. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round36/o/r36_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round36/o")
D = "prompts/thread-handoff_automated-prompts"

OLD_FILES = (
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R34RP={D}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",\n'
    ']'
)
NEW_FILES = (
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R34F={D}/HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md",\n'
    ']'
)

FILES35 = (
    '    H_R33RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",\n)\n'
    "# Round 35's six: the five common files, and one handoff.\n"
    "FILES35 = dict(\n    COMMON,\n"
    '    H_R34RP=f"{D}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",\n)\n\n\ndef load'
)

MOVES = [
    # the pass builder
    ("r36_build_pass.py",
     '"""Build round 35\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by\n'
     "round 19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r36_wrap_q.py``, fill the spec's joined\n"
     "source and build the spec from it with ``r36_spec_build.py`` (round 34's builder, its docstring's round words moved\n"
     "and its paragraph on that move rewritten), assemble the template, run round 15's generator, and check the pass.\n"
     "Round 34's ``r34_build_pass.py`` as round 34's pass ran it, with its paths, its file constants (the six the spec\n"
     "uses: round 34's eight less the round-30 and round-31 frozen handoffs and the round-33 reports-in handoff, which\n"
     "round 35 leaves, plus the round-34 reports-in handoff, whose banner it corrects), its names and its two comments,\n"
     "on its own figures and on the spec source's fill, moved to round 35. Round 34's session had edited it after round\n"
     "34's move so that it fills and checks the joined spec source, whose three parts ``r36_fill_facts.py`` fills from\n"
     "their templates (its form before that edit is ``tmp/phase16-round34/orch/pre_hand/r34_build_pass.py.moved.txt``);\n"
     "its pattern for an unfilled ``@@NAME@@`` is round 34's (Lane 16P-R34A's NIT 21). Run from the juniper-ml worktree\n"
     "root:\n",
     '"""Build round 36\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by\n'
     "round 19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r36_wrap_q.py``, fill the spec's joined\n"
     "source and build the spec from it with ``r36_spec_build.py`` (round 35's builder, its docstring's round words moved\n"
     "and its paragraph on that move rewritten), assemble the template, run round 15's generator, and check the pass.\n"
     "Round 35's ``r35_build_pass.py`` as round 35's pass ran it, with its paths, its file constants (the six the spec\n"
     "uses: round 35's six less the round-34 reports-in handoff, which round 36 leaves, plus the round-34 frozen handoff,\n"
     "whose banner it corrects), its names and its comment on its own figures moved to round 36. Round 34's session had\n"
     "edited it after round 34's move so that it fills and checks the joined spec source, whose three parts\n"
     "``r36_fill_facts.py`` fills from their templates (its form before that edit is\n"
     "``tmp/phase16-round34/orch/pre_hand/r34_build_pass.py.moved.txt``); its pattern for an unfilled ``@@NAME@@`` is\n"
     "round 34's (Lane 16P-R34A's NIT 21). Run from the juniper-ml worktree root:\n"),
    ("r36_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-16_phase16_ledger_round36_corrections.py")'),
    ("r36_build_pass.py", OLD_FILES, NEW_FILES),
    ("r36_build_pass.py",
     "    # Round 35's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r36_fill_facts.py before the final build, as round 34's were; any left unfilled stop the build.\n",
     "    # Round 36's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r36_fill_facts.py before the final build, as round 35's were; any left unfilled stop the build.\n"),
    ("r36_build_pass.py", "mid += 'R35_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR35_ARCHIVE = \"\"\"\\n'", "mid += 'R36_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR36_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r36_spec_build.py", '"""Build round 35\'s spec for', '"""Build round 36\'s spec for'),
    ("r36_spec_build.py",
     "Round 35's builder is round 34's, its docstring's round words moved to round 35 and this paragraph rewritten.\n"
     "Round 34's paragraph had recorded that the column-0 ``#`` rule (round 21's, in ``opens()``, below) is tested by the\n"
     "builder test's T6 (Lane 16P-R34A's calls); round 33's had corrected two slips: round 32's had dated the code that\n"
     "stops a window to round 21, where round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round\n"
     "32's move had left a hand break in the ``GROW`` item below (its NIT 2). Round 34's and round 35's pre-launch passes\n"
     "each used the round before's builder as copied, unmoved (round 35's copy, its docstring still round 34's, is kept\n"
     "as ``tmp/phase16-round36/orch/pre_move/r36_spec_build.py``). Each round's builder from 27 to 34 was its\n"
     "predecessor's, its round words moved and its paragraph rewritten; round 27's paragraph had corrected round 26's\n"
     "\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 34's, which is that of rounds 26 to 33.",
     "Round 36's builder is round 35's, its docstring's round words moved to round 36 and this paragraph rewritten.\n"
     "Round 35's paragraph had recorded that round 34's and round 35's pre-launch passes each used the round before's\n"
     "builder as copied, unmoved, round 35's copy being kept as ``tmp/phase16-round35/orch/pre_move/r35_spec_build.py``;\n"
     "round 34's, that the column-0 ``#`` rule (round 21's, in ``opens()``, below) is tested by the builder test's T6\n"
     "(Lane 16P-R34A's calls); round 33's had corrected two slips: round 32's had dated the code that stops a window to\n"
     "round 21, where round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round 32's move had left\n"
     "a hand break in the ``GROW`` item below (its NIT 2). Round 36's pre-launch pass, too, used round 35's builder as\n"
     "copied: its code unmoved, its docstring round 35's but for the two lines the copy tool moved, the usage line's name\n"
     "and this paragraph's path to round 35's kept copy, which the copy tool had moved to a round-36 file that this round\n"
     "had not yet made (Lane 16P-R36A's MINOR 5, Lane 16P-R36B's NIT 9); that copy is kept as\n"
     "``tmp/phase16-round36/orch/pre_move/r36_spec_build.py``. Each round's builder from 27 to 35 was its predecessor's,\n"
     "its round words moved and its paragraph rewritten; round 27's paragraph had corrected round 26's \"and nothing\n"
     "else\" (Lane 16P-R27A's NIT 8). The code is round 35's, which is that of rounds 26 to 34."),
    # the builder test
    ("r36_test_builder.py",
     '"""Test round 35\'s spec builder before use (the round-35 reports-in handoff\'s step 3), against round 34\'s, 33\'s,\n'
     "25's and 22's. Round 34's test moved one round on: T1 rebuilds round 34's spec, T2 round 33's, and T2b keeps round\n"
     "25's spec, because it is the only round pass's spec with a ``max end`` window (none of rounds 26 to 34 printed one,\n"
     "nor round 35's pre-launch pass; round 34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``);\n"
     "T5 compares against round 34's builder; and T6, round 34's, tests the column-0 ``#`` rule.",
     '"""Test round 36\'s spec builder before use (the round-36 reports-in handoff\'s step 3), against round 35\'s, 34\'s,\n'
     "25's and 22's. Round 35's test moved one round on: T1 rebuilds round 35's spec, T2 round 34's, and T2b keeps round\n"
     "25's spec, whose one window stopped by its maximum end line must be labelled ``stop: max end``. Round 35's spec,\n"
     "which T1 rebuilds, has such a window too, h1025's ``:330`` at ``9645cbbc`` (round 35's build printed it), the first\n"
     "round pass's since round 25's: none of rounds 26 to 34 printed one, nor round 35's or round 36's pre-launch pass,\n"
     "while round 34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``. T5 compares against round\n"
     "35's builder; and T6, round 34's, tests the column-0 ``#`` rule."),
    ("r36_test_builder.py",
     "- T1, regression: run on round 34's own source spec (``tmp/phase16-round34/orch/r34_spec_src.txt``) with its 8 files\n"
     "  as they were at ``1e5ac104`` (extracted to ``tmp/phase16-round36/orch/tree_1e5a/`` by round 35's pre-launch pass),\n"
     "  it must write round 34's spec byte for byte, and every window's stop it prints must be the one round 34's own\n"
     "  build printed (``tmp/phase16-round34/orch/r34_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 33's source spec with its 10 files at ``36ef1019`` (round 34's\n"
     "  ``tmp/phase16-round34/orch/tree_36ef/``), it must write round 33's spec byte for byte, every stop the one round\n"
     "  33's build printed (``tmp/phase16-round33/orch/r33_build_stdout.txt``).",
     "- T1, regression: run on round 35's own source spec (``tmp/phase16-round35/orch/r35_spec_src.txt``) with its 6 files\n"
     "  as they were at ``9645cbbc`` (extracted to ``tmp/phase16-round36/orch/tree_9645/`` by round 36's pre-launch pass),\n"
     "  it must write round 35's spec byte for byte, and every window's stop it prints must be the one round 35's own\n"
     "  build printed (``tmp/phase16-round35/orch/r35_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 34's source spec with its 8 files at ``1e5ac104`` (round 35's\n"
     "  ``tmp/phase16-round35/orch/tree_1e5a/``), it must write round 34's spec byte for byte, every stop the one round\n"
     "  34's build printed (``tmp/phase16-round34/orch/r34_build_stdout.txt``)."),
    ("r36_test_builder.py",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 34's, so the copy changed no\n",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 35's, so the copy changed no\n"),
    ("r36_test_builder.py", 'R33 = Path("tmp/phase16-round33")\nR34 = Path("tmp/phase16-round34")\n', 'R34 = Path("tmp/phase16-round34")\nR35 = Path("tmp/phase16-round35")\n'),
    ("r36_test_builder.py", '    H_R33RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",\n)\n\n\ndef load', FILES35),
    ("r36_test_builder.py", 'new = load(BUILDER, "b35")', 'new = load(BUILDER, "b36")'),
    ("r36_test_builder.py", '    fails += regression("T1", 34, R34, scratch / "tree_1e5a", FILES34, scratch)\n    fails += regression("T2", 33, R33, R34 / "orch/tree_36ef", FILES33, scratch)',
     '    fails += regression("T1", 35, R35, scratch / "tree_9645", FILES35, scratch)\n    fails += regression("T2", 34, R34, R35 / "orch/tree_1e5a", FILES34, scratch)'),
    ("r36_test_builder.py", '    for name, mod in (("round 35", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 36", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r36_test_builder.py", 'fails += (not ok) if name == "round 35" else', 'fails += (not ok) if name == "round 36" else'),
    ("r36_test_builder.py", '    for name, mod in (("round 35", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 36", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r36_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 35" else', 'fails += (bad or len(out) < 2) if name == "round 36" else'),
    ("r36_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R34 / "o/r34_spec_build.py")\n    print(f"T5 round 35\'s builder\'s code equals round 34\'s',
     '    equal = code_tree(BUILDER) == code_tree(R35 / "o/r35_spec_build.py")\n    print(f"T5 round 36\'s builder\'s code equals round 35\'s'),
    ("r36_test_builder.py", 'nohash = load(BUILDER, "b35_no_column0_hash")', 'nohash = load(BUILDER, "b36_no_column0_hash")'),
    ("r36_test_builder.py", '(("round 35, column 0", new, "", False), ("round 35, two spaces in", new, "  ", True),', '(("round 36, column 0", new, "", False), ("round 36, two spaces in", new, "  ", True),'),
    # the gate script
    ("r36_rebuild_and_gate.bash",
     "# Round 35 (orchestrator): restore the pass's 6 files from 9645cbbc, rebuild with the measured figures, reapply,\n"
     "# replay on 9645cbbc's files, and rerun the fast gates. Round 34's r34_rebuild_and_gate.bash moved one round on: its\n",
     "# Round 36 (orchestrator): restore the pass's 6 files from b35c3e5e, rebuild with the measured figures, reapply,\n"
     "# replay on b35c3e5e's files, and rerun the fast gates. Round 35's r35_rebuild_and_gate.bash moved one round on: its\n"),
    ("r36_rebuild_and_gate.bash", "BASE=9645cbbc", "BASE=b35c3e5e"),
    ("r36_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py", "P=util/ad-hoc/2026-11-16_phase16_ledger_round36_corrections.py"),
    ("r36_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r35.py"', 'cp "$P" "$RP/pass_r36.py"'),
    ("r36_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r35.py > ../r36_replay_run.txt 2>&1 && ! python3 -B pass_r35.py >', '(cd "$RP" && python3 -B pass_r36.py > ../r36_replay_run.txt 2>&1 && ! python3 -B pass_r36.py >'),
    ("r36_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round35.md"', 'grep -v "validator_reports_phase16_port_round36.md"'),
    # the fill tool
    ("r36_fill_facts.py", '"""Fill round 35\'s own figures', '"""Fill round 36\'s own figures'),
    ("r36_fill_facts.py",
     "Round 34's ``r34_fill_facts.py`` with its round words moved to round 35. Round 34's session had edited it after\n"
     "round 34's move, having found from its fork's return that the fork's drafts of the spec's three sources carry the\n"
     "final read's time, the landing's figures and the G-TMP count as placeholders, which round 33's fill, reaching the\n"
     "record and the archive section only, would have left in the pass; the drafts were renamed as those three\n"
     "templates, and this fill writes the sources the build tool reads. Its form before that edit is\n",
     "Round 34's ``r34_fill_facts.py`` with its round words moved to round 35, then to round 36. Round 34's session had\n"
     "edited it after round 34's move, having found from its fork's return that the fork's drafts of the spec's three\n"
     "sources carry the final read's time, the landing's figures and the G-TMP count as placeholders, which round 33's\n"
     "fill, reaching the record and the archive section only, would have left in the pass; the drafts were renamed as\n"
     "those three templates, and this fill writes the sources the build tool reads. Its form before that edit is\n"),
    # the JSON fill tool
    ("r36_fill_json.py", '"""Round 35 (orchestrator): run', '"""Round 36 (orchestrator): run'),
    ("r36_fill_json.py", "Written new by the session that wrote round 33's pass; its round\nwords moved to round 34, then to round 35. Usage, from the juniper-ml worktree root:",
     "Written new by the session that wrote round 33's pass; its round\nwords moved to round 34, then to round 35 and to round 36. Usage, from the juniper-ml worktree root:"),
    # the G-TMP count tool's docstring (its code is not moved)
    ("r36_gtmp_branch_count.py", '"""Round 35 (orchestrator): count the lines', '"""Round 36 (orchestrator): count the lines'),
    ("r36_gtmp_branch_count.py",
     "Round 34's ``r34_gtmp_branch_count.py``, its round words moved to round 35 by round 35's move tool; round 35's\n"
     "pre-launch pass ran it as the copy tool copied it (that form is ``orch/pre_move/r36_gtmp_branch_count.py``).\n"
     "Round 34's session had edited it: its first form's pass pattern missed round 34's pre-launch pass's file,\n"
     "``2026-11-13_phase16_ledger_round34_prelaunch_corrections.py``, which it counted under the rest (Lane 16P-R34A's NIT\n"
     "9); its totals are unchanged, that file only moving from the rest to the passes. That form is\n"
     "``tmp/phase16-round34/orch/pre_hand/r34_gtmp_branch_count.py.txt``.\n",
     "Round 34's ``r34_gtmp_branch_count.py``, its round words moved to round 35 by round 35's move tool and to round 36\n"
     "by round 36's. Round 35's and round 36's pre-launch passes each ran it as the copy tool copied it: round 35's form\n"
     "is ``tmp/phase16-round35/orch/pre_move/r35_gtmp_branch_count.py`` and round 36's\n"
     "``tmp/phase16-round36/orch/pre_move/r36_gtmp_branch_count.py`` (the copy tool had moved this sentence's path to\n"
     "round 35's form to that round-36 file before round 36 made it: Lane 16P-R36A's MINOR 5). Round 34's session had\n"
     "edited it: its first form's pass pattern missed round 34's pre-launch pass's file,\n"
     "``2026-11-13_phase16_ledger_round34_prelaunch_corrections.py``, which it counted under the rest (Lane 16P-R34A's NIT\n"
     "9); its totals are unchanged, that file only moving from the rest to the passes. That form is\n"
     "``tmp/phase16-round34/orch/pre_hand/r34_gtmp_branch_count.py.txt``.\n"),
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
