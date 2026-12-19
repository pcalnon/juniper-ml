# Lane 16P-R16A — replay and re-derivation of round 15's generated pass, records, probes, the CodeQL fixer's `empty-except` rule and the G5 tool's docstring (Phase 16, round 16)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR16_common_brief.md`,
which is the only working-tree file you may read, apart from round 15's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round16/lane16PR16A/`.

Your entry point is **round 15's pass and the generator that wrote it, the records the pass writes (round 15's record
is the last entry of Phase 16's Consensus record), round 15's archived probes and orchestrator scripts, round 14's
three scripts archived in round 15, the CodeQL fixer's new `empty-except` rule and the G5 tool's docstring**. Show
that each does what it says, and that every figure round 15 introduces is true.

1. **Replay the pass.** Materialise `216b4985`'s copies of the 6 files it touches in a scratch tree, run
   `git show cb1186d2:util/ad-hoc/2026-10-28_phase16_ledger_round15_corrections.py` there from the tree's root, and
   compare each result byte for byte with `cb1186d2`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 216b4985 cb1186d2`.
2. **The generator.** Run `git show cb1186d2:util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` in a scratch copy
   on `tmp/phase16-round15/orch/r15_spec.txt` and `pass_r15_template.py.txt` (copied to scratch) against your
   `216b4985` tree. Does it reproduce the frozen pass byte for byte, or, if its output differs, is every difference
   explained by the hand edits round 15 records? Does it copy each old text from its file byte for byte, as its
   docstring says? Run `…_r15_o_word_diff.py` on each substitution: did any rewrap change a word other than those the
   substitution meant to change (a dropped, doubled or reordered word, a changed backtick or punctuation)? Did any
   rewrap change a line's indentation, or break a list item, a table row or a code span?
3. **Re-derive every figure, quote and source line the pass adds**, among them (the pass's docstring lists its
   sources): #2360's `squash_merge_commit_message` (`COMMIT_MESSAGES`), its auto-merge's stored body and `edb1d0fe`'s
   line 28 ("G-TMP whole scope PASS (2656 files, 452 lines)"); its CHANGELOG entry's "(227 suites)" (`:24`) and the 228
   it must read; its convention doc's §10 (`:321`) and PR body's follow-up 2 (`:74`);
   `util/isolated_stack.bash:122-126`; at `c5350c98`, `e2e_w3_params_driver.py:45`, `e2e_p1wave_redrive.py:85`, `:87-89` and `:642`,
   `e2e_m16_glow_instrument.py:261`, `e2e_seg17_topology_driver.py:122-123`, `:761`, `:1009` and `:1974`; at
   `c77b7be5`, the seven scripts whose run-directory default follows `TMPDIR`, and the leg launcher's three temp-root
   lines against the one #2360's baseline allows it; the leg launcher at `f694a450` (`:53`, `:64`, the `.sha` named at
   `:110` and written at `:115`); the 630 archived probes at `216b4985` (182 `2026-10-10_phase12_r<N>_*` and 448
   `2026-10-2X_phase16_r<N>_<lane>_*`), and how many there are at `cb1186d2`.
4. **The CodeQL fixer's `empty-except` rule.** Run its `--self-test` (22 of 22) and read its six new cases. Does the
   rule comment a lone `pass` handler, on its own line and on the `except` line, and refuse every other body? Build
   near-misses in scratch (a `pass` with a trailing comment, an `except` with `pass` and a docstring, a nested
   handler, a `try` inside a `with`, `except*`, a handler body of `...`): can it comment something it should not, or
   leave an alert the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) still predicts? Is it
   idempotent on its own output?
5. **The G5 tool's docstring.** Its self-test bullet counts 18 checks, and the fourth refusal is described as wide as
   it checks: is each true against the code and the self-test's cases? Run `--self-test` (18 of 18), check that every
   file in `cb1186d2` carrying the tool's marker rebuilds exactly (`rewrite(reverse(f)) == f`; 83 at `216b4985`, how
   many now?), and that its `--check` finds nothing in the archived probes at `cb1186d2`.
6. **Round 15's probes and archive.** Each of the 44 new archived files (`…_r15_{a,b,o}_*.py` and the three
   `…_r14_o_r14_*.py`) compiles; the prescreen is silent on them. Each lane probe rebuilds from its source
   (`tmp/phase16-round15/lane16PR15A/`, `…/lane16PR15B/`) under the archiver's header, with no other edit than the
   CodeQL fixer's and the G5 rewrite's, if any; each lane-`o` file from `tmp/phase16-round15/orch/` and round 14's
   three from `tmp/phase16-round14/orch/`. Check `probe_archive_runs.md`'s Round 15 section against the run outputs:
   38 / 0 / 2,467 / 0 for the lanes, 2,462 by content and 5 not, each of the 5 the file it names; the fixer's 6 alerts
   in 4 files, 3 of them `empty-except`; the 6 G-TMP lines in 3 files at the lines it names, with #2360's checker at
   `96c54b9f` run with `--root` and that head's baseline; 3 / 0 / 6 / 0 for round 14's three and 3 / 0 / 0 / 0 for
   lane `o`; and its 24 archived headers naming `/tmp`. Does any archived header in `cb1186d2` name a `/tmp` path that
   section does not list?
7. **Shape.** Count the cells of every table row in the 6 files against each table's header, and report any line the
   pass added that is over 512 characters, or over 120 in a file wrapped at 120 (the parent is wrapped near 140; the
   PR body draft's bullets are single lines). Report any line the pass added that breaks a sentence over a line
   shorter than its paragraph's wrap without cause.
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <cb1186d2's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
