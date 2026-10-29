# Phase 16 (the port) — common brief for every validator lane, round 15

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`216b4985`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 14's input **`c5bb0300`**, then `cc2bd0ba`, `4dcd0cd7`, `6a098df8`,
  `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and
  `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 216b4985:<path>`, and `git diff c5bb0300 216b4985 -- <path>` for round 14's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; round 14's record is its last entry.
- **What rounds 1 to 14 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md`,
  `…/2026-10-27_validator_reports_phase16_port_round12.md` and `…/2026-10-28_validator_reports_phase16_port_round{13,14}.md`
  (all in the freeze).
- **What round 14 changed** (`git diff c5bb0300 216b4985`, 45 paths):
  - **The pass.** `util/ad-hoc/2026-10-28_phase16_ledger_round14_corrections.py` makes 36 exact substitutions in 5
    files:
    - the ledger (13: round 11's record, for Lane 16P-R12A's MINOR 2; round 13's record twice, for its pre-commit run
      and link check and for the data service's log; round 14's record; the line pin twice, for the stack's `:105`
      and `:213-224`; item 29 six times, for the leg log copy's destination, the launcher's `.sha`, `/tmp`'s ageing
      rule and a restarted leg's own log, the recurrence port aside, the trio's logs once every holder has exited,
      and the guard-directory rule's two exceptions; item 37, for a re-stage after an edit or a swap);
    - h1025 (15: the Supersedes line twice, the G5 bullet, the round recipe, the G-TMP step twice, for why a local
      merge commit is unsigned and for the baseline last under the armed auto-merge with the drivers' defaults kept
      on purpose; item 29 three times, the kill rule, the trio's stop or restart twice, step 6, Git state, and the
      Changed list);
    - the parent (3: O13 twice, O18), Phase 16's PR body draft (4: canopy#776, the recurrence port aside and the
      trio's logs, the round-14 handoff, the G5 tool's fourth refusal) and
      `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (1: round 13's third refusal bounded, and
      round 14's run).
  - **Outside the pass:** the G5 tool, `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, now also refuses
    a module-level use of `Path` before the module's own `from pathlib import Path` (Lane 16P-R14A's tested patch),
    with a self-test of 18 cases, and its docstring and one message say its checks are wider than the failures they
    guard; round 14's 28 archived lane probes (`util/ad-hoc/2026-10-28_phase16_r14_{a,b}_*.py`, 21 and 7) and the
    orchestrator's five scripts (`…_r14_o_*.py`), the latter archived twice, since the first run's label named the
    E2E run directory; the round-13 handoff, `HANDOFF_2026-10-28_canopy-phase16-round13-frozen-round14-next.md`, new to
    the tree with a SUPERSEDED banner; round 14's report archive and briefs.
  - Round 14's sources are in this worktree's gitignored `tmp/phase16-round14/`: the lanes' directories
    `lane16PR14{A,B}/`, the blob listings (`blobs/`), the archive runs' outputs (`r14_archive_{dryrun,run}.txt`,
    `r14_excluded_by_content.txt`, and the orchestrator's own archives' `o/r14_archive_{dryrun,run}.txt` and
    `o/r14_archive_{dryrun,run}_first_label.txt`), pre-commit's output (`r14_precommit.txt`), the separate link check's
    (`r14_linkcheck.txt`), the PR's path list (`r14_pr_paths.txt`), the email and secret scan
    (`r14_email_secret_scan.txt`), the freeze message (`r14_freeze_msg.txt`) and the freeze diff (`r14_pass_diff.txt`).
    In `orch/` are the five scripts archived as lane `o` (`r14_e2e_default_census.py`, `r14_fixer_diff.py`,
    `r14_g5_gtmp_on_files.py`, `r14_unrecognised_by_blob.py`, `subs_by_section.py`), three more not yet archived
    (`r14_pass_indent_check.py`, `r14_pass_reindent.py`, `r14_prescreen_pr_py.py`), the pass before its re-indent
    (`pass_r14_before_reindent.py.txt`), #2360's body (`pr2360_body.txt`), and copies of files at three heads: the
    stack (`stack_{f694a450,96c54b9f}.bash`), the leg launcher and the reaper at `f694a450`, `ci.yml`, the convention
    doc and `docs/REFERENCE.md` at `96c54b9f` (`ci_96c54b9f.yml`, `conv_96c54b9f.md`, `ref_96c54b9f.md`),
    `docs/REFERENCE.md` at `9b1f4db7`, file listings (`ls_{96c54b9f,9b1f4db7,c77b7be5}.txt`), the E2E-default census's
    outputs (`e2e_{default_files,lines}_{96c54b9f,c77b7be5}.txt`) and canopy's `dashboard_manager.py` at `c7846b4e`
    (`dm_c7846b4e.py`). #2360's checker at its head is `tmp/phase16-round12/orch/tmp_path_literal_check_96c54b9f.py`,
    and its baseline there `tmp/phase16-round13/orch/tmp_path_literal_baseline_96c54b9f.json`. Read them read-only.
- **The handoff this round runs from**,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`, is
  untracked in the worktree and not in the freeze; it lands with round 15's freeze, with a SUPERSEDED banner. You may
  read it from the working tree.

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
  working-tree file. `origin/main` was fetched at this round's launch.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`. Read it ONLY with
  `git -C … show <rev>:<path>`, `… diff …`, `… log …` (including `log -g`), `… branch --contains …`,
  `… rev-list …`, `… rev-parse …`, `… worktree list`, `… config --get-regexp …`, `… count-objects -v` or
  `… tag --contains …`, and its `.git/logs/` files by reading them. Never check out, fetch, pull or write there. The
  revisions are:
  - `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0` (canopy `main` at the
    port), `da08414f` (canopy `main` from canopy#764), `3f0fb949` (canopy `main` from 2026-10-27 22:58:55Z),
    `987ce3c1` (from 2026-10-28 12:42:02Z) and `86e831f8` (canopy `main` from 2026-10-28 20:56:50Z, canopy#770), all
    held locally;
  - `c7846b4e` (canopy#776), `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
  - Read anything not held locally with `gh api` GETs.
- **The canopy verify worktrees' files**, read-only by path (`ls`, `stat`, `readlink`; never git in them):
  `/home/pcalnon/Development/python/Juniper/worktrees/juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887`
  and `…/juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`. Do not print a log's contents.
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,
  `readlink /proc/<pid>/cwd`, `readlink /proc/<pid>/fd/<n>`, `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline`
  matches a pattern. Print booleans, pids, times, file names and working directories, never a command line. For the
  four legs only, you may read two variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL` and
  `JUNIPER_CANOPY_DEMO_MODE`; print no other.
- **`/tmp/juniper-e2e` and the experiment root `~/.local/state/juniper-experiments`**, read-only: `test -e`, `ls`,
  `stat` and `find … | wc -l`; of a pid file, its first line only. Write nothing in either, and copy nothing out of
  either: a log's contents stay unread. Note that reading a file under `/tmp` restarts its age (round 14's record):
  use `stat`, never `cat`, `cmp`, `md5sum` or a copy, on anything there.
- **Python's standard library in `JuniperCascor1`** (`/opt/miniforge3/envs/JuniperCascor1/lib/python3.14/`), read-only.
  A measurement that binds sockets or creates temp directories runs only under a base of at most 75 characters inside
  a repository `tmp/` (for example `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/<short name>`), never under
  a longer one: from 80 characters Python's `multiprocessing` silently creates its directory under the system `/tmp`.
- **systemd's tmpfiles configuration and manual pages**, read-only (`/usr/lib/tmpfiles.d/`, `man tmpfiles.d`,
  `man systemd-tmpfiles`), and `systemctl cat tmp.mount` / `findmnt /tmp`. Run no `systemd-tmpfiles` command.
- **The turing record's source**, the Linux-host session transcript
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl`.
  Read it ONLY with a script of your own that prints the messages the record archives or names, with their
  timestamps, and nothing else. Never print, copy or summarise any other part of it.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing, and run no GraphQL
  mutation.
- **The /tmp directive's records**, read-only: the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.

## Since the freeze (after `216b4985`; observed at 02:04Z on 2026-10-29, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs before you rely on it, and cite a PR as merged only where
GitHub says it is.

- **#2360 is still DIRTY.** At launch `gh pr view 2360` reads OPEN, `mergeStateStatus` DIRTY, `mergeable` CONFLICTING,
  head still `96c54b9f`, its auto-merge (squash) armed since 2026-10-27 19:19:55Z. `main` has one commit since round
  14's launch: `c5350c98` (#2384, merged 2026-10-28 22:19:26Z), which changes only the consolidated plan, a handoff and
  two `util/ad-hoc/` scripts. Computed locally, `git merge-tree --write-tree --name-only 96c54b9f c5350c98` still
  conflicts in the same three files: `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`.
- **`main`** is at `c5350c98`: 66 commits and 250 paths since `f694a450` (`git diff --name-only f694a450 origin/main`),
  none of them among the branch's 838 (`git diff --name-only f694a450 216b4985`). Its CI/CD Pipeline, CodeQL Analysis
  and Post-Merge Main Verification passed on `c5350c98`.
- **Open PRs.** Besides #2360, juniper-ml has one open PR, #2271 (`settings.local.json` only). No PR has been opened
  from `docs/canopy-e2e-phase16`, and none for Phase 17.
- **canopy `main`** is still `86e831f8`, as round 14's record gives it. The canopy primary is still at `da08414f`.
- **Merge approval** was granted again on 2026-10-28 (the owner's local date), in the session running this round. The
  order the artifact states stands: Phase 16 first, #2360 last.
- **The live servers** are unchanged: all seven still listen with their guarded pids (checked at launch), and the trio
  and the legs still log under `/tmp/juniper-e2e`. The demo legs' 2026-10-10 logs have not yet been copied.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round15/<your lane>/`
  (create it). It is this worktree's gitignored `tmp/`. **Write nothing under `/tmp`**, not even a scratch file: the
  owner forbade it on 2026-10-26.
  - Set `TMPDIR=/home/pcalnon/Development/python/Juniper/juniper-ml/tmp` (55 characters) in each command that may
    create temp files. Your scratch path is too long to be `TMPDIR` (see the measurement rule above).
  - Your probe scripts go in your scratch directory; the orchestrator archives them afterwards. Keep any download as
    `.txt`, or list it in your Housekeeping.
  - Edit no file in either repository, and create, move or delete no ref.
  - In your Housekeeping, list every directory of yours that holds extractions, copies, reconstructions or
    deliberate controls rather than your own probes.
- **No services.** Start, stop, signal or contact no service. Never touch ports 8051, 8101 or 8202 (a live trio) or
  8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the experiment root. Run no
  reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.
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
