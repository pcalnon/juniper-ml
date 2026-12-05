# Archived 2026-11-15: Phase 16 review, round 35, The orchestrators of round 35 (the pre-launch pass, its fork's helpers, builder, banner and gate script, and the briefs' fork's builders and checks; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on by its tools fork, its drafting fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r35_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 34's copied tools one round on, as the round-35 reports-in handoff's step 3 asks
(``HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md``): the pass builder (its
docstring, ``PASS``, ``FILES``, six: round 34's eight less the round-30 and round-31 frozen handoffs and the round-33
reports-in handoff, which round 35 leaves, plus the round-34 reports-in handoff, whose banner it corrects; its two
comments, on how its own figures are filled and on the spec source's fill; and the ``R35_RECORD`` / ``R35_ARCHIVE``
constants), the spec builder's docstring (its round words and its paragraph on that move; its code is not moved), the
builder test (T1 round 34's spec on ``1e5ac104``'s eight files, which round 35's pre-launch pass extracted to
``tmp/phase16-round35/orch/tree_1e5a/``, T2 round 33's on round 34's ``tree_36ef/``, T2b round 25's, T5 against round
34's builder, T6 with its round words moved, and a new ``FILES34``), the gate script (base ``9645cbbc``, its pass, the
replay copy ``pass_r35.py``, the OVER filter on round 35's report archive, and its header, its file count six), the
fill tool (its round words, and its paragraph on round 34's edit, whose path the copy tool had moved to a round-35
file that does not exist), the JSON fill tool's round words, and the G-TMP count tool's docstring (its round words
and the same kind of path; its code is not moved). Round 34's ``r34_move_tools.py`` with its moves rewritten for round
35, written whole by the tools fork of session 74ae8526, which writes round 35's pass (its copied form is
``tmp/phase16-round35/orch/pre_hand/r35_move_tools.py.copied.txt``; the seven tools' pre-move copies are
``orch/pre_move/``). Its first run, at 2026-11-15 12:22:10Z, moved the six other tools only; the G-TMP count tool's
two moves were then added and the tool run again on the pre-move copies (the first run's form, its six tools, its
output and the builder test's output on them are kept in ``orch/move_run1/``). Each old text must occur exactly once
in its file, in order, or nothing is written. The pass is named by its creation date, 2026-11-15. Usage, from the
juniper-ml worktree root:
    python3 -B tmp/phase16-round35/o/r35_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round35/o")
D = "prompts/thread-handoff_automated-prompts"

OLD_FILES = (
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    f"H_R31F={D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",\n'
    '    f"H_R33RP={D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",\n'
    ']'
)
NEW_FILES = (
    '    f"H_PARENT={D}/HANDOFF_2026-10-03_canopy-consolidated.md",\n'
    '    f"H_R34RP={D}/HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md",\n'
    ']'
)

FILES34 = (
    '    H_R32RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",\n)\n'
    "# Round 34's eight: the five common files, and three handoffs.\n"
    "FILES34 = dict(\n    COMMON,\n"
    '    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    H_R31F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",\n'
    '    H_R33RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",\n)\n\n\ndef load'
)

MOVES = [
    # the pass builder
    ("r35_build_pass.py",
     '"""Build round 34\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by round\n'
     "19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r35_wrap_q.py``, build the spec with\n"
     "``r35_spec_build.py`` (round 33's builder, its docstring's round words moved and its paragraph on that move\n"
     "rewritten), assemble the template, run round 15's generator, and check the pass. Round 33's ``r33_build_pass.py``\n"
     "with its paths, its file constants (the eight the spec uses: round 33's ten less the round-30, round-31 and\n"
     "round-32 reports-in handoffs, which round 34 leaves, plus the round-33 reports-in handoff, whose banner it\n"
     "corrects), its names and its comment on its own figures moved to round 34, and its test for a figure left unfilled\n"
     "made whole: it finds every ``@@NAME@@`` by a pattern, where round 33's read only the odd pieces of the text split\n"
     "at ``@@``, so that a name after an odd number of other ``@@`` went unseen (Lane 16P-R34A's NIT 21, of the\n"
     "pre-launch pass's builder, whose ``placeholders()`` read the same way). After the move, the session that writes round\n"
     "34's pass had it fill and check the joined spec source too, whose three parts ``r35_fill_facts.py`` now fills from\n"
     "their templates (its moved form is ``orch/pre_hand/r35_build_pass.py.moved.txt``). Run from the juniper-ml worktree\n"
     "root:\n",
     '"""Build round 35\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by\n'
     "round 19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r35_wrap_q.py``, fill the spec's joined\n"
     "source and build the spec from it with ``r35_spec_build.py`` (round 34's builder, its docstring's round words moved\n"
     "and its paragraph on that move rewritten), assemble the template, run round 15's generator, and check the pass.\n"
     "Round 34's ``r34_build_pass.py`` as round 34's pass ran it, with its paths, its file constants (the six the spec\n"
     "uses: round 34's eight less the round-30 and round-31 frozen handoffs and the round-33 reports-in handoff, which\n"
     "round 35 leaves, plus the round-34 reports-in handoff, whose banner it corrects), its names and its two comments,\n"
     "on its own figures and on the spec source's fill, moved to round 35. Round 34's session had edited it after round\n"
     "34's move so that it fills and checks the joined spec source, whose three parts ``r35_fill_facts.py`` fills from\n"
     "their templates (its form before that edit is ``tmp/phase16-round34/orch/pre_hand/r34_build_pass.py.moved.txt``);\n"
     "its pattern for an unfilled ``@@NAME@@`` is round 34's (Lane 16P-R34A's NIT 21). Run from the juniper-ml worktree\n"
     "root:\n"),
    ("r35_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py")'),
    ("r35_build_pass.py", OLD_FILES, NEW_FILES),
    ("r35_build_pass.py",
     "    # Round 34's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r35_fill_facts.py before the final build, as round 33's were; any left unfilled stop the build.\n",
     "    # Round 35's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r35_fill_facts.py before the final build, as round 34's were; any left unfilled stop the build.\n"),
    ("r35_build_pass.py",
     "    # builder figure there is filled and any name left unfilled stops the build (added after the move).\n",
     "    # builder figure there is filled and any name left unfilled stops the build (added after round 34's move).\n"),
    ("r35_build_pass.py", "mid += 'R34_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR34_ARCHIVE = \"\"\"\\n'", "mid += 'R35_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR35_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r35_spec_build.py", '"""Build round 34\'s spec for', '"""Build round 35\'s spec for'),
    ("r35_spec_build.py",
     "Round 34's builder is round 33's, its docstring's round words moved to round 34 and this paragraph rewritten.\n"
     "Round 33's paragraph had corrected two slips: round 32's had dated the code that stops a window to round 21, where\n"
     "round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round 32's move had left a hand break in\n"
     "the ``GROW`` item below (its NIT 2). Round 34's pre-launch pass used round 33's builder unmoved. Each round's\n"
     "builder from 27 to 33 was its predecessor's, its round words moved and its paragraph rewritten; round 27's\n"
     "paragraph had corrected round 26's \"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 33's, which is\n"
     "that of rounds 26 to 32. The column-0 ``#`` rule (round 21's, in ``opens()``, below) is now tested, by the builder\n"
     "test's T6 (Lane 16P-R34A's calls).",
     "Round 35's builder is round 34's, its docstring's round words moved to round 35 and this paragraph rewritten.\n"
     "Round 34's paragraph had recorded that the column-0 ``#`` rule (round 21's, in ``opens()``, below) is tested by the\n"
     "builder test's T6 (Lane 16P-R34A's calls); round 33's had corrected two slips: round 32's had dated the code that\n"
     "stops a window to round 21, where round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round\n"
     "32's move had left a hand break in the ``GROW`` item below (its NIT 2). Round 34's and round 35's pre-launch passes\n"
     "each used the round before's builder as copied, unmoved (round 35's copy, its docstring still round 34's, is kept\n"
     "as ``tmp/phase16-round35/orch/pre_move/r35_spec_build.py``). Each round's builder from 27 to 34 was its\n"
     "predecessor's, its round words moved and its paragraph rewritten; round 27's paragraph had corrected round 26's\n"
     "\"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 34's, which is that of rounds 26 to 33."),
    # the builder test
    ("r35_test_builder.py",
     '"""Test round 34\'s spec builder before use (the round-34 reports-in handoff\'s step 3), against round 33\'s, 32\'s, 25\'s\n'
     "and 22's. Round 33's test moved one round on: T1 rebuilds round 33's spec, T2 round 32's, and T2b keeps round 25's\n"
     "spec, because it is the only round pass's spec with a ``max end`` window (none of rounds 26 to 33 printed one; round\n"
     "34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``); T5 compares against round 33's builder;\n"
     "and T6, new, tests the column-0 ``#`` rule.",
     '"""Test round 35\'s spec builder before use (the round-35 reports-in handoff\'s step 3), against round 34\'s, 33\'s,\n'
     "25's and 22's. Round 34's test moved one round on: T1 rebuilds round 34's spec, T2 round 33's, and T2b keeps round\n"
     "25's spec, because it is the only round pass's spec with a ``max end`` window (none of rounds 26 to 34 printed one,\n"
     "nor round 35's pre-launch pass; round 34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``);\n"
     "T5 compares against round 34's builder; and T6, round 34's, tests the column-0 ``#`` rule."),
    ("r35_test_builder.py",
     "- T1, regression: run on round 33's own source spec (``tmp/phase16-round33/orch/r33_spec_src.txt``) with its 10 files\n"
     "  as they were at ``36ef1019`` (extracted to ``tmp/phase16-round35/orch/tree_36ef/``), it must write round 33's spec\n"
     "  byte for byte, and every window's stop it prints must be the one round 33's own build printed\n"
     "  (``tmp/phase16-round33/orch/r33_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 32's source spec with its 9 files at ``1067347f`` (round 33's\n"
     "  ``tmp/phase16-round33/orch/tree_1067/``), it must write round 32's spec byte for byte, every stop the one round\n"
     "  32's build printed (``tmp/phase16-round32/orch/r32_build_stdout.txt``).",
     "- T1, regression: run on round 34's own source spec (``tmp/phase16-round34/orch/r34_spec_src.txt``) with its 8 files\n"
     "  as they were at ``1e5ac104`` (extracted to ``tmp/phase16-round35/orch/tree_1e5a/`` by round 35's pre-launch pass),\n"
     "  it must write round 34's spec byte for byte, and every window's stop it prints must be the one round 34's own\n"
     "  build printed (``tmp/phase16-round34/orch/r34_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 33's source spec with its 10 files at ``36ef1019`` (round 34's\n"
     "  ``tmp/phase16-round34/orch/tree_36ef/``), it must write round 33's spec byte for byte, every stop the one round\n"
     "  33's build printed (``tmp/phase16-round33/orch/r33_build_stdout.txt``)."),
    ("r35_test_builder.py",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 33's, so the copy changed no\n"
     "  behaviour.\n"
     "- T6, the column-0 ``#`` rule (Lane 16P-R34A's calls: the pre-launch pass's two narrower retries came from it, and\n"
     "  no test covered it): a window at column 0 whose wrap would begin a continuation line with ``#2360's`` must be\n"
     "  retried narrower, so that none begins with ``#``; the same text two spaces in must keep that line, ``#2360's``\n"
     "  opening no heading there; and the control, the builder with the rule's clause cut from ``opens()``, must begin a\n"
     "  column-0 continuation line with ``#``.\n",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 34's, so the copy changed no\n"
     "  behaviour.\n"
     "- T6, the column-0 ``#`` rule (Lane 16P-R34A's calls: round 34's pre-launch pass's two narrower retries came from\n"
     "  it, and no test covered it before round 34's): a window at column 0 whose wrap would begin a continuation line\n"
     "  with ``#2360's`` must be retried narrower, so that none begins with ``#``; the same text two spaces in must keep\n"
     "  that line, ``#2360's`` opening no heading there; and the control, the builder with the rule's clause cut from\n"
     "  ``opens()``, must begin a column-0 continuation line with ``#``.\n"),
    ("r35_test_builder.py", 'R32 = Path("tmp/phase16-round32")\nR33 = Path("tmp/phase16-round33")\n', 'R33 = Path("tmp/phase16-round33")\nR34 = Path("tmp/phase16-round34")\n'),
    ("r35_test_builder.py", '    H_R32RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",\n)\n\n\ndef load', FILES34),
    ("r35_test_builder.py", 'new = load(BUILDER, "b34")', 'new = load(BUILDER, "b35")'),
    ("r35_test_builder.py", '    fails += regression("T1", 33, R33, scratch / "tree_36ef", FILES33, scratch)\n    fails += regression("T2", 32, R32, R33 / "orch/tree_1067", FILES32, scratch)',
     '    fails += regression("T1", 34, R34, scratch / "tree_1e5a", FILES34, scratch)\n    fails += regression("T2", 33, R33, R34 / "orch/tree_36ef", FILES33, scratch)'),
    ("r35_test_builder.py", '    for name, mod in (("round 34", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 35", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r35_test_builder.py", 'fails += (not ok) if name == "round 34" else', 'fails += (not ok) if name == "round 35" else'),
    ("r35_test_builder.py", '    for name, mod in (("round 34", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 35", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r35_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 34" else', 'fails += (bad or len(out) < 2) if name == "round 35" else'),
    ("r35_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R33 / "o/r33_spec_build.py")\n    print(f"T5 round 34\'s builder\'s code equals round 33\'s',
     '    equal = code_tree(BUILDER) == code_tree(R34 / "o/r34_spec_build.py")\n    print(f"T5 round 35\'s builder\'s code equals round 34\'s'),
    ("r35_test_builder.py", 'nohash = load(BUILDER, "b34_no_column0_hash")', 'nohash = load(BUILDER, "b35_no_column0_hash")'),
    ("r35_test_builder.py", '(("round 34, column 0", new, "", False), ("round 34, two spaces in", new, "  ", True),', '(("round 35, column 0", new, "", False), ("round 35, two spaces in", new, "  ", True),'),
    # the gate script
    ("r35_rebuild_and_gate.bash",
     "# Round 34 (orchestrator): restore the pass's 8 files from 1e5ac104, rebuild with the measured figures, reapply,\n"
     "# replay on 1e5ac104's files, and rerun the fast gates. Round 33's r33_rebuild_and_gate.bash moved one round on: its\n"
     "# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out, with one line\n"
     "# added that counts gate G-TMP's lines on the branch's paths by main's checker and baseline (copies); the marker\n",
     "# Round 35 (orchestrator): restore the pass's 6 files from 9645cbbc, rebuild with the measured figures, reapply,\n"
     "# replay on 9645cbbc's files, and rerun the fast gates. Round 34's r34_rebuild_and_gate.bash moved one round on: its\n"
     "# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out; round 34's\n"
     "# line counting gate G-TMP's lines on the branch's paths by main's checker and baseline (copies) is kept; the marker\n"),
    ("r35_rebuild_and_gate.bash", "BASE=1e5ac104", "BASE=9645cbbc"),
    ("r35_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py", "P=util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py"),
    ("r35_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r34.py"', 'cp "$P" "$RP/pass_r35.py"'),
    ("r35_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r34.py > ../r35_replay_run.txt 2>&1 && ! python3 -B pass_r34.py >', '(cd "$RP" && python3 -B pass_r35.py > ../r35_replay_run.txt 2>&1 && ! python3 -B pass_r35.py >'),
    ("r35_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round34.md"', 'grep -v "validator_reports_phase16_port_round35.md"'),
    # the fill tool
    ("r35_fill_facts.py", '"""Fill round 34\'s own figures', '"""Fill round 35\'s own figures'),
    ("r35_fill_facts.py",
     "Edited after the move by the session that writes round 34's pass, which found, from its fork's return, that the\n"
     "fork's drafts of the spec's three sources carry the final read's time, the landing's figures and the G-TMP count as\n"
     "placeholders, which round 33's fill, reaching the record and the archive section only, would have left in the pass;\n"
     "the drafts were renamed as those three templates, and this fill writes the sources the build tool reads. Its moved\n"
     "form is ``orch/pre_hand/r35_fill_facts.py.moved.txt``.\n",
     "Round 34's ``r34_fill_facts.py`` with its round words moved to round 35. Round 34's session had edited it after\n"
     "round 34's move, having found from its fork's return that the fork's drafts of the spec's three sources carry the\n"
     "final read's time, the landing's figures and the G-TMP count as placeholders, which round 33's fill, reaching the\n"
     "record and the archive section only, would have left in the pass; the drafts were renamed as those three\n"
     "templates, and this fill writes the sources the build tool reads. Its form before that edit is\n"
     "``tmp/phase16-round34/orch/pre_hand/r34_fill_facts.py.moved.txt``.\n"),
    # the JSON fill tool
    ("r35_fill_json.py", '"""Round 34 (orchestrator): run', '"""Round 35 (orchestrator): run'),
    ("r35_fill_json.py", "Written new by the session that wrote round 33's pass; its round\nwords moved to round 34. Usage, from the juniper-ml worktree root:",
     "Written new by the session that wrote round 33's pass; its round\nwords moved to round 34, then to round 35. Usage, from the juniper-ml worktree root:"),
    # the G-TMP count tool's docstring (added for the second run; its code is not moved)
    ("r35_gtmp_branch_count.py", '"""Round 34 (orchestrator): count the lines', '"""Round 35 (orchestrator): count the lines'),
    ("r35_gtmp_branch_count.py",
     "Edited by the session that writes round 34's pass: its first form's pass pattern missed the pre-launch pass's file,\n"
     "``2026-11-13_phase16_ledger_round34_prelaunch_corrections.py``, which it counted under the rest (Lane 16P-R34A's NIT\n"
     "9); its totals are unchanged, that file only moving from the rest to the passes. That form is\n"
     "``orch/pre_hand/r35_gtmp_branch_count.py.txt``.\n",
     "Round 34's ``r34_gtmp_branch_count.py``, its round words moved to round 35 by round 35's move tool; round 35's\n"
     "pre-launch pass ran it as the copy tool copied it (that form is ``orch/pre_move/r35_gtmp_branch_count.py``).\n"
     "Round 34's session had edited it: its first form's pass pattern missed round 34's pre-launch pass's file,\n"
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
