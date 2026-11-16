# Lane 16P-R36A — replay and re-derivation, on the freeze `b35c3e5e`, of the two passes no lane has reviewed: round 36's pre-launch pass (replay, builder check, values, four gate runs, the slip's and the clause's evidence, record, figures), then round 35's pass (replay, the tools fork's move, the drafting and check forks and the edits after them, values, five gate runs and the size prediction, build and windows, records, lane `o`'s archive, banners, figures) (Phase 16, round 36)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR36_common_brief.md`,
which, with this brief and the round-36 handoff it names, are the only working-tree files you may read, apart from
round 35's sources and this round's files named in it, rounds 19 to 34's `tmp/phase16-round19/` to
`tmp/phase16-round34/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the
handoffs it names. Your scratch directory, which you create, is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round36/lane16PR36A/`.

Your entry point is **the two passes no lane has reviewed, each against its sources**: round 36's pre-launch pass
(`util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py`, from `f89a60a2` to `b35c3e5e`), whose text
no lane has read and no other fork checked, and round 35's pass
(`util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py`, from `9645cbbc` to `f89a60a2`). For each: the spec
builder and its test or check, the fills, the template assembly and the generator that wrote it, the forks that moved
its tools and drafted and checked its sources, the orchestrator's later edits to those drafts, the rules that wrapped
and grew its windows, the records it writes, its tools and, for round 35's, lane `o`'s archive, the archive's
accounting and its banners. Show that each does what it says, and that every figure each pass introduces is true. Do
Part 1 first and in full, then Part 2. Line numbers are `b35c3e5e`'s unless dated; a window's are its pass's input's
(`f89a60a2`'s in Part 1, `9645cbbc`'s in Part 2), as each build printed them. Several items put to you a call an
orchestrator or its fork made: judge each.

## Part 1 — round 36's pre-launch pass (`f89a60a2` to `b35c3e5e`)

1. **Replay the pre-launch pass.** Materialise `f89a60a2`'s copies of the 4 files it touches in a scratch tree, copy
   `git show b35c3e5e:util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py` into your scratch, and
   run it from the tree's root with `--check` first: it must report its 8 substitutions matching once, in order, and
   write nothing. Then run it, compare each result byte for byte with `b35c3e5e`'s copy, and run it a second time: it
   must refuse. Check that its four files and the pass itself are the whole of
   `git diff --name-only f89a60a2 b35c3e5e` (5 paths), and that the record's "8 substitutions in 4 files" and the
   docstring's account of itself match the pass's code.
2. **The builder's check and the spec's sources.** In a scratch root holding, at their relative paths, copies of
   `tmp/phase16-round36/o/r36_pre_test_builder.py`, `o/r36_spec_build.py`, `tmp/phase16-round35/o/r35_spec_build.py`,
   `tmp/phase16-round35/orch/r35_spec_src.txt`, `r35_spec.txt`, `r35_build_stdout.txt` and `template_mid_consts.txt`,
   and `tmp/phase16-round36/orch/tree_9645/`, run the test and compare its output with
   `orch/r36_pre_test_builder_stdout.txt` (2026-11-15 22:12:55Z): P1, the builder's code equal to round 35's
   builder's; P2, round 35's spec rebuilt byte for byte from round 35's sources on `9645cbbc`'s six files, with the 40
   window stops round 35's last build printed. Is P1 with P2 enough for a builder that is a copy, and does the test
   read anything outside your root? Then, on `f89a60a2`'s four files, rebuild the pass's spec from
   `orch/r36_pre_spec_src.txt` (the filled sources `orch/r36_pre_src_{h1025,ledger,rest}_filled.txt` joined) with the
   builder and compare it with `orch/r36_pre_spec.txt` byte for byte. Check each block against the rule its header
   names: h1025's `GROW H_1025 409 422 7 7 118`, `GROW H_1025 878 878 2 2 118` and `GROW H_1025 1050 1050 4 4 118`,
   the ledger's `GROW LEDGER 18574 18575 6 6 118` and `GROW LEDGER 18594 18596 4 4 118` and the record's
   `EXACT LEDGER` append after round 35's last bullet, the PR body draft's `SUBLINES PR_DRAFT 72 72`, and the
   probe-archive record's `GROW ARCHIVE_RUNS 2065 2067 2 2 118`; for each `<<<` phrase, that it occurs once in its
   window at `f89a60a2`; and for each grown window, that it stops where round 19's span-safe rule stops it
   (`orch/r36_pre_build_stdout.txt`, the last build's: h1025's three grew to `:409-431`, `:878-894` and `:1050-1053`,
   the ledger's second to `:18594-18609`, the archive window from three lines to ten). The Git state window rewrapped
   17 lines into 18 for one phrase: was that growth the rule's, and did each window move only the words its pairs
   name?
3. **The values and the fills.** `orch/r36_pre_values_{trial,trial2,trial3,final}.json` (the first with 20 names, the
   others with 11), with the two figures the gate script passes (`PRPATHS`, 2,736, and `LINKFILES`, 1,794). For each
   name, find where it lands (the record, the docstring or h1025) and check its final value at source: `FINALT`
   against `orch/r36_facts_prefinal_stdout.txt`; `NSUBS` and `NFILES` against the pass; the landing's six (`NREST`,
   `NPATHS`, `NGROUPS`, `NFIRST`, `LBYTES`, `LENC`) against item 7; `UNTRACKED` against the link check's scope and
   `git status`; `GATES` against the gate outputs (item 4). The nine names of the first file that the later ones lack
   (`MAINAFTER`, `HEADSAFTER`, `ASKAFTER`, `NASK`, `NASKALL`, `NPR`, `PRBYPR`, `PRDIST`, `GTMPPRE`): where did each
   go, and is the final read's text that replaced them true at source? Then the fixed point: trial 3's values for the
   ledger's two sizes had the final values' widths, so that the size measured on trial 3's tree
   (`orch/r36_pre_trial3_commit.txt`) is the final tree's. `diff` the trial-3 and final values files, and show that
   only those two values changed and that the final tree's ledger has the size the text states.
4. **The four gate runs and the gate script.** Diff `tmp/phase16-round36/o/r36_pre_rebuild_and_gate.bash` with its
   copied form, `orch/pre_hand/r36_pre_rebuild_and_gate.bash.copied.txt`: its base, its pass, its header. Do the same
   for the build tool and the builder test against their copied forms in `orch/pre_hand/` (the builder test was
   rewritten whole: its copied form still named round 34's builder, spec and tree, which the copy tool does not move).
   The runs: `orch/r36_pre_gate_trial1.txt` (22:20:19Z, on trial values, with a window in h1025's G-TMP step that the
   pass then dropped: G-TMP 1,355 lines in 181 files, 36 passes with 1,129), `r36_pre_gate_trial2.txt` (22:27:16Z),
   `r36_pre_gate_trial3.txt` (22:29:34Z) and `r36_pre_gate_final.txt` (22:30:50Z). Do the last three agree on
   everything but the measured figures, and the first with them on every gate but the dropped window's? Does the
   record's gates bullet match the four runs, their order and their files? The fork dropped the G-TMP window rather
   than freeze two literal lines in the pass, and recorded the count instead: was that the right call, and is the
   record's account of it true of the first build (`orch/r36_pre_build_stdout.txt` holds the last build's windows; the
   fork's inline commands, `orch/fork_pre/fp_inline_cmds.md`, give the first's, `:212-235`)? The gate script's inner
   outputs (`orch/r36_pre_pr_paths.txt`, `r36_pre_gtmp_branch_count.txt` and their like) are the last run's: is each
   figure in the record from the run the record says?
5. **The slip's and the clause's evidence.** The probe-archive record's new paragraph
   (`reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, `:2065-2074`) and the record's first two
   sub-items. Re-derive, by `ls`, `stat` and `sha256sum`: the eleven
   `util/ad-hoc/2026-11-15_phase16_r35_o_r35_fc_*.py`, each its `tmp/phase16-round35/orch/fork_check/fc_*.py` below
   the archiver's three header lines (`tmp/phase16-round35/orch/r35_archive_fc_by_hand_stdout.txt`); the prescreen's
   one alert (`r35_fc_prescreen.txt`), the fixer's "1 predicted alert(s) in 1 of 227 file(s)"
   (`r35_fc_codeql_fix.txt`) and the pre-fix copies (`tmp/phase16-round35/orch/pre_codeql_fc/`); G5 and G-TMP before
   the fix and the prescreen and the compile after it, by the outputs' times (13:41:03Z, 13:41:09Z, 13:41:13Z): is the
   paragraph's order true, and is 227 the count of round 35's archived Python files (100 + 116 + 11)? Then round 35's
   record's change list (the ledger, `:18570-18576`): "one of them fixed for CodeQL". Then its gates clause
   (`:18595-18612`): re-derive the three sizes from
   `tmp/phase16-round35/orch/pass_facts/r35_pack_sim_{final2,final_first,final}.txt` (1,722,026, 1,722,034 and
   1,722,199), which run filled which wording (`orch/r35_fill_values_{final2,final_first,final}.json`, `GATES`), and
   the prediction (`orch/size_predict/`): is "by eight bytes in its four-run form … and by 165 more in this five-run
   form" true, and is "predicted by wrapping the filled record" what `size_predict/` holds?
6. **The record against its sources, line by line.** Round 36's pre-launch record (the ledger, `:18651-18777`). For
   every time, count, commit, PR number, path and quote in it, name its source and check it there: the owner's
   instruction and its time (h1025's round recipe and round 34's record); the session's task record (its line 58,
   21:57:47Z, "merge approval granted") and its fork's launch (its line 714, 22:07:58Z), by the narrow reads the
   common brief allows; the session's findings note and its facts read
   (`tmp/phase16-round36/orch/r36_prelaunch_findings.md`, `r36_facts_pre1_stdout.txt`); the final read
   (`r36_facts_prefinal_stdout.txt`, 22:22:03Z) and its sweeps
   (`orch/pass_facts/r36_ask_sweep{,_all_1107}_{pre1,prefinal}.txt`), session `9a23c563`'s answer of 21:28:25Z and
   call of 22:06:15Z; the three `origin/main` fetches (`pass_facts/reflogs_origin_{pre1,prefinal}.txt`); the open PRs
   (juniper-ml#2404 and #2406, drafts, and #2592, opened at 22:14:39Z; 18 paths counted by PR, 12 distinct:
   `pass_facts/r36_open_pr_paths_bypr_prefinal.txt`, `orch/fork_pre/fp_open_prs_prefinal.txt`,
   `fp_pr2592_prefinal.txt`); the legs, the trio and the triage; and "no PR or remote branch exists for Phase 16"
   (`orch/fork_pre/fp_phase16_{pr,remote}_prefinal.txt`). Then its "Recorded, not changed" (the round-36 handoff's two
   slips, by `stat` and its text; the 20-character line at the probe-archive record's `:1859` and round 35's
   `tmp/phase16-round35/orch/r35_build_stdout.txt`, `:47`; the G-TMP count left for round 36's pass), "Not verified"
   and "Not taken" against the files they name.
7. **The figures.** Copy `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` into your scratch and run it on
   `b35c3e5e`: 2,736 paths, 75 groups, 5,923 REST calls (1 + 6 × 75 + 2 × 2,736), and the ledger at 1,735,483 bytes
   and 2,313,980 base64 (`git cat-file -s b35c3e5e:<the ledger>`); h1025's 3,187 (1 + 6 × 75 + 2,736); and on
   `f89a60a2`, for h1025's 5,921, 2,735, 75, 1,722,199 and 2,296,268. Then gate G-TMP's count on a scratch tree of
   `b35c3e5e`, by copies of `main`'s checker and baseline (never run them, or `--update-baseline`, in the worktree):
   1,353 lines in 180 of the branch's files (35 passes with 1,127, 116 review scripts with 185 and 29 others with 41),
   the pass's own file holding none; and the G5 account, still 143, no script having been archived.
8. **Shape, cites and counts.** Count the cells of every table row in the four files against each table's header;
   check the added lines' widths (118 in the ledger's, h1025's and the probe-archive record's bodies) and their
   backticks; check every line cite in the pass's added text against `b35c3e5e` or the commit it names; run
   `util/ad-hoc/e2e_finding_triage.py --note <b35c3e5e's ledger copied to scratch>` (86 / 64 / 1 / 2 / 19, with 5 open
   P1 and 14 open P2); and, on the pass script copied into your scratch, the CodeQL prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`), G5 (`util/home_path_literal_check.py`) and a compile
   (`python3 -m py_compile`, its `.pyc` in your scratch).

## Part 2 — round 35's pass (`9645cbbc` to `f89a60a2`)

Round 35's pass, its tools, its probes and its lane `o` are archived in the freeze and unchanged at `b35c3e5e`; of its
six files, round 36's pre-launch pass changed four again (the ledger, h1025, the PR body draft and the probe-archive
record), so compare a replay with `f89a60a2`'s copies, never `b35c3e5e`'s. Where round 35's own text cites the ledger
after its `:18575` or h1025 after its `:430`, those are `f89a60a2`'s lines: add 1 (3 after the ledger's `:18609`) or 2
(3 after h1025's `:894`) to read them at `b35c3e5e`.

9. **Replay round 35's pass.** Materialise `9645cbbc`'s copies of the 6 files it touches in a scratch tree, run
   `git show f89a60a2:util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py` there from the tree's root, and
   compare each result byte for byte with `f89a60a2`'s copy. Run it a second time: does it refuse? Does the kept
   replay agree (`tmp/phase16-round35/replay/`, with `r35_replay_run.txt` and `r35_replay_second.txt` beside it)? Say
   whether its docstring and `--check` are accurate; whether the docstring names each change's source truly, and its
   list of the reads the pass rests on against the record's (the ledger, `:18361-18650`); and whether its "Not part of
   this pass" and the record's "outside the pass" are complete against `git diff --name-only 9645cbbc f89a60a2` (242
   paths) and against each other. Its file header and its record constants included: does each block's comment name
   the finding it answers, and do the 48 blocks fall on the six files (h1025, the ledger, the PR body draft, the
   probe-archive record, the parent and the round-34 reports-in handoff h1115) as the record and the freeze message
   say?
10. **The tools fork's move and the builder test.** The tools fork (agent `a50ee73708067a265`, returned at about
    12:27Z; its commands in `tmp/phase16-round35/orch/fork_tools/ft_inline_cmds.md`) wrote
    `tmp/phase16-round35/o/r35_move_tools.py` whole: 34 moves in seven tools (the pass builder 6, the spec builder's
    docstring 2, the builder test 14, the gate script 6, the two fill tools 2 each and, added after its first run at
    12:22:10Z, the G-TMP count tool's docstring 2), run twice from the pre-move copies in `orch/pre_move/`, its first
    run's form, six tools and output in `orch/move_run1/` (those six byte-identical across the runs), its output
    `orch/r35_move_tools_stdout.txt`. Replay the move tool from scratch copies on the pre-move copies: does it
    reproduce the seven tools as `o/` holds them and `orch/move_run1/`'s six, and is each move one its docstring and
    the record name? The round-36 handoff says round 35's copy tool had moved a fill tool's path to a round-35 file
    that does not exist, and that the move caught it: which path, and is that true? Then the builder test,
    `tmp/phase16-round35/o/r35_test_builder.py`, from a scratch copy only (in the worktree it rewrites
    `orch/r35_test_t{1,2,2b}_spec.txt`) with its trees: does its output equal `orch/r35_test_builder_stdout.txt`
    (12:26:13Z, T1 to T6) and its first run's (12:22:40Z, `orch/move_run1/`), was it written before the first build
    (`orch/r35_gate_trial1.txt`, 13:23:19Z), and does T5's "code equals round 34's but for its docstring and comments"
    hold of the builder the pass used?
11. **The drafting fork's drafts and the edits after them.** The drafting fork (agent `a35118e5975f10f96`; its
    commands in `tmp/phase16-round35/orch/fork_rd/rd_inline_cmds_fork.md`) stopped at its 200-turn limit at 13:06Z,
    just after its sweep ran, was resumed by one `SendMessage` and returned at about 13:12Z; the orchestrator kept its
    eleven drafts as returned in `orch/fork_drafts/` (13:13:27Z). Is each kept draft the fork's last write of that
    file (its time against the fork's last Write or Edit of it, by the common brief's reads of that fork's
    transcript), and does each final source's diff with its kept draft (`r35_src_{h1025,ledger,rest}_tmpl.txt`,
    `r35_record_part{1,2}.txt`, `r35_archive_src_tmpl.txt`, `template_doc_src.txt`, `banner_h1115{f,r}_src.txt`, and
    the values draft `r35_fill_values_pass1.json`) change only what `orch/r35_inline_cmds_74ae.md` and the record
    give? Does `orch/r35_findings_rederived.md` re-derive each round-35 finding as the record states it, and are the
    thirteen archived `…_r35_o_r35_rd_*.py` their `orch/fork_rd/rd_*.py` sources below the archiver's three header
    lines (the fork's return said fourteen)? The sweep tool, `o/r35_sweep_classes.py`, was assembled from the fork's
    `orch/fork_rd/rd_sweep.py` by `sed` (a first cut dropped the closing brace of `CLASSES` and was redone) and
    `o/r35_sweep_classes_eq.py` found its 47 classes equal to the fork's: re-derive that.
12. **The check fork and the edits after it.** The check fork (agent `adaeaee81d70294fe`, 13:26:31Z to 13:39:56Z by
    its records; its commands in `tmp/phase16-round35/orch/fork_check/fc_inline_cmds.md`) checked the session's
    additions after the drafting fork returned, the values, the tools, the sweep on the applied tree
    (`orch/r35_para_sweep_<class>_final1.txt`), the banners as inserted and the drafting fork's three unchecked
    points, and drafted `OTOOLSRAN` (`orch/fork_check/otoolsran_draft.txt`), finding no MAJOR, one MINOR (the record's
    account of lane `o`'s archive) and five NITs. Read its return (the common brief allows it) and say, finding by
    finding, whether the freeze took it or recorded it. Which of the session's edits came after its return
    (`orch/r35_inline_cmds_74ae.md`'s "The edits after it returned": a heredoc of nine substitutions, then "fourteen"
    to "eleven"; the by-hand archive of its eleven probes; the final read's values), and does the record's "no fork
    checked what the session wrote after it returned" name them all? Its eleven probes were archived after lane `o`'s
    archive: does every account of round 35's archive count them where it counts the rest (Part 1's item 5 is round
    36's pre-launch pass's answer)?
13. **The values, the five gate runs and the size prediction.** The values files
    `orch/r35_fill_values_{pass1,trial,final1,final2,final_first,final}.json` and the gate outputs
    `orch/r35_gate_{trial1,final1,final2,final_first,final}.txt` (13:23:19Z, 13:25:35Z, 13:45:25Z, 13:47:07Z and
    13:50:45Z, by `orch/r35_inline_cmds_74ae.md`), with the trees and commits the figures were measured on
    (`orch/r35_{trial1,final1,final2}_{tree,commit}.txt`, `r35_final_tree{,_first}.txt`, `r35_toref{,_first}.txt`;
    `orch/pass_facts/r35_pack_sim_{trial1,final1,final2,final_first,final}.txt`). Does each final value match its
    source (the final read's `orch/r35_facts_final_stdout.txt` and `pass_facts/*_final.txt`; the pack simulation on
    the final tree; the G-TMP count, `orch/r35_gtmp_branch_count.txt`; lane `o`'s archive outputs; the tools-run
    count)? The first final run's ledger sizes were eight bytes off, `GATES`'s final wording being longer than final
    2's: rerun the prediction from `orch/size_predict/` (the control `record_wrapped_control.txt`, equal to
    `orch/r35_record_wrapped.txt`; `record_wrapped_new.txt`; `predicted_sizes.txt`) with
    `tmp/phase16-round19/o/r19_wrap_items.py` at 118: does it give 1,722,199 and 2,296,268, and is predicting by
    wrapping sound for a record whose own size the ledger does not state? Was every gate output kept under a name no
    later run reused (the first final run's moved aside as `r35_gate_final_first.txt`)?
14. **The build and the windows.** In a scratch root that holds `9645cbbc`'s six files at their paths, copies of round
    35's `orch/` inputs at the same relative paths (the three spec templates, the record's parts, the archive
    section's template, the docstring's source, the template's parts and the values files), round 19's
    `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, round 35's `o/` build tools and `f89a60a2`'s
    copy of the generator, rerun the last build
    (`python3 -B tmp/phase16-round35/o/r35_fill_json.py tmp/phase16-round35/orch/r35_fill_values_final.json`, leaving
    out `--banner` or giving it the two handoffs' pre-banner copies, then the build tool with the gate's arguments,
    `2,735 1,793 116 0`), and compare its outputs and the pass with the kept ones and the frozen pass byte for byte.
    Then the windows `orch/r35_build_stdout.txt` lists: is each block's old text verbatim at `9645cbbc`, did it grow
    as the builder's docstring says (which stopped at a next block, and is any short line left at a window's start or
    end where the next text fits: round 36's pre-launch record names one, the probe-archive record's `:1859`, 20
    characters), and does its new text hold exactly the old words with only its phrase pairs changed (a scratch copy
    of `tmp/phase16-round35/o/r35_block_words.py` on `orch/r35_spec.txt`)? Print windows with
    `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation).
15. **The records against their sources.** Round 35's record (the ledger, `:18361-18650`) and the probe-archive
    record's Round 35 section (`reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, `:1906-2074`):
    re-derive every figure, time, id, quote and file name in each from the source it names: the launch and the reports
    (`tmp/phase16-round35/orch/r35_launch_record.md`, `tmp/phase16-round35/r35_archive_report_check.txt`, and the two
    lanes' last assistant texts, which the common brief lets you read); each lane's account (the report archive in the
    freeze); the pass's reads; "What round 35 changed", line by line against the diff; the pass's gates against
    `orch/r35_gate_final.txt`; and "Recorded, not changed" and "Not taken: none". In the archive section: the 100
    probes and 22,611 excluded, by content (`r35_excluded_by_content.txt`: 22,368 recognised and 243 not), by blob
    (`r35_unrecognised_by_blob{,_a,_b}.txt`: 217 no copies, 128 of lane `a`'s and 89 of lane `b`'s) and byte for byte
    (`r35_unrecognised_cmp_{a,b}.txt`: 120 copies and 8 none, 85 and 4; `r35_unrecognised_none_diffs.txt`): is each
    class right, and do they sum; the CodeQL fixes (49 alerts in 41 probes) and the G5 rewrites (four by the tool, two
    by hand, their values at `:30` and `:23`), the account at 143; and lane `o`'s run classes (37, one, fifteen,
    twenty-nine and 36, 118 in all: `orch/r35_r35_tools_run.txt`, `orch/fork_check/fc_tools_run_1334.txt`,
    `fc_never_classify.txt` and `fc_mention_verbs.txt`, against the transcripts of the two sessions and their forks):
    is each class right, do they sum, and is any script the sessions or their forks ran missing from lane `o`, or any
    archived one not run?
16. **Lane `o`'s archive, the gate scripts and the check fork's probes.** Each of lane `o`'s 116 archived scripts
    (`util/ad-hoc/2026-11-15_phase16_r35_o_r35_*.py` but the eleven `…_r35_o_r35_fc_*.py`) is its source in
    `tmp/phase16-round35/o/` below the archiver's header, but for the CodeQL fixer's seven edits (pre-fix copies in
    `orch/pre_codeql_o/`): rebuild each and compare. With its `blobs` link (`o/blobs` to `../blobs`, 48 listings) and
    its 392-character label (`orch/r35_o_label.txt`), does the archive's dry run equal its real run
    (`o/r35_archive_{dryrun,run}.txt`)? The two gate scripts archived by hand (`…_r35_o_r35_rebuild_and_gate.bash`,
    `…_r35_o_r35_pre_rebuild_and_gate.bash`; `orch/r35_archive_bash_stdout.txt`): each its source below its header,
    the pinned shellcheck passing it (run it on a copy in your scratch; `orch/r35_archive_bash_shellcheck.txt`). The
    check fork's eleven (`…_r35_o_r35_fc_*.py`): each its `orch/fork_check/fc_*.py` below the header, but for the one
    CodeQL fix. All 227 of round 35's archived `.py` files compile (with `cfile=` into your scratch:
    `python3 -m py_compile` writes into `util/ad-hoc/__pycache__/`), and the prescreen
    (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Read the ten markers of pre-commit's
    `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any file round 35
    added hold one whole?
17. **The two banners.** h1115f (`HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md`) and h1115r
    (`HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md`), new to the tree,
    bannered by `tmp/phase16-round35/o/r35_banners.py` (rewritten whole) from `orch/banner_h1115{f,r}_src.txt`, filled
    (`_filled.txt`) and wrapped (`_q.txt`), the first insertion's files kept in `orch/banner_run1/` and the pre-banner
    copies in `orch/h1115{f,r}_before_banner.md` (restored before each later fill). Does each reproduce by the
    builder's rule at 117 with its `> ` prefix, and does each handoff at `f89a60a2` equal its pre-banner copy with
    only the banner and one blank line inserted at line 3? Is every statement in each true at its date: the sessions
    and their transcripts' times, each handoff's own times (`stat`), what was false when written, what was overtaken
    since, and each banner's sentence on its handoff's line numbers? The round-34 reports-in handoff's banner,
    corrected in the pass (its "30 open PRs", `gh pr list`'s default limit): is the correction true?
18. **The figures, the shape and the counts.** Re-derive at `f89a60a2`: gate G-TMP's count of 1,353 lines in 180 of
    the branch's files (35 passes with 1,127, 116 review scripts with 185, 29 others with 41), by copies of `main`'s
    checker and baseline; the landing's 2,735 paths, 75 groups, 5,921 REST calls and 3,186 within which every group
    lands (1 + 6 × 75 + 2,735), and the ledger's 1,722,199 bytes and 2,296,268 encoded (the pack simulation on
    `f89a60a2`); the G5 account, 143, 130 by the tool and thirteen by hand, against the probes that carry the G5
    markers (`git grep -l 'gate G5' -- util/ad-hoc` at `f89a60a2`) and in its three living places (h1025's G5
    paragraph, `:100-119`, the ledger's Instruments, from `:14152`, and the PR body draft's `:70-72`, at `b35c3e5e`);
    the PR's 2,449 Python files; the link check's 1,793 files; G5's whole scope (4,584 files, 651 literal lines); and
    the email and secret scan's three and seven shapes. Count the cells of every table row in the changed Markdown
    files against each table's header. Report every line the pass added that is over 512 characters or over its
    block's width (the gate counted 12 over their width, eight of them the report archive's and four of lane `o`'s
    scripts: are they as the record says?) and any added Markdown line, fences aside, with an odd count of backticks.
    Then every line number the pass and its record cite: does each point at what it names at the commit it names? Then
    `util/ad-hoc/e2e_finding_triage.py --note <f89a60a2's ledger copied to scratch>`, expecting 86 / 64 / 1 / 2 / 19,
    with 5 open P1 and 14 open P2.
