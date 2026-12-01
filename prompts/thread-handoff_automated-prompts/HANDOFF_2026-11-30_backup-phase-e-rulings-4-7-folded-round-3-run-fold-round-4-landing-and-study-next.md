# Handoff: backup Phase E -- the Overtoad's rulings 4 to 7 folded, round 3 run (1 MAJOR, not yet folded); the fold, round 4 and landing next; the dedicated-user study drafting; two unexplained service restarts

**Date**: 2026-11-30 (UTC; facts read 00:04Z to 01:00Z unless a time is given)
**Session**: 3f8b2469, host yamaguchi, worktree `W` = `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/cosmic-napping-forest`.
**Predecessor, on `main`**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-26_backup-phase-e-runbook-rounds-1-2-folded-step-a-unrun-round-3-landing-and-dialog-next.md`
(juniper-ml#2679). Its limits and traps still hold. **This file's goal list replaces its goals 1 to 5.**

`A` is `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md` (modified in `W`); `D` is
`notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md`; **the runbook** is `W/tmp/phase-e/val-r3/frozen_r3f.md`
(round 3's input, 1,064 lines, sha256 `9b7de0d5…`), to land as `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md`;
**the log** is `W/tmp/phase-e/RUNNING_LOG.txt` (every event with its time; the copy in worktree `reactive-dazzling-muffin` is the
archive of rounds 1 and 2: keep both).

---

## Goal statement

1. **Fold round 3.** Lanes K (changes since round 2) and L (whole document, rulings, `A`) reported 39 findings: K 1 MAJOR,
   9 MINOR, 8 NIT; L 12 MINOR, 9 NIT; no BLOCKER. Their `findings.txt` and `fixes.json` are in `W/tmp/phase-e/val-r3/lane-k/` and
   `lane-l/`; each lane's one-line summary is in the log at 00:5xZ. Apply with
   `util/ad-hoc/2026-11-26_phase_e_runbook_apply_fixes.py --in tmp/phase-e/val-r3/frozen_r3f.md`: K strict first, then L `--lenient`;
   `--target assessment` for fixes to `A` (apply to `W/tmp/phase-e/val-r3/A_r3f.md`, then copy over `W/notes/…`). Read every OVERLAP
   line. Re-run the [A] re-base tool if `A`'s line count changes, then `util/ad-hoc/2026-09-05_markdown_structure_check.py` and
   `util/ad-hoc/2026-11-30_phase_e_british_spelling_hits.py --gb-dict tmp/phase-e/spelling/dictionary_en-GB_to_en-US.txt`.
   - **K-1 (MAJOR)**: §7.3's expected listing omits what D:169 and D:245 record in `Duplicati.empty-2026-09-20`, so its stop fires
     every run. Re-derive from D before taking the lane's fix.
   - **K-10**: F-11's "ownership does not decide it" is refuted: 640 pcalnon-owned volumes sync. Write permission for the
     client's uid decides it.
   - **L-6 = K-7, an owner question**: are ruling 6's two pull requests and ruling 7's P2 items, and does §6 wait for them or
     only for its own design PR? Record it as a new OI (OI-26); do not resolve it by reading.
   - **L-5**: `A`'s new table says "none taken (k)" in the "Against the recommendation?" column. Pick a value the column admits,
     label it, and keep footnote (k).
   - **L-12** is applied already (the spelling tool splits on every non-letter; its fixture now finds 7 of 7).
   - §12 must record round 3 (counts per lane, the MAJOR, what changed) and the pre-launch pass fully (L-11, K-17).
2. **Round 4.** K-1 is a MAJOR, so round 4 is owed after the fold. Two fresh lanes, briefs modelled on
   `W/tmp/phase-e/val-r3/lane-k/BRIEF.txt` and `lane-l/BRIEF.txt` and the rules file `W/tmp/phase-e/val-r3/RULES.txt` (copy to
   `val-r4/`, change the freeze name, hashes and paths). Lane 1 takes `diff -u val-r3/frozen_r3f.md val-r4/frozen_r4.md`; lane 2
   takes the whole document plus `A`'s diff against `origin/main`. Brief them to write `findings.txt` and `fixes.json`, never to
   kill or signal a process, and to keep their final message short (counts plus one line per finding). If round 4 finds a
   BLOCKER or a MAJOR, run round 5. §12 and the Status line must end recording the last round.
3. **Land** in one signed pull request (`util/open_signed_pr.py`, `--add LOCAL:REPOPATH` each file):
   - the runbook at its `notes/` name;
   - `A` from `W/notes/`;
   - `util/ad-hoc/2026-11-26_phase_e_runbook_apply_fixes.py`, `util/ad-hoc/2026-11-26_phase_e_runbook_rebase_a_citations.py` and
     `util/ad-hoc/2026-11-30_phase_e_british_spelling_hits.py`, which `A`'s history rows name;
   - this handoff, unless it has landed on its own first.
   Before the push:
   - pre-commit on the files. The doc-link hook fails on `A`'s three links to the runbook until the runbook is at its `notes/`
     path; every other hook passed on 2026-11-30.
   - The CodeQL prescreen. It predicted 0 alerts on the three scripts on 2026-11-30; re-run it after any edit.
   - The pre-push gitleaks gate (`util/ad-hoc/2026-11-15_pre_push_gate_run.bash`), or `gitleaks dir` with a planted control
     (`tmp/phase-e/gl_scan.bash`).
   Merge with `util/safe_merge.py`, run `python3 -u`. The Overtoad's words in this session, at about 21:35Z on 11-26: "merge
   approval granted for this work arc". If `main` changes `A`, `D` or `RD` before landing, re-check line alignment
   (`tmp/phase-e/val-r3/line_alignment_check.py`) and re-apply `A`'s diff onto `main`'s copy. A whole-file upload of a stale
   `A` reverts `main`.
4. **The dedicated-Dropbox-user study** (ruling 5): drafted. The draft is `W/tmp/phase-e/study/draft_study.md` (513 lines, DRAFT,
   from `W/tmp/phase-e/study/BRIEF.txt`), with `sources.txt` and `probes/` (two ACL and xattr experiments). The drafter's summary is
   in the log at 01:2xZ. Its main finding: a directory without write refuses every delete and rename, but an in-place write
   still succeeds, and nobody knows whether the client writes in place. It lists 16 risks, 22 guardrails and 14 trials; T-1,
   T-3, T-4, T-6, T-8 and T-14 matter most. **A side finding is verified** (stat, read 2026-11-30): `~/.dropbox-dist` and
   its version directory are `pcalnon:duplicati 775`. So a `duplicati`-uid process outside the service's sandbox can replace
   the code pcalnon's client runs (the study's OQ-7). Put it to the Overtoad; do not change it. Validate the draft in its own
   rounds: two fresh lanes, one re-probing every claim and experiment, one attacking the conclusions and the risk table. Then land it as
   `notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md` in its own pull request, and put its
   decision to the Overtoad with OI-26 and the restarts (goal 5) in one dialog, after any time-critical step.
5. **Host, for the Overtoad** (read 2026-11-30):
   - **Step A has still not run**: no drop-in, the idle class, the crontab line still `7 6`, snapshot 1.2.0 (`8fa7bb24`), probe
     1.3.0 (`9baec4ec`).
   - **AC-5.** The 11-26 run ended `Warning` (tag `FileBlockProcessor.FileEntry-PathNotFound`, per K-5), so the 11-26 check read
     `ALERT NOT_SUCCESS`. 11-27 and 11-28 read `OK OK`. Day 3 is the 11-29 20:00 CST check (02:00Z on 11-30). The probe can
     first read `PASS` at 23:30Z on 11-30.
   - **Two stop/start pairs of `duplicati.service`**, neither a crash: 18:25:58 to 18:26:02 CST on 11-28, and 18:52:52 to
     18:53:25 CST on 11-29. The second fell while lanes K and L were running; both lanes report read-only host access only.
     The pcalnon-readable journal shows no `sudo`, polkit, `needrestart` or apt line in either window. The cause is unknown:
     ask the Overtoad. AC-1 restarts at each.
   - **The primary's `main` is `4ee725e0`**: two local commits on `23107664` that `origin/main` lacks, so §2.2's `git pull
     --ff-only` refuses until the Overtoad reconciles them. Their watchdog is still `aa789a22`.
6. **Memory**: `MEMORY.md` is about 21.5 KB, over the 20 KB target; the compaction by retiring entries is still owed.

### What this session did

- **The dialog** (asked 21:42:02Z on 11-26, answered 00:03:37Z on 11-30, 74 h later). Its full text is in
  `W/tmp/phase-e/val-r3/dialog2_rulings_4_to_7.txt`. The answers:
  - OI-18: "Everything else first (Recommended)".
  - OI-24, in the free-text field: "let's dig into option 3 in more detail, with a more detailed description of the associated
    architecture, normal operations, risks, and guardrails."
  - The owner list and polkit rule: "Both (Recommended)".
  - OI-21: "As a P2 item (Recommended)".
- **Moved the work to `W`**: `cp -a` of `R/tmp/phase-e` (identical); `W` fast-forwarded to `8e27da33`. The PR's `A` diff applied
  cleanly on `main`'s respelled `A`.
- **The American-spelling sweep** (#2698, #2703; the Overtoad's ruling of 11-29) changed `A`, `D` and `RD` with no line
  moved. `line_alignment_check.py` found every changed line a pure respelling: `A` 9, `D` 16, `RD` 1.
- **The pre-launch pass**: 37 runbook fixes and 4 `A` fixes, built by `W/tmp/phase-e/val-r3/build_prelaunch_fixes.py` and
  `build_prelaunch_fixes_A.py`. It added rulings 4 to 7 (§1 and every section they reach), §4.7, OI-25, §2's state, hazards 1
  and 6, F-1, F-11 and §0/§2.2's primary head. It fixed four British spellings and one pronoun. In `A`: the 11-29 table,
  footnote (k), the pointer and a history row. Three `[A]` citations were re-based.

### Corrections and traps

- The dialog sat 74 h; the world moved under it (AC-5 broke, a sweep rewrote cited files, the primary diverged). Re-read
  everything after a long dialog before acting on its answers.
- The worktree guard refuses any compound command naming `git` (a `cd … && git …` included): run git alone, or a script file.
- `cd` inside a Bash call persists: return to `W` explicitly.

## Verification commands (start of the next thread)

```bash
date -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/cosmic-napping-forest
git status --short
sha256sum tmp/phase-e/val-r3/frozen_r3f.md notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md
ls -la tmp/phase-e/val-r3/lane-k/findings.txt tmp/phase-e/val-r3/lane-l/findings.txt tmp/phase-e/study/
tail -n 4 /home/pcalnon/.local/state/duplicati/server-watchdog.log | cut -c1-160
systemctl show duplicati.service -p DropInPaths -p IOSchedulingClass -p ActiveEnterTimestamp -p NRestarts --no-pager
```

**Expect**:
- `git status`: `M` on `A`, plus `??` on the three `util/ad-hoc/2026-1*_phase_e_*.py` files and on this handoff.
- The hashes: `9b7de0d5…` (the runbook) and `43c4f5af…` (`A`).
- Both `findings.txt` files present.
- The study's draft once its agent finishes.
- A watchdog line for 11-29 20:00 CST after 02:00Z.
- `ActiveEnterTimestamp` 2026-11-29 18:53:25 CST, unless something restarted the service again.

## Git status at handoff

- `W` is on branch `worktree-cosmic-napping-forest` at `8e27da33` (= `origin/main`). `A` is modified; three `util/ad-hoc/`
  scripts and this handoff are untracked. Nothing is committed or pushed.
- `W/tmp/phase-e/` (ignored) holds everything of rounds 1 to 3, the study's brief and draft, and the dictionary copy. Keep it
  under the retention rule, and copy it out before any `git worktree remove` of `W`. `reactive-dazzling-muffin` and
  `joyful-soaring-pnueli` hold the earlier drafts: keep them too.
