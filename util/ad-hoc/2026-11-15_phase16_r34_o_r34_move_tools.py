# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_move_tools.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Move round 33's copied tools one round on, as the round-34 reports-in handoff's step 3 asks
(``HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md``): the pass builder (its docstring, ``PASS``,
``FILES``, eight: round 33's ten less the round-30, round-31 and round-32 reports-in handoffs, which round 34 leaves,
plus the round-33 reports-in handoff, whose banner it corrects; its comment on how its own figures are filled; the
``R34_RECORD`` / ``R34_ARCHIVE`` constants; and its test for an unfilled ``@@NAME@@``, now a pattern, where round
33's read only the odd pieces of the text split at ``@@``, Lane 16P-R34A's NIT 21), the spec builder's docstring (its
round words and its paragraph on that move), the builder test (T1 round 33's spec on ``36ef1019``'s ten files, T2
round 32's on round 33's ``tree_1067/``, T2b round 25's, T5 against round 33's builder, ``R31`` dropped, and a new
T6 for the column-0 ``#`` rule, Lane 16P-R34A's calls), the gate script (base ``1e5ac104``, the replay copy
``pass_r34.py``, the OVER filter on round 34's report archive, and a new line that counts gate G-TMP's lines on the
branch's paths by ``r34_gtmp_branch_count.py``), the fill tool (its round words and the same pattern) and the JSON
fill tool's round words. Round 33's ``r33_move_tools.py`` with its moves rewritten for round 34, written whole by the
session that writes round 34's pass (its copied form is ``tmp/phase16-round34/orch/pre_hand/r34_move_tools.py.txt``;
the six tools' pre-move copies are ``orch/pre_move/``). Its first run, at 2026-11-15 00:58:02Z, left one line of the
JSON fill tool's docstring 143 characters wide; that move was rewrapped and the tool run again on the pre-move copies
(the first run's form, its six tools and its output are kept in ``orch/move_run1/``). Each old text must occur exactly
once in its file, in order, or nothing is written. The pass is named by its creation date, 2026-11-15. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_move_tools.py [--check]
"""

import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
D = "prompts/thread-handoff_automated-prompts"

OLD_FILES = (
    '    f"H_R30RP={D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",\n'
    '    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    f"H_R31RP={D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",\n'
    '    f"H_R31F={D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",\n'
    '    f"H_R32RP={D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",\n'
    ']'
)
NEW_FILES = (
    '    f"H_R30F={D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    f"H_R31F={D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",\n'
    '    f"H_R33RP={D}/HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md",\n'
    ']'
)

T6_CODE = (
    "    fails += not equal\n"
    "\n"
    "    # T6: the column-0 ``#`` rule (Lane 16P-R34A's calls). At column 0 a wrap that would begin a continuation line\n"
    "    # with ``#2360's`` is retried narrower; two spaces in, that line is kept; the control has the rule's clause cut.\n"
    '    nohash = load(BUILDER, "b34_no_column0_hash")\n'
    "    nohash.opens = lambda body, _rest: bool(nohash.OPENS.match(body))\n"
    "    hashed_text = \"aaaa bbbb cccc dddd #2360's eeee\"\n"
    '    for name, mod, ind, want in (("round 34, column 0", new, "", False), ("round 34, two spaces in", new, "  ", True), ("control, column 0", nohash, "", True)):\n'
    "        mod.STOPS.clear()\n"
    "        width = 20 + len(ind)\n"
    "        _end, out, _p = quiet_grow(mod, [ind + hashed_text], 1, 1, ind, ind, width, [], 1)\n"
    '        hashed = any(ln[len(ind):].startswith("#") for ln in out[1:])\n'
    "        print(f\"T6 {name}: wrapped at most {width} as {out!r}: a continuation line begins with '#': {hashed} (expected {want})\")\n"
    "        fails += hashed != want\n"
    "\n"
    "    print(f\"{'PASS' if not fails else 'FAIL'}"
)

FILES33 = (
    '    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",\n)\n'
    "# Round 33's ten: the five common files, and five handoffs.\n"
    "FILES33 = dict(\n    COMMON,\n"
    '    H_R30RP=f"{D}/HANDOFF_2026-11-07_canopy-phase16-round30-reports-in-pass-next.md",\n'
    '    H_R30F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md",\n'
    '    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",\n'
    '    H_R31F=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md",\n'
    '    H_R32RP=f"{D}/HANDOFF_2026-11-09_canopy-phase16-round32-reports-in-pass-next.md",\n)\n\n\ndef load'
)

GTMP_LINE = (
    'git diff --cached --name-only f694a450 > "$R/r34_pr_paths.txt"; echo "PR paths $(wc -l < "$R/r34_pr_paths.txt")"\n'
    "G=$R/pass_facts/gtmp_main\n"
    'python3 -B tmp/phase16-round34/o/r34_gtmp_branch_count.py "$G/tmp_path_literal_check.py" "$G/tmp_path_literal_baseline.json" "$R/r34_pr_paths.txt" > "$R/r34_gtmp_branch_count.txt" 2>&1; echo "G-TMP: $(sed -n 3,6p "$R/r34_gtmp_branch_count.txt" | tr -s \' \\n\' \' \')"\n'
)

MOVES = [
    # the pass builder
    ("r34_build_pass.py",
     '"""Build round 33\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by round\n'
     "19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r34_wrap_q.py``, build the spec with\n"
     "``r34_spec_build.py`` (round 32's builder, its docstring's round words moved, its paragraph on that move rewritten\n"
     "and two slips in it corrected), assemble the template, run round 15's generator, and check the pass. Round 32's\n"
     "``r32_build_pass.py`` with its paths, its file constants (the ten the spec uses: round 32's nine less the round-25\n"
     "frozen and round-28 reports-in handoffs, which round 33 leaves, plus the round-30 reports-in, round-31 frozen and\n"
     "round-32 reports-in handoffs, whose banners it corrects), its names and its comment on its own figures moved to\n"
     "round 33. Run from the juniper-ml worktree root:\n",
     '"""Build round 34\'s pass: fill the record\'s and the archive section\'s figures BEFORE wrapping them, wrap both by round\n'
     "19's ``r19_wrap_items.py``, fill and wrap the pass's docstring by ``r34_wrap_q.py``, build the spec with\n"
     "``r34_spec_build.py`` (round 33's builder, its docstring's round words moved and its paragraph on that move\n"
     "rewritten), assemble the template, run round 15's generator, and check the pass. Round 33's ``r33_build_pass.py``\n"
     "with its paths, its file constants (the eight the spec uses: round 33's ten less the round-30, round-31 and\n"
     "round-32 reports-in handoffs, which round 34 leaves, plus the round-33 reports-in handoff, whose banner it\n"
     "corrects), its names and its comment on its own figures moved to round 34, and its test for a figure left unfilled\n"
     "made whole: it finds every ``@@NAME@@`` by a pattern, where round 33's read only the odd pieces of the text split\n"
     "at ``@@``, so that a name after an odd number of other ``@@`` went unseen (Lane 16P-R34A's NIT 21, of the\n"
     "pre-launch pass's builder, whose ``placeholders()`` read the same way). Run from the juniper-ml worktree root:\n"),
    ("r34_build_pass.py", "import subprocess  # nosec B404 - runs repository scripts with fixed argv\n", "import re\nimport subprocess  # nosec B404 - runs repository scripts with fixed argv\n"),
    ("r34_build_pass.py", 'PASS = Path("util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py")', 'PASS = Path("util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py")'),
    ("r34_build_pass.py", OLD_FILES, NEW_FILES),
    ("r34_build_pass.py",
     'SOURCES = ("r34_src_h1025.txt", "r34_src_ledger.txt", "r34_src_rest.txt")\n',
     'SOURCES = ("r34_src_h1025.txt", "r34_src_ledger.txt", "r34_src_rest.txt")\n'
     "# Every unfilled name, whatever stands before it (Lane 16P-R34A's NIT 21).\n"
     'PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")\n'),
    ("r34_build_pass.py",
     "    # Round 33's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r34_fill_facts.py before the final build, as round 32's were, though its comment said by hand (Lane 16P-R33A's\n"
     "    # NIT 3); any left unfilled stop the build.\n"
     '    left += sorted(set(tok for tok in text.split("@@")[1::2] if tok and tok.isupper() and f"@@{tok}@@" in text))\n',
     "    # Round 34's own figures (the final facts and lane o's label and fixes) are filled into the sources by\n"
     "    # r34_fill_facts.py before the final build, as round 33's were; any left unfilled stop the build.\n"
     "    left += sorted(set(PLACEHOLDER.findall(text)))\n"),
    ("r34_build_pass.py", "mid += 'R33_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR33_ARCHIVE = \"\"\"\\n'", "mid += 'R34_RECORD = \"\"\"\\n' + record + '\"\"\"\\n\\nR34_ARCHIVE = \"\"\"\\n'"),
    # the spec builder's docstring
    ("r34_spec_build.py", '"""Build round 33\'s spec for', '"""Build round 34\'s spec for'),
    ("r34_spec_build.py",
     "Round 33's builder is round 32's, its docstring's round words moved to round 33, this paragraph rewritten and two\n"
     "slips corrected. Round 32's paragraph, correcting where a ``GROW`` window stops growing (Lane 16P-R32A's NIT 13),\n"
     "dated that code to round 21, where round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1): a line\n"
     "indented deeper than ``rest`` stops a window, and so does the first line of the next ``GROW``, ``WIN`` or\n"
     "``SUBLINES`` block in the same file, an ``EXACT`` block being no limit. Round 32's move also left a hand break in\n"
     "the ``GROW`` item below (Lane 16P-R33A's NIT 2). Each round's builder from 27 to 32 was its predecessor's, its round\n"
     "words moved and its paragraph rewritten; round 27's paragraph had corrected round 26's \"and nothing else\" (Lane\n"
     "16P-R27A's NIT 8). The code is round 32's, which is that of rounds 26 to 31.",
     "Round 34's builder is round 33's, its docstring's round words moved to round 34 and this paragraph rewritten.\n"
     "Round 33's paragraph had corrected two slips: round 32's had dated the code that stops a window to round 21, where\n"
     "round 20's builder, the first, already had it (Lane 16P-R33A's NIT 1), and round 32's move had left a hand break in\n"
     "the ``GROW`` item below (its NIT 2). Round 34's pre-launch pass used round 33's builder unmoved. Each round's\n"
     "builder from 27 to 33 was its predecessor's, its round words moved and its paragraph rewritten; round 27's\n"
     "paragraph had corrected round 26's \"and nothing else\" (Lane 16P-R27A's NIT 8). The code is round 33's, which is\n"
     "that of rounds 26 to 32. The column-0 ``#`` rule (round 21's, in ``opens()``, below) is now tested, by the builder\n"
     "test's T6 (Lane 16P-R34A's calls)."),
    # the builder test
    ("r34_test_builder.py",
     '"""Test round 33\'s spec builder before use (the round-33 reports-in handoff\'s step 3), against round 32\'s, 31\'s, 25\'s\n'
     "and 22's. Round 32's test moved one round on: T1 rebuilds round 32's spec, T2 round 31's, and T2b keeps round 25's\n"
     "spec, because it is the only spec with a ``max end`` window (none of rounds 26 to 32 printed one); T5 compares against\n"
     "round 32's builder.",
     '"""Test round 34\'s spec builder before use (the round-34 reports-in handoff\'s step 3), against round 33\'s, 32\'s, 25\'s\n'
     "and 22's. Round 33's test moved one round on: T1 rebuilds round 33's spec, T2 round 32's, and T2b keeps round 25's\n"
     "spec, because it is the only round pass's spec with a ``max end`` window (none of rounds 26 to 33 printed one; round\n"
     "34's pre-launch pass printed one, for h1025's ``:41-42`` at ``4963cb52``); T5 compares against round 33's builder;\n"
     "and T6, new, tests the column-0 ``#`` rule."),
    ("r34_test_builder.py",
     "- T1, regression: run on round 32's own source spec (``tmp/phase16-round32/orch/r32_spec_src.txt``) with its 9 files\n"
     "  as they were at ``1067347f`` (extracted to ``tmp/phase16-round34/orch/tree_1067/``), it must write round 32's spec\n"
     "  byte for byte, and every window's stop it prints must be the one round 32's own build printed\n"
     "  (``tmp/phase16-round32/orch/r32_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 31's source spec with its 10 files at ``36f40700`` (round 32's\n"
     "  ``tmp/phase16-round32/orch/tree_36f4/``), it must write round 31's spec byte for byte, every stop the one round\n"
     "  31's build printed (``tmp/phase16-round31/orch/r31_build_stdout.txt``).",
     "- T1, regression: run on round 33's own source spec (``tmp/phase16-round33/orch/r33_spec_src.txt``) with its 10 files\n"
     "  as they were at ``36ef1019`` (extracted to ``tmp/phase16-round34/orch/tree_36ef/``), it must write round 33's spec\n"
     "  byte for byte, and every window's stop it prints must be the one round 33's own build printed\n"
     "  (``tmp/phase16-round33/orch/r33_build_stdout.txt``), through the builder's own ``main()``.\n"
     "- T2, regression: run on round 32's source spec with its 9 files at ``1067347f`` (round 33's\n"
     "  ``tmp/phase16-round33/orch/tree_1067/``), it must write round 32's spec byte for byte, every stop the one round\n"
     "  32's build printed (``tmp/phase16-round32/orch/r32_build_stdout.txt``)."),
    ("r34_test_builder.py",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 32's, so the copy changed no\n"
     "  behaviour.\n",
     "- T5: the builder's code, its module docstring dropped, parses to the same tree as round 33's, so the copy changed no\n"
     "  behaviour.\n"
     "- T6, the column-0 ``#`` rule (Lane 16P-R34A's calls: the pre-launch pass's two narrower retries came from it, and\n"
     "  no test covered it): a window at column 0 whose wrap would begin a continuation line with ``#2360's`` must be\n"
     "  retried narrower, so that none begins with ``#``; the same text two spaces in must keep that line, ``#2360's``\n"
     "  opening no heading there; and the control, the builder with the rule's clause cut from ``opens()``, must begin a\n"
     "  column-0 continuation line with ``#``.\n"),
    ("r34_test_builder.py", 'R31 = Path("tmp/phase16-round31")\nR32 = Path("tmp/phase16-round32")\n', 'R32 = Path("tmp/phase16-round32")\nR33 = Path("tmp/phase16-round33")\n'),
    ("r34_test_builder.py", '    H_R31RP=f"{D}/HANDOFF_2026-11-08_canopy-phase16-round31-reports-in-pass-next.md",\n)\n\n\ndef load', FILES33),
    ("r34_test_builder.py", 'new = load(BUILDER, "b33")', 'new = load(BUILDER, "b34")'),
    ("r34_test_builder.py", '    fails += regression("T1", 32, R32, scratch / "tree_1067", FILES32, scratch)\n    fails += regression("T2", 31, R31, R32 / "orch/tree_36f4", FILES31, scratch)',
     '    fails += regression("T1", 33, R33, scratch / "tree_36ef", FILES33, scratch)\n    fails += regression("T2", 32, R32, R33 / "orch/tree_1067", FILES32, scratch)'),
    ("r34_test_builder.py", '    for name, mod in (("round 33", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,', '    for name, mod in (("round 34", new), ("round 22", old)):\n        mod.STOPS.clear()\n        end,'),
    ("r34_test_builder.py", 'fails += (not ok) if name == "round 33" else', 'fails += (not ok) if name == "round 34" else'),
    ("r34_test_builder.py", '    for name, mod in (("round 33", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,', '    for name, mod in (("round 34", new), ("round 22", old)):\n        mod.STOPS.clear()\n        _end,'),
    ("r34_test_builder.py", 'fails += (bad or len(out) < 2) if name == "round 33" else', 'fails += (bad or len(out) < 2) if name == "round 34" else'),
    ("r34_test_builder.py", '    equal = code_tree(BUILDER) == code_tree(R32 / "o/r32_spec_build.py")\n    print(f"T5 round 33\'s builder\'s code equals round 32\'s',
     '    equal = code_tree(BUILDER) == code_tree(R33 / "o/r33_spec_build.py")\n    print(f"T5 round 34\'s builder\'s code equals round 33\'s'),
    ("r34_test_builder.py", "    fails += not equal\n\n    print(f\"{'PASS' if not fails else 'FAIL'}", T6_CODE),
    # the gate script
    ("r34_rebuild_and_gate.bash", "# Round 33 (orchestrator): restore the pass's 10 files from 36ef1019, rebuild with the measured figures, reapply,\n# replay on 36ef1019's files, and rerun the fast gates. Round 32's r32_rebuild_and_gate.bash moved one round on: its\n# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out; the marker\n",
     "# Round 34 (orchestrator): restore the pass's 8 files from 1e5ac104, rebuild with the measured figures, reapply,\n# replay on 1e5ac104's files, and rerun the fast gates. Round 33's r33_rebuild_and_gate.bash moved one round on: its\n# base, its pass, its replay copy's name and the report archive its width gate's OVER filter leaves out, with one line\n# added that counts gate G-TMP's lines on the branch's paths by main's checker and baseline (copies); the marker\n"),
    ("r34_rebuild_and_gate.bash", "BASE=36ef1019", "BASE=1e5ac104"),
    ("r34_rebuild_and_gate.bash", "P=util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py", "P=util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py"),
    ("r34_rebuild_and_gate.bash", 'cp "$P" "$RP/pass_r33.py"', 'cp "$P" "$RP/pass_r34.py"'),
    ("r34_rebuild_and_gate.bash", '(cd "$RP" && python3 -B pass_r33.py > ../r34_replay_run.txt 2>&1 && ! python3 -B pass_r33.py >', '(cd "$RP" && python3 -B pass_r34.py > ../r34_replay_run.txt 2>&1 && ! python3 -B pass_r34.py >'),
    ("r34_rebuild_and_gate.bash", 'git diff --cached --name-only f694a450 > "$R/r34_pr_paths.txt"; echo "PR paths $(wc -l < "$R/r34_pr_paths.txt")"\n', GTMP_LINE),
    ("r34_rebuild_and_gate.bash", 'grep -v "validator_reports_phase16_port_round33.md"', 'grep -v "validator_reports_phase16_port_round34.md"'),
    # the fill tool
    ("r34_fill_facts.py", '"""Fill round 33\'s own figures', '"""Fill round 34\'s own figures'),
    ("r34_fill_facts.py", "import sys\n", "import re\nimport sys\n"),
    ("r34_fill_facts.py", 'BUILDER_KEYS = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")\n',
     'BUILDER_KEYS = ("PRPATHS", "LINKFILES", "ONUM", "OEXCL")\n'
     "# Every unfilled name, whatever stands before it (Lane 16P-R34A's NIT 21).\n"
     'PLACEHOLDER = re.compile(r"@@([A-Z][A-Z0-9_]*)@@")\n'),
    ("r34_fill_facts.py", '        left = sorted(set(t for t in text.split("@@")[1::2] if t.isupper() and t not in BUILDER_KEYS and f"@@{t}@@" in text))\n',
     "        left = sorted(set(t for t in PLACEHOLDER.findall(text) if t not in BUILDER_KEYS))\n"),
    # the JSON fill tool
    ("r34_fill_json.py", '"""Round 33 (orchestrator): run', '"""Round 34 (orchestrator): run'),
    ("r34_fill_json.py", "Written new by the session that writes round 33's pass. Usage, from\nthe juniper-ml worktree root:",
     "Written new by the session that wrote round 33's pass; its round\nwords moved to round 34. Usage, from the juniper-ml worktree root:"),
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
