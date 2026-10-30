# Phase 16 (the port) — common brief for every validator lane, round 17

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`a2c5572e`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 16's input **`cb1186d2`**, then `216b4985`, `c5bb0300`, `cc2bd0ba`,
  `4dcd0cd7`, `6a098df8`, `0f552d03`, `76d5f2c7`, `33d3605e`, `9c285e55`, `78e5fd8f`, `11966d19`, `45f3281f`,
  `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show a2c5572e:<path>`, and `git diff cb1186d2 a2c5572e -- <path>` for round 16's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first; round 16's record is its last entry.
- **What rounds 1 to 16 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md`,
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8,9,10,11}.md`,
  `…/2026-10-27_validator_reports_phase16_port_round12.md`,
  `…/2026-10-28_validator_reports_phase16_port_round{13,14,15}.md` and
  `…/2026-10-29_validator_reports_phase16_port_round16.md` (all in the freeze).
- **What round 16 changed** (`git diff cb1186d2 a2c5572e`, 30 paths):
  - **The pass.** `util/ad-hoc/2026-10-29_phase16_ledger_round16_corrections.py` makes 21 exact substitutions in 6
    files: the ledger (5), h1025 (7), `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (6), and one
    each in the parent (`HANDOFF_2026-10-03_canopy-consolidated.md`), the round-14 handoff's banner and Phase 16's PR
    body draft. It was generated, not hand-written, by round 15's archived generator
    (`util/ad-hoc/2026-10-28_phase16_r15_o_gen_pass_r15.py`) from a spec (`tmp/phase16-round16/orch/r16_spec.txt`)
    and a template (`tmp/phase16-round16/orch/pass_r16_template.py.txt`), which
    `util/ad-hoc/2026-10-29_phase16_r16_o_r16_build_template.py` assembles from `template_{head,mid,tail}.txt` in the
    same directory, with the record's figures as its arguments. Round 16's record (the last entry of the Consensus
    record) lists what each substitution answers: among them #2360's figures read from its regeneration's
    `baseline: wrote` line and the written baseline's `files` map, never from the check's `summary:` line; the
    re-arm's commands (`gh pr merge 2360 --disable-auto`, then `--auto --squash --body-file`; by GraphQL,
    `mergeMethod: SQUASH` with `commitBody`), and the owner asked again if `main` moves after a re-arm; never
    `e2e_p1wave_redrive.py --step f008` against the trio; the owner's menu with O13 (four options), and the ruling
    recorded in a follow-up issue once #2360 has merged; "add none of them" bounded to before the stack's next
    relaunch; the kill rule's exception carrying its two pid stops; canopy `main` at `7fb3a159`.
  - **Outside the pass:** the CodeQL fixer's docstring, `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`, which
    now names the layouts its `empty-except` rule refuses (self-test 22 of 22); round 16's 13 archived lane probes
    (`util/ad-hoc/2026-10-29_phase16_r16_{a,b}_*.py`, 10 and 3) and the orchestrator's four scripts
    (`…_r16_o_*.py`); the round-15 handoff, `HANDOFF_2026-10-28_canopy-phase16-round15-frozen-round16-next.md`, new to
    the tree with a SUPERSEDED banner; round 16's report archive and briefs.
  - Round 16's sources are in this worktree's gitignored `tmp/phase16-round16/`: the lanes' directories
    `lane16PR16{A,B}/`, the blob listings (`blobs/`, 27), the archive runs' outputs (`r16_archive_{dryrun,run}.txt`,
    `r16_excluded_by_content.txt`, `r16_unrecognised_by_blob.txt`, the orchestrator's own archives'
    `o/r16_archive_{dryrun,run}.txt`, and the first, discarded run's outputs in `first_label/`), pre-commit's output
    (`r16_precommit.txt`), the separate link check (`r16_linkcheck.txt`), the PR's path list (`r16_pr_paths.txt`) and
    its `.py` paths (`r16_pr_py.txt`), the email and secret scan (`r16_email_secret_scan.txt`), the word diff
    (`r16_word_diff.txt`), the freeze message (`r16_freeze_msg.txt`) and the freeze diffs (`r16_pass_diff.txt`, all
    30 paths; `r16_md_diff.txt`, the Markdown files). In `orch/` are the spec, the template's three parts and the
    assembled template, the common brief's head and "Since the freeze" (`r16_common_head.md`,
    `r16_common_since.md`), copies of two drivers at `c5350c98` (`p1wave_c535.py`, `legrestart_c535.bash`), listings
    of `c5350c98` and `c77b7be5` (`ls_c5350c98.txt`, `ls_c77b7be5.txt`) and `lanes_as_r14/`, links that let round
    14's unrecognised-file classifier read round 16's lanes. The orchestrator's four scripts, as run, are in `o/`.
    Rounds 14 and 15's sources remain in `tmp/phase16-round14/` and `tmp/phase16-round15/`. Read them read-only.
- **The handoff this round runs from**,
  `prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_canopy-phase16-round16-frozen-round17-next.md`, is
  untracked in the worktree and not in the freeze; it lands with round 17's freeze, with a SUPERSEDED banner. You may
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
    `987ce3c1` (from 2026-10-28 12:42:02Z), `86e831f8` (from 2026-10-28 20:56:50Z, canopy#770) and `7fb3a159`
    (canopy `main` from 2026-10-29 19:41:23Z, canopy#766, and the canopy primary's head from 20:48:20Z), all held
    locally;
  - `c7846b4e` (canopy#776), `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
  - Read anything not held locally with `gh api` GETs.
- **juniper-cascor and juniper-data**, the primaries at `/home/pcalnon/Development/python/Juniper/juniper-cascor`
  and `…/juniper-data`. Read them ONLY with `git -C … log` (including `log -g`), `… rev-parse …`,
  `… diff --stat …` and `… show <rev>:<path>`. Never check out, fetch, pull or write there.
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

## Since the freeze (after `a2c5572e`; observed at 23:03Z on 2026-10-29, when this round launched)

These facts are not in the artifact. Judge whether any of them makes a statement or an owed action in it false, and
give exact replacement text. Re-check each with `gh` GETs or read-only git before you rely on it, and cite a PR as
merged only where GitHub says it is.

- **#2360 is still DIRTY.** At launch `gh pr view 2360` reads OPEN, `mergeStateStatus` DIRTY, `mergeable` CONFLICTING,
  head still `96c54b9f`, its auto-merge (squash) armed since 2026-10-27 19:19:55Z. `git merge-tree --write-tree
  --name-only 96c54b9f origin/main` still conflicts in `.github/workflows/ci.yml`, `AGENTS.md` and `docs/REFERENCE.md`.
- **`main` has moved.** It is now `110d5e40` (#2386, merged 2026-10-29 22:07:03Z), after `86e6d6d1` (#2385, 21:07:42Z):
  68 commits and 253 paths since `f694a450` (`git diff --name-only f694a450 origin/main`), none of them among the
  branch's 911 (`git diff --name-only f694a450 a2c5572e`). The two new commits touch five paths: two notes
  (`notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`,
  `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md`), one handoff
  (`prompts/thread-handoff_automated-prompts/HANDOFF_2026-10-29_recurrence-equities-mnist-schema-probe-canopy-778-parent-agents-cascor-0-13-0.md`)
  and two scripts (`util/ad-hoc/2026-10-29_consolidated_plan_v1_15_8_cascor_primary_carries_731.py`,
  `util/ad-hoc/2026-10-29_probe_mnist_schema_without_mnist_extra.py`), neither of which holds a system temp-directory
  path. Its check runs on `110d5e40` read 19 success and 5 skipped.
- **Open PRs.** Besides #2360, juniper-ml has one open PR, #2271 (`settings.local.json` only). No PR has been opened
  from `docs/canopy-e2e-phase16`, and none for Phase 17.
- **canopy.** `main` is still `7fb3a159` (canopy#766), and is now held locally (next bullet). canopy#778, an issue
  opened 2026-10-29 20:36:53Z ("Declare mnist's parameters: the restart modal's Noise is silently dropped, and the
  schema captures without juniper-data's [mnist] extra"), and canopy#779, a PR opened 22:55:55Z that touches
  `.github/workflows/ci.yml`, `CHANGELOG.md`, `util/memory_budget_check.py` and two tests, are open. canopy#776 is still
  merged at `c7846b4e`.
- **The three primaries were fast-forwarded under the running trio.** The canopy primary moved from `da08414f` to
  `7fb3a159` at 2026-10-29 20:48:20Z (13 files under `src/` changed, among them `src/frontend/dashboard_manager.py`
  and `src/backend/service_backend.py`; canopy#776 and canopy#777 are among the commits), the cascor primary from
  `5b7d10dc` to `e8e8bf4d` at 20:48:58Z (7 files under `src/`), and the data primary from `97c5aeb8` to `95ce8190` at
  20:49:35Z, each recorded as `pull origin: Fast-forward` in that checkout's reflog
  (`git -C <checkout> log -g -2 --date=iso-strict --format='%h %gd %gs'`). juniper-ml#2386 records the cascor move in
  `notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md` on `main` ("The pull landed while a
  stack on `:8202` runs from that `src/`, and its actor is unrecorded. O13 governs a pull of the trio's primaries (§4
  Wave 1), so whether it was intended is the owner's to say."). The trio's canopy (pid 2858037, working directory the
  canopy primary's `src/`) and cascor (pid 2857489, working directory the cascor primary's `src/`) were started on
  2026-09-22 and have not restarted; the data service's working directory is `/tmp/juniper-e2e`.
- **Merge approval** was granted again on 2026-10-29, in the session running this round. The order the artifact
  states stands: Phase 16 first, #2360 last.
- **The live servers** are otherwise unchanged: all seven still listen with their guarded pids (checked at launch),
  and the trio and the legs still log under `/tmp/juniper-e2e`. The demo legs' 2026-10-10 logs have not yet been
  copied.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round17/<your lane>/`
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
