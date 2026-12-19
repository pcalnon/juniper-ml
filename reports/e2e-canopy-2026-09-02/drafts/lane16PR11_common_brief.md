# Phase 16 (the port) — common brief for every validator lane, round 11

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`6a098df8`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 10's input **`0f552d03`**, then `76d5f2c7`, `33d3605e`, `9c285e55`,
  `78e5fd8f`, `11966d19`, `45f3281f`, `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was
  `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 6a098df8:<path>`, and `git diff 0f552d03 6a098df8 -- <path>` for round 10's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 10 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md` and
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10}.md` (all in the freeze).
- **What round 10 changed** (`git diff 0f552d03 6a098df8`):
  - **The pass.** `util/ad-hoc/2026-10-26_phase16_ledger_round10_corrections.py` makes 44 exact substitutions in 7
    files:
    - the ledger (12: "Who, and from what"'s juniper-ml line pin; the instruments' G5 literals; round 8's and 9's
      records; item 29's canopy worktrees' `logs/`, what ends the `/tmp` writes and the leg restart, the reaper check
      with the killers' exception and `--up` pre-check, and this worktree's removal; item 35's cascor `TMPDIR`, its
      venv protection and its Environments; round 10's record);
    - h1025 (18: Supersedes, merge approval, the goal statement's restart, the G5 hand edit, the recipe, the G-TMP
      step, item 29's A9 citation, the canopy worktrees' `logs/`, this worktree, the Legs, the reaper rule three times,
      item 35 three times, Key context and the Changed list);
    - the parent (5: A1, O13 four times), h1021 (2: item 9 twice), the round-8 handoff's banner (1), Phase 16's PR body
      draft (4) and `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (2: rounds 8 and 9's G5 records,
      and round 10's run).
  - **Outside the pass:** the pre-commit helper's docstring (its link-check reason; the gitleaks hook as a second
    reason for `git add -A`); round 10's 21 archived probes, eight edited by the CodeQL fixer and one, lane `b`'s
    `p09`, by hand for an `empty-except` the fixer has no rule for; `HANDOFF_2026-10-26_canopy-phase16-round10-next.md`,
    new to the tree with a SUPERSEDED banner; round 10's report archive and briefs.
  - Round 10's sources are in this worktree's gitignored `tmp/phase16-round10/`: the lanes' directories
    `lane16PR10{A,B}/`, the blob listings (`blobs/`), the archive runs' outputs (`r10_archive_{dryrun,run}.txt`,
    `r10_excluded_by_content.txt`), pre-commit's output (`r10_precommit.txt`), the separate link check's
    (`r10_linkcheck.txt`), the freeze diff (`r10_pass_diff.txt`), and the orchestrator's own re-derivations in `orch/`
    (`gtmp_exposure.py`, `gtmp_whole_scope_vs_baseline.py`, `af_unix_bound.py`, and #2360's files in `dl2360/`). Read
    them read-only.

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

## Since the freeze (2026-10-26, after `6a098df8`)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Cite none of the PRs below as merged: none is.

- **The owner's `tmp/` rulings are being carried out**, each by one signed commit on an open PR, and none has merged:
  - juniper-ml#2360: `02e46ae0` adds the rulings to its convention doc (§1, §4.7 items 2 and 3, a new §4.8, §6
    Retention, §9, §10), `AGENTS.md`, `docs/REFERENCE.md`, `docs/DEVELOPER_CHEATSHEET_JUNIPER-ML.md`,
    `juniper-doc-tools/README.md`, `prompts/agent_templates/data/standing_rules.yaml`, `CHANGELOG.md` and
    `util/ad-hoc/2026-10-26_tmp_literal_sweep.py`; a second, `8563b535`, corrects its §4.7 item 5 to "at most 75
    characters". Neither touched `util/tmp_path_literal_check.py`, its baseline or its test. GitHub now reports #2360's
    merge state as DIRTY, a conflict with `main` it must resolve before it merges.
  - The ten sibling PRs (juniper-canopy#774, juniper-recurrence#225, juniper-deploy#263, juniper-k8s#14,
    juniper-slacker#1, juniper-data#494, juniper-data-client#244, juniper-cascor#728, juniper-cascor-client#187,
    juniper-cascor-worker#217) each gained one: `--exclude tmp` wherever the doc-link checker runs, `tmp/` in each
    Docker build context's `.dockerignore`, and the rulings in `AGENTS.md`.
  - The parent `Juniper/AGENTS.md` and `~/.claude/CLAUDE.md` (outside both repositories) carry the rulings and the
    retention rule.
- **Merge approval.** The owner granted merge approval for Phase 16's PR, and, once each is green, for the eleven
  `/tmp` PRs, juniper-ml#2360 last, after Phase 16 lands and #2360's baseline is regenerated. So Phase 16 is to land
  before #2360 (h1025's G-TMP step, the order in which #2360 has not merged).
- **The live servers** are unchanged: all seven still listen with their guarded pids, and the trio and the legs still
  log under `/tmp/juniper-e2e`.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round11/<your lane>/`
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
