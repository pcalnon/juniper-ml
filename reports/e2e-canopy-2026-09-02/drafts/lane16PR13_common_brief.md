# Phase 16 (the port) — common brief for every validator lane, round 13

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`cc2bd0ba`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 12's input **`4dcd0cd7`**, then `6a098df8`, `0f552d03`, `76d5f2c7`,
  `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent,
  `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show cc2bd0ba:<path>`, and `git diff 4dcd0cd7 cc2bd0ba -- <path>` for round 12's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; round 12's record is its last entry.
- **What rounds 1 to 12 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md` and
  `…/2026-10-27_validator_reports_phase16_port_round12.md` (all in the freeze).
- **What round 12 changed** (`git diff 4dcd0cd7 cc2bd0ba`, 47 paths):
  - **The pass.** `util/ad-hoc/2026-10-27_phase16_ledger_round12_corrections.py` makes 45 exact substitutions in 8
    files:
    - the ledger (15: round 11's record five times; round 12's record; item 29's copy destination for the verify
      worktrees' logs, the leg restart's log copy after the `down` and its `up` in the same run directory, the demo
      stop's answer and auth, the trio's stop or restart from the primary checkout with the trio's own guard directory
      as the run directory, this worktree's `tmp/` inventory, and over-long lines; item 35's over-long lines);
    - h1025 (17: the Supersedes line, the G5 totals, the round recipe, the G-TMP step twice, the message to turing,
      the note after `wait_for_checks.py` on a red duplicati test, item 29 seven times, item 35, the verification
      block, the Changed list);
    - the parent (4: A9's copy destination and check, C1's copy first and `--force`, O13's stack ports and run
      directory, its § Verification), h1021 (2: item 9's copy destination, and an over-long line), the round-10
      handoff's banner (1),
      Phase 16's PR body draft (3: the trio's stop or restart, both round-12 handoffs, the G5 totals),
      `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (2: round 11's `p06`, round 12's run and the
      orchestrator's three scripts) and round 11's report archive (1: the extractor's "(not resumed)").
  - **Outside the pass:** the G5 tool, `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`, now finds the
    insertion point of the import it adds with `ast`, with a self-test (9 of 9); round 11's
    `util/ad-hoc/2026-10-26_phase16_r11_a_p06_af_unix_bound.py` has its `from pathlib import Path` moved by hand to
    module level; round 12's 27 archived lane probes (`util/ad-hoc/2026-10-27_phase16_r12_{a,b}_*.py`, 14 and 13) and
    three of the orchestrator's scripts (`…_r12_o_*.py`); the two round-12 handoffs, new to the tree with SUPERSEDED
    banners; round 12's report archive and briefs.
  - Round 12's sources are in this worktree's gitignored `tmp/phase16-round12/`: the lanes' directories
    `lane16PR12{A,B}/`, the blob listings (`blobs/`), the archive runs' outputs (`r12_archive_{dryrun,run}.txt`,
    `r12_excluded_by_content.txt`, and the orchestrator's own archive's `o/r12_archive_{dryrun,run}.txt`), pre-commit's
    output (`r12_precommit.txt`), the separate link check's (`r12_linkcheck.txt`), the PR's path list
    (`r12_pr_paths.txt`), the email and secret scan (`r12_email_secret_scan.txt`), the freeze message
    (`r12_freeze_msg.txt`), and in `orch/` the freeze diff (`r12_pass_diff.txt`), the G5 rebuild check
    (`g5_ast_rebuild_check.py`) and a copy of #2360's checker at its head (`tmp_path_literal_check_96c54b9f.py`). The
    orchestrator's three archived scripts' sources are `tmp/phase16-round12/{open_siblings,pytest92_exposure,watch_siblings}.py`.
    Read them read-only.
- **The handoff this round runs from**,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-27_canopy-phase16-round12-frozen-round13-next.md`, is
  untracked in the worktree and not in the freeze; it lands with round 13's freeze, with a SUPERSEDED banner. You may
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
  `git merge-tree --write-tree --name-only <a> <b>`, which writes objects but no ref and no working-tree file.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`. Read it ONLY with
  `git -C … show <rev>:<path>`, `… diff …`, `… log …` (including `log -g`), `… branch --contains …`,
  `… rev-list …`, `… rev-parse …`, `… worktree list`, `… config --get-regexp …`, `… count-objects -v` or
  `… tag --contains …`, and its `.git/logs/` files by reading them. Never check out, fetch, pull or write there. The
  revisions are:
  - `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0` (canopy `main` at the
    port) and `da08414f` (canopy `main` since canopy#764);
  - `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
- **The canopy verify worktrees' files**, read-only by path (`ls`, `stat`, `readlink`; never git in them):
  `/home/pcalnon/Development/python/Juniper/worktrees/juniper-canopy--verify--pacer-731-merged--20261010-0600--25c5c887`
  and `…/juniper-canopy--control--pre-731-main--20261010-0600--4f69524b`. Do not print a log's contents.
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,
  `readlink /proc/<pid>/cwd`, `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline` matches a pattern. Print
  booleans, pids, times and working directories, never a command line. For the four legs only, you may read two
  variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL` and `JUNIPER_CANOPY_DEMO_MODE`; print no other.
- **`/tmp/juniper-e2e` and the experiment root `~/.local/state/juniper-experiments`**, read-only: `test -e`, `ls`,
  `stat` and `find … | wc -l`; of a pid file, its first line only. Write nothing in either.
- **Python's standard library in `JuniperCascor1`** (`/opt/miniforge3/envs/JuniperCascor1/lib/python3.14/`), read-only.
  A measurement that binds sockets or creates temp directories runs only under a base of at most 75 characters inside
  a repository `tmp/` (for example `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/<short name>`), never under
  a longer one: from 80 characters Python's `multiprocessing` silently creates its directory under the system `/tmp`.
- **The turing record's source**, the Linux-host session transcript
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl`.
  Read it ONLY with a script of your own that prints the messages the record archives or names, with their
  timestamps, and nothing else. Never print, copy or summarise any other part of it.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing.
- **The /tmp directive's records**, read-only: the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.

## Since the freeze (after `cc2bd0ba`; observed at 10:18Z on 2026-10-28, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs before you rely on it, and cite a PR as merged only where
GitHub says it is.

- **#2360 is DIRTY again, not BEHIND.** At launch `gh pr view 2360` reads OPEN, `mergeStateStatus` DIRTY, `mergeable`
  CONFLICTING, head still `96c54b9f`, its auto-merge (squash) armed since 2026-10-27 19:19:55Z. Its merge base with
  `main` is `ff6cc37d`, and `main` has six commits since: `efab1e08` (#2376), `30e1edf9`, `7231c114` (#2380), `3720f651`
  (#2379), `db3a9087` (#2378) and `c77b7be5` (#2381, merged 2026-10-28 03:23:14Z). `db3a9087` touches one of #2360's
  files (`docs/REFERENCE.md`) and `c77b7be5` five (`.github/workflows/ci.yml`, `AGENTS.md`, `CHANGELOG.md`,
  `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`, `docs/REFERENCE.md`). Computed locally with
  `git merge-tree --write-tree --name-only`, `96c54b9f` merges cleanly with `db3a9087` and conflicts with `c77b7be5` in
  three files: `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md` (`CHANGELOG.md` and the cheat sheet
  merge automatically). So #2360 has been DIRTY since #2381 merged.
- **`main`** is at `c77b7be5`: 60 commits and 232 paths since `f694a450` (`gh api …/compare/f694a450...main`), none of
  them among the branch's 760 (`git diff --name-only f694a450 cc2bd0ba`). Its CI/CD Pipeline passed on `c77b7be5` and on
  `db3a9087`.
- **Open PRs.** Besides #2360, juniper-ml has four open PRs: three Dependabot bumps of workflow actions (#2355, #2356,
  #2357) and #2271 (`settings.local.json` only). None touches a path this branch changes. No PR has been opened from
  `docs/canopy-e2e-phase16`, and none for Phase 17.
- **Merge approval** was granted again on 2026-10-28, in the session running this round. The order the artifact states
  stands: Phase 16 first, #2360 last.
- **The live servers** are unchanged: all seven still listen with their guarded pids (checked at launch), and the trio
  and the legs still log under `/tmp/juniper-e2e`.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round13/<your lane>/`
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
    - heredocs that mention git;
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
