# Handoff: backup Phase E -- the option-3 study LANDED (juniper-ml#2736, six rounds); dialog 3's rulings recorded (juniper-ml#2745); the trial runbook next

**Date**: 2026-12-01 (UTC; facts read 2026-11-30 10:02Z to 2026-12-01 06:38Z unless a time is given)
**Session**: 3901857d, host yamaguchi, worktree `L` = `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/lovely-moseying-meadow`.
**Predecessor, on `main`** (landed in juniper-ml#2736): `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-30_backup-phase-e-runbook-landed-study-round-4-landing-and-dialog-next.md`.
Its limits and traps hold; its goals 1 to 3 and 5 are done, and its goal 4 is restated below.

The live workspace is `L/tmp/phase-e/` (a `cp -a` of `sparkling-sparking-axolotl/tmp/phase-e` at 10:03Z, then this session's
rounds); the log is `L/tmp/phase-e/RUNNING_LOG.txt`. `sparkling-sparking-axolotl`, `cosmic-napping-forest` and
`reactive-dazzling-muffin` keep the earlier rounds: keep all four (retention rule; check `tmp/` before any `git worktree remove`).

---

## Goal statement

1. **Done: juniper-ml#2745 MERGED** 2026-12-01T06:54:01Z as `c001532a` (the record of dialog 3:
   `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md` §1 rulings 8 and 9, OI-26 and OI-27 settled, a §12 entry;
   `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md` §6.6's third ruling table,
   footnote (l), a history row). Both blobs read back equal on `main` (runbook `e0e4e76b…`, assessment `f78fce19…`). Nothing
   to do but cite it. Merge approval for this work arc was the Overtoad's; ask again for new work.
2. **OQ-7, the Overtoad's command.** Ruled "Fix it now": `chgrp -R pcalnon ~/.dropbox-dist && chmod -R g-w ~/.dropbox-dist`,
   run by the Overtoad, as pcalnon. At 06:21Z on 12-01 it had NOT run (`775 pcalnon:duplicati`; `VERSION` 664). When it has,
   re-read `stat -c '%a %U:%G %n' ~/.dropbox-dist ~/.dropbox-dist/*` and record the run in the assessment's "client
   distribution" row in the next PR. The record says "to be fixed now, by the Overtoad", which stays true until then.
3. **The trials (ruling 8, "Trials first").** Draft a trial runbook for the five trials the study's §0 names: T-1 (an
   ACL-only grant syncs), T-2 (no directory write needed), T-3 (a cloud-side overwrite lands in place or staged, with its watch
   period), T-4 (a refused delete, loud or silent) and T-13 (a refusal reaches the exporter). Base it on
   `notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md` §6 (the trial environment: a scratch
   tree on `sda1`, a test user and client, a test account; T-8(a) first) and §7's OQ-5. Ask OQ-5's three parts first, in one
   dialog: who runs, on which account (a free test account has no Rewind), and on which scratch path. Every step is the
   Overtoad's (`sudo` or an account). Validate it in rounds as the runbook and study were, and land it.
4. **Host, for the Overtoad** (read 06:37Z to 06:38Z on 12-01; re-read before citing):
   - **AC-5 PASSED** at the 11-30 17:30 CST probe run ("OK OK on 3 consecutive days", 11-27 to 11-29). AC-1 read
     `PENDING` (22.6 h of 24).
   - **The 11-30 run was slow again.** The watchdog's 11-30 20:00 CST check read `ALERT STUCK ... running 13.0 h > 6.0 h`.
     The run's dlist `duplicati-20261130T130001Z.dlist.zip.aes` was written at 20:52:11 CST, so the run took about 13 h 52 m.
     A bad record after a PASS can re-open AC-5: the 12-01 17:30 CST probe run decides.
   - **Step A has STILL not run**: no drop-in, I/O class idle, and the crontab's `7 6` line is still present. It is the 11-23
     ruling's remedy ("Both changes").
   - The primary's `main` was `a5a3bfce`, on `origin/main`'s line, at 10:02Z on 11-30 (the earlier divergence is gone).
5. **Memory**: the backup hub's 11-30/12-01 entry is written, with both merges and the host facts above. `MEMORY.md` is 22,290
   bytes, still over its 20 KB target (compact by retiring entries, never by stripping hooks).

### What this session did

- **Round 4's fold verified** by replay (`f0463119`).
- **Round 5** (SI, SJ): 8 findings, 2 MAJOR.
  - SJ-1: pcalnon's client listens on `127.0.0.1:17600/17603`, TCP ports any uid can reach.
  - SJ-2 (= SI-1): G22 only stopped an enabled unit, so a reboot restarts the unlinked client, which prints its link URL into
    the `adm`-readable journal.
- **Round 6** ran on the **landing form** (keys re-pointed to landed files), with three lanes (SK, SL, SM): 21 findings, no
  major. Validation ended there. Each fold was replayed byte for byte.
- **#2736 landed** (27 files: the study, 16 evidence files under
  `reports/2026-11-30_backup-dropbox-dedicated-user-study/`, nine `util/ad-hoc/2026-11-30_dropbox_option3_*.py` scripts and
  the predecessor handoff), merged 2026-12-01T06:36:34Z as `9ab994b5`. The 27 blobs read back equal on `main`.
- **Dialog 3** (asked 12:10:42Z, answered 15:41:17Z on 11-30; verbatim in `L/tmp/phase-e/dialog3_study_oi26_oi27_oq7.txt`):
  - option 3: "Trials first";
  - OI-26: "Its design PR only";
  - OI-27: "Both were mine";
  - OQ-7: "Fix it now".

  The record was validated by lanes RA and RB (9 findings, no major) and merged as #2745.
- **Dialog 4** (asked 16:12:28Z on 11-30, answered 06:18:50Z on 12-01, about 14 h): CodeQL had blocked #2736 with 32 high
  `py/overly-permissive-file` alerts in the experiment scripts, whose modes are what they test. Answer: "Dismiss: used in tests".
  All 34 alerts are dismissed (27 by this session, 7 by the account earlier), and the bot's 11 open threads were replied to and
  resolved.

### Corrections and traps

- **A checker that shares the tool's parser shares its blind spot.** The re-keyer and its span check both read only the first
  span after `RB:`, so three second spans stayed stale. `L/tmp/phase-e/study-land/rb_all_spans.py` parses whole keys.
- **Inserting lines into the assessment moves other documents' `[A:n]` citations.** Run
  `util/ad-hoc/2026-11-26_phase_e_runbook_rebase_a_citations.py` and sweep `notes/` for citations above the insertion.
- **The CodeQL prescreen is blind to `py/overly-permissive-file`.** Dismissing an alert does not resolve the review thread it
  posted; resolve threads with `L/tmp/phase-e/study-land/resolve_threads.py`'s method.
- **A background `cmd; echo exit=$? >> log` reports exit 0** whatever `cmd` did: read the log's exit line.
- **Read `date -u` before writing a log time**: twice this session the written time was not the clock's.
- **A hand merge in a fold must not add a claim** (round 4's did, and round 5 found it false).

## Verification commands

```bash
date -u
cd /home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/lovely-moseying-meadow
git status --short
git log --oneline -1 origin/main
stat -c '%a %U:%G %n' ~/.dropbox-dist ~/.dropbox-dist/*
journalctl --user -u yamaguchi-acceptance-probe.service --since today --no-pager -o cat | command grep -E '^AC-(1|5) '
tail -n 2 ~/.local/state/duplicati/server-watchdog.log | cut -c1-160
systemctl show duplicati.service -p DropInPaths -p IOSchedulingClass -p ActiveEnterTimestamp -p NRestarts --no-pager
```

Expect: only this handoff untracked; `origin/main` at or after `c001532a`; the modes changed only if the Overtoad ran the
command; AC-5's 12-01 line.

## Git status at handoff

`L` is on branch `worktree-lovely-moseying-meadow` at `c001532a` (= `origin/main` at 06:5xZ, after #2745). Clean, except
this handoff, which is untracked and lands with the next PR. The local copies of #2736's and #2745's files, verified
byte-equal to `main`'s, were removed or restored before the fast-forward; `main` holds the validated finals (study
`e412d114…`, runbook `e0e4e76b…`, assessment `f78fce19…`, README `7fca5115…`). Everything else is under `L/tmp/phase-e/`,
which the repository ignores. `main` moves often: fetch first.
