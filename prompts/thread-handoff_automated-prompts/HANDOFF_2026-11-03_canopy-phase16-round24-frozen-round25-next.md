# HANDOFF 2026-11-03 — P2 canopy Lane A (the Linux host): Phase 16's round 24 applied and frozen (`c356c26c`); round 25 next (round 24's pass changed owed actions), then its pass, then land Phase 16, then #2360 last

> **SUPERSEDED** by `HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md` (h1025), which
> lands with Phase 16's PR and supersedes it once that PR merges; h1025's Supersedes line names this file. Session
> `6134092a-8ace-4e77-937f-2f0b23c982ca` ran round 25 from this file on 2026-11-04, and session
> `efa7ae40-de20-403d-994a-314f60fc42b2` wrote and froze its pass
> (`util/ad-hoc/2026-11-04_phase16_ledger_round25_corrections.py`; round 25's record, in Phase 16's Consensus record
> of `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`). Its "about 20:50Z" is its file's time,
> 20:42:57Z, and its line numbers are `c356c26c`'s. Its `main`, `6201f94b` in its facts at the freeze, its
> verification comment and its Git state, became `b22126a4` on 2026-11-04 (juniper-ml#2399 to #2401, 00:23:35Z to
> 02:00:23Z) and has moved since, and #2360's head became `0b256139`, committed at 01:26:01Z (round 25's record). Its
> canopy, cascor and data heads at the freeze, `3729b0d6`, `463a3d7c` and `d83ca589`, became `af650373`, `f3dfee8c`
> and `28078558` on 2026-11-04, and its five open PRs were 41 at 14:27Z (round 25's record; round 26, Lane 16P-R26B's
> NIT 4). The "who pulls primaries under any later freeze" of its The Overtoad questions had been ruled in part on
> 2026-11-01 at 19:11:15Z, before it was written, in an answer to session `ff40b833`'s AskUserQuestion: guarded
> session pulls for the four primaries `JuniperCascor1`'s editable installs point at, who pulls the canopy primary
> left open (the parent's O13; round 25, Lane 16P-R25B's MAJOR 1; round 26, Lane 16P-R26B's MINOR 3). Its "twenty"
> for h1025's Supersedes line became twenty-one in round 25's pass, and its G5 account, which "stays 93 unless lane
> `o` needs an edit", became 95 by two rewrites in round 25's lanes `a` and `b` (round 25's record; round 26, Lane
> 16P-R26A's NIT 2). Its merge approval was granted again on 2026-11-04, in both sessions that ran round 25 and its
> pass.

**Written**: 2026-11-03 about 20:50Z by session `df17bdd3-5136-4645-be79-8e92e2e56dd6`, in juniper-ml worktree
`.claude/worktrees/distributed-giggling-clarke` on the Linux host. The session began at 14:26:41Z in the juniper-ml
primary, took its task at 20:11:19Z from `HANDOFF_2026-11-03_canopy-phase16-round24-reports-in-pass-next.md`
("r24rp"), wrote and froze round 24's pass, and wrote this at a phase boundary.
**Scope**: as its predecessor's: Phase 16's consensus rounds, its landing, and juniper-ml#2360.
**Merge approval**: the Overtoad granted it in this session's task prompt ("merge approval granted", 2026-11-03), for
Phase 16's PR and #2360. It does not carry across sessions: confirm with the Overtoad before the first merge.

## Goal statement (paste as the new thread's first prompt)

Continue P2 Lane A on the Linux host: run round 25 on `c356c26c` (round 24's pass changed owed actions), write and
freeze its pass, and run more rounds until one changes no number, disposition or owed action; then land Phase 16, then
juniper-ml#2360 last. Start from
`prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-03_canopy-phase16-round24-frozen-round25-next.md`
(untracked in the worktree below). Read it in full. Then read round 24's record (the last entry of the Phase 16
Consensus record in `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`) and the Round 24 section of
`reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`. When landing is next, read h1025's Remaining step
1 (`HANDOFF_2026-10-25_canopy-phase16-linux-host-checks-recorded-items-35-37-next.md`).

Work in `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke` on branch
`docs/canopy-e2e-phase16`. First check with `ListAgents` that no live session is working there. Run the verification
commands first. **No file is ever written under `/tmp`.** Scratch: `tmp/phase16-round25/` (`o/`, `orch/`).

1. **Round 25's briefs**, from round 24's (`reports/e2e-canopy-2026-09-02/drafts/lane16PR24_common_brief.md` and
   `lane16PR24{A,B}_phase16_port_brief.md`), built by a copy of `tmp/phase16-round24/o/r24_build_common_brief.py`
   (`tmp/phase16-round25/o/r25_build_common_brief.py`, its EDITS replaced by round 25's) from new
   `orch/r25_common_{head,since}.md`, made from `tmp/phase16-round24/orch/r24_common_{head,since}.md`. Re-probe all
   four `main`s, the open PRs, #2360, the reflogs and the legs right before the launch.
   - **The head:** the target `c356c26c` and what round 24's freeze message lists: the pass (24 substitutions in 8
     files), r24rp bannered, 31 probes, lane `o`'s 19 scripts, the report archive and three briefs.
   - **Lane 16P-R25A:** replay and re-derivation of round 24's generated pass. That covers its builder (a comment-only
     change; T5 shows the code parses to round 23's), its test, template, wrapped texts, record, archive section,
     probes, lane `o` and the banner.
   - **Lane 16P-R25B:** adversarial on round 24's changes. The demo copies' records, now a class ("and any later record
     that names them"). A restarted leg's copy, named by its start time. The restart recipe's `test -e` step first.
     Item 35's badge, cascor's 300 s block on `127.0.0.1` and the WS-origin remedy. The new bar on the trio's ports.
     O13's citers and its 103 and 104 s. Round 23's corrected record. The three banners, round 24's record and the
     landing.
   - Launch two `general-purpose` agents in one message, each prompted with its brief's full text. Archive the reports
     and probes with copies of `o/r24_archive_reports.py` and `o/r24_archive_lanes.py`, taking each lane's excludes
     from its report's Housekeeping. Then run the CodeQL fixer, G5/G-TMP, `detect-private-key` and the marker scan.
2. **Round 25's pass**, `util/ad-hoc/<local date>_phase16_ledger_round25_corrections.py`, anchored on `c356c26c`, built
   as round 24's was.
   - **Tools:** copy `tmp/phase16-round24/o/r24_*.py` to `tmp/phase16-round25/o/` as `r25_*` and repoint them (`sed`
     on `phase16-round24` and `\br24_`, then fix each docstring's round words). In `r25_build_pass.py` that means
     `PASS`, `FILES` (only the constants the spec uses), `SOURCES` and the `R25_*` names.
   - **Sources:** `orch/r25_src_*.txt`, `r25_record_src.txt`, `r25_archive_src.txt` and the template parts. The Round
     25 archive section rides on an EXACT block over the archive record's last two lines, `{{+ R25_ARCHIVE}}`.
   - **Every trial runs the FULL build** (`r25_build_pass.py`, with `--check`).
   - **Owed besides the findings:** the facts since the freeze; this file, bannered outside the pass (`cp -p` it into
     `orch/` first); h1025's Supersedes line to "twenty", its recipe ("round 24 from that file too, its pass from" r24rp
     is there; add round 25 from this file and its pass's handoff), its Changed list and the PR body draft's Files (line
     41 now) naming this file. The G5 account stays 93 unless lane `o` needs an edit.
   - **Measure before the final build.** The PR's paths are `git diff --cached --name-only f694a450` after staging
     every new file. The link-check count is `juniper-check-doc-links` with the hook's arguments and `--exclude tmp`.
     Neither depends on the pass's text, so measure them unapplied, build, then apply.
   - **Gates** on the final regeneration only, as listed in round 24's freeze message (`git log -1 c356c26c`). End with
     the citation sweep (`r25_para_sweep.py` over `tmp/phase16-round24/orch/r24_living5.txt`). Freeze with
     `git -c commit.gpgsign=false commit -F <file>`.
   - If a gate forces a source change: `git checkout c356c26c --` the pass's files, rebuild, reapply, and rerun every
     gate.
3. **If round 25 changes no number, disposition or owed action**, no round 26 follows: land Phase 16 by h1025's
   Remaining step 1, **then #2360 last** by its G-TMP step. Add no driver default before the Overtoad rules on the menu.
4. **Then** update the auto-memory arc entry and message turing.

## Completed (this session)

- **Round 24's pass**, `util/ad-hoc/2026-11-03_phase16_ledger_round24_corrections.py`: 24 substitutions in 8 files:
  - h1025 7, the ledger 10 and the parent 2;
  - one each in the PR body draft, `probe_archive_runs.md`, and the banners of the round-21 and round-23 reports-in
    handoffs and of `HANDOFF_2026-11-03_canopy-phase16-round23-sources-written-build-next.md` (h1103).
- **Frozen** as `c356c26c` (2026-11-03 20:40:57Z, local, unsigned, 64 files). Every gate passed on the final
  regeneration:
  - 1,278 PR paths, the link check on 1,731 files, G5 on 3,189 files and the prescreen on 1,067 `.py` paths;
  - the replay on `da8a682d`'s 8 files is exact, and a second run refuses.
- **Taken:** every MINOR; Lane 16P-R24A's NITs 1, 3 and 4; and Lane 16P-R24B's NITs 1 to 7 and 9 to 11.
  - Both lanes' MINOR 1 was taken as a class, so each later record no longer stales the list.
  - Lane 16P-R24B's NIT 8 was recorded, not changed: O13 covers the dates a trio primary was pulled. The record lists
    the other pulls.
- **Recorded, not changed:** Lane 16P-R24A's NITs 2, 5 and 6, and the banners' `main` chains, which stop at
  `ab5eda6d`.
- **Tools:** the builder's attribution is fixed (code unchanged). Its test `r24_test_builder.py` asserts round 22's
  control (5 tests, PASS).
- **Outside the pass:** r24rp bannered. Lane `o`'s 19 scripts are archived as
  `util/ad-hoc/2026-11-03_phase16_r24_o_*.py`: G5, G-TMP and the prescreen are clean, and all compile.

## Key context and traps

- **Facts at the freeze:** juniper-ml `main` is `6201f94b` (#2396, 15:13:38Z); canopy `3729b0d6`, cascor `463a3d7c`,
  data `d83ca589`. The open PRs are #2401, #2400, #2399, #2360 and #2271 (66 paths by PR, 64 distinct). #2360 is OPEN,
  DIRTY and armed at `96c54b9f`, conflicting in `ci.yml`, `CHANGELOG.md` and `docs/REFERENCE.md`.
- **The juniper-ml primary is on `main` now.** It was checked out at 19:59:52Z and pulled at 19:59:53Z by no recorded
  actor, while this session sat idle.
- **Records lists:** write any "records of X" as a class, or the next round's own record makes the list stale.
- **Line numbers:** date every line number new text cites. The sweep caught this session's record citing `:468` and
  `:15828` undated.
- **Rewrap size:** the parent's 103/104 s window rewraps 27 lines (`:557-583`), and item 29's 32. That is the rule
  working on long paragraphs, not a defect.
- **PR body draft:** line 40 was split so that no line passes 512 characters. Its Files now end on line 41.
- **Transcripts:** each session's are under its start slug,
  `~/.claude/projects/-home-pcalnon-Development-python-Juniper-juniper-ml/<session>.jsonl`, and its lanes' under
  `<session>/subagents/`.
- **Shell:** `cd` to a sibling resets this shell to the primary, so use `git -C` or absolute paths.
- **MEMORY.md** is about 21.1 KB. Retire entries; never strip hooks.

## The Overtoad questions still open

- **O13**, answered in part by the stop. Still open: whether and when the trio is restarted; who made the pulls
  (2026-10-26, 2026-10-29, 2026-10-30; round 24's record lists those of no trio primary); who pulls primaries under any
  later freeze; and the four legs' leave.
- **The menu** for the 14 undated drivers' defaults (h1025's G-TMP step).

## Verification commands

```bash
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/distributed-giggling-clarke
git log --oneline -1                     # c356c26c
git status --short                       # ?? this file only
python3 -B util/ad-hoc/e2e_finding_triage.py | tail -7   # 86 / 64 / 1 / 2 / 19
gh pr view 2360 --repo pcalnon/juniper-ml --json state,mergeStateStatus,headRefOid --jq '{state,mergeStateStatus,headRefOid}'
gh api repos/pcalnon/juniper-ml/commits/main --jq .sha   # 6201f94b… at writing
ss -ltnpH | grep -E ':(8051|8052|8053|8058|8059|8101|8202) '   # the four legs only
ls -A ~/.local/state/juniper-experiments/e2e-trio-2026-09-22/   # empty
```

## Git state

- **Branch** `docs/canopy-e2e-phase16` is at `c356c26c`: local and unsigned, with no remote branch and no PR. Nothing
  is staged; this file is untracked.
- **Elsewhere:** juniper-ml `main` is `6201f94b`; #2360 is at `96c54b9f` (OPEN, DIRTY, armed).

## Changed by this session

- **In the freeze `c356c26c`:**
  - the pass and its edits to `notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md`, h1025,
    `HANDOFF_2026-10-03_canopy-consolidated.md`, `reports/e2e-canopy-2026-09-02/drafts/phase16_pr_body_draft.md`,
    `reports/e2e-canopy-2026-09-02/phase16-port/probe_archive_runs.md`,
    `HANDOFF_2026-10-30_canopy-phase16-round21-reports-in-pass-next.md`,
    `HANDOFF_2026-11-01_canopy-phase16-round23-reports-in-pass-next.md` and h1103;
  - r24rp (new, bannered);
  - `util/ad-hoc/2026-11-03_phase16_r24_o_*.py` (19);
  - round 24's 35 files staged by its predecessor (31 probes, the report archive and three briefs).
- **New, untracked:** this file.
- **Outside the repo:** auto-memory: `project_canopy_e2e_validation_arc_2026-08-08.md` (a status block) and its
  `MEMORY.md` line.
- **Scratch**, kept under the retention ruling: `tmp/phase16-round24/` (`o/`, `orch/`, `replay/`, `pyc/`, `blobs/`,
  the lanes' directories).
