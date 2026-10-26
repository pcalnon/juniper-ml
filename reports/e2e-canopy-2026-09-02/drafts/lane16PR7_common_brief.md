# Phase 16 (the port) — common brief for every validator lane, round 7

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`9c285e55`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 6's input **`78e5fd8f`**, then `11966d19`, `45f3281f`, `5b6fdb57`,
  `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 9c285e55:<path>`, and `git diff 78e5fd8f 9c285e55 -- <path>` for round 6's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 6 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md` and
  `…/2026-10-26_validator_reports_phase16_port_round6.md` (all in the freeze).
- **What round 6 changed** (`git diff 78e5fd8f 9c285e55`):
  - **The pass.** `util/ad-hoc/2026-10-26_phase16_ledger_round6_corrections.py` makes 30 exact substitutions in 5
    files:
    - the ledger (8: round 4's record twice, round 5's record three times, round 6's record, item 29's trio and
      reaper sentence, and item 29's `docs/canopy-e2e-phase12` bullet);
    - the new Linux-host handoff (10: its Supersedes line, goal statement, next-round recipe, compare-API cap, message
      to turing, O2's range, the trio's, the reaper's and the data venv's bullets, canopy's `main`, and its Changed
      list twice);
    - the parent handoff (6: a new paragraph of turing's holders in § Context A6, the `gc` note three times, A9 and
      O13);
    - Phase 16's PR body draft (5);
    - `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (1: round 6's run).
  - The handoffs are under `prompts/thread-handoff_automated-prompts/`.
  - **Outside the pass:**
    - `reports/e2e-canopy-2026-09-02/phase16-port/turing_messages_2026-10-25.md` (new): the 2026-10-25 freeze-check
      exchange with turing's session, copied from the session transcript that sent and received it;
    - round 6's 25 archived probes, `util/ad-hoc/2026-10-26_phase16_r6_{a,b}_*.py` (17 and 8), two of them edited by
      the CodeQL fixer;
    - the round-6 handoff, `HANDOFF_2026-10-25_canopy-phase16-round6-next.md` (new to the tree), with a SUPERSEDED
      banner;
    - the round-6 report archive and briefs.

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
  `… rev-list …`, `… rev-parse …`, `… worktree list`, `… config --get-regexp …` or `… tag --contains …`, and its
  `.git/logs/` files by reading them. Never check out, fetch, pull or write there. The revisions are:
  - `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0` (canopy `main` at the
    port) and `da08414f` (canopy `main` since canopy#764);
  - `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
- **The process table, read-only and narrowly:** `ss -ltnpH` for the ports below, `ps -o pid=,ppid=,lstart= -p <pid>`,
  `readlink /proc/<pid>/cwd`, `/proc/<pid>/status`, and whether `/proc/<pid>/cmdline` matches a pattern. Print
  booleans, pids, times and working directories, never a command line. For the four legs only, you may read two
  variables from `/proc/<pid>/environ`, `JUNIPER_CANOPY_JUNIPER_DATA_URL` and `JUNIPER_CANOPY_DEMO_MODE`; print no other.
- **`/tmp/juniper-e2e`**, read-only: `test -e`, `ls`, `stat` and `find … | wc -l`. Write nothing there.
- **The turing record's source**, the Linux-host session transcript
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15.jsonl`.
  Read it ONLY with a script of your own that prints the two messages the record archives, with their timestamps,
  and nothing else. Never print, copy or summarise any other part of it.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad/<your lane>/`
  (create it).
  - Set `TMPDIR` to it with a literal path in each command.
  - Your probe scripts go there; the orchestrator archives them afterwards.
  - Edit no file in either repository, and create, move or delete no ref.
  - In your Housekeeping, list every directory of yours that holds extractions, copies, reconstructions or
    deliberate controls rather than your own probes.
- **No services.** Start, stop, signal or contact no service. Never touch ports 8051, 8101 or 8202 (a live trio) or
  8052, 8053, 8058 or 8059 (verify legs), and write nothing under `/tmp/juniper-e2e/`. Run no reaper, not even with
  `--dry-run`, and no skill or script that reaps.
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
  a file and line, or the command and its output.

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
