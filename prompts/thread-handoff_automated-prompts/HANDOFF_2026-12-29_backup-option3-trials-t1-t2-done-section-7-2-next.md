# Handoff: backup Phase E -- option-3 trials run through T-2 and T-3's second revisions; §7.2 (the cloud-side actions) next

**Date**: 2026-12-29 (UTC; facts read 2026-12-21 to 2026-12-29 01:18Z unless a time is given)
**Thread**: T-01a28e52-04ac-739b-a3e9-70beb281144b (Amp), host yamaguchi, worktree `L` = `/home/pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/lovely-moseying-meadow`.
**Predecessor, on `main`**: `prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-01_backup-phase-e-study-and-rulings-8-9-landed-trial-runbook-next.md`.
Its goal 3 (the trial runbook) is done; its goals 2 (OQ-7) and 4 (host) are restated below.

Documents this handoff names:

- the study: `notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md`;
- the trial runbook: `notes/JUNIPER_2026-12-19_JUNIPER-ECOSYSTEM_BACKUP-OPTION-3-TRIAL-RUNBOOK.md`;
- the trial tools: `util/ad-hoc/2026-12-19_dropbox_option3_trial_check.py` (`[CK]`) and `util/ad-hoc/2026-12-19_dropbox_option3_trial_exporter.bash` (`[EX]`, sha256 `a297df3c`);
- the evidence directory: `reports/2026-12-19_backup-option3-trials/` (dialogs 5 to 10, verbatim).

The live workspace is `L/tmp/phase-e/`; the log is `L/tmp/phase-e/RUNNING_LOG.txt` (append `$(date -u +%H:%M:%SZ)  <line>`).
`[CK]` snapshots are under the primary's `tmp/backup-option3-trials/`. Keep both (retention rule; check `tmp/` before any
`git worktree remove`).

---

## Limits (OQ-5(a), the Overtoad's ruling; unchanged)

- The Overtoad runs every root, `sudo` and dropbox.com step. The agent runs read-only checks as pcalnon only: it never types
  `sudo`, never starts or stops a unit, never reads under `/mnt/Backups/Ubuntu/` beyond `stat`, and **never prints or pastes
  a link URL**.
- Give the Overtoad one command per line. His root shell must re-type the runbook §2.3 arrays (`B`, `P`, `PE`, `PC`) and the
  `dbx()` function in every new shell.
- Merge approval covered the work arc that ended with this handoff's PR; ask again for the results PR.

## Goal statement

1. **§7.2 of the trial runbook, the Overtoad's step** (dropbox.com, test account, in one sitting): overwrite C3A with a
   different upload (it must become C3A's current revision, not `C3A (1)`), restore C3B's older revision, delete C4, and
   note each time in UTC. Not done as of 01:18Z on 12-29: the tree was unchanged since `T3T4-pre`.
2. **§7.3, the watch**: `[CK] T3T4-0h` at once, then `T3T4-1h`, `T3T4-6h`, and `T3T4-24h --against T3-rev2`. At 1 h and
   24 h the Overtoad adds `dbx status` and `dbx filestatus` of C3A, C3B and C4 (status words only) and reads dropbox.com
   (is C4 listed again? which revision of C3A and C3B is current?). Judge against §7.3's table. Retry-storm baseline from
   `T3T4-pre`: client CPU about 7.6 s/h, journal 0 lines.
3. Then §8 (T-4's folder deletion, second 24-hour watch), §9 (T-13), §10 (T-5), §11 (T-6), §12 (T-8(a)'s symlinked home),
   §13 (results), and teardown per §14 **only after the Overtoad has read the results** (stop the client first).
4. **The results PR**: the `[CK]` snapshots and a results note under `reports/2026-12-19_backup-option3-trials/`, plus the
   runbook fixes below.

## Run so far (verified by tool output unless marked)

- **Setup (§3)**: uid 993 `dbxtrial`, gid 977, supplementary 976 `dbxtrialgrp` (not 139 as a draft assumed).
  `/mnt/Backups/Trial` 0700 with `g:duplicati:--x`; exporter installed at `a297df3c`.
- **Trial client 283.4.6250** (production pcalnon client: 282.4.9093).
- **Runbook bug, §4 and §12**: `systemd-run` resolves `ExecStart` on the host, but the bind to `/srv/dbxtrial` exists only
  inside the unit, so `systemd-run ... /srv/dbxtrial/.dropbox-dist/dropboxd` failed ("Failed to find executable"). Working
  form: `/usr/bin/env /srv/dbxtrial/.dropbox-dist/dropboxd`. §4.2's exporter (a host path) is unaffected.
- **Link**: 2026-12-21 18:34:46 CST to the test account (unverified email per the Overtoad); dropbox.com lists one device.
  **The Overtoad pasted two link nonces into this thread** (journal and `dbx status`). Both are spent by the link; record
  the leak in §13.
- **T-8(a), variant 1: PASS**. The Dropbox folder is on `sda1` under the bind.
- **LAN sync**: with it on, the trial client listened on udp `0.0.0.0:17500`, tcp `0.0.0.0:17501` and tcp `127.0.0.1:17601`;
  after `dbx lansync n` only `127.0.0.1:17601`. Side observation: pcalnon's own client has LAN sync on (`0.0.0.0:17500`
  tcp and udp).
- **Departure 10 confirmed**: the exporter reaches the client socket through its read-only bind.
- **T-13 evidence (partial)**: a refusal shows in `filestatus` (`unsyncable`) while `status` reads `Up to date`. So
  `status` alone hides refusals; the exporter must read `filestatus`.
- **T-1 under option 3's exact grants (folders `r-x`)**: every entry, folders included, read `unsyncable`; nothing reached
  dropbox.com, no `user.com.dropbox.attrs` xattr was set, the journal was silent. **This fails the study's prediction (R2,
  T-2) for folders.**
- **Variant, dialog 10 option (a)**: temporary `u:dbxtrial:rwx` on `Backups` and `Backups/Yamaguchi` at 00:02:54Z 12-27.
  Within about 90 s the client set its xattr on both folders and the writable canaries. By 00:10Z C1, C2D, C3A, C3B, C4 and
  CL (600 MiB) were `up to date`; C1R (`r--`) and C1G (group-only, control ii) stayed `unsyncable`. The Overtoad saw the six
  on dropbox.com. **T-1 PASS under the variant**: an ACL-only file grant syncs, a read-only grant does not, control (ii)
  reproduces.
- **Reverted** to `u:dbxtrial:r-x,m::r-x` at 01:08:42Z; sync held over 1 h.
- **T-2 under `r-x`: PASS**. C2N (01:24:29Z) synced and appeared on dropbox.com; C2D deleted at 01:45:27Z and the Overtoad
  confirmed it gone from dropbox.com.
- **Inference, not tested**: folder write is needed once, to tag the folder. Whether the tag survives a client restart, a
  re-link or an update is untested. Record it as a gap; it decides whether option 3 needs a standing folder-write grant.
- **T-3 §7.1**: second revisions of C1, C3A, C3B, C4 synced under the same inodes. `[CK] T3-rev2` 02:24:11Z,
  `T3-settled` 02:30:23Z, `T3T4-pre` 19:54:35Z on 12-27 (quiet span 17.4 h including a backup run).
- `pkexec` lines: 0 throughout.

## Runbook fixes for the results PR

1. §4 and §12: the `/usr/bin/env` wrapper on the client's `systemd-run`.
2. §5: the folder-tag finding, the `rwx`-then-revert variant (dialog 10) and the restart/re-link/update gap.
3. §2.4 or §13: the run-time departures in dialogs 8 (§3.1 to §4.2 inside the 12-21 backup run) and 9 (§5 after the run,
   cutoff moved to 06:30 CST).
4. §13: the leaked nonces; §13.1's results; the corrected gid.

## Host, for the Overtoad (read 01:18Z on 12-29; re-read before citing)

- Watchdog: 12-25 RUNNING, 12-26 NOT_SUCCESS (Warning), 12-27 `ALERT STUCK` 13 h. The Overtoad reported the 12-22 run took
  about 4 h 55 m.
- AC-5 FAIL on 12-28; AC-1 PASS.
- **Step A has still not run** (`IOSchedulingClass=3`, no drop-in).
- **OQ-7 half done**: `~/.dropbox-dist` 775 and `VERSION` 664, both `pcalnon:pcalnon`. The chgrp took; `chmod -R g-w` did
  not. Ask the Overtoad to run it.

## Settled; do not revisit

OQ-5; departures 1, 2, 4, 6 to 11 approved; departure 3 option (c) (run as written, then §12); departure 5 option (a) (keep
`dbxtrialgrp`); "rerun now"; T-5 and T-6 in this runbook; dialogs 8, 9, 10.

## External state

- Running: `dbxtrial-dropbox.service`, `dbxtrial-export.timer` (exporter file `/var/lib/dbxtrial-export/status.txt`, every
  10 min).
- Trial paths: `/mnt/Backups/Trial`, `/srv/dbxtrial`, `/var/lib/dbxtrial-export`, `/usr/local/libexec/dbxtrial-export`,
  `~/.local/state/dbxtrial-export.bash`.
- Landed runbook PRs: juniper-ml#3016, #3031, #3052. This handoff's PR carries the handoff and dialogs 8 to 10.

## Verification commands (start of the next thread)

```bash
cd ~/Development/python/Juniper/juniper-ml && git fetch -q origin && git log -1 --oneline origin/main
```

```bash
systemctl is-active dbxtrial-dropbox.service dbxtrial-export.timer
```

```bash
cat /var/lib/dbxtrial-export/status.txt
```

```bash
cd ~/Development/python/Juniper/juniper-ml && python3 util/ad-hoc/2026-12-19_dropbox_option3_trial_check.py next-start --against T3T4-pre
```

If the last shows C3A, C3B or C4 changed, §7.2 has happened: ask the Overtoad for its UTC times before labelling `T3T4-0h`.

## Git status at handoff

Branch `docs/backup-option3-trials-handoff-t1-t2` in `L`, from `origin/main` `430832d2`; staged for commit: this file and
`reports/2026-12-19_backup-option3-trials/dialog{8_start_now,9_section5_window,10_t1_variant}.txt`. No other uncommitted work.
