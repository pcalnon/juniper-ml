# Phase 16 (the port) — common brief for every validator lane, round 4

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Another lane reviews the same artifact from another entry point, and you will
not see its work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`45f3281f`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent is round 3's freeze **`5b6fdb57`**, then round 2's **`486e05ba`**, then
  round 1's **`3050eaec`**, whose parent, `f694a450`, was `origin/main` when the branch was cut.
- **Read git objects only.** Use `git show 45f3281f:<path>`, and `git diff 5b6fdb57 45f3281f -- <path>` for round 3's
  changes. Never read the working tree: it may change while you work.
- **What Phase 16 is.** It is Phase 16 of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the
  "ledger"): the port of the Linux host's 2026-10-10 live checks on canopy#731's merge `25c5c887`. Those checks were
  recorded in a local "Phase 12" that never landed. Read Phase 16's Summary, "Who, and from what" and its Consensus
  record first.
- **What rounds 1 to 3 found.** Their lanes' reports, verbatim, are in
  `reports/e2e-canopy-2026-09-02/consensus/2026-10-24_validator_reports_phase16_port_round1.md`,
  `…/2026-10-25_validator_reports_phase16_port_round2.md` and `…/2026-10-25_validator_reports_phase16_port_round3.md`
  (all in the freeze).
- **What round 3 changed** (`git diff 5b6fdb57 45f3281f`):
  - **The pass.** `util/ad-hoc/2026-10-25_phase16_ledger_round3_corrections.py` makes 42 exact substitutions in 7
    files and one glob substitution in 51:
    - the ledger (21), the new Linux-host handoff (11), the 2026-10-21 handoff (2), the parent handoff (3, among them
      three rows in its § Context A6 table and its O2), the INDEX handoff (1), the port README (3) and round 1's
      `util/ad-hoc/2026-10-24_phase16_r1_a_probes_p02_port_source_check.py` (1); the handoffs are under
      `prompts/thread-handoff_automated-prompts/`;
    - the archive date in the headers of round 2's 51 probes, `util/ad-hoc/2026-10-24_phase16_r2_*.py`.
  - **The tools, changed outside the pass:**
    - the CodeQL fixer, `util/ad-hoc/2026-10-24_phase16_probes_codeql_fixes.py`: it refuses an iterated `open()`
      with an attribute or subscript on the call, names the line each import was dropped from, accepts any
      `2026-10-2x_` date prefix, and has a `--self-test`;
    - the G5 rewrite's and the relocator's docstrings.
  - **New records:** `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`, and the round-3 report
    archive and briefs.
  - **Probes.** Round 3's 40 (`util/ad-hoc/2026-10-25_phase16_r3_{a,b}_*.py`, 26 and 14) are new.

## Sources you may read

- **The 2026-10-10 text** at its round-10 freeze `a0c731e2`, a local commit on branch
  `provenance/canopy-e2e-phase12-local-2026-10-10`. The freeze also holds the excerpt the port used:
  `reports/e2e-canopy-2026-09-02/phase16-port/port_source_2026-10-10_text.md`.
- **The evidence:** `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, and the archived readers in `util/ad-hoc/`.
  Many readers import siblings from their own directory, so copy what a reader imports into your scratch directory
  under the same names.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`. Read it ONLY with
  `git -C … show <rev>:<path>`, `… diff …`, `… log …` or `… tag --contains …`. Never check out, fetch, pull or write
  there. The revisions are `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`), `afed03f0`
  (canopy `main` at the port), `fbf01dff` (canopy#760), `aeeaf29b` (canopy#761), and tags `v0.5.0` to `v0.9.0`.
- **GitHub, read-only:** `gh pr view` and `gh api` GETs. Create, comment on and edit nothing.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/537acbf9-3e35-4f0c-987e-c0012459ad15/scratchpad/<your lane>/`
  (create it). Set `TMPDIR` to it with a literal path in each command. Your probe scripts go there; the orchestrator
  archives them afterwards. Edit no file in either repository. List, in your Housekeeping, every directory of yours
  that holds extractions, copies or reconstructions rather than your own probes.
- **No services.** Start, stop or contact no service. Never touch ports 8051, 8101 or 8202 (a live trio) or 8052,
  8053, 8058 or 8059 (verify legs).
- **No secrets and no personal data.**
  - Never print environment values, tokens, keys or secrets, and never print an email address. If you meet one, say
    "an email address" and give the file. Commit objects carry one in their author lines, so do not print commit
    headers.
  - Send nothing from this host to any external site, and put no personal data in any request.
- **The shell guard.** This environment judges each command by its form. It has refused some compound git commands
  (others ran), git inside `python -c` or `$(…)`, heredocs that mention git, and `sed`/`awk`/`xargs` driven by
  variables or by a range computed at runtime. Run plain git commands that redirect to files, then analyse those files
  with Python scripts saved in your scratch directory. If a command is refused, split it; do not evade the guard.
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
- **A final section headed exactly `## Housekeeping`:** the scripts you wrote (full paths), the directories to leave
  out of any archive, what you could not check and why, and any command the shell guard refused.
