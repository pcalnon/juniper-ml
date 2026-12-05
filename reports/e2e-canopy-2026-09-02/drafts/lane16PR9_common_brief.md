# Phase 16 (the port) — common brief for every validator lane, round 9

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`76d5f2c7`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 8's input **`33d3605e`**, then `9c285e55`, `78e5fd8f`, `11966d19`,
  `45f3281f`, `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 76d5f2c7:<path>`, and `git diff 33d3605e 76d5f2c7 -- <path>` for round 8's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 8 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md` and
  `…/2026-10-26_validator_reports_phase16_port_round{6,7,8}.md` (all in the freeze).
- **What round 8 changed** (`git diff 33d3605e 76d5f2c7`):
  - **The pass.** `util/ad-hoc/2026-10-26_phase16_ledger_round8_corrections.py` makes 32 exact substitutions in 6
    files:
    - the ledger (10: item 29's canopy removal, guards, `/tmp` writes and reaper rule; item 35's cascor and its
      Environments; round 6's record twice; round 7's record four times; round 8's record);
    - the new Linux-host handoff, h1025 (14: its Supersedes line, the next-round recipe, item 29's canopy removal,
      `agile-napping-popcorn`, this worktree's removal, the legs, the trio, the reaper rule, the data venv, item 35's
      two commits and its cascor, the verification block and its Changed list twice);
    - the parent handoff (3: A2's ledger size, A9 and O13);
    - the round-6 handoff's banner (1), Phase 16's PR body draft (3), and
      `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (1: round 8's run).
  - The handoffs are under `prompts/thread-handoff_automated-prompts/`.
  - **Outside the pass:**
    - the probe archiver, `util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py`: its header says "scratch path", not
      "tmpfs scratch path", from round 8 on, and is unchanged for rounds 1 to 7;
    - a fifth gate helper, new: `util/ad-hoc/2026-10-26_phase16_orchestrator_precommit_files.py`;
    - round 8's 28 archived probes, `util/ad-hoc/2026-10-26_phase16_r8_{a,b}_*.py` (20 and 8): one edited by the
      CodeQL fixer, and six of lane `b`'s rewritten by `util/ad-hoc/2026-10-24_phase16_home_path_literal_rewrite.py`,
      because their scratch path, now under the home directory, failed gate G5;
    - the round-8 report archive, briefs and handoff, the last with a SUPERSEDED banner.
  - Round 8's lanes' sources are in this worktree's gitignored `tmp/phase16-round8/lane16PR8{A,B}/`, with round 8's
    blob listings (`blobs/`), the archive runs' outputs (`r8_archive_{dryrun,run}.txt`) and pre-commit's output
    (`r8_precommit.txt`). Read them read-only.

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
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,
  `readlink /proc/<pid>/cwd`, `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline` matches a pattern. Print
  booleans, pids, times and working directories, never a command line. For the four legs only, you may read two
  variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL` and `JUNIPER_CANOPY_DEMO_MODE`; print no other.
- **`/tmp/juniper-e2e` and the experiment root `~/.local/state/juniper-experiments`**, read-only: `test -e`, `ls`,
  `stat` and `find … | wc -l`; of a pid file, its first line only. Write nothing in either.
- **The turing record's source**, the Linux-host session transcript
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl`.
  Read it ONLY with a script of your own that prints the messages the record archives or names, with their
  timestamps, and nothing else. Never print, copy or summarise any other part of it.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing.
- **The /tmp directive's records**, read-only (next section): the guard files' first lines; the guard script
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/wondrous-sauteeing-horizon/util/ad-hoc/2026-10-26_guard_live_e2e_servers.py`;
  the "Temporary files" bullet of `/home/pcalnon/Development/python/Juniper/AGENTS.md` and the "Temporary Files"
  section of `~/.claude/CLAUDE.md`; and, through a script that prints only those two keys, `env` and
  `hooks.SessionStart` of `~/.claude/settings.json`.

## Since the freeze (2026-10-26, after `76d5f2c7`)

Round 8's pass recorded the owner's `/tmp` directive and the guards: they are in the artifact now, and the bullets
after this list repeat their background. These later facts are not in it. Judge whether any of them makes a statement
or an owed action in the artifact false, and give exact replacement text.

- **The `/tmp` PRs, open and NOT merged; do not cite any as fact.** Each adds `/tmp/` to its repo's `.gitignore` and the
  rule to its `AGENTS.md`: juniper-canopy#774, juniper-recurrence#225, juniper-deploy#263, juniper-k8s#14,
  juniper-slacker#1, juniper-data#494, juniper-data-client#244, juniper-cascor#728, juniper-cascor-client#187 and
  juniper-cascor-worker#217. A juniper-ml PR is still being prepared: it moves `util/isolated_stack.bash`'s and the
  reaper's default run directory to a fixed `<juniper-ml primary>/tmp/juniper-e2e`, keeps the reaper protecting the old
  directory, and adds the gate G-TMP. Read them with `gh pr view` and `gh api` GETs only.
- **Two side effects of a `tmp/` inside a checkout, measured:**
  - a git command run under it finds the enclosing repository, so a test that builds a "not a git repo" directory
    under `tmp_path` fails locally while CI passes; `GIT_CEILING_DIRECTORIES` naming the `tmp/` stops that for any
    directory below it, and the session hook is being extended to export it;
  - `juniper-check-doc-links` walks the directory tree, not the tracked files, so round 8's pre-commit run failed on 55
    broken links, every one in lane scratch under `tmp/phase16-round8/`; with `--exclude tmp` it passed on 1,651
    files. CI checks out fresh and is unaffected.
- **The live servers** are unchanged since round 8's pass recorded them: all seven still listen with the guarded pids,
  and the trio and the legs still log under `/tmp/juniper-e2e`.

Background, as round 8's lanes were briefed:

- **The directive.** The owner wrote that the test servers' files in `/tmp` "are being auto-deleted, so the orphan
  cleanup script could now kill those servers", that this "needs to be corrected", and that "Absolutely NO files
  should ever be written to the /tmp directory": every repo gets a gitignored `tmp/`, all temp files go there, and it
  is "standard practice across all sessions, work arcs, repos, and development environments".
- **Guards written, 2026-10-26 19:26:55Z,** by the guard script above, one pid file per listener, each written only
  after the listener's cwd and interpreter matched the server's launch:
  - `~/.local/state/juniper-experiments/e2e-trio-2026-09-22/juniper-{data,cascor,canopy}.pid` (pids 2856834,
    2857489 and 2858037);
  - `~/.local/state/juniper-experiments/e2e-legs-2026-10-10/canopy-{8052,8058,8053,8059}.pid` (2902773, 2913613,
    2913427 and 2913899).
  - The orchestrator then ran the reaper's dry run, which printed
    `Dry-run summary: 0 would be reaped, 2 kept (live parent), 5 protected (live experiment), 0 skipped.`, with
    PROTECT lines for 2857489, 2902773, 2913427, 2913613 and 2913899. Do not re-run it.
- **Settings, outside both repositories' trees:** `/tmp/` in every `juniper-*` repo's `.git/info/exclude`;
  `~/.claude/settings.json` gained `env.CLAUDE_CODE_TMPDIR` and a SessionStart hook that sets `TMPDIR` to the
  session's repo's primary `tmp/`; and the rule is in the parent `Juniper/AGENTS.md` and `~/.claude/CLAUDE.md`.
- **In flight and NOT merged; do not cite it as fact.** PRs that add `/tmp/` to each repo's `.gitignore`, move
  `util/isolated_stack.bash`'s and the reaper's default run directory from `${TMPDIR:-/tmp}/juniper-e2e` to a fixed
  `<juniper-ml primary>/tmp/juniper-e2e` (the reaper will keep protecting the old directory), and add a gate, G-TMP.
  Phase 16's line citations stay at `f694a450`.
- **What it bears on:**
  - O13: the trio's guard is now written, and its restart is still open;
  - item 29's "Legs" and trio bullets, and its "Nothing may reap until …" bullet;
  - the reaper rule, wherever it is stated;
  - item 35's data-venv note (the venv is still empty);
  - the consolidated parent's O13, and h1025's Remaining step 2;
  - any instruction in the artifact that writes under `/tmp`.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round9/<your lane>/`
  (create it). It is this worktree's gitignored `tmp/`. **Write nothing under `/tmp`**, not even a scratch file: the
  owner forbade it on 2026-10-26 (see "Since the freeze" above).
  - Set `TMPDIR` to it with a literal path in each command.
  - Your probe scripts go there; the orchestrator archives them afterwards.
  - Edit no file in either repository, and create, move or delete no ref.
  - In your Housekeeping, list every directory of yours that holds extractions, copies, reconstructions or
    deliberate controls rather than your own probes.
- **No services.** Start, stop, signal or contact no service. Never touch ports 8051, 8101 or 8202 (a live trio) or
  8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/` or the experiment root. Run no
  reaper, not even with `--dry-run`, and no skill or script that reaps or kills by pattern.
- **No secrets and no personal data.**
  - Never print environment values, tokens, keys or secrets, and never print an email address. If you meet one, say
    "an email address" and give the file. Commit objects carry one in their author lines, so do not print commit
    headers.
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
    directory.
  - If a command is refused, split it; do not evade the guard.
- **Every claim checked against its source.** Re-derive; do not trust the text. For each finding give the evidence:
  a file and line, or the command and its output. Quote a file's bytes, not a comment or a document that describes
  them (round 7's two lanes both misquoted `/usr/lib/tmpfiles.d/tmp.conf`).

## Your final message is your report

- **The opening line:** `VERDICT: SOUND`, `VERDICT: SOUND-WITH-FIXES` or `VERDICT: UNSOUND`.
- **Findings,** most severe first, each classed BLOCKER / MAJOR / MINOR / NIT. Each finding needs:
  1. the claim, quoted, with where it is;
  2. the evidence;
  3. the fix, with exact replacement text wherever you can give it.

  A MAJOR changes a number, a disposition or an owed action. A MINOR is a wrong statement that changes none of
  those. A NIT is wording.
- **What you checked and found correct,** briefly.
- **A final section headed exactly `## Housekeeping`:**
  - the scripts you wrote (full paths);
  - the directories to leave out of any archive;
  - what you could not check, and why;
  - any command the shell guard refused.
