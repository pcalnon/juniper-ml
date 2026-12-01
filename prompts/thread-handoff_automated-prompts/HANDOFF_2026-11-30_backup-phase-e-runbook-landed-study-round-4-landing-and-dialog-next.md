# Handoff: backup Phase E -- the runbook LANDED (juniper-ml#2721, five rounds); the dedicated-Dropbox-user study's round 4 run (1 MAJOR) and its landing package built; round 5, the study's PR and the dialog next

**Date**: 2026-11-30 (UTC; facts read 01:09Z to 04:40Z unless a time is given)
**Session**: a7f2a094, host yamaguchi, worktree `S` = `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/sparkling-sparking-axolotl`.
**Predecessor, on `main`** (landed in juniper-ml#2721): `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_backup-phase-e-rulings-4-7-folded-round-3-run-fold-round-4-landing-and-study-next.md`.
Its limits and traps hold. **This file's goals replace its goals 4 to 6** (its goals 1 to 3 are done).

The live workspace is `S/tmp/phase-e/` (a `cp -a` of `cosmic-napping-forest/tmp/phase-e`, then this session's rounds); the log is
`S/tmp/phase-e/RUNNING_LOG.txt`. `cosmic-napping-forest` and `reactive-dazzling-muffin` keep the earlier rounds: keep all three
(retention rule; check `tmp/` before any `git worktree remove`).

---

## Goal statement

1. **Study round 5.** Round 4 ran on `S/tmp/phase-e/study-val-r4/frozen_s4.md` (`4179dc83…`, 616 lines). Lane SG found 4 NIT;
   lane SH found 7, 1 of them MAJOR. SH-1: the status exporter (G11) writes `dropbox status` to a file pcalnon can read, and
   that output carries the client's link URL whenever the client is unlinked, the state the emergency stop (G22) leaves. So
   any pcalnon process could link the backup's client to its own account. **Round 5 is owed.**
   - **Round 4's fold is done** (by an agent, brief `study-val-r4/fold/FOLD_BRIEF.txt`):
     - output `study-val-r4/fold/step4_record.md`, `f0463119…`, 642 lines; read `fold/FOLD_REPORT.txt` first;
     - SG 4/4 strict, SH 11/12 lenient (SH-7 = SG-1), one hand merge (SO4-1) and the §9 record;
     - checks: structure 0, spelling 0, every table and id sound, a planted control caught.
     Verify the hash and the checks yourself before freezing round 5 from it.
   - Freeze round 5 in `study-val-r5/`, taking its rules from `study-val-r4/RULES.txt`: one corrections lane and one
     whole-study lane, under the convergence rule, which admits only a false statement or a consequence that would change the
     Overtoad's choice. Fold it the same way. Repeat until a round finds no BLOCKER or MAJOR.
   - §9 and the Status line must end recording the last round.
2. **Land the study in its own signed PR** as `notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md`.
   - Its keys name `tmp/` files that `main` does not hold. A landing-package agent was briefed
     (`S/tmp/phase-e/study-land/PKG_BRIEF.txt`) to build `S/tmp/phase-e/study-land/pkg/` (the evidence under
     `reports/2026-11-30_backup-dropbox-dedicated-user-study/`, with a README) and the adapted experiment scripts
     `S/util/ad-hoc/2026-11-30_dropbox_option3_*.py`. The adaptation is a header, no `/home/<user>` literal (gate G5) and no
     `/tmp` literal (G-TMP). It was also to prove each script equivalent by re-running it, run pre-commit and the CodeQL prescreen,
     and write `pkg/MAPPING.txt` (every `tmp/` reference to its repository path) and `pkg/PKG_REPORT.txt`. **Read its report
     before using any of it.**
   - **What the package agent returned:**
     - Built: a README plus 15 byte-equal copies, including both dialogs and every cited `.out`.
     - All 9 scripts adapted. 7 reproduce their outputs line for line; 2 differ only in inode numbers.
     - Every gate passed: pre-commit, G5 and G-TMP, the CodeQL prescreen (after moving two reads into `with` blocks), and the
       secret scan with its control.
   - **What it left out, for your call:**
     - The `[F:n]` research leads (`tmp/phase-e/dropbox-research/findings.txt`), over an email-shaped Message-ID inside a public
       lore.kernel.org link. `MAPPING.txt` §E has the copy command.
     - Lane SA's `sa_host_probe.out`, over boot IDs.
   - **`rekey_rb.py` mis-maps two ranges.** `RB:564-567` and `RB:565-567` go to wrong 60-line spans; the right targets are
     595-598 and 596-598 (`MAPPING.txt` rows L17 and L18). Read every range it maps.
   - Re-key `[RB:n]` from the round-3 freeze to the landed runbook:
     `python3 S/tmp/phase-e/study-land/rekey_rb.py tmp/phase-e/val-r3/frozen_r3f.md notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md <study> <out> <report>`,
     and read every fuzzy match. Re-point the key table (`[A]` = `main`'s assessment: the study cites lines 434 to 702, none of
     which round 3, 4 or 5 changed; verify).
   - Pay the fold reports' landing debts (`study-val-r2/fold/FOLD_REPORT.txt` §7; `study-val-r3/fold/FOLD_REPORT.txt`).
   - Before the push: the structure check, the spelling tool, `pre-commit run --files` on every file, the CodeQL prescreen on
     the scripts, and the secret scan with its planted control (`bash tmp/phase-e/land/gl_scan_set.bash OUTDIR FILES…`: the first
     line must read `exit=0`, the second `exit=1`). Then `util/open_signed_pr.py`, read the blobs back, and merge with
     `python3 -u util/safe_merge.py --pr N --execute` in the background. Merge approval: the Overtoad's, for this work arc.
3. **The dialog** (one `AskUserQuestion`, four questions, AFTER the study PR is merged or armed: a dialog blocks the session).
   - **The study's decision:** does the route's design develop option 3? Offer: run the deciding trials first (the study's §6
     lead set) with a test user and account; develop option 3 now (needs D-14 amended, OQ-11); drop it for the mirror or the
     sync tool; keep deferring. Ground each option in the landed study's text.
   - **OI-26:** does §6 (D §10.2) wait only for its design PR, also for ruling 7's watchdog PR (a P2 item), or for all three?
   - **OI-27:** were the stops and starts of `duplicati.service` at 18:25:58 CST on 11-28 and 18:52:52 CST on 11-29 the Overtoad's?
     The journal shows no `sudo` line from 11-15 to 11-29 except two `sudo /usr/bin/su` at 15:44:32 and 15:45:06 CST on 11-17,
     so a long-lived root shell would explain both.
   - **OQ-7:** `~/.dropbox-dist` and its version directory are `775 pcalnon:duplicati` since 11-10 (`/home/pcalnon` is `755`),
     so a `duplicati`-uid process outside the service's sandbox can replace the client code pcalnon runs. Fix it now, make it
     a P2 item, or leave it. Do not change it yourself.
   Record the answers in a versioned record the same day: the runbook's OI rows and `[A]` §6.6, in a PR.
4. **Host, for the Overtoad** (read 02:00:49Z; re-read before citing): step A has not run (no drop-in, the idle class, the
   crontab's `7 6` line, snapshot 1.2.0, probe 1.3.0). AC-5's day 3 read `OK OK` (11-29 20:00:30 CST), so the probe can first
   read `PASS` at 23:30Z on 11-30; AC-1 reads `PENDING` then (about 22.6 h after the 00:53:25Z start). The primary's `main` is
   `0f55ab02`: two signed local commits of the Overtoad's on `fbf8f621`, diverged from `origin/main`, so the runbook's §2.2
   pull refuses; `util/local_main_sync.py` (juniper-ml#2717) now exists for that.
5. **Memory:** add this session to the backup hub (`project_backup_arc_hub.md`); `MEMORY.md` is still over its 20 KB target.

### What this session did

- **Round 3 folded**: lane K strict (K-1 re-derived from D:169, D:245 and D:553; K-10's F-11 rewritten from the probe's
  `MODES` and AC-7 lines), lane L lenient, 17 hand merges; OI-26 and OI-27 recorded as the Overtoad's.
- **Rounds 4 and 5**: round 4 (lanes M, N) 24 findings, 3 MAJOR; round 5 (lanes P, Q, under a convergence rule) 10, none
  BLOCKER or MAJOR, so the validation ended there.
- **Landed**: juniper-ml#2721, signed `430156cd`, MERGED 04:02:05Z as `6cbd53ca` by the armed net: the runbook (1,175 lines),
  `[A]` (two §6.6 ruling tables, footnotes (j) and (k), the §6.5 pointer), the three `util/ad-hoc/` tools and the predecessor
  handoff; 6 of 6 blobs read back equal.
- **The study**: round 1 (SA, SB) 50 findings, 1 BLOCKER: an in-place-writing client lets one account compromise destroy the
  master and the cloud copy together. Round 2 (SC, SD) 55, 3 MAJOR. Round 3 (SE, SF) 14, 2 MAJOR: §1.5 claimed a `-/mnt`
  entry the service does not have (re-read here: only the two `_yamaguchi_keys` paths, with `cap_dac_read_search` ambient),
  and T-3 had no watch period. Rounds 2 and 3 were folded by agents (`study-val-r2/fold/`, `study-val-r3/fold/`).

### Corrections and traps

- **Never stamp `origin/main` with a time without fetching at that time.** `main` moved seven times during this session.
  A state sentence about a moving ref should say only what stays true, as the runbook's §0 now does.
- **Never generalize a count from sampled days.** "No `sudo` line from 11-15 on" was false: 11-17 holds two.
- **Never quote a host value through a character cut.** Round 2's `-/mnt` came from a 200-character read.
- **An enumeration a stop depends on fails.** §7.3's list failed three rounds running, and now the session reads pasted names.
- **The worktree guard reads heredoc text.** A log line containing "git" (in "gitleaks", "gitignored" or "git status") is refused.
- The predecessor's "01:2xZ" log times were estimates: the study draft was written at 01:04Z.

## Verification commands

```bash
date -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/sparkling-sparking-axolotl
git status --short
git log --oneline -1 origin/main
sha256sum tmp/phase-e/study-val-r4/frozen_s4.md
ls tmp/phase-e/study-val-r4/lane-sg/ tmp/phase-e/study-val-r4/lane-sh/ tmp/phase-e/study-land/pkg/
tail -n 3 ~/.local/state/duplicati/server-watchdog.log | cut -c1-160
systemctl show duplicati.service -p DropInPaths -p IOSchedulingClass -p ActiveEnterTimestamp -p NRestarts --no-pager
cat ~/Development/python/Juniper/juniper-ml/.git/refs/heads/main
```

Expect: `frozen_s4.md` `4179dc83…`; both lanes' files once they finish; the package's files once its agent finishes;
`ActiveEnterTimestamp` 2026-11-29 18:53:25 CST unless something restarted the service again.

## Git status at handoff

`S` is on branch `worktree-sparkling-sparking-axolotl` at `6cbd53ca` (= `origin/main` at 04:05Z). Untracked: this handoff and
the nine adapted scripts `util/ad-hoc/2026-11-30_dropbox_option3_{e1_e4_acl_xattr_experiments,e5_recommended_default_acl,
sa_controls_c1_c3,sa_control_c4,sa_control_c5,sb_ctime_probe,sc_controls_k1_k5,sc_control_k4b,se_controls_c1_c3}.py`, which
land with the study. Nothing else is uncommitted; everything else is under `S/tmp/phase-e/`, which the repository ignores.
`main` moves often: fetch, and fast-forward `S` before building the study's PR. The study's PR touches none of `main`'s
files except by adding.
