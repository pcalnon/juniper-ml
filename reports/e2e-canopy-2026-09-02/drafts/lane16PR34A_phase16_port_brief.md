# Lane 16P-R34A — replay and re-derivation, on the freeze `1e5ac104`, of the two passes no lane has reviewed: round 34's pre-launch pass (its build, the builder's check, the fork's drafts and the orchestrator's four edits, the fill, its windows, its record, and its banner on `main`), then round 33's pass, its builder, test and template, the fork's drafts and the orchestrator's edits, the fills, its records, archive section, probes, lane `o`, gate script and six banners (Phase 16, round 34, relaunched)

First read the common brief in full and follow it. It is not in the freeze, so read it from the working tree at
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/reports/e2e-canopy-2026-09-02/drafts/lane16PR34_common_brief.md`,
which, with this brief, are the only working-tree files you may read, apart from round 33's sources and round 34's
pre-launch pass's sources named in it, rounds 19 to 32's `tmp/phase16-round19/` to `tmp/phase16-round32/` (read-only),
the files under `tmp/phase16-round34/` that it names (of `launch1_ratelimited/`, names, counts, sizes, times and
`sha256sum` only), the trio's log copies' `MANIFEST.tsv` and `README.md` it names, and the handoffs it names. Your
scratch directory, which you create, is
`/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/lane16PR34A/`.

Your entry point is **the two passes no lane has reviewed, each against its sources**: round 34's pre-launch pass
(`util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py`, from `4963cb52` to `1e5ac104`), whose text
no lane has read, and round 33's pass (`util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py`, from `36ef1019`
to `4963cb52`), which round 34's first launch was to review and did not. For each: the spec builder and its test or
check, the fills, the template assembly and the generator that wrote it, the fork that re-derived its findings and
drafted its sources, the orchestrator's later edits to those drafts, the rules that wrapped and grew its windows, the
records it writes, its tools, and its banners. Show that each does what it says, and that every figure each pass
introduces is true. Do Part 1 first and in full, then Part 2. Line numbers are `1e5ac104`'s in Part 1 and `4963cb52`'s
in Part 2 unless dated, and in Part 2 "the freeze" a round-33 text names is `4963cb52`. Several items put to you a
call an orchestrator made: judge each.

## Part 1 — round 34's pre-launch pass (`4963cb52` to `1e5ac104`)

1. **Replay the pre-launch pass.** Materialise `4963cb52`'s copies of the 4 files it touches in a scratch tree, run
   `git show 1e5ac104:util/ad-hoc/2026-11-13_phase16_ledger_round34_prelaunch_corrections.py` there from the tree's
   root, and compare each result byte for byte with `1e5ac104`'s copy. Run it a second time: does it refuse? Does the
   kept replay agree (`tmp/phase16-round34/replay_pre/`, with `r34_pre_replay_run.txt` and `r34_pre_replay_second.txt`
   beside it)? Say whether its docstring and `--check` are accurate; whether the docstring names each change's source
   truly, its sentence on the lines "changed in place" against the two `SUBLINES` blocks, and its list of what the
   pass rests on against the record's; and whether its "Not part of this pass" and the record's "outside the pass" are
   complete against `git diff --name-only 4963cb52 1e5ac104` and against each other.
2. **The build, the builder's check, the fill and the template.** In a scratch root that holds `4963cb52`'s 4 files at
   their paths, copies of `tmp/phase16-round34/orch/`'s inputs at the same relative paths
   (`r34_pre_src_{h1025,ledger,rest}.txt`, `r34_pre_record_part{1,2}.txt`, `r34_pre_doc_src.txt`,
   `r34_pre_template_{head,mid_consts,tail}.txt` and `r34_pre_values_final.json`), round 19's
   `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, `tmp/phase16-round34/o/`'s `r34_spec_build.py`,
   `r34_wrap_q.py` and `r34_pre_build_pass.py`, and `1e5ac104`'s copy of the generator, run
   `python3 -B tmp/phase16-round34/o/r34_pre_build_pass.py <that values file> 2,197 1,781` from the scratch root, as
   the gate script's third run did. Does it reproduce the three filled sources, `r34_pre_spec_src.txt`,
   `r34_pre_spec.txt`, `r34_pre_record_src_{tmpl,filled}.txt`, `r34_pre_record_wrapped.txt`,
   `r34_pre_doc_src_filled.txt`, `r34_pre_doc_wrapped.txt`, `pass_r34_pre_template.py.txt`, the build's printed output
   (`r34_pre_build_stdout.txt`) and the frozen pass, byte for byte? Do the two trial values files build too, and what
   does each change in the pass? The orchestrator's call: none of this pass's tools is archived or in the freeze (they
   are left in `tmp/phase16-round34/o/` for round 34's archive), where round 33's builder, test, fill and build tools
   were archived with its pass. Say what a reader of the freeze alone cannot replay until then, and whether the record
   says so truly.
   - **The builder and its check.** The pass's builder is round 33's, unmoved, and
     `tmp/phase16-round34/o/r34_pre_test_builder.py` stood in for the round's builder test with two checks, P1 and P2
     (the common brief). What differs between `tmp/phase16-round34/o/r34_spec_build.py` and
     `tmp/phase16-round33/o/r33_spec_build.py` (`tmp/phase16-round34/o/r34_copy_tools_stdout.txt` counts one
     replacement), and does P1 cover it? Does the check test what its docstring says, would P2 fail if a stop changed,
     and do the ten files of `tmp/phase16-round34/orch/tree_36ef/` equal `36ef1019`'s? Rerun it from a scratch copy
     only (run in the worktree, it rewrites `orch/r34_pre_test_p2_spec.txt`), and compare its output with
     `orch/r34_pre_test_builder_stdout.txt`: was that output written before the first build (its file time against
     `orch/r34_pre_gate_trial1.txt`'s), as the record says, and did anything run the builder on this pass's sources
     before it (the fork's trial, `orch/fork_pre/trial/trial_stdout.txt`, by
     `tmp/phase16-round34/o/r34_pre_fork_trial.py`)? The orchestrator's call: round 33's builder test (T1 to T5,
     `…_r33_o_r33_test_builder.py`) was not run for this pass, P1 and P2 standing in for it. Does this pass's spec use
     anything T1 to T5 cover that P1 and P2 leave unchecked (a `max end` stop is in its first block)?
   - **The fork's drafts and the orchestrator's four edits.** The fork wrote its drafts in
     `tmp/phase16-round34/orch/fork_pre/`; the orchestrator copied seven of them into `orch/` at 2026-11-13 00:01:22Z
     and edited two (the common brief). Is each of the five other working copies byte-equal to its draft, and does
     each diff of `orch/r34_pre_src_h1025.txt` and `orch/r34_pre_record_part2.txt` with its draft change only what the
     record and the common brief give as the orchestrator's? Was every draft last written before the fork's return
     (2026-11-12 23:59:03Z, the session's line 1628) and every copy made after it (the files' times; `cp -p` kept the
     drafts' times on the five unedited copies)? Does `pre_findings.md` re-derive each of its ten findings as the
     record states it, with its re-read's three corrections, and does `pre_checks.md` give a finding and a check for
     each of the 22 blocks? The orchestrator's two additions to h1025's G-TMP step were checked by no fork: judge each
     on its merits, the second ("If `main` moves before this PR merges …") being marked "not tried on GitHub".
   - **The old texts.** Every block's old text must be `4963cb52`'s, verbatim. The longest, h1025's `:170-265` there,
     was copied from the file, not typed: rerun `tmp/phase16-round34/o/r34_pre_join.py` and `r34_pre_fill_old.py` from
     scratch copies on `fork_pre/pre_src_h1025.skel.txt`. Do they give `fork_pre/join/h1025_b_to_e_old.txt` and
     `fork_pre/pre_src_h1025.txt`? Is the block the fork offered and the orchestrator did not take
     (`fork_pre/pre_src_ledger_optional_d8.txt`, on rounds 31's and 32's records' echoes of round 33's sentence on
     what a sweep lists) rightly left out, and does the record say so truly ("Recorded, not changed")?
   - **The fill.** Twenty names were filled before any wrap: eighteen from `orch/r34_pre_values_final.json` and the
     gate script's two. Does each value match its source: `NBANNER`, `TBANNER`, `SBANNER` and `BBANNER`, GitHub and
     `origin/main`; `NREST`, `NPATHS`, `NGROUPS`, `LBYTES` and `LENC`, the pack simulations
     (`orch/pass_facts/r34_pre_pack_sim_{trial2,final}.txt`); `FINALT`, `MAINAFTER`, `HEADSAFTER`, `NPR`, `PRBYPR` and
     `PRDIST`, the final read's kept outputs (`orch/r34_facts_final_stdout.txt`, `orch/pass_facts/*_final.txt`);
     `NSUBS` and `NFILES`, the pass; `PRPATHS` and `LINKFILES`, the last gate run's? `GATES`, the record's paragraph
     on the gates, was written before the second and third gate runs (the second values file holds it, and its file
     time precedes `orch/r34_pre_gate_trial2.txt`'s), and the sentence after it, on the range pre-commit run, before
     that run: is each statement true of the third run's kept outputs and of `orch/r34_pre_precommit{,_status}.txt`,
     and does the `--to-ref` commit that `orch/r34_pre_toref.txt` names have the freeze's tree? `HEADSAFTER` and
     `MAINAFTER` were read at 2026-11-13 00:15:50Z by a tool whose reflog listings stopped at 2026-11-12 (the common
     brief's "Since the freeze"): does any statement they make reach past what was read? Does
     `fork_pre/pre_fill_names.md` name every placeholder the sources hold, and was every other value read before it
     was filled?
   - **The windows** (`orch/r34_pre_build_stdout.txt` lists them, at `4963cb52`): h1025 `:41-42` (its Supersedes line,
     stopped by a `max end`), `:113-123` and `:157-159` (its round recipe), `:161-276` and `:332-366` (its G-TMP
     step), `:367-370` ("If no PR exists"), `:383-395` (its landing), `:419-421`, `:471-475` and `:593-596` (state
     words), `:790-791` (its Line citations), `:815-827` (its Git state) and `:860-864` (its pull history); the ledger
     `:13498-13507`, `:17890-17899` and `:18056-18059` (item 37); and the parent `:524-525` (its C6), `:585-636` (its
     O13) and `:676-703`. For each: is its old text verbatim from its file, did it grow as the builder's docstring
     says, and does its new text hold exactly the old words with only the block's phrase pairs changed? Run a scratch
     copy of `tmp/phase16-round34/o/r34_block_words.py` on `orch/r34_pre_spec.txt`, which prints each block's changed
     words. Did any rewrap change a line's indentation, merge a list item, touch a table row, a fence or a heading, or
     split a code span? Is any short line left at a window's start or end where the next text fits, and do any two
     windows touch? Print windows with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides
     indentation). The orchestrator's and the fork's calls: h1025's `:161-276` went from 116 lines to 40, its order
     for #2360, its armed auto-merge, its two merge routes, its figures and its re-arm giving way to one paragraph,
     with a pointer to `:170-265` at `4963cb52` for the rest; and the no-seam rule made long rewraps (h1025's
     `:332-366`, 35 lines to 51, and `:815-827`, 13 to 30, and the parent's `:585-636`, 52 to 80). Did the cut drop
     anything a later session still needs that the paragraph does not carry, and did each long rewrap move only the
     words its block's pairs name?
   - **The append and the in-place changes.** The record rides on an `EXACT` block on round 33's last item in the
     ledger (`+ R34_PRE_RECORD`): is it placed, spaced and terminated as its neighbours are, and were its figures and
     the docstring's filled before wrapping? The two `SUBLINES` blocks, with no rewrap (lines at `4963cb52`): h1025's
     Key context line on gate G-TMP (`:789`), and the PR body draft's `:67-69`, where a Files entry for
     `conf/tmp_path_literal_baseline.json` is inserted after the `util/ad-hoc/` entry, its counts left as
     `_BASELINE_`, and the landing line is extended. Are only the named phrases changed, does the inserted entry
     render as its neighbours do, does any line of the pass pass 512 characters, and is the entry's "all under
     `util/ad-hoc/`" true of the 168 files (`orch/pass_facts/r34_gtmp_branch_count_4963cb52.txt`)?
3. **The record against its sources.** The pre-launch pass's record is the last entry of Phase 16's Consensus record
   (the ledger, `:17620-17845`). Re-derive every figure, time, id, quote and file name in it from the source it names,
   item by item: round 34's first launch and its stop (the briefs' hashes and their time in
   `orch/r34_briefs_sha256_launch.txt`; the two Agent calls and the two lanes' transcripts, as far as the common brief
   lets you read them; `launch1_ratelimited/`'s counts and hashes; juniper-ml#2543's times; that session's last
   record); the owner's rulings of 2026-11-12 (the lines and times the record gives, by the reads the common brief
   allows; each option's text against what the record says the owner chose; the 14 hours and 53 minutes;
   `orch/pass_facts/r34_window_activity_1112_0900_to_2302_pre2.txt`); juniper-ml#2360's last days (its fifteen commits
   and their verification, its timeline, its runs, its merge, the three tests' six failures in
   `orch/pr2360_probe/unittest_e2e_684c9751.txt`, the baseline's 315 files and 453 lines with 291 and 262, the
   squash's message, and what is on `main` since, by blob); "Since round 33's freeze" (`main`'s eleven moves and four
   more, 132 commits and 787 paths and then 136 and 794; the four siblings' moves; the seven batches; the spans'
   compares; the two actor probes over 25 windows and the spans in which no transcript holds a tool call; the sweeps'
   counts; the open PRs at three reads; the legs, the trio, `:8211` and the triage); the fork's own findings; "What
   this pass changed", line by line against the diff; and "Not verified" (is each item truly unverified, and is 483
   files and 1,649 lines the sum it says?). Does the record give every run of the gate script and every fill, and does
   it rewrite nothing an earlier round's record states?
4. **The banner on `main`.** The relaunch handoff's SUPERSEDED banner is outside the artifact, on `main` by
   juniper-ml#2553. Does `origin/main`'s copy equal its writer's version (`fd6102c3`'s; the kept copy in
   `tmp/phase16-round34/orch/`) with only the banner and one blank line inserted at line 3, and is
   `orch/r34_pre_relaunch_handoff_bannered.md` that blob? Does the banner reproduce by the builder's rule at 117 with
   its `> ` prefix, one space after `>`, from `orch/r34_pre_banner_src.txt` with `BDATE=2026-11-13` (by a script of
   your own that imports the builder's `wrap()`: the banner tool now refuses, `main` holding the bannered blob), and
   is that source the fork's draft byte for byte? Is every statement in it true at its date: the sessions and their
   times; juniper-ml#2543's landing at 00:39:19Z and "fourteen minutes after"; the two matters it says the handoff got
   wrong when written, #2360's runs and failing tests, and juniper-harcot's five pulls of 2026-11-10; and what it
   gives as overtaken since (the owner's answers, #2360's merge, the three more batches of pulls, `main`'s moves to
   `15b5d9bb` and to `8e077b9f`, the first launch's scratch, and the open PRs' 40 and 42)? It was built at 2026-11-13
   00:02:32Z and merged at 00:15:31Z: is anything in it in the present tense that was past by then, or dated later
   than it could know? Was juniper-ml#2553 one file in one verified commit, merged by `util/safe_merge.py`
   (`orch/r34_pre_banner_pr_{open,safe_merge}.txt`)?
5. **Re-derive every figure, quote and source line the pre-launch pass adds outside its record**, from the sources its
   docstring names, among them: the branch's count by `main`'s checker and its baseline at `187e3258`, 1,196 lines in
   168 files at `4963cb52`, 989 in 32 passes, 166 in 107 archived review scripts and 41 in 29 others (rerun
   `tmp/phase16-round34/o/r34_gtmp_branch_count.py` from a scratch copy on a scratch tree, with
   `orch/pass_facts/gtmp_main/`'s copies; and count again at `1e5ac104`, which adds this pass); the worktree dry run's
   eleven raised entries, its 20 against 23 and its five dropped entries
   (`orch/pass_facts/r34_pre_baseline_dryrun_{classes,in_worktree}_pre1.txt`); the times and ids of #2360's story in
   the G-TMP step; `main`'s three dated statements of the baseline's size; the add/add probe
   (`orch/pass_facts/r34_pre_addadd_probe_pre1.txt`); the landing's REST calls, 4,773 for 2,197 paths in 63 groups,
   with 4,359 at `36ef1019` and 4,765 at `4963cb52`, "188 paths and 406 calls apart", and the ledger's 1,634,659 bytes
   and 2,179,548 encoded, with 1,581,537 and 1,609,839 (rerun
   `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` from a scratch copy on `1e5ac104`); every pull O13 now
   lists from 2026-11-09 21:57:00Z to 2026-11-12 11:28:44Z, with its repository, time and shas, juniper-harcot's six
   of 2026-11-10 among them, and every pull it says stays out, from the twelve HEAD reflogs read as files; the two
   spans in which no transcript holds a tool call; what each trio primary's six pulls brought (canopy's twelve commits
   and 28 files, cascor's nine and 27 with five modules, data's ten and 23 with one, by `git -C … diff --stat` or
   GitHub's compare; `orch/pass_facts/r34_pre_trio_span_compare_pre2.txt`); the juniper-ml primary's path in h1025's
   Git state, each checkout, pull and commit from 2026-11-09 15:08:53Z to 2026-11-12 23:11:06Z, the three commits it
   took and GitHub's verification of them, and the three scripts' blobs at every commit it has stood on since
   2026-11-12 08:06:11Z; eleven repositories under `Juniper/` until juniper-harcot's clone of 2026-11-10 01:12:13Z and
   twelve since; the two questions the parent's O13 now holds open, against `main`'s R-OBS handoff's own words; the 34
   scripts, 14 drivers, 11 and 23 that the G-TMP step keeps from earlier rounds, where the pass moved their state
   words; and item 37's and C6's `ee265fde`, `b9167bdc` and `c68e6b4c`.
6. **Shape, cites and counts of the pre-launch pass.** Count the cells of every table row in the 4 files against each
   table's header. Report every line the pass added that is over 512 characters or over the width its block's `GROW`
   line gives (118 in the ledger and h1025, 135 in the parent), any added Markdown line, fences aside, with an odd
   count of backticks, and any added line that breaks a sentence over a line shorter than its paragraph's wrap without
   cause (`util/ad-hoc/2026-11-07_phase16_r30_a_hand_breaks.py`). Then every line number the pass and its record cite:
   does each point at what it names at the commit it names (h1025's `:170-265` at `4963cb52`; the checker's
   `:100-101`; the push script's `:142-151`, `:53`, `:121` and `:108-110`; the reaper's `:110-115` and `:180-186`,
   "the same file at `96c54b9f` and on `main`"; `util/isolated_stack.bash`'s lines in O13, which are `f694a450`'s, now
   that the juniper-ml primary holds #2360's script), or is it undated where the file has moved? The pass made h1025
   14 lines shorter and moved every line after its `:42` at `4963cb52`: `orch/fork_pre/pre_line_cites.md` records a
   sweep of the cites of h1025's lines (`fork_pre/h1025_cites_{living,round_handoffs,relaunch_and_briefs}.txt`, by
   `tmp/phase16-round34/o/r34_pre_h1025_cites.py`) and the record says none that is unpinned was true at `4963cb52`.
   Check the sweep's method, its counts and each block's shift against the pass as frozen (the fork measured the
   shifts on its own drafts, before the orchestrator's edits added lines), and say whether any living document's cite
   of an h1025 line is false at `1e5ac104` that was true at `4963cb52`. Then the counts:
   `util/ad-hoc/e2e_finding_triage.py --note <1e5ac104's ledger copied to scratch>`, expecting 86 / 64 / 1 / 2 / 19,
   with 5 open P1 and 14 open P2; the PR's 2,197 paths (`git diff --name-only f694a450 1e5ac104`) and 1,927 Python
   files; the link check's 1,781 files; G5's whole scope; and the email and secret scan's three and seven shapes
   against round 33's.

## Part 2 — round 33's pass (`36ef1019` to `4963cb52`)

Round 33's pass, its builder, test, fill and build tools, its probes and its lane `o` are archived in the freeze and
unchanged at `1e5ac104`; of its ten files, the pre-launch pass changed four again (the ledger, h1025, the parent and
the PR body draft), so compare a replay with `4963cb52`'s copies, never `1e5ac104`'s.

7. **Replay round 33's pass.** Materialise `36ef1019`'s copies of the 10 files it touches in a scratch tree, run
   `git show 4963cb52:util/ad-hoc/2026-11-09_phase16_ledger_round33_corrections.py` there from the tree's root, and
   compare each result byte for byte with `4963cb52`'s copy. Run it a second time: does it refuse? Say whether its
   docstring and `--check` are accurate, whether its docstring names each change's source truly, and whether its list
   of what lies outside the pass is complete against `git diff --name-only 36ef1019 4963cb52`.
8. **Round 33's spec builder, its test, the fill, the template and the generator.** In a scratch root that holds
   `36ef1019`'s 10 files at their paths, copies of `tmp/phase16-round33/orch/`'s inputs
   (`r33_src_{h1025,ledger,rest}.txt`, `r33_{record,archive}_src.txt`, `template_{head,tail}.txt`,
   `template_doc_src.txt`, `template_mid_consts.txt`) at the same relative paths, round 19's
   `tmp/phase16-round19/o/r19_wrap_items.py` and `r19_wrap_spans.py`, and `4963cb52`'s copies of the generator, of
   `…_r33_o_r33_spec_build.py` (as `tmp/phase16-round33/o/r33_spec_build.py`), of `…_r33_o_r33_wrap_q.py` (as
   `tmp/phase16-round33/o/r33_wrap_q.py`) and of `…_r33_o_r33_build_pass.py`, run the build with `2,196 1,781 74 0`.
   Does it reproduce `r33_spec.txt`, `pass_r33_template.py.txt`, `r33_{record,archive}_wrapped.txt`,
   `template_doc_wrapped.txt`, `r33_build_stdout.txt` and the frozen pass byte for byte? The orchestrator's call:
   `…_r33_o_r33_move_tools.py`, rewritten whole for this pass, moved five of the copied tools one round on (27
   replacements, each required to match once; the pre-move copies in `orch/pre_move/`), among them the build tool's
   file set, its comment on how its own figures are filled (Lane 16P-R33A's NIT 3) and the spec builder's docstring
   (its NITs 1 and 2), and ran three times, each on the pre-move copies: with nine files at 14:17:26Z (its first form,
   tools and output in `orch/move_run1/`), with ten once the round-30 reports-in handoff joined the set, and again
   once the gate script's header, still at nine, was corrected (its last output in `orch/r33_move_tools_stdout.txt`).
   Does the archived build tool declare those ten and no other, does the pass declare and use each of them, does the
   archived move tool's replay on the pre-move copies reproduce the five archived tools, were the spec builder, the
   test and the fill tool byte-identical across the three runs as the archive section says, and are the builder's
   corrections true of round 20's builder (`tmp/phase16-round20/o/r20_spec_build.py`) and of its own code?
   - **Round 33's fork's drafts and the orchestrator's edits.** A fork of the session that wrote the pass re-derived
     round 33's findings (`tmp/phase16-round33/orch/r33_findings_rederived.md`) and drafted the spec's three sources
     and a fourth for the round-30 reports-in handoff (`r33_src_extra_r30rp.txt`, which the orchestrator appended to
     the third), the record's two parts, the archive section's template, the pass's docstring and the new banner's
     source, with eighteen probes of its own (`orch/fork_rd/`: sixteen archived as `…_r33_o_r33_rd_*.py`, and
     `rd_parity.py` and `rd_relocated.py`, byte copies of round 32's fork's, not). The orchestrator kept the drafts as
     the fork returned them (`orch/fork_drafts/`, copied at 14:52:13Z) and then edited them in place; the record says
     each later edit is the diff of a draft with its kept copy. Is each kept copy the fork's last write of that draft
     (its file time against the fork's last write of it), does the findings file re-derive each round-33 finding as
     round 33's record states it, and does each diff with the final sources (`r33_src_{h1025,ledger,rest}.txt`,
     `r33_record_part{1,2}.txt`, `r33_archive_src_tmpl.txt`, `template_doc_src.txt`, `banner_r33rp_src.txt`) change
     only what the record, the archive section or the common brief gives as the orchestrator's? Does each archived
     `r33_rd_*` equal its `fork_rd/` source below the archiver's three header lines, and are `rd_parity.py` and
     `rd_relocated.py` byte copies of round 32's fork's?
   - **Round 33's fill.** The record's source is a template that `…_r33_o_r33_fill_json.py` assembled from
     `r33_record_part{1,2}.txt` (`r33_record_src_tmpl.txt`), the archive section's is `r33_archive_src_tmpl.txt`, and
     that tool ran the archived `…_r33_o_r33_fill_facts.py` three times: on `r33_fill_values_trial.json`, and twice on
     `r33_fill_values_final.json`, the first time with `SHAPES` a placeholder and the banner tool run too, the second
     after `SHAPES` was set (the common brief). Do the two parts make the template? Does the fill, given the final
     values, reproduce both filled sources (`r33_{record,archive}_src.txt`) byte for byte, and does each value match
     what round 33's sources show (the final re-read in `pass_facts/*_final.txt` and
     `orch/r33_facts_final_stdout.txt`, the sweeps it names, lane `o`'s label in `orch/r33_o_label.txt`, its archive's
     outputs in `o/`, its fixes in `orch/r33_o_codeql_fix.txt`, the tools-run count in `orch/r33_r33_tools_run.txt`
     and the short lines in `orch/r33_short_lines_r33rp.txt`)? Was every value read before it was filled, and does the
     record give every fill run?
   - **Round 33's builder and its test.** Round 33's builder is round 32's with its docstring's round words moved, its
     paragraph on that move rewritten and two slips in it corrected. Diff the two archived builders
     (`…_r32_o_r32_spec_build.py`, `…_r33_o_r33_spec_build.py`): did anything but the docstring change, and is each
     docstring change true? Does `…_r33_o_r33_test_builder.py` test what its docstring says (T1, T2, T2b, T3 to T5)?
     Its T1 rebuilds round 32's spec from `1067347f`'s files in `tmp/phase16-round33/orch/tree_1067/`: do those equal
     `1067347f`'s nine, and would T1 fail if a stop changed? Rerun the test from a scratch copy only (run in the
     worktree, it rewrites round 33's kept specs), and compare its output with
     `tmp/phase16-round33/orch/r33_test_builder_stdout.txt`; was that output kept before the first build (its file
     time against the first gate trial's, `orch/r33_gate_trial1.txt`) and before the fork's spec trials
     (`orch/fork_rd/spec_trial*_stdout.txt`), as the record says, and what ran the builder before it?
   - **Round 33's windows** (`r33_build_stdout.txt` lists them, at `36ef1019`): h1025 `:91-102` (its G5 paragraph),
     `:155-156`, `:207-226` (its G-TMP step), `:376-387` (its landing), `:801-805` (its Git state), `:834-838` (its
     pull history) and `:904-906`; the ledger `:14243-14250` (its Instruments), `:17047-17052`, `:17131-17133`,
     `:17192-17193`, `:17208-17220`, `:17221-17255`, `:17260-17272`, `:17275-17279`, `:17354-17356` and `:17796-17800`
     (item 37); the parent `:521-523` (its C6) and `:594-625` (its O13); the archive record `:1507-1511` and
     `:1530-1578`; and the banners' (r30rp `:7-9`, r30f `:21-29`, r31rp `:3-20`, r31f `:8-31` and r32rp `:3-27`). For
     each: is its old text verbatim from its file, did it grow as the builder's docstring says, and does its new text
     hold exactly the old words with only the block's phrase pairs changed? Run a scratch copy of
     `…_r33_o_r33_block_words.py` on `r33_spec.txt`, which prints each block's changed words. Did any rewrap change a
     line's indentation, merge a list item, touch a table row, a fence or a heading, or split a code span? Is any
     short line left at a window's start or end where the next text fits, and do any two windows touch? Print windows
     with `util/ad-hoc/2026-10-28_phase16_r15_o_show.py` (the Read tool hides indentation). The orchestrator's call:
     the no-seam rule made long rewraps (h1025 `:376-387`, 12 lines to 25, the ledger's `:17221-17255`, 35 to 42, the
     parent's `:594-625`, 32 to 44, the archive record's `:1530-1578`, 49 to 62, and r32rp's `:3-27`, 25 to 40, all at
     `36ef1019`). Was each needed, and did each move only the words the block's pairs name?
   - **Round 33's appends.** Round 33's record rides on an `EXACT` block in the ledger (`+ R33_RECORD`), and the Round
     33 archive section on the archive record's `:1530-1578` block (`+ R33_ARCHIVE`): is each placed, spaced and
     terminated as its neighbours are? Were the record's, the archive section's and the docstring's figures filled
     before wrapping?
   - **Round 33's in-place changes** (`SUBLINES`, no rewrap; lines at `36ef1019`): h1025's Supersedes line (`:11-41`)
     and its Changed list (`:878-879`), and the PR body draft's Files (`:51-52`) and its `util/ad-hoc/` entry
     (`:65-66`), where the G5 account's clause moved to the start of the entry's continuation line so that no line of
     the pass passes 512 characters (the orchestrator's). Are only the named phrases changed, does each `\n` inserted
     start a line indented as its neighbours, and does the moved clause render as it did?
9. **Round 33's banners.** The new SUPERSEDED banner, outside the pass, of the round-33 reports-in handoff (r33rp;
   `tmp/phase16-round33/orch/banner_r33rp_*`, filled, wrapped and inserted by `…_r33_o_r33_banners.py`), and the five
   the pass changes (r30rp, r30f, r31rp, r31f and r32rp): does each reproduce by the builder's rule at 117 with its
   `> ` prefix, one space after `>`, and does r33rp equal its kept pre-banner copy
   (`tmp/phase16-round33/orch/r33rp_before_banner.md`) with only its banner and one blank line inserted at line 3? Is
   the blank line before each **Written** there? Is every statement in the banners true at its date: the sessions and
   their transcripts' times and prompts (the common brief allows names, sizes, times, record types, and each
   plain-string prompt's time, length, compaction flag and approval phrase), each handoff's own times (`stat`), what
   was false when written, what was overtaken (among them the juniper-ml primary's checkout and pull at 2026-11-09
   14:19:28Z to 14:19:32Z, which the pass's final re-read found), whether each banner gives its handoff's O13
   omissions as wrong when written or as overtaken since, rightly, and the merge approvals?
10. **Re-derive every figure, quote and source line round 33's pass adds**, from the sources its docstring names,
    among them: the round-33 lanes' findings at `36ef1019`; the owner's ruling on O13's list scope (the ask sweeps'
    kept outputs, and the call at line 418 of session `4d06bd18`'s transcript by
    `tmp/phase16-round34/o/r34_ask_options.py`); session `6290230e`'s transcript at the lines the record and the
    fork's findings cite, session `4f56e8ee`'s at lines 1453 and 1456 (commands only, as the common brief allows) and
    session `af588a27`'s records' types and times at lines 5094 to 5110; the primaries' HEAD and `origin/main`
    reflogs, read as files, for 2026-11-03 to 2026-11-09, with the 2026-11-09 pulls, the juniper-ml primary's
    checkouts, its signed commit `b9d74619` and GitHub's verification of it; what each 2026-11-09 pull brought
    (`git -C … diff --stat`); `util/isolated_stack.bash` and `util/recurrence_env_preflight.bash` at every commit the
    juniper-ml primary stood on; the push scripts' lines the landing cites and its REST count, 4,359 at `36ef1019`
    (`util/ad-hoc/2026-09-24_push_phase9_signed_groups.py` and `util/push_signed_commit.py`); the ledger's size and
    its base64 length at `36ef1019`; the job of `ci.yml`'s `-k RealEngine` line at `4bae7520` and `a03680c8`; `main`
    from `4bae7520` to `1710ea90` (juniper-ml#2530 to #2533 and #2529), its 120 commits and 615 paths since `f694a450`
    and their overlap with the branch; juniper-canopy#806 and #807 and the canopy primary's fetch of 15:00:07Z;
    `git merge-tree` of `0b256139` with `1710ea90`, and the two sides' `unittest` lines and `AGENTS.md` counts; the
    transcripts' lines it cites (by records' types and times, but where the common brief allows more); the file times
    it gives; the four legs' listeners and guards, and the trio's ports and guard directory; the open PRs' paths and
    those they share with #2360; every session's AskUserQuestion answers (round 33's kept sweeps); and round 33's
    archive outputs, CodeQL fixes, G5 rewrites, hand edit and scans, and the 16 excluded files the listings do not
    recognise. Then the record's figures: the PR's 2,196 paths (`git diff --name-only f694a450 4963cb52`), the link
    check's 1,781 files (`tmp/phase16-round33/orch/r33_linkcheck.txt`), the 107 lane probes (72 and 35) and 74 + 0
    lane-`o` files, the 452 excluded (436 recognised by content and 16 not; by blob five copies of #2360's files at
    `96c54b9f`, ten byte copies of scratch files and one deliberate control), the 47 predicted CodeQL alerts in 37
    probes and their fixes, the five in five lane-`o` scripts and their fixes, the 18 G5 lines in 16 probes, their
    fifteen rewrites by the tool and one hand edit, the three G-TMP lines left as archived, and how many archived
    probes there are at `4963cb52` (1,678 `.py` files at `36ef1019`, 182 and 1,496, with eight `.bash` besides: say
    what each part counts at `4963cb52`, and at `1e5ac104`, where the pre-launch pass adds one file). The
    orchestrator's calls: the archive section gives lane `o`'s 74 scripts and its gate script as 27 invoked by name by
    15:07:39Z, eleven only through another, the fork's sixteen in the fork's transcript, `r33_banners.py` after that
    count only and 20 never run (`orch/r33_r33_tools_run.txt`, counted with the word boundary over three transcripts):
    is each class right, and do they sum? The record gives the pre-commit run's `--to-ref` commit by a pointer to
    `orch/r33_toref.txt`, since that commit's tree holds the record: is that so, and does the file name it?
11. **The G5 account.** Round 33 archived sixteen probes with G5 lines, fifteen rewritten by the G5 tool and lane
    `a`'s `a_reflogs` edited by hand, and moved the account to 123 in its three living places. Count the G5 markers at
    `4963cb52` and at `1e5ac104`: does every statement of the account give 123 (115 by the tool and 8 by hand), alike,
    and does any living statement of it, or of the probes it counts, still say 107? Is the hand edit's marker the form
    the account counts, and does the edit keep the probe's behaviour? Is `git grep -l 'gate G5' -- util/ad-hoc` 162 at
    `36ef1019`, as Lane 16P-R33A gave it, and what is it at `4963cb52` and at `1e5ac104`?
12. **Round 33's probes, lane `o` and the gate script.** Each of the 181 new archived `.py` files (`…_r33_{a,b}_*.py`
    and `…_r33_o_*.py`) compiles (compile with `cfile=` into your scratch: `python3 -m py_compile` writes into
    `util/ad-hoc/__pycache__/`), and the prescreen (`util/ad-hoc/2026-10-05_codeql_python_prescreen.py`) is silent on
    them. Each lane probe rebuilds from its source (`tmp/phase16-round33/lane16PR33A/`, `…/lane16PR33B/`) under the
    archiver's header with only its recorded edits (the fixer's in 37, the pre-fix copies in
    `tmp/phase16-round33/orch/pre_codeql/`; the G5 tool's in fifteen, the before copies in
    `tmp/phase16-round33/g5_before/`; and the hand edit of `a_reflogs`, its pre-edit copy in `g5_before_hand/` and its
    diff in `r33_g5_hand_diff_a_reflogs.txt`), and each lane-`o` file from `tmp/phase16-round33/o/` with only the
    fixer's edits in five (their pre-fix copies in `tmp/phase16-round33/orch/pre_codeql_o/`). Is any script the
    orchestrator or its fork ran for round 33 missing from lane `o`, or any archived one not run? The orchestrator's
    calls: the three G-TMP lines in lane `a`'s `a_fill_check` and `a_move_check`, docstring paths under placeholder
    roots, were left as archived for #2360's regeneration to count; and the fork's `rd_parity.py` and
    `rd_relocated.py` were left out of lane `o` as byte copies of round 32's fork's. Is each right, the first now that
    #2360 has merged without them and this PR's own baseline commit is to list them (the pre-launch pass's G-TMP
    step)? The gate script (`util/ad-hoc/2026-11-09_phase16_r33_o_r33_rebuild_and_gate.bash`): is it its source
    (`tmp/phase16-round33/o/r33_rebuild_and_gate.bash`) below its header, byte for byte, does its third header line
    name round 33, and does the pinned shellcheck pass it as archived (run it on a copy in your scratch)? Read the ten
    markers of pre-commit's `detect-private-key` (pre-commit-hooks `v6.0.0`) from pre-commit's cached copy, read-only:
    does any file round 33 added hold one whole?
13. **Round 33's shape.** Count the cells of every table row in the 10 files and the new handoff against each table's
    header. Report every line round 33 added that is over 512 characters, over 118 in the ledger, h1025 or the archive
    record, and any added Markdown line, fences aside, with an odd count of backticks. Report any line round 33 added
    that breaks a sentence over a line shorter than its paragraph's wrap without cause. Then grep `4963cb52`'s files
    for every line number round 33's pass and record cite: does each point at what it names there, or is it dated? Say
    which of them the pre-launch pass moved at `1e5ac104` (item 6).
14. **Round 33's counts.** Run `util/ad-hoc/e2e_finding_triage.py --note <4963cb52's ledger copied to scratch>`.
    Expect 86 / 64 / 1 / 2 / 19, with 5 open P1 and 14 open P2, as at `1e5ac104` (item 6).
