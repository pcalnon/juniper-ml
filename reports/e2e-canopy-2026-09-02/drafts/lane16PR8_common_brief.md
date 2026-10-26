# Phase 16 (the port) — common brief for every validator lane, round 8

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`33d3605e`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 7's input **`9c285e55`**, then `78e5fd8f`, `11966d19`, `45f3281f`,
  `5b6fdb57`, `486e05ba` and `3050eaec`, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 33d3605e:<path>`, and `git diff 9c285e55 33d3605e -- <path>` for round 7's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 7 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round{2,3,4,5}.md` and
  `…/2026-10-26_validator_reports_phase16_port_round{6,7}.md` (all in the freeze).
- **What round 7 changed** (`git diff 9c285e55 33d3605e`):
  - **The pass.** `util/ad-hoc/2026-10-26_phase16_ledger_round7_corrections.py` makes 29 exact substitutions in 10
    files:
    - the ledger (7: item 29's canopy removal, legs' guard files and reaper rule; item 35's Environments; round 6's
      record three times; round 5's record once; round 7's record);
    - the new Linux-host handoff (10: the next-round recipe, the turing message's recipient, the canopy removal, the
      legs' guard files twice, the trio's pid-file lines dated, the reaper and data-venv bullets, item 35's two
      commits, and its Changed list twice);
    - the parent handoff (3: the `[VERIFIED]` tag after § Context A6's table, A6's paragraph of turing's holders, and
      O13);
    - h1021's RENUMBERED note, and the round-4 and round-6 handoffs' banners (1 each);
    - Phase 16's PR body draft (3), the turing record (1), the port README's table (1) and
      `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md` (1: round 7's run).
  - The handoffs are under `prompts/thread-handoff_automated-prompts/`.
  - **Outside the pass:**
    - the orchestrator's four gate helpers, new under `util/ad-hoc/`:
      `2026-10-26_phase16_orchestrator_{table_cells,email_secret_scan,excluded_by_content,probe_archive_wrapper}.py`;
    - round 7's 20 archived probes, `util/ad-hoc/2026-10-26_phase16_r7_{a,b}_*.py` (13 and 7), six of them edited by
      the CodeQL fixer;
    - the round-7 report archive and briefs.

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

## Since the freeze: the owner's /tmp directive (2026-10-26, after `33d3605e`)

These facts post-date the artifact. Judge which of Phase 16's statements and owed actions they overtake, and give
exact replacement text. What was true at the freeze stays as dated history; an instruction may no longer tell a
reader to write under `/tmp`.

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
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke/tmp/phase16-round8/<your lane>/`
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
