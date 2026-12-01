# Phase E runbook: P1, P2's route-independent items, D §10.2's rotation and P4, and what waits for the offsite route

- **Project**: Juniper (workstation backup infrastructure, host `yamaguchi`)
- **Repository**: juniper-ml
- **Author**: Paul Calnon (drafted by Claude Code)
- **Document Type**: Runbook: one owner command block per step, its expected output, and a read-only session check
- **Date**: 2026-11-26
- **Status**: DRAFT, validated in rounds 1 to 5 (§12). §1 records the Overtoad's rulings of
  2026-11-26 and 2026-11-30 (UTC). §9's departures have not been put to the Overtoad, except item 10, which ruling 4 approved,
  and item 11's conversion, which ruling 7 made a P2 item; nor have §10's open items other than OI-18, OI-21, OI-24's second
  half, OI-26 and OI-27. §6's steps 3 and 5 to 8, its history wipe and O-9's pass cannot run from this document: they wait for a design PR (§10,
  OI-5 to OI-12); §4.4's new step and §4.7's two items wait for their own pull requests (rulings 7 and 6), and §7.2 for its
  archive directory (OI-14). Ruling 4 runs §6 and §7 before the deferred route, and ruling 9 has §6 wait for none of those three
  pull requests (OI-26).
- **Last Updated**: 2026-11-30

Keys used for every citation below. Line numbers are at `origin/main` `966cdb13`, and no cited file changed from there to
`8378665f` (`git diff --name-only`, read 2026-11-26). From there to `8e27da33` (read 2026-11-30) the cited files that changed
are `[A]`, `[D]` and `[RD]`, in the American-spelling sweep (juniper-ml#2703), and each changed line is the same line respelled,
so no line moved. None changed from there to `00fb3000` (read 2026-11-30). `[A]`'s numbers are the exception: the pull request that lands this document adds lines to `[A]` after its
line 592, and the record of rulings 8 and 9 (§1) eleven more after its line 706; `[A]`'s numbers here are that version's.

| Key | Document |
| --- | --- |
| `[A]` | `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md` ("the assessment"; its §6.5 is Phase E) |
| `[D]` | `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md` ("D", the design of record) |
| `[RD]` | `notes/JUNIPER_2026-10-29_JUNIPER-ECOSYSTEM_BACKUP-PHASE-D-STEP0-TRIAL-AND-KEY-WRITE-RUNBOOK.md` ("the Phase D runbook", this document's model) |
| `[H24]` | `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-24_backup-ac5-not-passed-runs-slowed-io-class-ruled-host-steps-and-probe-fixes-next.md` ("the 11-24 handoff": step A) |
| `[H25]` | `prompts/thread-handoff_automated-prompts/HANDOFF_2026-11-25_backup-step-e-findings-landed-ac5-day-1-host-steps-and-phase-e-runbook-next.md` ("the 11-25 handoff": the combined round) |
| `[path:line]` | a repository file, for example `[util/ad-hoc/yamaguchi_reboot_verify.bash:90]` |
| read 2026-11-26 | measured on the host on 2026-11-26 (UTC) by the coordinating session and given to this draft, which did not re-measure it |

A bare § number is this document's own. Every other section number carries its document's key or name.

This is the design Phase E's sitting follows. It applies the assessment's §6.5 [A:585-592] in the order the Overtoad ruled on
2026-11-26 and 2026-11-30 (§1): P1, then the P2 items that do not depend on the offsite route (§6 does not also wait for §4.4's and §4.7's pull requests: ruling 9, OI-26), then D §10.2's rotation and
O-9's second pass, then P4, all before the route (ruling 4; ruling 2's question had put the route ahead of the rotation). What actually runs is recorded in the assessment's running record at the end of Phase E, not here, as for Phase D
[RD:11-13].

This draft adds no artifact. Four pull requests are owed before parts of it can run: a design PR that settles OI-5 to OI-12,
before §6's step 3; ruling 7's, for the watchdog's installed copy (§4.4); and ruling 6's two (§4.7). §6 waits for none of
the last three (ruling 9, OI-26).

## 0. Shells, checkout, temporary space, pasting back

- **If a tool, path or flag is not where this document, the assessment or D says, stop and report it; never substitute one**
  [RD:39-41].
- **Who runs what.** Every step is the Overtoad's on the host. The session designs, names each next command with its expected
  output, and checks read-only [H25:23-29]. The session never starts, stops, restarts, enables, disables or reloads a unit, never
  runs a Duplicati binary, never contacts 127.0.0.1:8300, never types `sudo`, reads nothing under `/mnt/Backups/Ubuntu/` beyond
  `stat`, never reads a secret file or prints an environment variable or a token, and writes nothing under `/tmp` [H25:124-129].
- **pcalnon shell**: the Overtoad's own login shell. §2's blocks use `sudo` from it, as the handoffs give them [H24:68].
  `crontab`, `git`, the user units and the escrow checks run here.
- **root shell**: for the blocks marked so. In it `~` is `/root`, so write `~pcalnon` [RD:42]; never type `sudo` in it [RD:43].
  Deactivate conda until `CONDA_SHLVL=0` before any `python3`, `openssl` or `sqlite3`: three Phase D root shells had conda's
  `python3` first on `PATH` (finding 31 [A:461]). Never run git as root in pcalnon's checkout [RD:46-47]. Work from
  `cd ~pcalnon/Development/python/Juniper/juniper-ml`.
- **Checkout**: the primary, `~pcalnon/Development/python/Juniper/juniper-ml`, which must be on `main` at `origin/main`. At 02:00Z
  on 2026-11-30 the primary's `main` was `0f55ab02`, since 00:56:39Z: two local commits of the Overtoad's on `fbf8f621`, which
  delete one handoff file and three lines of another and change no script. `origin/main` had moved past `fbf8f621` at
  01:19:55Z (juniper-ml#2712), and it moves several times a day, so the two have diverged, and §2.2's `git pull --ff-only`
  refuses until the Overtoad reconciles the two local commits with `origin/main`. (Before that the primary's `main` was
  `4ee725e0`, two local commits on `23107664`, which that pull could not fast-forward either.) The watchdog runs that checkout's script, so the branch the primary holds is the watchdog that runs (finding 44
  [A:504-505]). The primary's reflog shows it on the Overtoad's branch `pcalnon-patch-1-1` from 19:28Z to 20:09Z and from
  20:21Z on 11-25 to 01:16Z on 11-26, and from 10:40Z to 11:31Z on 11-26 (read 2026-11-26). No 02:00Z check fell inside any window, and
  every tip the branch held carried `main`'s watchdog (`aa789a22`). While AC-5 counts, keep the primary on `main` at each 20:00 local check. The session reads the primary's head from its `.git/HEAD` and `.git/refs/heads/main`, because worktree
  isolation refuses `git -C <primary>` [H25:121-122].
- **No installer run.** Phase E runs `util/install_duplicati_service.bash` nowhere. It installs the repository's unit, which
  says `UMask=0027`, over the host's interim `0017` [A:438; D:3156-3157; util/install_duplicati_service.bash:121]. A file goes
  in by itself, as §2.2's snapshot copy does [H25:89-90].
- **Temporary space.** Nothing goes under `/tmp` or `/var/tmp`. Step A's crontab copies go to `~/.local/state/` [H24:75-76].
  A root tool that writes temporary files gets a root-only `0700` directory under `/root`, exported as `TMPDIR`, as in Phase D
  [RD:48-54]. Only §6's tools need one, and their commands are open.
- **Pasting back**: counts, `stat` lines, exit codes and the tools' own summary lines [RD:55-57]. Never `send-http-url`,
  `TargetURL` or a warning's text [H25:128-129], never a hash a tool prints of a secret file, and never a value.
- **Before any UI save of the job** (§6 step 7 will need one): set the next run in the future, and never save during a backup
  (finding 20 [A:431-432]).
- **`grep`** is written `command grep`, the handoffs' form [H25:73, 138].
- **One line at a time.** Type or paste a block one line at a time, and read each line's output against its `#` lines before
  the next: a stop condition guards only the lines after it, and a block pasted whole runs past every stop in it (§2.1's `ls`,
  `systemctl show` and `diff` lines, §2.2's pull and hashes, §4.6's wait for port 8300, §7.2's `tar`).

## 1. The Overtoad's rulings

**Rulings 1 to 3** (2026-11-26 UTC; 2026-11-25 local). Asked in one dialog at 01:37:00Z on 2026-11-26 and answered at 01:49:23Z (19:37 and 19:49 CST on 11-25), by the session
that commissioned this draft (its transcript). Quoted as answered; ruling 3's lock path is written `~pcalnon` (below). Ruling 1
went against the recommendation, a local mirror;
the other options put were a one-way upload and deferral. Rulings 2 and 3 took the recommended option; the other options
put were the rotation before the route, and the 11-23 line as written.

| # | Question | Ruling |
| --- | --- | --- |
| 1 | The offsite route, without which AC-7 fails (the assessment's Q3 [A:655]) | "Defer the route", with the note: "let's look into changing the file owner for dropbox. ideally, i'd like to specify acceptable owner(s) per directory tree." |
| 2 | The order of Phase E | "P1, P2, 10.2, P4 (Recommended)" (the design's own order [A:585-591]; the question put the route in P2: OI-18) |
| 3 | Step A's `clamscan` crontab line [H24:76] | "With a flock guard (Recommended)", whose preview read `0 21 * * * /usr/bin/flock -n ~pcalnon/.local/state/clamscan.lock nice -n 19 ionice -c3 /usr/bin/clamscan --exclude-dir=... (rest unchanged)` |

- **Ruling 3's path.** The ruling names the lock by its absolute path in pcalnon's home; this document writes `~pcalnon` for it
  (F-10). §2.1's `sed` builds the path from `$HOME`, so the line installed is the ruled one.
- **Effects here.**
  - Ruling 1: D §8 P2 step 2 (D-14's permission step [D:2919]), the unit's return to `UMask=0027` [D:3144-3145] and AC-7
    [D:2958] wait until the route is designed. §5 says what waits with them and records the investigation the note asks for. The option,
    as put: "Keep the host's interim UMask 0017 and AC-7's FAIL by ruling. The runbook orders everything else first and leaves
    D-14's permission step and the offsite route to a later design."
  - Ruling 2: §3 is P1, and §4 is P2 without its step 2's permission step (§4.2 keeps its Dropbox restart). §4.7, ruling 6's two pull requests, sits in §4 by this document's
    choice: ruling 6 named no part of Phase E for them (OI-26). Ruling 2's question itself put the route, D-14, the unit's return to `UMask=0027`
    and AC-7 in P2, ahead of 10.2, and its other option, "Rotation before the route", was declined. The option taken read, in part: "The
    route and D-14 land next, so AC-7 can pass. The rotation's swap then lands once, on the final layout." Ruling 1's option
    points the other way ("orders everything else first", above), and the two were put in one dialog. Whether §6 (D §10.2, then
    O-9's second pass) and §7 (P4) wait for the deferred route was OI-18, which ruling 4 settled: they do not.
  - Ruling 3: §2.1.
- §2's two steps belong to the Phase D follow-up, not to Phase E, and ruling 2 does not order them. They come first because
  the checkout must be at `origin/main` (§0) and AC-9's reboot needs step A's drop-in in place (§4.6, hazard 8).

**Rulings 4 to 7** (2026-11-30 UTC; 2026-11-29 local). Asked in one dialog at 21:42:02Z on 2026-11-26 and answered at
00:03:37Z on 2026-11-30 (18:03 CST on 11-29), by the session that took this draft into round 3 (its transcript). Quoted as
answered, each with the chosen option's text as put. Rulings 4, 6 and 7 took the recommended option. Ruling 5 took none of the
three options: its words are the dialog's free-text answer.

| # | Question | Ruling |
| --- | --- | --- |
| 4 | OI-18: with the route deferred, do D §10.2's rotation (then O-9's second pass) and P4 run before the route is designed, or wait for it? | "Everything else first (Recommended)": "§10.2 runs on today's interim layout (660 duplicati volumes, which Dropbox syncs) once its design PR (OI-5 to OI-12) lands, and P4 follows it, so the old passphrase's exposure closes without waiting for the route. The route later re-modes the rotated set; some routes would also move it or upload it again." |
| 5 | OI-24: which direction the route's design develops | "let's dig into option 3 in more detail, with a more detailed description of the associated architecture, normal operations, risks, and guardrails." Option 3 was "Dedicated Dropbox user": "A second headless client under a new uid, given file write but no directory write on the master through ACLs: a cloud-side delete would fail, but an overwrite in place would still reach the master. Closest to owners per tree; untested on this client, and a second linked device on the account." |
| 6 | Route-independent: a list of acceptable owners per directory tree that the probe judges, and a local polkit rule refusing Dropbox's whole-root re-own | "Both (Recommended)": "The probe gains a per-tree owner verdict (any owner not on the tree's list is reported), and a rule you install in /etc/polkit-1/rules.d refuses the exact re-own command, failing open to today's prompt. Each lands as a validated PR; installing the rule is yours." |
| 7 | OI-21: when the watchdog's conversion to an installed copy happens | "As a P2 item (Recommended)": "A PR gives the watchdog an installed copy outside the checkout (as the probe already has under ~/.local/lib/), points its unit at it, and has the deploy script install it; the runbook's §4.4 gains the step. It does not depend on the route." |

- **The other options put.** 4: "Rotation waits for the route" (D §10.2's steps 3 to 8, O-9's second pass and P4 wait until
  the route is built, so the swap lands once, on the final layout). 5: none was taken; besides option 3, the one the answer names, they were "Mirror outside
  Dropbox (Recommended)", the recommendation ruling 1 had declined, and "Duplicati sync tool" (§5 item 5). 6: the owner check only, the polkit rule
  only, or neither. 7: with the route's installer run, or not at all.
- **Effects here.**
  - Ruling 4 settles OI-18: §6 and §7 run before the route, on the interim layout, §6 still behind its design PR, and the route re-modes
    the rotated set when it lands (§5, F-11). Whether §6 also waits for §4.4's and §4.7's pull requests was left open (OI-26); ruling 9 says it does not.
  - Ruling 5 rules no direction, so the route stays deferred (ruling 1). The ruling does not say where its study goes; this
    document leaves it to a document of its own (§5 item 5, OI-24).
  - Ruling 6 adds two route-independent pull requests: the probe's owner list and the polkit rule (§4.7, OI-25). It names
    no part of Phase E for them (OI-26).
  - Ruling 7 makes the watchdog's installed copy a P2 item, behind its pull request (§4.4, OI-21).

**Rulings 8 and 9** (2026-11-30 UTC and local). Asked in one dialog at 12:10:42Z on 2026-11-30 and answered at 15:41:17Z
(06:10 and 09:41 CST), by the session that wrote the option-3 study (juniper-ml#2736; its transcript). The same dialog asked two questions
that are not rulings here: OI-27, a question of fact, and the study's OQ-7, on pcalnon's own client, which the assessment's
§6.6 records. Quoted as answered, each with the chosen option's text as put. Ruling 8 took the recommended option; ruling
9's question put none.

| # | Question | Ruling |
| --- | --- | --- |
| 8 | OI-24, after the study (`notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md`): does the route's design develop option 3, a second, headless Dropbox client under its own uid, with ACL write on the volumes' content but not on their directories? | "Trials first (Recommended)": "Run the trials the study's §0 says the decision hinges on, then decide. They need a test user and a test account (OQ-5): T-1 (does an ACL-only grant sync), T-2 (is directory write needed), T-3 (does a cloud-side overwrite land in place or staged), T-4 (is a refused delete loud or silent) and T-13 (does a refusal reach the exporter). Each needs sudo or an account, so each step is yours. No design work goes in before T-1 and T-3 show whether option 3 can work at all." |
| 9 | OI-26: does §6, D §10.2's rotation and then O-9's pass, wait only for its own design PR, or also for the new route-independent pull requests, written, landed and installed? | "Its design PR only": "Ruling 4's option, "Everything else first", names one gate for D §10.2: its design PR (OI-5 to OI-12). The new PRs go ahead in parallel." |

- **The other options put.** 8: "Develop it now" (the study's OQ-11: D-14 amended first), "Drop option 3" (for the mirror
  outside Dropbox or the Duplicati sync tool) and "Keep deferring". 9: "Also the watchdog PR" (§4.4) and "All three PRs"
  (§4.4's and §4.7's two).
- **OI-27, answered in the same dialog.** "Both were mine": the stops and starts of `duplicati.service` at 18:25:58 CST on
  11-28 and 18:52:52 CST on 11-29 (§2) were the Overtoad's.
- **Effects here.**
  - Ruling 8: the route stays deferred (ruling 1). Its next step is the five trials the study's §0 names (T-1 to T-4 and T-13), each the Overtoad's, not a design
    (§5 item 5, OI-24).
  - Ruling 9 settles OI-26: §6 waits only for its design PR, and §4.4's and §4.7's pull requests go ahead beside it.
  - OI-27 closes: both restarts were the Overtoad's. Each still reset AC-1's clock (§4.6's hazard 2).

## 2. Before Phase E: the two open host steps of the Phase D follow-up

At 02:00Z on 2026-11-30 neither had run: Duplicati in the idle I/O class, the `clamscan` line still `7 6 * * *`, the
snapshot's installed copy 1.2.0, the probe 1.3.0. AC-5's first streak stopped at two days (11-24 and 11-25): the 11-26 run ended
`Warning`, and the 11-26 20:00 CST check reads `ALERT NOT_SUCCESS backup=2 newest log entry Backup 2026-11-26T13:00:00.2284199Z
ParsedResult=Warning; warnings by tag: FileBlockProcessor.FileEntry-PathNotFound x6, FilePreFilterProcess.FileEntry-PathNotFound
x7, MetadataGenerator.Metadata-MetadataProcessFailed x7, not listed in the result x100` (its tags and counts, the whole summary;
no warning's text). The three tags are classes the watchdog accepts under `.mozilla/firefox/`
[util/ad-hoc/yamaguchi_watchdog.py:128-132], but it accepts no run whose result counts warnings it does not list
[util/ad-hoc/yamaguchi_watchdog.py:247-248, 267], and 100 of the 120 were not listed. The 11-27 and 11-28 checks read `OK OK`,
and the probe's 23:30Z run on 11-29 read AC-5 `PENDING` at 2 of 3 (11-27 and 11-28). The runs have shortened: the probe's `RUN` lines give 5 h 50 m, 3 h 26 m
and 3 h 03 m for 11-27 to 11-29, against about 12 h 45 m on 11-25, and the 11-29 dlist,
`duplicati-20261129T130000Z.dlist.zip.aes`, was written at 15:57:08Z (all read 2026-11-30). Day 3 of the new streak, the 11-29
20:00 CST check at 02:00Z on 11-30, read `OK OK` (the watchdog log), so the probe can first read AC-5 `PASS` at its 17:30 CST
run on 11-30 (23:30Z), or at §2.2's deploy if that runs it first (hazard 6).

`duplicati.service` was also stopped and started twice, each time with no reboot (the boot is 11-17's) and `NRestarts=0`, so
not by `Restart=`: at 18:25:58 to 18:26:02 CST on 11-28 (00:26Z on 11-29) and at 18:52:52 to 18:53:25 CST on 11-29 (00:53Z on
11-30), by the journal's `systemd[1]` lines. The journal pcalnon reads holds no `sudo`, polkit, `needrestart` or apt line in
either window. From 11-15 on it holds two `sudo` commands, both `/usr/bin/su`, at 15:44:32 and 15:45:06 CST on 11-17, after
that day's boot (and seven on 11-14); a root shell opened earlier logs none when it runs `systemctl`. Each start reset AC-1's 24 h (hazard 2): the probe's 11-29 run read AC-1 `PENDING` (up 23.1 h of 24), and its
11-30 run, about 22.6 h after the second start, cannot read `PASS` (an inference from that rule). The stops and starts were
the Overtoad's own (OI-27, answered 2026-11-30).

### 2.1 Step A: the slow-run remedy, with ruling 3's line (pcalnon shell)

The 11-24 handoff's step A [H24:70-79] with ruling 3's `sed` line, and two read-only lines added before it (§9 item 1).

```bash
ls -la ~/.local/state/crontab-2026-11-24.bak ~/.local/state/crontab-2026-11-24.new 2>&1
#   two "No such file or directory" lines; if either file exists, an earlier attempt ran: stop and say so
systemctl show duplicati.service -p NeedDaemonReload
#   NeedDaemonReload=no, so the reload below brings no other change to this unit (a daemon-reload re-reads every unit; on
#   2026-11-26 none of the 3,074 loaded units needed one); `yes`: stop and say so, before the reload
sudo install -d -m 0755 /etc/systemd/system/duplicati.service.d
printf '[Service]\nIOSchedulingClass=best-effort\nIOSchedulingPriority=7\n' | sudo tee /etc/systemd/system/duplicati.service.d/10-io-class.conf >/dev/null
sudo systemctl daemon-reload
sudo ionice -c2 -n7 -u "$(id -u duplicati)"
crontab -l > ~/.local/state/crontab-2026-11-24.bak
sed -E 's|^7 6 \* \* \* /usr/bin/clamscan |0 21 * * * /usr/bin/flock -n '"$HOME"'/.local/state/clamscan.lock nice -n 19 ionice -c3 /usr/bin/clamscan |' ~/.local/state/crontab-2026-11-24.bak > ~/.local/state/crontab-2026-11-24.new
diff ~/.local/state/crontab-2026-11-24.bak ~/.local/state/crontab-2026-11-24.new
#   one changed line: "1c1", "< 7 6 * * * /usr/bin/clamscan …", "---", "> 0 21 * * * /usr/bin/flock -n <home>/.local/state/clamscan.lock nice -n 19 ionice -c3 /usr/bin/clamscan …", the "…" identical
#   no output, or any diff but that one changed line, means the line is not in the form the sed expects: stop, and do not
#   install the .new file
crontab ~/.local/state/crontab-2026-11-24.new
```

- The `sed` is the 11-24 handoff's [H24:76] with `/usr/bin/flock -n <home>/.local/state/clamscan.lock ` inserted. `$HOME`
  sits outside the single quotes, so the shell expands it, and the document carries no home-path literal.
- **Do not restart the service**: a start may queue the missed slot, and AC-1's clock would reset [H24:92]. `ionice -u`
  changes every existing thread, and new threads inherit the class [H24:93].
- **The drop-in stays** until the unit returns to `UMask=0027`, which ruling 1 defers; the 11-24 handoff removes it then
  [H24:94-95] (§5).
- **What the guard does not do (F-9).** `flock -n` declines to run the command while another process holds the lock
  (util-linux `flock(1)`; this repository uses only its descriptor form, `flock -n 9` [util/juniper-backup-scheduled.bash:80;
  util/duplicati_scheduled_backup.bash:142]). It serializes only the scans started through it, as the repository says of its
  own lock [util/duplicati_scheduled_backup.bash:147]. A scan the old 06:07 line started is no holder: if one is still running
  at the first 21:00, the new line starts a second scan beside it. The 11-24 scan was still running 15.0 h after it started
  [H25:52-53]. Install on a day whose 06:07 scan has ended, or accept one overlap. The lock file needs no setup: `flock(1)` locks
  "a specified file or directory, which is created (assuming appropriate permissions) if it does not already exist"
  (util-linux 2.41.3's man page, read 2026-11-26).
- **ClamTk owns the line.** It ends `# clamtk-scan`, and ClamTk 6.07's Scheduler, on Apply, first deletes every crontab line
  holding that tag and then writes its own `<min> <hour> * * * /usr/bin/clamscan … # clamtk-scan`
  (`/usr/share/perl5/ClamTk/Schedule.pm`, `apply_scan` and `remove`). An Apply there drops the guard, `nice` and `ionice`;
  change the time with `crontab`, not with ClamTk. Opening the Scheduler only reads the line's first two fields.

**SESSION CHECK** (the 11-24 handoff's [H24:83-90], with ruling 3's line and two read-only counts added):

```bash
systemctl show duplicati.service -p DropInPaths -p IOSchedulingClass -p IOSchedulingPriority -p NeedDaemonReload -p NRestarts --no-pager
#   one per line, in systemd's order: DropInPaths=/etc/systemd/system/duplicati.service.d/10-io-class.conf, NeedDaemonReload=no,
#   NRestarts=0, IOSchedulingClass=2, IOSchedulingPriority=7
ionice -p "$(systemctl show -p MainPID --value duplicati.service)"
#   best-effort: prio 7
crontab -l | command grep -c '^0 21 \* \* \* /usr/bin/flock -n '"$HOME"'/\.local/state/clamscan\.lock nice -n 19 ionice -c3 /usr/bin/clamscan '
#   1
crontab -l | command grep -c '^7 6 \* \* \* /usr/bin/clamscan '
#   0
pgrep -c -x clamscan
#   0 or 1 now; 2 after a 21:00 start is the overlap above
```

### 2.2 The combined round: pull, hashes, the snapshot copy, the probe redeploy (pcalnon shell)

The 11-25 handoff's block [H25:79-85], unchanged. Not at 12:45 UTC (06:45 CST): the third bullet below says why.

```bash
cd ~/Development/python/Juniper/juniper-ml && git pull --ff-only
#   "Fast-forward" (or "Already up to date."); anything else: stop (the second bullet below). At 02:00Z on 2026-11-30 the
#   primary's main held two local commits on fbf8f621, which origin/main had moved past, so this pull refuses until they are
#   reconciled (§0); the four files hashed below were the same at fbf8f621, at the primary's 0f55ab02 and at origin/main's
#   00fb3000 (read 2026-11-30)
sha256sum util/ad-hoc/yamaguchi_watchdog.py util/ad-hoc/yamaguchi_server_db_snapshot.py util/ad-hoc/yamaguchi_acceptance_probe.py
#   aa789a22… (watchdog), c3aebdc6… (snapshot), 7d87e6f9… (probe 1.5.0); any other prefix: stop before the install, and say so
sudo install -m 0755 -o root -g root util/ad-hoc/yamaguchi_server_db_snapshot.py /usr/local/lib/duplicati/yamaguchi_server_db_snapshot.py
sha256sum /usr/local/lib/duplicati/yamaguchi_server_db_snapshot.py
#   c3aebdc6…
bash util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash --backup-id 2
#   "sha256 7d87e6f9…", "sha256 756b41f6…" (yamaguchi_server_api.py), and a first-run banner reading 1.5.0, with AC-5 as the watchdog's newest checks stand (`PASS` once three consecutive days read `OK` and none `RUNNING`, `PENDING` before that, `FAIL` when the newest day does not read `OK` or its newest record is over 36 h old) and AC-7 PASS (the ruled FAIL is the assessment's verdict [A:415], not the probe's)
#   a "NOTE: the first run did not read PASS" line appears when the run exits non-zero [util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash:121-122]: a check read FAIL or ERROR (paste that check's line), or the probe itself failed (paste the exception's name only, never its message)
```

- The prefixes are the 11-25 handoff's [H25:87-89], re-read by this draft at `966cdb13`: `aa789a22`, `c3aebdc6`, `7d87e6f9`
  and `756b41f6`. The snapshot script is 1.2.1 [util/ad-hoc/yamaguchi_server_db_snapshot.py:7] and the probe 1.5.0
  [util/ad-hoc/yamaguchi_acceptance_probe.py:105]. If `main` moves before the round, the session recomputes them from
  `origin/main` first.
- A refused pull is the Overtoad's to resolve; the session does not suggest forcing it [H25:90-91].
- Not at 12:45 UTC (06:45 CST). This host's `install` (uutils coreutils 0.10.0) unlinks the target and writes a new file in its
  place, as GNU `install` 9.7 (`/usr/bin/gnuinstall`) does; neither is atomic (strace of scratch copies, 2026-11-26). A snapshot
  fire in that minute could find no script or half of one; the probe's deploy avoids this with a `.new` copy and `mv -f`
  [util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash:108-110].
- The hand copy leaves `.blessed.sha256` naming 1.2.0's hash. Nothing at run time reads that file: the installer does
  [util/install_duplicati_service.bash:243-299], and the snapshot unit names it only in a comment
  [util/systemd/yamaguchi-server-db-snapshot.service:16]. The next installer run will report the difference, and that run is
  the route's (§5).

**SESSION CHECK:**

```bash
cat ~pcalnon/Development/python/Juniper/juniper-ml/.git/HEAD ~pcalnon/Development/python/Juniper/juniper-ml/.git/refs/heads/main
#   "ref: refs/heads/main", then the sha origin/main reads (only if refs/heads/main is absent does .git/packed-refs hold it; while
#   the loose file exists, packed-refs' entry for main is stale: 9238be21 on 2026-11-26)
sha256sum /usr/local/lib/duplicati/yamaguchi_server_db_snapshot.py ~pcalnon/Development/python/Juniper/juniper-ml/util/ad-hoc/yamaguchi_watchdog.py ~/.local/lib/yamaguchi-acceptance/yamaguchi_acceptance_probe.py
#   c3aebdc6…, aa789a22…, 7d87e6f9… [H25:141, 149]
journalctl --user -u yamaguchi-acceptance-probe.service --since today -o cat | command grep -E '^(== |RUN|AC-5|RESULT)' | cut -c1-200
#   the 1.5.0 banner; AC-5 as the deploy's run read it
```

## 3. P1: secrets (the assessment's §6.5 item 1 [A:587]; D §8 P1 [D:2898-2914])

D's P1 step 1 is Procedure A's, which Phase D did not take [A:393]. Step 3 merged with ml#1999 [D:2905] (its check,
`command grep -c 'Environment=SETTINGS' scripts/duplicati-wrapper.bash`, reads 0 at `8378665f`), and step 5 is ruled
[D:2910-2914]. Step 2 is a check (§3.1), and step 4 is three steps (§3.2 to §3.4). The user-lane removal PR the assessment
lists under P1 is D's P4 step 4 (§7.5).

### 3.1 P1 step 2: `/etc/duplicati/env` at contract (check only; root shell)

Phase D step 9 installed it `0640 root:duplicati`, equal to the contract [A:388], and shredded the moved-aside `.env` [A:389];
the folder remains, `700 duplicati`, for P4 (read 2026-11-26).

```bash
cd ~pcalnon/Development/python/Juniper/juniper-ml
stat -c '%U:%G %a %s %n' /etc/duplicati/env
#   root:duplicati 640 5408 /etc/duplicati/env
cmp util/systemd/duplicati-env.contract /etc/duplicati/env && echo "env: SAME as the contract"
#   env: SAME as the contract; anything else (a "differ" line, an "EOF on" line, "No such file or directory"): stop and say so
ls -la /home/duplicati/.config/Duplicati.empty-2026-09-20/.env 2>&1
#   No such file or directory
```

The contract is 5,408 bytes at `966cdb13` and last changed on 2026-10-08 (`cb4d63a4`), before the 11-04 install.

**SESSION CHECK:** `stat -c '%U:%G %a %s %y' /etc/duplicati/env` and `wc -c util/systemd/duplicati-env.contract`, metadata and
the repository copy only (the installed file is never read): `root:duplicati 640`, and equal sizes.

### 3.2 P1 step 4, part 1: confirm everything in the in-tree escrow is held elsewhere (pcalnon shell)

State (read 2026-11-26): the in-tree escrow `/mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys` is still present,
`770 pcalnon:duplicati`, mtime 2026-08-29. Its sibling `/mnt/Backups/Ubuntu/_yamaguchi_keys` is `700 pcalnon:pcalnon`, mtime
2026-11-05. The copy-out ran in Phase C (Line 8: `cmp` SAME, files `0600` [A:305]). Since then Phase D step 9's escrow wrote
the settings key to the sibling [A:389; util/key_escrow.bash:52-54], and the passphrase tool rewrites the sibling's `env` and
README [util/key_escrow.bash:27-31] (the misnamed stub ran it, finding 30 [A:459]). So bytes may now differ where values
agree, and the value check is the reconcile tool's.

```bash
cd ~/Development/python/Juniper/juniper-ml
ls -la --time-style=full-iso /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys /mnt/Backups/Ubuntu/_yamaguchi_keys
#   names, modes, sizes and times: paste them
diff -rq /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys /mnt/Backups/Ubuntu/_yamaguchi_keys; echo "diff exit=$?"
#   no line "Only in /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys…": such a line is a file never copied out; stop
#   expected: "Only in /mnt/Backups/Ubuntu/_yamaguchi_keys: duplicati-settings-key", "Files …/env and …/env differ" (388 B against
#   519 B on 2026-11-26), perhaps "Files …/README.md and …/README.md differ" (both are the escrow tool's template, whose only field
#   is its date: no judgment needed [util/ad-hoc/yamaguchi_key_escrow.py:53, 259-261]), and "diff exit=1"; "diff exit=2" or a
#   "diff: …: Permission denied" line: stop
sed -nE 's/^[[:space:]]*(export[[:space:]]+)?([A-Za-z_][A-Za-z0-9_]*)=.*/\2/p' /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys/env
#   the names of the uncommented NAME=value lines only (no value while each assignment is one line). Expected: PASSPHRASE and
#   PASSPHRASE_OLD, the two names the reconcile line below judges [util/ad-hoc/2026-10-10_s7_env_reconcile.py:47-48]; any other name holds a
#   value no line below judges: stop, and the Overtoad rules before any rm
awk 'NF && !/^[[:space:]]*(export[[:space:]]+)?[A-Za-z_][A-Za-z0-9_]*=/ {n++} END {print "lines the sed does not list:", n+0}' /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys/env
#   a count only: 0 when the file holds nothing but assignments. Any other count is a comment, a "NAME = value" line (the
#   reconcile tool's pattern admits one [util/ad-hoc/2026-10-10_s7_env_reconcile.py:49]; the sed does not) or a value's
#   continuation, and each can hold a value no line below judges: stop; the Overtoad reads those lines in place, never pasted,
#   and rules before any rm
python3 util/ad-hoc/2026-10-10_s7_env_reconcile.py /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys/env ~/.config/duplicati-backup/env; echo "reconcile exit=$?"
#   PASSPHRASE and PASSPHRASE_OLD each end "| equals live credential file=True (live assignments: 1) -> SAFE TO REMOVE";
#   "VERDICT: remove the file (the file only)"; reconcile exit=0
#   a line with "equals live credential file=False" is SAFE, if at all, by the 2026-08-25 fingerprint alone: that value is not in the live
#   file, so not in the sibling either (the next line's MATCH makes the sibling equal the live file); stop, and the Overtoad
#   rules before any rm
bash util/key_escrow.bash passphrases; echo "escrow exit=$?"
#   "passphrase escrow … MATCH" (paste the word, not the hash); escrow exit=0
```

- The reconcile tool asks whether each value is held elsewhere [util/ad-hoc/2026-10-10_s7_env_reconcile.py:27-29], and its
  first argument may be any file [:31-34]. It was written for the S-7 file, and its messages still say so [:95-112]. It judges
  `PASSPHRASE` and `PASSPHRASE_OLD` only [:110].
- `key_escrow.bash passphrases` compares the sibling's `env` with `~/.config/duplicati-backup/env` by sha256, and changes
  nothing without `--execute` [util/key_escrow.bash:27-31, 236-237].

**SESSION CHECK:** `stat -c '%U:%G %a %y %n' /mnt/Backups/Ubuntu/Dropbox/Backups /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys /mnt/Backups/Ubuntu/_yamaguchi_keys`:
the 2026-11-26 reading for the two escrows, and `Backups/`'s owner and mode, which decide whether pcalnon can remove the
folder in §3.3.

### 3.3 P1 step 4, part 2: delete the in-tree copy (pcalnon shell; on the Overtoad's sign-off)

Gate: §3.2 as expected, OI-4 ruled (this `rm`, or a `shred` first: the first bullet below), and the Overtoad's sign-off,
recorded verbatim in the running record before the `rm`. This is the
first exception the assessment's §6.0 item 5 names, "the one escrow copy, on Overtoad sign-off, in P1 step 4" [A:216], and
D's "delete the in-tree copy **only on Overtoad sign-off**" [D:2907].

```bash
rm -r /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys; echo "rm exit=$?"
#   rm exit=0; "Permission denied" means Backups/ is not what §3.2's stat read: stop
dropbox status
#   "Up to date" once the client has synced the deletion ("Syncing" first is normal; re-run until it settles)
```

- D says delete, not shred [D:2907]. Whether to `shred` inside the synced tree first is OI-4: an overwrite is new content the
  client would upload (an inference), and `shred` cannot promise an overwrite on journaling ext4 (finding 30 [A:460]).
- The unit masks the path with a `-` prefix [util/systemd/duplicati.service:112], so its absence does not fail the next start
  (a path the namespace names must exist or carry `-` [RD:276]).
- The deletion reaches the cloud as a deleted file, restorable for the plan's retention window [D:1834]. §3.4 removes it there.

**SESSION CHECK:** `stat /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys 2>&1 | head -n 1` reads "No such file or
directory", and the sibling's `stat` is unchanged from §3.2. AC-7's third clause, "`_yamaguchi_keys/` outside the Dropbox
root" [D:2958], now holds; AC-7 itself waits (§5).

### 3.4 P1 step 4, part 3: "Delete forever" and the account audit (the Overtoad, on dropbox.com)

No command. The Overtoad deletes the `Backups/_yamaguchi_keys` folder forever on dropbox.com, then audits the account: 2FA,
linked devices, third-party apps, plan retention [D:507; D:2907-2909].

- The Overtoad reports, without values: the folder deleted forever (yes or no); 2FA on (yes or no); linked devices and
  third-party apps (a count each, and whether any is unrecognized); the plan's retention window, 30 or 180 days [D:1834],
  which §6 step 8 needs (OI-10).
- `_yamaguchi_records/`: D asks for it to be excluded "too if it lists paths" [D:2909]. The Overtoad looks and says whether it
  does (OI-3).

**SESSION CHECK:** none possible; the session records the answers.

## 4. P2: the route-independent items (the assessment's §6.5 item 2 [A:588]; D §8 P2 [D:2916-2923])

D's step 2 is deferred by ruling 1 (§5), except its Dropbox restart, which needs no step (§4.2). Steps 1 and 3 to 6 follow.
Three of them need no owner step today (read 2026-11-26), and their session checks stay; ruling 7 gives step 4 one once its pull
request lands (§4.4). Ruling 6 adds two route-independent pull requests (§4.7). Their place here, under P2, is this
document's, since ruling 6 named no part of Phase E for them; §6 waits for neither them nor §4.4's (ruling 9, OI-26).

### 4.1 P2 step 1: the data folder (root shell)

```bash
stat -c '%U:%G %a %n' /home/duplicati/.config/Duplicati /home/duplicati/.config/Duplicati/*
#   duplicati:duplicati 700 for the folder, and 600 for each file (D §8 P2 step 1 [D:2918])
```

A `660` file or a `760` directory is the interim `UMask=0017`, under which the service creates exactly those [A:439]. Record it
and change nothing: the server writes the next one the same way until the umask returns (§5; §9 item 3). The `0700` folder is
the one the server itself requires [util/install_duplicati_service.bash:348-356].

**SESSION CHECK:** `stat -c '%U:%G %a %n' /home/duplicati/.config/Duplicati` reads `duplicati:duplicati 700` (`/home/duplicati`
and its `.config` are `755`, read 2026-11-26); the files behind the folder are not visible, so the session reads the pasted lines
against D §8 P2 step 1.

### 4.2 P2 step 2's Dropbox restart: no step

D asks for Dropbox to be restarted in a session carrying gid 139 [D:2919]. The daemon has carried gid 139 since the 11-17 boot
(finding 43 [A:503]; read 2026-11-26).

**SESSION CHECK:** `command grep ^Groups /proc/"$(pgrep -x dropbox | head -n 1)"/status` lists 139 (D §7.4's check [D:1813]).

### 4.3 P2 step 3: the snapshot lane: nothing beyond §2.2

AC-6 passed: the snapshot has fired daily since 11-08, and the 11-14 fileset holds it [A:414]. It fires at 12:45 UTC since
11-15 [A:394; D:3151]. §2.2 installs 1.2.1, whose closing message names the 13:00Z slot [A:512].

**SESSION CHECK:**

```bash
systemctl list-timers yamaguchi-server-db-snapshot.timer --no-pager
#   NEXT at 06:45 CST (12:45 UTC; list-timers prints local time)
ls -la --time-style=full-iso ~/.local/state/duplicati-server-db/
#   the snapshot's mtime is the latest fire, 06:45 -0600, which is 12:45 UTC (ls prints local time)
journalctl -u yamaguchi-server-db-snapshot.service --since today -o cat --no-pager | command grep -c '13:00Z'
#   1, once §2.2 has run and the day's fire has come
```

### 4.4 P2 step 4: the watchdog: no step until ruling 7's pull request

Done: the drop-in reads `YAMAGUCHI_BACKUP_ID=2` (deployed 2026-10-05 [A:345]; read 2026-11-26), the timer moved to 20:00 local
on 11-15 (juniper-ml#2583 [A:396; A:400]), and the `--backup-id 999` test fired `JOB_MISSING` on 11-15 [A:399]. Finding 44
stands: the unit runs the primary checkout's copy [A:504-505], which §2.2's pull updates. D's step 4 is also "Watchdog
changes (§7.6)" [D:2921], and D §7.6 puts the watchdog's conversion to an installed copy in P2 [D:1943]. It has not been made:
the repository's unit still runs the primary checkout's script [util/systemd/yamaguchi-watchdog.service:20]. Ruling 7 makes it a
P2 item: a pull request gives the watchdog an installed copy outside the checkout, points its unit at it and has the deploy script
install it, and this section gains that step when the pull request lands (OI-21). That deploy starts the watchdog too (below).
D §7.6 also
asks for the deploy script after every sync of the primary [D:1941-1942]; the installed units equal `main`'s and the id is
unchanged (read 2026-11-26), so §2.2's pull needs none, and a redeploy would start the watchdog
[util/ad-hoc/yamaguchi_watchdog_deploy.bash:117], one of AC-5's records (F-1).

**SESSION CHECK:**

```bash
[ "$(systemctl --user show yamaguchi-watchdog.service -p Environment --value)" = "YAMAGUCHI_BACKUP_ID=2" ] && echo "watchdog Environment: the job id only, 2" || echo "watchdog Environment: not the job id alone (not printed): stop"
#   watchdog Environment: the job id only, 2 (compared, not printed: §0; the deploy script prints the same property
#   [util/ad-hoc/yamaguchi_watchdog_deploy.bash:123])
systemctl --user list-timers yamaguchi-watchdog.timer --no-pager
#   NEXT at 20:00 local
tail -n 3 ~/.local/state/duplicati/server-watchdog.log | cut -c1-140
#   the newest checks; AC-5 wants three consecutive OK days [D:2956]
```

### 4.5 P2 step 5: AC-12: no step

`systemd-analyze security duplicati.service` read 1.7 on 11-25, on the interim unit [H25:58]. The gate is 2.0 [D:2963], and
Phase D recorded `PASS` at 1.7 with 15 unset rows, all in D's note AC-12a set [A:419; D:2973-2975]. D wants the score in the
record [D:2922].

**SESSION CHECK** (after §2.1, whose drop-in changes the unit):

```bash
systemd-analyze security duplicati.service --no-pager | tail -n 1
#   the overall exposure, 1.7 OK: at or below 2.0
systemd-analyze security duplicati.service --no-pager | command grep -c '✗'
#   15, every one in D's note AC-12a set [D:2974-2975]
```

### 4.6 P2 step 6: AC-9, the reboot test

AC-9 wants the service back within 60 s of boot, the job present, and the next scheduled run fired unattended [D:2960]. The
11-17 reboot is evidence, not the test: it had a graphical login, and no run of the check is recorded [A:417].

**Hazards, first.**

1. **Not during a backup run.** The job starts at 13:00 UTC daily [D:2953]. Runs have taken from 1 h 41 m to about 30 h
   (finding 41 [A:488-489]), the 11-25 run about 12 h 45 m (read 2026-11-26), and the 11-27 to 11-29 runs 5 h 50 m, 3 h 26 m
   and 3 h 03 m (§2). `pre` asks for `ActiveTask: null` and an
   empty queue [util/ad-hoc/yamaguchi_reboot_verify.bash:73, 85].
2. **AC-1's clock resets.** AC-1 wants `NRestarts=0` over 24 h [D:2952]; the 11-17 reboot reset it, and it read `PENDING`
   that day [A:409]. The two stops and starts of 11-28 and 11-29 reset it too (§2, OI-27).
3. **Dropbox's polkit prompt after login: decline it.** The client's fix-permissions helper re-owns the whole Dropbox root to
   uid 1000 through `pkexec`, and each run needs an admin password typed into a polkit prompt (read 2026-11-26). Finding 43's
   re-own of all 31 `duplicati`-owned volumes [A:502] ran because a prompt was approved (an inference, read 2026-11-26: the journal's
   helper lines read `Executing command`, which `pkexec` logs only once authorized; `/etc/polkit-1/rules.d` is unreadable to
   pcalnon, so a local rule is not excluded); approving one again re-owns
   every volume written since.
4. **No graphical login before `post`.** The script asks whether the lane comes back without one, and `post` must run without
   one [util/ad-hoc/yamaguchi_reboot_verify.bash:6, 10, 90]. Use a text console or SSH (OI-2).
5. **Never reboot while `systemctl show duplicati.service -p NeedDaemonReload` reads `yes`.**
6. **AC-5's day (F-1).** `post` forces a watchdog run [util/ad-hoc/yamaguchi_reboot_verify.bash:122-129], and AC-5 counts a
   day only if every record of it reads `OK` and none reads `RUNNING` [util/ad-hoc/yamaguchi_acceptance_probe.py:467-469;
   D:3140-3141]. A forced record of `UNREACHABLE` (the server not yet listening), `PAUSED_WITH_QUEUE` (a slot due inside the
   startup pause) or `RUNNING` ends the streak [util/ad-hoc/yamaguchi_watchdog.py:25-31, 44-45]. Reboot only after the probe has read AC-5
   `PASS`: at the earliest its first run after the third consecutive `OK` check. The 11-26 check read `ALERT NOT_SUCCESS` and
   restarted the count (§2), and the 11-29 20:00 CST check, the third, read `OK OK`: so that is the timer's run at 17:30 CST
   on 11-30 (23:30Z), or §2.2's deploy, which runs the probe too, if it comes first. The probe
   groups the watchdog's records by their local date and counts back from the newest day
   [util/ad-hoc/yamaguchi_acceptance_probe.py:457, 470-474; util/systemd/yamaguchi-acceptance-probe.timer:10], so a forced record
   made between a day's 20:00 CST check and midnight joins that day, and one made after midnight, before the probe's 17:30 CST
   run, is the newest day, the one the count starts from. Run `post` only
   once port 8300 listens. Passing first does not protect the streak afterwards: the probe judges the current streak
   [util/ad-hoc/yamaguchi_acceptance_probe.py:470-488], so a bad forced record after AC-5 has passed re-opens AC-5 and restarts
   P4's seven days (§7.1).
7. **Two clocks to keep clear of.** The watchdog's timer (20:00 local, `Persistent=true`) fires at boot when the machine was
   down across 20:00 [util/ad-hoc/yamaguchi_reboot_verify.bash:34-38], perhaps before the server listens. The server holds a
   30-minute startup delay [util/ad-hoc/yamaguchi_reboot_verify.bash:47-49]; a pause with an empty queue reads `OK`, but a run
   that comes due inside it reads `PAUSED_WITH_QUEUE` [util/ad-hoc/yamaguchi_watchdog.py:52-55]. So neither 20:00 local nor
   13:00 UTC may fall between the shutdown and 30 minutes after the boot: a start after a missed slot queues the overdue job at once
   [A:390; A:432], inside the pause, and `pre` says not to reboot across the next run [util/ad-hoc/yamaguchi_reboot_verify.bash:76].
8. **Step A first.** Its drop-in lives in `/etc` and applies at the boot's start; its `ionice -u` reached the running
   process only [H24:93]. Without §2.1 the unit comes back in the idle class (an inference from where each lives).
9. `sdc4` is not in fstab and will not remount: expected [util/ad-hoc/yamaguchi_reboot_verify.bash:50-54].
10. A reboot ends everything else the host is running too; the Overtoad picks the time.

**Before the reboot (pcalnon shell):**

```bash
cd ~/Development/python/Juniper/juniper-ml
date -u
#   the time now: neither 13:00 UTC nor 02:00 UTC (20:00 CST) may fall between the shutdown and 30 minutes after the boot
#   (hazard 7); if one would, do not reboot now
journalctl --user -u yamaguchi-acceptance-probe.service --since -1d -o cat --no-pager | command grep -E '^AC-5 ' | tail -n 1 | cut -c1-200
#   a line beginning "AC-5     PASS" (hazard 6); anything else (PENDING, FAIL, ERROR, or no line): do not reboot, and say so
systemctl show duplicati.service -p NeedDaemonReload -p ActiveState -p NRestarts --no-pager
#   one per line, in systemd's order: ActiveState=active, NeedDaemonReload=no, NRestarts=0; NeedDaemonReload=yes: do not
#   reboot, and say so
bash util/ad-hoc/yamaguchi_reboot_verify.bash pre
#   paste the boot time, the ActiveTask and queue lines and the last line only (the job's own lines may carry its TargetURL)
#   ActiveTask null, an empty queue, then "If ActiveTask is null, you are clear to reboot."
```

Then reboot the host the Overtoad's usual way (no source here names the command). At the login screen, do not log in
graphically: open a text console or an SSH session.

**After the boot (pcalnon shell, text console or SSH):**

```bash
cd ~/Development/python/Juniper/juniper-ml
systemctl is-active duplicati.service; ss -ltn | command grep -c ':8300 '
#   active, then 2 (127.0.0.1 and [::1], as Phase D counted for its trial port [RD:231]); anything else: wait a minute and
#   run this line again, and do not go on until both read so
```

Only once that line reads `active` and `2` (hazard 6: `post` forces a watchdog record, and one made before port 8300 listens
reads `UNREACHABLE` and ends AC-5's streak):

```bash
bash util/ad-hoc/yamaguchi_reboot_verify.bash post; echo "post exit=$?"
#   [1/4] PASS duplicati.service = active
#   [2/4] PASS user bus reachable and the timer is known
#   [3/4] ran yamaguchi-watchdog.service (a "note non-zero exit" is the watchdog's alert: paste it)
#   [4/4] PASS status timestamp is post-boot
#   RESULT: PASS -- the lane survives reboot without a graphical login., four lines of advice, then post exit=0
#   (each [n/4] above is a header line; its verdict follows, indented, after any note or listing lines: "  PASS  duplicati.service = active")
```

Then log in graphically, and decline the Dropbox prompt if one appears (hazard 3).

**SESSION CHECK** (after the graphical login):

```bash
uptime -s
#   the boot time, local and without a zone (the 11-17 boot reads 2026-11-17 15:19:02)
systemctl show duplicati.service -p ActiveState -p NRestarts -p NeedDaemonReload -p DropInPaths -p IOSchedulingClass --no-pager
#   one per line, in systemd's order: ActiveState=active, DropInPaths=…/10-io-class.conf, NeedDaemonReload=no, NRestarts=0,
#   IOSchedulingClass=2
ionice -p "$(systemctl show -p MainPID --value duplicati.service)"
#   best-effort: prio 7
systemctl show duplicati.service -p ActiveEnterTimestampMonotonic --value; systemctl show -p UserspaceTimestampMonotonic --value
#   microseconds since the kernel started: when the unit went active, then when userspace started; their difference is the time
#   from userspace (both properties exist on systemd 259; on the 11-17 boot they read 63860978 and 54293466, [A:501]'s 63.9 s and
#   9.6 s)
command grep ^Groups /proc/"$(pgrep -x dropbox | head -n 1)"/status
#   includes 139
journalctl -b -o cat --no-pager | command grep 'chown -h -R' | command grep -c 'Executing command'
#   0: no re-own ran this boot (pkexec logs a run as "<user>: Executing command [USER=root] … [COMMAND=…]"; the 11-17 boot holds
#   exactly one such line, at 21:23:21Z)
journalctl -b -o cat --no-pager | command grep 'chown -h -R' | command grep -c -E 'Request dismissed|Not authorized'
#   the declined prompts: any count is hazard 3's decline, not a re-own (pkexec logs a refusal in the same format, command line
#   included: inferred from its format strings; no refusal is in this host's journal to show it)
tail -n 3 ~/.local/state/duplicati/server-watchdog.log | cut -c1-140
#   the forced run's record reads OK
```

The next day, the 13:00 UTC run fires unattended and ends `Success` (the probe's `RUN` line; the 20:00 watchdog line), as the
script asks before the criterion closes [util/ad-hoc/yamaguchi_reboot_verify.bash:157-160]. AC-9 passes on `post`'s
`RESULT: PASS`, the service up within 60 s (OI-1), AC-2's next read, and that run. AC-1 reads `PENDING` until 24 h after the
boot [A:409]; its next `PASS` is read with them.

### 4.7 Ruling 6: the owner list and the polkit rule: OPEN (OI-25)

Two route-independent pull requests, neither written yet, so this section gives no command:

- **The probe's owner list.** The probe judges each tree's owners against a list of acceptable owners per tree and
  reports any owner not on it. Today its `MODES` line reports the destination's (kind, mode, owner) classes as `INFO` only
  [util/ad-hoc/yamaguchi_acceptance_probe.py:58, 1016-1027]. Which trees, which owners (the 31 volumes re-owned to `pcalnon` on
  11-17 [A:502] among them), and the verdict an owner off the list gets are the pull request's (OI-25).
- **The polkit rule.** A local rule in `/etc/polkit-1/rules.d`, which the Overtoad installs, refuses the Dropbox helper's
  whole-root re-own (§5 item 1 gives its command line). pkexec(1) says not to use `command_line` "for any security checks, it is
  not secure", and gives no reason. A rule that refuses on it fails open: if the helper's command changes, it stops matching
  and the prompt returns (§4.6's hazard 3 then applies as it does today). Its match and its test are the pull request's (OI-25).

## 5. What waits for the offsite route (ruling 1)

Deferred until the route is designed:

- **D §8 P2 step 2, D-14's permission step**: `util/ad-hoc/2026-09-21_backup_destination_permissions.bash` [D:2919], first on a
  scratch directory on `sda1`, and only while `dropbox status` reads up to date [D:1760-1766]. The destination's `+` is an
  xattr, not an ACL [A:588].
- **The unit's return to `UMask=0027`** [D:3144-3145; util/systemd/duplicati.service:17-19]. The host runs the interim `0017`
  [A:438].
- **AC-7** [D:2958], which reads `FAIL` as ruled until the offsite copy goes another way [A:655].

What waits with them:

- Every run of `util/install_duplicati_service.bash`, which would put `0027` back [A:438; D:3156-3157]. So do the two Phase E
  rulings the Phase D runbook owes, if they are made through it: its §4's `PrivateTmp=disconnected` or a `TMPDIR=` line in the
  contract [RD:491-495], and its §5's AC-14 remedy, `--log-console --log-level=Warning` or a re-pointed count [RD:506-511].
  Neither ruling needs the installer. A `TMPDIR=` line goes into `/etc/duplicati/env` by hand (OI-19's wording), with the env
  contract changed to match: the contract is outside the blessed set and is installed only when absent
  [util/install_duplicati_service.bash:117-118], so no installer run carries the line to the host, and §3.1's `cmp` compares
  the two copies. A re-pointed count changes no installed file;
  `PrivateTmp=disconnected` and `--log-console` change blessed files [RD:493; RD:507], but either can go in by hand, as a
  drop-in like §2.1's or as a single file installed by hand [A:438]. Both rulings are owed to Phase E [RD:479, 491; A:421] (OI-19,
  OI-20), and `--log-console` needs an AC-8 check first [RD:509-511] (F-12).
- Step A's drop-in, removed when the unit returns to `0027` [H24:94-95].
- Q8: `_yamaguchi_retention_aside` stays where it is; "the exposure is a rename only, and Phase E's D-14 permission step
  closes it" [A:672]. The step's lines that touch it are the mount parents' [util/ad-hoc/2026-09-21_backup_destination_permissions.bash:20-21],
  which do not depend on the route and leave `/mnt/Backups/Ubuntu` pcalnon's [D:1738], so pcalnon keeps the rename (OI-22).
- The permission script's escrow branch [util/ad-hoc/2026-09-21_backup_destination_permissions.bash:30-40], which finds
  nothing once §3.3 has run.
- D-13, ruled 10-25 (D's recommendation stands: the Dropbox root syncs nothing but `Backups/` [D:3002; A:625]), whose gate
  is Phase E [A:603]: the root's policy is the route's.
- The removal of `/mnt/Backups/Ubuntu/.dropbox-dist` (§7.6), an unused second Dropbox client owned `duplicati` [D:2220-2221]:
  item 5 below names a second client under a dedicated uid as a candidate.
- The P2 re-checks D orders after its step 2, which run here on the interim unit: the snapshot lane "once P2's changes are
  in" [D:2920], AC-12's score (its `UMask=` row is in note AC-12a [D:2975]) and AC-9's reboot [D:2923]. Each is read again
  after the route's installer run.

Until then the unit writes `660 duplicati:duplicati` volumes, which sync; the 31 volumes re-owned on 11-17 stay
`pcalnon`-owned [A:502] until §6's swap rewrites every volume (OI-9); and, until §4.7's polkit rule is installed and whenever it fails open, the Overtoad declines Dropbox's polkit prompt at each client start. §6's swap does not wait for
the route (ruling 4): step 7 gives the new set an owner and mode that sync on this interim layout, and the route re-modes it
later (F-11, OI-9).

**The investigation the note asked for** (read 2026-11-26):

1. **The direct answer: there is no per-tree owner setting.** Dropbox documents none for its Linux client, and none that
   scopes or retargets its fix-permissions helper (help.dropbox.com, searched 2026-11-26; community threads only). The
   helper's command at the 11-17 boot (journal, `pkexec`):
   `/bin/sh -c 'chown -h -R -- "$1" "$2"; chmod -R -- "u+$3" "$2"; echo Done' sh 1000 /mnt/Backups/Ubuntu/Dropbox rwX`. It is
   one recursive re-own of the whole Dropbox root to uid 1000, with no per-tree scope. Finding 22 records the same form on
   11-10 [A:435].
2. No Dropbox polkit action is installed. The helper uses `org.freedesktop.policykit.exec`, whose implicit authorizations are
   `auth_admin` for any, inactive and active, so without a local rule each re-own needs an admin password typed into a polkit
   prompt (an inference: `/etc/polkit-1/rules.d` is not readable to pcalnon). A local rule can refuse that exact command
   line, which pkexec hands to rules as the action's `command_line` (pkexec(1), which adds "do not use this for any security
   checks, it is not secure" and gives no reason; a refusing rule matched on it fails open: it stops matching if the helper's
   command line changes, and the prompt returns); declining the prompt does the same by hand.
3. On this host write permission, not ownership, decides sync: `660 duplicati:duplicati` volumes sync (the probe's AC-7
   `PASS` since 11-17), and `640 duplicati:duplicati` volumes read `unsyncable` even with the daemon carrying gid 139
   (finding 22 [A:436]; a comparison of counts [A:439]). Why is an inference: the client may keep its own per-file extended
   attribute (help.dropbox.com/sync/extended-attributes lists `user.com.dropbox.attributes` among those it syncs on Linux, but
   does not say the client writes one on every file), and setting a `user.*` attribute needs write permission on the file
   (xattr(7)).
4. **This document's reading, whose premises ruling 5's question gave, though the reading itself was not asked (OI-24):** whoever runs the client must be able to write what it
   syncs, so "acceptable owner(s) per directory tree" becomes "which uid may write each tree". Any write grant to pcalnon is
   D-14's rejected exposure [D:1744-1749]. D-14's purpose is that a cloud-side deletion fails loudly instead of reaching the
   master [D:1744-1757]: a client that can write the master's directories carries such a deletion into it, whichever uid runs
   the client. A file-write grant without directory write would refuse the deletion but still allow an overwrite in place
   (untested on this client).
5. Candidate directions for the route's design (OI-24). Ruling 6 adopts the first as route-independent work (§4.7), and ruling 5
   asks for a detailed study of the second (its architecture, normal operations, risks and guardrails), which this document
   leaves to a document of its own (`notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md`).
   Ruling 8 runs the five trials that study's §0 names (T-1 to T-4 and T-13) before any direction is ruled, so the route stays deferred (ruling 1). The four: a local polkit rule refusing the re-own, with a list of
   acceptable owners per tree that the probe checks (route-independent); a second client instance under a dedicated uid with a
   named-user ACL granting file write and no directory write (item 4); the mirror, offered on 2026-11-26 as the recommendation;
   and a one-way upload, for which D-3's own candidates are `duplicati-sync-tool` and Duplicati's native Dropbox backend from a
   job that owns the copy [D:2992], neither studied here. Duplicati's documentation describes the sync tool as a one-way copy between two backends that, under `--retention`, renames rather than deletes
   what the source no longer holds (docs.duplicati.com, read 2026-11-26).

## 6. D §10.2: the D-2 rotation, then O-9's second pass (the assessment's §6.5 item 3 [A:589])

The criteria: access to backup data is never lost, and the new passphrase does not leak; none of it is a session's to execute
[D:3161-3163]. The mechanism is the RecoveryTool's `recompress` verb, read from its assembly and never run [D:3165-3177]. Its
three hazards: `--reupload` deletes the originals; the local database must be deleted before and recreated after; and
`--new-passphrase=` on argv is world-readable [D:3183-3196].

**What this runbook can do.** Steps 1 and 2, and step 4's measurement, are written below. Steps 3 and 5 to 8, the history wipe
and O-9's pass have no command in any source, and several are design questions (OI-5 to OI-12). They wait for a validated
design PR before step 3 runs (§9 item 5); they do not also wait for §4.4's and §4.7's pull requests (ruling 9, OI-26).
Ruling 4 (§1) runs them before the route, on the interim layout.

### 6.1 Step 1: SMART and the current set's drill: done

SMART `PASSED` on 2026-09-23 [D:3215-3227]. The drill half is AC-4's first drill [D:3238-3248], which passed on 2026-11-15 at
01:53:01Z on the 09-18 fileset [A:397; A:412].

### 6.2 Step 2: the leaked copies are gone (pcalnon or root shell)

The gate: S-2, S-3 and S-7 counts read zero on D §6's labels, case-sensitively, and S-6 holds no unexpired token [D:3201].

Already true: the S-7 file was removed in Phase C (Line 7 [A:304]); the live contract holds no key (§3.1 [A:388; A:416]); and the
moved-aside `.env` was shredded at Phase D step 9 [A:389], so this gate does not wait on P4 (read 2026-11-26). The journal
was last counted between 11-03 and 11-04, before the hardening, and syslog not since logrotate pruned its copies [A:379; A:416;
A:26], so the Overtoad counts both again before the rotation, and again immediately before step 3 runs, since D's gate holds
"before proceeding" [D:3198; D:3201] and step 3 waits for a design PR:

```bash
journalctl --no-pager -o cat | command grep -c 'LINE: "'                  # 0
journalctl --no-pager -o cat | command grep -c 'Exporting Environment'     # 0
journalctl --no-pager -o cat | command grep -c 'Settings Encryption Key:'  # 0
journalctl --no-pager -o cat | command grep -c 'PASSPHRASE='               # 0
journalctl --no-pager -o cat | command grep -c 'signin.html'               # 0
zgrep -c 'LINE: "' /var/log/syslog*                    # 0 for every file
zgrep -c 'Exporting Environment' /var/log/syslog*      # 0 for every file
zgrep -c 'Settings Encryption Key:' /var/log/syslog*   # 0 for every file
zgrep -c 'PASSPHRASE=' /var/log/syslog*                # 0 for every file
zgrep -c 'signin.html' /var/log/syslog*                # 0 for every file but /var/log/syslog.1.gz:1 (2026-11-26; below)
```

- The labels are D §6's [D:464-466; D:482-487] and AC-8's [D:2959]. The count is case-sensitive: wrapper v2 logs a
  lower-case `settings encryption key:` line that is no leak [D:3201; RD:515-516]. Glob the syslog set, never name a file
  [D:473-475]. `zgrep` (gzip 1.14) reads the plain files beside the `.gz` ones and prints a `name:count` line for each (a scratch
  test, 2026-11-26); a file it cannot read still prints `name:0`, after a `gzip: …: Permission denied` line. Nothing in this block
  needs root here: pcalnon (`adm`) reads all 52 journal files and all 15 `syslog*` files (2026-11-26).
- A pipe into `grep -c` keeps no capture. A capture large enough to count is itself a second copy, deleted by the session that
  made it [D:476-478; D:554].
- A non-zero count is a new exposure with its own row in D §6, not a reason to scrub [D:3086-3088]: stop, and the Overtoad
  rules. A non-zero `signin.html` count needs its lines' dates, with no token pasted: a token expires, and the gate counts only
  unexpired ones [D:487; D:3082-3083].
- **Known on 2026-11-26:** `/var/log/syslog.1.gz`, whose lines run from 2025-08-31 to 2025-09-07, holds one `signin.html` line,
  from `duplicati-server` at 2025-08-31T04:48:47-05:00 (dated by its timestamp field alone; no token read). It is not one of D §6
  S-6's five of 09-19 and 09-20 [D:487], and the 11-03 count [A:379] read the journal only. The journal (retained from
  2026-11-09) counts 0. Whether that line is a new S-6 row is the Overtoad's ruling before the rotation (OI-23).

**SESSION CHECK:** `stat ~pcalnon/Development/python/Juniper/juniper-ml/.claude/worktrees/curious-plotting-hummingbird/.env 2>&1 | head -n 1`
reads "No such file or directory" (the file only: that worktree is never swept [D:512]); the session reads the ten pasted
counts.

### 6.3 Step 3: mint the new passphrase: OPEN (OI-5)

D: "Mint the new passphrase; place it at `/etc/credstore/duplicati-passphrase` root:root 0600", "never in `.env`, never on
argv, never echoed" [D:3202], a value distinct from the settings key [D:3049-3052]. There is no owner block yet. The mint is
easy; its custody is not designed (F-8):

- the drill driver and the finish tool read the passphrase as the `PASSPHRASE=` line of `~pcalnon/.config/duplicati-backup/env`
  [util/ad-hoc/2026-11-09_ac4_restore_drill.py:43-44, 259-260; util/ad-hoc/2026-11-11_phase_d_finish.py:992], not from a bare
  credstore file;
- `util/key_escrow.bash` escrows the settings key [util/key_escrow.bash:52-54] and checks the passphrase copy against that
  credential file [util/key_escrow.bash:27-31, 66-67]; nothing escrows `/etc/credstore/duplicati-passphrase`;
- the unit loads one credential, the settings key [util/systemd/duplicati.service:28]. The job's passphrase lives in the
  server's database and changes in the job's editor (the A2 path's form [A:562-563]), a UI save that carries finding 20's
  hazard [A:431-432];
- D wants the generator and the length recorded [D:1818-1819].

The proposed form, once OI-5 is settled, is the settings key's [RD:93; RD:380] at D's path:
`test ! -e /etc/credstore/duplicati-passphrase && ( umask 077; openssl rand -base64 48 | tr -d '\n' > /etc/credstore/duplicati-passphrase )`,
which gives 64 characters (a scratch run, 2026-11-26: 64 bytes, mode 600, one base64 line, no newline). With the file
present it prints nothing and exits 1. If `openssl` fails, its error goes to stderr, but it still leaves an empty `0600` file
that every retry then skips, and the pipeline exits 0 (`tr`'s status). The block that runs it needs a check line after it:
`stat -c '%U:%G %a %s' /etc/credstore/duplicati-passphrase`, expecting `root:root 600 64`.

### 6.4 Step 4: measure the set (root shell, reads only); the staging copy is OPEN (OI-6)

```bash
du -sh /mnt/Backups/Ubuntu/Dropbox/Backups/Yamaguchi /mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_frozen_20260826
#   the live set, and the frozen set (811 volumes, 196 GiB in D [D:500-504])
ls /mnt/Backups/Ubuntu/Dropbox/Backups/Yamaguchi | wc -l
#   the file count: 877 on 09-21 [D:3203; A:736], 1,018 on 11-22 [A:415], 1,024 on 11-24 (the probe's census, read 2026-11-26)
df -h /
#   Avail on /: 264 G on 2026-11-26
```

- D sized staging at about 203 GiB against 376 GiB free [D:3203; D:3232], and the assessment at 357 G free [A:589]. On
  2026-11-26 `/` (`nvme0n1p5`, 716 G) has 264 G free, and `/mnt/Backups` (`sda1`) 3,042 G (read 2026-11-26). The probe's daily
  census records the set's size: 252,057,774,864 B (about 234.7 GiB) in 1,024 files at 23:30Z on 11-24, against
  242,431,217,160 B on 11-15, about 1 GiB a day [util/ad-hoc/yamaguchi_acceptance_probe.py:995-1003; its journal, read
  2026-11-26]. The copy alone leaves about 29 GiB of `/` (F-4).
- The gate: the set, plus what `recompress` downloads into its `<localfolder>` (the whole remote storage, about the set again:
  §6.5), must fit on `/`. If it does
  not, the Overtoad rules where staging goes; D rules out `sda` (one failure domain with the original) and `/home` (inside
  the source) [D:3228-3237].
- O-9's pass follows the first pass's cleanup: both sets at once need 399 GiB [D:503-504].
- **OI-6, the staging copy itself**: its directory and owner; the copy and its manifest ("per-file hashes match the source"
  [D:3203]); and whether the job is held from step 4 to step 7. D's table does not say, and a backup that runs after the copy
  is missing from the staged set, so the swap would drop it (F-3).

**SESSION CHECK:** `df -h /`, and `stat -c '%y' /mnt/Backups/Ubuntu/Dropbox/Backups/Yamaguchi` (when the destination last
changed).

### 6.5 Steps 5 to 8: OPEN (no commands)

| D §10.2 step [D:3204-3207] | Its gate | Open item |
| --- | --- | --- |
| 5. `recompress … --reencrypt --new-passphrase` against the staging copy only | exit 0, and every volume re-encrypted | OI-7 |
| 6. Recreate the local database against staging; restore-drill from staging | a drill passes on the new passphrase | OI-8 |
| 7. Swap staging in as the live destination | the old set kept untouched until step 6 has passed; the Overtoad's sign-off recorded first (a move under `/mnt/Backups/Ubuntu/` that the assessment's §6.0 item 5 does not list [A:216]) | OI-9 |
| 8. Delete forever the old ciphertext server-side | only after step 7 is verified, and on the Overtoad's sign-off | OI-10 |

What no source gives:

- **OI-7 (step 5).** The RecoveryTool's executable: no source names one, only its assembly
  [util/ad-hoc/2026-09-22_recoverytool_verbs.py:27]; the host's `/usr/bin` lists `duplicati-recovery-tool` (by name only, read
  2026-11-26; never run). Its argv. A channel for the new passphrase other than argv (the third of §6's
  hazards [D:3194-3196]). Whether it reads the current passphrase from `PASSPHRASE` in its environment, as `duplicati-cli` does
  [D:1830]. Where `<localfolder>` goes (it takes the whole remote storage: below). The AES version: O-14 ruled `2` "until the rotation" [A:624], and its
  recommendation was "move to 3 in the rotation and record it" [A:612]. Given: `<targetcompression>` is `zip` [D:1820].
- **OI-8 (step 6).** The Recreate's command and its `--dbpath`; the drill driver's target and a `--cred-file` holding the new
  value. The driver prints a 16-hex prefix of the passphrase's SHA-256 (finding 29 [A:453; A:458]), which on the new
  passphrase is a new fingerprint (F-7).
- **OI-9 (step 7).** Whether the server is stopped or the job held; how the files go back onto `sda1`; their owner and mode
  on the interim layout (ruling 4; `640 duplicati:duplicati` volumes do not sync, `660` do [A:436]; F-11); the job's `DBPath` and passphrase (a UI save,
  finding 20 [A:431-432]); where the old set waits for step 8. Every file changes, so Dropbox uploads the whole set again (an
  inference).
- **OI-10 (step 8).** The plan's retention window (§3.4's answer; 30 or 180 days [D:3207]).

What the session can settle without running anything:
`python3 util/ad-hoc/2026-09-22_recoverytool_verbs.py --grep 'new-passphrase|parameters-file|PASSPHRASE|localfolder'` reads
the assembly's strings and starts no process [util/ad-hoc/2026-09-22_recoverytool_verbs.py:12-15, 46-47]. What strings cannot
settle needs the product's source at tag `v2.4.0.0_stable_2026-09-03`, which Phase D read [RD:243-245].
Run read-only on 2026-11-26, the command prints two answers to OI-7: "The options --parameters-file and --tempdir are
supported." (a candidate channel for the new passphrase other than argv; whether it carries `--new-passphrase` is unproven), and
recompress's step "1) Downloads whole remote storage to `<localfolder>`.", so `<localfolder>` needs about the set's size again,
beside the staging copy (§6.4, F-4).

### 6.6 The history files: OPEN (OI-11)

Ruled 10-28: "Wipe root's and duplicati's shell-history files at the §10.2 rotation" [A:633]; the ruling keeps them "until the
rotation retires any passphrase they hold" [A:639]. The files are root's and duplicati's `.bash_history` and `.viminfo`
[A:280; D:546-547]. Not given: the wipe's form. Whether "at the rotation" means after step 7 (the live set) or after
O-9's pass (the old archive's `PASSPHRASE_OLD` too) the ruling's footnote settles: it keeps them "until the
rotation retires any passphrase they hold" [A:639], so the point follows from which passphrases they hold.

### 6.7 O-9's second pass: OPEN (OI-12)

Ruled 10-25: re-encrypt the frozen set and the old dlists as a second pass of D §10.2 [A:607; A:619]; D's note S-3c says any
action on them lifts D §8's no-move rule for those paths [D:502], so the Overtoad's sign-off is recorded before its swap. The frozen set
`_yamaguchi_frozen_20260826/` is 811 volumes, 196 GiB, under `PASSPHRASE`; the ten old-archive dlists are under
`PASSPHRASE_OLD` [D:499-506]. Not given: the new passphrase for each; how the dlists, which are `.dlist.zip.gpg`
[util/systemd/duplicati.service:45-46] where the live set is AES Crypt [D:1817], are re-encrypted (F-6); which index a drill of
the frozen set reads; and its staging, after the first pass's is cleared (§6.4).

## 7. P4: cleanup (the assessment's §6.5 item 5 [A:591]; D §8 P4 [D:2938-2944])

### 7.1 The gate: seven consecutive successful daily runs [D:2938]

**SESSION CHECK:**

```bash
journalctl --user -u yamaguchi-acceptance-probe.service --since -8d -o cat | command grep -E '^RUN' | cut -c1-200
#   one RUN line per probe run (the timer's 17:30 CST, plus any run by hand). A judged line names the backup and its
#   ParsedResult; a probe that finds a run in progress reads SKIP and names no result (1.5.0; 1.3.0 read "ERROR not judged:
#   log -> 400"), which at runs of about 12 h 45 m was most days; the 11-27 to 11-29 runs (§2) ended before it, and it judged them. Judge the seven days on the watchdog lines below. (`--since -8d`
#   is journalctl(1)'s relative form: "relative times may be specified, prefixed with "-" or "+"".)
tail -n 14 ~/.local/state/duplicati/server-watchdog.log | cut -c1-140
#   seven consecutive OK days
```

OI-13: does a run of an accepted warning class (`OK WARNINGS_ACCEPTED`, which AC-5 counts as `OK` [A:670; A:681]) count as
successful here, and do §6's held days restart the count? Ruling 2 puts P4 after §6, so P4 waits for §6's swap in any case.

### 7.2 P4 step 1: archive `/usr/lib/duplicati/data/`, then remove it (root shell)

D: not as an unencrypted tar inside the source; to a root-only `0700` directory outside the backup source, or an encrypted tar
[D:2940-2941]. The directory is the Overtoad's to name (OI-14); `/root` is on `/`, ext4 and outside the source [RD:418].

```bash
install -d -m 0700 <archive-dir>
tar -C /usr/lib/duplicati -cpf <archive-dir>/usr-lib-duplicati-data.tar data; t=$?; echo "tar exit=$t"
#   tar exit=0; any other exit: stop (a file tar could not read is missing from the archive, and the compare below does not
#   report a missing file)
tar -C /usr/lib/duplicati --compare -f <archive-dir>/usr-lib-duplicati-data.tar; c=$?; echo "compare exit=$c"
#   compare exit=0 (GNU tar 1.35's --compare checks each archived file's mode, uid, gid, mtime, size and contents; a file added
#   to the folder after the tar is not reported); exit 1 with a "… differs" line (Mode, Size or Mod time among them), a "Contents differ" line or a "Cannot stat" line: stop
if [ "$t" = 0 ] && [ "$c" = 0 ]; then rm -r /usr/lib/duplicati/data; echo "rm exit=$?"; else echo "rm NOT run: tar exit=$t, compare exit=$c"; fi
#   rm exit=0
```

- The server reads its data from `/home/duplicati/.config/Duplicati` [util/install_duplicati_service.bash:111; RD:181], so
  nothing should hold the old folder.
- The freeze `/home/duplicati/.cache/root-data-folder-2026-11-04` holds the same files (`diff -rq` exit 0 [A:382]) at
  `0700 duplicati` [A:346], which is not root-only. Neither D's P4 nor the assessment's item 5 names it (OI-14).

### 7.3 P4 step 2: the copied job databases (D-7) and `Duplicati.empty-2026-09-20` (root shell)

D names `/home/duplicati/.config/Duplicati/{temp,temp1,backups}` [D:2942]: 56 GiB of copied pcalnon job databases [D:2220],
deleted after this check (D-7 [D:2996]; D's recommendation stands [A:625]). The assessment's §6.4 step 6 moved that folder to
`Duplicati.empty-2026-09-20` [A:528; A:383], so those three now sit inside it (F-5; an inference the listing confirms).

```bash
ls -la ~pcalnon/.config/Duplicati/backups/
#   the pcalnon originals exist (D's check [D:2942]); an empty listing, or "No such file or directory": stop and say so
ls -la /home/duplicati/.config/Duplicati.empty-2026-09-20/ /home/duplicati/.config/Duplicati/
#   paste both listings' names (no sizes, no contents) and wait for the session to read them before the rm below. By D's
#   record of 09-21 [D:169; D:245; D:553], Duplicati.empty-2026-09-20 holds temp, temp1, backups and control_dir_v2,
#   installation.txt and machineid.txt, Duplicati-server.backup (a copy of the pcalnon profile's database [D:323]) and the
#   old server's database files (it moved "with its .env and an un-checkpointed WAL" [A:383]); D's two accounts of its
#   crashlog disagree [D:169; D:553], and the server ran in it until 11-04, so the session reads any other name against
#   them. It holds no .env, which Phase D step 9 shredded [A:389]: a .env there, stop and say so. The live folder holds no
#   temp or temp1: either there, stop and say so
ls -la /home/duplicati/.config/Duplicati/backups/ 2>&1
#   paste what it prints (names only): "No such file or directory", or files named "backup <name> <timestamp>.sqlite"
#   only, the form of Duplicati's own
#   pre-upgrade copies (D records one in the pcalnon profile [D:325]; one here is an inference); anything else: stop and
#   say so
```

Only once the session has read the three listings and found them as expected (root shell):

```bash
rm -r /home/duplicati/.config/Duplicati.empty-2026-09-20; echo "rm exit=$?"
#   rm exit=0
```

**SESSION CHECK:** after the `rm`, `stat /home/duplicati/.config/Duplicati.empty-2026-09-20 2>&1 | head -n 1` reads "No such
file or directory" (its parent `.config` is `755`); the session reads the listings.

### 7.4 P4 step 3: `nologin`: done

Done in Phase C (Line 2 [A:298]). **SESSION CHECK:** `getent passwd duplicati | cut -d: -f7` reads `/usr/sbin/nologin`
[D:2943; A:734].

### 7.5 P4 step 4: the user-lane removal PR (the session's; merged on the Overtoad's approval)

Owed since 2026-08-30 [D:2944]: "the disabled user CLI lane (the record's own removal item)" [D:2220], whose installer is
`util/install_duplicati_timer.bash` [D:144]. It is a repository change in a signed PR, and merge approval is asked for in that
session [H25:28-29]. Its scope is OI-16. It keeps `util/duplicati_backup_failure.bash`: the Tier 2 and Tier 3 failure units run
the copy [util/systemd/juniper-backup-failure.service:17; util/systemd/juniper-backup-full-failure.service:16] that their
installer [util/install_juniper_backup_timer.bash:105-106] and the user-lane installer [util/install_duplicati_timer.bash:51-52]
both install. The assessment lists the
PR under P1, "nothing waits on it" [A:587]; this document holds it in P4 (§9 item 8).

### 7.6 What no P4 list names (OI-15, OI-17)

- `/etc/default/duplicati.bak-20260830-010814`, left in place [A:513], goes with P4 [H25:105].
- The installer's three `*.pre-install-20261104T141216Z` copies [A:388].
- D §7.11's `Duplicati-OLE/` (for the Overtoad to inspect) and `/mnt/Backups/Ubuntu/.dropbox-dist`, an unused second Dropbox
  client owned `duplicati:duplicati` [D:2220-2221]. Removing the latter is a deletion under `/mnt/Backups/Ubuntu/` that the
  assessment's §6.0 item 5 does not list [A:216-218]: a new exception, on the Overtoad's sign-off, and one that waits for the route (§5).
- Phase D's `/root/phase-d-tmp` and `/home/duplicati/phase-d-tmp`, which the Phase D runbook left for its handoff to shred at
  Phase D's end [RD:315-316]. `/home/duplicati/phase-d-tmp` still exists, `700 duplicati:duplicati` (`stat`, read 2026-11-26;
  `/root` is not readable to pcalnon). A Phase D follow-up like §2's: it waits for no P4 gate.
- The old passphrases' escrow copies after the rotation (OI-17): kept until no ciphertext under them remains anywhere, the
  frozen set's included.

## 8. Beside Phase E (not in this runbook)

The assessment lists beside Phase E: O-11's rotation, D-12, finding 15 and AC-14's ruling [A:513]. Also open: AC-8's unjudged
items (the job log's run-script output, the wrapper-literal item, the gitleaks item [A:416]); the filter-40 question (finding
26 [A:446; A:512]); and the unread warnings of the 11-09, 11-10 and 11-11 22:14Z runs [A:511]. D-11, ruled 10-25 (export
Docker volumes weekly; conda recipes only [D:3000; A:625]) with Phase E as its gate [A:603], is scheduled nowhere.

## 9. Departures from the documents, for the Overtoad to approve

1. §2.1: two read-only lines added before step A, and ruling 3's lock path built from `$HOME` (the installed line is the ruled
   one).
2. §3.2: a re-verification before the delete that D's P1 step 4 does not ask for (its check ran in Phase C, as `cmp`: SAME [A:305]):
   `diff -rq`, a names-only listing of the in-tree `env` with a count of the lines it does not list, the S-7 reconcile tool's
   second use, and `key_escrow.bash passphrases`.
3. §4.1: a `660` file or `760` directory in the data folder is recorded, not changed, while the interim umask stands.
4. §4.6: AC-9 waits for AC-5, keeps both 13:00 UTC and 20:00 local out of the downtime and the 30-minute pause after it (hazard 7), runs `post` only once
   8300 listens, and adds the 60 s reading and the next day's run to its evidence. D's P2 step 6 is the bare `pre` and `post`
   [D:2923].
5. §6: the rotation stops after step 2 and step 4's measurement until a validated design PR settles OI-5 to OI-12. D's table
   has no such stop.
6. §7.2: the archive is compared with the folder before the `rm`.
7. §7.3: D's P4 step 2 paths are read inside `Duplicati.empty-2026-09-20/`.
8. §7.5: the user-lane removal PR is held in P4, where D puts it [D:2938, 2944]; the assessment lists it under P1, "nothing
   waits on it" [A:587].
9. §7.2: the archive is an unencrypted tar in a root-only `0700` directory outside the source, D's first option
   [D:2940-2941]; the assessment's item 5 says "encrypted, per D" [A:591].
10. §1, §6 and §7: D §10.2 and P4 follow P2's route-independent items (§6 does not also wait for §4.4's and §4.7's pull requests: ruling 9, OI-26) and run before the route (ruling 4), although ruling 2's question put
    the route in P2 and ruling 2 declined "Rotation before the route". §6's swap lands on the interim layout and the route re-modes the
    set later (F-11), and §7.1 holds P4 for the swap, as D's order does. Ruling 4 approved this departure.
11. §4.4: no watchdog deploy after §2.2's pull, although D §7.6 says to run the deploy script "right after every sync of the
    primary checkout" [D:1941-1942] (a deploy starts the watchdog: F-1); and D's P2 step 4, "Watchdog changes (§7.6)"
    [D:2921], whose conversion to an installed copy D puts in P2 [D:1943], is not made yet: ruling 7 makes it a P2 item behind its
    pull request (§4.4, OI-21).
12. §4 and §5: D's P2 re-checks (the snapshot lane, AC-12, AC-9) run on the interim unit ahead of D's step 2, and are read again
    after the route's installer run [D:2920-2923].

## 10. Open items

| # | Where | Question | Whose |
| --- | --- | --- | --- |
| OI-1 | §4.6 | AC-9's "within 60 s of boot" [D:2960]: from the kernel or from userspace? The 11-17 boot read 63.9 s and 9.6 s [A:501] (F-2) | the Overtoad |
| OI-2 | §4.6 | Which non-graphical login runs `post`. `Linger=yes` for pcalnon (read 2026-11-26; the probe's deploy refuses without it [util/ad-hoc/yamaguchi_acceptance_probe_deploy.bash:97-103]), so the user manager starts at boot, not at that login, and `[2/4]` tests exactly that [util/ad-hoc/yamaguchi_reboot_verify.bash:118] | the Overtoad |
| OI-3 | §3.4 | Does `_yamaguchi_records/` list paths [D:2909]? The 09-07 handoff describes an evidence mirror frozen at 2026-08-30 (82 files [prompts/thread-handoff_automated-prompts/HANDOFF_2026-09/HANDOFF_2026-09-07_duplicati-arc-outstanding-work.md:150-160]) at `/mnt/Backups/Ubuntu/_yamaguchi_records/`; that path is absent on 2026-11-26 and only the in-tree folder D names [D:278] exists (`stat`), so that this is the mirror is an inference. If it lists paths, it goes the escrow's way: copied out first, and its in-tree deletion is a new exception to the assessment's §6.0 item 5 [A:216], on the Overtoad's sign-off | the Overtoad |
| OI-4 | §3.3 | `rm` (D's "delete"), or a `shred` first inside the synced tree | the Overtoad |
| OI-5 | §6.3 | The new passphrase: generator and length [D:1818-1819], custody format, escrow, how the job and the tools get it, and the fate of `~pcalnon/.config/duplicati-backup/env` (finding 5 [A:343]) | design PR |
| OI-6 | §6.4 | Staging: directory, owner, copy and manifest, the job held from step 4 to step 7, and whether it fits | design PR; the Overtoad |
| OI-7 | §6.5 | `recompress`: executable, argv, the new passphrase's channel, the current one's, where `<localfolder>` goes, the AES version | design PR |
| OI-8 | §6.5 | The Recreate, the drill from staging, and finding 29's prefix | design PR |
| OI-9 | §6.5 | The swap: its mechanics, its owner and mode on the interim layout (ruling 4; F-11), `DBPath`, the passphrase change, the old set's place | design PR; the Overtoad |
| OI-10 | §6.5 | The plan's retention window (§3.4) | the Overtoad |
| OI-11 | §6.6 | The history wipe's form. Its point is ruled: once the rotation retires every passphrase the files hold [A:639], so after O-9's pass if they hold `PASSPHRASE_OLD`; which names they hold is a count-only read | the Overtoad |
| OI-12 | §6.7 | O-9's pass: passphrases, the `.gpg` dlists, the frozen set's index, its staging | design PR |
| OI-13 | §7.1 | Whether `OK WARNINGS_ACCEPTED` runs count toward P4's seven, and whether §6's held days restart them. A hold that keeps a 13:00 UTC run from finishing before that night's 20:00 CST check ends AC-5's streak whatever this rules: the check reads `STALE` (the newest backup over 26 h old, the watchdog's default [util/ad-hoc/yamaguchi_watchdog.py:41-42, 399]), or `PAUSED_WITH_QUEUE` or `UNREACHABLE` if the hold is a pause or a stopped server [util/ad-hoc/yamaguchi_watchdog.py:25-31], and a run still going reads `ALERT STUCK` once it has run over 6 h, the watchdog's default [util/ad-hoc/yamaguchi_watchdog.py:43, 317-318, 400], and `OK RUNNING` before that, which AC-5 does not count [util/ad-hoc/yamaguchi_acceptance_probe.py:467-469] | the Overtoad |
| OI-14 | §7.2 | P4's archive directory, and the 11-04 freeze's fate | the Overtoad |
| OI-15 | §7.6 | The leftovers no P4 list names | the Overtoad |
| OI-16 | §7.5 | The user-lane PR's scope | the session that writes it |
| OI-17 | §7.6 | When the old passphrases' escrow copies retire | the Overtoad |
| OI-18 | §1, §6, §7 | **Ruled 2026-11-30 (ruling 4): they follow P2's route-independent items, before the route; whether §6 also waits for ruling 6's and ruling 7's pull requests was OI-26, which ruling 9 settled: it does not.** As asked: ruling 2 put the route in P2, ahead of 10.2 (its option, in part: "The route and D-14 land next, so AC-7 can pass. The rotation's swap then lands once, on the final layout"), and declined "Rotation before the route"; ruling 1's option, taken in the same dialog, read "The runbook orders everything else first and leaves D-14's permission step and the offsite route to a later design". With the route deferred, do D §10.2 (and O-9's pass) and P4 wait for it, or follow P2's route-independent items? | the Overtoad |
| OI-19 | §5 | The Phase D runbook's §4 ruling: `PrivateTmp=disconnected`, a `TMPDIR=` line in `/etc/duplicati/env`, or neither [RD:491-495] | the Overtoad |
| OI-20 | §5 | AC-14's ruling: `--log-console --log-level=Warning` in `DAEMON_OPTS`, after an AC-8 check [RD:507; RD:509-511], or AC-14 re-pointed at the server's own log [RD:508] | the Overtoad |
| OI-21 | §4.4 | D §7.6's conversion of the watchdog to an installed copy, which D puts in P2 [D:1943]. **Ruled 2026-11-30 (ruling 7): a P2 item, in a pull request** | its pull request; the Overtoad deploys it |
| OI-22 | §5 | Q8's aside: its closing lines are the mount parents' [util/ad-hoc/2026-09-21_backup_destination_permissions.bash:20-21], which do not depend on the route and leave pcalnon able to rename it [D:1738]. Run them alone, re-ask Q8, or accept | the Overtoad |
| OI-23 | §6.2 | The 2025-08-31 `signin.html` line in `/var/log/syslog.1.gz` (read 2026-11-26): a new row in D §6's S-6, or recorded as expired, before the rotation | the Overtoad |
| OI-24 | §5 | Ruling 1's note: owners the helper should leave alone, the owner each tree's files carry, or the uid that may write each tree (§5 item 4); and which candidate direction the route's design develops (§5 item 5). **Its second half was asked 2026-11-26 (ruling 5's question), and ruling 5 (2026-11-30) asks first for a detailed study of the dedicated-user direction. The study was written the same day (`notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md`, juniper-ml#2736), and ruling 8 runs the five trials its §0 names (T-1 to T-4 and T-13) before the design takes any direction. Its first half was not asked: that question's preamble gave §5 item 4's premises only. Ruling 6 took up one reading of the note, a probe-judged owner list per tree, as route-independent work (§4.7, OI-25)** | the Overtoad, on the study |
| OI-25 | §4.7 | Ruling 6's two pull requests: the probe's owner list (which trees, which owners, the verdict an owner off the list gets) and the polkit rule (its match and its test) | their pull requests; the Overtoad installs the rule |
| OI-26 | §1, §4, §4.4, §4.7, §6 | **Ruled 2026-11-30 (ruling 9): §6 waits only for its design PR; §4.4's and §4.7's pull requests go ahead beside it.** As asked: does §6 (D §10.2, then O-9's pass) wait only for its design PR (OI-5 to OI-12), or also for ruling 7's pull request (§4.4) and ruling 6's two (§4.7), written, landed and installed? Ruling 4's option, "Everything else first", names one gate for D §10.2, its design PR ("once its design PR (OI-5 to OI-12) lands"), and no other; ruling 7 made the watchdog's conversion "a P2 item", and ruling 2's order puts P2 before 10.2; ruling 6's question asked only whether Phase E adds its two items, "Independent of the route", so §4.7's place under P2 is this document's | the Overtoad |
| OI-27 | §2, §4.6 | **Answered 2026-11-30, in the dialog of rulings 8 and 9: both were the Overtoad's.** As asked: who stopped and started `duplicati.service` at 18:25:58 CST on 11-28 and at 18:52:52 CST on 11-29 (§2)? Neither was `Restart=` or a reboot. If neither was the Overtoad's, something restarts the unit: each start resets AC-1 (hazard 2), and a start near 13:00 UTC may queue the missed slot (§2.1) | the Overtoad |

## 11. Findings (this draft, 2026-11-26; F-1 and F-11 revised 2026-11-30)

- **F-1. AC-9's forced watchdog record is one of AC-5's records.** `post` starts the watchdog
  [util/ad-hoc/yamaguchi_reboot_verify.bash:122-129], as the watchdog's deploy does [util/ad-hoc/yamaguchi_watchdog_deploy.bash:117]
  (§4.4), and AC-5 counts a day only if every record reads `OK` and none reads
  `RUNNING` [util/ad-hoc/yamaguchi_acceptance_probe.py:467-469]. Rebooting mid-streak, or running `post` before 8300 listens,
  can end the streak (§4.6, hazards 6 and 7). The probe counts back from the newest local day
  [util/ad-hoc/yamaguchi_acceptance_probe.py:457, 470-474] and judges the current streak on every run
  [util/ad-hoc/yamaguchi_acceptance_probe.py:470-488]. So a bad forced record before the probe has read AC-5 `PASS` (at the
  earliest its first run after the third consecutive `OK` check; the third was the 11-29 20:00 CST check (§2): §4.6, hazard 6)
  costs the first pass, and one after it re-opens AC-5 and restarts
  P4's seven days.
- **F-2. AC-9's 60 s is unmeasured, and the one reading straddles it.** `post` checks `is-active` and that the
  status file is newer than the boot, never the service's start latency [util/ad-hoc/yamaguchi_reboot_verify.bash:97-103,
  132-152]. The 11-17 boot brought the service up 63.9 s after the kernel started and
  9.6 s after userspace [A:501] (OI-1).
- **F-3. D §10.2 does not hold the job between step 4 and step 7** [D:3203-3206]. A backup made after the staging copy is not
  in the staged set, and the swap would drop it (OI-6).
- **F-4. Staging and `recompress`'s `<localfolder>` cannot both fit on `/`.** It has 264 G free on 2026-11-26, against a set of about 203 GiB on 09-21 that has grown:
  1,018 files on 11-22 against 877 [A:415; A:736], and 483 dindexes by 11-15 [A:401] against 434 on 09-21 [D:3241-3242], each new
  dblock up to 500 MB [D:1819]. The probe's census read 252,057,774,864 B (about 234.7 GiB, 502 dindexes) at 23:30Z on 11-24,
  growing about 1 GiB a day: the copy alone leaves about 29 GiB, and `recompress` downloads the whole remote storage into its
  `<localfolder>` (§6.5), about the set's size again: the two need about 470 GiB against 264 G free (§6.4; OI-6, OI-7).
- **F-5. D's P4 step 2 paths moved with Phase D.** The `{temp,temp1,backups}` D names under `/home/duplicati/.config/Duplicati/`
  [D:2942] went with that folder to `Duplicati.empty-2026-09-20` [A:528] (an inference; §7.3's listing confirms it).
- **F-6. The old archive's ten dlists are gpg files** (`.dlist.zip.gpg` [util/systemd/duplicati.service:45-46]), while the live
  set is AES Crypt [D:1817]. Whether `recompress --reencrypt` handles them is not known (OI-12).
- **F-7. Finding 29's prefix becomes the new passphrase's fingerprint.** The driver prints a 16-hex prefix of the passphrase's
  SHA-256, which hides nothing new only until the rotation [A:453; A:458]. Step 6's drill on the new passphrase would print a
  new one (OI-8).
- **F-8. Nothing consumes `/etc/credstore/duplicati-passphrase`.** D puts the new passphrase there [D:3202; D:3049-3052], but
  the unit loads only the settings key [util/systemd/duplicati.service:28], the drills read
  `~pcalnon/.config/duplicati-backup/env` [util/ad-hoc/2026-11-09_ac4_restore_drill.py:259-260;
  util/ad-hoc/2026-11-11_phase_d_finish.py:992], and the escrow tool covers the settings key and that credential file only
  [util/key_escrow.bash:52-54, 66-67] (OI-5).
- **F-9. The `clamscan` guard serializes only the scans it starts**, the same rule the repository states for its own lock
  [util/duplicati_scheduled_backup.bash:147]. A scan from the old line, still running at the first 21:00, overlaps the new
  line's first scan (§2.1). The 11-25 handoff raised the same overlap for an install before 21:00 [H25:74-76].
- **F-10. No repository gate covers this document's home-path rule.** G-PATH checks tracked `.bash`, `.sh`, `.py` and `.yml`
  files under `util/`, `scripts/` and `.github/` [util/home_path_literal_check.py:22-23; .pre-commit-config.yaml:346]. `notes/`
  is outside it: at `966cdb13` the Phase D runbook holds four lines carrying G-PATH's needle (`/home/` and the Overtoad's user name, counted per
  line [util/home_path_literal_check.py:14-15, 24-25]) and the assessment eight (nine occurrences); counting `/home/duplicati` too,
  each holds 28 such lines. This document
  writes `~pcalnon` anyway, the direction decision D12 gives for docs [util/home_path_literal_check.py:16-17].
- **F-11. The swap's owner and mode decide whether Dropbox syncs the new set.** `640 duplicati:duplicati` volumes read
  `unsyncable` and `660` ones sync [A:436], while `640` volumes `pcalnon` owns do not read `unsyncable` (18 of them, among
  1,063 volumes with none `unsyncable`: the probe's `MODES` and AC-7 lines of 2026-11-29): write permission for the client's
  uid decides it, as §5 item 3 says, not ownership alone. Ruling 4 runs step 7 before the route, so the swap gives the new set an owner
  and mode that sync on the interim layout (the unit writes `660 duplicati:duplicati` today), and the route re-modes it later
  (OI-9).
- **F-12. The installer waits for the route; the two owed Phase E rulings need not.** It installs `UMask=0027` [A:438;
  D:3156-3157]. Two of the Phase D runbook's four options change blessed files [RD:492-493; RD:507], and can go in by hand
  without it [A:438]; a `TMPDIR=` contract line and a re-pointed AC-14 count change none
  [util/install_duplicati_service.bash:117-118; RD:494; RD:508] (OI-19, OI-20).

## 12. Validation rounds

**Round 1** (2026-11-26, on the freeze `053f3086…`, which a pre-launch pass made from the draft): three independent lanes, each
a fresh agent given a brief and a common rules file, prompted to refute.

| Lane | Lens | Findings |
| --- | --- | --- |
| A | every claim against its source (282 citations) and the host, read-only | 26: 5 MAJOR, 14 MINOR, 7 NIT |
| B | every command against its `#` lines on this host; writes tested only on scratch copies | 22: 2 BLOCKER, 4 MAJOR, 10 MINOR, 6 NIT |
| C | omission, order and scope against D and the assessment | 19: 5 MAJOR, 11 MINOR, 3 NIT |

- **The blockers.** §7.2's `rm -r` ran after a failed compare (B-1; replayed on a scratch tree), and §3.2's gate accepted a
  passphrase held by its 08-25 fingerprint alone, so the in-tree escrow could have been its last copy (B-2, found by C-5 too).
- **What the draft had wrong.** The set's size is recorded daily by the probe's census (A-3); the probe reads AC-7 `PASS`
  (A-1); AC-5 first reads `PASS` at the probe's first run after the third `OK` check, not at the check itself (A-2; the 11-26 alert later restarted the count, §2); a declined Dropbox prompt very
  likely logs the same command line as a re-own (inferred from pkexec's format strings; A-11, B-4); and ruling 2's question put the route in P2 (C-1, now OI-18).
- Ten or more findings came from two lanes each, among them B-2 and C-5 (the escrow gate) and A-11 and B-4 (the re-own
  count). Every lane's fixes were applied in turn, then merged by hand where two met one span. Questions only the Overtoad can settle became OI-18 to OI-24.
- Round 1 also validated this pull request's change to `[A]`: C-2 refuted its order row, which gave "P2 here is its items that
  do not depend on the route" as the ruling, and C-18 found the stale "Not yet ruled (the sitting)" bullet the change now
  removes. Lane C, which checked the rulings, had the options' labels but not their text (C-18), so round 1 checked neither
  §1's nor the assessment's account of what each option said. B-3 found the 2025 `signin.html` line in `syslog.1.gz` (now
  OI-23), and C-3 D §7.6's watchdog conversion (now OI-21).
- Lane B broke one lane rule: it ended its own test process with a pattern-matched `pkill`, which almost certainly reached
  nothing else.

**Round 2** (2026-11-26, on the freeze `900e35e7…`, round 1's fixes applied): two independent lanes.

| Lane | Lens | Findings |
| --- | --- | --- |
| X | round 1's corrections, hunk by hunk, re-derived and re-tested | 31: 1 BLOCKER, 3 MAJOR, 14 MINOR, 13 NIT |
| Y | the whole document as the Overtoad will use it, and this pull request's change to `[A]` | 26: 1 BLOCKER, 5 MAJOR, 11 MINOR, 9 NIT |

- **The blockers.** §4.6 put the wait for port 8300 in the same block as `post`, so a pasted block could record
  `UNREACHABLE` (Y-1); and §3.2's new names-only listing cannot see a commented or spaced assignment, so a count of the lines
  it does not list now runs before the delete (X-1, shown on a fixture).
- **Most of round 2's findings were made by round 1's corrections**: F-1 came to contradict hazard 6 (X-2, Y-6), §7.3's new
  stop would have fired on every run (X-3), and "unknown" stood beside the measured size of `<localfolder>` (X-4).
- **The chosen route option's own words** ("The runbook orders everything else first ...") were quoted nowhere; OI-18 now
  gives both options' text (Y-2, Y-3), and §0 says to run a block one line at a time (Y-5).

**Before round 3** (2026-11-30): a pre-launch pass made 37 changes here and 4 in `[A]`, taking in what had moved since round 2's
freeze: the Overtoad's rulings 4 to 7 (§1, and every section they reach, among them a new §4.7 and OI-25), AC-5's restarted
streak and the shorter runs (§2, §4.6, F-1), the primary's local commits (§0, §2.2), the American-spelling sweep of `[A]`, `[D]`
and `[RD]` (no line moved), four British spellings and one pronoun in this document, and three `[A]` citations re-based past
`[A]`'s new 11-29 table (eleven lines after round 2's line 695). In `[A]` it added that table, its footnote (k) and its history
row, and put the 11-25 order row and the §6.5 pointer in the past tense.

**Round 3** (2026-11-30, on the freeze `9b7de0d5…`, the pre-launch pass applied): two independent lanes.

| Lane | Lens | Findings |
| --- | --- | --- |
| K | the changes since round 2's freeze (round 2's corrections and the pre-launch pass), re-derived and re-tested | 18: 1 MAJOR, 9 MINOR, 8 NIT |
| L | the whole document as the Overtoad will use it, the rulings against the dialogs, this pull request's change to `[A]`, structure and spelling | 21: 12 MINOR, 9 NIT |

- **The major.** §7.3's expected listing of `Duplicati.empty-2026-09-20` named `temp`, `temp1`, `backups` and the database
  files only, while D records `control_dir_v2/`, `installation.txt`, `machineid.txt` and a crashlog there too [D:169; D:245], so
  its stop on any other entry would have fired on every run (K-1): the class round 2's X-3 had fixed for the database files alone. The fix
  was re-derived from D before it was taken, and the stop now asks for the names of anything else. The same reading found that
  a `backups` folder in the live folder may hold Duplicati's own pre-upgrade copies (an inference: D records one, named in
  that form, in the pcalnon profile [D:325]), which the old stop refused too. Round 4 found the list still incomplete (M-3),
  so §7.3 now has the Overtoad paste the names and the session read them against D before the `rm`.
- **What the draft had wrong.** F-11's "ownership does not decide it": `640` volumes `pcalnon` owns sync, so write permission
  for the client's uid decides it (K-10). The 11-26 alert's quoted tag was cut mid-name (K-5). Ruling 5 was credited with the
  route's deferral and with a study "in a document of its own", which are ruling 1's effect and this document's reading (K-8,
  L-3, L-4). §9 item 10, which ruling 4 approved, was still counted as unput (K-3, L-1). The service's stop and start of 11-28,
  which reset AC-1, was not recorded (K-4).
- **Two new open items.** Whether §6 waits for ruling 7's and ruling 6's pull requests or only for its own design PR (K-7,
  L-6) is the Overtoad's, not a reading's: OI-26. Who stopped and started the service on 11-28, and again at 18:52:52 CST on
  11-29, as round 3's lanes finished (lane L records read-only host access, lane K host reads): OI-27.
- Lane K's fixes were applied first and lane L's after; where both met one span (the Status, §1's ruling-5 effect, §5 item 5,
  OI-24 and this section) they were merged by hand. For L-5, `[A]`'s route-direction row now reads **yes**, and footnote (k)
  says why. L-12's fix went into the spelling tool, which now splits words on every non-letter, as the sweep does.

**Before round 4** (2026-11-30): a pre-freeze pass made 7 changes here, taking in what had moved after round 3's freeze:
the key paragraph's newest commit, the primary's head (§0, §2.2), the 11-26 alert's whole tag summary and the 11-29
20:00 CST check's `OK OK` (§2, §4.6's hazard 6, F-1).

**Round 4** (2026-11-30, on the freeze `863d5219…`, round 3's fold and the pre-freeze pass applied): two independent lanes.

| Lane | Lens | Findings |
| --- | --- | --- |
| M | the changes since round 3's freeze (round 3's fold and the pre-freeze pass), re-derived and re-tested | 12: 2 MAJOR, 5 MINOR, 5 NIT |
| N | the whole document as the Overtoad will use it, the rulings against the dialogs, this pull request's change to `[A]`, structure and spelling | 12: 1 MAJOR, 4 MINOR, 7 NIT |

- **The majors: one was the pre-freeze pass's, one round 3's fold's.** The pre-freeze pass wrote `origin/main` as
  `fbf8f621` at 02:00Z without reading it then, while `origin/main` had moved at 01:19:55Z, so the primary had diverged and
  §2.2's pull refuses (M-1, N-1). §0 and §2.2 now say only what stays true while `origin/main` moves. And round 3's fold (O-7)
  wrote "no `sudo` line at all from 11-15 on", while 11-17 holds two `sudo /usr/bin/su` (M-2).
- §7.3's list of the moved-aside folder failed a third time (M-3, after X-3 and K-1), so it no longer decides the stop.
- OI-26 had been half-answered in five places (M-5, M-6, N-3, N-6): no sentence now says whether §6 waits for §4.4's and
  §4.7's pull requests.
- Both lanes kept to read-only host access; lane N ran one porcelain status on four paths, which can refresh the worktree
  index's stat cache, and read the primary's reflog as a file; lane M read the primary's refs and reflogs as files.

**Round 5** (2026-11-30, on the freeze `2025d730…`, round 4's fold and three pre-freeze fixes applied), under a convergence
rule: a finding had to show something false, a step that cannot run as written, or a stop that fires wrongly or fails to fire.

| Lane | Lens | Findings |
| --- | --- | --- |
| P | the changes since round 4's freeze, re-derived and re-tested | 6: 4 MINOR, 2 NIT |
| Q | the whole document as the Overtoad will use it, and this pull request's change to `[A]` | 4: 2 MINOR, 2 NIT |

- **No blocker and no major**, so the validation ends here. Lane P's fixes went in first and lane Q's after (Q-1 and Q-3
  repeated P-4 and P-6), and Q-2's new hedge took P-2's wording.
- What they found: OI-13 left out the watchdog's `ALERT STUCK` for a run past 6 h (P-1); two places made ruling 7's pull
  request's place in P2 the open question, though ruling 7 made it a P2 item and OI-26 asks only whether §6 waits for it
  (P-2); §7.3 did not ask for the live folder's `backups` listing to be pasted (P-3); round 4's record gave one major the
  wrong source (P-4, Q-1); and GNU tar 1.35 prints "Contents differ" for contents, not a "… differs" line (Q-4).
- Each lane ran one read-only query beyond the letter of the rules (a porcelain status on four paths; a reflog read) and
  said so.

**The record of rulings 8 and 9** (2026-11-30): §1's new block, §5 item 5, §10's OI-18, OI-24, OI-26 and OI-27 rows, the
Status line and the sentences that called OI-26 or OI-27 open, with the assessment's matching §6.6 record. Two independent
lanes under the same convergence rule: RA (every changed line against the dialog, the journal and the cross-references) and
RB (this document and the assessment's rulings, read whole for consistency). 9 findings, none a blocker or a major:
- The study was called landed before its pull request merged (RA-1, RB-2), and "the study's trials" stood for the five
  that §0 names (RA-3, RB-1).
- The distribution was called fixed before the Overtoad ran the command (RA-2, RB-3), and the option's last sentence was
  dropped (RB-4); a bare "§6" in the assessment (RA-4).
- Three `[A:n]` citations had been moved by the assessment's eleven new lines (RB-5). The re-basing tool,
  `util/ad-hoc/2026-11-26_phase_e_runbook_rebase_a_citations.py`, found the same three and no others.
- Lane RB's fixes went in first and lane RA's after; RA's duplicates found their spans already corrected.
