# Phase 16 (the port) — common brief for every validator lane, round 12

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`4dcd0cd7`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 11's input **`6a098df8`**, then `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`,
  `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was
  `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 4dcd0cd7:<path>`, and `git diff 6a098df8 4dcd0cd7 -- <path>` for round 11's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 11 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md` and
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md` (all in the freeze).
- **What round 11 changed** (`git diff 6a098df8 4dcd0cd7`):
  - **The pass.** `util/ad-hoc/2026-10-26_phase16_ledger_round11_corrections.py` makes 44 exact substitutions in 7
    files:
    - the ledger (15: the line pin; item 29's `TMPDIR` fallback order, the leg restart's run location and old stdout
      log, the demo stop, the caller's `/tmp` log, the kill rule's exception moved and narrowed, this worktree's `tmp/`
      inventory; item 35's "it can write" twice; round 10's record four times; round 11's record);
    - h1025 (18: the goal statement's wrap, the recipe's link-check citation, the G-TMP step four times, the turing
      message, `agile-napping-popcorn`, the Legs three times, the reaper rule four times, item 35 three times);
    - the parent (5: A9's copy-first condition, A1's `TMPDIR`, O13's `TMPDIR` and its kill exception twice), h1021 (1:
      turing's trees copied out first), the round-10 handoff's banner (1), Phase 16's PR body draft (3) and
      `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (1: round 11's run, and round 10's
      orchestrator scripts).
  - **Outside the pass:** the pre-commit helper's link-check citation (`cli.py:91`, `:95`); round 11's 21 archived
    probes, two rewritten for gate G5 (lane `a`'s `p06` by the tool, `p13` by hand with a marker line); round 10's three
    orchestrator scripts, archived as `util/ad-hoc/2026-10-26_phase16_r10_o_*.py`, their two unused imports fixed (one
    by the fixer, one by hand with a header line); round 11's report archive and briefs.
  - Round 11's sources are in this worktree's gitignored `tmp/phase16-round11/`: the lanes' directories
    `lane16PR11{A,B}/`, the blob listings (`blobs/`), the archive runs' outputs (`r11_archive_{dryrun,run}.txt`,
    `r11_excluded_by_content.txt`, and round 10's orchestrator archive's `r10_archive_{dryrun,run}.txt`), pre-commit's
    output (`r11_precommit.txt`), the separate link check's (`r11_linkcheck.txt`) and the freeze diff
    (`r11_pass_diff.txt`). Round 10's are in `tmp/phase16-round10/`. Read them read-only.

## Sources you may read

- **The 2026-10-10 text** at its round-10 freeze `a0c731e2`, a local commit on branch
  `provenance/canopy-e2e-phase12-local-2026-10-10`. The freeze also holds the excerpt the port used:
  `reports/e2e-canopy-2026-09-02/phase16-port/port_source_2026-10-10_text.md`.
- **The evidence:** `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, and the archived readers in `util/ad-hoc/`.
  Many readers import siblings from their own directory, so copy what a reader imports into your scratch directory
  under the same names.
- **This repository's refs and reflogs**, read-only: `git for-each-ref`, `git branch --list`, `git rev-list`,
  `git log -g`, `git cat-file`, `git worktree list`, `git config --get-regexp`, `git count-objects`.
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
  your scratch's repository `tmp/` (for example `/home/pcalnon/Development/python/Juniper/juniper-ml/tmp/<short name>`),
  never under a longer one: from 80 characters Python's `multiprocessing` silently creates its directory under the
  system `/tmp` (round 10's orchestrator did so once).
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

## Since the freeze (after `4dcd0cd7`; observed at 22:33Z on 2026-10-27, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs before you rely on it, and cite a PR as merged only where
GitHub says it is. (This section was rewritten at launch: the brief as first drafted on 2026-10-26 said #2360 was
still DIRTY and that none of the PRs had merged, which had stopped being true.)

- **The owner's revised counting ruling is being carried out.** On 2026-10-26 juniper-ml#2360 gained `edb1d0fe`: its
  convention doc's §1 quotes the revision, §4.8 states it, and a new §11 inventories juniper-ml's counting scripts
  still owed the change (none modified); its `AGENTS.md`, `standing_rules.yaml` and
  `util/ad-hoc/2026-10-26_tmp_literal_sweep.py` (now the repo without `tmp/` by default, `--tmp-only` for `tmp/`
  alone) follow it.
- **#2360 is no longer DIRTY.** On 2026-10-27 the `pcalnon` account armed its auto-merge (squash, 19:19:55Z) and
  merged `main` (`ff6cc37d`) into it (19:20:49Z): its head is now `96c54b9f`, a two-parent merge commit (`edb1d0fe`,
  `ff6cc37d`) committed by GitHub and verified (`valid`), which resolves the `CHANGELOG.md` conflict. No
  `--update-baseline` has been run on it. It is BLOCKED by five failing checks on `96c54b9f`: "Verify AGENTS.md Last
  Updated" (its `AGENTS.md` still reads 2026-10-26), "Regression Tests" on Python 3.12, 3.13 and 3.14, and "Quality
  Gate". The regression failures are five tests in `tests/test_duplicati_scheduled_backup.py`, which `main` fails too
  (next bullet). With its auto-merge armed, #2360 merges as soon as its required checks pass, whether or not Phase 16
  has landed.
- **`main` is red.** Its CI/CD Pipeline run on `ff6cc37d` (juniper-ml#2354, 19:16Z) failed "Regression Tests" on
  Python 3.12 and 3.13, and "Quality Gate": the same five duplicati tests. Their fixture stages under a
  `tempfile.TemporaryDirectory()`, and the script's tmpfs guard (`util/duplicati_scheduled_backup.bash:108-110` at
  `f694a450`) refuses it on a runner whose `/tmp` is tmpfs. `main`'s previous run (`e00b3d4c`, 10:42Z) passed, and
  the test file has not changed since juniper-ml#1337 (2026-08-30). Any PR brought up to date with `main` inherits
  this until it is fixed.
- **Five of the ten sibling `/tmp` PRs merged on 2026-10-27**, each by the `pcalnon` account: deploy#263 (09:34:58Z,
  `c936b596`), cascor#728 (10:30:32Z, `4184afd8`), k8s#14 (19:14:22Z, `29aed3f0`), recurrence#225 (19:56:17Z,
  `1c514f0f`) and cascor-client#187 (19:57:31Z, `90173ca9`). Of the other five, canopy#774, data#494, data-client#244
  and worker#217 have auto-merge armed and are BEHIND their repositories' `main`, after one or more merges of `main`
  into each on 2026-10-27; canopy#774 also fails "Unit Tests + Coverage (Python 3.12 on macos-latest)" and "Quality
  Gate". slacker#1 has no CI and is CLEAN.
- **juniper-ml `main`** is at `ff6cc37d`: 54 commits and 220 paths since `f694a450` (`gh api …/compare/f694a450...main`).
- **The parent `Juniper/AGENTS.md` and `~/.claude/CLAUDE.md`** carry the revised counting ruling. The parent was edited
  again on 2026-10-27, for another arc.
- **Merge approval** was granted again on 2026-10-27, in the session running this round. The order the artifact states
  is Phase 16 first, the ten sibling `/tmp` PRs once green, #2360 last.
- **The live servers** are unchanged: all seven still listen with their guarded pids (checked at launch), and the trio
  and the legs still log under `/tmp/juniper-e2e`.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round12/<your lane>/`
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
