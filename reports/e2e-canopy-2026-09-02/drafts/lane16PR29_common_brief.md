# Phase 16 (the port) — common brief for every validator lane, round 29

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`2c433c1b`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 28's input **`c5e1a1bb`**, then `bec1f529`, `1956d8d9`, `c356c26c`,
  `da8a682d`, `7be65215`, `1b79662c`, `5c27a3a6`, `bc31fc3c`, `7b300397`, `8471c092`, `a2c5572e`, `cb1186d2`,
  `216b4985`, `c5bb0300`, `cc2bd0ba`, `4dcd0cd7`, `6a098df8`, `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`,
  `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was
  `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 2c433c1b:<path>`, and `git diff c5e1a1bb 2c433c1b -- <path>` for round 28's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; round 28's record is its last entry.
- **What rounds 1 to 28 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md`,
  `…/2026-10-27_validator_reports_phase16_port_round12.md`,
  `…/2026-10-28_validator_reports_phase16_port_round{13,14,15}.md`,
  `…/2026-10-29_validator_reports_phase16_port_round{16,17,18,19}.md`,
  `…/2026-10-30_validator_reports_phase16_port_round{20,21}.md`,
  `…/2026-11-01_validator_reports_phase16_port_round{22,23}.md`,
  `…/2026-11-03_validator_reports_phase16_port_round24.md`,
  `…/2026-11-04_validator_reports_phase16_port_round{25,26,27}.md` and
  `…/2026-11-06_validator_reports_phase16_port_round28.md` (all in the freeze).
- **What round 28 changed** (`git diff c5e1a1bb 2c433c1b`, 77 paths):
  - **The pass.** `util/ad-hoc/2026-11-06_phase16_ledger_round28_corrections.py` makes 27 exact substitutions in 9
    files: h1025 (7), the ledger (10), the parent `HANDOFF_2026-10-03_canopy-consolidated.md` (2), Phase 16's PR body
    draft (1), `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (3), and one each in the banners of
    the round-25 reports-in handoff (`HANDOFF_2026-11-04_canopy-phase16-round25-reports-in-pass-next.md`, r25rp), the
    round-25 frozen handoff (`HANDOFF_2026-11-04_canopy-phase16-round25-frozen-round26-next.md`, r25f), the round-26
    reports-in handoff (`HANDOFF_2026-11-04_canopy-phase16-round26-reports-in-pass-next.md`, r26rp) and the round-27
    reports-in handoff (`HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`, r27rp). It was generated
    by round 15's archived generator (`util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py`) from a spec
    (`tmp/phase16-round28/orch/r28_spec.txt`) and a template (`tmp/phase16-round28/orch/pass_r28_template.py.txt`).
    Every block of that spec is an `EXACT` block that the archived
    `util/ad-hoc/2026-11-06_phase16_r28_o_r28_spec_build.py` built from `tmp/phase16-round28/orch/r28_spec_src.txt`
    (assembled from `r28_src_{h1025,ledger,parent,rest}.txt`; `r28_src_h1025.txt` is `r28_src_h1025_pre.txt` with
    h1025's new Remaining step 7 filled in from `r28_step7_joined.txt`, which `r28_step7_wrapped.txt`, the archived
    `…_r28_o_r28_wrap_q.py`'s wrap of `r28_step7_src.txt`, gives with its line breaks written `\n`). That builder is
    round 27's with its docstring's round words moved and its paragraph on that move rewritten. The archived
    `…_r28_o_r28_test_builder.py` tested it first, its output kept before the first build
    (`tmp/phase16-round28/orch/r28_test_builder_stdout.txt`): T1 rebuilding round 27's spec from round 27's sources
    and `bec1f529`'s files (`tmp/phase16-round28/orch/tree_bec1/`), every window's stop the one round 27's build
    printed; T2 round 26's from `1956d8d9`'s (`tmp/phase16-round27/orch/tree_1956/`), likewise; T2b round 25's from
    `c356c26c`'s (`tmp/phase16-round26/orch/tree_c356/`), its `max end` stop asserted in the builder's own stdout,
    kept because neither round 26's nor round 27's spec has such a window; T3 and T4 the `>=0.6.0` cases, round 22's
    builder failing both, each for its own reason; and T5 the builder's code, its module docstring dropped, parsing to
    the same tree as round 27's. The record's and the archive section's sources are now templates
    (`r28_{record,archive}_src_tmpl.txt`) whose round-28 figures (the final facts, lane `o`'s label and fixes) the
    archived `…_r28_o_r28_fill_facts.py` filled into `r28_{record,archive}_src.txt`; the archived
    `…_r28_o_r28_build_pass.py`, run with `1,534 1,753 35 0` by the archived gate script
    `util/ad-hoc/2026-11-06_phase16_r28_o_r28_rebuild_and_gate.bash`, filled the builder's four figures, wrapped the
    record and the archive section with round 19's `tmp/phase16-round19/o/r19_wrap_items.py` and the docstring with
    `…_r28_o_r28_wrap_q.py`, assembled the template from `template_{head,tail}.txt`, `template_doc_src.txt` and
    `template_mid_consts.txt` (nine file constants), ran the spec builder and the generator, and checked the pass.
    Round 28's record (the last entry of the Consensus record) lists what each substitution answers: among them the
    parent's O13, juniper-ml#2467 (the consolidated plan's v1.15.12) merged on 2026-11-06 without the narrowing that
    the owner's answer of that morning asks for, the owner's ruling of 13:17:53Z that this session tell the plan's
    arc, the send and the arc's acknowledgement that v1.15.13 narrows it, "other words" for "wider words", and nine
    primary pulls of 2026-11-06 13:20:47Z to 13:21:41Z with no actor recorded; C6, its two cites placed and the trio's
    primaries pulled again; h1025's Remaining step 7 (the old step 7 now 8), its Git state, item 29's `:109` wording
    and its other `(:647)`; round 27's record: the reflogs read at 09:52Z only, the juniper-ml primary's three HEAD
    moves before its freeze, #2467 among the open PRs, #2454's merge dated, the 09:48Z ask sweep a console run, the
    builder's corrected account, and two findings in text that round 25 wrote; round 26's record's three "its" named
    Lane 16P-R26A; the archive record's first lane-`o` archives' hand copies of the gate scripts; and five banners.
    Its "Recorded, not changed" lists five items.
  - **Outside the pass:** round 28's 26 archived lane probes (`util/ad-hoc/2026-11-06_phase16_r28_{a,b}_*.py`, 16 and
    10: seven CodeQL fixes, 15 alerts; no G5 or G-TMP line); the orchestrator's 35 Python scripts of round 28
    (`util/ad-hoc/2026-11-06_phase16_r28_o_*.py`, five CodeQL fixes), archived once, after a first dry run with a
    459-character label was redone; its gate script, archived by hand by `…_r28_o_r28_archive_bash.py` as
    `…_r28_o_r28_rebuild_and_gate.bash`; round 28's report archive and its three briefs; and one handoff new to the
    tree, with a SUPERSEDED banner placed twice: the round-28 reports-in handoff,
    `HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md` (r28rp). The freeze message
    (`git log -1 2c433c1b`) lists the gates.
  - Round 28's sources are in this worktree's gitignored `tmp/phase16-round28/`: the lanes' directories
    `lane16PR28{A,B}/`; the blob listings (`blobs/`, 39); the lane archive's outputs (`r28_archive_{dryrun,run}.txt`,
    `r28_excluded_by_content.txt`, `r28_unrecognised_by_blob.txt`, `r28_unrecognised_cmp.txt`); the CodeQL fixer's
    runs on the lane probes (`r28_codeql_{check,fix}.txt`) and on lane `o` (`r28_o_codeql_fix.txt`); the G5 and G-TMP
    runs on the lane probes (`r28_g5_gtmp_lanes.txt`) and on lane `o` (`r28_o_g5_gtmp.txt`); the archive step's scans
    (`r28_new_files.txt`, `r28_new_probes.txt`, `r28_reports_new.txt`, `r28_email_secret_scan_archive.txt`,
    `r28_detect_private_key.txt`, `r28_marker_scan_reports.txt`), prescreens (`r28_prescreen_probes{,_after}.txt`,
    `r28_o_prescreen{,_before}.txt`), lane `o`'s file list and compile check (`r28_o_files.txt`, `r28_o_compile.txt`);
    the compiled probes (`pyc/`); and `replay/`, the pass replayed on `c5e1a1bb`'s nine files. In `o/` are the
    orchestrator's scripts as run, with the gate script's source, the report archive's output, the lane archive's
    printed summaries (`r28_archive_{dryrun,run}_stdout.txt`) and lane `o`'s archive's outputs
    (`r28_archive_{dryrun,run}.txt` there and `r28_o_archive_{dryrun,run}_stdout.txt`). In `orch/` are the brief's
    sources (`r28_common_{head,since}.md`, `r28_open_prs.txt`); the spec's sources and the spec; the trial builds'
    outputs (`r28_build_trial{1,2}.txt`, `r28_gate_trial3.txt`); the builder test's specs
    (`r28_test_t{1,2,2b}_spec.txt`) and its tree (`tree_bec1/`, with `tree_bec1.tar`); the record's and the archive
    section's texts (`r28_{record,archive}_src{_tmpl,,_filled}.txt`, `…_wrapped.txt`); the template's parts, the
    docstring's texts (`template_doc_{src,filled,wrapped}.txt`) and the assembled template; the final build's output
    (`r28_build_stdout.txt`), the apply's (`r28_apply.txt`) and the gate script's (`r28_gate_stdout.txt`); the built
    blocks' changed words (`r28_block_words.txt`); the new banner's texts (`banner_r28rp{,_q}.txt`, the `_q` being the
    second placement's; the first placement's `_q` and `_repl`, the latter with a leading blank line, in
    `banner_first/`, that `_repl` also left in `orch/`) and the handoff as its writer left it
    (`r28rp_before_banner.md`, copied with its file time kept); the consolidated plan at `8d553b41` and `87181fed`
    (`r28_plan_8d55.md`, `r28_plan_8718.md`); the gates' outputs (`r28_precommit{,_status}.txt`, `r28_linkcheck.txt`,
    `r28_g5_scope_full.txt`, `r28_prescreen_pr.txt`, `r28_email_secret_scan.txt`, `r28_table_cells.txt`,
    `r28_width_round.txt` and its added lines `r28_width_added.txt`, `r28_triage.txt`, `r28_marker_scan.txt` and
    `r28_marker_paths.txt`); the PR's path lists (`r28_pr_paths.txt`, `r28_pr_py.txt`, `r28_md_changed.txt`); the
    citation sweep's input and output (`r28_living4.txt`, `r28_para_sweep.txt`); the freeze message
    (`r28_freeze_msg.txt`); the one-off edit of the final re-read (`r28_main_3_edits.py`) and lane `o`'s label
    (`r28_o_label.txt`); the re-probed facts of the pass (`pass_facts/`, the final re-read's `*_final2.txt`); the
    sweeps (`r28_ask_sweep.txt`, `r28_ask_sweep_pass.txt`, and `pass_facts/r28_ask_sweep_final.txt`); the CodeQL
    fixer's pre-fix copies (`pre_codeql/`, `pre_codeql_o/`); and the listings the lane archive used (`listings/`,
    `lanes_as_r14/`). Rounds 14 to 27's sources remain in `tmp/phase16-round14/` to `tmp/phase16-round27/`. Read them
    read-only.
- **The handoffs this round runs from.** Round 28 ran from
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-04_canopy-phase16-round27-reports-in-pass-next.md`
  (r27rp), in the session that had frozen round 27's pass; its pass was written and frozen from
  `HANDOFF_2026-11-06_canopy-phase16-round28-reports-in-pass-next.md` (r28rp), in session
  `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5`; both are in the freeze, each with a SUPERSEDED banner. Round 29 runs from
  r28rp's goal statement, which asks for round 29 and later rounds, in that same session, which took its task at
  2026-11-06 13:04:36Z; no new handoff was written between the freeze and this round.

## Sources you may read

- **The 2026-10-10 text** at its round-10 freeze `a0c731e2`, a local commit on branch
  `provenance/canopy-e2e-phase12-local-2026-10-10`. The freeze also holds the excerpt the port used:
  `reports/e2e-canopy-2026-09-02/phase16-port/port_source_2026-10-10_text.md`.
- **The evidence:** `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, and the archived readers in `util/ad-hoc/`.
  Many readers import siblings from their own directory, so copy what a reader imports into your scratch directory
  under the same names.
- **This repository's refs and reflogs**, read-only: `git for-each-ref`, `git branch --list`, `git rev-list`,
  `git log -g`, `git cat-file`, `git worktree list`, `git config --get-regexp`, `git count-objects`. You may also run
  `git merge-tree --write-tree --name-only <a> <b>` (and without `--name-only`), which writes objects but no ref and no
  working-tree file. `origin/main` held `main`'s head at this round's launch.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`. Read it ONLY with
  `git -C … show <rev>:<path>`, `… diff …`, `… log …` (including `log -g`), `… branch --contains …`,
  `… rev-list …`, `… rev-parse …`, `… worktree list`, `… config --get-regexp …`, `… count-objects -v` or
  `… tag --contains …`, and its `.git/logs/` files by reading them. Never check out, fetch, pull or write there. The
  revisions are:
  - `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0` (canopy `main` at the
    port), `da08414f` (canopy `main` from canopy#764), `3f0fb949` (canopy `main` from 2026-10-27 22:58:55Z),
    `987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), `7fb3a159`
    (from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z to 2026-10-30 18:18:34Z)
    `18a49c85` (canopy `main` from 2026-10-29 23:41:18Z, canopy#780, the primary's `origin/main` from 2026-10-30
    02:02:50Z to 19:36:23Z, and its head from 18:18:34Z), `63fe4b6d` (canopy `main` from 19:36:03Z to 2026-11-03
    14:48:09Z, canopy#781, and the primary's `origin/main` from 2026-10-30 19:36:23Z to 2026-11-03 14:58:16Z),
    `3729b0d6` (canopy `main` from 2026-11-03 14:48:09Z to 23:22:43Z, canopy#787, and the primary's `origin/main`
    from 14:58:16Z to 2026-11-04 21:03:09Z), `5c8387c4` (canopy `main` from 2026-11-04 10:07:49Z, canopy#786) and
    `af650373` (canopy `main` since 10:48:27Z, canopy#788, and the primary's `origin/main` since 21:03:09Z), all
    held locally;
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
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,
  `readlink /proc/<pid>/cwd`, `readlink /proc/<pid>/fd/<n>`, `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline`
  matches a pattern. Print booleans, pids, times, file names and working directories, never a command line. For the
  four legs only, you may read three variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL`,
  `JUNIPER_CANOPY_DEMO_MODE` and `JUNIPER_CANOPY_BUILD_DATE` (the `build_date` that `/v1/health` serves); print
  no other.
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
- **The stopping session's notice, and nine transcripts' times and prompts.** Of the round-20 session's transcript,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/eec35eb6-c787-41e9-8d9d-aaa9d6d0d351.jsonl`,
  read ONLY its line 77, the `queued_command` record holding the stopping session's notice of 2026-10-30 08:22:46Z, by
  a script of your own that prints that record's prompt text and nothing else. Of
  `9adbbd54-a80e-40e9-a5ad-6c6099efbf49.jsonl`, `e58a9d38-6e8a-4742-b9f3-160456daa869.jsonl`,
  `df17bdd3-5136-4645-be79-8e92e2e56dd6.jsonl`, `6134092a-8ace-4e77-937f-2f0b23c982ca.jsonl`,
  `efa7ae40-de20-403d-994a-314f60fc42b2.jsonl`, `e057d6d5-4bfd-46d6-a9e7-c2e68b8c08ed.jsonl`,
  `0b8fa86a-0820-4715-b3e5-d91721b055be.jsonl` and `4b76a357-19bf-45d3-a1b8-e27d34a55c12.jsonl` (all in
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/`), and this round's session's,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml--claude-worktrees-distributed-giggling-clarke/bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`,
  read only their names, sizes and times (`stat`); of each its records' `type` and `timestamp` keys; and, by a script
  of your own, for each `user` record whose message content is a plain string, its line, its `timestamp`, its length,
  whether its `isCompactSummary` key is true (a compaction summary, which quotes earlier prompts) and whether the
  string contains `merge approval granted`. Print no prompt text. Of `tmp/phase16-round25/orch/r24f_before_banner.md`,
  `tmp/phase16-round25/orch/r25rp_before_banner.md`, `tmp/phase16-round26/orch/r25f_before_banner.md`,
  `tmp/phase16-round26/orch/r26rp_before_banner.md`, `tmp/phase16-round27/orch/r27rp_before_banner.md` and
  `tmp/phase16-round28/orch/r28rp_before_banner.md`, their `stat` too.
- **The primaries' reflogs**, for O13's pulls and the record's fetches: `.git/logs/HEAD` and
  `.git/logs/refs/remotes/origin/main` of each repository directly under `/home/pcalnon/Development/python/Juniper/`,
  read as files by a script that prints only each entry's old and new sha, its time and its message's first
  words; for this, run no git in them.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing, and run no GraphQL
  mutation.
- **The /tmp directive's records**, read-only: the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.

## Since the freeze (after `2c433c1b`, committed 2026-11-06 13:52:36Z; observed at 14:01Z on 2026-11-06, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs, read-only git or the files named before you rely on it, and
cite a PR as merged only where GitHub says it is. Compare each event's time with the freeze's commit time
(`git log -1 --format=%cI 2c433c1b`) before you call it "since the freeze". A fact that predates the freeze but is not
in the artifact counts too: say so.

- **`main` has not moved since the freeze.** juniper-ml `main` is still `957f0e94` (juniper-ml#2482, merged 2026-11-06
  13:41:24Z), 95 commits and 329 paths since `f694a450`, none of them the branch's. canopy `main` is `af650373`,
  cascor's `f3dfee8c`, data's `28078558` and juniper-cascor-client's `c4245a33`, as round 28's record gives them.
- **#2360** is at head `0b256139`, OPEN and DIRTY, its auto-merge (squash) armed since 2026-10-27 19:19:55Z.
  `git merge-tree` of `0b256139` with `957f0e94` conflicts in the same three files (`ci.yml`, `CHANGELOG.md`,
  `docs/REFERENCE.md`), and the counts are unchanged: 229 `unittest` lines on each side, `AGENTS.md` 227, the merged
  tree 231. Read its auto-merge request only through a `--jq` that prints no email address.
- **The primaries.** No primary's HEAD or `origin/main` has moved since the freeze: the last HEAD entry of 2026-11-06
  is juniper-deploy's pull at 13:21:41Z, and the last `origin/main` entry this repository's fetch to `957f0e94` at
  13:41:35Z, both given in round 28's record. The trio is still down, its guard directory
  (`~/.local/state/juniper-experiments/e2e-trio-2026-09-22/`) empty, and only the four legs listen (`:8052` 2902773,
  `:8053` 2913427, `:8058` 2913613, `:8059` 2913899), each guard's pid its listener's.
- **Open PRs:** 81 at 14:01Z (305 paths counted by PR, 101 distinct), none of them the branch's, against 79 at round
  28's final re-read, 13:49:57Z (`tmp/phase16-round28/orch/pass_facts/r28_open_pr_paths_bypr_final2.txt`;
  `tmp/phase16-round29/orch/pass_facts/r29_open_pr_paths_bypr_launch2.txt`). 57 of them share a path with #2360, eight
  paths in all: `ci.yml`, `AGENTS.md`, `CHANGELOG.md`, `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`,
  `scripts/wake_the_claude.bash`, `tests/test_predict_merge.py` and `tests/test_wake_the_claude.py`
  (`tmp/phase16-round29/orch/pass_facts/r29_2360_shared_launch2.txt`). No PR has been opened from
  `docs/canopy-e2e-phase16`, which has no remote branch, and none for Phase 17.
- **The owner's questions.** You may not read other sessions' transcripts; the orchestrator did. A sweep of every
  session's AskUserQuestion answers since 2026-10-25 by `util/ad-hoc/2026-11-04_phase16_r25_o_r25_ask_sweep.py`, run
  at 14:01Z (`tmp/phase16-round29/orch/r29_ask_sweep.txt`), finds eleven questions: round 28's sweep's ten
  (`tmp/phase16-round28/orch/r28_ask_sweep.txt`) and the one this round's session asked at 2026-11-06 13:09:03Z (its
  transcript's line 464), answered at 13:17:53Z (line 465). Its question, verbatim: "On 2026-11-06 at 09:40Z you
  answered O13 "Four primaries only": the canopy primary stays open, and the consolidated plan's next version narrows
  its wording. That next version, v1.15.12 (juniper-ml#2467), merged at 12:54Z without the narrowing. Its O13 lines
  (now :614, :828 and :1076 of the plan at 87181fed) still say "who pulls the primaries" and "a primary checkout",
  which cover the canopy primary. The plan's arc (session ff40b833) shows no sign it saw your answer. Its successor
  session, recurrence-equities-0-8-1-published-owner-rulings-recorded-ml-floor-next, is live. How should the narrowing
  reach v1.15.13?" Chosen, "I message the plan arc (Recommended)": "I send your 2026-11-06 answer to
  recurrence-equities-0-8-1-published-owner-rulings-recorded-ml-floor-next by SendMessage, asking v1.15.13 to narrow
  those three places to the four primaries, and I record the send in h1025's Remaining. That session runs in another
  permission mode, so you may have to approve the held message there." Not chosen: "You tell the plan arc" ("You pass
  the answer to the plan's arc yourself. The branch records the narrowing as owed to v1.15.13 and that telling the arc
  is yours, with no step of its own.") and "Plan wording stands" ("You withdraw "the plan's next version narrows its
  wording". The branch records v1.15.12's wider words as standing, with the canopy primary still open under the
  branch's own records."). No answer was found on the trio's restart, the four legs' leave, who made the pulls, or the
  menu for the drivers' defaults.
- **The send and the acknowledgement.** The send went at 13:18:10Z (this session's transcript, line 489) to the
  session named `recurrence-equities-0-8-1-published-owner-rulings-recorded-ml-floor-next`, transcript
  `61859b4a-13c4-4a05-a074-9e8f8e659d96.jsonl`, in worktree `moonlit-noodling-papert`; that session ran in the same
  permission mode, so the message was not held. Its acknowledgement, a SendMessage at 13:18:49Z (its transcript's line
  1218), begins, verbatim: "Acknowledged: consolidated plan v1.15.13 will carry the O13 narrowing (four primaries
  only; the canopy primary stays open under O13)." It says that it checked the answer at lines 2029 and 2033 of
  session `0b8fa86a`'s transcript and the three places at `main` `87181fed`, that v1.15.13 will also record its own
  work (juniper-ml#2473, recurrence#230 and the juniper-ml 0.11.4 cut), and that it will send the PR number once the
  PR is open; none had come by the launch.
- **The round-28 handoff's file.** The handoff new to the freeze had its working-tree copy rewritten when its banner
  was inserted, before the freeze; its writer's version, with its file time kept, is
  `tmp/phase16-round28/orch/r28rp_before_banner.md` (2026-11-06 11:09:32Z). Its banner was put in place twice, the
  second time after `main` moved to `957f0e94` during the pass's final re-read.
- **This round's session's transcript**, `bd3be8de-efe9-44f3-91c8-e9ec09eb30c5.jsonl`, in the project directory of
  this worktree, holds the merge approval in its task prompt, a plain-string record at its line 50 (2026-11-06
  13:04:36Z); its only earlier plain-string record, at its line 8, is a greeting turn made in another worktree,
  `mellow-riding-dolphin`, before the session moved into this one.
- **Merge approval** was granted again on 2026-11-06, in that task prompt. The order the artifact states stands: Phase
  16 first, #2360 last.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round29/<your lane>/`
  (create it). It is this worktree's gitignored `tmp/`. **Write nothing under `/tmp`**, not even a scratch file: the
  owner forbade it on 2026-10-26.
  - Set `TMPDIR=/home/pcalnon/Development/python/Juniper/juniper-ml/tmp` (55 characters) in each command that may
    create temp files. Your scratch path is too long to be `TMPDIR` (see the measurement rule above).
  - Your probe scripts go in your scratch directory; the orchestrator archives them afterwards. Keep any download as
    `.txt`, or list it in your Housekeeping.
  - Edit no file in either repository, and create, move or delete no ref.
  - In your Housekeeping, list every directory of yours that holds extractions, copies, reconstructions or
    deliberate controls rather than your own probes.
- **No services.** Start, stop, signal or contact no service. Never touch ports 8051, 8101 or 8202 (the trio's, free
  since its stop) or 8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the
  experiment root. Run no reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.
- **No secrets and no personal data.**
  - Never print environment values, tokens, keys or secrets, and never print an email address. If you meet one, say
    "an email address" and give the file. Commit objects carry one in their author lines, so do not print commit
    headers. Never run `env`, `printenv` or `set` unfiltered.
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
