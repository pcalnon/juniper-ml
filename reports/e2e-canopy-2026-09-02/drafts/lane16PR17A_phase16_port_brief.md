# Lane 16P-R17A — replay and re-derivation of round 16's generated pass, its template's assembly, records, probes and the CodeQL fixer's docstring (Phase 16, round 17)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR17_common_brief.md`,
which is the only working-tree file you may read, apart from round 16's sources named in it and the handoff this
round runs from (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`).
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round17/lane16PR17A/`.

Your entry point is **round 16's pass, the template assembly and generator that wrote it, the records the pass writes
(round 16's record is the last entry of Phase 16's Consensus record), round 16's archived probes and orchestrator
scripts, and the CodeQL fixer's docstring**. Show that each does what it says, and that every figure round 16
introduces is true.

1. **Replay the pass.** Materialise `cb1186d2`'s copies of the 6 files it touches in a scratch tree, run
   `git show a2c5572e:util/ad-hoc/2026-10-29_phase16_ledger_round16_corrections.py` there from the tree's root, and
   compare each result byte for byte with `a2c5572e`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only cb1186d2 a2c5572e`.
2. **The template and the generator.** Run `git show a2c5572e:util/ad-hoc/2026-10-29_phase16_r16_o_r16_build_template.py`
   in a scratch copy on copies of `tmp/phase16-round16/orch/template_{head,mid,tail}.txt`, with the figures round 16's
   record states: does it reproduce `tmp/phase16-round16/orch/pass_r16_template.py.txt` byte for byte? Then run
   `git show a2c5572e:util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` in a scratch copy on copies of
   `r16_spec.txt` and that template against your `cb1186d2` tree. Does it reproduce the frozen pass byte for byte, or,
   if its output differs, is every difference one round 16 records? Does it copy each old text from its file byte for
   byte? Run `…_r15_o_word_diff.py` on each substitution: did any rewrap change a word other than those the
   substitution meant to change (a dropped, doubled or reordered word, a changed backtick or punctuation)? The
   rewrapped windows at `a2c5572e` are, in the ledger, `:15066-15071`, `:15141-15143`, `:15401-15409` and
   `:15428-15442`; in the parent, O13's `:558-579`; in h1025, the G-TMP step's `:141-150`, `:152-166` and `:168-201`,
   and `:418-427`. Did any rewrap change a line's indentation, or break a list item, a table row or a code span? Print
   the windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
3. **Re-derive every figure, quote and source line the pass adds**, among them (the pass's docstring lists its
   sources): #2360's checker at `96c54b9f` (`tmp/phase16-round12/orch/tmp_path_literal_check_96c54b9f.py`): the
   `baseline: wrote` line (`:199`, `:211`), the `summary:` line (`:236`) and the baseline's shape (`:185`); at
   `c5350c98`, `e2e_p1wave_redrive.py:643-647` and `e2e_canopy_leg_restart.bash:38`, `:110` and `:111`;
   `gh pr merge --help` for `--auto`, `--body-file` and `--disable-auto`; canopy `main` at `7fb3a159`; the G5 tool's
   docstring (`:36-38`); cascor's two children's pids, 2904570 and 2904571, by `ps -o pid=,ppid=,lstart=` (print no
   command line). Then the record's figures: the PR's 911 paths (`git diff --name-only f694a450 a2c5572e`), the link
   check's 1,690 files (`tmp/phase16-round16/r16_linkcheck.txt`), the 13 + 4 archived files, the 6,966 excluded, 6,850
   recognised by content and 116 not, and their split by blob id, 78 / 1 / 37 (`r16_unrecognised_by_blob.txt`); the 4
   G-TMP lines in 3 files; the 674 archived probes at `cb1186d2` (182 and 492), and how many there are at
   `a2c5572e`.
4. **The CodeQL fixer's docstring.** Round 16 changed it to name the layouts its `empty-except` rule refuses. Run its
   `--self-test` (22 of 22). Is each layout the docstring names one the code refuses, and does the code refuse any
   layout it does not name? Is the rest of the docstring still true of the code?
5. **Round 16's probes and archive.** Each of the 17 new archived files (`…_r16_{a,b,o}_*.py`) compiles; the prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its source
   (`tmp/phase16-round16/lane16PR16A/`, `…/lane16PR16B/`) under the archiver's header, with no other edit than the
   CodeQL fixer's (lane `b`'s `p01`, an unused `import sys` dropped), and each lane-`o` file from
   `tmp/phase16-round16/o/`. Check `probe_archive_runs.md`'s Round 16 section against the run outputs: 13 / 0 / 6,966
   / 0, 6,850 by content and 116 not, the 116's split, the fixer's 1 alert in 1 file, the 4 G-TMP lines at the lines
   it names (with #2360's checker at `96c54b9f` run with `--root` and that head's baseline), and 4 / 0 / 0 / 0 for lane
   `o`. Do the 13 lane probes' headers begin with the label the record says ("Phase 16 review, round 16, Lane …"), not
   the doubled prefix of the discarded first run? Does any archived header in `a2c5572e` name a `/tmp` path the
   section does not list?
6. **Shape.** Count the cells of every table row in the 6 files against each table's header, and report any line the
   pass added that is over 512 characters, or over 120 in a file wrapped at 120 (the parent is wrapped near 140; the
   PR body draft's bullets are single lines). Report any line the pass added that breaks a sentence over a line
   shorter than its paragraph's wrap without cause.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <a2c5572e's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
