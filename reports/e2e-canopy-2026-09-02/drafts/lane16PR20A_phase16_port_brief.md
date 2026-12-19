# Lane 16P-R20A — replay and re-derivation of round 19's generated pass, its template's assembly, its wrapped texts, records, probes and its archive redo (Phase 16, round 20)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR20_common_brief.md`,
which is the only working-tree file you may read, apart from round 19's sources named in it, round 18's
`tmp/phase16-round18/` (read-only) and the handoff it names.
Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round20/lane16PR20A/`.

Your entry point is **round 19's pass, the template assembly and generator that wrote it, the wrapping rules that
shaped its hand-written texts, the records the pass writes (round 19's record is the last entry of Phase 16's
Consensus record), round 19's archived probes and orchestrator scripts, and its archive redo**. Show that each does
what it says, and that every figure round 19 introduces is true.

1. **Replay the pass.** Materialise `7b300397`'s copies of the 9 files it touches in a scratch tree, run
   `git show bc31fc3c:util/ad-hoc/2026-10-29_phase16_ledger_round19_corrections.py` there from the tree's root, and
   compare each result byte for byte with `bc31fc3c`'s copy. Say whether its docstring and `--check` are accurate, and
   whether its list of what lies outside the pass is complete against `git diff --name-only 7b300397 bc31fc3c`.
2. **The template and the generator.** Run `git show bc31fc3c:util/ad-hoc/2026-10-29_phase16_r19_o_r19_build_template.py`
   on a scratch copy of the files it reads in `tmp/phase16-round19/orch/` (`template_{head,tail}.txt`,
   `template_mid_static.txt`, `r19_record_wrapped.txt`, `r19_archive_wrapped.txt`), with `1,017 1,704 22`: does it
   reproduce `template_mid.txt` and `pass_r19_template.py.txt` byte for byte? Then run
   `git show bc31fc3c:util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` in a scratch copy on copies of
   `r19_spec.txt` and that template against your `7b300397` tree. Does it reproduce the frozen pass byte for byte, and
   does it copy each old text from its file byte for byte? Run `…_r15_o_word_diff.py` on each changed file: did any
   rewrap change a word other than those the spec's phrases change (a dropped, doubled or reordered word, a changed
   backtick or punctuation)? The generator prints each window's range as it grew (in `7b300397`'s line numbers); the
   hunks of `git diff -U0 7b300397 bc31fc3c` show where they landed. Did any rewrap change a line's indentation, or
   break a list item, a table row or a code span? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py`
   (the Read tool hides indentation).
3. **The wrapped texts.** The generator checks no width in the spec's `EXACT` blocks, and round 19 wrapped them, and
   its record and archive section, by rule.
   - Run `…_r19_o_r19_wrap_spans.py` and `…_r19_o_r19_exact_grow.py` (at `bc31fc3c`) on scratch copies of their
     inputs in `tmp/phase16-round19/orch/`: do they reproduce the `EXACT` blocks the spec holds (h1025's #2360 state
     read and re-arm, the `auto_merge` command, the four banners) byte for byte? Does each block keep its paragraph's
     indentation and width, with no code span split across a line? Say exactly which `--jq` the state read's words
     give, and whether a reader following it gets output with no email address.
   - Run `…_r19_o_r19_wrap_items.py` on copies of `r19_record_src.txt` and `r19_archive_src.txt`: does it reproduce
     `r19_record_wrapped.txt` and `r19_archive_wrapped.txt`, and are round 19's record and the archive record's
     Round 19 section, as frozen, those texts with only the placeholders filled?
   - h1025's Supersedes paragraph has a 120-character line at `bc31fc3c`, where h1025's width gate allows 118 in
     added lines. Did round 19 add it? Is it the only such line round 19 added in the ledger, h1025 or the archive
     record, why did round 19's width gate pass it, and what should it be?
4. **Re-derive every figure, quote and source line the pass adds.** The pass's docstring lists its sources:
   - at `c5350c98` (unchanged at `bc31fc3c`): `e2e_f039_relaunch_canopy.bash:36-41`, `:60-73`, `:76`, `:85-89`,
     `:93`, `:99` and `:102-116`; `e2e_f037_render_census.py:49-50` and `:58-64`; `e2e_seg17_topology_driver.py:119`
     and `:886`; `e2e_f027_redrive.py:61` and `:232-236`; `e2e_m16_glow_instrument.py:132-147` and `:260`;
     `e2e_f039_rebuild_instrument.py:126-141`; `e2e_f039_topoprobe_instrument.py:207-227`;
   - canopy at `7fb3a159`: `src/main.py:118` and `src/logger/logger.py:253-257`; the statement that the trio's canopy
     worked in the canopy primary's `src/` and held its `logs/system.log` open (the trio is now down: judge it from
     the record it cites, and say how a reader can check it now); and that no instrument backup is in the canopy
     primary's git directory;
   - `util/safe_merge.py:69-72` and `:707-716` and `util/reap_pytest_orphans.bash:88-89`, at `f694a450` and on
     `main`; #2360's convention doc §4.4 and §10 and its reaper's `:181` and `:186`, at `96c54b9f`;
   - #2360's stored request, read only through the filters the pass gives: `SQUASH`, its `commitHeadline` the PR's
     title with `(#2360)`; for any field that could hold an email address, print only a boolean;
   - gate G5: 83 files with the rewrite tool's marker (70 of 2026-10-10, six each of rounds 8 and 9, one of round 11)
     and three with a hand edit's; `probe_archive_runs.md`'s round-12 account of round 11's `p06`;
   - the three round handoffs whose verification commands read #2360's `autoMergeRequest` unfiltered; the sections of
     the round-16 handoff that its `:68`, `:116` and `:151` at `7b300397` lie in.

   Then the record's figures: the PR's 1,017 paths (`git diff --name-only f694a450 bc31fc3c`), the link check's 1,704
   files (`tmp/phase16-round19/r19_linkcheck.txt`), the 22 + 7 archived files, the 2,723 excluded (2,721 and 2) and
   their split by blob id (1 / 1, `r19_unrecognised_by_blob.txt`), no predicted CodeQL alert, the 5 G-TMP lines in 2
   files, the 751 archived probes the record gives at `7b300397` (182 and 569), and how many there are at `bc31fc3c`
   (780, 182 and 598, by the orchestrator's count).
5. **The archive redo.** The first runs of round 19's lane archive were redirected into the output files the wrapper
   writes itself; the clobbered outputs and the files those runs archived, moved aside, are in
   `tmp/phase16-round19/o/first_run/`. Do the redone runs' archived files equal the moved-aside ones byte for byte, do
   the redone outputs (`tmp/phase16-round19/r19_archive_{dryrun,run}.txt`) begin with the wrapper's own lines, and do
   round 19's record and the archive record's Round 19 section describe the redo truly?
6. **Round 19's probes and archive.** Each of the 29 new archived files (`…_r19_{a,b,o}_*.py`) compiles, and the
   prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Each lane probe rebuilds from its
   source (`tmp/phase16-round19/lane16PR19A/`, `…/lane16PR19B/`) under the archiver's header with no other edit, and
   each lane-`o` file from `tmp/phase16-round19/o/`. Check `probe_archive_runs.md`'s Round 19 section against the run
   outputs. Does any archived header in `bc31fc3c` name a `/tmp` path the record does not account for? Read the ten
   markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`, the revision `.pre-commit-config.yaml`
   pins) from pre-commit's cached copy under `~/.cache/pre-commit/`, read-only (its `db.db` maps each `repo*`
   directory to its repository and revision): does any file round 19 added hold one whole?
7. **Shape.** Count the cells of every table row in the 9 files against each table's header. Report every line round
   19 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record, or over 140 in the
   parent; for each, say whether it came from a generated window or an `EXACT` block, and whether round 19's width
   gate (`tmp/phase16-round19/r19_added_lines*.txt`, `r19_diff_*.txt`) saw it as it was frozen. Report any added line
   with an odd count of backticks, and any line round 19 added that breaks a sentence over a line shorter than its
   paragraph's wrap without cause. Then grep `bc31fc3c`'s files for every line number round 19's pass and record cite:
   does each still point at what it names?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <bc31fc3c's ledger copied to scratch>`. Expect
   86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
