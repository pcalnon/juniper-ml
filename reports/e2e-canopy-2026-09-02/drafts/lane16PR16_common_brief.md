# Phase 16 (the port) — common brief for every validator lane, round 16

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`cb1186d2`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 15's input **`216b4985`**, then `c5bb0300`, `cc2bd0ba`, `4dcd0cd7`,
  `6a098df8`, `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`,
  `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show cb1186d2:<path>`, and `git diff 216b4985 cb1186d2 -- <path>` for round 15's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; round 15's record is its last entry.
- **What rounds 1 to 15 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md`,
  `…/2026-10-27_validator_reports_phase16_port_round12.md` and
  `…/2026-10-28_validator_reports_phase16_port_round{13,14,15}.md` (all in the freeze).
- **What round 15 changed** (`git diff 216b4985 cb1186d2`, 58 paths):
  - **The pass.** `util/ad-hoc/2026-10-28_phase16_ledger_round15_corrections.py` makes 23 exact substitutions in 6
    files: the ledger (11), h1025 (8), and one each in the parent (`HANDOFF_2026-10-03_canopy-consolidated.md`), the
    round-13 handoff's banner, Phase 16's PR body draft and
    `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`. It was generated, not hand-written:
    `util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py` reads a spec (`tmp/phase16-round15/orch/r15_spec.txt`) and
    a template (`tmp/phase16-round15/orch/pass_r15_template.py.txt`), copies each old text from its file and rewraps
    each changed paragraph at its own indentation and width; `util/ad-hoc/2026-10-28_phase16_r15_o_word_diff.py`
    compares the words of each old and new text. Round 15's record (the last entry of the Consensus record) lists what
    each substitution answers: among them #2360's move of the 14 undated drivers' defaults, owed at the stack's next
    relaunch, with the owner ruling with O13 where they default after it; the re-arm question asked once the
    regeneration gives the figures, with the new body given explicitly; the figures read from the regeneration and
    the CHANGELOG's 228 suites; each driver's canopy log and outputs named on its command; the trio's log copy with
    cascor's children's pids noted first; a restarted leg's copy, and the `/proc/<pid>/fd/1` copy for a 2026-10-10 leg
    only; the launcher's `.sha` at `:110` and `:115`; the archive record's 656 archived probes, now 630.
  - **Outside the pass:** the G5 tool's docstring, `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`
    (self-test 18 of 18); the CodeQL fixer, `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`, with a new
    `empty-except` rule and six more self-test cases (22 of 22); round 15's 38 archived lane probes
    (`util/ad-hoc/2026-10-28_phase16_r15_{a,b}_*.py`, 26 and 12), round 14's three unarchived orchestrator scripts
    (`…_r14_o_r14_{pass_indent_check,pass_reindent,prescreen_pr_py}.py`) and round 15's three (`…_r15_o_*.py`); the
    round-14 handoff, `HANDOFF_2026-10-28_canopy-phase16-round14-frozen-round15-next.md`, new to the tree with a
    SUPERSEDED banner; round 15's report archive and briefs.
  - Round 15's sources are in this worktree's gitignored `tmp/phase16-round15/`: the lanes' directories
    `lane16PR15{A,B}/`, the blob listings (`blobs/`, 26), the archive runs' outputs (`r15_archive_{dryrun,run}.txt`,
    `r15_excluded_by_content.txt`, `r15_unrecognised_by_blob.txt`, the orchestrator's own archives'
    `o/r15_archive_{dryrun,run}.txt` and round 14's three scripts' `o14/r14_archive_{dryrun,run}.txt`), pre-commit's
    output (`r15_precommit.txt`), the separate link checks (`r15_linkcheck_pre.txt`, `r15_linkcheck.txt`), the PR's path
    list (`r15_pr_paths.txt`), the email and secret scan (`r15_email_secret_scan.txt`), the freeze message
    (`r15_freeze_msg.txt`), the freeze diff (`r15_pass_diff.txt`), `main`'s paths since `f694a450`
    (`main_paths_since_f694a450.txt`), `main`'s commits from `9b1f4db7` to `c5350c98`
    (`main_9b1f4db7_to_c5350c98.txt`) and #2360's merge-tree against `c5350c98` (`mt_2360_vs_c5350c98.txt`). In
    `orch/` are the spec, the template, the pass's first draft (`pass_r15_draft.py.txt`), the generator, word-diff and
    line-show scripts as run (`gen_pass_r15.py`, `word_diff.py`, `show.py`), the G5 set (`g5_set_630.txt`), the
    `util/ad-hoc/` listing at `216b4985` (`adhoc_216b4985.txt`), listings of #2360's head and canopy `c7846b4e`
    (`ls_96c54b9f.txt`, `ls_canopy_c7846b4e.txt`), #2360's stored squash body (`pr2360_stored_body.txt`) and
    `lanes_as_r14/`, links that let round 14's unrecognised-file classifier read round 15's lanes. Round 14's sources
    remain in `tmp/phase16-round14/`. Read them read-only.
- **The handoff this round runs from**,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`, is
  untracked in the worktree and not in the freeze; it lands with round 16's freeze, with a SUPERSEDED banner. You may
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
    `987ce3c1` (from 2026-10-28 12:42:02Z) and `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770), all held
    locally, and `7fb3a159` (canopy `main` from 2026-10-29 19:41:23Z, canopy#766), not held locally;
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

## Since the freeze (after `cb1186d2`; observed at 20:37Z on 2026-10-29, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs before you rely on it, and cite a PR as merged only where
GitHub says it is.

- **#2360 is still DIRTY.** At launch `gh pr view 2360` reads OPEN, `mergeStateStatus` DIRTY, `mergeable` CONFLICTING,
  head still `96c54b9f`, its auto-merge (squash) armed since 2026-10-27 19:19:55Z.
- **`main`** is still `c5350c98` (#2384, merged 2026-10-28 22:19:26Z), as at round 15's launch: 66 commits and 250
  paths since `f694a450` (`git diff --name-only f694a450 origin/main`), none of them among the branch's 888
  (`git diff --name-only f694a450 cb1186d2`). Its check runs on `c5350c98` read 21 success and 7 skipped.
- **Open PRs.** Besides #2360, juniper-ml has one open PR, #2271 (`settings.local.json` only). No PR has been opened
  from `docs/canopy-e2e-phase16`, and none for Phase 17.
- **canopy `main` has moved.** It is now `7fb3a159` (canopy#766, "ci: bump actions/setup-python from 7.0.0 to 7.1.0",
  committed 2026-10-29 19:41:23Z), one commit past `86e831f8`, touching seven files under `.github/workflows/` and
  nothing under `src/`. It is not held locally: read it with `gh api` GETs. The canopy primary is still at
  `da08414f`. canopy#776 is still merged at `c7846b4e`.
- **Merge approval** was granted again on 2026-10-29, in the session running this round. The order the artifact
  states stands: Phase 16 first, #2360 last.
- **The live servers** are unchanged: all seven still listen with their guarded pids (checked at launch), and the trio
  and the legs still log under `/tmp/juniper-e2e`. The demo legs' 2026-10-10 logs have not yet been copied.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round16/<your lane>/`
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
