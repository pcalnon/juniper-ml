# Lane 16P-R32A — replay and re-derivation of round 31's generated pass, its builder, test and template, the fork's drafts, its filled and wrapped texts, records, archive section, probes, lane `o`, its hand-archived gate script, and the seven banners (Phase 16, round 32)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR32_common_brief.md`,
which, with this brief and r31f, are the only working-tree files you may read, apart from round 31's sources named
in it, rounds 19 to 30's `tmp/phase16-round19/` to `tmp/phase16-round30/` (read-only), the files under
`tmp/phase16-round32/orch/` and `tmp/phase16-round32/o/` that it names, the trio's log copies' `MANIFEST.tsv` and
`README.md` it names, and the handoffs it names. Your scratch directory is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round32/lane16PR32A/`.

Your entry point is **round 31's pass, the spec builder, its test, the fill, the template assembly and generator that
wrote it, the fork that re-derived round 31's findings and drafted the spec's three sources, the rules that wrapped
and grew its windows, the records the pass writes (round 31's record is the last entry of Phase 16's Consensus record,
and the archive record's Round 31 section), round 31's archived probes, orchestrator scripts and hand-archived gate
script, and the seven banners round 31 wrote or changed (five in the pass, two outside it)**. Show that each does what
it says, and that every figure round 31 introduces is true. Several of the items below put to you a call the
orchestrator of round 31 made: judge each.

1. **Replay the pass.** Materialise `36f40700`'s copies of the 10 files it touches in a scratch tree, run
   `git show 1067347f:util/ad-hoc/2026-11-08_phase16_ledger_round31_corrections.py` there from the tree's root, and
   compare each result byte for byte with `1067347f`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly, and whether its list
   of what lies outside the pass is complete against `git diff --name-only 36f40700 1067347f`.
2. **The spec builder, its test, the fill, the template and the generator.** In a scratch root that holds `36f40700`'s
   10 files at their paths, copies of `tmp/phase16-round31/orch/`'s inputs (`r31_src_{h1025,ledger,rest}.txt`,
   `r31_{record,archive}_src.txt`, `template_{head,tail}.txt`, `template_doc_src.txt`, `template_mid_consts.txt`) at
   the same relative paths, round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and
   `1067347f`'s copies of the generator, of `…_r31_o_r31_spec_build.py` (as
   `tmp/phase16-round31/o/r31_spec_build.py`), of `…_r31_o_r31_wrap_q.py` (as `tmp/phase16-round31/o/r31_wrap_q.py`)
   and of `…_r31_o_r31_build_pass.py`, run the build with `1,850 1,770 62 0`. Does it reproduce `r31_spec.txt`,
   `pass_r31_template.py.txt`, `r31_{record,archive}_wrapped.txt`, `template_doc_wrapped.txt`, `r31_build_stdout.txt`
   and the frozen pass byte for byte? The orchestrator's call: `…_r31_o_r31_move_tools.py`, rewritten for this pass,
   moved six of the copied tools one round on (30 replacements, each required to match once;
   `orch/r31_move_tools_stdout.txt`, the pre-move copies in `orch/pre_move/`), among them the build tool's file set,
   grown to the ten files its spec uses; after it, `r31_archive_o.py`'s round argument, which the copy had kept at 30,
   and its docstring were moved by hand (`orch/r31_archive_o_hand_edit_diff.txt`), and the move tool's one line over
   512 was split in two with an explicit `+`, its replay on the pre-move copies (`orch/move_replay/`) then reproducing
   the other five tools byte for byte. Does the archived build tool declare those ten and no other, does the pass
   declare and use each of them, does the replay show what the archive record says, and does the archive record say
   truly what was done by hand?
   - **The fork's drafts.** A fork of the session that wrote the pass re-derived round 31's findings
     (`tmp/phase16-round31/orch/r31_findings_rederived.md`) and drafted the spec's three sources
     (`r31_src_{h1025,ledger,rest}.txt`), with eleven probes of its own (`orch/fork_rd/`, archived as
     `…_r31_o_r31_rd_*.py`). Does the findings file re-derive each round-31 finding as round 31's record states it?
     Does each archived `r31_rd_*` equal its `fork_rd/` source below the archiver's three header lines? Does the
     record or the archive section give to the orchestrator anything that was the fork's, or the reverse, and does the
     record say that a fork drafted the sources?
   - **The fill.** The record's source is a template assembled from `r31_record_part{1,2}.txt`
     (`r31_record_src_tmpl.txt`), the archive section's is `r31_archive_src_tmpl.txt`, and the archived
     `…_r31_o_r31_fill_facts.py` filled both (`r31_{record,archive}_src.txt`), its final values in
     `r31_fill_values_final.json`. Do the two parts make the template? Does the tool, given the values, reproduce both
     filled sources byte for byte, and does each value match what round 31's sources show (the pass's re-reads in
     `pass_facts/`, the sweeps it names, lane `o`'s label in `orch/r31_o_label.txt`, its archive's outputs in `o/` and
     its fixes in `orch/r31_o_codeql_fix.txt`)?
   - **The builder and its test.** Round 31's builder is round 30's with its docstring's round words moved and its
     paragraph on that move rewritten. Diff the two archived builders (`…_r30_o_r30_spec_build.py`,
     `…_r31_o_r31_spec_build.py`): did anything but the docstring change, and is the new paragraph true? Does
     `…_r31_o_r31_test_builder.py` test what its docstring says (T1, T2, T2b, T3 to T5)? Its T1 rebuilds round 30's
     spec from `63129d40`'s files in `tmp/phase16-round31/orch/tree_6312/`: do those equal `63129d40`'s, and would T1
     fail if a stop changed? Rerun the test from a scratch copy only (run in the worktree, it rewrites round 31's kept
     specs), and compare its output with `tmp/phase16-round31/orch/r31_test_builder_stdout.txt`; was that output kept
     before the first build (its file time against the first build trial's)?
   - **The windows** (`r31_build_stdout.txt` lists them, at `36f40700`): h1025 `:87-98` (its G5 paragraph),
     `:147-148`, `:178-249` (its G-TMP step among them), `:593-596`, `:766-768` and `:793-797`; the ledger
     `:14242-14247` (its Instruments), `:16122-16129`, `:16246-16251`, `:16371-16378`, `:16532-16534`, `:16681-16690`,
     `:16730`, `:16751-16752`, `:16779`, `:16790-16800`, `:16802-16816`, `:16824-16855`, `:16875-16876`,
     `:16880-16882`, `:16891-16892`, `:16901-16904` and `:17341-17345`; the parent `:521` and `:579-614` (its O13);
     the archive record `:1251-1261`, `:1291-1294` and `:1304-1330`; and the banners' (r25f `:22-32`, r28rp `:18-20`,
     r29rp `:11-20`, r29f `:12-14` and `:16-18`, r30rp `:8-16`). For each: is its old text verbatim from its file, did
     it grow as the builder's docstring says, and does its new text hold exactly the old words with only the block's
     phrase pairs changed? Round 31 kept no word diffs (round 30 had kept `orch/r30_worddiff_{h1025,rest}.txt`) and
     never ran `…_r31_o_r31_block_words.py`, which prints each block's changed words: run a scratch copy on
     `r31_spec.txt`. Did any rewrap change a line's indentation, merge a list item, touch a table row, a fence or a
     heading, or split a code span? Is any short line left at a window's start or end where the next text fits, and do
     any two windows touch? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides
     indentation). The orchestrator's call: the no-seam rule made long rewraps (h1025 `:178-249`, 72 lines to 78, the
     parent's `:579-614`, 36 to 43, and the ledger's `:16824-16855`, 32 to 37, all at `36f40700`). Was each needed,
     and did each move only the words the block's pairs name?
   - **The appends.** Round 31's record rides on an `EXACT` block in the ledger (`+ R31_RECORD`), and the Round 31
     archive section on the archive record's `:1304-1330` block (`+ R31_ARCHIVE`): is each placed, spaced and
     terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures filled
     before wrapping?
   - **The in-place changes** (`SUBLINES`, no rewrap; lines at `36f40700`): h1025's Supersedes line (`:11-37`) and its
     Changed list (`:833-834`), and the PR body draft's Files (`:47-48`) and its G5 line (`:61`). Are only the named
     phrases changed, and does each `\n` inserted start a line indented as its neighbours?
3. **The banners.** The two new SUPERSEDED banners, outside the pass, of the round-30 frozen handoff (r30f) and the
   round-31 reports-in handoff (r31rp; `tmp/phase16-round31/orch/banner_{r30f,r31rp}_*.txt`), and the five the pass
   changes (r25f, r28rp, r29rp, r29f and r30rp): does each reproduce by the builder's rule at 117 with its `> `
   prefix, one space after `>`, and does each new-to-the-tree handoff equal its writer's version, which round 31 did
   not keep and the orchestrator of this round rebuilt from the writers' transcripts
   (`tmp/phase16-round32/orch/r{30f,31rp}_writer_version.md`; the common brief), with only its banner and one blank
   line inserted? Is the blank line before each **Written** there? Is every statement in the banners true at its date:
   the sessions and their transcripts' times and prompts (the common brief allows names, sizes, times, record types,
   and each plain-string prompt's time, length, compaction flag and approval phrase), each handoff's own times
   (`stat`), what was false when written, what was overtaken, and the merge approvals? The orchestrator's call: the
   class of Lane 16P-R31B's MINOR 1 was extended to r29f's banner, bounding its body's "no primary's HEAD moved after
   2026-11-06 13:21:41Z" (`:105-106` at `36f40700`) and its O13's pulls, which no lane raised. Was that right, and is
   the bound true?
4. **Re-derive every figure, quote and source line the pass adds**, from the sources its docstring names, among them:
   the round-31 lanes' findings at `36f40700`; the primaries' HEAD and `origin/main` reflogs, read as files, for
   2026-11-06 to 2026-11-08, with the juniper-ml primary's commit `a6a5c5f2` (14:25:43Z) and rebase pull to `c6bdfd16`
   (14:25:46Z to 14:25:47Z); `main` from `a1ab41af` to `05f534b4` (juniper-ml#2517, #2519, #2521 and #2520), its 108
   commits and 403 paths since `f694a450` and their overlap with the branch; `git merge-tree` of `0b256139` with
   `05f534b4`, and the two sides' `unittest` lines and `AGENTS.md` counts; `util/isolated_stack.bash`'s blob at
   `f694a450`, `4827ef20`, `8d73d441`, `c6bdfd16` and `05f534b4`; the consolidated plan's three places O13 dates; the
   transcripts' lines it cites (by records' types and times only); the file times it gives; the four legs' listeners
   and guards, and the trio's ports and guard directory; the open PRs' paths and those they share with #2360; the
   sibling `main`s; every session's AskUserQuestion answers (the common brief reports the sweep); and round 31's
   archive outputs, CodeQL fixes and scans, and the 17 excluded files no listing recognises. Then the record's
   figures: the PR's 1,850 paths (`git diff --name-only f694a450 1067347f`), the link check's 1,770 files
   (`tmp/phase16-round31/orch/r31_linkcheck.txt`), the 55 lane probes (44 and 11) and 62 + 0 lane-`o` files, the 229
   excluded (212 recognised by content and 17 not; by blob none a copy; fifteen byte copies of scratch files, one
   header-stripped extraction and one deliberate control), the three predicted CodeQL alerts in two probes and their
   fixes, the five in lane `o` and their fixes, the one G5 line and its rewrite, and how many archived probes there
   are at `1067347f` (1,411 `.py` files at `36f40700`, 182 and 1,229, with six `.bash` besides: say what each part
   counts now). The orchestrator's calls: `r31_tools_run.py` counted the gate script from the command that archived it
   by hand, and the archive section gives lane `o`'s 62 scripts and its gate script as 30 run by name, nine only
   through another, the fork's eleven in the fork's transcript, and 13 never run (`orch/r31_r31_tools_run.txt`): is
   each class right, and do they sum? The record says "twelve AskUserQuestion calls, 29 questions", where earlier
   records counted calls as "questions": is the count right, and does the change of unit leave any earlier record
   reading as a different figure?
5. **The G5 account.** Round 31's G5 tool rewrote one line and moved the account to 99 in its three living places.
   Count the G5 markers at `1067347f`: does every statement of the account give 99 (92 by the tool and 7 by hand),
   alike, and does any living statement of it, or of the probes it counts, still say 98? Is `git grep -l 'gate G5'`
   143 at `36f40700` and 145 at `1067347f`, as the record says?
6. **Round 31's probes, lane `o` and the gate script.** Each of the 117 new archived `.py` files (`…_r31_{a,b}_*.py`
   and `…_r31_o_*.py`) compiles, and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
   them. Each lane probe rebuilds from its source (`tmp/phase16-round31/lane16PR31A/`, `…/lane16PR31B/`) under the
   archiver's header with only its recorded edits (the fixer's in `a_g5_classify` and `a_win_check`, the pre-fix
   copies in `tmp/phase16-round31/orch/pre_codeql/`; the G5 tool's in `a_f_facts_reflogs`, its before and after
   copies), and each lane-`o` file from `tmp/phase16-round31/o/` with only the fixer's edits in `agent_launches`,
   `ask_options`, `ctx`, `session_activity` and `session_cmds` (their pre-fix copies in
   `tmp/phase16-round31/orch/pre_codeql_o/`). Is any script the orchestrator or its fork ran for round 31 missing from
   lane `o`, or any archived one not run? The orchestrator's call: the fork's eleven probes were archived with lane
   `o`, as `r31_rd_*.py`, not as a lane of their own. Is that right, and does the archive record say where they ran?
   The gate script (`util/ad-hoc/2026-11-08_phase16_r31_o_r31_rebuild_and_gate.bash`): is it its source
   (`tmp/phase16-round31/o/r31_rebuild_and_gate.bash`) below its header, byte for byte, does its third header line
   name round 31, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? Read the ten
   markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only:
   does any file round 31 added hold one whole?
7. **Shape.** Count the cells of every table row in the 10 files and the two new handoffs against each table's header.
   Report every line round 31 added that is over 512 characters, over 118 in the ledger, h1025 or the archive record,
   and any added Markdown line, fences aside, with an odd count of backticks. Report any line round 31 added that
   breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep `1067347f`'s files for
   every line number round 31's pass and record cite: does each still point at what it names, or is it dated?
8. **The counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <1067347f's ledger copied to scratch>`. Expect 86 /
   64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
