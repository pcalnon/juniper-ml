# Lane 16P-R18A — replay and re-derivation of round 17's generated pass, its template's assembly, records, probes and the G5 hand edit (Phase 16, round 18)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR18_common_brief.md`,
which is the only working-tree file you may read, apart from round 17's sources named in it.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round18/lane16PR18A/`.

Your entry point is **round 17's pass, the template assembly and generator that wrote it, the records the pass writes
(round 17's record is the last entry of Phase 16's Consensus record), round 17's archived probes and orchestrator
scripts, and the hand edit one of those scripts carries for gate G5**. Show that each does what it says, and that
every figure round 17 introduces is true.

1. **Replay the pass.** Materialise `a2c5572e`'s copies of the 7 files it touches in a scratch tree, run
   `git show 8471c092:util/ad-hoc/2026-10-29_phase16_ledger_round17_corrections.py` there from the tree's root, and
   compare each result byte for byte with `8471c092`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only a2c5572e 8471c092`.
2. **The template and the generator.** Run `git show 8471c092:util/ad-hoc/2026-10-29_phase16_r17_o_r17_build_template.py`
   in a scratch copy on copies of `tmp/phase16-round17/orch/template_{head,mid,tail}.txt`, with `950 1,695 3`: does it
   reproduce `tmp/phase16-round17/orch/pass_r17_template.py.txt` byte for byte? Then run
   `git show 8471c092:util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` in a scratch copy on copies of
   `r17_spec.txt` and that template against your `a2c5572e` tree. Does it reproduce the frozen pass byte for byte, and
   does it copy each old text from its file byte for byte? Run `…_r15_o_word_diff.py` on each changed file: did any
   rewrap change a word other than those the spec's phrases change (a dropped, doubled or reordered word, a changed
   backtick or punctuation)? The generator prints each window's range as it grew (in `a2c5572e`'s line numbers); the
   hunks of `git diff -U0 a2c5572e 8471c092` show where they landed. Did any rewrap change a line's indentation, or
   break a list item, a table row or a code span? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py`
   (the Read tool hides indentation).
3. **Re-derive every figure, quote and source line the pass adds** (the pass's docstring lists its sources), among
   them: at `c5350c98`, `e2e_canopy_leg_restart.bash:36`, `:38`, `:40-42`, `:50-70`, `:96`, `:101`, `:110-111`;
   `e2e_p1wave_redrive.py:80`, `:87-89`, `:643-647`; `e2e_f027_redrive.py:61`, `:232-236`;
   `e2e_seg17_topology_driver.py:119`, `:122-123`; `e2e_m16_glow_instrument.py:55`, `:106`, `:124-128`, `:135`,
   `:260-261`; `e2e_f039_relaunch_canopy.bash:37`, `:60-73`; `e2e_cascor_leg_restart.bash:51`;
   `e2e_cascor_leg_supervise.bash:98`; whether the trio's canopy and each leg pass the leg restart's two checks
   (print booleans only); the three primaries' reflogs and the counts 26 / 16 / 14 and 13 / 6 / 6; the ledger's Phase
   7 (`:7692-7693`) and Phase 8 (`:8205`); canopy `main` at `18a49c85` and `d5b73321`; #2360's checker at `96c54b9f`
   (`:201`) and its convention doc's §10; the G5 tool's and the CodeQL fixer's docstrings. Then the record's figures:
   the PR's 950 paths (`git diff --name-only f694a450 8471c092`), the link check's 1,695 files
   (`tmp/phase16-round17/r17_linkcheck.txt`), the 28 + 5 archived files, the 779 excluded, 750 recognised by content
   and 29 not, and their split by blob id, 24 / 2 / 3 (`r17_unrecognised_by_blob.txt`); the 9 alerts in 7 files; the
   11 G-TMP lines in 3 files; the 691 archived probes at `a2c5572e` (182 and 509), and how many there are at
   `8471c092`.
4. **The G5 hand edit.** `…_r17_o_r17_build_common_brief.py` carries a marker line saying its line 24 was edited by
   hand for G5. Rebuild its archived text from the marker (with the home directory for `<home>`) and compare it with
   its source `tmp/phase16-round17/o/r17_build_common_brief.py` below the archiver's header: is the marker's text
   exact? Does the edited script still reproduce round 17's common brief byte for byte (run it on a scratch copy of
   the tree that holds its inputs, never on the working tree's brief)? Is the edit the kind D12 and rounds 9 and 11's
   hand edits allow, and does the round-17 archive section describe it truly?
5. **Round 17's probes and archive.** Each of the 33 new archived files (`…_r17_{a,b,o}_*.py`) compiles; the prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its source
   (`tmp/phase16-round17/lane16PR17A/`, `…/lane16PR17B/`) under the archiver's header, with no other edit than the
   CodeQL fixer's (seven of lane `a`'s), and each lane-`o` file from `tmp/phase16-round17/o/` (one with the hand
   edit). Check `probe_archive_runs.md`'s Round 17 section against the run outputs: 28 / 0 / 779 / 0, 750 by content
   and 29 not, the 29's split, the fixer's 9 alerts in 7 files, the 11 G-TMP lines at the lines it names (with
   #2360's checker at `96c54b9f` run with `--root` and that head's baseline), and 5 / 0 / 3 / 0 for lane `o`. Does any
   archived header in `8471c092` name a `/tmp` path the record does not account for?
6. **Shape.** Count the cells of every table row in the 7 files and the round-16 handoff against each table's header,
   and report any line round 17 added that is over 512 characters, over 120 in a file wrapped at 120, or over 140 in
   the parent (the PR body draft's bullets are single lines). Report any line round 17 added that breaks a sentence
   over a line shorter than its paragraph's wrap without cause.
7. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <8471c092's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
