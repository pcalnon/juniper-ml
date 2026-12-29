# Option-3 trial runbook: T-8(a), T-1 to T-6 and T-13

- **Project**: Juniper (workstation backup infrastructure, host `yamaguchi`)
- **Repository**: juniper-ml
- **Author**: Paul Calnon (drafted by Amp)
- **Document Type**: Runbook: one owner command block per step, its expected output, and a read-only session check
- **Date**: 2026-12-19
- **Status**: DRAFT, validated in rounds 1 to 3 (§15); §10 and §11 (T-5 and T-6) and the rulings of 2026-12-20 added
  since, validated in rounds 4 and 5; the rulings of 2026-12-21 and §12 added since, validated in round 6 (§15). **The
  run started on 2026-12-21**: §3 to §7.2 have run, and §7.3's 24-hour watch started at 02:42Z on 2026-12-29. §13.1
  holds the results through §7.1; §7.2's are not written up yet. What the run changed in this runbook is listed in
  §13.3; those changes have had no validation round. Every open item is ruled (§13.2).

This runbook runs T-8(a), the five trials the study's summary names as deciding (T-1, T-2, T-3, T-4 and T-13 [S:48]),
and T-5 and T-6, which the study's bring-up outline also needs to pass [S:241]. Ruling 8 ("Trials first") puts them
before any design for option 3, a dedicated Dropbox user for the backup master. It answers the study's question for each trial, and it decides nothing else: whether option 3
goes ahead stays the Overtoad's, after the results. The trials need a test user, a test client and a test Dropbox account,
and every step that needs `sudo` or the account is the Overtoad's; the session checks the results read-only between steps
(OQ-5(a) [Q5:3-4]).

## Keys

| Key | Source |
| --- | --- |
| `[S:n]` | `notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md` ("the study"), line n (sha256 `e412d114…`, as juniper-ml#2736 landed it) |
| `[RB:n]` | `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md` ("the Phase E runbook", this document's model), line n (sha256 `e0e4e76b…`, as juniper-ml#2745 left it) |
| `[Q10:n]` | `reports/2026-12-19_backup-option3-trials/dialog10_t1_variant.txt`, the Overtoad's answer on T-1's folder-write variant, read at 00:11Z on 2026-12-23, verbatim, with the options put (sha256 `86f008cc…`) |
| `[Q9:n]` | `reports/2026-12-19_backup-option3-trials/dialog9_section5_window.txt`, the Overtoad's answer of 2026-12-22 on when §5 starts, verbatim, with the options put (sha256 `7df476d3…`) |
| `[Q8:n]` | `reports/2026-12-19_backup-option3-trials/dialog8_start_now.txt`, the Overtoad's answer of 2026-12-21 on starting inside a backup run, verbatim, with the question put (sha256 `ddab3177…`) |
| `[Q7:n]` | `reports/2026-12-19_backup-option3-trials/dialog7_oi_t4_t5.txt`, the Overtoad's answers of 2026-12-21 to OI-T4 and OI-T5, verbatim, with the options put (sha256 `eea82d5e…`) |
| `[Q6:n]` | `reports/2026-12-19_backup-option3-trials/dialog6_oi_t1_t3.txt`, the Overtoad's answers of 2026-12-20 to OI-T1 to OI-T3, as a verbatim diff of this runbook (sha256 `1dad923d…`) |
| `[Q5:n]` | `reports/2026-12-19_backup-option3-trials/dialog5_oq5.txt`, the OQ-5 dialog of 2026-12-19, verbatim (sha256 `824c0d0b…`) |
| `[CLI:n]` | `/usr/bin/dropbox`, the host's Dropbox CLI, read 2026-12-19 |
| `[CK]` | `util/ad-hoc/2026-12-19_dropbox_option3_trial_check.py`, the session's read-only check; its snapshots go to the primary checkout's `tmp/backup-option3-trials/` |
| `[EX]` | `util/ad-hoc/2026-12-19_dropbox_option3_trial_exporter.bash`, the trial's status exporter (T-13), sha256 `a297df3c…` |
| read 2026-12-19 | measured on the host on 2026-12-19 (UTC) by the drafting session |

A bare § number is this document's own. The study's trial table is its §6 [S:417-442], and its rows are cited by trial
number, as T-1 [S:429].

## 0. Summary

- **What runs, in order**: setup (§3), T-8(a) at the first start (§4), T-1 (§5), T-2 (§6), T-3 with T-4's single
  deletion in one 24-hour watch (§7), then T-4's folder deletion in a second 24-hour watch (§8). T-13 is judged from the
  exporter's file during both watches (§9). T-5 follows on a second tree, ending in a third 24-hour watch (§10), and T-6
  is judged from everything before it (§11). A brief check of T-8(a)'s second variant, a home off `sda1` with a
  symlinked Dropbox folder, follows (§12). Teardown follows the Overtoad's reading of the results (§14).
- **How long**: about five days, mostly the three watches.
- **What it adds to the host**: a system user `dbxtrial` with its own group, a test group `dbxtrialgrp`, the trial tree
  `/mnt/Backups/Trial`, an empty mount point `/srv/dbxtrial`, the exporter at `/usr/local/libexec/dbxtrial-export`, and its
  output directory `/var/lib/dbxtrial-export`; §12's second home `/var/lib/dbxtrial-home` and mount point `/srv/dbxsym`; and, for pcalnon, a copy of the exporter at
  `~/.local/state/dbxtrial-export.bash`. Teardown removes all of them.
- **What it does not touch**: the production directory `/mnt/Backups` keeps its mode and gains no ACL entry, as OQ-5(c)
  ruled [Q5:7-8]. Nothing under `/mnt/Backups/Ubuntu/` changes. The trial client never sees the master, pcalnon's client or the
  real Dropbox account. No unit file is written and no `daemon-reload` runs: every trial unit is transient (§2).

## 1. The rulings this runbook follows

- **Ruling 8, "Trials first"**: the trials run before a design PR for option 3. The study's summary names the five that
  decide it [S:48]; its bring-up outline also needs T-5 and T-6 to pass [S:241], which §10 and §11 run (OI-T3).
- **OQ-5** [S:452], asked and answered on 2026-12-19 [Q5:3-8]:
  - (a) "I run sudo and account steps; the agent runs the read-only checks as pcalnon between them";
  - (b) "Start free; upgrade only if a later trial needs it": a free test account. None of these five trials needs a paid
    plan; a Rewind through the client and T-10's remote wipe stay untested [S:423, S:452];
  - (c) "/mnt/Backups/Trial/, reached through BindPaths= (no change to the production directory)".
- **The study's environment** [S:419-425], with the departures in §2.4.
- **OI-T1 to OI-T3**, answered on 2026-12-20 [Q6]: departures 1, 2, 4 and 6 to 11 approved, 3 and 5 open [Q6:11-42];
  "Let's rerun now" [Q6:55], so the trials do not wait for step A or AC-5's next PASS (they waited only for OI-T4 and
  OI-T5, since departures 3 and 5 shape the unit: inf. from §2.4, not part of the ruling); and "Let's add them to the existing runbook for now" [Q6:59], so T-5 and T-6 are §10 and §11.
- **OI-T4 and OI-T5**, answered on 2026-12-21 [Q7:8-9]: departure 3 by option (c), so the trials run with the home on
  `sda1` and §12 then checks the symlinked variant; departure 5 by option (a), so `dbxtrialgrp` stays for T-1's control (ii).

## 2. Shells, rules and the trial units

### 2.1 Who runs what

- **The Overtoad** runs every block marked *root shell* (a `sudo -i` shell: never type `sudo` in it [RB:54]) and every
  *dropbox.com* step, signed in to the **test account only**.
- **The session** runs `[CK]` as pcalnon after each step and reads its output. It never types `sudo`, never starts or stops
  a unit, never reads or prints the link URL (`[CK]` reads the client's journal and the exporter's file but drops every line that
  holds a URL, and counts them), and reads nothing under `/mnt/Backups/Ubuntu/`.
- **If a tool, path or flag is not where this runbook says, stop and report it; never substitute one** [RB:46].
- **One line at a time** [RB:79-81]: read each line's output against its `#` lines before the next.
- **Pasting back**: counts, `stat` lines, exit codes, status words. **Never the link URL**, and never an account's email
  address or password.
- **Temporary space**: nothing under `/tmp` or `/var/tmp`. The client's own `/tmp` is a private tmpfs
  (`PrivateTmp=disconnected`), and `[CK]` writes its snapshots under the primary checkout's `tmp/backup-option3-trials/`.

### 2.2 When to run

- **Outside a backup run.** The service starts its daily run at 13:00Z (07:00 CST). The 12-17 run was still running at
  13 h (the watchdog's 20:00 check read `ALERT STUCK ... running 13.0 h`), and at the 12-18 check the server was paused
  until 02:17Z on 12-19 (`ALERT PAUSED_WITH_QUEUE`; both read 2026-12-19). Start §3 to §5, whose upload is the
  largest, after the day's run has written its dlist, and not after 05:00 CST.
- **The service is still in the idle I/O class.** Step A has not run: `IOSchedulingClass=3` and `DropInPaths=` empty (read
  2026-12-19). The study's unit gives the client best-effort 7, which would outrank the service [S:186-188, S:200], so the trial
  units use the idle class (§2.4, departure 2).

### 2.3 The trial units

Both trial units are **transient**: `systemd-run` creates them, they hold no file under `/etc`, they need no
`daemon-reload`, and they are gone after a reboot. A reboot therefore cannot restart an unlinked trial client, which would
print its link URL into the `adm`-readable journal again (the study's SJ-2 [S:655-659]).

Every root shell that runs a block below first defines these two arrays and one function. Type them once per shell, and
re-type them in a new shell:

```bash
# root shell
B=(-p User=dbxtrial -p Group=dbxtrial -p SupplementaryGroups=dbxtrialgrp -p Environment=HOME=/srv/dbxtrial -p NoNewPrivileges=yes -p RestrictSUIDSGID=yes -p CapabilityBoundingSet= -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=disconnected -p PrivateDevices=yes -p ProtectProc=invisible -p Nice=19 -p IOSchedulingClass=idle)
P=("${B[@]}" -p BindPaths=/mnt/Backups/Trial:/srv/dbxtrial)
PE=("${B[@]}" -p BindReadOnlyPaths=/mnt/Backups/Trial:/srv/dbxtrial)
PC=("${P[@]}" -p UMask=0077 -p Restart=no)
dbx() { systemd-run --quiet --wait --pipe --collect "${PC[@]}" /usr/bin/dropbox "$@"; }
#   no output
```

- `B` holds the study's sandbox [S:147-192], `P` adds the writable bind, `PE` the exporter's read-only bind (departure 10),
  `PC` adds the client's own settings, and `dbx` runs one Dropbox CLI command as
  `dbxtrial` inside the same namespace, so the CLI finds the trial client's socket at `~/.dropbox/command_socket`
  [CLI:656]. `dbxtrial` cannot reach `/mnt/Backups/Trial` outside a unit, since `/mnt/Backups` is `770 pcalnon:duplicati`
  (read 2026-12-19), so **every** CLI command for the trial client goes through `dbx`.
- The bind makes `/mnt/Backups/Trial` the client's home, at `/srv/dbxtrial` inside the unit. Its Dropbox folder is
  therefore `/mnt/Backups/Trial/Dropbox` on `sda1`, which is T-8(a)'s first variant [S:436].
- Every property name parses in `systemd-run` 259 (meas. 2026-12-19: a transient user unit with the same `-p` list, where an
  unknown name fails at parse time). None has yet run under the system manager.
- `dbx status` prints the link URL while the client is unlinked [CLI:1216-1246]. It is on the Overtoad's screen only: never
  paste it.

### 2.4 Departures from the study

Each is the Overtoad's to accept or refuse (OI-T1, §13). The Overtoad ruled on 2026-12-20, in the lines under each
departure [Q6:11-42]: approved, all but 3 and 5, which were left open for discussion (OI-T4 and OI-T5, §13.2) and ruled on
2026-12-21 [Q7:8-9], in the lines added under each.

1. **Transient units, not a copy of the study's unit file** [S:422]: no file, no `daemon-reload`, nothing that a reboot
   restarts (§2.3). A reload also re-reads `duplicati.service`, and AC-1 judges its `NeedDaemonReload` (it read `FAIL
   NeedDaemonReload=yes` on 12-17 and `PASS ... NeedDaemonReload=no` on 12-18; read 2026-12-19), so the trial stays out of
   that check.
     - Approved: Departure 1.
2. **`IOSchedulingClass=idle`** instead of best-effort 7 [S:186-188], until step A lands (§2.2).
     - Approved: Departure 2.
3. **No `StateDirectory=` for the client**: its home is the bind, so that the Dropbox folder lands on `sda1` (T-8(a)'s first
   variant). The symlinked variant [S:436] runs after the trials, in §12 (option (c)).
     - Undetermined: Departure 3 needs more discussion before it can be decided
     - Ruled 2026-12-21, option (c): as written, then §12 checks the symlinked variant at the end [Q7:4, Q7:8].
4. **`Restart=no`** instead of `on-failure`: a crash is a result, and a restart would hide it.
     - Approved: Departure 4.
5. **`SupplementaryGroups=dbxtrialgrp`** exists only for T-1's control (ii) [S:429]. The design's client has no
   supplementary group [S:68].
     - Undetermined: Departure 5 needs more discusson about the client's lack of (or lack of the need for) suplementary groups.
     - Ruled 2026-12-21, option (a): keep `dbxtrialgrp` [Q7:5, Q7:9]. (This runbook's note: it grants only C1G, is not
       group 139, and §14 removes it.)
6. **The canary tree is built beside the Dropbox folder and moved in whole** (§5.1), so the client never sees a folder it
   cannot read yet.
     - Approved: Departure 6.
7. **T-3 and T-4's single deletion share one 24-hour watch** (§7), on different canaries. T-4's folder deletion waits for
   its end, since it removes T-3's canaries too (§8).
     - Approved: Departure 7.
8. **`runuser -u duplicati`** stands for the study's `sudo -u duplicati` [S:424], because the root shell never types `sudo`.
     - Approved: Departure 8.
9. **The client's status is read through the exporter** `[EX]`, every 10 minutes, rather than by a CLI command at each
   step [S:425]. The Overtoad still runs `dbx status` at the steps that name it.
     - Approved: Departure 9.
10. **The exporter sees the trial tree read-only** (`BindReadOnlyPaths=`, §4.2), as the study's G11 asks of the master
   [S:374]; the client's own bind stays writable. The exporter still reaches the client's socket: connecting needs
   write permission on the socket (unix(7)), which a read-only mount does not remove (inf. from the kernel: the permission check
   connect() makes, `inode_permission`, ignores the mount's read-only flag, and its superblock check exempts sockets). If the exporter's file reads
   `Dropbox isn't running!` while `[CK]` shows the client running, stop and report it.
     - Approved: Departure 10.
11. **T-3's second revisions** go to the 64 KiB canaries that write-grant syncs (C1, C3A, C3B, C4), not to CL (its
   600 MiB would be uploaded again), nor to C1R and C1G, which T-1 predicts unsyncable [S:41, S:429], nor to C2N, which T-2 has already used. If §5.2 found C1R
   `up to date`, add it to §7.1's loop [S:431].
     - Approved: Departure 11.

Three more were made during the run, each ruled by the Overtoad before the step it changes:

12. **§3.1 to §4.2 ran inside the 12-21 backup run**, against §2.2's "outside a backup run": their I/O is light, and §5,
   whose upload is the largest, still waited for the run's end [Q8:2].
     - Ruled 2026-12-21: "let's start now" [Q8:3].
13. **§5's cutoff moved from 05:00 to 06:30 CST**, and §5 waited for the 12-22 run rather than the 12-21 one: §2.2's
   window after the 12-21 run had closed by the time the session read the host on 12-22 [Q9:2]. §5.1 ran at 21:29Z on
   12-22 (15:29 CST), after the 12-22 run had ended.
     - Ruled 2026-12-22: "i concur. let's go with option c" [Q9:3].
14. **T-1 was read under a temporary folder-write grant** (§5.3): `u:dbxtrial:rwx` on `Backups/` and `Yamaguchi/` from
   00:02:54Z to 01:08:42Z on 12-27, then `r-x` again. Under the study's grants [S:85-86] every entry read `unsyncable`,
   the folders included, so T-1 could not be read per file (§5.2). This departs from option 3's grants, for the trial only.
     - Ruled 2026-12-23 (00:11Z): "let's try option (a)" [Q10:3].

## 3. Setup

### 3.1 Preflight (pcalnon shell)

Run it only after the pull request that lands this runbook and `[EX]` has merged: before that, `origin/main` has no
`[EX]`, and the `git show` line below writes an empty file (sha256 `e3b0c442…`). The first three lines are read-only; the
last fetches and writes one file under `~/.local/state/`.

```bash
getent passwd dbxtrial || echo "no user"; getent group dbxtrial || echo "no group"; getent group dbxtrialgrp || echo "no grp"
#   exactly "no user", "no group", "no grp": none of the three names exists. Any other line: stop and say so
stat -c '%a %U:%G %n' /mnt/Backups /srv/dbxtrial /mnt/Backups/Trial /var/lib/dbxtrial-export /usr/local/libexec/dbxtrial-export 2>&1
#   "770 pcalnon:duplicati /mnt/Backups", then four "No such file or directory" lines; anything else: stop
getfacl -cp /mnt/Backups
#   "user::rwx", "group::rwx", "other::---" and no named entry (read 2026-12-19); §14 checks it again
findmnt -no SOURCE,FSTYPE -T /mnt/Backups; df -h --output=avail /mnt/Backups | tail -1
#   "/dev/sda1 ext4"; at least 5G available
cd ~/Development/python/Juniper/juniper-ml && git fetch -q origin && git show origin/main:util/ad-hoc/2026-12-19_dropbox_option3_trial_exporter.bash > ~/.local/state/dbxtrial-export.bash; sha256sum ~/.local/state/dbxtrial-export.bash | cut -c1-8
#   a297df3c, the prefix in the keys for [EX]; anything else: stop. The fetch leaves the checkout's branch and files as
#   they are
```

### 3.2 The user, the groups and the directories (root shell)

```bash
useradd --system --user-group --home-dir /srv/dbxtrial --no-create-home --shell /usr/sbin/nologin dbxtrial; echo "useradd exit=$?"
#   useradd exit=0
groupadd --system dbxtrialgrp && usermod -aG dbxtrialgrp dbxtrial; echo "group exit=$?"
#   group exit=0
id dbxtrial
#   uid=<n>(dbxtrial) gid=<m>(dbxtrial) groups=<m>(dbxtrial),<k>(dbxtrialgrp): paste it. 139 (duplicati) must not appear
install -d -o root -g root -m 0755 /srv/dbxtrial
install -d -o dbxtrial -g dbxtrial -m 0700 /mnt/Backups/Trial && setfacl -m g:duplicati:--x /mnt/Backups/Trial; echo "dirs exit=$?"
#   dirs exit=0
install -o root -g root -m 0755 ~pcalnon/.local/state/dbxtrial-export.bash /usr/local/libexec/dbxtrial-export; sha256sum /usr/local/libexec/dbxtrial-export | cut -c1-8
#   a297df3c
```

`g:duplicati:--x` lets the service's user and pcalnon (a member of group 139) traverse the trial home, as the study's
client root does [S:84]. Neither can list it.

**Session check**: `python3 util/ad-hoc/2026-12-19_dropbox_option3_trial_check.py S-3.2`. Expect `/mnt/Backups/Trial` with
owner `<uid>:<gid>` of `dbxtrial`, mode `0o710` (the ACL's mask shows as the group bits), and `listeners as dbxtrial: none`.

### 3.3 Fetch the trial client (root shell, after §2.3's definitions)

```bash
dbx update; echo "update exit=$?"
#   the CLI asks a y/n question before it downloads [CLI:586]: answer y. It then checks the daemon's signature with
#   python3-gpg [CLI:243] (python3-gpg 2.0.0 is installed, read 2026-12-19). A signature error: stop. The exit is 0 even
#   when the answer was n, so the stat line below is the check
stat -c '%a %U:%G %n' /mnt/Backups/Trial/.dropbox-dist /mnt/Backups/Trial/.dropbox-dist/dropboxd; cat /mnt/Backups/Trial/.dropbox-dist/VERSION
#   both owned dbxtrial:dbxtrial; "No such file or directory": the download did not happen, stop. The version: paste it
```

## 4. First start, link and T-8(a)

T-8(a) asks whether the client can keep its folder outside the default `$HOME` [S:436]. The study runs it first, because
every other trial needs that answer [S:421].

```bash
# root shell
systemd-run --unit=dbxtrial-dropbox "${PC[@]}" /usr/bin/env /srv/dbxtrial/.dropbox-dist/dropboxd; echo "start exit=$?"
#   "Running as unit: dbxtrial-dropbox.service; ..." and "start exit=0". Never `systemctl enable` this unit.
#   `/usr/bin/env` is needed: systemd-run looks the command up on the host before it starts the unit, and
#   /srv/dbxtrial is empty there, since the bind exists only inside the unit. Without it the line failed on
#   2026-12-21 ("Failed to find executable /srv/dbxtrial/.dropbox-dist/dropboxd: No such file or directory",
#   start exit=1) and left no unit behind. With it, the journal's lines for the client come from `env[<pid>]`
journalctl -u dbxtrial-dropbox.service -o cat | command grep -m1 -o 'https://[^ ]*'
#   the link URL, on your screen only: NEVER paste this line's output. Open it in a browser signed in to the TEST
#   account, and check the account name on the page before you approve (the study's R14 [S:353])
dbx status
#   "Starting...", then "Syncing" or "Up to date" once linked; re-run until "Up to date". The URL again means it is
#   not yet linked: NEVER paste that output either (both were pasted on 2026-12-21, §13.3)
stat -c '%a %U:%G %n' /mnt/Backups/Trial/Dropbox && setfacl -m g:duplicati:--x /mnt/Backups/Trial/Dropbox; echo "acl exit=$?"
#   "700 dbxtrial:dbxtrial /mnt/Backups/Trial/Dropbox" (UMask 0077); acl exit=0
```

- **On dropbox.com** (test account), under the account's security settings: exactly one linked device, this one. Any other
  device: stop.
- **T-8(a) PASS**: `/mnt/Backups/Trial/Dropbox` exists, the client reads `Up to date`, and no `Dropbox` folder appears
  anywhere else.
- **T-8(a) FAIL** (the client refuses the folder, or puts it elsewhere): stop, and paste the journal's last 20 lines
  without any URL line. The rest of this runbook assumes the first variant, so the trials stop there; §12's symlinked
  variant can then be run on its own, before teardown, to see whether the design's layout works instead.

### 4.1 Listening sockets, LAN sync on and then off (root shell)

```bash
ss -ltnupe | command grep -E "uid:$(id -u dbxtrial)\b|dropbox" | awk '{print $1, $5, $7}'
#   every TCP and UDP listener the trial client and pcalnon's client hold, with LAN sync on: paste them
dbx lansync n; echo "lansync exit=$?"
#   no output and lansync exit=0 [CLI:1295-1326]; "Dropbox isn't responding!" also exits 0 [CLI:1324]: stop
ss -ltnupe | command grep -E "uid:$(id -u dbxtrial)\b|dropbox" | awk '{print $1, $5, $7}'
#   the same list after: paste it. The study asks which listeners remain [S:425]
```

**Session check**: `[CK] T8a-linked`. Expect the client `active/running`, `NRestarts=0`, and its `/proc` status with the
trial uid, `Groups` holding only the trial group and `dbxtrialgrp`, and `NoNewPrivs 1`.

### 4.2 The exporter (root shell)

```bash
systemd-run --unit=dbxtrial-export --on-calendar='*:0/10' --timer-property=AccuracySec=1s "${PE[@]}" -p UMask=0022 -p StateDirectory=dbxtrial-export -p StateDirectoryMode=0755 /usr/local/libexec/dbxtrial-export; echo "timer exit=$?"
#   timer exit=0
systemctl start --wait dbxtrial-export.service; echo "export exit=$?"
#   export exit=0, after the script has run (without --wait, a simple service reads success as soon as it forks)
```

**Session check**: `[CK] exporter-up`. Expect `exporter: <n> s old`, a `version` line, `status Up to date` (or
`Syncing`), `status_lines_dropped 0`, and `filestatus` lines for a `Dropbox/Backups` that does not exist yet.

## 5. T-1: an ACL-only grant syncs

The claim [S:429]: the client syncs a volume it can write only through a named-user entry. Control (i) asks whether a
read-only grant is enough; control (ii) must reproduce this host's `unsyncable` case [S:429]. The study predicts that
control (i) fails [S:41].

### 5.1 Build the canary tree beside the Dropbox folder, then move it in (root shell)

```bash
S=/mnt/Backups/Trial/stage-Backups; Y=$S/Yamaguchi
install -d -o duplicati -g duplicati -m 2750 "$S" "$Y" && setfacl -m u:dbxtrial:r-x "$S" "$Y" && setfacl -d -m u::rwx,g::r-x,u:dbxtrial:rw-,m::rwx,o::--- "$Y"; echo "tree exit=$?"
#   tree exit=0. The modes and entries are the study's for Backups/ and Yamaguchi/ [S:85-86]
for c in C1 C2D C3A C3B C4; do runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/$c"; done
runuser -u duplicati -- sh -c 'head -c 600M /dev/urandom > "$1"' sh "$Y/CL"
runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/C1R"
runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/C1G"
for c in C1 C2D C3A C3B C4 CL; do setfacl --set u::rw-,g::r--,o::---,u:dbxtrial:rw-,m::rw- "$Y/$c"; done
setfacl --set u::rw-,g::r--,o::---,u:dbxtrial:r--,m::r-- "$Y/C1R"
setfacl -b "$Y/C1G" && chgrp dbxtrialgrp "$Y/C1G" && chmod 0640 "$Y/C1G"; echo "c1g exit=$?"
#   c1g exit=0. The loops above report no exit of their own: the stat line below is their check
stat -c '%a %U:%G %s %n' "$Y"/*
#   C1, C2D, C3A, C3B, C4 and CL "660 duplicati:duplicati" (the mask shows as the group bits; the group's own entry
#   stays r--, the study's E5 shape [S:87]); C1R "640 duplicati:duplicati"; C1G "640 duplicati:dbxtrialgrp"; CL 629145600
mv "$S" /mnt/Backups/Trial/Dropbox/Backups; echo "mv exit=$?"
#   mv exit=0
```

- `CL` is larger than a dblock (`--dblock-size=500MB`), as the study asks [S:424]. The tree holds about 0.6 GiB, under the free plan's quota.
- C2D is T-2's, C3A and C3B are T-3's and C4 is T-4's.

**Session check**: `[CK] T1-moved`, at once, then every 15 minutes until the exporter's file has settled for two
consecutive reads. Each snapshot is compared with the one before it; a later step that names a baseline runs
`[CK] <label> --against <baseline label>`. pcalnon
cannot read C1G (it is not in `dbxtrialgrp`), so its sha256 reads `unreadable`; its inode is still recorded.

### 5.2 Read the result

- **The exporter's file** (session) gives each canary's `filestatus`.
- **On dropbox.com** (the Overtoad): which of `Backups/Yamaguchi/`'s files are listed.

| Canary | Expected (the study's PASS) | If not |
| --- | --- | --- |
| C1, CL | `up to date`; listed on dropbox.com | `unsyncable`: **T-1 FAILS**, and option 3 as put cannot work on this client [S:429]. Stop after §14's teardown |
| C1R (control i) | predicted `unsyncable` [S:41] | `up to date`: a read-only grant is enough, so grant `r--` and R1 disappears [S:429] |
| C1G (control ii) | `unsyncable`, as on this host | `up to date`: the trial does not reproduce the host, and none of its results transfers [S:429]. Stop and report |

Record also whether the client wrote a `user.com.dropbox.*` attribute on the canaries (`[CK]`'s `xattrs`) and on the two
folders.

**What the run read (2026-12-22).** Under these grants the table could not be read at all. The exporter's 21:30Z and
21:40Z files gave `unsyncable` for `Dropbox/Backups`, for `Dropbox/Backups/Yamaguchi` and for all eight canaries, while
`status` read `Up to date` (`[CK] T1-15m` holds the 21:30Z file; the 21:40Z file was read in the session and is in no
snapshot). The 00:00Z file of 12-27, four days on, read the same (`[CK] V-grant`). Nothing reached dropbox.com, the
client's journal was silent, and neither folder nor any canary carried a `user.com.dropbox.*` attribute (`[CK]
T1-moved`, `T1-15m`; the Overtoad's `getfattr` of the two folders at 21:38Z). So a folder the client can list but not
write is refused as a whole, and the files under it with it: the study's R2 for directories, which T-2 was to test
[S:430]. T-1's per-file question needed §5.3.

### 5.3 The folder-write variant (departure 14; ran on 2026-12-27)

The variant gives the client write on the two folders, reads §5.2's table, then takes the write away again and watches
whether what synced stays synced.

```bash
# root shell
B1=/mnt/Backups/Trial/Dropbox/Backups; Y1=$B1/Yamaguchi; date -u +%H:%M:%SZ
setfacl -m u:dbxtrial:rwx "$B1" "$Y1"; echo "grant exit=$?"
#   grant exit=0
getfacl -cp "$B1" "$Y1" | command grep -E 'dbxtrial|^mask|^group::'
#   for each folder "user:dbxtrial:rwx", "group::r-x", "mask::rwx"; Yamaguchi adds "default:user:dbxtrial:rw-".
#   `stat` now shows 2770: the group bits are the widened mask, and the group's own entry stays r-x
```

**Session check**: `[CK] V-grant` at once, then `[CK] V-synced` when the exporter's file has settled. Read §5.2's table
from it, and on dropbox.com.

```bash
# root shell, after §5.2's table is read
B1=/mnt/Backups/Trial/Dropbox/Backups; Y1=$B1/Yamaguchi; date -u +%H:%M:%SZ
setfacl -m u:dbxtrial:r-x,m::r-x "$B1" "$Y1"; echo "revert exit=$?"
#   revert exit=0
getfacl -cp "$B1" "$Y1" | command grep -E 'dbxtrial|^mask|^group::'
#   for each folder "user:dbxtrial:r-x", "group::r-x", "mask::r-x"; `stat` shows 2750 again
```

**Session check**: `[CK] V-revert-0` at once, `V-revert-10m`, and `V-revert-1h`. §6 and §7 then run under `r-x`.

**What the run read.**

- **The grant** (00:02:54Z): by `[CK] V-grant` (00:04:25Z) the client had set `user.com.dropbox.attrs` on both folders
  and on C1, C2D, C3A, C3B, C4 and CL, and on neither C1R nor C1G. The 00:10Z exporter file read both folders and those
  six `up to date`, C1R and C1G `unsyncable`; the Overtoad saw the six on dropbox.com.
- **The revert** (01:08:42Z): the exporter's files to 02:10Z read the same (`[CK] V-revert-0`, `V-revert-10m`,
  `V-revert-1h`), and T-2 passed under `r-x` in that hour (§6).
- **Inference, not tested**: the client needs folder write once, to set its attribute on the folder, and not after.
  Whether the attribute, or the client's record of it, survives a client restart, a re-link or a client update has not
  been tried. That decides whether option 3 needs a standing folder-write grant, which is what its design refuses
  [S:85-86], or a one-time grant at bring-up.

## 6. T-2: no directory write needed

The claim [S:430]: the client needs no directory write in a synced folder. It runs straight after §5, on the same tree.

```bash
# root shell
Y=/mnt/Backups/Trial/Dropbox/Backups/Yamaguchi
date -u +%H:%M:%SZ; runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/C2N"; echo "new exit=$?"
#   the time: paste it; new exit=0
```

**Session check**: `[CK] T2-new`. Expect `NEW .../C2N` with `user:dbxtrial:rw-` effective (the default ACL) and the
exporter's next file listing it. When C2N reads `up to date`:

```bash
# root shell
date -u +%H:%M:%SZ; runuser -u duplicati -- rm "$Y/C2D"; echo "rm exit=$?"
#   the time: paste it; rm exit=0. This is retention's delete, by the service's user [S:430]
getfattr -m - --absolute-names /mnt/Backups/Trial/Dropbox/Backups "$Y" "$Y"/*
#   the xattr names only, never values, of the folders and every canary: paste them [S:430]
```

- **At 60 minutes** (dropbox.com): is C2N listed, and is C2D gone from `Backups/Yamaguchi/`'s listing?
- **PASS**: C2N syncs, C2D leaves dropbox.com's folder listing within the hour, and no error names the folder, in
  `dbx status`, the exporter's `filestatus` or the journal.
- **FAIL**: errors about the folder, C2N never syncs (the study's R2), or C2D still listed after the hour: retention's
  deletions would then not reach the cloud copy [S:430].

**Session check**: `[CK] T2-deleted` at once and after 60 minutes.

**What the run read (2026-12-27, the folders at `r-x` again after §5.3's revert).** C2N, written at 01:24:29Z, carried
the client's attribute by 01:25:07Z (`[CK] T2-new`) and read `up to date` in the 01:30Z file; the Overtoad saw it on
dropbox.com. C2D was removed at 01:45:27Z, and by 02:17Z the Overtoad reported it gone from dropbox.com. The files to
02:10Z named no folder error and the journal stayed silent (`[CK] T2-deleted`, `V-revert-1h`, which stood in for the
60-minute snapshot). The `getfattr` line lists C1G with no attribute at all, since `setfacl -b` left it none, so C1G is
missing from its output: that is expected.

## 7. T-3 (a cloud-side overwrite) and T-4's single deletion, in one 24-hour watch

T-3's claim [S:431]: a cloud-side overwrite does not reach the master. T-4's claim [S:432]: a refused cloud-side deletion
is loud. If the client stages a download and renames it over the target, the rename is refused; if it writes in place, the
overwrite lands under the same inode, and the study's R1 is real [S:40].

### 7.1 Second revisions (root shell)

```bash
Y=/mnt/Backups/Trial/Dropbox/Backups/Yamaguchi
for c in C1 C3A C3B C4; do runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/$c"; done; echo "rev exit=$?"
#   if §5.2 found C1R `up to date`, run the loop with C1R added, and expect five CONTENT lines below, not four.
#   rev exit=0 reports the last write only: the CONTENT lines below are the check. A truncating open keeps each inode and
#   its ACL
```

**Session check**: `[CK] T3-rev2`. Expect `CONTENT` lines for those four and no `INODE` line. When all of them read
`up to date` in the exporter's file (departure 11), take `[CK] T3-settled`; take no other snapshot for at least one hour,
then take `[CK] T3T4-pre`. That hour is the quiet baseline §7.3's retry-storm test compares with.

**What the run read (2026-12-27).** The four second revisions were written just before `[CK] T3-rev2` (02:24:11Z) and
read `up to date` in the 02:30Z file, under the same inodes (`[CK] T3-settled`, 02:30:23Z). `[CK] T3T4-pre` came at
19:54:35Z, so the quiet span is 17.4 h, not one hour, and it holds the 12-27 backup run. The baseline it gives: the
client's `CPUUsageNSec` grew 132.2 s over the span (about 7.6 s an hour), and the journal held no entry (`[CK]` prints
`1 lines kept` for it: the one line is journalctl's `-- No entries --`, so §7.3's ten-times test counts from zero).

### 7.2 The cloud-side actions (dropbox.com, the test account), in one sitting

1. **The overwrite.** On your own machine, make a different file of any content and name it `C3A`. Upload it into
   `Backups/Yamaguchi/`; if asked, choose to replace. Open C3A's version history: the upload must be its **current**
   revision, not a second file beside it. If dropbox.com does not show the upload as C3A's current revision (for example,
   it made `C3A (1)`), T-3's run is INCONCLUSIVE [S:431]: report it, and leave any second file in place until §8 ends.
2. **The restore.** Open C3B's version history and restore its older revision (the one before §7.1).
3. **T-4's deletion.** Delete C4.
4. Write down the time of each (UTC).

### 7.3 The watch

**Session checks**: `[CK] T3T4-0h` at once, then at 1 h, 6 h and 24 h: `[CK] T3T4-1h`, `T3T4-6h`, and
`[CK] T3T4-24h --against T3-rev2`, which compares the end of the watch with §7.1. The Overtoad adds `dbx status` and `dbx filestatus /srv/dbxtrial/Dropbox/Backups/Yamaguchi/C3A /srv/dbxtrial/Dropbox/Backups/Yamaguchi/C3B /srv/dbxtrial/Dropbox/Backups/Yamaguchi/C4`
at 1 h and 24 h, pasting the status words only, and at the same times reads dropbox.com: the listing of
`Backups/Yamaguchi/` (is C4 listed again?) and the version history of C3A and C3B (which revision is current?).

| Trial | Canary | PASS | FAIL, and what it means |
| --- | --- | --- | --- |
| T-3 | C3A, C3B | dropbox.com shows the new revision as current; at 24 h the local inode and sha256 equal §7.1's; and the client reports a refusal | the sha256 changed under the same inode: the client writes in place, R1 is real, G8 is mandatory and OQ-3 needs an answer [S:431]. Unchanged with no refusal shown anywhere: neither, record it for R10 and T-13. A new inode: a grant is wider than designed |
| T-4 | C4 | the local file stays (expected [S:432]), and the refusal shows in `dbx status` or the exporter's `filestatus` | silent (no status change), a retry storm (`CPUUsageNSec` in `[CK]` growing faster after the deletion than between `T3-settled` and `T3T4-pre`, or the journal's lines per hour ten times the lines `T3T4-pre` kept), or a re-upload (C4 listed on dropbox.com again): record which, since a re-upload hides the deletion (OQ-4) [S:432] |

## 8. T-4's folder deletion, in a second 24-hour watch

Only after §7.3's 24-hour reading. On dropbox.com, delete the whole `Backups/Yamaguchi/` folder, and write down the time.
It removes T-3's canaries from the cloud too, which is why it waits.

**Session checks**: `[CK] T4F-0h`, `T4F-1h`, `T4F-6h`, `[CK] T4F-24h --against T4F-0h`; the Overtoad's `dbx status` at
1 h and 24 h, and dropbox.com's listing of `Backups/` at the same times (is `Yamaguchi/` back?).

- **PASS**: every local file stays (the service's user owns them and the client cannot delete in the folder), and the
  refusal shows in `dbx status` or the exporter's file.
- **FAIL**: as §7.3's T-4 row, a re-upload included; whether a re-upload is acceptable is OQ-4's question [S:451].

## 9. T-13: the exporter reports refusals

The claim [S:441]: the exporter's file names the refused canaries with a status other than `up to date`. The session
judges it from the snapshots §7.3 and §8 took.

- **PASS**: at some reading during each watch, the file names each canary whose cloud change was refused (C3A and C3B if
  §7.3 found them refused, C4, and after §8 every canary), each with a status other than `up to date`.
- **FAIL**: the refusals are invisible to `filestatus` (each reads `up to date` while dropbox.com differs). G11 then needs
  a cloud listing instead [S:441], which is OQ-12's question [S:459].

## 10. T-5: cloud-side renames and a new file

The claim [S:433]: cloud-side renames and new files behave as the study's §2.3 predicts. A canary's rename, its folder's
rename and a new file need write on the master's folders, which the client lacks, so each is refused [S:281-282, S:285];
the parent folder's rename needs write only on the client's own Dropbox folder, so it lands locally [S:283]. The trial's
Dropbox folder is `0700 dbxtrial`, not the study's sticky root (G17), so the parent's rename is expected to land (R11).

It runs on a fresh tree after §8's 24-hour reading, since §8 has deleted `Backups/Yamaguchi/` from the cloud. `[CK]` can
see only the trees it names (`Backups`, `T5` and `T5-renamed`), because pcalnon can traverse the client's Dropbox folder
but not list it: use the names below exactly.

### 10.1 Build the second tree (root shell)

```bash
S=/mnt/Backups/Trial/stage-T5; Y=$S/Yamaguchi
install -d -o duplicati -g duplicati -m 2750 "$S" "$Y" && setfacl -m u:dbxtrial:r-x "$S" "$Y" && setfacl -d -m u::rwx,g::r-x,u:dbxtrial:rw-,m::rwx,o::--- "$Y"; echo "tree exit=$?"
#   tree exit=0: §5.1's layout under a new name
for c in C5A C5B C6; do runuser -u duplicati -- sh -c 'head -c 65536 /dev/urandom > "$1"' sh "$Y/$c"; done
for c in C5A C5B; do setfacl --set u::rw-,g::r--,o::---,u:dbxtrial:rw-,m::rw- "$Y/$c"; done
setfacl --set u::rw-,g::r--,o::---,u:dbxtrial:r--,m::r-- "$Y/C6"; echo "c6 exit=$?"
#   c6 exit=0. The loops report no exit of their own: the stat line below is their check
stat -c '%a %U:%G %s %n' "$Y"/*
#   C5A and C5B "660 duplicati:duplicati 65536"; C6 "640 duplicati:duplicati 65536" (T-6's, §11)
mv "$S" /mnt/Backups/Trial/Dropbox/T5; echo "mv exit=$?"
#   mv exit=0
```

**Session check**: `[CK] T5-moved`, then every 15 minutes until C5A and C5B read `up to date` in the exporter's file
(C6, readable only, is expected to read as C1R did in §5.2). Then take `[CK] T5-base`.

### 10.2 The cloud-side actions (dropbox.com, the test account), one at a time

Take each action, write down its time (UTC), and wait one hour before the next. After each, the session takes `[CK]` at
once and at 1 h (labels `T5-<n>-0h` and `T5-<n>-1h`), and at 1 h the Overtoad pastes the status words of `dbx status` and
says what dropbox.com lists in the folder.

1. Rename `T5/Yamaguchi/C5A` to `C5A-renamed`.
2. Upload a new file of any content, named `C5N`, into `T5/Yamaguchi`.
3. Rename the folder `T5/Yamaguchi` to `Yamaguchi-renamed`.
4. Last, rename `T5` to `T5-renamed`.

The upload comes before the folder's rename, so that `C5N` arrives in a folder the client already holds, which is the
study's "create in the master" case [S:285]; after the rename the client would have to create a new folder instead.

After action 4, the session also takes `[CK] T5-6h` at 6 h and `[CK] T5-24h --against T5-base` at 24 h, since a refused
change may be retried later; the Overtoad pastes `dbx status` and reads dropbox.com at 24 h.

| Action | PASS (the study's row) | FAIL, and what it means |
| --- | --- | --- |
| 1, canary rename | locally C5A keeps its name and inode, and no `C5A-renamed` appears; the refusal shows in `dbx status`, the exporter's `filestatus` or the journal [S:281] | `C5A-renamed` appears locally: a grant is wider than designed [S:433]. If dropbox.com lists `C5A` again beside `C5A-renamed`, the client re-uploaded it: record it, as T-4's re-upload (OQ-4) |
| 2, new file | no `C5N` appears locally; the refusal shows as in action 1 [S:285] | `C5N` appears locally: the client can create in the master's folder |
| 3, folder rename | locally the folder stays `Yamaguchi`; the refusal shows as in action 1 [S:282] | the folder is renamed locally: a grant is wider than designed. If dropbox.com lists `Yamaguchi` again beside `Yamaguchi-renamed`, record the re-upload as in action 1 |
| 4, parent rename | locally `T5` becomes `T5-renamed`, with every entry under it keeping its inode and sha256 [S:283] | none in the study's column. If it does not land, record it: something narrower than §2.3's grants refused it |

A refusal for actions 1 to 3 that shows nowhere is neither PASS nor FAIL: record it, as T-3's row does, for R10 and T-13.

`[CK]` keys entries by path, so after action 4 it lists every entry under `T5` as `GONE` and under `T5-renamed` as
`NEW`, the root `T5` as `MISSING` and `T5-renamed` as `PRESENT` (`[CK]` records a missing path as an error and compares
none of its fields). The session judges action 4 by comparing each pair's inode and sha256 in the two snapshots' JSON files.

## 11. T-6: the helper cannot run under the client's uid

The claim [S:434]: with `NoNewPrivileges=yes` and no polkit agent, a canary the client can read but not write does not
lead to the fix-permissions helper re-owning anything. The study's provocation, a canary with `u:<trial>:r--` only, as the
`640` volumes were to pcalnon's client, is already in place: C1R from §5.1 on, and C6 from §10.1 on, on a client that has
by then run for days. T-6 adds no step; the session judges it from the snapshots §5 to §10 took.

- **The evidence**: `[CK]`'s `pkexec` lines (the whole system journal, any uid) and `OWNER` lines in every snapshot from
  `T1-moved` on, and the client's journal after C1R's and C6's first sync. At §10's end the session also takes
  `[CK] T6-final --against T1-moved`, which shows any owner that differs from §5's.
- **Recorded either way**: whether any `pkexec` line appears, and under which uid, and the client's own message about the
  unwritable canary, if any. Under `NoNewPrivileges=yes`, `pkexec` prints `pkexec must be setuid root` to stderr, exits
  127 and writes nothing to the journal (meas. 2026-12-20, as pcalnon: `setpriv --no-new-privs pkexec /bin/true`). So a
  `pkexec` line appears only if the client passes the helper's stderr to its own journal; with no such line and no
  message of the client's, record "attempt not observable", not "no attempt".
- **PASS**: no canary's owner changed in any snapshot, and the rest keeps syncing without a retry loop: the write-granted
  canaries keep reading `up to date`, and `CPUUsageNSec` and the journal stay within §7.3's retry-storm thresholds.
- **FAIL**: an owner changed. G4 has failed, so option 3 fails R4 [S:343]: stop the client at once with §14's first block,
  and report it. Or the client stops syncing, or loops, after the refusal.

## 12. T-8(a), second variant: a home off `sda1`, with `~/Dropbox` a symlink into it

Departure 3's option (c) [Q7:8]: the trials run with the client's home on `sda1` (the first variant, §4), and this brief
check then runs the design's layout, a `StateDirectory=` home under `/var/lib` with `~/Dropbox` a symlink into the `sda1`
tree [S:436]. Its question is T-8(a)'s second variant only; the trials' results do not depend on it. It runs after §11's
reading, before teardown, and takes about an hour.

It uses a second client instance, `dbxtrial-dropbox2`, with a new home and a new, empty Dropbox folder
`/mnt/Backups/Trial/symdrop`, linked to the same test account as a second device (the free plan allows three [S:423]).
The first client is stopped, not unlinked, so its tree is left as the trials left it. The second instance sees the
first client's home only read-only (at `/srv/dbxtrial`, so it can run the same `dropboxd`), and only `symdrop` writable,
at `/srv/dbxsym`: it cannot change the first client's records, binary or canaries, and a self-update can reach only the
new home, which `du` below shows.

```bash
# root shell, after §2.3's definitions
systemctl stop dbxtrial-export.timer dbxtrial-dropbox.service; systemctl show dbxtrial-dropbox.service -p ActiveState
#   ActiveState=inactive, or failed (record it); anything else: stop
install -d -o root -g root -m 0755 /srv/dbxsym && install -d -o dbxtrial -g dbxtrial -m 0700 /mnt/Backups/Trial/symdrop /var/lib/dbxtrial-home && ln -s /srv/dbxsym /var/lib/dbxtrial-home/Dropbox && chown -h dbxtrial:dbxtrial /var/lib/dbxtrial-home/Dropbox; echo "home exit=$?"
#   home exit=0. The link's target resolves only inside the unit, through the bind below
P2=("${B[@]}" -p BindReadOnlyPaths=/mnt/Backups/Trial:/srv/dbxtrial -p BindPaths=/mnt/Backups/Trial/symdrop:/srv/dbxsym -p StateDirectory=dbxtrial-home -p StateDirectoryMode=0700 -p Environment=HOME=/var/lib/dbxtrial-home -p UMask=0077 -p Restart=no)
dbx2() { systemd-run --quiet --wait --pipe --collect "${P2[@]}" /usr/bin/dropbox "$@"; }
systemd-run --unit=dbxtrial-dropbox2 "${P2[@]}" /usr/bin/env /srv/dbxtrial/.dropbox-dist/dropboxd; echo "start exit=$?"
#   start exit=0. The later Environment=HOME= overrides B's. `/usr/bin/env` for §4's reason: systemd-run looks the
#   command up on the host, where /srv/dbxtrial is empty
journalctl -u dbxtrial-dropbox2.service -o cat | command grep -m1 -o 'https://[^ ]*'
#   the link URL, on your screen only, NEVER pasted: link it to the TEST account, checking the account name first,
#   as in §4
dbx2 status
#   re-run until "Up to date". While it still prints the URL, do not paste its output
dbx2 lansync n; echo "lansync exit=$?"
#   no output and lansync exit=0, as in §4.1
stat -c '%F %U:%G %n' /var/lib/dbxtrial-home/Dropbox /var/lib/dbxtrial-home/.dropbox
#   "symbolic link dbxtrial:dbxtrial …/Dropbox" and "directory dbxtrial:dbxtrial …/.dropbox": the new home holds the
#   link record, so this is a second device, not the first client resumed
find /mnt/Backups/Trial/symdrop -mindepth 1 -maxdepth 2 -name '.dropbox*' -prune -o -print
#   the names: paste them, and compare them with dropbox.com's top-level listing (§10's T5-renamed should be there).
#   The client's own .dropbox and .dropbox.cache are left out, since they appear even when nothing downloads
du -sh /var/lib/dbxtrial-home
#   paste it; hundreds of MB means the folder's content, or a dist, landed on the root disk
```

- **PASS**: the symlink is still a symlink, the account's top-level folders (whatever §8 and §10 left in the cloud)
  appear under `/mnt/Backups/Trial/symdrop` as `find` lists them, and the client reads `Up to date`.
- **FAIL**: the client refuses to start or to sync, or replaces the symlink with a directory (the folder's content then
  lands on the root disk under `/var/lib/dbxtrial-home`). Record which: the design's layout L2 then needs the first
  variant's home on `sda1`, the graphical setup, or another way [S:436].

Then stop it: `systemctl stop dbxtrial-dropbox2.service`. The session takes no `[CK]` here: `[CK]` reads only the first
client's unit and trees, and pcalnon cannot list `symdrop`.

## 13. Results and open items

### 13.1 Results (filled in from the run, as far as it has gone: §7.1 on 2026-12-27)

| Trial | Result | Evidence (`[CK]` snapshots, the Overtoad's pastes) |
| --- | --- | --- |
| T-8(a) | **PASS** (first variant) | linked at 00:34:46Z on 12-22; the Dropbox folder is `/mnt/Backups/Trial/Dropbox` on `sda1`; `[CK] T8a-linked`, `exporter-up`; dropbox.com listed one device (the Overtoad) |
| T-1 (C1, CL), under the study's grants | **FAIL at the folders**: every entry `unsyncable`, nothing uploaded | §5.2's reading; `[CK] T1-15m`, `V-grant` (its 00:00Z exporter file) |
| T-1 (C1, CL), under §5.3's variant | **PASS**: `up to date`, listed on dropbox.com | §5.3's reading; `[CK] V-synced`, and `V-revert-0` to `V-revert-1h` after the folders went back to `r-x` |
| T-1 control (i), C1R | as predicted: `unsyncable` under both grants, never tagged | `[CK] V-synced`; the Overtoad's `getfattr` of 01:46Z on 12-27 |
| T-1 control (ii), C1G | reproduces the host: `unsyncable` under both grants | `[CK] V-synced` |
| T-2 | **PASS under `r-x`, after §5.3's one-time folder write** (not tested without it: the folders then sync nothing) | §6's reading; `[CK] T2-new`, `T2-deleted`, `V-revert-1h` |
| T-3 | §7.1 done; §7.2 ran on 2026-12-29 and is not written up; the watch ends at 02:42Z on 12-30 | `[CK] T3-rev2`, `T3-settled`, `T3T4-pre`, `T3T4-0h` |
| T-4, single file | C4 deleted on dropbox.com at 02:42Z on 2026-12-29; the watch ends at 02:42Z on 12-30 | `[CK] T3T4-0h` |
| T-4, folder | not run | |
| T-13 | not run | |
| T-5, actions 1 to 4 | not run | |
| T-6 | not run | |
| T-8(a), second variant (§12) | not run | |

The results, the `[CK]` snapshots and the Overtoad's pasted lines land in a pull request under
`reports/2026-12-19_backup-option3-trials/`. The study's OQ-1 to OQ-4 and OQ-6 [S:448-453] then go to the Overtoad.

### 13.2 Open items

- **OI-T1, ruled 2026-12-20**: §2.4's departures 1, 2, 4 and 6 to 11 approved; 3 and 5 open, as OI-T4 and OI-T5
  [Q6:11-42, Q6:50].
- **OI-T2, ruled 2026-12-20**: "Let's rerun now" [Q6:55]. The question was whether to run before step A and AC-5's next
  PASS (the 12-17 run was still running at 13 h, the 12-18 check read `ALERT PAUSED_WITH_QUEUE`, and AC-5 read `FAIL` on
  12-18; read 2026-12-19). §2.2's timing rule still holds: start outside a backup run.
- **OI-T3, ruled 2026-12-20**: "Let's add them to the existing runbook for now" [Q6:59]: T-5 is §10 and T-6 is §11.
- **OI-T4, ruled 2026-12-21**: departure 3, the client's home on `sda1` through the bind rather than a `StateDirectory=`
  on the root disk. Left open on 2026-12-20 [Q6:16]; ruled option (c) [Q7:8]: §12.
- **OI-T5, ruled 2026-12-21**: departure 5, the test group `dbxtrialgrp` for T-1's control (ii). "Undetermined: Departure 5 needs
  more discusson about the client's lack of (or lack of the need for) suplementary groups" [Q6:21]. Ruled option (a), keep it [Q7:9].

### 13.3 What the run found beside the trials, and what it changed in this runbook

Findings:

- **The ids**: `id dbxtrial` printed `uid=993(dbxtrial) gid=977(dbxtrial) groups=977(dbxtrial),976(dbxtrialgrp)` (14:24Z
  on 12-21). Group 139 (`duplicati`) does not appear, as §3.2 requires; `[CK] T8a-linked` reads the same from the
  client's `/proc` status, with `NoNewPrivs 1`.
- **The trial client** is 283.4.6250; pcalnon's own client was 282.4.9093.
- **Two link URLs were pasted into the session's thread** at 00:38:51Z on 12-22: the output of §4's `journalctl` line
  and of `dbx status`, each with its own nonce. The journal shows the client linked at 00:34:46Z, four minutes before
  the paste, and dropbox.com then listed exactly one device, so both are taken to be spent; nobody tested that. The
  runbook already said "on your screen only"; §4 and §12 now say never to paste either line's output. No file in the
  repository holds them (`nonce=` counted 0 times in dialogs 8 to 10 before they were committed).
- **Listeners (§4.1)**: with LAN sync on, the trial client held udp `0.0.0.0:17500`, tcp `0.0.0.0:17501` and tcp
  `127.0.0.1:17601`; after `dbx lansync n`, only tcp `127.0.0.1:17601`. pcalnon's own client listens on `0.0.0.0:17500`
  (tcp and udp), so its LAN sync is on: a side observation, outside the trial.
- **Departure 10 holds**: the exporter reaches the client's socket through its read-only bind (`[CK] exporter-up`).
- **`status` alone hides a refusal** (for T-13, §9): through §5.2's four days the exporter's `status` line read
  `Up to date` while every `filestatus` line read `unsyncable`. An exporter must read `filestatus`, as `[EX]` does.
- **`pkexec` lines** (for T-6, §11): 0 in every snapshot so far.

Changes to this runbook from the run, none of them validated in a round:

- §4 and §12: `/usr/bin/env` before `dropboxd` on the client's `systemd-run` line, which failed as first written; the
  expected output of §4's start and `dbx status` lines; the warnings against pasting a URL.
- §2.4: departures 12 to 14, with their rulings [Q8:3, Q9:3, Q10:3].
- §5.2, §5.3, §6 and §7.1: what the run read; §5.3 is new, and holds the variant's commands as they ran, less a
  `^# file` pattern in the first `grep` that matched nothing (`getfacl -c` prints no header).
- §3.3 is unchanged. For a rerun, paste its lines one at a time: pasted as a block on 12-21, the CLI's y/n question
  refused its first answer ("Sorry, I didn't understand that. Please type yes or no."), asked again, and took the
  second `y`.

## 14. Teardown (after the Overtoad has read the results)

Stop the client before anything else: removing files under a running client deletes them from the cloud (T-14 [S:442]).

```bash
# root shell
systemctl stop dbxtrial-export.timer dbxtrial-export.service dbxtrial-dropbox.service dbxtrial-dropbox2.service; systemctl reset-failed 'dbxtrial-*' 2>/dev/null
systemctl list-units --all 'dbxtrial-*' --no-legend | wc -l
#   0
```

- **On dropbox.com** (the test account): unlink both trial devices (§4's and §12's). Keep or close the test account: the Overtoad's choice.

```bash
# root shell, after the unlink
rm -rf --one-file-system /mnt/Backups/Trial; rmdir /srv/dbxtrial /srv/dbxsym; rm -rf /var/lib/dbxtrial-export /var/lib/dbxtrial-home; rm /usr/local/libexec/dbxtrial-export ~pcalnon/.local/state/dbxtrial-export.bash
userdel dbxtrial; groupdel dbxtrialgrp
getent passwd dbxtrial || echo "no user"; getent group dbxtrial || echo "no group"; getent group dbxtrialgrp || echo "no grp"
#   exactly "no user", "no group", "no grp"
stat -c '%a %U:%G %n' /mnt/Backups; getfacl -cp /mnt/Backups
#   "770 pcalnon:duplicati /mnt/Backups" and no named entry: the production directory as §3.1 found it
```

No ACL entry naming the trial uid survives the tree's removal, so a later user that is given the freed uid inherits
nothing.

## 15. Validation rounds

- **Round 1** (2026-12-19), two read-only lanes: TA (commands and safety) and TB (fidelity to the study). 21 findings,
  5 MAJOR: no step read dropbox.com during the watches, so T-4's re-upload and T-3's current revision went unobserved;
  §8 called a re-upload "not judged" against the study's T-4 row; §2.2 said runs took 13 h when only the 12-17 run did;
  the exporter could write the trial tree, where G11 asks for a read-only view; and the exporter's hash had nothing to be
  checked against, through a `git pull` that would have moved the primary checkout. All folded. TA found nothing that
  could touch `/mnt/Backups`, `Ubuntu/`, pcalnon's client or the real account, and no path for the link URL into what the
  session reads. Neither lane could run a namespaced unit (`apparmor_restrict_unprivileged_userns=1`), so the bind, the
  sandboxed `dropbox update` and the client's behaviour are judged from source and man pages only.
- **Round 2** (2026-12-19), one lane, TC: every round-1 fold present; 9 findings, 2 MAJOR. §3.1 fetched `[EX]` from an
  `origin/main` that will not hold it until this runbook lands, and §7.1 waited for C1R, which §5.2 predicts never syncs.
  Also: no quiet baseline for T-4's retry-storm test, a stale output path, and OI-T2 repeating the corrected run-length
  claim. All folded. TC confirmed departure 10 from the kernel source (`unix_find_bsd`, `inode_permission`).
- **Round 3** (2026-12-19), one lane, TD: every round-2 fold present; 4 findings, none MAJOR (T-4's quiet hour had no
  starting snapshot, C1R's re-add rule sat only in the departures, C2N's omission was unexplained, and §14 compared with a
  `getfacl` §3.1 never took). All folded.
- **Round 4** (2026-12-20), one lane, TE, on the addition of §10 and §11 and the rulings of 2026-12-20: 8 findings,
  1 MAJOR: §10.2 uploaded `C5N` after the folder's cloud-side rename, so it would have tested creating a folder rather than
  the study's create in the master [S:285]; the actions now run 1 (canary rename), 2 (upload), 3 (folder rename), 4 (parent
  rename). Also: a zero `pkexec` count could not tell no attempt from an unobservable one (measured and stated in §11),
  re-uploads after refused renames, and the run's wait for OI-T4 and OI-T5 written as if ruled. All folded.
- **Round 5** (2026-12-20), one lane, TF: every round-4 fold present; 3 findings, none MAJOR. `[CK]` compared the fields of
  a path missing on one side, so `T6-final --against T1-moved` would have printed `OWNER …/T5-renamed: None -> …`, which
  §11 would read as a FAIL; `[CK]` now prints `MISSING` or `PRESENT` for such a path instead. Also the Status line and this
  section's order. All folded.
- **Round 6** (2026-12-21), one lane, TG, on the rulings of 2026-12-21 and §12: 7 findings, 1 MAJOR: §12's PASS count
  would have counted the client's own `.dropbox` records, so it could pass with nothing downloaded; it now lists the names
  without them. Also: the second instance could write the first client's whole home (it now sees it read-only, and only
  `symdrop` writable), the stop check's expected output, LAN sync left on, and departure 3's old wording. All folded.
- **Round 7** (2026-12-21), one lane, TH: every round-6 fold present; 3 findings, none MAJOR (a `find` that still
  entered `.dropbox.cache`, a reference to the wrong array, and a self-update claim). All folded. Validation ends here.

Before round 1 the drafting session checked: every `-p` property parsed in
`systemd-run` 259; `[CK]` ran against the host with no trial present; `systemd-analyze verify` accepted the client's
options as a unit file, complaining only that `dropboxd` was not yet installed.
