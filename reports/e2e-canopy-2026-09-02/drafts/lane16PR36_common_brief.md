# Phase 16 (the port) — common brief for every validator lane, round 36, on its pre-launch pass's freeze

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`b35c3e5e`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`, committed on 2026-11-15 at 22:33:40Z (tree `a7c644e3`): round 36's pre-launch pass
  (below) applied to round 35's pass's freeze. Its parent is that freeze, **`f89a60a2`**, committed at 13:51:56Z (tree
  `1dff3f2a`), whose parent is round 35's input, the freeze of round 35's pre-launch pass, `9645cbbc`, then round 34's
  freeze, `57ab577a`, then `1e5ac104`, `4963cb52`, `36ef1019`, `1067347f`, `36f40700`, `63129d40`, `2c433c1b`,
  `c5e1a1bb`, `bec1f529`, `1956d8d9`, `c356c26c`, `da8a682d`, `7be65215`, `1b79662c`, `5c27a3a6`, `bc31fc3c`,
  `7b300397`, `8471c092`, `a2c5572e`, `cb1186d2`, `216b4985`, `c5bb0300`, `cc2bd0ba`, `4dcd0cd7`, `6a098df8`,
  `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and
  `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show b35c3e5e:<path>`; `git diff f89a60a2 b35c3e5e -- <path>` for the pre-launch
  pass's changes (5 paths); and `git diff 9645cbbc f89a60a2 -- <path>` for round 35's (242 paths). Never read the
  working tree: it may change while you work. The branch's head is the artifact at this brief's build, but name the
  commit, never `HEAD`: the next freeze moves it.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; that record's last three entries are the record of round 35's pre-launch pass, round 35's record and,
  after it, the record of round 36's pre-launch pass (`:18222-18360`, `:18361-18650` and `:18651-18777` at `b35c3e5e`;
  the first two were `:18222-18360` and `:18361-18647` at `f89a60a2`, the pre-launch pass having grown round 35's
  record by three lines).
- **What rounds 1 to 35 found.** Their lanes' reports, verbatim, are in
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
  `…/2026-11-09_validator_reports_phase16_port_round{32,33}.md`,
  `…/2026-11-14_validator_reports_phase16_port_round34.md` and
  `…/2026-11-15_validator_reports_phase16_port_round35.md` (all in the freeze).
- **What round 35 changed** (`git diff 9645cbbc f89a60a2`, 242 paths):
  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round35_corrections.py` makes 48 exact substitutions in 6
    files: h1025 (17), the ledger (19), the parent
    `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-03_canopy-consolidated.md` (6), Phase 16's PR body draft
    (2), `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (3), and the banner of the round-34
    reports-in handoff (`HANDOFF_2026-11-15_canopy-phase16-round34-reports-in-pass-next.md`, h1115, 1). Round 15's
    archived generator (`util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py`) wrote it from a spec
    (`tmp/phase16-round35/orch/r35_spec.txt`) and a template (`orch/pass_r35_template.py.txt`). Every block of that
    spec is an `EXACT` block that `tmp/phase16-round35/o/r35_spec_build.py` built from `orch/r35_spec_src.txt`, the
    three filled sources `orch/r35_src_{h1025,ledger,rest}.txt` joined, which `o/r35_fill_facts.py` filled from the
    templates `orch/r35_src_{h1025,ledger,rest}_tmpl.txt`. That builder is round 34's with its docstring's round words
    moved; `o/r35_test_builder.py` tested it before the first build (`orch/r35_test_builder_stdout.txt`, 2026-11-15
    12:26:13Z, T1 to T6, equal to its first run's at 12:22:40Z in `orch/move_run1/`). A tools fork (agent
    `a50ee73708067a265`, its commands in `orch/fork_tools/ft_inline_cmds.md`) wrote `o/r35_move_tools.py` whole and
    ran it twice on the pre-move copies (`orch/pre_move/`; its first run's form, six tools and output in
    `orch/move_run1/`; output `orch/r35_move_tools_stdout.txt`): 34 moves in seven tools (the pass builder 6, the spec
    builder's docstring 2, the builder test 14, the gate script 6, the two fill tools 2 each, and the G-TMP count
    tool's docstring 2, added after its first run); it also rewrote `o/r35_banners.py` whole and wrote the template's
    parts (`orch/template_{head,tail,mid_consts}.txt`). A drafting fork (agent `a35118e5975f10f96`, its commands in
    `orch/fork_rd/rd_inline_cmds_fork.md`) re-derived round 35's findings at source (`orch/r35_findings_rederived.md`,
    with its thirteen probes in `orch/fork_rd/`) and drafted the spec's three sources, the record's two parts, the
    archive section's template, the docstring's source, the two banners' sources and the values; it stopped at its
    200-turn limit at 13:06Z, was resumed by `SendMessage` and returned at about 13:12Z, and its eleven drafts as it
    returned them are kept in `orch/fork_drafts/` (13:13:27Z), so that each later edit is the diff of a final source
    with its kept draft. Every fill ran through `o/r35_fill_json.py`, on
    `orch/r35_fill_values_{trial,final1,final2,final_first,final}.json` (the fork's draft,
    `r35_fill_values_pass1.json`, beside them), which also inserted the two new banners with `--banner` (the first
    insertion's files kept in `orch/banner_run1/`). `o/r35_build_pass.py`, run by the gate script
    `o/r35_rebuild_and_gate.bash`, filled the builder's figures, wrapped the record and the archive section with round
    19's `tmp/phase16-round19/o/r19_wrap_items.py` and the docstring with `o/r35_wrap_q.py --paras`, assembled the
    template, ran the spec builder and the generator, and checked the pass (`orch/r35_build_stdout.txt`, the last
    build's). The gate script ran five times, each restoring the six files from `9645cbbc` and rebuilding:
    `orch/r35_gate_trial1.txt` (13:23:19Z), `r35_gate_final1.txt` (13:25:35Z), `r35_gate_final2.txt` (13:45:25Z),
    `r35_gate_final_first.txt` (13:47:07Z, the first final run's, moved aside) and `r35_gate_final.txt` (13:50:45Z).
    The landing's figures were measured by `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` on commits of the
    index's tree that no ref holds (`orch/r35_{trial1,final1,final2}_commit.txt` and `orch/r35_toref{,_first}.txt`;
    outputs `orch/pass_facts/r35_pack_sim_{trial1,final1,final2,final_first,final}.txt`), the last ledger size
    predicted first by wrapping the filled record (`orch/size_predict/`). A check fork (agent `adaeaee81d70294fe`,
    13:26:31Z to 13:39:56Z; `orch/fork_check/`, its eleven probes `fc_*.py` and its inline commands
    `fc_inline_cmds.md`) checked the session's additions after the drafting fork returned, the values, the tools, the
    sweep on the applied tree and the banners as inserted, and found no MAJOR, one MINOR and five NITs. The pre-commit
    run over the PR's range ended with exit 0 (`orch/r35_precommit{,_status}.txt`), and the freeze followed. Round
    35's record lists what each substitution answers: among them h1025's landing resume (Lane 16P-R35B's MAJOR 1), its
    REST budget and `update-branch`, the G-TMP step's `_BASELINE_` and step 2's failure route; the recipe's launch and
    pre-launch rules in the owner's words; the trio's restart gate and O13's commands; the G5 account at 143; the
    records of round 34's pre-launch pass, round 34 and round 35's pre-launch pass; the probe-archive record; one
    banner corrected and two new; its "Recorded, not changed" and "Not taken" (none) close it. The freeze message
    lists the gates (`git log -1 --format=%B f89a60a2`, redirected to a scratch file and printed without the lines
    that hold `@`: it ends in attribution trailers; its source is `orch/r35_freeze_msg.txt`).
  - **Outside the pass:** round 35's 100 archived lane probes (`util/ad-hoc/2026-11-15_phase16_r35_{a,b}_*.py`, 70 of
    lane `a`'s and 30 of lane `b`'s: 49 predicted CodeQL alerts in 41 of them, fixed by the fixer; six G5 lines in
    six, four rewritten by the G5 tool and two of lane `a`'s, `a_forkF1_ctl_refusals` and `a_forkF1_t6_mutation`,
    edited by hand); the orchestrator's 116 Python scripts of round 35
    (`util/ad-hoc/2026-11-15_phase16_r35_o_r35_*.py`, the forks' `r35_fb_*`, `r35_fp_*`, `r35_ft_*` and `r35_rd_*`
    among them: seven CodeQL fixes in seven, no G5 or G-TMP line); its two gate scripts, archived by hand as
    `…_r35_o_r35_rebuild_and_gate.bash` and `…_r35_o_r35_pre_rebuild_and_gate.bash`; the check fork's eleven probes,
    archived by hand as `…_r35_o_r35_fc_*.py`, one of them fixed for CodeQL (the paragraph round 36's pre-launch pass
    added); round 35's report archive and its three briefs; and two handoffs new to the tree, h1115f and h1115r
    (below), each with a SUPERSEDED banner that `tmp/phase16-round35/o/r35_banners.py` inserted from
    `orch/banner_h1115{f,r}_src.txt`. The G5 account becomes 143, 130 by the tool and thirteen by hand (the
    probe-archive record's Round 35 section, `:1906-2074` at `b35c3e5e`, `:1906-2067` at `f89a60a2`).
  - Round 35's sources are in this worktree's gitignored `tmp/phase16-round35/`, kept under the owner's retention
    ruling: the lanes' directories `lane16PR35{A,B}/`; the blob listings (`blobs/`, 48); the lane archive's outputs
    (`r35_archive_{dryrun,run}.txt`, the dry run's kept copy `r35_archive_dryrun_kept.txt`,
    `r35_excluded_by_content.txt`, `r35_unrecognised_by_blob{,_a,_b}.txt`, `r35_unrecognised_cmp_{a,b}.txt`,
    `r35_unrecognised_none_diffs.txt`, `r35_archive_report_check.txt`); the CodeQL fixer's runs
    (`r35_codeql_fix{,_check}.txt`, `codeql_stage/`, the pre-fix copies in `orch/pre_codeql{,_o,_fc}/`); the G5 and
    G-TMP runs (`r35_g5_*.txt`, `g5_before/`, `g5_before_hand/`, `g5_reverse/`, `r35_gtmp_lanes_after.txt`,
    `orch/r35_o_g5_check.txt`, `orch/r35_o_gtmp.txt`, `orch/r35_fc_*.txt`); the archive step's scans
    (`r35_new_files.txt`, `r35_email_secret_scan_archive.txt`, `r35_detect_private_key{,_run}.txt`,
    `r35_marker_{scan,paths}_reports.txt`), prescreens and compile checks (`r35_prescreen_probes*.txt`,
    `r35_compile_probes*.txt`, `orch/r35_o_*`); the compiled probes (`pyc/`); and `replay/`, the pass replayed on
    `9645cbbc`'s six files (`r35_replay_run.txt`, `r35_replay_second.txt`), beside the pre-launch pass's
    `replay_pre/`. In `o/` are the round's tools as run. In `orch/` are the pass's sources and outputs: the spec's
    templates, filled sources, joined source and spec; the record's parts, its template and the archive section's, and
    their filled and wrapped texts; the docstring's texts; the template's parts and the assembled template; the values
    files; the builder test's output and specs; the move's pre-move copies, first run and output; the hand edits'
    copied forms (`pre_hand/`); the three forks' files (`fork_tools/`, `fork_rd/`, `fork_drafts/`, `fork_check/`,
    `r35_findings_rederived.md`); the banners' sources, filled and wrapped texts, first run and pre-banner copies; the
    build's, the apply's and the gate runs' outputs, with the gates' own, which each run overwrote, so that they are
    the last run's; the trees and commits the figures were measured on; the size prediction (`size_predict/`); the
    pre-commit run's output and status; the staging list (`r35_untracked_before_add.txt`); the freeze message
    (`r35_freeze_msg.txt`); lane `o`'s label and archive outputs; the tools-run count (`r35_r35_tools_run.txt`); the
    sweeps (`r35_sweep_classes_*`, `r35_para_sweep_*`, `r35_living_docs.txt`, `r35_round_handoffs.txt`); the inline
    commands of the pre-launch pass, briefs and launch (`r35_inline_cmds_71f4.md`) and of the archive and pass
    (`r35_inline_cmds_74ae.md`); the launch record (`r35_launch_record.md`); the reports as read (`reports_read/`);
    the pre-launch pass's files (`r35_pre_*`, `fork_pre/`, `fork_briefs/`, `brief_build1/`, `tree_1e5a/`); and
    `pass_facts/`, the facts by read, the pre-launch pass's with the suffixes `pre1`, `launch` and `prefinal`, the
    launch's `launch2`, and the pass's `pass1` and `final`. Rounds 14 to 34's sources remain in `tmp/phase16-round14/`
    to `tmp/phase16-round34/`. Read all of it read-only.
- **What round 36's pre-launch pass changed** (`git diff f89a60a2 b35c3e5e`, 5 paths):
  - **Why there is one.** By the owner's standing instruction of 2026-11-15 (00:11:51Z, "Every round", in h1025's
    round recipe), the orchestrator folds into the frozen text, before each launch, what is already known to make it
    false, and freezes that first. The round-36 handoff recorded one slip in `f89a60a2`: the probe-archive record's
    Round 35 section names the check fork's eleven probes only in its tools-run sentence and lacks the by-hand archive
    paragraph its Round 34 section has. This round's session read what was known since `f89a60a2` and found nothing
    else that makes it false, but one clause of round 35's gates paragraph, which names one move of the ledger's sizes
    where there were two (`tmp/phase16-round36/orch/r36_prelaunch_findings.md`). Its fork (agent `a87a01113712dc2a7`),
    launched at 22:07:58Z, drafted, built and gated a pass for both, and the session froze that pass as `b35c3e5e`.
    These briefs were built on that freeze. No lane's report is behind the pass, no lane has read its text, and no
    other fork checked it: you are the first to review it. Its record, the last entry of Phase 16's Consensus record
    (`:18651-18777`), gives its sources, its changes and what it left.
  - **The pass.** `util/ad-hoc/2026-11-15_phase16_ledger_round36_prelaunch_corrections.py` makes 8 exact substitutions
    in 4 files: h1025 (3: the landing's figures, `:409-432`, its Git state's list of the local freeze commits,
    `:880-897`, and its Changed list, `:1053-1056`), the ledger (3: round 35's change list, `:18570-18576`, its gates
    clause, `:18595-18612`, and the new record, appended after round 35's), Phase 16's PR body draft (1: its Files
    entry, `:72`) and the probe-archive record (1: the new paragraph, `:2065-2074`). Round 15's archived generator
    wrote it from a spec (`tmp/phase16-round36/orch/r36_pre_spec.txt`) and a template
    (`orch/pass_r36_pre_template.py.txt`, from `orch/r36_pre_template_{head,mid_consts,tail}.txt` and the wrapped
    docstring, `orch/r36_pre_doc_wrapped.txt`). Every block of that spec is an `EXACT` block that
    `tmp/phase16-round36/o/r36_spec_build.py` built from `orch/r36_pre_spec_src.txt`, the three filled sources
    `orch/r36_pre_src_{h1025,ledger,rest}_filled.txt` joined. That builder is round 35's, unmoved: the copy tool's
    copy of `tmp/phase16-round35/o/r35_spec_build.py`. `tmp/phase16-round36/o/r36_pre_test_builder.py`, rewritten
    whole, checked it before the first build (`orch/r36_pre_test_builder_stdout.txt`, 2026-11-15 22:12:55Z): P1, its
    code equal to round 35's builder's; P2, it rebuilt round 35's spec byte for byte (`orch/r36_pre_test_p2_spec.txt`)
    from round 35's sources on `9645cbbc`'s six files (`orch/tree_9645/`), with the 40 window stops round 35's last
    build printed. `tmp/phase16-round36/o/r36_pre_build_pass.py`, run by the gate script
    `o/r36_pre_rebuild_and_gate.bash`, filled the three sources, the record's template
    (`orch/r36_pre_record_src_tmpl.txt`, from `orch/r36_pre_record_part{1,2}.txt`) and the docstring's source
    (`orch/r36_pre_doc_src.txt`) from a values file, wrapped the record with round 19's
    `tmp/phase16-round19/o/r19_wrap_items.py` and the docstring with `o/r36_wrap_q.py --paras`, ran the builder and
    the generator, and checked the pass (`orch/r36_pre_build_stdout.txt`, the last build's). The build tool and the
    gate script are round 35's pre-launch pass's, moved one round on by hand; their copied forms, and the builder
    test's, are in `orch/pre_hand/`. The gate script ran four times, each restoring the four files from `f89a60a2` and
    rebuilding: on `orch/r36_pre_values_trial.json` at 22:20:19Z (`orch/r36_pre_gate_trial1.txt`), with a window in
    h1025's G-TMP step that the pass then dropped; on `r36_pre_values_trial2.json` at 22:27:16Z
    (`r36_pre_gate_trial2.txt`); on `r36_pre_values_trial3.json` at 22:29:34Z (`r36_pre_gate_trial3.txt`), after the
    record's and the new paragraph's account of when G5 and G-TMP ran was corrected; and on
    `r36_pre_values_final.json` at 22:30:50Z (`r36_pre_gate_final.txt`). The landing's figures were measured by
    `util/ad-hoc/2026-11-09_phase16_r33_o_r33_rd_pack_sim.py` on commits of the index's tree that no ref holds
    (`orch/r36_pre_trial{1,2,3}_commit.txt` and, for the final tree, `orch/r36_pre_toref.txt`, `573a6166`; outputs
    `orch/pass_facts/r36_pre_pack_sim_{trial1,trial2,trial3,final}.txt`). The pre-commit run over the PR's range on
    `573a6166` ended with exit 0 at 22:31:12Z (`orch/r36_pre_precommit{,_status}.txt`), and the session froze the
    index the fork had staged, its tree `a7c644e3`, the measured one. The freeze message lists the gates
    (`git log -1 --format=%B b35c3e5e`, read as round 35's is above; its source is `orch/r36_pre_freeze_msg.txt`).
  - **Outside the pass:** nothing tracked. No script was archived: the pass's tools stay in `tmp/phase16-round36/o/`
    and the fork's reads and inline commands in `orch/fork_pre/` (`fp_inline_cmds.md`) for round 36's archive. These
    briefs' sha256 are in `orch/r36_briefs_sha256_b35c.txt`.
- **The handoffs and sessions this round runs from.** Round 35's pre-launch pass, its briefs and its launch ran from
  `HANDOFF_2026-11-15_canopy-phase16-round34-frozen-round35-next.md` (h1115f), in session
  `71f42d9f-c16d-4c8e-8c80-1901fa220826`, and its archive and pass from
  `HANDOFF_2026-11-15_canopy-phase16-round35-prelaunch-frozen-reports-in-archive-next.md` (h1115r), in session
  `74ae8526-3506-4ead-9389-6e34103dc790`; h1115f and h1115r are in the freeze, each with its SUPERSEDED banner. After
  the freeze that session wrote `HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md` (the round-36
  handoff; its file time 2026-11-15 13:53:55Z), which is untracked in the worktree and is to take its SUPERSEDED
  banner at round 36's freeze. This round runs from that handoff's goal statement, in session
  `6d72d0f4-739d-4198-b0d7-772e1688305f`, whose fork (agent `a87a01113712dc2a7`) drafted, built and gated the
  pre-launch pass, which the session froze, and built these briefs ("Since the freeze"). You may read the round-36
  handoff from the working tree, read-only: with this brief and your lane brief it is the only working-tree file you
  may read, apart from the scratch files they name.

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
  no working-tree file. Other sessions' fetches move `origin/main`, this round's none: it held `edea2eb1`, `main`'s
  head, at 22:35Z, at this brief's build, so read any newer commit of `main` by `gh api` GETs. Fetch nothing.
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
    `528efa3c` (canopy `main` from 01:40:29Z, canopy#819, the primary's `origin/main` from 01:40:40Z to 04:34:07Z, and
    its head since 02:05:18Z), and the three later heads of canopy `main` that the primary's `origin/main` was fetched
    to, `bab3ec8d` (at 04:34:07Z), `d4e79e06` (at 05:51:02Z) and `4f59aeb0` (at 11:56:57Z; canopy `main` since
    06:02:24Z), all held locally;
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
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and round 35's first session's,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/71f42d9f-c16d-4c8e-8c80-1901fa220826.jsonl`
  (moved there, with its subagents, at that session's exit), with its fork's,
  `…/71f42d9f-c16d-4c8e-8c80-1901fa220826/subagents/agent-a1febea441f2da3c8.jsonl`, read only their names, sizes and
  times (`stat`); of each its records' `type` and `timestamp` keys; and, by a script of your own, for each `user`
  record whose message content is a plain string, its line, its `timestamp`, its length, whether its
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
  fork's return, by `tmp/phase16-round34/o/r34_last_report_text.py` into your scratch. Of round 35's first session's
  transcript (`71f42d9f`), of each of its plain-string `user` records, its `origin` kind, its opening marker and where
  the session stood, by `rl_record_kind.py`; by a script of your own, the line, the `timestamp` and the `command`
  input of each `tool_use` part that runs a Bash command, up to the record of the pre-launch pass's freeze's commit
  (2026-11-15 04:49:44Z); and of its Agent call at its line 890, which launched its fork, the `timestamp`, the
  `subagent_type`, the `description` and the prompt's length, never its text. Of its fork's transcript, by a script of
  your own, the line, the `timestamp` and the `command` input of each `tool_use` part that runs a Bash command and the
  `file_path` input of each Edit or Write call, up to that commit, and of each of its plain-string `user` records, its
  line, its `timestamp`, its length and whether its `isCompactSummary` key is true (one is: a compaction summary,
  which quotes earlier prompts; print none of it). Of either, nothing else: no prompt text and no assistant text.
- **Round 35's second session, its forks and lanes, and this round's transcripts.** Of round 35's second session's
  transcript,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/74ae8526-3506-4ead-9389-6e34103dc790.jsonl`
  (moved there at its exit), and its three forks',
  `…/74ae8526-3506-4ead-9389-6e34103dc790/subagents/agent-a50ee73708067a265.jsonl` (the tools fork),
  `agent-a35118e5975f10f96.jsonl` (the drafting fork) and `agent-adaeaee81d70294fe.jsonl` (the check fork), by a
  script of your own: the line, the `timestamp` and the `command` input of each `tool_use` part that runs a Bash
  command and the `file_path` input of each Edit or Write call, up to the record of round 35's freeze's commit
  (2026-11-15 13:51:56Z); of the session's Agent and SendMessage calls, the `timestamp`, the `subagent_type`, the
  `description` and the prompt's or message's length, never its text; of each plain-string `user` record, its line,
  its `timestamp`, its `origin` kind and whether its `isCompactSummary` key is true; and of each fork's transcript,
  its last assistant text, the fork's return, by `tmp/phase16-round35/o/r35_last_report_text.py` into your scratch,
  and of the drafting fork's, its last assistant text before its resumption too. Of round 35's two lanes' transcripts,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/71f42d9f-c16d-4c8e-8c80-1901fa220826/subagents/agent-a2c862c09f4c78b06.jsonl`
  (Lane 16P-R35A) and `…/agent-a0d3d3b782316f964.jsonl` (Lane 16P-R35B), only each one's last assistant text, its
  report as the report archive holds it, by the same tool. Of this round's session's transcript,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/6d72d0f4-739d-4198-b0d7-772e1688305f.jsonl`,
  and its fork's, `…/6d72d0f4-739d-4198-b0d7-772e1688305f/subagents/agent-a87a01113712dc2a7.jsonl` (the fork that
  drafted, built and gated the pre-launch pass and built these briefs), the same reads up to the record of the
  pre-launch pass's freeze's commit (2026-11-15 22:33:40Z), the session's task record at its line 58 and its Agent
  call at its line 714 among them. Of any of them, nothing else: no prompt text, and no assistant text but the returns
  and reports named.
- **The primaries' reflogs**, for O13's pulls and the records' fetches: `.git/logs/HEAD` and
  `.git/logs/refs/remotes/origin/main` of each repository directly under `/home/pcalnon/Development/python/Juniper/`,
  twelve since juniper-harcot was cloned there on 2026-11-10 (`tmp/phase16-round34/o/r34_head_reflogs.py` names them),
  read as files by a script that prints only each entry's old and new sha, its time and its message's first words; for
  this, run no git in them. juniper-harcot is a private repository: print nothing of it but those.
- **GitHub, read-only:** `gh pr view`, `gh pr list` and `gh api` GETs, among them of juniper-ml#2360, #2543, #2546,
  #2547, #2549 to #2551, #2553 to #2557, #2559, #2566 to #2580, #2582 to #2592, #2404 and #2406, and of the siblings'
  PRs and commits the artifact and this brief name; give `gh pr list` a `--limit` above the count it prints, its
  default being 30. Create, comment on and edit nothing, and run no GraphQL mutation. Read a PR's auto-merge request,
  a commit's author, committer or message, a PR's body and a timeline's actors only through a `--jq` that prints no
  email address: a squash commit's message and many PR bodies end in attribution trailers. The account has 5,000 REST
  calls an hour, shared by every session on it: page no more than you need.
- **The /tmp directive's records**, read-only: the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.
- **Round 35's sources and this round's tools**, read-only: everything under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round35/`
  that the artifact section above names, and, in this worktree's `tmp/phase16-round36/`, the round's tools in `o/`
  (round 35's, copied by `o/r36_copy_tools.py` with their paths and names moved and nothing else but the facts tool's
  dates; the copy's check, `orch/r36_copy_tools_check.txt`, lists every path it moved; the pre-launch pass's three,
  moved by hand, `r36_pre_build_pass.py`, `r36_pre_test_builder.py`, rewritten whole, and
  `r36_pre_rebuild_and_gate.bash`; and the briefs' builders, `r36_build_common_brief.py`, `r36_rewrap_common.py`,
  `r36_fb_rebuild_lane_srcs.py`, `r36_build_lanes.py` and `r36_rewrap_briefs.py`) and `orch/` (the orchestrator's
  pre-launch findings, `r36_prelaunch_findings.md`, and inline commands, `r36_inline_cmds_6d72.md`; the facts reads,
  `r36_facts_{pre1,prefinal,launch}_stdout.txt`, and `pass_facts/`, by suffix; the pre-launch pass's sources, values
  files, gate outputs, trees, commits, pre-commit run and freeze message, `r36_pre_*` and
  `pass_r36_pre_template.py.txt`, with `pre_hand/`, `tree_9645/` and `pass_facts/gtmp_main/`; its fork's reads and
  inline commands in `fork_pre/`, `fp_inline_cmds.md` among them; and this brief's sources,
  `r36_common_{head,since,tail_src}.md`, with its fork's files and inline commands in `fork_briefs/`,
  `fb_inline_cmds.md` among them), with the pre-launch pass's replay copy, `tmp/phase16-round36/replay_pre/`. Many of
  these files hold an email-shaped string: commit messages and bodies that end in attribution trailers (among them
  `tmp/phase16-round36/orch/r36_pre_freeze_msg.txt`, `tmp/phase16-round35/orch/r35_freeze_msg.txt` and
  `orch/r35_pre_freeze_msg.txt`), and copies of repository files that hold one (`ci.yml`, `CHANGELOG.md`,
  `docs/REFERENCE.md` and tests, many of them in the round-35 lanes' directories). Print any such file only through a
  filter that drops every line holding `@`. Run no tool of either round's `o/` in the worktree: the build tools write
  their pass and its kept texts, the fill tools the record's, the archive section's and the spec's sources, the banner
  tool the handoffs, the move tool the copied tools, the builder tests their kept specs, the brief tools the briefs,
  and the gate scripts restore their pass's tracked files, round 35's its six from `9645cbbc` and the pre-launch
  pass's its four from `f89a60a2`, rewrite them and stage them. Copy what you run, with its inputs at the same
  relative paths, into a scratch root, and run it there.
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
  and `eeb5c694` to `edea2eb1`) the same way, and a commit `origin/main` does not hold by `gh api` GETs; print a
  commit's message only without its lines that hold `@`. To run `main`'s checker, copy it and its baseline into your
  scratch and give it a scratch tree: never run it, or its `--update-baseline`, in the worktree.

## Since the freeze (after `b35c3e5e`, committed 2026-11-15 22:33:40Z; observed at 22:35:23Z on 2026-11-15, at this brief's build)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs, read-only git or the files named before you rely on it, and
cite a PR as merged only where GitHub says it is. Compare each event's time with the freeze's commit time
(`git log -1 --format=%cI b35c3e5e`) before you call it "since the freeze". A fact that predates the freeze but is not
in the artifact counts too: say so. The artifact's newest record, round 36's pre-launch pass's, bounds its own account
of what was known by that pass's final read, 2026-11-15 22:22:03Z (its ask sweeps written at 22:23:31Z and
22:24:55Z), eleven minutes before the freeze's commit. The facts below are this brief's read, made with the new suffix
`launch` (`tmp/phase16-round36/orch/r36_facts_launch_stdout.txt`, 22:35:23Z, and `pass_facts/*_launch.txt`), and what
moved between the two reads; the pass's record is the account of what was known before. Other sessions may merge
while you work, so more may have moved by the time you read this: read `main`, the reflogs and the open PRs again
yourself.

- **juniper-ml `main`** stood at `edea2eb1` (juniper-ml#2591, merged 13:33:43Z; its squash commit's own time a second
  earlier) at round 35's pass's final read (13:41:18Z), at both reads of round 36's pre-launch pass (22:03:51Z and
  22:22:03Z) and at this brief's (`tmp/phase16-round36/orch/r36_facts_launch_stdout.txt`;
  `fork_briefs/fb_main_edea2eb1_pr.txt`): it has not moved since round 35's freeze. None of its paths is the branch's
  (`main`'s paths since `f694a450`: 1,040 in 173 commits, shared 0,
  `tmp/phase16-round36/orch/pass_facts/r36_main_overlap_launch.txt`).
  `git merge-tree --write-tree --name-only b35c3e5e origin/main` exits 0: the branch merges with `main` cleanly
  (`fork_briefs/fb_merge_tree_b35c_main.txt`). The facts tool's line that names six conflicted files is
  `r36_count_2360_vs_main.py` run on #2360's old head, `0b256139`, not the branch: round 35's lanes found the round-35
  brief calling it the branch's, and round 35's record recorded that error; do not repeat it.
- **The primaries.** No primary's HEAD moved after 2026-11-15 11:54:34Z (juniper-harcot's fast-forward;
  `pass_facts/reflogs_head_launch.txt`), so each stands where round 35's record leaves it, the juniper-ml primary on
  `main` at `eeb5c694`. Three `origin/main` refs were fetched after round 35's final read, none at or after the
  pre-launch pass's freeze: juniper-ml's to `edea2eb1` at 13:41:42Z (round 35's pass session's own fetch, in its final
  read), cascor's to `67588488` at 21:31:32Z and juniper-deploy's to `413dfd12` at 21:56:41Z
  (`pass_facts/reflogs_origin_launch.txt`). Of the siblings' `main`s, canopy's (`4f59aeb0`), cascor's (`67588488`),
  data's (`fefd1895`) and cascor-client's (`e8aa7361`) are where round 35's final read found them, none of them
  pulled.
- **Open PRs:** 3 at 22:35:23Z, juniper-ml#2404 and #2406 (drafts by the Cursor fleet, 2026-11-04) and #2592 (opened
  at 22:14:39Z, on the release train), 18 paths counted by PR and 12 distinct, none sharing a path with the branch
  (`pass_facts/r36_open_pr_paths_bypr_launch.txt`): the pre-launch record gives the same three at its final read. No
  PR has been opened from `docs/canopy-e2e-phase16`, which has no remote branch (`gh api` and `git ls-remote` at the
  pre-launch pass's final read, `orch/fork_pre/fp_phase16_{pr,remote}_prefinal.txt`, and again at this build,
  `fork_briefs/fb_phase16_{pr,remote}_launch.txt`).
- **The owner's questions.** You may not read other sessions' transcripts beyond what Sources allows; the
  orchestrator's side did. The sweep of every session's AskUserQuestion calls since 2026-10-25 by its ten default
  keywords (`tmp/phase16-round36/o/r36_ask_sweep.py`; `pass_facts/r36_ask_sweep_launch.txt`, written at 22:36:56Z) and
  the unfiltered one since 2026-11-07 (`pass_facts/r36_ask_sweep_all_1107_launch.txt`, 22:38:12Z) print what the
  pre-launch pass's final runs printed, byte for byte, 27 and 50 calls: the newest answer is to session `9a23c563`'s
  call of 12:10:13Z (answered at 21:28:25Z, the cascor-worker lockfile workflow, another arc's), and that session's
  call of 22:06:15Z (a juniper-cascor pause fix, and the Cursor drafts #2404 and #2406) is not answered. No ruling
  since round 35's record touches Phase 16.
- **The transcripts' places.** Round 35's sessions, `71f42d9f-c16d-4c8e-8c80-1901fa220826` (its pre-launch pass,
  briefs and launch) and `74ae8526-3506-4ead-9389-6e34103dc790` (its archive and pass), with their subagents
  (`71f42d9f`'s brief-building fork `agent-a1febea441f2da3c8`, its two lanes `agent-a2c862c09f4c78b06` and
  `agent-a0d3d3b782316f964` and their five forks; `74ae8526`'s tools, drafting and check forks), are in the primary's
  project directory, `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`, each moved there at
  its session's exit (their files last written at 2026-11-15 11:49:09Z and 21:58:08Z). This round's session's
  transcript, `6d72d0f4-739d-4198-b0d7-772e1688305f`, and its fork's are under this worktree's project directory until
  the session's exit.
- **This round's session.** It took its task on 2026-11-15 at 21:57:47Z (its transcript's line 58, holding "merge
  approval granted"; its line 8, at 21:57:05Z, is a greeting), both made in worktree `tidy-hugging-wozniak` before it
  entered this one by `EnterWorktree` at 22:00:39Z (its line 235). It read the facts
  (`orch/r36_facts_pre1_stdout.txt`, 22:03:51Z), wrote its findings (`orch/r36_prelaunch_findings.md`) and launched
  its fork at 22:07:58Z (its line 714). The fork drafted, built and gated round 36's pre-launch pass; the session
  reviewed the staged index and froze it as `b35c3e5e` (22:33:40Z), and then had the same fork build these briefs on
  that freeze. No other agent of the session ran while the fork worked.
- **Slips the orchestrator and its fork know of**; confirm each, look for its like, and give replacement text (for the
  round-36 handoff, its banner's; for the artifact, a pass's). Two are in the round-36 handoff,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-15_canopy-phase16-round35-frozen-round36-next.md`,
  untracked, neither of them in the freeze, each recorded, not changed, by the pre-launch record and left for the
  handoff's banner at round 36's freeze: (a) it gives its writing time as "about 13:56Z", and it was last written at
  13:53:55Z; (b) it says round 35's pass's docstring points to the probe-archive record's Round 35 section for the
  check fork's eleven probes, where the docstring only names them archived by hand. The fork knows of no false
  statement in the freeze; it found two of its own in the pass's drafts before the freeze, each corrected before the
  last build (the pre-launch record's gates bullet gives the first; the fork's inline commands,
  `orch/fork_pre/fp_inline_cmds.md`, both): a window in h1025's G-TMP step that would have frozen the drivers' default
  run directory's literal twice, dropped, and a first wording of the new archive paragraph that put G5 and G-TMP after
  the CodeQL fix.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round36/<your lane>/`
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
