# Phase 16 (the port) — common brief for every validator lane, round 35, on its pre-launch pass's freeze

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`9645cbbc`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`, committed on 2026-11-15 at 04:49:44Z (git's author and committer time, and the branch's
  reflog; tree `300afe18`): round 35's pre-launch pass (below) applied to round 34's pass's freeze. Its parent is that
  freeze, **`57ab577a`**, committed at 02:32:08Z (tree `d2189389`), whose parent is round 34's input, the freeze of
  round 34's pre-launch pass, `1e5ac104`, then round 33's freeze, `4963cb52`, then `36ef1019`, `1067347f`, `36f40700`,
  `63129d40`, `2c433c1b`, `c5e1a1bb`, `bec1f529`, `1956d8d9`, `c356c26c`, `da8a682d`, `7be65215`, `1b79662c`,
  `5c27a3a6`, `bc31fc3c`, `7b300397`, `8471c092`, `a2c5572e`, `cb1186d2`, `216b4985`, `c5bb0300`, `cc2bd0ba`,
  `4dcd0cd7`, `6a098df8`, `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`,
  `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 9645cbbc:<path>`; `git diff 57ab577a 9645cbbc -- <path>` for the pre-launch
  pass's changes (4 paths); and `git diff 1e5ac104 57ab577a -- <path>` for round 34's (309 paths). Never read the
  working tree: it may change while you work. The branch's head is the artifact at this brief's build, but name the
  commit, never `HEAD`: the next freeze moves it.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; that record's last three entries are the record of round 34's pre-launch pass, round 34's record and,
  after it, the record of round 35's pre-launch pass (`:17632-17896`, `:17897-18187` and `:18188-18309` at `9645cbbc`;
  the first two were `:17632-17890` and `:17891-18181` at `57ab577a`, the pre-launch pass having grown the first by
  six lines).
- **What rounds 1 to 34 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md`,
  `…/2026-10-27_validator_reports_phase16_port_round12.md`,
  `…/2026-10-28_validator_reports_phase16_port_round{13,14,15}.md`,
  `…/2026-10-29_validator_reports_phase16_port_round{16,17,18,19}.md`,
  `…/2026-10-30_validator_reports_phase16_port_round{20,21}.md`,
  `…/2026-11-01_validator_reports_phase16_port_round{22,23}.md`,
  `…/2026-11-03_validator_reports_phase16_port_round24.md`,
  `…/2026-11-04_validator_reports_phase16_port_round{25,26,27}.md`,
  `…/2026-11-06_validator_reports_phase16_port_round{28,29}.md`,
  `…/2026-11-07_validator_reports_phase16_port_round30.md`, `…/2026-11-08_validator_reports_phase16_port_round31.md`,
  `…/2026-11-09_validator_reports_phase16_port_round{32,33}.md` and
  `…/2026-11-14_validator_reports_phase16_port_round34.md` (all in the freeze).
- **What round 34 changed** (`git diff 1e5ac104 57ab577a`, 309 paths):
  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round34_corrections.py` makes 56 exact substitutions in 8
    files: h1025 (21), the ledger (23), the parent
    `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md` (3), Phase 16's PR body draft
    (2), `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (4), and the banners of the round-30
    frozen handoff (`HANDOFF_2026-11-08_canopy-phase16-round30-frozen-round31-next.md`, r30f, 1), the round-31 frozen
    handoff (`HANDOFF_2026-11-08_canopy-phase16-round31-frozen-round32-next.md`, r31f, 1) and the round-33 reports-in
    handoff (`HANDOFF_2026-11-09_canopy-phase16-round33-reports-in-pass-next.md`, r33rp, 1). Round 15's archived
    generator (`util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py`) wrote it from a spec
    (`tmp/phase16-round34/orch/r34_spec.txt`) and a template (`tmp/phase16-round34/orch/pass_r34_template.py.txt`).
    Every block of that spec is an `EXACT` block that `tmp/phase16-round34/o/r34_spec_build.py` built from
    `tmp/phase16-round34/orch/r34_spec_src.txt`, the three filled sources `r34_src_{h1025,ledger,rest}.txt` joined,
    which `tmp/phase16-round34/o/r34_fill_facts.py` filled from the templates
    `orch/r34_src_{h1025,ledger,rest}_tmpl.txt`: the first fork's drafts of those sources, renamed when the
    orchestrator found that they carried the final read's time, the landing's figures and the G-TMP count as
    placeholders, which round 33's fill, reaching only the record and the archive section, would have left in the
    pass. That builder is round 33's with its docstring's round words moved and its paragraph on that move rewritten;
    `tmp/phase16-round34/o/r34_test_builder.py` tested it before the first build (`orch/r34_test_builder_stdout.txt`,
    2026-11-15 00:59:01Z): T1 rebuilding round 33's spec from `36ef1019`'s ten files (`orch/tree_36ef/`), T2 round
    32's from `1067347f`'s (`tmp/phase16-round33/orch/tree_1067/`), T2b round 25's from `c356c26c`'s, its `max end`
    stop asserted, T3 and T4 round 22's builder failing round 23's two `>` cases, each for its own reason, T5 the
    builder's code but for its docstring and comments equal to round 33's, and T6, new, the column-0 `#` rule against
    a control with that rule cut (Lane 16P-R34A's calls). `tmp/phase16-round34/o/r34_move_tools.py`, rewritten whole
    (its copied form `orch/pre_hand/r34_move_tools.py.txt`), moved six of the copied tools one round on (35
    replacements, each required to match once; the pre-move copies in `orch/pre_move/`) and ran twice, each on the
    pre-move copies: at 00:58:02Z, which left one line of the JSON fill tool's docstring 143 characters wide (its
    first form, tools and output in `orch/move_run1/`), and at 00:58:48Z once that move was rewrapped
    (`orch/r34_move_tools_stdout.txt`); after the move `r34_fill_facts.py` was written whole, to fill the spec's
    templates too, and `r34_build_pass.py` edited to fill and check the joined spec source (their moved forms
    `orch/pre_hand/r34_{fill_facts,build_pass}.py.moved.txt`). A first fork of the pass's session (agent
    `a8e33b5d8219c0eae`, 01:03:24Z to 01:39:10Z) re-derived round 34's findings at source
    (`orch/r34_findings_rederived.md`, with its eight probes in `orch/fork_rd/`, archived as `…_r34_o_r34_rd_*.py`,
    and its inline commands in `orch/fork_rd/rd_inline_cmds_fork.md`) and drafted the spec's three sources, the two
    new banners' sources, the archive section's template, the pass's docstring source and the record's two parts; its
    eleven drafts as it returned them are kept in `orch/fork_drafts/` (copied at 01:39:42Z), so that each of the
    orchestrator's later edits is the diff of a final source with its kept draft (`orch/r34_inline_cmds_65ea.md` lists
    them). The record's source is a template that `tmp/phase16-round34/o/r34_fill_json.py` assembled from
    `orch/r34_record_part{1,2}.txt` (`r34_record_src_tmpl.txt`), the archive section's is
    `orch/r34_archive_src_tmpl.txt` and the docstring's `orch/template_doc_src.txt`; every fill ran through
    `r34_fill_json.py`, on `orch/r34_fill_values_trial.json`, `_trial2.json`, `_final1.json`, `_final2.json` and
    `_final.json` (the first fork's draft of the values, with 24 names, `CHECKFORK` not yet among them, is
    `fork_drafts/r34_fill_values_pass1.json`, copied as `orch/r34_fill_values_pass1.json`), and inserted the two new
    banners with `--banner` (`orch/r34_banners_stdout{,_final}.txt`; the first insertion's files kept in
    `orch/banner_run1/`). `tmp/phase16-round34/o/r34_build_pass.py`, run by the gate script
    `tmp/phase16-round34/o/r34_rebuild_and_gate.bash`, filled the builder's four figures, wrapped the record and the
    archive section with round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and the docstring with
    `tmp/phase16-round34/o/r34_wrap_q.py --paras`, assembled the template from
    `orch/template_{head,mid_consts,tail}.txt` and the wrapped docstring, ran the spec builder and the generator, and
    checked the pass (`orch/r34_build_stdout.txt`, the last build's). The gate script ran five times, each restoring
    the eight files from `1e5ac104` and rebuilding: with `2,198 1,781 100 0` at 01:43:33Z
    (`orch/r34_gate_trial1.txt`), `2,491 1,787 91 0` at 01:58:43Z and 02:04:13Z (`r34_gate_trial2.txt`,
    `r34_gate_final1.txt`), and `2,498 1,787 91 0` at 02:28:48Z and 02:30:13Z (`r34_gate_final2.txt`,
    `r34_gate_final.txt`). The landing's figures were measured by
    `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` on commits of the index's tree that no ref holds
    (`orch/r34_{trial2,final1,final2}_commit.txt` and, for the final tree, `orch/r34_toref.txt`; outputs
    `orch/pass_facts/r34_pack_sim_{trial2,final1,final2,final}.txt`). A second fork (agent `a567ba92ecba21443`,
    02:06:09Z to 02:23:10Z) checked the orchestrator's own edits and the values filled at the build at source, with
    the tools the session edited and the sweep on the applied tree (`orch/fork_check/`: its diffs of each final source
    with its draft, its seven probes `fc_*.py` with their outputs, and its inline commands `fc_inline_cmds.md`), and
    found one MAJOR (the ledger's two sizes), seven MINORs and six NITs, which the record says were each taken or
    recorded. The pre-commit run over the PR's range ended with exit 0 (`orch/r34_precommit{,_status}.txt`), and the
    freeze followed. Round 34's record lists what each substitution answers: among them h1025's landing, its dry run
    kept before the push and its resume (Lane 16P-R34A's MAJOR 1, Lane 16P-R34B's MAJOR 2), step 2's pin to
    `187e3258`'s blobs (Lane 16P-R34B's MAJOR 1), the G-TMP step's baseline rule (its MAJOR 3) and reaper clause (Lane
    16P-R34A's MAJOR 2), the recipe's pre-launch pass before every round (the owner's ruling of 2026-11-15), O13 with
    juniper-harcot's merges and the owner's two rulings of 2026-11-13, C6, the pull history and item 37 bound by O13's
    close, the G5 account at 137, the pre-launch pass's record and rounds 31 to 33's, the probe-archive record and
    three banners; its "Recorded, not changed" and "Not taken" (none) close it. The freeze message lists the gates
    (`git log -1 --format=%B 57ab577a`, redirected to a scratch file and printed without the lines that hold `@`: it
    ends in attribution trailers; its source is `orch/r34_freeze_msg.txt`).
  - **Outside the pass:** round 34's 194 archived lane probes (`util/ad-hoc/2026-11-14_phase16_r34_{a,b}_*.py`, 154 of
    lane `a`'s, from its root and its twelve forks' directories, and 40 of lane `b`'s: 96 predicted CodeQL alerts in
    62 of them, 94 fixed in 60 by the fixer and two by hand; 13 G5 lines in 13, eleven rewritten by the G5 tool and
    two of lane `a`'s, `a_forkD1_replay_move` and `a_forkD1_setup_testroot`, edited by hand; 13 G-TMP lines in six,
    left as archived); the orchestrator's 91 Python scripts of round 34 (`util/ad-hoc/2026-11-15_phase16_r34_o_*.py`,
    the first fork's eight `r34_rd_*`, the relaunch fork's five `r34_rl_*` and #2360's regression runner among them:
    six CodeQL fixes in six, one G5 hand edit, of `r34_build_common_brief.py`, its values derived from `Path.home()`,
    and six G-TMP lines in three, left as archived); its two gate scripts, archived by hand as
    `…_r34_o_r34_rebuild_and_gate.bash` and `…_r34_o_r34_pre_rebuild_and_gate.bash`; the second fork's seven probes,
    archived by hand as `…_r34_o_r34_fc_*.py`; round 34's report archive and its three briefs; and two handoffs new to
    the tree, each with a SUPERSEDED banner that `tmp/phase16-round34/o/r34_banners.py`, rewritten whole, filled,
    wrapped and inserted: `HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md`
    (h1113, its banner `:3-25`) and `HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md` (h1115,
    `:3-19`), their pre-banner copies kept as `tmp/phase16-round34/orch/h111{3,5}_before_banner.md`. With lane `o`'s
    hand edit the G5 account becomes 137, 126 by the tool and eleven by hand (the probe-archive record's Round 34
    section, `:1739-1900` at `57ab577a` and at `9645cbbc`).
  - Round 34's sources are in this worktree's gitignored `tmp/phase16-round34/`, kept under the owner's retention
    ruling: the relaunched lanes' directories `lane16PR34{A,B}/`; the first launch's `launch1_ratelimited/` (Sources);
    the blob listings (`blobs/`, 46); the lane archive's outputs (`r34_archive_{dryrun,run}.txt`, the dry run's kept
    copy `r34_archive_dryrun_kept.txt` and the re-dated first dry run's `*_dated1115.txt`,
    `r34_excluded_by_content.txt`, `r34_unrecognised_by_blob{,_a,_b}.txt`, `r34_unrecognised_cmp_{a,b}.txt`,
    `r34_unrecognised_none_diffs.txt`, `r34_archive_report_check.txt`); the CodeQL fixer's runs on the lane probes
    (`r34_codeql_fix{,_refused1,_still2}.txt`, `r34_codeql_hand_diff_*.txt`, `codeql_stage/`) and on lane `o`
    (`orch/r34_o_codeql_fix.txt`, `orch/r34_o_codeql_diff_*.txt`); the G5 and G-TMP runs (`r34_g5_*.txt`,
    `g5_before/`, `g5_before_hand/`, `g5_before_hand_o/`, `g5_reverse/`, `r34_gtmp_lanes_after.txt`,
    `orch/r34_o_g5_*.txt`, `orch/r34_o_gtmp.txt`); the archive step's scans (`r34_new_files{,_with_handoff}.txt`,
    `r34_email_secret_scan_archive.txt`, `r34_detect_private_key{,_run}.txt`, `r34_marker_scan_reports.txt`,
    `r34_marker_paths_{reports,handoff}.txt`), prescreens (`r34_prescreen_probes{,_after}.txt`,
    `orch/r34_o_prescreen{,_after}.txt`) and compile checks (`r34_compile_probes.txt`, `orch/r34_o_compile.txt`); the
    compiled probes (`pyc/`); and `replay/`, the pass replayed on `1e5ac104`'s eight files (`r34_replay_run.txt`,
    `r34_replay_second.txt`), beside the pre-launch pass's `replay_pre/`. In `o/` are the round's tools as run. In
    `orch/` are the pass's sources and outputs: the spec's templates, filled sources, joined source and spec; the
    record's parts, its template and the archive section's, and their filled and wrapped texts; the docstring's texts;
    the template's parts and the assembled template; the six values files; the builder test's output and specs; the
    move's pre-move copies, first run and output; the hand edits' copied forms (`pre_hand/`); the two forks' files
    (`r34_findings_rederived.md`, `fork_rd/`, `fork_drafts/`, `fork_check/`); the banners' sources, filled and wrapped
    texts, first run and pre-banner copies; the build's, the apply's and the gate runs' outputs, with the gates' own,
    which each run overwrote, so that they are the last run's (`r34_pr_paths.txt`, `r34_pr_py.txt`,
    `r34_md_changed.txt`, `r34_triage.txt`, `r34_table_cells.txt`, `r34_width_{round,added}.txt`,
    `r34_g5_scope_full.txt`, `r34_prescreen_pr.txt`, `r34_email_secret_scan.txt`, `r34_marker_{scan,paths}.txt`,
    `r34_gtmp_branch_count.txt`, `r34_linkcheck.txt`); the trees and commits the figures were measured on
    (`r34_{trial2,final1,final2,final}_tree.txt`, `r34_{trial2,final1,final2}_commit.txt`, `r34_toref.txt`); the
    pre-commit run's output and status; the staging lists (`r34_untracked_before_add{,2}.txt`); the freeze message
    (`r34_freeze_msg.txt`); lane `o`'s label and archive outputs (`r34_o_label.txt`, `r34_o_archive_*`,
    `r34_archive_bash_{stdout,shellcheck}.txt`, `r34_archive_fc_by_hand_stdout.txt`,
    `r34_fc_{prescreen,g5,gtmp,compile}.txt`); the tools-run count (`r34_r34_tools_run.txt`); the sweeps
    (`r34_sweep_classes_*`, `r34_para_sweep_*`, `r34_living_docs.txt`, `r34_round_handoffs{,_ls}.txt`); the inline
    commands of the archive (`r34_inline_cmds_0fe9.md`) and of the pass (`r34_inline_cmds_65ea.md`); the reports as
    read (`reports_read/`); the pre-launch pass's and the relaunch's files (`r34_pre_*`, `fork_pre/`,
    `fork_relaunch/`, `pr2360_probe/`, `tree_36ef/`, `r34_*_relaunch*`); and `pass_facts/`, the facts by read, the
    pass's with the suffix `pass1` for 2026-11-15 00:46:44Z and `final` for 01:54:04Z (the pre-launch pass's reads
    have `pre1`, `pre2` and, before the pass's final read reused it, `final`; the relaunch's `relaunch0`, `relaunch`
    and `relaunch_check`; the archive session's `archive0fe9`), among them the ask sweeps, the reflogs' listings, the
    trio spans' compares, the actor probes and the pack simulations. Rounds 14 to 33's sources remain in
    `tmp/phase16-round14/` to `tmp/phase16-round33/`. Read all of it read-only.
- **What round 35's pre-launch pass changed** (`git diff 57ab577a 9645cbbc`, 4 paths):
  - **Why there is one.** By the owner's standing instruction of 2026-11-15 (00:11:51Z, "Every round", in h1025's
    round recipe), the orchestrator folds into the frozen text, before each launch, what is already known to make it
    false, and freezes that first. This round's session read what was known since `57ab577a` and found nothing that
    makes it false (`tmp/phase16-round35/orch/r35_prelaunch_findings.md`). Its fork (agent `a1febea441f2da3c8`),
    launched at 03:37:58Z to build this round's briefs on `57ab577a`, found one slip in that freeze while it built
    them: the record of round 34's pre-launch pass cites, for its ask sweeps of 2026-11-13 00:11:35Z, two outputs that
    round 34's pass's final read overwrote on 2026-11-15 by reusing their suffix, `final`. The session had the fork
    draft, build and gate a pass for it, and froze that pass as `9645cbbc`. The briefs built on `57ab577a` were never
    launched; these are rebuilt on `9645cbbc`. No lane's report is behind the pass, no lane has read its text, and no
    other fork checked it: you are the first to review it. Its record, the last entry of Phase 16's Consensus record
    (`:18188-18309`), gives its sources, its changes and what it left.
  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round35_prelaunch_corrections.py` makes 5 exact substitutions
    in 3 files: the ledger (2: the re-pointed cite in round 34's pre-launch record, now `:17757-17769`, and the new
    record, appended after round 34's), h1025 (2: the landing's figures, `:386-402`, and its Changed list,
    `:1007-1012`) and Phase 16's PR body draft (1: its Files entry, `:70`). Round 15's archived generator wrote it
    from a spec (`tmp/phase16-round35/orch/r35_pre_spec.txt`) and a template (`orch/pass_r35_pre_template.py.txt`,
    from `orch/r35_pre_template_{head,mid_consts,tail}.txt` and the wrapped docstring,
    `orch/r35_pre_doc_wrapped.txt`). Every block of that spec is an `EXACT` block that
    `tmp/phase16-round35/o/r35_spec_build.py` built from `orch/r35_pre_spec_src.txt`, the three filled sources
    `orch/r35_pre_src_{ledger,h1025,rest}_filled.txt` joined. That builder is round 34's, unmoved: the copy tool's
    copy of `tmp/phase16-round34/o/r34_spec_build.py`. `tmp/phase16-round35/o/r35_pre_test_builder.py` checked it
    before the first build (`orch/r35_pre_test_builder_stdout.txt`, 2026-11-15 04:25:18Z): P1, its code equal to round
    34's builder's; P2, it rebuilt round 34's spec byte for byte (`orch/r35_pre_test_p2_spec.txt`) from round 34's
    sources on `1e5ac104`'s eight files (`orch/tree_1e5a/`), with the 48 window stops round 34's build printed.
    `tmp/phase16-round35/o/r35_pre_build_pass.py`, run by the gate script `o/r35_pre_rebuild_and_gate.bash`, filled
    the three sources, the record's template (`orch/r35_pre_record_src_tmpl.txt`, from
    `orch/r35_pre_record_part{1,2}.txt`) and the docstring's source (`orch/r35_pre_doc_src.txt`) from a values file,
    wrapped the record with round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and the docstring with
    `o/r35_wrap_q.py --paras`, ran the builder and the generator, and checked the pass
    (`orch/r35_pre_build_stdout.txt`, the last build's). The build tool, the gate script, the builder test and the
    G-TMP counter are round 34's pre-launch pass's, moved one round on by hand; their copied forms are in
    `orch/pre_hand/` (`r35_pre_build_pass.py.copied.txt`, `r35_pre_rebuild_and_gate.bash.copied.txt`,
    `r35_pre_test_builder.py.copied.txt` and `r35_gtmp_branch_count.py.copied.txt`), and the gate script gained one
    line, the G-TMP count. The gate script ran four times, each restoring the three files from `57ab577a` and
    rebuilding: twice on `orch/r35_pre_values_trial.json`, both into `orch/r35_pre_gate_trial1.txt`, the first run
    stopping at its build (h1025's landing window given an indent of eight where its lines have seven) and the
    second's output overwriting the first's; on `r35_pre_values_trial2.json` at 04:44:29Z (`r35_pre_gate_trial2.txt`);
    and on `r35_pre_values_final.json` at 04:45:25Z (`r35_pre_gate_final.txt`). The landing's figures were measured by
    `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` on commits of the index's tree that no ref holds
    (`orch/r35_pre_trial2_commit.txt`, `bf813e43`, and, for the final tree, `orch/r35_pre_toref.txt`, `a5cd1935`;
    outputs `orch/pass_facts/r35_pre_pack_sim_{trial2,final}.txt`). The pre-commit run over the PR's range on
    `a5cd1935` ended with exit 0 at 04:45:52Z (`orch/r35_pre_precommit{,_status}.txt`); the prescreen and G5 passed on
    the pass alone (`orch/r35_pre_{prescreen,g5}_pass.txt`); and the session froze the index the fork had staged, its
    tree `300afe18`, the measured one. The freeze message lists the gates (`git log -1 --format=%B 9645cbbc`, read as
    round 34's is above; its source is `orch/r35_pre_freeze_msg.txt`).
  - **Outside the pass:** nothing tracked. No script was archived: the pass's tools stay in `tmp/phase16-round35/o/`
    and the fork's reads and inline commands in `orch/fork_pre/` (`fp_inline_cmds.md`) for round 35's archive. The
    briefs built on `57ab577a`, with their sources, are kept in `orch/brief_build1/` (their sha256 in
    `orch/r35_briefs_sha256.txt`; these briefs' in `orch/r35_briefs_sha256_9645.txt`).
- **The handoffs and sessions this round runs from.** Round 34's relaunch ran from the relaunch handoff,
  `HANDOFF_2026-11-12_canopy-phase16-round33-frozen-round34-relaunch-next.md` (on `main`, not in this branch:
  juniper-ml#2543, `fd6102c3`, with its SUPERSEDED banner since juniper-ml#2553, `c85c960c`), in session
  `07e7105d-dd51-48d8-b29f-17aee98863a8`; its archive from
  `HANDOFF_2026-11-13_canopy-phase16-round34-prelaunch-frozen-relaunched-reports-next.md` (h1113), in session
  `0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8`; and its pass from
  `HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md` (h1115), in session
  `65eabfc3-50d8-4a10-a3b1-0b23e835308c`; h1113 and h1115 are in the freeze, each with its SUPERSEDED banner. After
  the freeze that session wrote `HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md` (h1115f; its file
  time 2026-11-15 02:34:44Z), which is untracked in the worktree and is to take its SUPERSEDED banner at round 35's
  freeze. This round runs from h1115f's goal statement, in session `71f42d9f-c16d-4c8e-8c80-1901fa220826`, whose fork
  (agent `a1febea441f2da3c8`) built these briefs and drafted, built and gated the pre-launch pass, which the session
  froze ("Since the freeze"). You may read h1115f from the working tree, read-only: with this brief and your lane
  brief it is the only working-tree file you may read, apart from the scratch files they name.

## Sources you may read

- **The 2026-10-10 text** at its round-10 freeze `a0c731e2`, a local commit on branch
  `provenance/canopy-e2e-phase12-local-2026-10-10`. The freeze also holds the excerpt the port used:
  `reports/e2e-canopy-2026-09-02/phase16-port/port_source_2026-10-10_text.md`.
- **The evidence:** `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, and the archived readers in `util/ad-hoc/`.
  Many readers import siblings from their own directory, so copy what a reader imports into your scratch directory
  under the same names.
- **This repository's refs and reflogs**, read-only: `git for-each-ref`, `git branch --list`, `git rev-list`,
  `git log -g`, `git cat-file`, `git worktree list`, `git config --get-regexp`, `git count-objects`. You may also run
  `git merge-tree --write-tree --name-only <a> <b>` (and without `--name-only`), which writes objects but no ref and
  no working-tree file. Other sessions' fetches move `origin/main`, this round's none: it held `12cd4d22`, `main`'s
  head, at 05:06Z, at this brief's build, so read any newer commit of `main` by `gh api` GETs. Fetch nothing.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`. Read it ONLY with
  `git -C … show <rev>:<path>`, `… diff …`, `… log …` (including `log -g`), `… branch --contains …`,
  `… rev-list …`, `… rev-parse …`, `… worktree list`, `… config --get-regexp …`, `… count-objects -v` or
  `… tag --contains …`, and its `.git/logs/` files by reading them. Never check out, fetch, pull or write there. The
  revisions are:
  - `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0` (canopy `main` at the
    port), `da08414f` (canopy `main` from canopy#764), `3f0fb949` (canopy `main` from 2026-10-27 22:58:55Z),
    `987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), `7fb3a159` (from
    2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z to 2026-10-30 18:18:34Z),
    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from 2026-10-30
    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z to 2026-11-06 13:20:50Z), `63fe4b6d` (canopy `main` from
    19:36:03Z to 2026-11-03 14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z to
    2026-11-03 14:58:16Z), `3729b0d6` (canopy `main` from 2026-11-03 14:48:09Z to 23:22:43Z, canopy#787, and the
    primary's `origin/main` from 14:58:16Z to 2026-11-04 21:03:09Z), `5c8387c4` (canopy `main` from 2026-11-04
    10:07:49Z, canopy#786) and `af650373` (canopy `main` from 10:48:27Z to 2026-11-08 00:58:45Z, canopy#788, the
    primary's `origin/main` from 2026-11-04 21:03:09Z to 2026-11-08 00:58:59Z, and its head from 2026-11-06 13:20:50Z
    to 2026-11-08 08:33:07Z), `733b6a3e` (canopy `main` from 00:58:45Z to 01:21:24Z, canopy#797, and the primary's
    `origin/main` from 00:58:59Z to 03:15:33Z), `63a2f3d7` (canopy `main` from 01:21:24Z to 2026-11-09 10:21:36Z,
    canopy#802, the primary's `origin/main` from 03:15:33Z and its head from 08:33:07Z, each to 2026-11-09 10:37:12Z),
    `b4b01904` (canopy `main` from 10:21:36Z to 14:59:18Z, canopy#806, the primary's `origin/main` from 10:37:12Z to
    15:00:07Z, and its head from 10:37:12Z to 21:57:01Z), `d2cc7cd1` (canopy `main` from 14:59:18Z to 15:29:00Z,
    canopy#807, and the primary's `origin/main` from 15:00:07Z to 15:30:56Z), `609a26a3` (canopy `main` from
    15:29:00Z, canopy#808, and the primary's `origin/main` from 15:30:56Z to 21:57:00Z), `7e777a13` (the primary's
    head from 21:57:01Z to 2026-11-10 11:56:40Z), `0b657c6b` (its head from 11:56:40Z to 20:43:43Z), `3f4b3f22` (its
    head from 20:43:43Z to 2026-11-12 02:00:50Z), `0d7c393f` (its `origin/main` from 00:43:38Z to 08:01:20Z, and its
    head from 02:00:50Z to 08:06:12Z), `51426d9c` (its `origin/main` from 08:01:20Z to 08:37:42Z, and its head from
    08:06:12Z to 11:28:41Z), `ee265fde` (canopy `main` from 08:24:26Z to 2026-11-13 00:34:12Z, canopy#815, the
    primary's `origin/main` from 08:37:42Z to 2026-11-13 00:34:27Z, and its head from 11:28:41Z to 2026-11-13
    09:49:59Z), `b9417b2f` (canopy `main` from 2026-11-13 00:34:12Z to 01:02:06Z, canopy#816, and the primary's
    `origin/main` from 00:34:27Z to 01:05:34Z), `55ac2168` (canopy `main` from 01:02:06Z to 2026-11-15 01:19:37Z,
    canopy#817, the primary's `origin/main` from 2026-11-13 01:05:34Z to 2026-11-15 01:21:04Z, and its head from
    2026-11-13 09:49:59Z to 2026-11-15 02:05:18Z), `57d90dec` (canopy `main` from 2026-11-15 01:19:37Z to 01:40:29Z,
    canopy#818, the v0.10.0 release proposal, and the primary's `origin/main` from 01:21:04Z to 01:40:40Z) and
    `528efa3c` (canopy `main` since 01:40:29Z, canopy#819, the primary's `origin/main` since 01:40:40Z, and its head
    since 02:05:18Z), all held locally;
  - `c7846b4e` (canopy#776), `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
  - Read anything not held locally with `gh api` GETs.
- **juniper-cascor and juniper-data**, the primaries at `/home/pcalnon/Development/python/Juniper/juniper-cascor`
  and `…/juniper-data`. Read them ONLY with `git -C … log` (including `log -g`), `… rev-parse …`,
  `… diff --stat …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.
- **juniper-cascor-client**, the primary at `/home/pcalnon/Development/python/Juniper/juniper-cascor-client`. Read it
  ONLY with `git -C … log`, `… rev-parse …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.
- **The canopy verify worktrees' files**, read-only by path (`ls`, `stat`, `readlink`; never git in them):
  `/home/pcalnon/Development/python/Juniper/worktrees/juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887`
  and `…/juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`. Do not print a log's contents.
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below and for `:8211`, the recurrence port,
  `ps -o pid=,ppid=,lstart= -p <pid>`, `readlink /proc/<pid>/cwd`, `readlink /proc/<pid>/fd/<n>`,
  `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline` matches a pattern. Print booleans, pids, times, file names
  and working directories, never a command line. For the four legs only, you may read three variables from
  `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL`, `JUNIPER_CANOPY_DEMO_MODE` and `JUNIPER_CANOPY_BUILD_DATE`
  (the `build_date` that `/v1/health` serves); print no other.
- **`/tmp/juniper-e2e` and the experiment root `~/.local/state/juniper-experiments`**, read-only: `test -e`, `ls`,
  `stat` and `find … | wc -l`; of a pid file, its first line only. Write nothing in either, and copy nothing out of
  either: a log's contents stay unread. Note that reading a file under `/tmp` restarts its age (round 14's record):
  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there. The demo legs' two copies,
  `canopy-805{8,9}.2026-10-10-stdout.log` in the experiment root's `e2e-legs-2026-10-10/`, you may also
  `sha256sum`; print no line of either.
- **The trio's log copies** in `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/2026-10-30-trio-stop/`,
  read-only: `ls`, `stat` and `sha256sum` on the three logs, and its `MANIFEST.tsv` and `README.md` in full. Print
  no line of a log.
- **Python's standard library in `JuniperCascor1`** (`/opt/miniforge3/envs/JuniperCascor1/lib/python3.14/`), read-only.
  A measurement that binds sockets or creates temp directories runs only under a base of at most 75 characters inside
  a repository `tmp/` (for example `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/<short name>`), never under
  a longer one: from 80 characters Python's `multiprocessing` silently creates its directory under the system `/tmp`.
- **systemd's tmpfiles configuration and manual pages**, read-only (`/usr/lib/tmpfiles.d/`, `man tmpfiles.d`,
  `man systemd-tmpfiles`), and `systemctl cat tmp.mount` / `findmnt /tmp`. Run no `systemd-tmpfiles` command.
- **pre-commit's cache**, read-only: the cached hooks' sources under `~/.cache/pre-commit/` and, by
  `sqlite3 -readonly`, its `db.db`. You may run the cached shellcheck of the rev the configuration pins
  (`shellcheck-py` `v0.10.0.1`, its path by `db.db`) with `--severity=warning` on copies in your scratch.
- **The turing record's source**, the Linux-host session transcript
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl`.
  Read it ONLY with a script of your own that prints the messages the record archives or names, with their
  timestamps, and nothing else. Never print, copy or summarise any other part of it.
- **The stopping session's notice, and thirty-two transcripts' times and prompts.** Of the round-20 session's
  transcript,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/eec35eb6-c787-41e9-8d9d-aaa9d6d0d351.jsonl`,
  read ONLY its line 77, the `queued_command` record holding the stopping session's notice of 2026-10-30 08:22:46Z, by
  a script of your own that prints that record's prompt text and nothing else. Of
  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl`, `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl`,
  `df17bdd3-5136-4645-be79-8e92e2e56dd6.jsonl`, `6134092a-8ace-4e77-937f-2f0b23c982ca.jsonl`,
  `efa7ae40-de20-403d-994a-314f60fc42b2.jsonl`, `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed.jsonl`,
  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl`, `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl`,
  `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`, `7eecef15-b23a-41a8-a4e1-5ad5d270154b.jsonl`,
  `3e9964c1-a32e-46f5-8732-e28fde607664.jsonl`, `38dad48f-61b8-4f27-9162-96235611cd8d.jsonl`,
  `80aca1e5-01a1-4887-8295-a053da107ff1.jsonl`, `4f56e8ee-e610-42c5-a025-e22198059e08.jsonl`,
  `07876821-8668-4d69-8aaa-444ffd082500.jsonl`, `6290230e-773d-4556-9e85-5789e2958b57.jsonl`, with its fork's,
  `…/6290230e-773d-4556-9e85-5789e2958b57/subagents/agent-a17fe384ca4538082.jsonl`,
  `4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8.jsonl`, the transcript of the session that wrote round 33's pass and made
  round 34's first launch, with its two forks',
  `…/4d06bd18-73ce-4aff-8a7b-01d7ba62b3a8/subagents/agent-af5831fbbfc447512.jsonl` and
  `…/subagents/agent-a06ced760baed73f4.jsonl`, and its two lanes', `…/subagents/agent-a352c748a8f85a914.jsonl` and
  `…/subagents/agent-a608d4cd0cfe20ac9.jsonl`, `07e7105d-dd51-48d8-b29f-17aee98863a8.jsonl`, the transcript of the
  session that wrote round 34's pre-launch pass and relaunched round 34, with its fork's,
  `…/07e7105d-dd51-48d8-b29f-17aee98863a8/subagents/agent-a0542deeb703fd9ea.jsonl`, and its two relaunched lanes',
  `…/subagents/agent-a4e78eaacb7e0dd1d.jsonl` and `…/subagents/agent-a189e900f9e317343.jsonl`,
  `0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8.jsonl`, the transcript of the session that archived round 34, and
  `65eabfc3-50d8-4a10-a3b1-0b23e835308c.jsonl`, the transcript of the session that wrote round 34's pass, with its two
  forks', `…/65eabfc3-50d8-4a10-a3b1-0b23e835308c/subagents/agent-a8e33b5d8219c0eae.jsonl` and
  `…/subagents/agent-a567ba92ecba21443.jsonl` (all now in
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/71f42d9f-c16d-4c8e-8c80-1901fa220826.jsonl`,
  with its fork's, `…/71f42d9f-c16d-4c8e-8c80-1901fa220826/subagents/agent-a1febea441f2da3c8.jsonl`, read only their
  names, sizes and times (`stat`); of each its records' `type` and `timestamp` keys; and, by a script of your own, for
  each `user` record whose message content is a plain string, its line, its `timestamp`, its length, whether its
  `isCompactSummary` key is true (a compaction summary, which quotes earlier prompts) and whether the string contains
  `merge approval granted`. Print no prompt text. Of `tmp/phase16-round25/orch/r24f_before_banner.md`,
  `tmp/phase16-round25/orch/r25rp_before_banner.md`, `tmp/phase16-round26/orch/r25f_before_banner.md`,
  `tmp/phase16-round26/orch/r26rp_before_banner.md`, `tmp/phase16-round27/orch/r27rp_before_banner.md`,
  `tmp/phase16-round28/orch/r28rp_before_banner.md`, `tmp/phase16-round29/orch/r29rp_before_banner.md`,
  `tmp/phase16-round30/orch/r29f_before_banner.md` and `tmp/phase16-round30/orch/r30rp_before_banner.md`, their `stat`
  too; and, in full, the two writers' versions round 32's orchestrator rebuilt,
  `tmp/phase16-round32/orch/r30f_writer_version.md` and `tmp/phase16-round32/orch/r31rp_writer_version.md`, the two
  pre-banner copies round 32 kept, `tmp/phase16-round32/orch/r31f_before_banner.md` and
  `tmp/phase16-round32/orch/r32rp_before_banner.md`, the one round 33 kept,
  `tmp/phase16-round33/orch/r33rp_before_banner.md`, and the two round 34 kept,
  `tmp/phase16-round34/orch/h1113_before_banner.md` and `tmp/phase16-round34/orch/h1115_before_banner.md`. Of session
  `4f56e8ee`'s transcript and its fork's,
  `…/4f56e8ee-e610-42c5-a025-e22198059e08/subagents/agent-adccee59442f947f3.jsonl`, you may also print, by a script of
  your own, the `name` and the `command` input of each `tool_use` part at the lines round 32's record and the archive
  record's Round 31 section cite for the run classes (525, 988, 1249, 1340, 1453, 1690, 1712, 1786 and 1803 of the
  first; 153, 375, 403 and 411 of the fork's) and at line 1456 of the first, which round 33's record cites, and
  nothing else. Of session `6290230e`'s transcript you may print the same, with the `file_path` input of an Edit or
  Write call, at the lines round 33's record and `tmp/phase16-round33/orch/r33_findings_rederived.md` cite (1195 to
  1201, 1421, 1439, 1481, 1506, 1608, 1625, 1631, 1649, 1673, 1696, 1755, 1778, 1883, 1901, 1907, 1932, 1936 and
  3142), and nothing else; of session `af588a27`'s,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/af588a27-c09e-40b6-9479-8233f10f712b.jsonl`,
  only its records' `type` and `timestamp` keys at its lines 5094 to 5110. Of session `4d06bd18`'s transcript, you may
  print its AskUserQuestion call at line 418 (the owner's question on O13's list scope, with its options) by
  `tmp/phase16-round34/o/r34_ask_options.py`; of it and its first fork's, by a script of your own, the line, the
  `timestamp` and the `command` input of each `tool_use` part that runs a Bash command, up to the record of round 33's
  freeze's commit (2026-11-09 15:19:43Z); of its two Agent calls at lines 2220 and 2222, which launched the first
  launch's lanes, the `timestamp`, the `subagent_type`, the `description` and the prompt's length, never its text; and
  of each of those two lanes' transcripts, its line count, the `model` of its assistant records, and its last record's
  `type`, `timestamp` and, where that record is an API error message, its text. Of session `07e7105d`'s transcript,
  you may print its AskUserQuestion calls at lines 397 and 1245 (the owner's three questions of 2026-11-12 00:36:37Z,
  on #2360's order, O13's list and round 34, and the one of 08:06:27Z, on gate G-TMP, each with its options) by the
  same tool, their answers being in the ask sweeps' kept outputs; for a phrase the artifact quotes from it, the line,
  type, timestamp and origin of each record that holds the phrase, by `tmp/phase16-round34/o/r34_phrase_records.py`,
  which prints none of a record's text; of each of its plain-string `user` records, its `origin` kind, its opening
  marker and where the session stood (the last part of its `cwd`, and its `gitBranch`), by
  `tmp/phase16-round34/orch/fork_relaunch/rl_record_kind.py`, which prints no text either; of it and its fork's, by a
  script of your own, the line, the `timestamp` and the `command` input of each `tool_use` part that runs a Bash
  command, up to the record of the pre-launch pass's freeze's commit (2026-11-13 00:20:12Z); and of each of its two
  relaunched lanes' transcripts, its last assistant text, the lane's report, by
  `tmp/phase16-round34/o/r34_last_report_text.py` into your scratch. Of session `0fe90bb3`'s transcript, you may print
  its AskUserQuestion call at line 1605 (the owner's three questions of 2026-11-15 00:09:03Z, on the model and the
  agents for round 34's pass's fork and round 35's lanes, on a pre-launch pass before every round, and on the banner
  on `main`, with their options) by `tmp/phase16-round34/o/r34_ask_options.py`, their answers (its line 1617,
  00:11:51Z) being in the ask sweeps' kept outputs, and, by a script of your own, the line, the `timestamp` and the
  `command` input of each `tool_use` part that runs a Bash command. Of session
  `218ff61e-cc0e-4537-8eb8-9bef4341c862`'s,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/218ff61e-cc0e-4537-8eb8-9bef4341c862.jsonl`,
  only its AskUserQuestion calls at lines 1765 and 1790 (the owner's questions of 2026-11-13 on the restart's test
  gate and on who may move the juniper-ml primary, with their options), by the same tool, their answers (its lines
  1777 and 1808) being in the ask sweeps' kept outputs. Of session `65eabfc3`'s transcript and its two forks', by a
  script of your own, the line, the `timestamp` and the `command` input of each `tool_use` part that runs a Bash
  command and the `file_path` input of each Edit or Write call, up to the record of the freeze's commit (2026-11-15
  02:32:08Z); of its two Agent calls, which launched the forks, the `timestamp`, the `subagent_type`, the
  `description` and the prompt's length, never its text; and of each fork's transcript, its last assistant text, the
  fork's return, by `tmp/phase16-round34/o/r34_last_report_text.py` into your scratch. Of this round's session's
  transcript, of each of its plain-string `user` records, its `origin` kind, its opening marker and where the session
  stood, by `rl_record_kind.py`; by a script of your own, the line, the `timestamp` and the `command` input of each
  `tool_use` part that runs a Bash command, up to the record of the pre-launch pass's freeze's commit (2026-11-15
  04:49:44Z); and of its Agent call at its line 890, which launched its fork, the `timestamp`, the `subagent_type`,
  the `description` and the prompt's length, never its text. Of its fork's transcript, by a script of your own, the
  line, the `timestamp` and the `command` input of each `tool_use` part that runs a Bash command and the `file_path`
  input of each Edit or Write call, up to that commit, and of each of its plain-string `user` records, its line, its
  `timestamp`, its length and whether its `isCompactSummary` key is true (one is: a compaction summary, which quotes
  earlier prompts; print none of it). Of either, nothing else: no prompt text and no assistant text.
- **The primaries' reflogs**, for O13's pulls and the records' fetches: `.git/logs/HEAD` and
  `.git/logs/refs/remotes/origin/main` of each repository directly under `/home/pcalnon/Development/python/Juniper/`,
  twelve since juniper-harcot was cloned there on 2026-11-10 (`tmp/phase16-round34/o/r34_head_reflogs.py` names them),
  read as files by a script that prints only each entry's old and new sha, its time and its message's first words; for
  this, run no git in them. juniper-harcot is a private repository: print nothing of it but those.
- **GitHub, read-only:** `gh pr view`, `gh pr list` and `gh api` GETs, among them of juniper-ml#2360, #2543, #2546,
  #2547, #2549 to #2551, #2553 to #2557, #2559, #2566 to #2580 and #2582, and of the siblings' PRs and commits the
  artifact and this brief name; give `gh pr list` a `--limit` above the count it prints, its default being 30. Create,
  comment on and edit nothing, and run no GraphQL mutation. Read a PR's auto-merge request, a commit's author,
  committer or message, a PR's body and a timeline's actors only through a `--jq` that prints no email address: a
  squash commit's message and many PR bodies end in attribution trailers. The account has 5,000 REST calls an hour,
  shared by every session on it: page no more than you need.
- **The /tmp directive's records**, read-only: the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.
- **Round 34's sources and this round's tools**, read-only: everything under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round34/`
  that the artifact section above names, and, in this worktree's `tmp/phase16-round35/`, the round's tools in `o/`
  (round 34's, copied by `o/r35_copy_tools.py` with their paths and names moved and nothing else but the facts tool's
  dates; the pre-launch pass's four, moved by hand, `r35_pre_build_pass.py`, `r35_pre_test_builder.py`,
  `r35_pre_rebuild_and_gate.bash` and `r35_gtmp_branch_count.py`; the orchestrator's new reads, `r35_pre_*.py`; and
  the briefs' builders) and `orch/` (the orchestrator's pre-launch findings, `r35_prelaunch_findings.md`, and inline
  commands, `r35_inline_cmds_71f4.md`; the facts reads, `r35_facts_{pre1,launch,prefinal,launch2}_stdout.txt`, and
  `pass_facts/`, by suffix; the pre-launch pass's sources, values files, gate outputs, trees, commits, pre-commit run
  and freeze message, `r35_pre_*` and `pass_r35_pre_template.py.txt`, with `pre_hand/`, `tree_1e5a/` and
  `pass_facts/gtmp_main/`; its fork's reads and inline commands in `fork_pre/`, `fp_inline_cmds.md` among them; and
  this brief's sources, with its fork's files and inline commands in `fork_briefs/`, `fb_inline_cmds.md` among them,
  and the first build's briefs and sources in `brief_build1/`), with the pre-launch pass's replay copy,
  `tmp/phase16-round35/replay_pre/`. Many of these files hold an email-shaped string: commit messages and bodies that
  end in attribution trailers (among them `tmp/phase16-round35/orch/r35_pre_freeze_msg.txt`,
  `tmp/phase16-round34/orch/r34_freeze_msg.txt`, `orch/r34_pre_freeze_msg.txt`, `orch/r34_pre_banner_commit_body.txt`,
  `orch/pr2360_probe/wobbly_tmp_pr2360/commit_body_1.txt` and `orch/fork_pre/main_187e3258_message.txt`, the last in
  thirteen lines), and copies of repository files that hold one (`ci.yml`, `CHANGELOG.md`, `docs/REFERENCE.md` and
  tests: `tmp/phase16-round35/orch/pass_facts/ci_yml_{a949d504,bb600136}.txt` among them, and many in the round-34
  lanes' directories and in `tmp/phase16-round34/orch/pr2360_probe/tree/`). Print any such file only through a filter
  that drops every line holding `@`. Run no tool of either round's `o/` in the worktree: the build tool writes the
  pass and its kept texts, the fill tools the record's, the archive section's and the spec's sources, the banner tool
  the handoffs, the move tool the copied tools, the builder test its kept specs, and the gate scripts restore their
  pass's tracked files, round 34's its eight from `1e5ac104` and the pre-launch pass's its three from `57ab577a`,
  rewrite them and stage them. Copy what you run, with its inputs at the same relative paths, into a scratch root, and
  run it there.
- **Round 34's first launch**, `tmp/phase16-round34/launch1_ratelimited/`: its two lanes' scratch (`lane16PR34A/`,
  `lane16PR34B/`), its three briefs as sent (`briefs/`) and its common brief's three sources (`brief_sources/`). Read
  ONLY names, counts, sizes and times (`ls`, `stat`, `find … | wc -l`) and `sha256sum`; open no file there. Those
  lanes reported nothing, and their work is not yours to read: this round's review is your own.
- **`origin/main`'s objects**, with `git show origin/main:<path>`, `git ls-tree origin/main -- <path>`, and `git log`
  and `git diff` on its commits: the relaunch handoff with its banner; `main`'s R-OBS handoff,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-12_r-obs-sc-2-follow-ups-four-ruled-four-open.md`, for the
  two statements the artifact takes from it; gate G-TMP's checker and baseline, `util/tmp_path_literal_check.py` and
  `conf/tmp_path_literal_baseline.json`; the convention doc,
  `notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`; `AGENTS.md`, `CHANGELOG.md`,
  `docs/REFERENCE.md` and `.github/workflows/ci.yml` where the artifact cites them; the launcher's tests and helper
  that #2360's last commit touched; the scripts the artifact gives by blob, `util/isolated_stack.bash`, the
  `util/juniper_repo_tmp.bash` it sources, `util/recurrence_env_preflight.bash`, `util/reap_pytest_orphans.bash` and
  the leg launcher, `util/ad-hoc/2026-09-04_canopy_verify_instance.bash`; and the scripts the landing runs,
  `util/push_signed_commit.py`, `util/ad-hoc/2026-09-24_push_phase9_signed_groups.py`, `util/open_signed_pr.py`,
  `util/wait_for_checks.py` and `util/safe_merge.py`. Read `main` at an earlier commit the artifact or this brief
  names (`187e3258`, `15b5d9bb`, `348777f4`, `fd6102c3`, `c85c960c`, `f9582a74`, `16f2512b`, `a949d504`, `e8c97956`,
  and `eeb5c694` to `12cd4d22`) the same way, and a commit `origin/main` does not hold by `gh api` GETs; print a
  commit's message only without its lines that hold `@`. To run `main`'s checker, copy it and its baseline into your
  scratch and give it a scratch tree: never run it, or its `--update-baseline`, in the worktree.

## Since the freeze (after `9645cbbc`, committed 2026-11-15 04:49:44Z; observed at 05:03:42Z on 2026-11-15, `main` read again at 05:06Z, at this brief's build)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs, read-only git or the files named before you rely on it, and
cite a PR as merged only where GitHub says it is. Compare each event's time with the freeze's commit time
(`git log -1 --format=%cI 9645cbbc`) before you call it "since the freeze". A fact that predates the freeze but is not
in the artifact counts too: say so. The artifact's newest record, round 35's pre-launch pass's, bounds its own "Since
the freeze" by that pass's final read, 2026-11-15 04:31:29Z (its ask sweeps written at 04:37:36Z and 04:38:36Z), 18
minutes before the freeze's commit. The facts below are this brief's read, made with the new suffix `launch2`
(`tmp/phase16-round35/orch/r35_facts_launch2_stdout.txt`, 05:03:42Z, and `pass_facts/*_launch2.txt`), and what moved
between the two reads; the pass's record is the account of what was known before. Other sessions were merging while
this brief was built, so more may have moved by the time you read it: read `main`, the reflogs and the open PRs again
yourself.

- **juniper-ml `main`** stood at `11cac1af` (juniper-ml#2579, merged 04:25:56Z) at the pre-launch pass's final read,
  where its record leaves it, and moved twice after it: to `2afe16fc` (#2580, merged 04:42:44Z, before the freeze: a
  Python 3.15 handoff and five scripts under `util/ad-hoc/`, six files) and, after the freeze and after this brief's
  facts read, to `12cd4d22` (#2582, merged 05:05:40Z: one new Python 3.15 handoff). These are GitHub's merge times;
  the squash commits' own are a second earlier. None of their paths is the branch's (`main`'s paths since `f694a450`:
  924 in 162 commits at the `launch2` read, shared 0,
  `tmp/phase16-round35/orch/pass_facts/r35_main_overlap_launch2.txt`; `12cd4d22`'s one file is not in `9645cbbc`, by
  `git cat-file -e`). At `2afe16fc` gate G-TMP's checker and baseline are still `13695754` and `372c6ce1`, `ci.yml` is
  `da9b9688`, as at `11cac1af` (its `tests` job at `:180`, its `needs: [pre-commit]` at `:183`), `AGENTS.md` still
  gives 244, and `docs/REFERENCE.md` is `b1ff16e2`, as at `11cac1af`
  (`tmp/phase16-round35/orch/fork_briefs/fb_main_blobs_2afe16fc.txt`); neither commit touches a script h1025's landing
  or step 2 names (`fork_briefs/fb_main_after_{11ca,2afe}_stat.txt`). `git merge-tree` of the branch with `main` names
  the same six conflicted files as at the pass's reads (`.github/workflows/ci.yml`, `AGENTS.md`, `CHANGELOG.md`,
  `conf/tmp_path_literal_baseline.json`, `docs/REFERENCE.md` and the convention doc). This repository's `origin/main`
  was fetched to `2afe16fc` at 04:47:40Z and to `12cd4d22` at 05:05:56Z, by other sessions
  (`pass_facts/reflogs_origin_launch2.txt`; the second by `git reflog refs/remotes/origin/main`).
- **The primaries.** No primary's HEAD moved after 2026-11-15 02:05:57Z, the last of the ten pulls the pre-launch
  record gives (`pass_facts/reflogs_head_launch2.txt`), so each stands where that record leaves it, the juniper-ml
  primary on `main` at `eeb5c694`. Of the siblings' `main`s, canopy's (`bab3ec8d`), data's (`de9ff9d6`) and
  cascor-client's (`1ad7f5c8`) are where the record gives them, and cascor's moved after its final read, from
  `28975264` to `f5ffefb7` (04:45:50Z, before the freeze: juniper-cascor's port of juniper-data#530, the Gitleaks scan
  of a PR's whole range, five files, nothing in `src/` outside `src/tests/`;
  `fork_briefs/fb_cascor_2897_f5ff_compare.txt`), none of them pulled. The four legs still listen (`:8052` 2902773,
  `:8053` 2913427, `:8058` 2913613, `:8059` 2913899), each guard's pid its listener's, and the trio's ports and guard
  directory stay empty (`r35_facts_launch2_stdout.txt`).
- **Open PRs:** 35 at 05:03:42Z (233 paths counted by PR, 79 distinct), none sharing a path with the branch
  (`pass_facts/r35_open_pr_paths_bypr_launch2.txt`); the artifact's newest record gives 34 at its final read (174
  counted by PR, 43 distinct). No PR has been opened from `docs/canopy-e2e-phase16`, which has no remote branch
  (`gh api` and `git ls-remote` at 04:46Z, `orch/fork_pre/fp_phase16_{pr,remote}_prefinal.txt`, and again at this
  build, `fork_briefs/fb_phase16_{pr,remote}_launch2.txt`).
- **The owner's questions.** You may not read other sessions' transcripts beyond what Sources allows; the
  orchestrator's side did. The sweep of every session's AskUserQuestion calls since 2026-10-25 by its ten default
  keywords (`tmp/phase16-round35/o/r35_ask_sweep.py`; `pass_facts/r35_ask_sweep_launch2.txt`, written at 05:05:24Z)
  prints what the pre-launch pass's final run printed (`pass_facts/r35_ask_sweep_prefinal.txt`), 25 calls, but that
  session `2d726db0`'s two are now read from the primary's project directory, its transcript having moved there. Run
  with no keyword filter since 2026-11-07 (`pass_facts/r35_ask_sweep_all_1107_launch2.txt`), it prints the same 42
  calls, `2d726db0`'s moved the same way, and answers to the two that were unanswered at the final read, each on
  another arc's matter: session `f5744010`'s, answered at 04:46:17Z (the backup arc's Phase D), and session
  `72668aea`'s, answered at 04:53:13Z (where a harcot session's handoffs and wrappers go). No answer since the
  artifact's final read touches Phase 16, and no sweep can show that no call is pending.
- **The transcripts' places.** The transcripts of sessions `07e7105d-dd51-48d8-b29f-17aee98863a8` (round 34's
  relaunch), `0fe90bb3-5635-4b42-81fb-6ee70b9a9ea8` (its archive) and `65eabfc3-50d8-4a10-a3b1-0b23e835308c` (its
  pass), with their subagents' (`07e7105d`'s fork `agent-a0542deeb703fd9ea` and its two relaunched lanes
  `agent-a4e78eaacb7e0dd1d` and `agent-a189e900f9e317343`; `65eabfc3`'s two forks `agent-a8e33b5d8219c0eae` and
  `agent-a567ba92ecba21443`), are in the primary's project directory,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`, each moved there at its session's exit
  (`65eabfc3`'s file last written at 2026-11-15 03:23:10Z). Session `218ff61e-cc0e-4537-8eb8-9bef4341c862`, which
  holds the owner's two rulings of 2026-11-13 that O13 carries, is there too. This round's session,
  `71f42d9f-c16d-4c8e-8c80-1901fa220826`, writes its transcript in this worktree's project directory,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/`,
  with its one fork's, `…/71f42d9f-c16d-4c8e-8c80-1901fa220826/subagents/agent-a1febea441f2da3c8.jsonl`, which built
  this round's first briefs, drafted, built and gated the pre-launch pass, and built these (Sources gives what you may
  read of each); your own transcript and the other lane's will stand beside them: read neither.
- **This round's session.** It took its task on 2026-11-15 at 03:22:43Z (its transcript's line 58, a plain-string
  record of human origin, 161 characters, holding "merge approval granted"; its line 8, at 03:21:53Z, is a greeting),
  both made in worktree `jaunty-stargazing-llama` before it entered this one by `EnterWorktree` at 03:25:45Z (its line
  216), after a `ListAgents` call at 03:25:40Z (its line 210); it launched its fork at 03:37:58Z (its line 890)
  (`tmp/phase16-round35/orch/fork_briefs/fb_prompt_records_71f4.txt`, `fb_record_kinds_71f4.txt`,
  `fb_tool_calls_71f4.txt`). The fork built the first briefs on `57ab577a`, found slip (e) below in that freeze, and
  drafted, built and gated the pre-launch pass, staging it; the session froze the staged index as `9645cbbc` at
  04:49:44Z (by `git -c commit.gpgsign=false commit -q -F` with `orch/r35_pre_freeze_msg.txt`, the index's tree
  checked equal to `300afe18` first) and had the fork rebuild these briefs on it, the first build never launched. Its
  copies of round 34's tools are in `tmp/phase16-round35/o/`, made by `r35_copy_tools.py`, a hand-written form of
  round 34's copy tool that leaves a round handoff's name alone (its output `r35_copy_tools_stdout.txt`), and are
  unmoved but for the facts tool's reflog dates, extended to 2026-11-16, and the pre-launch pass's four, moved by
  hand; the orchestrator's own new reads are `o/r35_pre_*.py` and `orch/r35_tail_transcript.py`, and the fork's are in
  `orch/fork_briefs/` and `orch/fork_pre/`. Merge approval was granted in that task prompt; h1025's own line says it
  is not carried to a later session. The order is the artifact's: Phase 16 lands next by h1025's Remaining step 1,
  once a round's pass changes nothing.
- **Slips the orchestrator and its fork know of**; confirm each, look for its like, and give replacement text (for
  h1115f, its banner's; for the artifact, a pass's). Four are in h1115f, none of them in the freeze, each recorded,
  not changed, by the pre-launch pass's record and left for h1115f's banner at round 35's freeze: (a) its "Known now"
  names `0578d2ec` alone of `main`'s three moves between round 34's final read and the freeze, and not the ten pulls;
  (b) its Git state's "the juniper-ml primary on `main` at `4a786c81`, its `origin/main` fetched to `e8c97956` at
  01:36:08Z" was false when it was written (the primary at `eeb5c694` from 02:04:55Z, its `origin/main` fetched to
  `0578d2ec` at 02:29:28Z); (c) its "30 open PRs at 02:33Z" is `gh pr list`'s default limit of 30, the facts tool
  counting 37 at 01:54:04Z and 36 at 03:35:59Z; and (d) it gives the freeze's time as 02:32:09Z, where git gives
  02:32:08Z (so do `tmp/phase16-round34/orch/r34_inline_cmds_65ea.md` and
  `tmp/phase16-round35/orch/r35_prelaunch_findings.md`, scratch files). One was in `57ab577a` and is what the
  pre-launch pass corrects: (e) the record of round 34's pre-launch pass cited
  `tmp/phase16-round34/orch/pass_facts/r34_ask_sweep{,_all_1107}_final.txt` for its sweeps of 2026-11-13 00:11:35Z,
  which round 34's pass's final read had overwritten (both lanes' Part 1). One in `9645cbbc` is known to this brief's
  fork, not corrected: (f) the pre-launch record says the findings file's times "are the squash commits' own, a second
  before GitHub's merge times given here", which holds for each commit that file gives, but the record goes on to give
  `91e16a50`'s GitHub time, 03:47:02Z, whose squash commit's own is 03:47:00Z, two seconds earlier
  (`tmp/phase16-round35/orch/fork_pre/fp_main_e8c9_to_11ca.txt`).

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round35/<your lane>/`
  (create it; none exists). It is this worktree's gitignored `tmp/`.
  **Write nothing under `/tmp`**, not even a scratch file: the owner forbade it on 2026-10-26.
  - Set `TMPDIR=/home/pcalnon/Development/python/Juniper/juniper-ml/tmp` (55 characters) in each command that may
    create temp files. Your scratch path is too long to be `TMPDIR` (see the measurement rule above).
  - Your probe scripts go in your scratch directory; the orchestrator archives them afterwards. Keep any download as
    `.txt`, or list it in your Housekeeping.
  - Edit no file in either repository, and create, move or delete no ref.
  - In your Housekeeping, list every directory of yours that holds extractions, copies, reconstructions or
    deliberate controls rather than your own probes.
- **Your forks.** By the owner's ruling of 2026-11-15 (00:11:51Z, "Opus now, 2 at a time"), you run on Opus, and you
  keep at most two forks of your own running at once, each on your model. A fork writes only under your scratch
  directory and follows these rules; give each fork's directory in your Housekeeping, and keep each fork's return in a
  file there.
- **No services.** Start, stop, signal or contact no service. Never touch ports 8051, 8101 or 8202 (the trio's, free
  since its stop) or 8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the
  experiment root. Run no reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.
- **No secrets and no personal data.**
  - Never print environment values, tokens, keys or secrets, and never print an email address. If you meet one, say
    "an email address" and give the file. Commit objects carry one in their author lines, so do not print commit
    headers, and a commit message or a PR body may end in attribution trailers that hold one: print one only without
    its lines that hold `@`. Never run `env`, `printenv` or `set` unfiltered.
  - Send nothing from this host to any external site, and put no personal data in any request.
  - A probe that must hold a secret-scanner's marker strings builds them by concatenation with `+`, so the file
    never holds one whole.
- **The shell guard.** This environment judges each command by its form.
  - It has refused:
    - some compound git commands (others ran);
    - git inside `python -c` or `$(…)`;
    - heredocs, even ones that do not mention git (write files with your file-writing tool instead);
    - loops that run git or `gh`;
    - variables in command or operand position;
    - `sed`/`awk`/`xargs` driven by variables or by a range computed at runtime;
    - git aimed at the main checkout or a sibling worktree.
  - Run plain git commands that redirect to files, then analyse those files with Python scripts saved in your scratch
    directory. A `cd` in one command moves the shell for the next: use absolute paths.
  - If a command is refused, split it; do not evade the guard.
- **Every claim checked against its source.** Re-derive; do not trust the text. For each finding give the evidence:
  a file and line, or the command and its output. Quote a file's bytes, not a comment or a document that describes
  them.

## Your final message is your report

- **The opening line:** `VERDICT: SOUND`, `VERDICT: SOUND-WITH-FIXES` or `VERDICT: UNSOUND`.
- **Findings,** most severe first, each classed BLOCKER / MAJOR / MINOR / NIT. Each finding needs:
  1. the claim, quoted, with where it is;
  2. the evidence;
  3. the fix, with exact replacement text wherever you can give it.

  A MAJOR changes a number, a disposition or an owed action. A MINOR is a wrong statement that changes none of
  those. A NIT is wording. Report a MAJOR only for a statement or owed action in the artifact that is false or that
  a reader following it would carry out wrongly; a better way to say something true is a MINOR or a NIT.
- **What you checked and found correct,** briefly.
- **A final section headed exactly `## Housekeeping`:**
  - the scripts you wrote (full paths);
  - the directories to leave out of any archive;
  - what you could not check, and why;
  - any command the shell guard refused.
