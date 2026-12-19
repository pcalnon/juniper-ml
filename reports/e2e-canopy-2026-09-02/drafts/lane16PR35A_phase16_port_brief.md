# Lane 16P-R35A — replay and re-derivation, on the freeze `9645cbbc`, of the two passes no lane has reviewed: round 35's pre-launch pass (its replay, its builder's check and spec, its values and fills, its four gate runs, the slip's evidence, its record against its sources, and its figures), then round 34's pass (its replay, its build, its two forks and the orchestrator's edits, its values and fills, its records, lane `o`'s archive, its banners and its figures) (Phase 16, round 35)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR35_common_brief.md`,
which, with this brief and the round-35 handoff it names, are the only working-tree files you may read, apart from
round 34's sources and this round's files named in it, rounds 19 to 33's `tmp/phase16-round19/` to
`tmp/phase16-round33/` (read-only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the
handoffs it names. Your scratch directory, which you create, is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round35/lane16PR35A/`.

Your entry point is **the two passes no lane has reviewed, each against its sources**: round 35's pre-launch pass
(`util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py`, from `57ab577a` to `9645cbbc`), whose text
no lane has read and no other fork checked, and round 34's pass
(`util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py`, from `1e5ac104` to `57ab577a`). For each: the spec
builder and its test or check, the fills, the template assembly and the generator that wrote it, the forks that
drafted and checked its sources, the orchestrator's later edits to those drafts, the rules that wrapped and grew its
windows, the records it writes, its tools and, for round 34's, lane `o`'s archive and its banners. Show that each does
what it says, and that every figure each pass introduces is true. Do Part 1 first and in full, then Part 2. Line
numbers are `9645cbbc`'s unless dated; a window's are its pass's input's (`57ab577a`'s in Part 1, `1e5ac104`'s in Part
2), as each build printed them. Several items put to you a call an orchestrator or its fork made: judge each.

## Part 1 — round 35's pre-launch pass (`57ab577a` to `9645cbbc`)

1. **Replay the pre-launch pass.** Materialise `57ab577a`'s copies of the 3 files it touches in a scratch tree, copy
   `git show 9645cbbc:util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py` into your scratch, and
   run it from the tree's root with `--check` first: it must report its 5 substitutions matching once, in order, and
   write nothing. Then run it, compare each result byte for byte with `9645cbbc`'s copy, and run it a second time: it
   must refuse. Check that its three files and the pass itself are the whole of
   `git diff --name-only 57ab577a 9645cbbc` (4 paths), and that the record's "5 substitutions in 3 files" and the
   docstring's account of itself match the pass's code.
2. **The builder's check and the spec's sources.** In a scratch root holding, at their relative paths, copies of
   `tmp/phase16-round35/o/r35_pre_test_builder.py`, `o/r35_spec_build.py`, `tmp/phase16-round34/o/r34_spec_build.py`,
   `tmp/phase16-round34/orch/r34_spec_src.txt`, `r34_spec.txt` and `r34_build_stdout.txt`, and
   `tmp/phase16-round35/orch/tree_1e5a/`, run the test and compare its output with
   `orch/r35_pre_test_builder_stdout.txt` (2026-11-15 04:25:18Z): P1, the builder's code equal to round 34's
   builder's; P2, round 34's spec rebuilt byte for byte from round 34's sources on `1e5ac104`'s eight files, with the
   48 window stops round 34's build printed. Is P1 with P2 enough for a builder that is a copy, and does the test read
   anything outside your root? Then, on `57ab577a`'s three files, rebuild the pass's spec from
   `orch/r35_pre_spec_src.txt` (the filled sources `orch/r35_pre_src_{ledger,h1025,rest}_filled.txt` joined) with the
   builder and compare it with `orch/r35_pre_spec.txt` byte for byte. Check each block against the rule its header
   names: the ledger's `GROW LEDGER 17757 17759 4 4 118`, h1025's `GROW H_1025 386 394 7 7 118` and
   `GROW H_1025 1006 1007 4 4 118`, the PR body draft's `SUBLINES PR_DRAFT 70 70`, and the record's `EXACT LEDGER`
   append after round 34's last bullet; for each `<<<` phrase, that it occurs once in its window at `57ab577a`; and
   for each grown window, that it stops where round 19's span-safe rule stops it.
3. **The values and the fills.** `orch/r35_pre_values_{trial,trial2,final}.json` (15 names each), with the two figures
   the gate script passes (`PRPATHS`, 2,499, and `LINKFILES`, 1,791). For each name, find where it lands (the record
   or h1025) and check its final value at source: `FINALT` against `orch/r35_facts_prefinal_stdout.txt`; `MAINAFTER`
   against GitHub's merge times of juniper-ml#2578 and #2579 (`gh api`); `HEADSAFTER` against
   `orch/pass_facts/reflogs_head_prefinal.txt` and the siblings' `main` as that read gives them; `ASKAFTER` against
   `pass_facts/r35_ask_sweep{,_all_1107}_prefinal.txt` and round 34's
   `tmp/phase16-round34/orch/pass_facts/r34_ask_sweep{,_all_1107}_final.txt`; `NPR`, `PRBYPR` and `PRDIST` against
   `pass_facts/r35_open_pr_paths_bypr_prefinal.txt`; `NSUBS` and `NFILES` against the pass; the landing's five against
   item 7; `GATES` against the gate outputs (item 4). Then the fixed point: trial 2's values for the ledger's two
   sizes had the final values' widths, so that the size measured on trial 2's tree (`orch/r35_pre_trial2_commit.txt`)
   is the final tree's. `diff` the trial-2 and final values files, and show that only those two values changed and
   that the final tree's ledger has the size the text states.
4. **The four gate runs and the gate script.** Diff `tmp/phase16-round35/o/r35_pre_rebuild_and_gate.bash` with its
   copied form, `orch/pre_hand/r35_pre_rebuild_and_gate.bash.copied.txt`: its base, its pass, its header and the added
   G-TMP line, which runs `o/r35_gtmp_branch_count.py` on copies of `main`'s checker and baseline in
   `orch/pass_facts/gtmp_main/` (check their blobs, `13695754` and `372c6ce1`, against `main`). Do the same for the
   build tool and the builder test against their copied forms in `orch/pre_hand/`. The runs: twice on trial values
   into one file, `orch/r35_pre_gate_trial1.txt`, the first stopping at its build and the second overwriting its
   output (the fork's transcript alone holds the first's, and you may not read its text); then
   `r35_pre_gate_trial2.txt` and `r35_pre_gate_final.txt`. Do the two later outputs agree on everything but the
   measured figures, and the first with them on every gate it ran? Does the record's gates bullet match the four runs,
   their order and their files? Is "the class of the slip above" a fair name for the overwritten output, and is
   recording it, not preventing it, enough?
5. **The slip's evidence.** The re-pointed cite (`:17757-17769`) and the record's account of the slip (the first
   sub-item of `:18188-18309`). Re-derive, by `stat`, `sha256sum` and a count of `=== ` headers:
   `tmp/phase16-round34/orch/pass_facts/r34_ask_sweep{,_all_1107}_final.txt` (40,600 and 68,440 bytes, written on
   2026-11-15 at 01:56:12Z and 01:56:41Z, 24 and 39 calls); `r34_ask_sweep_relaunch.txt` (2026-11-13 00:54:44Z, 17
   calls) and `r34_ask_sweep_all_1107_relaunch.txt` (00:54:59Z, 25 calls), each byte-identical to its `_relaunch0.txt`
   (00:26:04Z and 00:26:16Z); the ten-keyword run byte-identical to `r34_ask_sweep_pre2.txt` (2026-11-12 23:13:14Z);
   and the unfiltered 25 as `r34_ask_sweep_all_1107_pre2.txt`'s 22 and session `f2b4e7c3`'s three, at 23:24:23Z,
   23:29:29Z and 23:34:18Z. Read round 34's relaunch common brief,
   `reports/e2e-canopy-2026-09-02/drafts/lane16PR34_common_brief.md`, at its `:531-537` (`git show 9645cbbc:<path>`):
   what does it say was compared, with what and when, and does any kept file let you check it? Then read
   `tmp/phase16-round35/orch/pass_facts/r35_pre_grep_final_files.txt` and say whether it supports "In the tracked tree
   only that record's cite names the overwritten outputs as the pre-launch pass's".
6. **The record against its sources, line by line.** Round 35's pre-launch record (`:18188-18309`). For every time,
   count, commit, PR number, path and quote in it, name its source and check it there: the owner's instruction and its
   time (round 34's kept sweeps and h1025's round recipe); the session's task record (its line 58, 03:22:43Z, "merge
   approval granted") and its fork's launch (03:37:58Z), by `orch/fork_briefs/fb_prompt_records_71f4.txt` and
   `fb_tool_calls_71f4.txt` and the narrow reads Sources allows; `main`'s nine moves, each PR's merge time by `gh api`
   and each squash commit's own by `git log` (is "a second before GitHub's merge times given here" true of each commit
   it covers, and what of `91e16a50`'s two seconds?); the blobs and the suite count at `11cac1af`
   (`orch/fork_pre/fp_main_blobs_*.txt`, `fp_blobs_at_11cac1af.txt`) and `ci.yml`'s `:180` and `:183` there; the ten
   pulls and their bounds (`orch/pass_facts/r35_pull_actor_1115_0200.txt`, `reflogs_head_prefinal.txt`); the three new
   ask calls and session `1b4fec84`'s moved transcript (its last `relocated` record, line 3613 of 3615, after its last
   timed record, 02:57:21Z: by a script of your own that prints only each record's `type` and `timestamp`); the open
   PRs (34, 174 paths counted by PR, 43 distinct); the legs, the trio and the triage; and "no PR or remote branch
   exists for Phase 16" (`orch/fork_pre/fp_phase16_{pr,remote}_prefinal.txt`). Then its "Recorded, not changed", "Not
   verified" and "Not taken" against the files they name.
7. **The figures.** Copy `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` into your scratch and run it on
   `9645cbbc`: 2,499 paths, 70 groups, 5,419 REST calls (1 + 6 × 70 + 2 × 2,499), and the ledger at 1,685,504 bytes
   and 2,247,340 base64 (`git cat-file -s 9645cbbc:<the ledger>`); and on `57ab577a`, for h1025's 5,417, 2,498, 70,
   1,671,862 and 2,229,152. Then gate G-TMP's count on a scratch tree of `9645cbbc`, by copies of `main`'s checker and
   baseline (never run them, or `--update-baseline`, in the worktree): 1,317 lines in 179 of the branch's files (34
   passes with 1,091, 116 review scripts with 185 and 29 others with 41), the pass's own file holding none; and the G5
   account, still 137, no script having been archived.
8. **Shape, cites and counts.** Count the cells of every table row in the three files against each table's header;
   check the added lines' widths (118 in the ledger's and h1025's bodies) and their backticks; check every line cite
   in the pass's added text against `9645cbbc` or the commit it names; run
   `util/ad-hoc/e2e_finding_triage.py --note <9645cbbc's ledger copied to scratch>` (86 / 64 / 1 / 2 / 19, with 5 open
   P1 and 14 open P2); and, on the pass script copied into your scratch, the CodeQL prescreen
   (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`), G5 (`util/home_path_literal_check.py`) and a compile
   (`python3 -m py_compile`, its `.pyc` in your scratch).

## Part 2 — round 34's pass (`1e5ac104` to `57ab577a`)

Round 34's pass, its tools, its probes and its lane `o` are archived in the freeze and unchanged at `9645cbbc`; of its
eight files, the pre-launch pass changed three again (the ledger, h1025 and the PR body draft), so compare a replay
with `57ab577a`'s copies, never `9645cbbc`'s. Where round 34's own text cites the ledger after its `:17763` or h1025
after its `:401`, those are `57ab577a`'s lines: add 6 (128 after the ledger's `:18181`) or 1 to read them at
`9645cbbc`.

9. **Replay round 34's pass.** Materialise `1e5ac104`'s copies of the 8 files it touches in a scratch tree, run
   `git show 57ab577a:util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py` there from the tree's root, and
   compare each result byte for byte with `57ab577a`'s copy. Run it a second time: does it refuse? Does the kept
   replay agree (`tmp/phase16-round34/replay/`, with `r34_replay_run.txt` and `r34_replay_second.txt` beside it)? Say
   whether its docstring and `--check` are accurate; whether the docstring names each change's source truly, and its
   list of the reads the pass rests on against the record's (the ledger, `:17897-18187`); and whether its "Not part of
   this pass" and the record's "outside the pass" are complete against `git diff --name-only 1e5ac104 57ab577a` (309
   paths) and against each other. Its file header and its `R34_RECORD` and `R34_ARCHIVE` constants included: does each
   block's comment name the finding it answers, and do the 56 blocks give h1025 21, the ledger 23, the parent 3, the
   PR body draft 2, the probe-archive record 4 and the three banners one each?
10. **The build, the fill and the template.** In a scratch root that holds `1e5ac104`'s 8 files at their paths, copies
    of `tmp/phase16-round34/orch/`'s inputs at the same relative paths (`r34_src_{h1025,ledger,rest}_tmpl.txt`,
    `r34_record_part{1,2}.txt`, `r34_archive_src_tmpl.txt`, `template_doc_src.txt`,
    `template_{head,mid_consts,tail}.txt` and the values files), round 19's `tmp/phase16-round19/o/r19_wrap_items.py`
    and `r19_wrap_spans.py`, `tmp/phase16-round34/o/`'s `r34_fill_json.py`, `r34_fill_facts.py`, `r34_build_pass.py`,
    `r34_spec_build.py` and `r34_wrap_q.py`, and `57ab577a`'s copy of the generator, run
    `python3 -B tmp/phase16-round34/o/r34_fill_json.py tmp/phase16-round34/orch/r34_fill_values_final.json` and then
    `python3 -B tmp/phase16-round34/o/r34_build_pass.py 2,498 1,787 91 0`, as the gate script's last run did (leave
    out the fill tool's `--banner`, whose banner tool rewrites the two new handoffs, or give it those handoffs'
    pre-banner copies). Does it reproduce `r34_src_{h1025,ledger,rest}.txt`, `r34_spec_src.txt`, `r34_spec.txt`,
    `r34_record_src{_tmpl,,_filled}.txt`, `r34_record_wrapped.txt`, `r34_archive_src{,_filled}.txt`,
    `r34_archive_wrapped.txt`, `template_doc_{filled,wrapped}.txt`, `pass_r34_template.py.txt`, the build's printed
    output (`r34_build_stdout.txt`) and the frozen pass, byte for byte? Do the trial values files build too, with the
    gate's arguments of their runs (`2,198 1,781 100 0` for the first trial; `2,491 1,787 91 0` for the second and the
    first final), and what does each change in the pass? Does the docstring's wrap print
    `58 lines, widest 121, over [1]` (the build's output), which line is that, and is it the class earlier rounds'
    passes carry?
    - **The fill now reaching the spec's templates.** The first fork drafted the spec's three sources with the final
      read's time, the landing's figures and the G-TMP count as placeholders, which round 33's fill, reaching only the
      record and the archive section, would have left in the pass; the orchestrator renamed those drafts as the
      templates `r34_src_{h1025,ledger,rest}_tmpl.txt`, wrote `r34_fill_facts.py` whole after the move to fill them
      too, and edited `r34_build_pass.py` to fill and check the joined spec source (their moved forms
      `orch/pre_hand/r34_{fill_facts,build_pass}.py.moved.txt`). Do the templates equal the fork's drafts as kept
      (`orch/fork_drafts/r34_src_{h1025,ledger,rest}.txt`) but for the orchestrator's later edits, and does each diff
      change only what the record and `orch/r34_inline_cmds_65ea.md` give? Does the fill refuse a key that occurs in
      no template and a template left with a name unfilled, and does the build tool's pattern (`PLACEHOLDER`, a name
      between doubled at signs found by a regular expression, Lane 16P-R34A's NIT 21) refuse a name left in the joined
      spec source, after an odd number of other doubled at signs too? Try each refusal with a one-line control in your
      scratch. Do the moved forms equal what the move tool wrote, and do the edits after the move change only what the
      record says?
    - **The move tool's two runs.** `tmp/phase16-round34/o/r34_move_tools.py`, rewritten whole (its copied form
      `orch/pre_hand/r34_move_tools.py.txt`), moved six of the copied tools one round on (`r34_build_pass.py`,
      `r34_fill_facts.py`, `r34_fill_json.py`, `r34_rebuild_and_gate.bash`, `r34_spec_build.py` and
      `r34_test_builder.py`; 35 replacements, each required to match once), on the pre-move copies in
      `orch/pre_move/`, first at 00:58:02Z (its form, tools and output in `orch/move_run1/`, which left one line of
      the JSON fill tool's docstring 143 characters wide) and again at 00:58:48Z once that move was rewrapped
      (`orch/r34_move_tools_stdout.txt`). Replay the archived move tool from scratch copies on the pre-move copies:
      does it reproduce the six tools as `orch/move_run1/` and `o/` hold them, the other five byte-identical across
      the two runs as the probe-archive record says, and are its 35 replacements those its docstring and the record
      name (the build tool's file set, eight, its comment on its own figures and its placeholder test made a pattern;
      the spec builder's docstring; the builder test's trees and its T6; the gate script's base, replay copy, filter
      and its two G-TMP lines; the two fill tools' round words)?
    - **The builder and its test.** The pass's builder is round 33's with its docstring's round words moved and its
      paragraph on that move rewritten. Diff the two archived builders (`…_r33_o_r33_spec_build.py`,
      `…_r34_o_r34_spec_build.py`): did anything but the docstring change, and is each docstring change true? Rerun
      `tmp/phase16-round34/o/r34_test_builder.py` from a scratch copy only (run in the worktree, it rewrites
      `orch/r34_test_t{1,2,2b}_spec.txt`), with its trees (`orch/tree_36ef/`, `tmp/phase16-round33/orch/tree_1067/`,
      `tmp/phase16-round26/orch/tree_c356/`), and compare its output with `orch/r34_test_builder_stdout.txt`: was that
      output written before the first build (its file time, 00:59:01Z, against `orch/r34_gate_trial1.txt`'s), and did
      anything run the builder on this pass's sources before it (the fork's spec trials,
      `orch/fork_rd/spec_trial*_stdout.txt`, by `orch/fork_rd/rd_spec_trial.py`)? T6, new (Lane 16P-R34A's calls):
      does it test the column-0 `#` rule as its docstring says, would it fail if the rule's clause were cut from
      `opens()` (its control), and does any window of this pass's spec rely on that rule? Does T5's "code equals round
      33's but for its docstring and comments" hold?
11. **The two forks and the orchestrator's edits.** The first fork (agent `a8e33b5d8219c0eae`) wrote its drafts and
    returned at 01:39:10Z; the orchestrator copied its eleven drafts into `tmp/phase16-round34/orch/fork_drafts/` at
    01:39:42Z and then worked on its own copies. Is each kept draft the fork's last write of that file (its time
    against the fork's last Write or Edit call of it, by the common brief's reads of that fork's transcript), and does
    each final source's diff with its kept draft (`r34_src_{h1025,ledger,rest}_tmpl.txt`, `r34_record_part{1,2}.txt`,
    `r34_archive_src_tmpl.txt`, `template_doc_src.txt`, `banner_h111{3,5}_src.txt`) change only what
    `orch/r34_inline_cmds_65ea.md`'s "The orchestrator's edits to the drafts" and the record give? Does
    `orch/r34_findings_rederived.md` re-derive each round-34 finding as the record states it, and are the eight
    archived `…_r34_o_r34_rd_*.py` their `orch/fork_rd/rd_*.py` sources below the archiver's three header lines? The
    second fork (agent `a567ba92ecba21443`, 02:06:09Z to 02:23:10Z) checked the orchestrator's edits and the build's
    values at source (`orch/fork_check/`, its nine `diff_*.txt` among them): read its return (the common brief allows
    it), and for each of its findings, one MAJOR (the ledger's two sizes), seven MINORs and six NITs, say whether the
    freeze took it, and whether the record's "each taken or recorded in this record, this clause alone left unchecked"
    is true, clause by clause. Which of the orchestrator's edits came after the second fork's return (the
    inline-commands file lists them), and did any fork check those?
12. **The values and the fills.** The six values files:
    `orch/r34_fill_values_{trial,trial2,final1,final2,final}.json`, with 25 names each, and the fork's
    `orch/r34_fill_values_pass1.json`, with 24, its kept copy in `fork_drafts/`. Which name did the fork's file lack,
    and why? Does each final value match its source: `FINALT`, `FINALMAIN`, `NPR`, `PRBYPR`, `PRDIST`, `SWEEPT` and
    `ASKALLFINAL`, the final read's kept outputs (`orch/r34_facts_final_stdout.txt`, `orch/pass_facts/*_final.txt`;
    mind the common brief's slip (e) on what those files hold); `NREST`, `NPATHS`, `NGROUPS`, `LBYTES` and `LENC`, the
    pack simulation on the final tree (`orch/pass_facts/r34_pack_sim_final.txt`, on the commit `orch/r34_toref.txt`
    names: rerun `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` from a scratch copy on `57ab577a` too);
    `GTMPFILES`, `GTMPLINES`, `GTMPPASSES` and `GTMPPASSLINES`, the count on the staged tree
    (`orch/r34_gtmp_branch_count.txt`); `OLABEL`, `OFIX`, `OEXTRA`, `OSELF`, `ODATE` and `OTOOLSRAN`, lane `o`'s
    archive and the tools-run count; `FORKCOPIES`, `CHECKFORK` and `GATES`, the forks' and gates' records? The second
    fork's MAJOR was the ledger's two sizes, trial 2's in the record when the tree had moved on: is the frozen
    1,671,862 bytes (2,229,152 encoded) the final tree's, and "the ledger's size does not depend on the figures" true
    of a record that states the size? Were the five gate runs as the record gives them (01:43:33Z `2,198 1,781 100 0`;
    01:58:43Z and 02:04:13Z `2,491 1,787 91 0`; 02:28:48Z and 02:30:13Z `2,498 1,787 91 0`, by the session's Bash
    commands), was each value read before it was filled, and does the record give every fill run, the last edit of
    `_final.json` among them (the ledger's two sizes, after `_final2.json` was kept)?
13. **The windows** (`tmp/phase16-round34/orch/r34_build_stdout.txt` lists them, at `1e5ac104`): h1025 `:95-105` (its
    G5 paragraph), `:117-123` and `:165-169` (its round recipe), `:180-202`, `:226-230`, `:264-276` and `:284-316`
    (its G-TMP step), `:317-325`, `:333-361` and `:385-392` (its landing), `:456-461`, `:555-561`, `:580-591` and
    `:594-603` (step 2: item 29's legs, the reaper rule, the relaunch script and the stack script's pin), `:793-805`
    (its Git state), `:845-850` (its pull history) and `:917-920` (its Changed list), with the `SUBLINES` blocks
    `:11-42` (its Supersedes line), `:384` (the landing's ordered list), `:891-892` and `:921` (its Changed list); the
    ledger `:13502-13508` (the map of the stack script's lines), `:14250-14256` (its Instruments), `:17054-17056`,
    `:17285-17289`, `:17576-17577` and `:17603-17612` (rounds 31 to 33's records), `:17645-17646`, `:17647-17657`,
    `:17675-17684`, `:17685-17694`, `:17713-17735`, `:17744-17760`, `:17761-17764`, `:17800-17805`, `:17806-17813`,
    `:17823-17831` and `:17832-17835` (the pre-launch pass's record), with the record's `EXACT` append after it,
    `:17959-17967`, `:17971-17973`, `:18040-18069` and `:18106-18108` (item 29) and `:18285-18289` (item 37); the
    parent `:525-529` (its C6), `:589-672` and `:686-736` (its O13); the PR body draft's `SUBLINES` `:52-53` and
    `:66-68`; the archive record `:1571-1590`, `:1688-1703` and `:1712-1718`, with its `EXACT` append; and the three
    banners' (r30f `:24-31`, r31f `:24-34`, r33rp `:8-29`). For each: is its old text verbatim from its file, did it
    grow as the builder's docstring says, and does its new text hold exactly the old words with only the block's
    phrase pairs changed? Run a scratch copy of `tmp/phase16-round34/o/r34_block_words.py` on `orch/r34_spec.txt`,
    which prints each block's changed words. Did any rewrap change a line's indentation, merge a list item, touch a
    table row, a fence or a heading, or split a code span? Is any short line left at a window's start or end where the
    next text fits, and do any two windows touch? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py`
    (the Read tool hides indentation). The orchestrator's calls: the no-seam rule made long rewraps (h1025's
    `:284-316`, 33 lines to 57, `:333-361`, 29 to 42, `:793-805`, 13 to 24, and `:845-850`, 6 to 16; the ledger's
    `:14250-14256`, 7 to 14, and `:17647-17657`, 11 to 21; the parent's `:589-672`, 84 to 93): was each needed, and
    did each move only the words its pairs name? Three h1025 windows print a widest line over 118 (`:333-361` 175,
    `:385-392` 245, `:456-461` 156): is each a code span no wrap can break, or a seam? The PR body draft's `:66-68`
    block prints a widest line of 422: is it under 512 and as the file's other entries are?
14. **The records against their sources.** Round 34's record (the ledger, `:17897-18187` at `9645cbbc`, `:17891-18181`
    at `57ab577a`) and the probe-archive record's Round 34 section
    (`reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, `:1739-1900`): re-derive every figure, time,
    id, quote and file name in each from the source it names, item by item: the relaunch's launch, stop and resume,
    and the reports' lengths and sha256 (`tmp/phase16-round34/orch/r34_relaunch_launch_record.md`,
    `tmp/phase16-round34/r34_archive_report_check.txt`, and the two relaunched lanes' last assistant texts, which the
    common brief lets you read); each lane's account (the report archive in the freeze); the owner's rulings of
    2026-11-15 and 2026-11-13 (the calls at session `0fe90bb3`'s line 1605 and session `218ff61e`'s lines 1765 and
    1790, by `tmp/phase16-round34/o/r34_ask_options.py`, and their answers in the sweeps' kept outputs); "Since the
    freeze" as the pass found it (the reads of 00:46:44Z and 01:54:04Z, their bound, and each move, pull, fetch, sweep
    count, open-PR count, leg and the triage); the orchestrator's own findings (line 1265 of session `07e7105d`'s
    transcript, by `tmp/phase16-round34/orch/fork_relaunch/rl_record_kind.py`, which prints no text; the maps
    `orch/fork_rd/rd_map_{stack,launcher,reaper}.txt`; the blobs `rd_blobs.txt`; the logs' times by `stat`); "What
    round 34 changed", line by line against the diff; the pass's gates against `orch/r34_gate_final.txt`; and
    "Recorded, not changed" and "Not taken: none". In the archive section: the 194 probes and 26,381 excluded, by
    class and by blob (`r34_excluded_by_content.txt`, `r34_unrecognised_*`), the CodeQL fixes and their two hand
    edits, the G5 rewrites and their two hand edits with the `--reverse` check, the G-TMP lines, the marker and email
    scans, and lane `o`'s run classes (54 by name by 01:53:51Z, one more after, ten only through another, fourteen
    under other names and fourteen never run, 93 in all; `orch/r34_r34_tools_run.txt`,
    `orch/fork_check/fc_tools_run_0215.txt`, `fc_tool_calls.txt` and `fc_tool_runs_strict.txt`, against the
    transcripts of the four sessions and their forks): is each class right, do they sum, and is any script the session
    or its forks ran missing from lane `o`, or any archived one not run? Does either record rewrite anything an
    earlier round's record states, and does any record cite a kept output that a later run overwrote (the common
    brief's slip (e)), or a file that does not hold what it is cited for?
15. **The corrected records.** Round 34's pass corrected the pre-launch pass's record (`:17632-17896` at `9645cbbc`,
    `:17632-17890` at `57ab577a`, eleven blocks) and rounds 31, 32 and 33's records (four blocks: one each of rounds
    31 and 32, two of round 33), and the probe-archive record's Round 32 and Round 33 sections (three blocks). For
    each: is the correction true at its source, does it say what it corrected and on whose finding, and does it leave
    the record's other statements true? The pre-launch pass's record now says its fork checked each change but the
    orchestrator's two additions and the build's fills, "64" is 60, and its four landing figures are four: re-derive
    each. Do rounds 31's and 32's records' ask-sweep sentences, narrowed "in place", still say what each run listed
    and could not?
16. **Lane `o`'s archive and its hand edits, and round 34's probes.** Each of the 91 archived
    `util/ad-hoc/2026-11-15_phase16_r34_o_*.py` is its source in `tmp/phase16-round34/o/` below the archiver's header,
    but for the CodeQL fixer's six edits (pre-fix copies in `orch/pre_codeql_o/`, diffs
    `orch/r34_o_codeql_diff_*.txt`) and the G5 hand edit of `r34_build_common_brief.py` (its pre-edit copy in
    `tmp/phase16-round34/g5_before_hand_o/`, its diff `orch/r34_o_g5_hand_diff_build_common_brief.txt`, the undone
    allow-marker form kept beside it): rebuild each and compare. Does the hand edit keep the tool's behaviour (its
    derived values equal on this host), does it carry the marker line the G5 account counts, and is "rewritten to
    `Path.home()`" true of it? The two gate scripts archived by hand (`…_r34_o_r34_rebuild_and_gate.bash`,
    `…_r34_o_r34_pre_rebuild_and_gate.bash`; `orch/r34_archive_bash_stdout.txt`): each its source below its header,
    its third header line naming the hand copy and round 34, and the pinned shellcheck passing it (run it on a copy in
    your scratch). The second fork's seven `…_r34_o_r34_fc_*.py`: each its `orch/fork_check/fc_*.py` below the header
    (`orch/r34_archive_fc_by_hand_stdout.txt`). Round 34's 194 lane probes: each rebuilds from its source
    (`tmp/phase16-round34/lane16PR34A/`, `…/lane16PR34B/`) under the archiver's header with only its recorded edits
    (the fixer's in 60, the pre-fix copies in `orch/pre_codeql/`; the two hand edits for CodeQL,
    `r34_codeql_hand_diff_*.txt`; the G5 tool's in eleven, the before copies in `g5_before/`, and the two G5 hand
    edits, `g5_before_hand/` and `r34_g5_hand_diff_*.txt`). All 292 of round 34's archived `.py` files compile
    (compile with `cfile=` into your scratch: `python3 -m py_compile` writes into `util/ad-hoc/__pycache__/`), and the
    prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on them. Read the ten markers of
    pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only: does any
    file round 34 added hold one whole?
17. **The five banners.** Three corrected in the pass, r30f (`:3-32` at `57ab577a`), r31f (`:3-34`) and r33rp
    (`:3-34`), and two new outside it, inserted by `tmp/phase16-round34/o/r34_banners.py` (rewritten whole): h1113
    (`:3-25`) and h1115 (`:3-19`), from `orch/banner_h111{3,5}_src.txt`, filled (`_filled.txt`) and wrapped
    (`_q.txt`), the first insertion's files kept in `orch/banner_run1/` and the pre-banner copies in
    `orch/h111{3,5}_before_banner.md`. Does each reproduce by the builder's rule at 117 with its `> ` prefix, one
    space after `>`, and does each new one's handoff equal its pre-banner copy with only the banner and one blank line
    inserted at line 3 (the re-insertion after `cp -p` of the pre-banner copies back)? Is every statement in each true
    at its date: the sessions and their transcripts' times, each handoff's own times (`stat`), what was false when
    written, what was overtaken since, the merge approvals, and each banner's sentence on its handoff's line numbers
    ("Its line numbers are …"), which the record says both new banners first gave as `1e5ac104`'s (the class of Lane
    16P-R34A's MINOR 8): which lines does each handoff cite, and does each banner now say so truly?
18. **The figures, the shape and the counts.** Re-derive: gate G-TMP's count of 1,317 lines in 179 of the branch's
    files (34 passes with 1,091, 116 review scripts with 185, 29 others with 41), by `main`'s checker and baseline
    (copies in `tmp/phase16-round34/orch/pass_facts/gtmp_main/`), rerunning
    `tmp/phase16-round34/o/r34_gtmp_branch_count.py` from a scratch copy on a scratch tree of `57ab577a`; the
    landing's 2,498 paths, 70 groups and 5,417 REST calls and the ledger's 1,671,862 bytes and 2,229,152 encoded (the
    pack simulation on `57ab577a`); the G5 account, 137, 126 by the tool and eleven by hand, against the probes that
    carry the G5 markers (`git grep -l 'gate G5' -- util/ad-hoc` at `57ab577a`) and in its three living places
    (h1025's `:97-111`, the ledger's Instruments `:14216-14264`, the PR body draft's `:68-70`); the PR's 2,220 Python
    files; the link check's 1,787 files; G5's whole scope (4,353 files, 651 literal lines); and the email and secret
    scan's three and seven shapes against round 33's. Count the cells of every table row in the 14 changed Markdown
    files against each table's header. Report every line the pass added that is over 512 characters or over the width
    its block's `GROW` line gives (118 in the ledger and h1025, 135 in the parent, 117 in the banners), any added
    Markdown line, fences aside, with an odd count of backticks (the gate found two in h1115: are they a code span
    across a line break, as written?), and any added line that breaks a sentence over a line shorter than its
    paragraph's wrap without cause (`util/ad-hoc/2026-11-07_phase16_r30_a_hand_breaks.py`). Then every line number the
    pass and its record cite: does each point at what it names at the commit it names, or is it undated where the file
    has moved (h1025's cites of its own lines, the push script's and the merge tool's lines, `ci.yml:183` at
    `a949d504`, the reaper's `:110-115` and `:180-186`, the stack script's helper's `:87`)? The pass moved every h1025
    line after its Supersedes line: does any living document's cite of an h1025 line that was true at `1e5ac104` fail
    at `57ab577a`? Then `util/ad-hoc/e2e_finding_triage.py --note <57ab577a's ledger copied to scratch>`, expecting 86
    / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2.
