# Phase 16 (the port) — common brief for every validator lane, round 1

You are an independent validator in the consensus procedure of
`notes/JUNIPER_2026-08-30_JUNIPER-ECOSYSTEM_INDEPENDENT-AGENT-CONSENSUS-PROCEDURE.md`, which is in juniper-ml.
Read its §4 and §5 before you start. Other lanes review the same artifact from other entry points, and you will
not see their work. Your job is to find what is wrong, not to agree.

## The artifact

- **Where it is.** The artifact is the frozen local commit **`3050eaec`** in the juniper-ml worktree
  `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke`, on branch
  `docs/canopy-e2e-phase16`. Its parent, **`f694a450`**, is `origin/main`.
- **Read git objects only.** Use `git show 3050eaec:<path>`, and `git diff f694a450 3050eaec -- <path>` for what
  changed. Never read the working tree: it may change while you work.
- **What the artifact is.** It adds **Phase 16** at the end of
  `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md` (the "ledger"). It also makes eight edits
  earlier in that file:
  - **E1:** F-CANOPY-016's header made parseable, as FIXED.
  - **E2:** a new header for F-CANOPY-019, open P1, placed before "### F-CANOPY-005's trigger is broader than the
    timeout race".
  - **E3:** a dated paragraph in F-CANOPY-025's entry.
  - **E4, E5, E6:** "Status 2026-10-23" bullets on F-CANOPY-055, -058 and -068.
  - **E7:** a parenthesis in F-CANOPY-067's entry ("page fetches once every ~27-37 s").
  - **E8:** a dated note under Phase 12's heading.
- **What lands with it.** It lands 289 files restored unchanged from the Linux host's 2026-10-10 work, plus
  `reports/e2e-canopy-2026-09-02/phase16-port/` and `util/ad-hoc/2026-10-23_phase16_canopy_line_relocator.py`.
- **What Phase 16 is.** On 2026-10-10 a session on this host checked canopy#731 live on its merge `25c5c887`
  against its first parent `4f69524b`. It recorded the checks as a local "Phase 12" and reviewed that text through
  ten consensus rounds, but never pushed it. Meanwhile `main` gained its own Phase 12 (2026-10-19, written on
  another host from older evidence) and Phases 13–15. The owner ruled on 2026-10-23 that the 2026-10-10 work be
  ported onto `main` as Phase 16.
  - **The numbering moved.** The 2026-10-10 findings F-CANOPY-069 to -072 are F-CANOPY-070 to -073 in this ledger,
    because `main`'s F-CANOPY-069 is a different finding (Phase 14).
  - **The items moved.** The 2026-10-10 items 28 and 29 are items 35 and 36. Item 37 is new.

## Sources you may read

- **The 2026-10-10 text**, at its round-10 freeze **`a0c731e2`**. That commit is local to this repo, on branch
  `provenance/canopy-e2e-phase12-local-2026-10-10`, whose tip `1c38266a` adds only a handoff. Phase 12 in that
  ledger is the section the port started from; the freeze also carries the excerpt the port used, as
  `reports/e2e-canopy-2026-09-02/phase16-port/port_source_2026-10-10_text.md`.
- **The evidence:** `reports/e2e-canopy-2026-09-02/pacer-merged-live/`, with its README.
- **The archived readers**, in `util/ad-hoc/` at the freeze. Many import sibling files from their own directory,
  so copy every file a reader imports into your scratch directory under its own name, and run them there.
- **juniper-canopy**, at `/home/pcalnon/Development/python/Juniper/juniper-canopy`, read ONLY with
  `git -C /home/pcalnon/Development/python/Juniper/juniper-canopy show <sha>:<path>` or `… diff …` or `… log …`.
  The commits are `25c5c887` (the merge), `4f69524b` (its parent), `bd001153` (tag `v0.9.0`) and `afed03f0`
  (canopy `main` at the port). Never check out, fetch, pull or write in that repo.
- **GitHub, read-only:** `gh pr view` and `gh api` GET requests are allowed. Create nothing, comment nothing and
  edit nothing on GitHub.

## Rules

- **Read-only outside your scratch directory.** Write only under
  `/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/b153cc3a-46db-4512-b6c0-d953d1375d00/scratchpad/<your lane>/`
  (create it, and export `TMPDIR` to it in every shell). Your probe scripts go there; the orchestrator archives them
  into the repo afterwards. Edit no file in either repository.
- **No services.** Start, stop or contact no service. Never touch ports 8051, 8101 or 8202 (a live trio) or 8052,
  8053, 8058 or 8059 (verify legs). Nothing in this review needs a live service.
- **No secrets and no personal data.**
  - Never print environment values, tokens, keys or secrets.
  - Never print an email address: if you meet one, say "an email address" and give the file.
  - Send nothing from this host to any external site, and put no personal data in any request.
- **The shell guard.** This environment refuses some shell forms in this worktree:
  - compound git commands;
  - git inside `python -c` or `$(…)`;
  - heredocs that mention git;
  - `sed`/`awk`/`xargs` driven by variables.

  Run plain git commands that redirect to files in your scratch directory, then analyse the files with Python
  scripts saved there. If a command is refused, split it; do not try to evade the guard.
- **Every claim checked against its source.** Re-derive; do not trust the text. For each finding give the evidence:
  a file and line, the command and its output, or the quote.

## Your final message is your report

- **The opening line:** `VERDICT: SOUND`, `VERDICT: SOUND-WITH-FIXES` or `VERDICT: UNSOUND`.
- **Findings,** most severe first, each classed BLOCKER / MAJOR / MINOR / NIT. Each finding needs:
  1. the claim, quoted, with where it is (section heading plus a nearby phrase, or the edit's name);
  2. the evidence;
  3. the fix, with exact replacement text wherever you can give it.

  A MAJOR changes a number, a disposition or an owed action. A MINOR is a wrong statement that changes none of
  those. A NIT is wording.
- **What you checked and found correct,** briefly, so the orchestrator knows your coverage.
- **A final section headed exactly `## Housekeeping`.** List the scripts you wrote (full paths), anything you could
  not check and why, and any command the shell guard refused.
