# Offsite route, option 3: a dedicated Dropbox user (design study)

- **Project**: Juniper (workstation backup infrastructure, host `yamaguchi`)
- **Repository**: juniper-ml
- **Author**: Paul Calnon (drafted by Claude Code)
- **Document Type**: Design study
- **Date**: 2026-11-30
- **Status**: DRAFT, validated in rounds 1 to 6 (§9)

The Overtoad answered ruling 5's question in its free-text field: "let's dig into option 3 in more detail, with a more detailed description of the associated architecture, normal operations, risks, and guardrails" [Q:36-37]. This study gives that detail so the Overtoad can decide whether the route's design develops option 3. It decides nothing and builds nothing; every step it names is the Overtoad's, later. What is ruled stays ruled: the route is deferred [A:690]; ruling 6's per-tree owner list and polkit rule are built whatever the route [A:702]; D-14's read-only master stands as ruled [D:1744-1757; A:655]. Option 3 would amend it: D-14 makes every volume read-only to all but the service (volumes `0640` [A:655]), while option 3 gives the client write on every volume's content (§2.3), which only the Overtoad can rule (OQ-11).

## Keys and labels

| Key | Source |
| --- | --- |
| `[D:n]` | `notes/JUNIPER_2026-09-21_JUNIPER-ECOSYSTEM_BACKUP-INFRASTRUCTURE-INTEGRATED-DESIGN.md`, line n (sha256 `0c44da60…`, the worktree at `8e27da33`) |
| `[A:n]` | `notes/JUNIPER_2026-10-03_JUNIPER-ECOSYSTEM_BACKUP-SYSTEM-STATE-ASSESSMENT-AND-RECOVERY-PLAN.md`, line n (sha256 `1406a14e…`, as juniper-ml#2721 left it; the study was drafted against `43c4f5af…`, which differs on five lines, none of them cited here) |
| `[RB:n]` | `notes/JUNIPER_2026-11-26_JUNIPER-ECOSYSTEM_BACKUP-PHASE-E-RUNBOOK.md`, line n (sha256 `9e9c01b6…`, as juniper-ml#2721 landed it; the study was drafted against the runbook's round-3 freeze, `9b7de0d5…`, and its citations were re-keyed to the landed text, §9) |
| `[Q:n]` | `reports/2026-11-30_backup-dropbox-dedicated-user-study/dialog2_rulings_4_to_7.txt`, the 11-26 dialog and its 11-30 answers, verbatim (sha256 `370df787…`) |
| `[PR:n]` | `util/ad-hoc/yamaguchi_acceptance_probe.py` (1.5.0, sha256 `7d87e6f9…`) |
| `[WD:n]` | `util/ad-hoc/yamaguchi_watchdog.py` (sha256 `aa789a22…`) |
| `[CLI:n]` | `/usr/bin/dropbox`, the host's Dropbox CLI (version 2026.05.06), read 2026-11-30 |
| `[F:n]` | an earlier agent's web research on the Dropbox Linux client, 2026-11-26 (98 lines, sha256 `54242c13…`), not published: it stays on the host, in the repository's gitignored `tmp/`; leads, not facts |
| H1 to H9 | read-only host probes, read 2026-11-30; commands in §8.2 |
| SA-C1 to SA-C5 | validation round 1's controls (lane SA), run 2026-11-30; scripts and outputs in §8.3 |
| SC-K1 to SC-K5 | validation round 2's controls (lane SC), run 2026-11-30; scripts and outputs in §8.3 |
| E1 to E5 | scratch experiments, run 2026-11-30; scripts and outputs in §8.3 |
| U1 to U20 | web pages, fetched 2026-11-30; URLs in §8.1 |
| S1 to S8 | generic web searches, 2026-11-30; their result summaries are leads only (§8.1) |
| man pages | read 2026-11-30 on the host with `man -P cat` |

Every claim carries one label: **cited** (a bracketed key with a line), **measured** (`meas.` with a probe or experiment id, whose command §8 gives), **documented** (`doc.` with a URL id or a man page), or **inference** (`inf.`, with its reasoning). A **lead** is a forum post or search summary that this study does not treat as fact. Where nobody has tested something on this host, it is in §6 with a test. `meas. E2` cited for the client's access measures the owner class: the client's result is an inference through acl(5)'s check order (§8.3), since no second uid could be exercised on this host (no `newuidmap` or `newgidmap` helper; `apparmor_restrict_unprivileged_userns=1`).

## 0. Summary

Option 3, as put: "A second headless client under a new uid, given file write but no directory write on the master through ACLs: a cloud-side delete would fail, but an overwrite in place would still reach the master. Closest to owners per tree; untested on this client, and a second linked device on the account" [Q:33-35].

What this study found, in order of how much the decision depends on it:

1. **The kernel half works as option 3 assumes.** With search but no write on the master's directory and write on a volume, a delete, a rename, a create, a hard link into the master and a temporary-file-then-rename replacement are all refused, while a truncating open, an in-place write and a `user.*` xattr on the file succeed (meas. E2). A hard link out of the master, into a directory the client can write, succeeds for a caller that can read and write the file (doc. proc_sys_fs(5); this host sets `protected_hardlinks=1`; meas. SA-C2); it adds no entry to the master and removes none. So "an overwrite in place would still reach the master" is true when the client writes downloads in place. If it stages them in `.dropbox.cache` and renames them over the target, the rename is refused, and the overwrite with it unless the client then falls back to writing the file in place, which nobody has checked. T-3 detects both (the content changes under the same inode). Dropbox documents neither; its help center calls the cache "a staging area for downloading and uploading files" (doc. U8), which suggests staging but does not show it (inf.). Trial T-3 decides it. If the client writes in place, the residual is not one damaged volume: anyone holding the account can overwrite every volume, which reaches the master, and then delete them permanently, which removes their version history (doc. U6), so the master and the cloud copy are lost together (R7).
2. **Nobody knows whether the client syncs with an ACL-only write grant.** This host's only evidence is that `640 duplicati:duplicati` volumes read `unsyncable` while `660` ones sync [A:436; RB:656], and that `640` volumes `pcalnon` owns do not read `unsyncable` either (18 of them on 2026-11-29, 9 dblock and 9 dindex, while AC-7 read `PASS` with 0 unsyncable: meas. H9). All of them sat in a directory pcalnon owns (`2770 pcalnon:duplicati` today, meas. H2; D's `0770 pcalnon:duplicati` of 09-21 [D:174] is the volumes' mode), so the client also had directory write, through the owner class, and the evidence shows that file write decided sync while directory write was present, but not whether directory write is needed too, nor how the client treats a named-user entry. Trial T-1 decides it, and its read-only control decides whether the write grant, and with it finding 1's residual, is needed at all. The evidence predicts that the control fails: an access test (an access check, an open for writing, a `user.*` xattr set, which needs write permission, xattr(7)) sees the effective permission, not which ACL class granted it, a test of ownership or mode bits (R3) sees no write on a `0640` file the client does not own either, and the 14 `unsyncable` volumes matched the count of `640` volumes readable only through the group, kind by kind [A:436] (inf.). So the write grant is the expected case, and with it finding 1's residual is possible; whether it is real is T-3's question (finding 1: U8 suggests staging, inf.). The same reasoning leans against the master's directories, where option 3 gives the client `r-x`: the client set its attribute on every `Backups/` entry, directories included, while it had directory write [D:204-207], and option 3's directories refuse that set (meas. E2 row j), so if the attribute is what decides sync, for directories as for files, T-2 fails (R2; inf.).
3. **A default ACL takes the master's modes away from the unit's `UMask`.** With a default ACL on the directory the umask is ignored (doc. umask(2); meas. E1: umasks 017, 027, 022 and 077 gave identical results). Duplicati's create mode carries group read-write (cited evidence: files land `0660` under `0017` [A:439]), so new volumes would get the client's `rw-` and the group's effective `r--`, while `stat` shows `0660` (meas. E5). D-14's own `chmod 0640` step, run after the ACL, silently takes the client's write away, until a recalculating `setfacl` such as D-14's next line [D:1798] restores it (meas. SA-C3), and on option 3's volumes, whose owning-group entry is `r-x`, also sets the mask to `rwx` (`stat` `0670`, the group effective `r-x`: meas. SC-K1); a group-write `chmod` or a `setfacl` recalculation widens the mask (meas. E3). The probe and the permission script must become ACL-aware.
4. **The fix-permissions helper would end D-14 if it ran; inside the unit it is refused twice, by `NoNewPrivileges=yes`, which does not depend on its command line, and by polkit's default `auth_admin`, which needs an agent the unit's process lacks (inf.); G5 would refuse it a third time.** The helper's observed form re-owns the whole root to uid 1000, the client's own uid [RB:647] (meas. H7). Run by a client under the new uid, it would presumably pass that uid, and make the client the owner of every master file and directory, which ends D-14 for the master (inf.). `NoNewPrivileges=yes` stops `pkexec` from gaining privileges (doc. systemd.exec(5)), and polkit can refuse on the subject's user or system unit (doc. polkit(8)). Ruling 6's exact-command rule would not match the new uid's command, whose arguments carry the uid and the root (inf. from [RB:647]).
5. **Monitoring, as built, cannot see another user's client.** AC-7 reads this user's daemon, socket and `~/.dropbox/info.json` [PR:158-159, 1104-1159]. A client's sockets are `0600` in a `0700` directory (meas. H2, pcalnon's client), and connecting needs write on the socket (doc. unix(7)). AC-7's "Dropbox daemon carries gid 139" [D:2958] inverts under option 3: the client must not be in group 139. A status exporter, run as the client user, answers this without opening a control channel across users (new).

Smaller findings: the copy at `/mnt/Backups/Ubuntu/.dropbox-dist` is not a prepared second instance, and option 3 should not use it (§1.5). Migration order is the largest operational hazard (§2.1). A separate backup account removes the personal account's phones and other machines from the master's threat surface and, holding nothing to adopt, spares migration T-8(b)'s adoption question (§1.6; §2.1 item 5(c)). Side observation (measured, outside option 3): pcalnon's own client distribution has been `775 pcalnon:duplicati` since 2026-11-10 (§1.5, open question OQ-7).

The decision hinges on trials T-1 (ACL grant syncs), T-2 (no directory write needed), T-3 (cloud-side overwrite), T-4 (refused delete: loud or silent) and T-13 (whether a refusal shows where the exporter can read it). T-6 mostly tests G4, whose effect is documented. None was run here: each needs a test user and a test client, so each is the Overtoad's. A PASS holds only for the client version tested: the client updates itself, and pinning it is not documented (§2.4), so every update reopens T-1, T-3 and T-4 until G21's re-check, which sees a change only after the new version has run against the master. The daemon went from 270 to 278 between 09-15 and 11-10 (G21), but a version number counts releases, not installs, and no newer version has run since the 11-10 rebuild: on 11-30 the daemon, running since 11-17, is still 278.4.4020, from the distribution born 11-10 (meas. in validation round 6: `dropbox version`, `readlink /proc/<pid>/exe`, `stat` of `~/.dropbox-dist`), so how often that re-check, each time with T-4's 24 h watch, recurs is not known (inf.).

## 1. Architecture

### 1.1 The variants

Option 3 as put leaves two choices open, and a concrete design needs both.

| Choice | Variant | Meaning |
| --- | --- | --- |
| Account | **3a, replace** | Same account. The new client replaces pcalnon's on this host; pcalnon's client is logged out. |
| Account | **3b, add** | Same account. Both clients run, each excluding the other's tree with selective sync. This is the option as put: "a second linked device on the account" [Q:35]. |
| Account | **3c, separate** | A new Dropbox account that holds only the backup, linked only to the new client. |
| Layout | **L1, re-root** | The new client gets a new root, and the master moves into it. The job's `TargetURL`, the guard and the probe are re-pointed, as for the mirror [Q:24-28], and so is the unit's `ReadWritePaths=` (inf.). |
| Layout | **L2, take over** | The new client takes the existing root `/mnt/Backups/Ubuntu/Dropbox`, so no path changes. pcalnon's client leaves that root first. Not proposed for 3b: under 3b pcalnon's client stays linked to the personal account, so it would have to move to another root and sync the personal content again there (inf.). (A lead says two instances on one folder are unsupported [F:36]; L2 has two folders, so it does not bear on this.) |

### 1.2 Users and groups

| Principal | Today (meas. H1) | Under option 3 | Why |
| --- | --- | --- | --- |
| `<client>` (name the Overtoad's; `dbxsvc` below as a placeholder) | does not exist | a static system user with its own private group, no supplementary groups, shell `nologin`, home `0700` | its uid appears in ACL entries, so it must be stable: `DynamicUser=` would recycle it ("UID/GIDs are recycled after a unit is terminated", doc. systemd.exec(5)), and an entry naming a recycled uid would grant a later unit's dynamic user the master (inf.) |
| `duplicati` | uid 133, gid 139, shell `nologin` | unchanged; owns the master's directories and volumes | D-14 [D:1740-1741, 1744-1752] |
| `pcalnon` | uid 1000, groups include `sudo`, `docker`, `adm` and `duplicati` (139) | reads volumes through group 139, as R-8 asks [D:1749]; no Dropbox client on this host under 3a, nor under 3c unless pcalnon's is kept | root-equivalent anyway [D:1754-1755], so the separation protects against accident and commodity malware, not against a deliberate local adversary [D:1754-1756] |
| group 139 `duplicati` | members `pcalnon`, `duplicati` | `<client>` is **not** a member | see below |

Why `<client>` must stay out of group 139 (inf. from these measurements): the host runs the interim `UMask=0017` (meas. H5), so volumes are `660` [A:439] and `Yamaguchi/` is `2770 pcalnon:duplicati` (meas. H2). Group 139 can therefore write volumes **and** the directory, so a client in it would carry cloud-side deletions into any tree still laid out so, which is the exposure D-14 removes [D:1744-1749]. On option 3's own layout (§1.3) membership adds nothing on the master: the client's named entries decide its access before any group entry is consulted (doc. acl(5), its access check algorithm, step 2 before step 3), and group 139 holds only `r-x` on the master's directories and an effective `r--` on its volumes. Group 139 can also read `/etc/duplicati/env` (`root:duplicati 640` [RB:282]).

### 1.3 Directory tree, modes and ACLs

Today (meas. H2): `/mnt/Backups`, `/mnt/Backups/Ubuntu`, the Dropbox root and `Backups/` are `770 pcalnon:duplicati`; `Yamaguchi/` is `2770 pcalnon:duplicati`. The ctime of the root and of `Backups/` is 2026-11-17 15:23:21 CST, the helper's run [A:502] (meas. H2 for the ctimes, H7 for the run). D-14's layout [D:1736-1742] is not applied; it waits for the route [RB:604].

Option 3's target for L1 (`<croot>` is a placeholder for the new root under `/mnt/Backups/Ubuntu/`):

| Path | Owner:group and mode | ACL entries | Effect |
| --- | --- | --- | --- |
| `/mnt/Backups`, `/mnt/Backups/Ubuntu` | `pcalnon:duplicati 2750` (D-14 [D:1738]) | access `u:<client>:--x` | the client traverses and can list nothing (inf. from acl(5)'s check order: a named-user entry applies before the other class) |
| `<croot>` (the client's root) | `<client>:<client> 0700`; or `root:root 1770` with `u:<client>:rwx` (G17) | access `g:duplicati:--x` | the client writes its own entries: the `.dropbox` record and `.dropbox.cache` (meas. H2: both exist in today's root; doc. U8, U15). The service and pcalnon traverse it. |
| `<croot>/Backups` | `duplicati:duplicati 2750` | access `u:<client>:r-x` | the client lists it and cannot create, rename or delete in it (meas. E2 rows c, e, f), so it cannot rename `Yamaguchi/` either: a rename needs write on the directory that holds the entry (doc. rename(2); meas. E2 row e) |
| `<croot>/Backups/Yamaguchi` (the master) | `duplicati:duplicati 2750` | access `u:<client>:r-x`; default `u::rwx,g::r-x,u:<client>:rw-,m::rwx,o::---` | the service creates and deletes volumes; the client lists and watches (meas. E2 row o) and cannot create, delete, rename or link in it (meas. E2 rows c to g; a hard link out of it into the client's root succeeds, doc. proc_sys_fs(5); meas. SA-C2 for the owner) |
| each volume | `duplicati:duplicati`, `stat` shows `0660` | `u:<client>:rw-`, `g::r-x` (effective `r--`), `m::rw-`, `o::---` (meas. E5) | the client reads, writes in place and sets `user.*` xattrs (meas. E2 rows a, b, h); pcalnon reads only |

Rules this table depends on:

- **Write each named entry with exactly the permissions intended**: `r-x` on directories, `rw-` on files. Never write `rwx` and rely on the mask to cap it. A capped `u:4242:rwx` became effective `rwx` the moment `chmod 0770` widened the directory's mask (meas. E3).
- **`stat` no longer tells the truth about the group.** With a mask entry, "the group permissions correspond to the permissions of the ACL_MASK entry" (doc. acl(5)), so a volume shows `-rw-rw----` while group 139 can only read it (meas. E5). Any check that reads modes misjudges such a file, including the probe's `MODES` classes [PR:1016-1027].
- **The `+` changes meaning.** Today the `+` that `ls` prints on every `Backups/` entry, volumes included, is Dropbox's xattr, not an ACL [D:204-207]. Under option 3 each volume carries a real ACL.
- **L2** uses the same rows with `<croot>` = `/mnt/Backups/Ubuntu/Dropbox`. D-14b's reason for keeping that root `2770 pcalnon:duplicati` ("The sync daemon runs as `pcalnon` and must write its own root" [D:3053-3057]) then applies to `<client>`, not pcalnon.
- **Which other `Backups/` trees** (the frozen set, the old-archive dlists, `_yamaguchi_records/`) go to the new client is open (OQ-9). If they go, each takes the same pattern.

### 1.4 The default ACL and Duplicati's file creation (`UMask` 0017 or 0027)

- **The rule.** "Alternatively, if the parent directory has a default ACL (see acl(5)), the umask is ignored, the default ACL is inherited, the permission bits are set based on the inherited ACL, and permission bits absent in the mode argument are turned off" (doc. umask(2)). The owner, mask and other entries are intersected with the create call's mode, and named entries are copied as they are (doc. acl(5), "OBJECT CREATION AND DEFAULT ACLs").
- **Measured on ext4** (meas. E1). Four umasks (017, 027, 022, 077) gave identical results. A file created with mode `0666` came out `0660`, with the named entry effective `rw-`. Mode `0644` gave the named entry an effective `r--`. Mode `0600` left both the named entry and the group with nothing effective. A control directory without a default ACL followed the umask: `0660` under `0017` and `0640` under `0027`.
- **Duplicati's create mode.** Under `0017` the service creates files `0660` and directories `0760` [A:439]. `0660` survives a `0017` umask only if the mode's group bits include read and write, so Duplicati's create mode carries group read-write (inf.). Its new volumes would therefore come out as E5's did: the client `rw-`, the group effective `r--` (inf.).
- **Consequence 1.** Once the master directory carries a default ACL, the unit's `UMask=` no longer decides the master's volume modes. That is true of any default ACL, D-14's own included: its `g:duplicati:r-x` default [D:1740; D:1798] gives `0640` volumes under `0017` and `0027` alike (meas. SA-C4), so under D-14 too the `UMask` would not reach the master, although D's table credits `UMask=0027` with the `0640` [D:1741]. `0017` against `0027` matters only for what the service creates elsewhere, such as its data folder and temporary directory (inf. from E1 and umask(2)). The deferred return to `UMask=0027` [RB:607-608] stops being coupled to sync under option 3 (as it would under D-14's own script, whose `d:g:duplicati:rX` default [D:1798] also overrides the umask on the master), and the Overtoad's reason for the interim `0017`, group-writable volumes so that Dropbox can process them [A:660], would no longer apply (inf.).
- **Consequence 2.** The design depends on Duplicati keeping its create mode. A release that created volumes `0644` would make new volumes unsyncable (the client effective `r--`); one that used `0600` would also take pcalnon's read away and break R-8 (meas. E1 rows). Both fail safe for the master but break AC-7 or R-8, so the probe must judge each new volume's effective ACL (G7, T-12).
- **Subdirectories.** E1's default used `d:u::rw-`, and a new subdirectory came out `drw-rwS---`: its own owner could not traverse it, and `S` is the inherited setgid bit without group execute (meas. E1). With `d:u::rwx` it came out `drwxrws---` (meas. E5). The master is flat (the guard treats any entry that is not a volume or `duplicati-verification.json` as foreign [D:1901-1913]), so no subdirectory is expected. That `S` may be the "anomalous setuid/sticky bits" Lane B2 saw on tmpfs [D:1764-1765] (inf.; the record does not show their output).
- **Where this was measured.** E1 and E5 ran on ext4 on `/dev/sdb3`, the same kernel, with the same `acl` and `user_xattr` options as `sda1` (meas. H1). D asks for the test on `sda1` itself [D:1765-1766]: trial T-11.

### 1.5 The client's own state, and the existing second copy

- **Where a client keeps its state.** The CLI finds a client through `$HOME`: `~/.dropbox/command_socket` [CLI:656], `~/.dropbox/dropbox.pid` [CLI:144] and `~/.dropbox-dist` [CLI:73-75]. The Dropbox folder defaults to `~/Dropbox` (doc. U4). The CLI has no command that chooses a folder location ([CLI:878-1544], read with H2 and H3: its commands are update, filestatus, ls, sharelink, proxy, throttle, status, running, stop, lansync, exclude, start, autostart, version and help). How a headless client is pointed at a folder outside `$HOME` is NOT documented (doc. U4, U14) and is trial T-8. Three candidates: `$HOME` on `sda1` (which puts the client's state and token on that disk; under L2 the home would be `/mnt/Backups/Ubuntu` itself, since the folder is `$HOME/Dropbox`, doc. U4: pcalnon's directory, which holds `_yamaguchi_keys/` and, as `.dropbox-dist`, the service-owned copy, at the path where a client installs its own [CLI:73-75], so L2 cannot take this candidate without breaking §1.3's `--x` row, G19 and R12; meas. in validation round 6, `stat`), a symlinked `~/Dropbox` (symlinks in general are documented, but not a symlinked root, doc. U16), or the graphical setup run once as `<client>`.
- **Proposal.** `<client>`'s home is `0700`, for example `/var/lib/<client>` through `StateDirectory=` with `StateDirectoryMode=0700`, whose default is `0755` (doc. systemd.exec(5)) (on `/`, `nvme0n1p5`, meas. H8). It holds `.dropbox` (state and token) and `.dropbox-dist` (the binaries, which the client updates itself [CLI:880-885]). No other uid can write anything in it (G19). That `0700` keeps the token from pcalnon's processes, not from the backup service: the service holds `CAP_DAC_READ_SEARCH` (meas. H5: `AmbientCapabilities=cap_dac_read_search`; H8: `CapEff` `0x4`), which bypasses "file read permission checks and directory read and execute permission checks" (doc. capabilities(7)); its `ProtectHome=read-only` and `ProtectSystem=strict` leave `/home` and `/` readable, and its `InaccessiblePaths=` names neither `/var/lib/<client>` nor, today, `~/.dropbox` (meas. H5). Option 3 therefore adds the client's home to the service unit's `InaccessiblePaths=` (G19) once the home exists, and then restarts the service: the unit's existing entries all carry the `-` prefix, under which a missing path is ignored (doc. systemd.exec(5)), and a namespace set up before the home existed does not hide it (inf.). No existing entry hides a home placed on `sda1`, the first candidate above: the unit's only entries under `/mnt` are its two `_yamaguchi_keys` folders (`-/mnt/Backups/Ubuntu/Dropbox/Backups/_yamaguchi_keys`, `-/mnt/Backups/Ubuntu/_yamaguchi_keys`; meas. H5, re-read in validation round 3), so such a home needs its own entry too. `open_by_handle_at(2)`, which `CAP_DAC_READ_SEARCH` would let the service use to reopen a hidden file by handle (doc. open_by_handle_at(2)), is outside the unit's `@system-service` filter (its `SystemCallFilter=` lists `name_to_handle_at` but not `open_by_handle_at`, which `systemd-analyze syscall-filter` puts in `@privileged`; both read in validation round 2 with `systemctl show duplicati.service -p InaccessiblePaths,SystemCallFilter`), so the entry holds against it (inf.). It does not hold against `/proc/<pid>/root` of a `duplicati`-uid process running outside the unit, such as D's `sudo -u duplicati` maintenance [D:1752-1753], which shows that process's view of the mounts (doc. proc_pid_root(5); inf.: the unit has `PrivatePIDs=no`, meas. H5), so G19 also gives the service unit `PrivatePIDs=yes`, a variant to test.
- **pcalnon's client today, for comparison** (meas. H2, H4, H5):
  - It is daemon 278.4.4020, running from `~/.dropbox-dist/dropbox-lnx.x86_64-278.4.4020/`.
  - XDG autostart starts it at graphical login (`/usr/bin/dropbox start -i`, as `app-dropbox@autostart.service`); this one started 2026-11-17 15:21:47 CST.
  - Its state directory is `0700` and both sockets are `0600`.
  - Its `~/.dropbox-dist` and the version directory inside it are `775 pcalnon:duplicati`, in a `755` home. Both were born 2026-11-10 17:45:54 CST. The client had been restarted under `sg duplicati` on 11-09 [A:434], and no restart before the 11-17 reboot is recorded. Inference: an update rebuilt the distribution under that process's gid 139.
  - So a `duplicati`-uid process outside the service's sandbox can rename or replace the code pcalnon's client runs (inf. from the modes). The service itself has `ProtectHome=read-only` (meas. H5). This is outside option 3's scope (OQ-7), but it is the cross-uid code path option 3 must not repeat (G19).
- **The second copy, `/mnt/Backups/Ubuntu/.dropbox-dist`** (meas. H2, H4):
  - It is `775 duplicati:duplicati`. It was born 2026-09-15 15:26:22 CDT; its content mtime is 09-14 20:49:31 CDT and its ctime 09-18 20:30:49 CDT, D's "ownership last changed" [D:182, 236].
  - No `.dropbox` state directory exists beside it (`stat`: no such file).
  - pcalnon's `~/.dropbox` was born 36 s after it (15:26:58 CDT), and the Dropbox root at 15:38:06 CDT.
  - Inference from those times: it is the unpacked distribution of pcalnon's own 09-15 install, left behind once the client ran from `$HOME/.dropbox-dist`, and swept into `duplicati`'s ownership on 09-18, six minutes before the destination's chgrp [D:236]. Nothing shows that it ever ran as `duplicati` or had state of its own.
- **What the second copy means for option 3: nothing to reuse.**
  - It has no linked state.
  - It is version 270.4.3312 [D:182], against the running 278.4.4020 (meas. H2).
  - A client's updates go to `$HOME/.dropbox-dist`: the CLI installs there [CLI:73-75], and pcalnon's client rebuilt it there on 11-10 (meas. H4 for the birth time; inf. for the rebuild); where a client run from another directory would update is not shown (inf.). So they would not reach this copy.
  - It is owned by the service uid, so a client run from it would execute code the service uid can rewrite, while holding the account's token (inf.).
  - Option 3 installs a fresh distribution in `<client>`'s home. The copy's retirement (D §7.11 [D:2220-2221]) therefore need not wait for option 3, although the runbook defers it for that reason [RB:631-632, 933-935] (OQ-10).

### 1.6 The Dropbox account and devices

| Aspect | 3a, replace | 3b, add | 3c, separate |
| --- | --- | --- | --- |
| Desktop clients on this host | one: pcalnon's is logged out, `<client>`'s is linked | two | one, on its own account; pcalnon's is logged out or kept for other use |
| Tokens with full-account reach on the host | one, held by `<client>` in a `0700` home, so pcalnon's processes cannot read it without `sudo` or `docker` (inf.); the backup service's uid can, unless its unit hides that home and sees no `duplicati`-uid process outside it (§1.5, G19) | two: selective sync is a local exclusion, not a credential scope (doc. U3; inf.) | one for the backup account |
| Selective sync, so the tree is synced once | `<client>` excludes everything but the backup tree | each client deselects the other's tree; deselecting removes the local copy and keeps the cloud one (doc. U3) | nothing to exclude if the new account holds only the backup |
| Loose files at the account root (9 jpg, 2 pdf, a lnk [D:3002]) | download into `<client>`'s root: selective sync is described per folder (doc. U3; inf.) | same, for the new client | not present |
| Device limit | Plus and Professional both allow "as many devices as they need" (doc. U2); D records the account as "Pro" on 09-21 [D:175] | same | the new account's plan must hold ~235 GiB [Q:27]; checking a plan's size is the Overtoad's |
| Upload | none if the client adopts the existing files (unknown: T-8) | same | a full upload of ~235 GiB |
| The personal account's existing copy | stays the copy | stays the copy | becomes an orphan to "delete forever" once the new copy is verified: deleted ciphertext stays restorable for the window [D:1834], and a permanent deletion "cannot be recovered" (doc. U5) |
| Who can reach the master's cloud copy | every device and app linked to the personal account [D:1748; A:587], and every web session signed in to it, so any pcalnon process where a browser on this host is signed in (inf.; R7) | same | only the backup account's devices and signed-in web sessions, and local readers of its token: root and, unless its unit hides the client's home and sees no `duplicati`-uid process outside it, the backup service (inf.; §1.5) |
| D-13 ("exclude everything except `Backups/`" [D:3002; A:625]) | pcalnon's client would have nothing else to sync here (inf.), which is what makes replacing it possible | pcalnon's client keeps the root's other content | pcalnon's client, if kept, syncs the personal account as it chooses |

Under 3a and 3b the account is the personal one, which D calls "Pro" [D:175], a name that fixes neither window: Dropbox keeps deleted files and versions for 30 days on Basic, Plus and Family, 180 on Professional, Essentials, Business and Standard, and 365 on Business Plus, Advanced and Enterprise (doc. U5, U6; U5 adds Education to the last, and both pages name add-ons that extend the window), and the runbook holds the window open (OI-10 [RB:371-373, 811]). Under 3c the window is the new account's plan's; that plan must hold ~235 GiB [Q:27], so 3c means a second paid subscription (inf.). Under all three, Rewind, on paid plans, undoes "File edits, renames, additions, and deletions" within version history (doc. U7).

### 1.7 The client's unit and its hardening (a sketch; untested)

```ini
# Sketch for this study only: not installed, not tested, names are placeholders.
# /etc/systemd/system/dbxsvc-dropbox.service
[Unit]
Description=Dropbox client for the backup master (dedicated user)
Wants=network-online.target
After=network-online.target
RequiresMountsFor=/mnt/Backups/Ubuntu

[Service]
# A static system user, not DynamicUser=: ACL entries are keyed by uid (section 1.2).
User=dbxsvc
Group=dbxsvc
# Home and state on /var/lib, outside ProtectSystem=strict's read-only view.
StateDirectory=dbxsvc
# StateDirectoryMode= defaults to 0755 (systemd.exec(5)); the home must be 0700 (section 1.5).
StateDirectoryMode=0700
Environment=HOME=/var/lib/dbxsvc
# Community pattern (lead S5): a system unit that runs dropboxd as the user; Dropbox does not support it officially (lead S5).
ExecStart=/var/lib/dbxsvc/.dropbox-dist/dropboxd
Restart=on-failure
# pkexec is setuid: with this, it cannot gain privileges, so the fix-permissions helper cannot re-own anything.
NoNewPrivileges=yes
RestrictSUIDSGID=yes
CapabilityBoundingSet=
# Everything read-only except the home (StateDirectory=) and the client's root.
ProtectSystem=strict
ReadWritePaths=<croot>
ProtectHome=yes
# A private tmpfs, never the host's /tmp.
PrivateTmp=disconnected
PrivateDevices=yes
# Hides other users' processes from the client; does not hide the client from the probe.
ProtectProc=invisible
# The client's own files; the master's volumes follow the default ACL (section 1.4).
UMask=0077
# No higher than the service's ruled class (best-effort 7), so neither starves the other once that class is
# in force; on 2026-11-30 the service still ran in the idle class at nice 19 (see the I/O item below), so the
# client starts only after step A's drop-in lands.
Nice=19
IOSchedulingClass=best-effort
IOSchedulingPriority=7

[Install]
WantedBy=multi-user.target
```

Why each line (each from systemd.exec(5), read 2026-11-30, unless marked):

- `NoNewPrivileges=yes` "ensures that the service process and all its children can never gain new privileges through execve() (e.g. via setuid or setgid bits...)". `pkexec` is setuid root, so the helper's `pkexec` cannot become root inside this unit (inf.).
- `ProtectSystem=strict` mounts "the entire file system hierarchy... read-only" except the API file systems, and `ReadWritePaths=` and `StateDirectory=` punch through it. Writes outside the home and the root are refused, an update's included (T-7).
- `PrivateTmp=disconnected` backs `/tmp` with "a completely new tmpfs instance... fully disconnected from the host namespace", in keeping with the Overtoad's `/tmp` directive (inf.).
- `ProtectProc=invisible` hides "processes owned by other users" from the unit's own processes. It does not hide the unit from pcalnon: the host's `/proc` carries no `hidepid` and pcalnon reads other users' `/proc/<pid>/status` (meas. H8).
- The I/O class is the one ruled for the service [A:669], after its idle-class runs slowed while other I/O was queued; the cause was not isolated [A:492, 495-496] (inf. that a client's load would slow it too). The ruled class is not yet on the host: `systemctl show duplicati.service` reads `IOSchedulingClass=3` (idle) with `DropInPaths=` empty, and `ionice -p` of its main process reads `idle`, at nice 19 (meas. H5, re-read 2026-11-30). Until step A's drop-in lands, a best-effort client outranks the service in I/O (in CPU both run at nice 19), so bring-up waits for it (G18; §2.1 item 2).
- Not set: `IPAddressDeny=`, because the client must reach Dropbox. LAN sync is switched off once, as `<client>`, with the CLI's `lansync` command [CLI:1295-1297]; its port can clash between two clients on one host (lead [F:33]). pcalnon's client also listens on TCP `127.0.0.1:17600` and `127.0.0.1:17603` (§2.5); whether `lansync` closes them, and whether a second client on the host (3b; 3c with pcalnon's client kept, §1.6; 3a until path (d)'s last step, §2.1 item 5(d); and every trial) takes other ports or fails, is unknown.
- A variant to test, not to adopt: `ReadOnlyPaths=` on the master would refuse in-place overwrites and xattr writes alike (`EROFS`). By the `640` evidence [A:436] it would probably make the master unsyncable (inf.), so it waits on T-1's read-only control.

### 1.8 Ruling 6 under option 3

- **The owner list** [A:702; RB:591-594]. Under option 3 the lists would be: the master tree's directories and volumes owned by `duplicati` only; the client's root, its own entries (`.dropbox`, `.dropbox.cache`) owned by `<client>`; pcalnon's root, if one remains (3b, or 3c with pcalnon's client kept), owned by pcalnon. The list would report any master object owned by `<client>`, since only the helper or a hand error could produce one (inf.); the verdict it gets is the pull request's (OI-25 [RB:593-594]). The list sees owners, not ACLs, so G7 extends it to effective permissions.
- **The polkit rule** [A:702; RB:595-598]. As ruled, it refuses the helper's exact re-own command for pcalnon's client: `/bin/sh -c 'chown -h -R -- "$1" "$2"; chmod -R -- "u+$3" "$2"; echo Done' sh 1000 /mnt/Backups/Ubuntu/Dropbox rwX` [RB:647] (meas. H7, the 11-17 journal line).
  - Under 3a, and under 3c unless pcalnon's client is kept, there is no pcalnon client on this host, so that rule guards nothing that runs (inf.). Under 3b, or 3c with pcalnon's client kept, it still guards pcalnon's client.
  - The new client's helper, if it ever runs one, would pass its own uid and root, so the ruled match would not fire (inf. from the argument positions).
  - pkexec(1) itself says of `command_line`: "do not use this for any security checks, it is not secure" (doc. pkexec(1)).
  - polkit's subject carries `uid`, `user`, and `system_unit`, which "can only match on system units, as user units can be created with any name without privileges" (doc. polkit(8)). A rule keyed on the subject does not fail open when the command changes (G5):

```js
// Sketch for this study only: not installed, not tested.
// /etc/polkit-1/rules.d/00-dbxsvc-no-pkexec.rules ("a name that sorts before other rules files", polkit(8))
polkit.addRule(function(action, subject) {
    if (action.id == "org.freedesktop.policykit.exec" &&
        (subject.user == "dbxsvc" || subject.system_unit == "dbxsvc-dropbox.service")) {
        return polkit.Result.NO;
    }
});
```

### 1.9 What changes in today's artifacts

| Artifact | L1, re-root | L2, take over |
| --- | --- | --- |
| The job's `TargetURL` [D:1817; D:2953] | re-pointed | unchanged |
| The service unit's `ReadWritePaths=` (today `/home/duplicati /mnt/Backups/Ubuntu/Dropbox/Backups/Yamaguchi`, meas. H5) | re-pointed | unchanged |
| The guard's `DEST_DIR` [D:1880] and the probe's `EXPECTED_TARGET` [PR:115] | re-pointed | unchanged |
| D-14's permission script [D:1768-1811] | amended in both layouts: the client's entries and the default ACL go after the `chmod` lines, and the root's own policy follows the layout (G3) | same |
| AC-7 [D:2958] and the probe's AC-7 collectors [PR:158-160, 1104-1159] | rewritten in both: "carries gid 139" inverts; the status is read through the exporter (§2.5) | same |
| The watchdog's Dropbox check (D §7.6 [D:1936]; not built [WD:93-94]) | built against the exporter | same |
| The interim `UMask=0017` and step A's drop-in [RB:607, 623] | the unit can return to `0027` (§1.4, consequence 1) | same |
| pcalnon's autostart client (meas. H5) | logged out (3a; 3c unless kept for the personal account, §1.6) or kept with an exclusion (3b); a logged-out client still starts at the next graphical login and asks to be linked again, so wherever it is logged out its autostart entry goes too (inf.) | logged out, stopped and its autostart entry removed before the takeover |

## 2. Normal operations

### 2.1 Bring-up and linking (the Overtoad's, later; an outline, not a runbook)

1. **Trials first**, on a scratch tree on `sda1` (§6), T-8(a) before the rest: T-1, T-2, T-5 and T-6 pass; T-3 and T-4 pass, or the Overtoad accepts their failure (OQ-3, OQ-4); T-13 decides how G11 is built. Option 3 is not worth building if T-1 fails.
2. **The user, the unit and a fresh distribution.** The Overtoad creates the user and installs the unit without starting it; its first start waits for step A's drop-in (§1.7). The distribution goes into `<client>`'s home; `dropbox start -i` installs the daemon into `$HOME/.dropbox-dist` when it is missing ("auto install dropboxd if not available on the system" [CLI:1438]; the path [CLI:73-75]; pcalnon's autostart uses that form, meas. H5), and then starts it, outside the unit and its sandbox [CLI:1458-1468, 774-787]. So unpack the distribution as `<client>` instead, for example with `dropbox update` run as `<client>`, which downloads and unpacks into `$HOME` and does not start the daemon ([CLI:879-886, 247-253]; `start_dropbox()` is called only by `start`, [CLI:1451-1468]), and leave the first start to the unit. `update` does run the unpacked binary once, as `dropboxd /testrun 0`, to check it [CLI:616-617, 261-286], outside the unit; what that run does is not documented (inf.). Started from the Overtoad's desktop session, the first run would also sit in that session, whose polkit agent could show the helper's prompt (inf. from pkexec(1)).
3. **Link, headless**, at item 5's link step (5(c)4 or 5(d)2), not before it. On its first start, `dropboxd` prints a link URL (lead [F:25]) to the unit's output, and so into the journal, which `adm` members read (pcalnon is one, meas. H1). Whoever opens the URL first links this client to the account they log in with (inf.), so open it at once, then check the device and the account on dropbox.com (doc. U2: the Security tab lists devices) (R14).
4. **Selective sync before the first full sync**, right after that link (under 3c there is nothing to exclude, §1.6). As `<client>`: `dropbox exclude add` for every folder except the backup tree. Whether the client downloads anything before the exclusions apply is unknown (T-9).
5. **Move the backup to the client, by variant.** These are the migration rules (G16).
   - **(a) Never remove, move or deselect the master's folder while a client that could delete it holds it.** Copy instead, and retire only the redundant copy. A folder that disappears from under a running client reads as a deletion and is carried to the cloud (inf.; the 11-26 dialog put the same risk: "Retiring the client's view of the old folder can also make the client delete the cloud copy" (`reports/2026-11-30_backup-dropbox-dedicated-user-study/dialog1_rulings_1_to_3.txt:11-12`); T-14).
   - **(b) Logging a client out is the clean way to stop it propagating anything.** The synced files "remain on that computer" (doc. U11). Leave the unlink dialog's remote-wipe box unticked ("Delete files from [account name] Dropbox the next time this computer comes online"): dropbox.com offers it in the same flow, on the Security tab, and it deletes the device's local Dropbox files (doc. U10). A client that still holds today's write on the master, as pcalnon's does until item 5(c)3 or the re-point of 5(d)3, would delete the master with them (meas. H2: `Yamaguchi/` is `2770 pcalnon:duplicati`).
   - **(c) 3c with L2: the new account holds nothing to adopt, so T-8(b)'s question does not arise.**
     1. Wait for pcalnon's client to read `Up to date`, then log it out from dropbox.com with the remote-wipe box unticked (rule (b)): at this step it can still delete every volume of the master.
     2. With no client running (pcalnon's stopped as well as logged out, its autostart entry removed), move the root's non-backup content out, pcalnon's client's records with it (`.dropbox`, `644 pcalnon:pcalnon`, and `.dropbox.cache`, `755 pcalnon:pcalnon`, meas. H2), which `<client>` could neither rewrite nor clear; whether a client accepts a folder that carried another account's records is untested (T-8(c)). The volumes stay in place carrying pcalnon's client's `user.com.dropbox.attrs`, as D read on every `Backups/` entry [D:204-207], while T-8(b)'s fresh canaries carry none: strip the attribute as root before the link. No trial covers this case: T-8(d) tests adoption against copies already in the same account's cloud, while the new account holds none and the client must upload every volume (step 4).
     3. Re-own the root directory itself, not its tree, to `<client>` and apply option 3's ownership and ACLs with the amended script (G3), then check them with its effective-ACL check (G3, G7; T-11 tests the script first). Without them `<client>`, outside group 139 and owning nothing in the tree, cannot even read the master (`Backups/` is `770 pcalnon:duplicati` today, meas. H2), so it could never read `Up to date`.
     4. Link `<client>` to the new account on the existing folder (T-8 for the location), and let it upload everything.
     5. Verify the cloud copy, then delete forever the personal account's copy. The deletion cannot be undone (doc. U5), and until then the personal copy is the only complete offsite copy, so verify first that the backup account's device list shows `<client>` and the personal account's does not, that every file in the master is in the backup account at the same size, and that a restore drill from a download of the new copy passes.
   - **(d) 3a or 3b with L1.**
     1. `cp -a --no-preserve=xattr` the master into `<croot>/Backups/Yamaguchi` (step 2 says why, and when plain `cp -a` may do): ~235 GiB [Q:27], against 3,037 GiB available on `sda1` (meas. H7). Verify the copy by sha256, then give the copy option 3's ownership and ACLs (the amended script, G3, pointed at `<croot>`) before `<client>` is linked: without them it cannot read the copy.
     2. Link `<client>` to the same account. It finds files identical to the cloud's; whether it matches them or makes conflicted copies is unknown (T-8). `cp -a` also copies pcalnon's client's own `user.com.dropbox.attrs` xattr [D:205-206] onto every file (GNU cp 9.7: `-a` is `--preserve=all`, which includes xattrs; meas. in validation round 1, lane SB's `sb_cp_a_xattr.out`, with a stand-in `user.com.example.attrs` on ext4), and T-8(b)'s fresh canaries carry none: so step 1 copies with `--no-preserve=xattr`, unless T-8(d) shows that the client adopts such files.
     3. Re-point the `TargetURL`, the guard, the probe and the unit.
     4. Only then deselect the old folder in pcalnon's client (3b) or log pcalnon's client out (3a).
     Both clients sync one cloud folder into two local paths until the last step, so every new volume exists twice on `sda1` and the overlap must not span a 13:00 UTC run (inf.). Nor may a run start or be in progress between the copy (step 1) and the re-point (step 3): once step 1 closes the copy to creates and deletes, a run's new and retired volumes reach the old master and the cloud but never the copy (inf.; E2 rows c, f), and the re-pointed job would fail on them as the runs of 09-13 and 09-16 did [D:213, 215]; runs have taken up to about 30 h [RB:472-473] (inf.).
6. **Check the permissions.** Option 3's ACLs went on before the link (item 5); re-run the amended D-14 script (G3) and its effective-ACL check. D's "when `dropbox status` reads up to date" [D:1760-1763] timed the `chmod`'s 1,784 metadata updates for a client already syncing the tree, and still applies to any such client.
7. **Watch the next run.** Check the new volumes' ACLs (T-12), their upload, the propagation of retention deletions, and that nothing reads `unsyncable`.

### 2.2 The daily flow

| Step | What happens | Permission it needs | Evidence |
| --- | --- | --- | --- |
| The run starts | the job runs at 13:00 UTC daily | none | [D:2953; RB:472] |
| A volume is written | the file backend writes each volume "in place under its final name" | write and search on the master directory, as its owner `duplicati` | [D:1825]; D-14 [D:1740] |
| The volume gets its permissions | it inherits the default ACL: the client `rw-`, the group `r--` | none (kernel) | meas. E5 |
| The client notices | through inotify | read on the directory: a watch on a directory without read is refused | meas. E2 rows o and s; doc. inotify_add_watch(2), "EACCES Read access to the given file is not permitted" |
| The client uploads | partial content while the volume is written, then again when it is complete (bandwidth, not correctness) | read on the file and, on this host, write too: `640` unsyncable, `660` syncs. Whether the write is for an xattr is unknown. Option 3's `rw-` grants both. | [D:1825]; [A:436]; [RB:656-661]; meas. E2 row h |
| Retention or compaction deletes a volume | `duplicati` unlinks it, and the client carries the local deletion to the cloud ("Deletions (retention, compaction) propagate as deletions") | the service: write on the directory. The client: no local write, since it only observes the deletion (inf.). | [D:1827]; deleted files are kept 30 or 180 days by plan (doc. U5; OI-10) |
| A failed upload attempt | is retried under a new name; the partial file left behind is foreign to the next run | unchanged by option 3 | [D:1825-1826, 1833] |
| The client's own files | `.dropbox.cache` ("a staging area for downloading and uploading files", "automatically cleared every three days") and the `.dropbox` record | write on its root only | doc. U8, U15; meas. H2 |

### 2.3 Cloud-side delete, rename, overwrite and others

| Cloud-side event | Local operation the client needs | Result under option 3's grants | Not known |
| --- | --- | --- | --- |
| A volume is deleted | unlink in the master | refused, `EACCES` (meas. E2 row f; doc. unlink(2)) | what the client does next: reports it, retries, or uploads the file again (T-4) |
| A volume is renamed | rename within the master | refused (meas. E2 row e; doc. rename(2)) | the client's reaction (T-5) |
| `Yamaguchi/` is renamed or moved | a same-parent rename needs write on `Backups/`; a cross-parent move needs write on `Yamaguchi/` itself (doc. rename(2)) | refused both ways: the client has `r-x` on both (meas. E2 row e, a rename under a parent without write; row q, a cross-parent move) | T-5 |
| `Backups/` is renamed or moved | a same-parent rename needs write on `<croot>` | **succeeds** if `<croot>` is client-writable (meas. E2 row p): the master's path changes, and the guard fails the next run on "does not exist" [D:1888], so it fails loudly with the contents intact | whether a sticky, non-client-owned root is accepted (G17, T-10) |
| A volume is overwritten (a new revision from another device or the web, a version restore, a Rewind) | in place: truncating open and write; or staged: a temporary file then a rename over the volume | in place **succeeds** (meas. E2 rows a, b); staged is **refused** (meas. E2 row d) | which the client does (T-3); U8's "staging area" suggests staging (inf.) |
| A new file appears (a stray uploaded elsewhere, or a conflicted copy) | create in the master | refused (meas. E2 row c), so the guard never sees a local stray. The cloud copy then holds a file the master lacks, and a restore from it may meet "remote files that are not recorded in local storage", the error the 09-16 run met [D:215] (inf.). | T-5 |
| `com.dropbox.ignored` is set on a file elsewhere, or the file is deleted | the same as a delete: an ignored synced file "will be deleted from the Dropbox server and your other devices" (doc. U13) | refused locally | T-4 |
| A remote wipe from dropbox.com (paid plans) | the client "attempts to remove" files "when the computer is online and the desktop app is running" (doc. U10) | the master's files survive (unlinks refused, meas. E2 row f); the client's own entries in its root go | T-10 |
| A Rewind of the folder | server-side deletions, restorations and edits (doc. U7) | deletions and new files refused; edits as the overwrite row | T-3, T-4 |

What option 3 keeps of D-14, then (inf. from the grants and E2): D-14 makes the master read-only to everything but the service, so that "remote→local writes fail loudly instead of silently deleting the master" [D:1751-1752]. Option 3 keeps that for directory entries (create, delete, rename) and gives up the files' content: the client becomes a second writer of every volume. Whether a cloud-side change can use that write is T-3's question, and whether a refused change is loud is T-4's.

### 2.4 Client updates

- "Dropbox automatically updates itself" [CLI:880-885]. pcalnon's distribution was rebuilt whole on 2026-11-10 17:45:54 CST: the directory and its only version subdirectory share that birth time (meas. H4; inf. that an update writes a new `$HOME/.dropbox-dist`).
- Under the unit sketch an update writes into the home (`StateDirectory=`), which is allowed; a write anywhere else is refused by `ProtectSystem=strict` (doc. systemd.exec(5)). What the client then does is unknown (T-7).
- Any update can change the behavior T-1 to T-6 established, such as xattr use, in-place writes or the helper's command form (R5). The exporter records `dropbox version`, and a change triggers the canary re-check (G21).
- Pinning a version is not documented by Dropbox (doc. U4, U14). The Arch wiki could not be read (§8.1). A system-level client reportedly broke when its binaries were upgraded (lead S5). Do not pin without T-7.

### 2.5 Monitoring

- **Today.** The probe runs at 17:30 CST [RB:492-495] and the watchdog at 20:00 local [RB:501], both as pcalnon. AC-7's collectors read this user's daemons (a pidfile plus a `/proc` scan filtered to the caller's uid [PR:1104-1137]), `dropbox filestatus` through this user's socket ([PR:1140-1149]; [CLI:656]) and the roots in `~/.dropbox/info.json` [PR:158, 1152-1159]. The watchdog's Dropbox check is "Not implemented" [WD:93-94].
- **Under option 3** every one of those collectors reads the wrong client, or nothing. A client's sockets are `0600` in a `0700` directory (meas. H2, pcalnon's client; inf. that a new client creates them the same way), and "connecting to a stream socket object requires write permission on that socket" (doc. unix(7)).
- **A status exporter** (G11). A timer-driven oneshot unit runs as `<client>` (same `User=` and `HOME`, so the CLI reaches the client's own socket, inf. from [CLI:656]). It writes `dropbox version`, `dropbox status`, `dropbox exclude list` and the `filestatus` of the master's files to a file pcalnon can read, never the link URL that `dropbox status` prints while the client is unlinked [CLI:1235, 1276-1283] (R14), and the probe and the watchdog judge that file and its age. No control channel crosses uids through the exporter. It does not close two others: the journal carries the link URL whenever the client starts unlinked (§2.1 item 3, a lead for the first start; inf. for later starts; R14), and pcalnon's client listens on TCP `127.0.0.1:17600` and `127.0.0.1:17603` besides its two `0600` sockets (meas. in validation round 5, lane SJ's `ss -ltnup`), which any local uid can connect to (inf.: a loopback TCP connect checks no uid) and which no source here documents. Whether a client run as `<client>` opens them too, and what they accept, is unknown: §6's trial record shows whether a trial client opens such listeners, and no trial tests what they accept.
- **Opening the socket to pcalnon by ACL is the alternative this study advises against (OQ-6).** The socket carries state-changing commands: `stop`, `exclude`, `throttle`, `proxy`, `lansync` and `sharelink` ([CLI:878-1544], read with H2 and H3). Any pcalnon process (a browser, an agent session) could then stop the backup's client, deselect the master, redirect its traffic through a proxy, or create a shared link to a volume (inf. from the command names; `sharelink` would hand out ciphertext).
- **What needs no socket at all.**
  - `/proc/<pid>/status` of the client, which pcalnon can read (meas. H8): its uid, gid and groups (139 must be absent) and `NoNewPrivs` (must be 1).
  - `systemctl show` of the client's unit: `ActiveState`, `NRestarts`, `User`.
  - The client's output in the journal, which pcalnon reads through `adm` (meas. H1).
- **AC-7 reworded for option 3** (a proposal; the wording is the Overtoad's to rule):
  - the client runs as `<client>`, with `NoNewPrivs` 1 and without gid 139;
  - no master volume reads `unsyncable`, and the newest dlist reads `up to date` within 24 h of its write, through an exporter file younger than a set age;
  - the keys directory sits outside every Dropbox root;
  - every master object is owned by `duplicati` (ruling 6's list);
  - the effective ACLs are as designed (G7).

### 2.6 Reboots and restarts

- **The client starts at boot.** As a system unit it needs no graphical login. Today pcalnon's client starts only through XDG autostart at graphical login (meas. H5), and AC-9's procedure keeps a graphical login out until `post`, so that the lane is seen to come back without one [RB:484-485] (inf. that option 3 ends the offsite copy's need of a login).
- **Hazard 3's prompt** [RB:478-483]. Under 3a, and under 3c if pcalnon's client is not kept, no pcalnon client runs, so no prompt is offered at login. Under 3b, pcalnon's client remains, but its root no longer holds `duplicati`-owned files, so no re-own prompt is expected (inf.: the prompt follows files the client cannot write, by forum leads, S6). No trial tests this: the trials run before the migration, while pcalnon's root still holds `duplicati`-owned files.
- **Avoid restarting the client while the job writes.** A restart re-indexes the tree, at unknown cost. A re-index can read more than the whole set: pcalnon's client read 430 GiB after the 11-17 re-own [A:493], and a new client's first index reads at least the whole set (inf.) (R15).

### 2.7 Logging out and linking again

- A remote logout from dropbox.com leaves "the Dropbox files synced to that computer" in place (doc. U11). What a client does when linked again over existing files (re-index, match, download) is NOT documented (doc. U11) and is T-8.
- A logout is also the emergency stop for cloud-to-local propagation (G22). Anyone holding the account can do the same, and on paid plans can also order a remote wipe (doc. U10) (R7).

### 2.8 Recovery

- **Restoring from the cloud copy** is unchanged: download `Yamaguchi/` to a scratch directory and restore with `duplicati-cli`, the passphrase coming from escrow, never from the cloud account [D:1830-1831]. Under 3c the cloud copy sits in an account used for nothing else, so its sign-in and second factor must be held off this host as the passphrase is, or a lost host takes the way to the offsite copy with it (inf.).
- **One damaged volume (R1).** Restore its earlier version from version history (30 or 180 days by plan, doc. U6; OI-10) into a scratch directory, check it against the ledger's hash (G8), and copy it into the master as `duplicati`. The client cannot create files in the master (meas. E2 row c), so the copy-back is the service user's (inf.).
- **Mass damage.** First log the backup's client out (G22). A linked client applies a Rewind to the master ("Wait for all content to sync to linked devices before making any changes", doc. U7), and if it writes in place (T-3) it writes the reverted revisions into the volumes. A volume's history can hold a partial revision, uploaded while Duplicati was still writing it (inf. from [D:1825]), so a Rewind to a moment inside a run (runs take 1 h 41 m to about 30 h [RB:472-473]) reverts the volumes then in flight to partial content. Rewind the folder (doc. U7), download it to a scratch directory, check it against the ledger (G8), then copy back as above. Under 3a and 3b, a Rewind of the whole personal account rewinds the backup folder too (doc. U7).
- **What nothing recovers.** A permanently deleted file "cannot be recovered" (doc. U5), and Rewind does not undo a permanent deletion (doc. U7).

## 3. Risks

Likelihood says what evidence there is; "unknown" means no test on this host and no document.

| # | Risk | What would happen | How likely | How noticed | Impact on the master |
| --- | --- | --- | --- | --- | --- |
| R1 | **A volume's content is overwritten through the client**: a cloud-side change applied in place, or the client's own write | the master's volume and the cloud copy both hold the wrong bytes | unknown: in-place writes succeed under option 3's grants (meas. E2 rows a, b), staged writes do not (meas. E2 row d); which the client uses is undocumented (doc. U8: "staging area", inf. only) | Duplicati's post-backup sample of "a few random volumes" (doc. U18), eventually; the probe's CENSUS only if the size changes [PR:995-1013]; the ledger (G8) at the next probe run | every volume the change reaches, in the master and the cloud copy alike; recoverable from version history (30 or 180 days by plan, doc. U6; the runbook's OI-10) only while the cloud files exist, since a permanent deletion takes their versions with it ("You can’t view or restore previous versions of files and folders that have been permanently deleted", doc. U6): an overwrite followed by a permanent deletion leaves no good copy of the set (R7) |
| R2 | **The client needs directory write** (temporary files, renames, xattrs on directories) | the master reads `unsyncable`, or someone "fixes" it by granting directory write, which carries cloud-side deletions into the master [D:1744-1749] | unknown: the host's evidence grants file and directory write together (meas. H2; [A:436]); an xattr on a directory needs directory write (meas. E2 row j, E4), and D read Dropbox's attribute on every `Backups/` entry [D:204-207], which include directories (`Yamaguchi/`; `lost+found` [D:236]), so the client likely sets it on directories too (inf.; this host's uutils `ls` prints `+` for a lone `user.*` xattr on a directory: meas. in validation round 2, lane SD's SD-17, re-run in round 3, lane SE's `se_controls.out`) | the exporter's `filestatus` (G11); AC-7's unsyncable count [PR:660-665] reads pcalnon's client, not `<client>` (R13) | none while refused; total if directory write is granted |
| R3 | **The client ignores an ACL-only grant** (it decides from ownership or mode bits) | the master reads `unsyncable`; option 3 as put fails | unknown (doc. U1 and U9 say nothing; leads S7 report files owned by another user not syncing) | T-1 | none |
| R4 | **The fix-permissions helper runs under the new uid** | `chown -h -R <uid> <root>` and `chmod -R u+rwX` [RB:647] make `<client>` the owner of every master file and directory, so it has full write | the helper does run and re-own everything when authorized: 31 volumes on 11-17 [A:502] (meas. H7). Whether a headless client attempts it is unknown. Inside the unit it is refused twice: `NoNewPrivileges=yes` stops `pkexec` (systemd.exec(5)), and `org.freedesktop.policykit.exec` defaults to `auth_admin` for any subject (`/usr/share/polkit-1/actions/org.freedesktop.policykit.policy:61-63`, read 2026-11-30; a rule in `/etc/polkit-1/rules.d`, which pcalnon cannot read, could override it [RB:650-652]), which needs an authentication agent, the one "registered for the calling process or session" or pkexec's own textual one (pkexec(1)); a system unit's process has neither a session agent nor a terminal (inf.). The exposure is a client started outside the unit (§2.1 item 2) | ruling 6's owner list; the journal's `pkexec` lines [RB:572-577] | D-14 lost for the master |
| R5 | **Auto-update writes and behavior changes** | a new version changes xattr use, write method or the helper's command (a command-line rule then stops matching [RB:596-598]), or fails inside the sandbox | updates certain [CLI:880-885] (meas. H4: the 11-10 rebuild); a behavior change unknown | the exporter's version line; the canary re-check (G21) | whatever the new behavior is |
| R6 | **A second linked device and token (3b)** | two full-account credentials on one host; two clients and two roots to keep apart | certain under 3b | the device list on dropbox.com (doc. U2) | indirect (R7, R8) |
| R7 | **Account compromise** | deletions, renames, overwrites, a remote wipe (doc. U10), a permanent deletion of the cloud copy (doc. U5), a Rewind | unknown; P1's account audit (2FA, devices, apps [A:587]) is the planned control, ruled and not yet run (G13). It does not stop a pcalnon process that uses a browser session already signed in to the account (R14 infers one on this host, for the personal account) or, under 3b, pcalnon's client token in `~/.dropbox`: the commodity-malware class D-14 exists for [D:1754-1756] (inf.). Nor does it stop a local reader of `<client>`'s token, which needs no password or second factor: the backup service's uid, unless G19 hides the home (§1.5) | Dropbox's own notices (not studied); G8; the guard | deletions and wipes refused (meas. E2 row f). If the client writes in place (T-3), an attacker who overwrites the volumes and then deletes them permanently destroys the master and the cloud copy together, with no version history left (doc. U5, U6): the mass loss of T1 and T1c that D-14 exists to prevent [D:1748-1749, 1834]. T2 and T3 hold only the Juniper tree (T3 also the parent's other folders), not T1's home set [D:599-600] |
| R8 | **Double sync with pcalnon's client, or a migration that deletes the cloud copy** | the same cloud folder synced into two local paths; a removal or deselection in one client propagates; deselecting removes the local copy (doc. U3) | high during migration if the order is wrong (inf.); certain duplication during the 3a/3b overlap | `dropbox status`; deleted files on dropbox.com | the cloud copy deleted (restorable 30 or 180 days by plan, doc. U5); the master safe only if D-14's directories are in force first (meas. E2 row f) |
| R9 | **ACL mask drift** | `chmod 0640` drops the client's write (sync stops); a group-write `chmod` or a `setfacl` recalculation widens the mask, and with it any named entry written wider than intended, while the owning-group entry, `r-x` on the master's directories and volumes (§1.3), gains no write (doc. acl(5); meas. E3); `stat` reads `0660` for a group that can only read | real for any `chmod` run alone; within D-14's script, `chmod 0640` [D:1797] drops the client's write and the next line's recalculating `setfacl` [D:1798] restores it (meas. SA-C3) and leaves the mask `rwx` on option 3's volumes (`stat` `0670`, the group effective `r-x`, meas. SC-K1), which G7 would flag; the drift is measured (meas. E3) | only an ACL-aware probe (G7); the unsyncable count for the first direction | the fail-safe direction stops sync; the other makes an over-wide named entry effective, which for a client directory entry would be directory write, R2's exposure (§1.3's first rule and G2 exclude it) |
| R10 | **A refused cloud-side change does not fail loudly** | the client (a) shows an error; (b) retries forever, quietly or noisily; (c) uploads the local file again, silently reversing the cloud-side deletion; or (d) stops syncing everything | unknown: U9 mentions only "errors about that particular file" and a file that "never seems to finish syncing" | not by AC-7 as written, since the newest dlist stays `up to date`, and not by Duplicati's own checks, which read the local master (G9); only by the exporter's status, if T-13 shows refusals in it, or by a cloud listing compared with the local one, by hand on dropbox.com or, scripted, with a Dropbox API credential (§5) | none on the master; the cloud copy may silently lack volumes, which a restore from it would find (inf.; the 09-13 and 09-14 runs met "files that are missing from the remote storage" [D:213]) |
| R11 | **A cloud-side rename above the master** | the master's path changes (meas. E2 row p, if `<croot>` is client-writable) | needs an account holder's action | the guard's "does not exist" [D:1888], then the watchdog's staleness rule within 26 h [D:1832] | path only; content intact; no backup until put back |
| R12 | **Cross-uid code paths into the client** | a uid that can write the client's distribution or home runs code as the client, which holds the token | measured for pcalnon's client: `775 pcalnon:duplicati` since 11-10 (meas. H4); the `/mnt` copy is service-owned (meas. H2) | the probe could check the distribution's owner and modes (new) | every volume directly, whatever T-3 shows: code running as `<client>` holds `rw-` on each (§1.3; meas. E2 rows a, b); and the account, via R7 |
| R13 | **Monitoring cannot see the client** | AC-7 reads FAIL or ERROR, or judges pcalnon's client instead; a stalled upload goes unnoticed | certain without changes [PR:1104-1159; WD:93-94] | — | none on the master; the cloud copy ages |
| R14 | **The link step links the wrong account** | a local `adm` reader opens the printed link URL first, and the client syncs the master into their account (inf.) | low for a local attacker, at bring-up and at every later link: each time, the client offers a link URL, which `dropbox status` prints [CLI:1235, 1276-1283], and a client left running after a logout would offer one too (inf. from [CLI:1443-1447], where `start` prints it for a daemon already running), hence G22's stop and disabling of the unit (a logout by anyone else gets neither: §4, the line after the table); under 3c the likelier wrong link is the Overtoad's own, from a browser logged in to the personal account (inf.) | the device and account check on dropbox.com right after linking | ciphertext leaves to a third party, and once the master is synced into that account its holder can overwrite the cloud copies, and the master with them if the client writes in place (T-3), as in R7; under 3c the Overtoad's own wrong link puts the master back in the personal account, undoing G15 |
| R15 | **The first index competes with the daily run** | the client reads the whole ~235 GiB set; pcalnon's client read 430 GiB after the 11-17 re-own [A:493], during the slow-run period [A:488-496] | certain at bring-up | the probe's RUN durations | slow runs; AC-5's streak |
| R16 | **Group and uid traps** | `<client>` put in group 139 gets read of `/etc/duplicati/env`, and the interim group write on volumes and directories wherever today's layout still holds; on option 3's master its named entries decide first (doc. acl(5); §1.2); `DynamicUser=` recycles the uid that ACL entries name (doc. systemd.exec(5)) | design-time mistakes | review; the probe's check that the client lacks gid 139 | deletions in any tree still on the interim layout, none on option 3's master (group 139); a foreign unit reads the master (`DynamicUser=`) |
| R17 | **The ignore attribute, set by a `<client>`-uid process** | any process running as `<client>` holds `rw-` on every volume, so it can set `user.com.dropbox.ignored` on one (file write suffices for a `user.*` xattr on a file: meas. E2 row h); the client then deletes that volume's cloud copy and keeps the local file: such a synced file "will be deleted from the Dropbox server and your other devices" and "stays in your Dropbox folder on your computer's hard drive" (doc. U13) | unknown: it needs a `<client>`-uid process that sets the attribute, such as a compromised client (G11's exporter also runs as `<client>`, but its unit's `ReadOnlyPaths=` on the master refuses the write with `EROFS`, §1.7) | G11, if it reports any volume whose status reads `ignored` (the CLI knows that status [CLI:963]); a cloud listing (R10) | none on the master; the cloud copy silently lacks the volume |

## 4. Guardrails

Status: **existing** = in force on the host or in the account now; **ruled** = decided, not yet built or applied; **new** = proposed here.

| # | Guardrail | Prevents or detects | Risks | Status |
| --- | --- | --- | --- | --- |
| G1 | D-14's read-only master [D:1744-1752; D:3033], of which option 3 keeps the directories' owner and mode (`duplicati:duplicati 2750` [D:1740], so directory write stays the service's) and not their ACLs or the volumes: D-14's default ACL `g:duplicati:r-x` [D:1740] and `0640` volumes give way to `u:<client>:r-x` on the directories, a default ACL carrying `u:<client>:rw-`, and `u:<client>:rw-` on every volume (§1.3, §1.4), which needs D-14 amended (OQ-11) | cloud-side and local deletions (directory write is the service's alone) | R7, R8, R2 | ruled, deferred with the route [RB:604-609]; its volume half amended by option 3 |
| G2 | The client outside group 139, reached only through named-user entries: `r-x` on directories, `rw-` on volumes, `d:u:<client>:rw-` in the default (§1.3) | group-class exposure; widening through the mask | R16, R9 | new |
| G3 | The amended D-14 script: its ACL steps run after its `chmod` lines and reapply the ACL every time, with the volumes' mask set explicitly (`m::rw-`), since a recalculating `setfacl` leaves it `rwx` on them (meas. SC-K1); it never runs a `chmod` alone; it checks effective ACLs at the end | the script itself causing drift (meas. E3) | R9 | new (amends the ruled script [D:1768-1811]) |
| G4 | `NoNewPrivileges=yes`, `RestrictSUIDSGID=yes`, an empty `CapabilityBoundingSet=` in the client's unit (§1.7) | `pkexec` gaining root, so the helper cannot re-own (doc. systemd.exec(5)) | R4 | new |
| G5 | A polkit rule keyed on the subject (`user` or `system_unit`), refusing `org.freedesktop.policykit.exec` for the client (§1.8) | the helper, whatever its command line (doc. polkit(8)) | R4, R5 | new; complements ruling 6's command-line rule, which fails open by design [RB:596-598] |
| G6 | Ruling 6's per-tree owner list, with the master's list `{duplicati}` | detects a re-own or a hand error | R4 | ruled [A:702] (the lists' content new) |
| G7 | An ACL-aware probe: effective permissions per tree from `getfacl` (the client never has directory write; the group effective `r--` on volumes; the client `rw-` on volumes) | detects drift and workarounds | R9, R2, R16 | new |
| G8 | A volume ledger: each volume's name, inode, size and mtime when first seen, with an optional sha256; a change to any of them is an ALERT, since Duplicati never rewrites a volume it uploaded ([D:1825-1827], inf.). ctime is INFO only: it moves whenever the client sets its `user.com.dropbox.attrs` xattr [D:205-206] and on every G3 run (its `chmod` and ACL steps; meas. SA-C5 and SC-K3, and validation round 1, lane SB's `sb_ctime_probe.out`), while mtime suffices, since the client is not the owner and cannot set explicit times (doc. utimensat(2); E2 row l measured the owner, so it does not transfer) | detects R1 at the next probe run, not at the next sample | R1, R7 | new |
| G9 | Duplicati's own checks: "a quick scan of the remote destination to ensure it looks as expected" before a backup (doc. U19) and "a few random volumes are downloaded" after it (doc. U18); which comparisons they make is not documented | detects missing, foreign and (eventually) damaged volumes in the master only: both checks read the job's destination, which is the local master (`file://` [D:1817]), never the cloud copy | R1 | existing |
| G10 | The pre-backup guard: mount, `TargetURL` and stray checks [D:1828, 1879-1914] | stops a run on a wrong or moved destination | R11 | existing (re-pointed under L1) |
| G11 | A status exporter run as `<client>`, writing version, status, exclusions and `filestatus` to a file pcalnon reads, with `ReadOnlyPaths=` on the master in its unit, since it needs read only; the command socket never opened to another uid, and the link URL that `dropbox status` prints while the client is unlinked [CLI:1235, 1276-1283] never written to the file (R14; §2.5) | detects stalled uploads, refusals, version changes and any volume whose status reads `ignored` | R10, R13, R5, R17 | new |
| G12 | The watchdog's Dropbox check (D §7.6 [D:1936]), built on G11 | a daily alert on the newest dlist | R13 | ruled in D, not built [WD:93-94] |
| G13 | Account hardening: P1's account audit of 2FA, linked devices, third-party apps and retention [A:587] | account takeover | R7, R6 | ruled (P1) |
| G14 | Version history (30 or 180 days by plan, the runbook's OI-10) and Rewind as the recovery for overwrites and mass changes (doc. U5 to U7); Rewind "not evaluated" by D [D:1835]. Under option 3, only with the backup's client logged out (§2.8): a linked client that writes in place applies whatever revision is restored, a partial one included | recovery after R1 or R7 | R1, R7 | existing (an account feature) |
| G15 | A separate backup account (3c) | removes the personal account's devices and apps from the master's cloud threat surface | R6, R7, R8 | new (the Overtoad's choice) |
| G16 | The migration rules of §2.1 item 5 | the cloud copy deleted during migration | R8 | new |
| G17 | A sticky root not owned by the client (`root:root 1770` plus `u:<client>:rwx`): the client can rename or delete only its own entries (doc. rename(2), unlink(2) on sticky directories) | a cloud-side rename of `Backups/` | R11 | new; untested (T-10) |
| G18 | The unit's sandbox: `ProtectSystem=strict`, writes only to the home and the root, `ProtectHome=yes`, `PrivateTmp=disconnected`, I/O priority no higher than the service's (§1.7) | writes outside the client's places; I/O starvation | R5, R15 | new |
| G19 | Procedure: never start a client under `sg` or another gid; the client's home `0700` (`StateDirectoryMode=0700`); its distribution writable by the client alone; the client's home in the backup service's `InaccessiblePaths=`, since the service holds `CAP_DAC_READ_SEARCH`, and `PrivatePIDs=yes` in that unit, so that no `duplicati`-uid process outside it opens a way round (§1.5; untested); never run a client from the `/mnt` copy | cross-uid code paths (meas. H4) and the service's reads of the token | R12, R7 | new |
| G20 | Retiring `/mnt/Backups/Ubuntu/.dropbox-dist` (D §7.11 [D:2220-2221]) | removes a service-owned client distribution | R12 | ruled (retire), waiting for the route [RB:631-632]; option 3 does not need it to wait (§1.5) |
| G21 | A canary re-check after every client version change: T-1, T-3 and T-4 on a canary folder outside the master. The client updates itself, and pinning it is not documented (§2.4); it went from 270.4.3312, the version of the 09-15 distribution [D:182] (inf. that pcalnon's client ran it, §1.5), to 278.4.4020 by 11-10 (meas. H2, H4), so the re-check recurs, each time with T-4's 24 h watch, by the Overtoad's hand on dropbox.com unless an API credential scripts it, and it sees a change only after the new version has run against the master | behavior drift, after the fact | R5, R1, R3, R10 | new |
| G22 | The emergency stop: log the backup's client out from dropbox.com (doc. U11), and stop and disable its unit (`systemctl disable --now`; `mask`, which would also bar a start by another unit, fails while the unit file sits in `/etc/systemd/system/`, as §1.7's sketch puts it, doc. systemctl(1)) until the Overtoad links it again as at bring-up (§2.1 item 3), since a logged-out client left running offers a link URL (R14), and a unit that is only stopped starts again at the next boot (enabling and starting are "orthogonal", doc. systemctl(1); §2.6) | stops cloud-to-local propagation | R7, R1 | existing (an account feature); new as a written procedure |

R14 has no guardrail of its own in this table: besides G11's and G22's provisions for the link URL (the exporter's file never carries it, and after G22's logout the client's unit stays stopped and disabled until the Overtoad links it again; a logout G22 does not make, by anyone else who holds the account (§2.7), leaves the unit running, and its next start, at the latest at the next boot, prints the URL into the journal that `adm` members read (§2.1 item 3; inf.)), its only control is §2.1 item 3's device and account check right after linking.

## 5. Comparison with the other two options as put

The three options as put on 11-26 [Q:24-35]. Only option 3 is studied here; the other two columns use only what their option texts and sources say.

| Aspect | Mirror outside Dropbox [Q:24-28] | Duplicati sync tool [Q:29-32] | Dedicated Dropbox user (option 3) |
| --- | --- | --- | --- |
| Where the master lives | outside every Dropbox root, under D-14 | outside the desktop client's write path | inside the new client's root |
| A cloud-side deletion reaches the master | no: it reaches only the pcalnon-owned mirror (inf.) | no: the copy is one way, master to backend (doc. U17) | no: the unlink is refused (meas. E2 row f); what the client does next is unknown (T-4) |
| A cloud-side overwrite reaches the master | no (the mirror only; inf.) | no (one way; inf. from doc. U17) | yes if the client writes in place (meas. E2 rows a, b); unknown (T-3) |
| A cloud-side deletion is repaired | the next refresh copies the master to the mirror again (inf.) | the next sync: "the intent is to have the destination match the source" (doc. U17; inf. that a missing file is copied again) | unknown: possibly a re-upload (T-4) |
| pcalnon processes can write the master | no (D-14) | no (D-14) | not directly; one more uid, the client, writes volume contents, and if it writes in place (T-3) a pcalnon process holding the account's web session or, under 3b, pcalnon's client token can overwrite the master through the cloud (inf.; R7) |
| Credential | today's client and credential [Q:26] | a new Dropbox credential [Q:31]; the backend's folder scope is not documented (doc. U20) | 3a: today's account, newly linked; 3b: a second token; 3c: a new account. To list the cloud copy by script (R10, T-13's fail branch) or to script G21's cloud-side changes: also a Dropbox API credential |
| New users and units | a refresh after each run [Q:25-26]: a unit or hook, and a check of the mirror's freshness (not stated in the option) | a copy "after each run" [Q:29-30]: a unit or hook, a store for its credential, and a check of the copy (not stated in the option) | a user, a unit, ACLs on every volume, a polkit rule, an exporter, an ACL-aware probe |
| Upload | none [Q:26] | a full upload [Q:32] | none if adoption works (T-8); a full upload under 3c |
| Second local copy | yes, ~235 GiB on `sda1` [Q:26-27] (3,037 GiB available, meas. H7) | no | no (a temporary copy in migration path (d)) |
| Paths re-pointed | yes: `TargetURL`, the guard and the probe [Q:27] | the desktop client must stop seeing the master: by logging it out, or by moving the master (inf.) | L1 yes, L2 no |
| Deletions the backup makes reach the cloud | through the mirror's refresh and the client (inf.) | by default; with `--retention` renamed instead (doc. U17) | through the client [D:1827] |
| The fix-permissions helper | the mirror is pcalnon-owned, so nothing to re-own (inf.) | no desktop client in the master's write path [Q:30] | guarded by G4 and G5; the client's reaction unknown (T-6) |
| Tested on this host | today's client syncs the current tree, pcalnon-owned directories holding `660` volumes (the probe's AC-7 PASS since 11-17 [RB:656-657]); the rest is local file work | installed [Q:29]; not run here | not at all ("untested on this client" [Q:35]) |
| Owners per tree (the Overtoad's 11-25 note [A:690]) | by construction: `duplicati` owns the master, pcalnon the mirror | `duplicati` owns the master | "Closest" as put [Q:34-35]: the client syncs the `duplicati`-owned master as it stands, which then has two writers, the service and, of every volume's content, the client (§2.3) |
| A ruling amended | none: the master moves out "under D-14" [Q:24-25] | D-3's outcome, ruled to stand on 10-25 ("keep the desktop client for now" [D:2992; A:625]); not D-14 (inf.: nothing in the option writes the master) | D-14's volume half (OQ-11) |

In fairness to each:

- **The mirror** is the simplest isolation of the master and reuses everything proven. It costs a second copy, a refresh step to build and watch, and the same re-pointing as L1.
- **The sync tool** removes the desktop client from the master entirely. It adds a credential, a full upload and a backend scope nobody has checked, and, like the desktop client under the mirror and option 3 [D:1827], it deletes destination files the source lacks by default; it alone can rename them instead (`--retention`, doc. U17).
- **Option 3** keeps one copy and stays in Dropbox's own client, and under L2 changes no path. It has the most moving parts and the most unknowns, and its main residual exposure (R1) depends on a client behavior nobody has measured, which any automatic update can change (§2.4, G21). If that behavior is in-place writing, one account compromise can destroy the master and the cloud copy together (R7), which neither other option allows; today's interim layout allows it without the overwrite, since pcalnon's client can unlink every volume (`Yamaguchi/` is `2770 pcalnon:duplicati`, meas. H2).

## 6. Unknowns and a trial plan

**The trial environment** (all of it the Overtoad's, since each step needs `sudo` or an account):

- A scratch tree on `sda1`, which is ext4 with `acl` and `user_xattr` (meas. H1), outside every Dropbox root and laid out as §1.3: for example `/mnt/Backups/Trial/`, holding the trial client's root, writable by `<trial>` (its `.dropbox` and `.dropbox.cache` go there), and inside it a `duplicati:duplicati 2750` folder with `u:<trial>:r-x` (as `Backups/`) holding a second such folder (as `Yamaguchi/`) for the canaries, so that T-5 can rename both levels as §2.3's rows do. A root the client cannot write would fail T-1 for a reason the design does not have. `/mnt/Backups`, the `sda1` mount root, is `770 pcalnon:duplicati` (meas. H1, H2), so `<trial>` reaches the tree only through a traverse entry `u:<trial>:--x` on that production directory, which holds the live master, or through a `BindPaths=` in the trial unit (inf.). The entry, if used, is the trial's one change outside its own tree and is removed after the trials. The D-14 script's mount-parent lines [D:1789-1791] change the production parents whatever its `ROOT` is, so T-11 runs a copy without them. Where the client's folder can live is T-8(a), so T-8(a) runs first.
- A test system user `<trial>`, and a test client run as that user under a copy of §1.7's unit.
- A test Dropbox account. A free account allows three devices (doc. U2), enough for T-1 to T-9; T-10's remote wipe needs a paid plan (doc. U10). Never point a trial client at the real account's `Backups/` or at the master.
- Canaries: small files with recorded sha256, plus one file larger than a dblock (`--dblock-size=500MB` [D:1819]), each created as `duplicati` (`sudo -u duplicati`), `0640`, and given the ACL of §1.3.
- For every step, record: the inode (`stat -c %i`), the sha256, `dropbox filestatus` and `dropbox status` as `<trial>`, the unit's journal, and dropbox.com's listing and version history; and once, as root, the trial client's listening sockets (`ss -ltnup`), with LAN sync on and then off (§2.5).

| # | Claim the design depends on | Test | PASS | FAIL, and what it means |
| --- | --- | --- | --- | --- |
| T-1 | **The client syncs a volume it can write only through a named-user entry** | canary `duplicati:duplicati 0640` with `u:<trial>:rw-`, in a `2750 duplicati` directory with `u:<trial>:r-x`. Control (i): a second canary with `u:<trial>:r--` only. Control (ii): a third canary that `<trial>` reads only through a test group it belongs to (the case of [A:436]). | the canary reads `up to date` and appears on dropbox.com. If control (i) also syncs, a read-only grant is enough: grant `r--` and R1 disappears. Control (ii) must read `unsyncable`, as on this host [A:436]; if it syncs, the trial does not reproduce the host and its results do not transfer | the canary reads `unsyncable`: option 3 as put cannot work on this client |
| T-2 | **The client needs no directory write in a synced folder** | the T-1 tree; a new canary written by `duplicati` while the client runs, then one deleted by `duplicati`, as retention does (§2.2 infers the client needs no local write to carry it); afterwards the Overtoad lists the xattr names on the canaries and the directory (as root, on the trial tree only) | new files sync, and the deleted canary leaves dropbox.com's folder listing within the hour; no error names the directory; whether the client wrote a `user.com.dropbox.*` attribute is recorded either way | errors about the directory, or new files that never sync (R2); or the deleted canary still listed after the hour, so retention's deletions would not reach the cloud copy (§2.2) |
| T-3 | **A cloud-side overwrite does not reach the master** | first give each canary a second revision (rewrite it once as `duplicati` and wait for `up to date`), so version history holds an older one; upload, through dropbox.com, a different file with a canary's name, and confirm in its version history that the upload became that file's current revision rather than a second file beside it; then restore an older version of another canary; then watch for 24 h, as T-4, and read each canary's inode and sha256 again at its end, since a client refused at the rename may write in place on a later retry | dropbox.com shows the new revision as current, the local content and inode are unchanged at the end of the watch, and the client reports a refusal. If dropbox.com does not show the new revision as current, the run is INCONCLUSIVE, not a PASS | the content changed under the same inode: it writes in place, so R1 is real, G8 is mandatory, and OQ-3 needs an answer. Content and inode unchanged with no refusal shown anywhere is neither: record it for R10 and T-13. A new inode means a grant is wider than designed, as in T-5's FAIL |
| T-4 | **A refused cloud-side deletion is loud** | delete a canary on dropbox.com; then the whole canary folder; watch for 24 h | the local file stays (expected: meas. E2 row f), and the refusal shows in `dropbox status` or `filestatus` | silent (no status change), a retry storm (CPU or journal), or a re-upload: record which, since a re-upload is self-repair but hides the deletion (OQ-4) |
| T-5 | **Cloud-side renames and new files behave as §2.3 predicts** | rename a canary, its folder and its parent folder; upload a new file into the folder | the canary's and its folder's renames and the new file refused, and visible; the parent folder's rename lands locally unless the trial root is G17's sticky one (§2.3's `Backups/` row; R11) | a rename §2.3 predicts refused, or the new file, lands locally (a grant is wider than designed) |
| T-6 | **The helper cannot run under the client's uid** | with `NoNewPrivileges=yes` and no polkit agent, make one canary readable but not writable to `<trial>` (`u:<trial>:r--` only, as the `640` volumes were to pcalnon's client) to provoke the helper; check the journal for `pkexec` lines from `<trial>` and the canaries' owners | with `NoNewPrivileges=yes` no owner can change, so the results are whether `<trial>` ran `pkexec` at all (any `pkexec` line, or the client's own message) and what the client did after the refusal. PASS: no owner changed, and the rest keeps syncing without a retry loop | an owner changed (G4 failed: stop, since option 3 fails R4), or the client stops syncing or loops after the refusal |
| T-7 | **Updates work inside the sandbox** | run the trial client until its version changes (the exporter's version line) | the update lands in the home and the client keeps syncing | the client stops or loops on a sandbox refusal |
| T-8 | **The client can be pointed at a folder outside `$HOME`, and adopts existing files** | (a) the location: `$HOME` on `sda1`, then a symlinked `~/Dropbox`; (b) adoption: upload canaries through the web, put identical copies in place locally, then link; (c) as (b), in a root that still holds another account's `.dropbox` and `.dropbox.cache` (§2.1 item 5(c) step 2); (d) as (b), with canaries copied by `cp -a` from files carrying a `user.com.dropbox.*` attribute (§2.1 item 5(d) step 2) | (a) the client uses the chosen folder; (b) to (d) no upload, no download, no conflicted copies | (a) refused: L2 needs the graphical setup or another way; (b) duplicates or conflicted copies: migration path (d) needs another order; (c) failing where (b) passes: move the records out first (5(c)); (d) failing where (b) passes: copy with `--no-preserve=xattr` (5(d)) |
| T-9 | **Selective sync can be set before the first full sync** | link, then `dropbox exclude add` at once; then exclude a folder whose files the client cannot delete | excluded folders never download; the undeletable folder is left in place without retries | downloads before the exclusion applies; or an excluded, undeletable folder retries forever |
| T-10 | **A sticky root the client does not own is accepted, and a remote wipe spares the master** | (a) root `root:root 1770` with `u:<trial>:rwx`; (b) a remote wipe of the trial device (paid plan) | (a) the client runs, without the helper; (b) the canaries remain | (a) refused or the helper fires: keep a client-owned root and accept R11; (b) recorded |
| T-11 | **The amended D-14 script gives the designed ACLs on `sda1`** [D:1763-1766] | run it on a scratch tree on `sda1`, then `getfacl -R`; then re-run its `chmod` step alone | every effective permission as in §1.3; the lone `chmod` shows E3's drift | any other effective permission |
| T-12 | **Duplicati's create mode keeps group read-write under the default ACL** | after P2 on the real master, `getfacl` one new volume (the Overtoad's read) | `user:<client>:rw-` with no lower effective value, and `group` effective `r--` (E5's shape) | the client effective `r--` or `---`: new volumes would not sync |
| T-13 | **The exporter can report refusals** | an exporter unit as `<trial>` during T-3 and T-4; the probe reads its file | the file names the refused canaries with a status other than `up to date` | refusals invisible to `filestatus`: G11 needs a cloud listing instead |
| T-14 | **A folder disappearing under a running client deletes the cloud copy** | with the trial client running, move a canary folder out of its root as root | no PASS or FAIL, since rule (a) stands either way: record whether the cloud copy is deleted, as rule (a) assumes; if it stays, rule (a) is conservative, not wrong | none |

## 7. Open questions for the Overtoad

OQ-11 and OQ-3 can be answered before any trial: a no to OQ-11 ends option 3 unless T-1's read-only control (i) syncs (an `r--` grant needs no write on the volumes), and OQ-3's answer says whether T-3 decides it. OQ-5 sets up the trials; OQ-1, OQ-2, OQ-4 and OQ-6 wait for their results.

1. **OQ-1, the account.** Same account, replacing pcalnon's client on this host (3a); same account with two clients (3b, as put); or a separate backup account (3c), and if 3c, on which paid plan (its tier sets the 30-, 180- or 365-day window that R1, R8 and G14 rely on, doc. U5, U6)?
2. **OQ-2, the layout.** Re-root, with paths re-pointed (L1), or take over the existing root, with no path changes once pcalnon's client has left it (L2)?
3. **OQ-3, if T-3 fails, or a later version fails G21's re-check.** If a cloud-side overwrite reaches the master, anyone holding the account can destroy the master and the cloud copy together: overwrite the volumes, then delete them permanently, which removes their version history (R7). The ledger (G8) reports it only at the next probe run, and version history (30 or 180 days by plan: the runbook's OI-10 asks which) protects only while the cloud files exist. Is that acceptable, or does it end option 3?
4. **OQ-4, if T-4 shows a re-upload.** Is a client that silently restores a cloud-side deletion acceptable, or must a refused deletion be visible?
5. **OQ-5, the trial.** Who runs the trials, on which account (a free test account for T-1 to T-9? It has no Rewind, so a Rewind through the client stays untested unless a paid account is used, doc. U7), and on which scratch path on `sda1`?
6. **OQ-6, monitoring.** A status exporter (recommended in §2.5), or access to the client's command socket despite the commands it carries?
7. **OQ-7, pcalnon's own client today** (outside option 3). Its distribution has been `775 pcalnon:duplicati` since 2026-11-10 (meas. H4): fix it now, as route-independent work, or leave it?
8. **OQ-8, ruling 6's rule.** Keep the command-line match as ruled, and add a subject-keyed rule (G5) for any dedicated client?
9. **OQ-9, which trees move.** Only `Yamaguchi/`, or all of `Backups/` (the frozen set, the old dlists, `_yamaguchi_records/`)?
10. **OQ-10, the `/mnt` copy.** Retire `/mnt/Backups/Ubuntu/.dropbox-dist` now, since option 3 does not use it (§1.5)?
11. **OQ-11, D-14.** Option 3 gives the client write on every volume's content, which D-14 as ruled does not allow (volumes `0640`, read-only to all but the service [A:655; D:1744-1752]; "Nothing else may create, rename or edit anything under `Yamaguchi/`" [D:1824]). Would you amend D-14 for option 3, and only after T-3?
12. **OQ-12, a Dropbox API credential.** R10's cloud copy missing volumes is seen only by the exporter, if T-13 shows refusals in it, or by a cloud listing, by hand on dropbox.com or, scripted, with a Dropbox API credential (§5); without one the listing and G21's cloud-side steps are by hand. Would you add one, with its own custody, and only if T-13 fails?

## 8. Record of sources and experiments

The full one-line list is `reports/2026-11-30_backup-dropbox-dedicated-user-study/sources.txt`, the drafter's, as of the draft. That directory also holds both dialogs and, under `experiments/`, every output this section names (its README lists them); the experiment scripts are `util/ad-hoc/2026-11-30_dropbox_option3_*.py`.

### 8.1 Web (fetched 2026-11-30; searches used generic queries only)

| Id | URL | Used for |
| --- | --- | --- |
| U1 | `https://help.dropbox.com/sync/extended-attributes` | the attributes synced on Linux (`user.com.dropbox.attributes`, `user.com.dropbox.internal`, ...); permissions NOT on the page |
| U2 | `https://help.dropbox.com/account-access/computer-limit` | "Dropbox Basic users can be logged into up to three devices at a time"; Plus, Family, Professional and Essentials "can log into as many devices as they need" |
| U3 | `https://help.dropbox.com/sync/selective-sync-overview` | deselected folders "are removed from your hard drive, and are only stored on dropbox.com" |
| U4 | `https://help.dropbox.com/installs/linux-commands` (read at offsets 0 and 5000) | the CLI commands; "By default, the Dropbox folder is located in ~/Dropbox"; headless use, linking, updates and multiple instances NOT on the page |
| U5 | `https://help.dropbox.com/delete-restore/recover-deleted-files-folders` | 30, 180 or 365 days by plan; a permanently deleted file "cannot be recovered" |
| U6 | `https://help.dropbox.com/delete-restore/version-history-overview` | "Dropbox Professional, Essentials, Business, and Standard customers have 180 days" |
| U7 | `https://help.dropbox.com/delete-restore/rewind` | Rewind undoes "File edits, renames, additions, and deletions" within version history; not permanent deletions |
| U8 | `https://help.dropbox.com/delete-restore/cache-folder` | `.dropbox.cache` is "a staging area for downloading and uploading files", "automatically cleared every three days" |
| U9 | `https://help.dropbox.com/sync/files-not-syncing` | "If your file is read-only ... you can't sync your file to Dropbox"; nothing on Linux or ownership |
| U10 | `https://help.dropbox.com/delete-restore/delete-dropbox-device` | a remote wipe "attempts to remove" files "when the computer is online and the desktop app is running"; paid plans |
| U11 | `https://help.dropbox.com/accounts-billing/settings-sign-in/unlink-relink-computer-mobile` | after a remote logout, synced files "remain on that computer"; linking again NOT on the page |
| U12 | `https://help.dropbox.com/security/ransomware-recovery` | recovery by version history and Rewind |
| U13 | `https://help.dropbox.com/en-us/sync/ignored-files` | an ignored synced file "will be deleted from the Dropbox server and your other devices" |
| U14 | `https://help.dropbox.com/installs/dropbox-desktop-app-for-linux` | headless mode "runs without a graphical user interface"; linking, updates and service users NOT on the page |
| U15 | `https://help.dropbox.com/installs/hidden-folder` | `.dropbox` records "in the main Dropbox folder, or in a parent shared folder" |
| U16 | `https://help.dropbox.com/sync/symlinks` | symlinks synced as link files; a symlinked Dropbox folder NOT on the page |
| U17 | `https://docs.duplicati.com/duplicati-programs/command-line-interface-cli-1/synctool` | one-way copy; files absent at the source "will be deleted (or renamed if the `--retention` option is set)" |
| U18 | `https://docs.duplicati.com/technical-details/understanding-backup/how-backup-works` | after a backup, "a few random volumes are downloaded" |
| U19 | `https://docs.duplicati.com/detailed-descriptions/the-local-database` | before a backup, "a quick scan of the remote destination"; the comparisons it makes NOT on the page |
| U20 | `https://docs.duplicati.com/backup-destinations/file-synchronization-providers/dropbox-destination` | `dropbox://<folder>/<subfolder>?authid=<authid>`; app-folder or full scope NOT on the page |

**Not read:**

- `https://help.dropbox.com/delete-restore/rewind-dropbox` returned 404 (U7 replaced it).
- `https://wiki.archlinux.org/title/Dropbox` returned a bot-check page, so that site was not tried again.
- Six forum threads (dropboxforum.com, redirected to community.dropbox.com) returned 404 or a title only: 271806 (permission denied), 283758 (permanently syncing), 382052 (inheriting folder permissions; a Windows ACL thread by its title), 371024 and 329737 (the "change permissions" prompt), and 397694 (files owned by another user). Their search summaries (S5 to S7) are leads only.

**Searches:**

- S1 to S4 were restricted to help.dropbox.com and found the pages U7 to U15: Rewind; the cache folder; files not syncing on Linux; unlinking a computer.
- S5 to S7 were restricted to the forum: a headless client as a separate system user under systemd; the Linux fix-permissions prompt; files owned by another user.
- S8 was restricted to docs.duplicati.com: post-backup verification.

### 8.2 Host probes (read-only, as pcalnon, read 2026-11-30)

| Id | Commands (outputs recorded for H1 and H2 only, as `experiments/p01_identity_fs.out` and `experiments/p02_dropbox_client.out`; the others as commands in `sources.txt`, except H9 and the validation re-reads, which the validation lanes read and this study quotes) |
| --- | --- |
| H1 | `date -u`; `id`; `id duplicati`; `getent passwd duplicati`; `getent group duplicati`; `findmnt -T` of the backup tree, the scratch directory and `/home`; `/proc/fs/ext4/*/options`; `getfacl --version` (2.3.2); `pkexec --version` (127); inotify limits |
| H2 | `dropbox version`; `dropbox status` ("Up to date"); `ps -o ... -C dropbox`; `readlink /proc/<pid>/exe`; the Uid, Gid, Groups and NoNewPrivs lines of `/proc/<pid>/status`; the autostart entry; `systemctl --user list-unit-files`; `stat` of `~/.dropbox`, `~/.dropbox-dist` and the two sockets; `stat` only of `/mnt/Backups`, `/mnt/Backups/Ubuntu`, the Dropbox root, `Backups`, `Yamaguchi`, `.dropbox-dist`, `/mnt/Backups/Ubuntu/.dropbox` (absent) and the root's `.dropbox` and `.dropbox.cache`; `grep` of `/usr/bin/dropbox` for its socket paths and commands; in validation round 5, `ss -ltnup` (lane SJ), the client's listening sockets |
| H3 | `sed -n` of `/usr/bin/dropbox` lines 60-80, 140-150, 640-665 and 876-900 and the heads of seven command definitions (`running`, `stop`, `lansync`, `start`, `autostart`, `version`, `help`), with a `grep -n` for its install option; the other `[CLI:n]` lines (247-253, 261-286, 616-617, 774-787, 963, 1235, 1276-1283 and 1443-1468) were read by validation lanes, rounds 1 to 4 |
| H4 | `stat` (modes, owners; birth, modify and change times) of `/home/pcalnon`, `~/.dropbox-dist`, its version directory, `dropboxd`, `~/.dropbox`, the autostart file, `/home/duplicati` |
| H5 | `systemctl show duplicati.service` with named properties only (User, Group, SupplementaryGroups, UMask, ProtectSystem, ProtectHome, ReadWritePaths, NoNewPrivileges, AmbientCapabilities, PrivateTmp, IPAddressDeny, DropInPaths, NeedDaemonReload, ActiveState, FragmentPath; re-read in validation with CapabilityBoundingSet, InaccessiblePaths, IOSchedulingClass, Nice, PrivatePIDs, ProtectProc and SystemCallFilter, `systemd-analyze syscall-filter`, and `ionice -p <MainPID>`); `systemctl --user show app-dropbox@autostart.service -p ExecStart,ActiveState,SourcePath,NoNewPrivileges,Restart` |
| H6 | `man -P cat` of acl(5), setfacl(1), getfacl(1), xattr(7), pkexec(1), polkit(8), systemd.exec(5), umask(2), rename(2), unlink(2), utimensat(2), inotify(7), open(2), chmod(2), path_resolution(7), chattr(1), unix(7); a grep of inotify_add_watch(2) |
| H7 | `stat -f /mnt/Backups` (796,158,164 available 4 KiB blocks, which is 3,037 GiB); `journalctl _COMM=pkexec --since 2026-10-01` (one run, 2026-11-17 15:23:21 CST); `journalctl --list-boots` (the journal begins 2026-11-10 19:42:25 CST, after the 11-09 and 11-10 runs [A:434-435]) |
| H8 | `/proc/<duplicati MainPID>/status` (Uid, Gid, Groups, NoNewPrivs and CapEff lines, read by pcalnon; `CapEff` `0x4` is `CAP_DAC_READ_SEARCH`); `findmnt -n -o OPTIONS /proc` (no `hidepid`); `findmnt -T /var/lib` (`/` on `nvme0n1p5`) |
| H9 | `journalctl --user -u yamaguchi-acceptance-probe.service --since 2026-11-28`, the `MODES` and AC-7 lines only: on 2026-11-29 at 17:30:36 CST, `9 dblock 640 pcalnon:duplicati` and `9 dindex 640 pcalnon:duplicati`, and AC-7 `PASS` with 1,063 volumes, 0 unsyncable |

Not done, by the brief's limits: nothing under `/mnt/Backups/Ubuntu/` beyond `stat`; no read of anything under `~/.dropbox` but `stat` of the directory and its two sockets; no environment printed; no unit or process started, stopped or signaled; no `sudo`.

### 8.3 Scratch experiments (ext4 on `/dev/sdb3`, as pcalnon; uid 4242, which no account holds, stands in for the client in ACL entries)

| Id | Script and output | What it shows | What transfers to a named-user entry for another uid |
| --- | --- | --- | --- |
| E1 | `util/ad-hoc/2026-11-30_dropbox_option3_e1_e4_acl_xattr_experiments.py`, `experiments/e_acl_xattr_experiments.out` (run `run-20261130T003743Z`) | a default ACL makes the umask irrelevant; the create mode sets the mask; a subdirectory under `d:u::rw-` | all of it: it is the kernel's creation-time computation, the same whichever uid later checks access |
| E2 | the same script, rows a to s | which operations need directory write, file write or read | each operation's required permission bit transfers: the kernel checks the same bits whichever ACL entry applies. The entry that applies does not: pcalnon, as owner, takes acl(5)'s step 1, while the client would take step 2 (its named entry AND the mask). Owner-only rows l (explicit times), m (`chmod`) and n (`O_NOATIME`) do NOT transfer: a non-owner gets `EPERM` (doc. utimensat(2), chmod(2), open(2)) |
| E3 | the same script | `chmod` and `setfacl` move the mask; a capped entry widens | all of it (mask arithmetic) |
| E4 | the same script | `user.*` xattrs follow the permission bits, not ownership: a file `0400` refuses a set even to its owner | the file and plain-directory rows transfer; the sticky-directory row does not (a non-owner is refused, doc. xattr(7)) |
| E5 | `util/ad-hoc/2026-11-30_dropbox_option3_e5_recommended_default_acl.py`, `experiments/e5_recommended_default_acl.out` (run `run-20261130T003830Z-e5`) | the default ACL this study proposes: new volumes `0660` by `stat`, the client `rw-`, the group effective `r--`, identical under `0017` and `0027` | all of it |
| SA-C1 to SA-C5 | validation round 1, lane SA: `util/ad-hoc/2026-11-30_dropbox_option3_sa_controls_c1_c3.py` (C1 to C3), `util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c4.py` and `util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c5.py`, outputs `experiments/sa_controls.out`, `experiments/sa_control_c4.out` and `experiments/sa_control_c5.out` (ext4 on `/dev/sdb3`, 2026-11-30) | C1: the owner entry decides for the owner even against a named entry for its own uid; C2: an open with `O_CREAT` and `O_TRUNC` on the existing name, `ftruncate`, append and `truncate` change the file in place (same inode) without directory write, `O_TMPFILE` and `RENAME_EXCHANGE` into the master are refused, and a hard link out of the master into a writable directory succeeds; C3: D-14's `chmod 0640` and then a recalculating `setfacl -m` restore a named entry's `rw-`; C4: D-14's default ACL gives `0640` under `0017` and `0027`; C5: a `user.*` xattr write and a same-mode `chmod` move the ctime, and the xattr write leaves the mtime | C1 shows that E2 measured the owner class only; C2's link-out transfers to a named entry that can read and write the file (doc. proc_sys_fs(5)); C3's restore transfers, its mask does not: on option 3's volumes (`g::r-x`) D:1798's form leaves `mask::rwx` (SC-K1); C4 and C5 transfer whole (creation, inode times) |
| SC-K1 to SC-K5 | validation round 2, lane SC: `util/ad-hoc/2026-11-30_dropbox_option3_sc_controls_k1_k5.py` (K1 to K5) and `util/ad-hoc/2026-11-30_dropbox_option3_sc_control_k4b.py` (K4's rename), outputs `experiments/sc_controls.out` and `experiments/sc_control_k4b.out` (ext4 on `/dev/sdb3`, 2026-11-30; stand-ins uid 4242 and gid 4243) | K1: D:1796-1798 in form over §1.3's master and an E5-shaped volume: after `chmod 0640` the client's `rw-` is effective `r--`; after `setfacl -R -m g:<g>:rX -m d:g:<g>:rX` it is `rw-` again, with `mask::rwx`, `stat` `0670` and the group effective `r-x`; a volume created afterwards has E5's shape. K2: D-14's default gives `0640` under `0017` and `0027`. K3: a `user.*` xattr write, a same-mode `chmod`, a mask-changing `chmod` and a recalculating `setfacl` move the ctime, an identical `setfacl` does not, and none moves the mtime. K4: as the owner, a hard link out of an `r-x` directory succeeds, one into it is refused, and a different file renamed over its entry is refused. K5: as the owner, a `user.*` xattr set succeeds on a writable file and is refused on a `0400` one | K1 to K3 whole (mask arithmetic, creation, inode times); K4 and K5 measured the owner class, as E2 did |

Every run that set an ACL ended with `setfacl -R -b` on its run directory, so nothing grants uid 4242 or gid 4243 anything (each such output ends "objects still carrying an extended ACL: none"; SA-C5 and SC-K4's rename script set none); the run directories stay on the host, in the repository's gitignored `tmp/`, under the retention rule. Three readings cited outside this table are validation lanes' own probes, each on ext4 on `/dev/sdb3`, 2026-11-30, none leaving an ACL: R2's `ls` reading (round 2, lane SD's SD-17; re-run in round 3 by lane SE's `util/ad-hoc/2026-11-30_dropbox_option3_se_controls_c1_c3.py`, its C2, into `experiments/se_controls.out`), §2.1 item 5(d) step 2's `cp -a` (round 1, lane SB's `experiments/sb_cp_a_xattr.out`, from a `cp -a` of a file carrying a stand-in `user.*` xattr) and G8's ctime (round 1, lane SB's `util/ad-hoc/2026-11-30_dropbox_option3_sb_ctime_probe.py` and `experiments/sb_ctime_probe.out`).

## 9. Validation rounds

**Round 1** (2026-11-30, on the freeze `226d70fe…`: the draft with one pre-launch fix, which gave §0's finding 2 the probe's
18 `640` volumes that `pcalnon` owns): two independent lanes, each a fresh agent given a brief and a common rules file
(read-only host, no `sudo`, experiments only in its own directory), prompted to refute.

| Lane | Lens | Findings |
| --- | --- | --- |
| SA | every claim and experiment re-probed: 168 citations, H1 to H8, E1 to E5 re-run, 17 man pages, U1 to U20 | 26: 2 MAJOR, 11 MINOR, 13 NIT |
| SB | the conclusions, the risk table, the guardrails, the trials, the comparison and the scope, attacked | 24: 1 BLOCKER, 7 MAJOR, 13 MINOR, 3 NIT |

- **The blocker.** If the client writes downloads in place, one account compromise destroys the master and the cloud copy
  together: overwrite the volumes, then delete them permanently, which removes their version history. §0's finding 1, R1, R7,
  §5 and OQ-3 now say so (SB-1).
- **What the draft had wrong or left out.** Option 3 needs D-14 amended, since the client writes every volume (SB-2, now
  OQ-11). The bring-up applied the ACLs after a sync the client could not start without them (SB-3). No existing check detected a cloud
  copy missing volumes (SB-4), or a volume deleted from the cloud through the ignore attribute (SA-26, now R17). A Rewind
  through a linked client can restore partial revisions over the master (SB-6). The version-history window depends on a plan
  nobody has read, 30 or 180 days (SA-2, SB-7). T-3 could pass with nothing tested (SB-8). The backup service holds
  `CAP_DAC_READ_SEARCH`, so a `0700` home hides no client token from it (SA-1).
- E1 to E5 reproduced exactly, and the side finding on pcalnon's client distribution (OQ-7) held, with its consequence.
- Lane SA's fixes were applied first and lane SB's after. Where both met one span, nine were merged by hand, keeping SA's
  correction and SB's change; at a tenth (§1.8's 3c sentence) SA's text already said what SB's did; an eleventh, §1.7's I/O
  item, went undetected and was left doubled until round 2 found it. The L2 row's reason and R17, with G11's change, are the
  orchestrator's text for SA-10 and SA-26, which lane SA left to a judgment call.

**Round 2** (2026-11-30, on the freeze `4317a33c…`: round 1's fold): two independent lanes, each a fresh agent given a brief
and a common rules file (read-only host, no `sudo`, experiments only in its own directory), prompted to refute.

| Lane | Lens | Findings |
| --- | --- | --- |
| SC | round 1's corrections, hunk by hunk | 24: 11 MINOR, 13 NIT |
| SD | the whole study, read fresh, as the Overtoad decides | 31: 3 MAJOR, 21 MINOR, 7 NIT |

- **The majors** (all three lane SD's). A trial PASS holds only for the client version tested, since the client updates
  itself: §0, §5 and OQ-3 now say so (SD-1). If the client writes in place, a pcalnon process holding the account's web
  session, or under 3b pcalnon's client token, can overwrite the master through the cloud: §1.6, R7 and §5 now say so
  (SD-2). The unlink dialog on dropbox.com also offers a remote wipe, which would delete the master while pcalnon's client
  can still write it: rule (b) and path (c)'s first step now say to leave it unticked (SD-3).
- **What else changed.** §1.7's I/O item is one statement, without the stale `Nice=10` (SD-7, SC-1). The service's
  `InaccessiblePaths=` entry waits for the client's home and a restart, and does not hold against `/proc/<pid>/root` of a
  `duplicati`-uid process outside the unit, so G19 adds `PrivatePIDs=yes` (SD-14, SC-4). D-14's script leaves option 3's
  volumes with the mask `rwx`, so G3 sets it (SC-2, with the new controls SC-K1 to SC-K5). The 365-day plans are listed
  (SD-9, SC-7).
- **The trials, the migration and the questions.** T-8 gains cases (c) and (d), and the trial tree a second level and its
  way through `/mnt/Backups` (SC-9, SD-12, SC-10, SD-13). Path (d) bars a run between the copy and the re-point (SD-23,
  SC-11). §7 gains OQ-12 and a note on which questions wait for the trials (SD-19, SD-20).
- Lane SD's 44 fixes were applied first, strictly, and lane SC's 49 after, leniently: 35 applied, and 14 found their spans
  rewritten by SD. Six of the 14 were merged by hand. Eight needed no merge: at seven, SD's text already made SC's
  correction; at one (§2.1 item 1's trial gate) the two disagreed, and SD's gate was kept. Eight more places that no absent
  entry flagged were merged by hand too: at two, both lanes' additions said one thing twice (path (d)'s run window, the
  trial tree's way through `/mnt/Backups`); at six, one lane's new text did not agree with the other's. 14 hand merges in
  all.

**Round 3** (2026-11-30, on the freeze `9e3c602c…`: round 2's fold): two independent lanes, each a fresh agent given a brief
and a common rules file (read-only host, no `sudo`, experiments only in its own directory), prompted to refute and, new this
round, held to a convergence rule: a finding had to show that the study states something false, or that a consequence the
decision depends on is wrong or missing, and not ask for new coverage or better wording.

| Lane | Lens | Findings |
| --- | --- | --- |
| SE | round 2's corrections, hunk by hunk | 6: 1 MAJOR, 2 MINOR, 3 NIT |
| SF | the whole study, read fresh, as the Overtoad decides | 8: 2 MAJOR, 2 MINOR, 4 NIT |

- **The majors.** §1.5 said that an existing `-/mnt` entry in the service unit's `InaccessiblePaths=` already hid a client
  home on `sda1`. There is no such entry: round 2's read of the property (SD-14) was cut at 200 characters, at the `-/mnt`
  that begins a longer entry. So such a home would be readable to the service, which holds `CAP_DAC_READ_SEARCH`. Both lanes
  found it (SE-1, SF-1); §1.5 now names the unit's only two entries under `/mnt` and says that such a home needs an entry of
  its own. T-3 had no watch period, so a client that reports the refusal and writes in place on a later retry would pass
  it: T-3 now watches for 24 h, as T-4 does, and reads each canary's inode and sha256 again at its end (SF-2).
- **What else changed.** T-5 now expects the parent folder's rename to land locally, as §2.3 predicts, unless the trial
  root is G17's sticky one (SE-2). Path (c) strips pcalnon's client's attribute without condition, since T-8(d) tests
  adoption only against copies already in the same account's cloud (SE-3), and path (d) now applies `--no-preserve=xattr`
  at step 1, the copy, unless T-8(d) passes (SF-5). §7's opening line keeps T-1's read-only branch open after a no to OQ-11
  (SF-3), and §5 names D-3's outcome as the ruling the sync tool would amend (SF-4).
- **Smaller corrections.** R2's `ls` reading names its measurements (SE-4), and §2.3's restore error is labeled an
  inference (SF-8); R7's appeal to R14 is limited to the personal account (SE-5), and §0's fewest-unknowns claim to L2
  (SF-7); the unit sketch writes `ReadWritePaths=<croot>` (SF-6); §8.3's closing sentence covers the later controls
  and gid 4243 (SE-6).
- Lane SE's 8 fixes were applied first, strictly, and lane SF's 9 after, leniently: 8 applied, and one, SF-1, found its
  span rewritten by SE-1, whose text already made its correction, so it needed no merge. No other paragraph or table row
  received both lanes' fixes, and where their changes meet (T-3's FAIL and T-5's; T-8 and path (d)'s step 2; path (c) and
  §0) they agree, so no hand merge was made.

**Round 4** (2026-11-30, on the freeze `4179dc83…`: round 3's fold): two independent lanes, each a fresh agent given a brief
and a common rules file (read-only host, no `sudo`, experiments only in its own directory), prompted to refute and held to
round 3's convergence rule.

| Lane | Lens | Findings |
| --- | --- | --- |
| SG | round 3's corrections, hunk by hunk | 4: 4 NIT |
| SH | the whole study, read fresh, as the Overtoad decides | 7: 1 MAJOR, 5 MINOR, 1 NIT |

- **The major.** The status exporter's file (G11) would carry the client's link URL whenever the client is unlinked, the
  state the emergency stop (G22) leaves, since `dropbox status` prints the URL then [CLI:1235, 1276-1283]; so any pcalnon
  process could link the backup's client to its own account. The file now never carries the URL (§2.5, G11), G22 also
  stops the client's unit until the Overtoad links it again, and R14's likelihood covers every link, not only bring-up
  (SH-1).
- **What else changed.** §2.1 item 2's `dropbox update` no longer "starts nothing": it runs the unpacked binary once, as
  `dropboxd /testrun 0`, outside the unit (SH-2). §0 and path (c)'s heading credit the new account with holding nothing to
  adopt, not with the fewest unknowns (SH-3). §5 no longer credits option 3 with a per-tree writer (SH-4); R9's mask drift
  can make an over-wide named entry effective but gives the owning group no write (SH-5); §1.9 lets 3c keep pcalnon's
  client, as §1.6 does (SH-6). Path (d)'s step 1 itself now copies with `--no-preserve=xattr` (SG-1, SH-7). R10's restore
  claim is labeled an inference (SG-2), and §8.3 records the three validation probes cited outside its table (SG-3) and
  names K4's rename script instead of an id the study does not define (SG-4).
- Lane SG's 4 fixes were applied first, strictly, and lane SH's 12 after, leniently: 11 applied, and one, SH-7, found its
  span rewritten by SG-1, which already made its correction, so it needed no merge. No other paragraph or table row
  received both lanes' fixes. One hand merge, for SH-1: the line after §4's table said that R14's only control was the
  device check right after linking; it now also names G11's and G22's provisions for the link URL.

**Round 5** (2026-11-30, on the freeze `f0463119…`: round 4's fold): two independent lanes, each a fresh agent given a brief
and a common rules file (read-only host, no `sudo`, experiments only in its own directory), prompted to refute and held to
round 3's convergence rule.

| Lane | Lens | Findings |
| --- | --- | --- |
| SI | round 4's corrections, hunk by hunk | 4: 1 MINOR, 3 NIT |
| SJ | the whole study, read fresh, as the Overtoad decides | 4: 2 MAJOR, 1 MINOR, 1 NIT |

- **The majors** (both lane SJ's). On this host pcalnon's client listens on two loopback TCP ports, `127.0.0.1:17600` and
  `127.0.0.1:17603`, which any local uid can reach and whose function no source shows, so the claim that no control channel
  crosses uids was unsupported: §2.5 now confines it to the exporter and names the two channels the exporter does not close,
  the journal's link URL and those listeners; §1.7's LAN sync item names the listeners and what is unknown for 3b and the
  trials, and §6's trial record reads the trial client's listening sockets (SJ-1). G22 only stopped the client's unit, which
  §1.7 enables for boot, so a reboot during the stop would start the logged-out client, which prints its link URL into the
  journal that pcalnon reads through `adm`; and the line after §4's table, round 4's hand merge, said that a logged-out
  client's unit stays stopped. G22 now stops and disables the unit, that line limits the provision to G22's own logout and
  states the other case, a logout by anyone else who holds the account, and R14 names the disabling and adds R7's reach to
  its impact (SJ-2, the same defect as SI-1, which lane SI rated MINOR).
- **What else changed.** §1.2 and R16 no longer say that a client in group 139 would carry cloud-side deletions into option
  3's master: there the client's named entries decide its access before any group entry, and the group holds no write, so
  its write matters only in trees still on today's interim layout (SJ-3). R7 calls P1's account audit the planned control,
  ruled and not yet run (G13), not the existing one (SJ-4). §8.2's H3 row lists the lines of `/usr/bin/dropbox` that H3 read
  and names the other `[CLI:n]` lines as read by validation lanes (SI-2); R9's citation now labels acl(5) `doc.` and E3
  `meas.` (SI-3); and §5 quotes "Closest" as the option has it (SI-4).
- Lane SJ's 11 fixes were applied first, strictly, and lane SI's 5 after, leniently: 3 applied, and SI-1's two entries, at
  G22 and the line after §4's table, found their spans rewritten by SJ-2, whose text already made their correction, at the
  line after the table in SI-1's own words, so they needed no merge. No other paragraph or table row received both lanes'
  fixes, and no hand merge was made.

**Landing** (2026-11-30, before round 6): the citation keys and file references moved from the working directory's `tmp/` to landed files; no claim about the host changed. `[RB:n]` was re-keyed from the runbook's round-3 freeze to the runbook juniper-ml#2721 landed: 29 citations, 24 matched to an identical, unique line, 2 to the most similar line and read by eye, and 3 corrected by hand (the polkit-rule item, lines 595-598 and 596-598, which the similarity match had run on into the next section). The re-keyer read only a citation's first span, so three second spans kept the round-3 freeze's numbers, which name unrelated lines of the landed runbook: §1.5's `890-892`, §1.6's `779` and §1.9's `592`, corrected by hand in round 6 to `933-935`, `811` and `623`. `[A:n]` now names `main`'s revision of the assessment, which differs from the one cited on five lines, none of them cited. `[Q:n]`, the first dialog, `sources.txt` and every experiment output §8 names are byte-for-byte copies in `reports/2026-11-30_backup-dropbox-dedicated-user-study/` (its README lists them). The experiment scripts are `util/ad-hoc/2026-11-30_dropbox_option3_*.py`, changed only in their headers, in how they find their directory and, in lane SA's C1 to C3, in two bare `open()` calls, an append through a hard link and a read, moved into `with` blocks; each was re-run, and once run-directory names and timestamps are set aside, seven reproduced their outputs line for line and two differed only in inode numbers. `[F:n]`'s file and the validation lanes' own records (lane SA's host-probe output and H9's journal read among them) stay unpublished.

**Round 6** (2026-11-30, on the freeze `88318898…`: round 5's fold and the landing): three independent lanes, each a fresh
agent given a brief and a common rules file (read-only host, no `sudo`, experiments only in its own directory), prompted to
refute and held to round 3's convergence rule.

| Lane | Lens | Findings |
| --- | --- | --- |
| SK | round 5's corrections, hunk by hunk | 8: 3 MINOR, 5 NIT |
| SL | the whole study, read fresh, as the Overtoad decides | 7: 6 MINOR, 1 NIT |
| SM | the landing: the re-keyed citations, the paths, the evidence package and the scripts | 6: 4 MINOR, 2 NIT |

- **No blocker and no major**, so the validation ends here.
- **The landing.** All three lanes found the three second spans the landing had not re-keyed (its re-keyer read only the
  first span after "RB:"): in §1.5, §1.6 and §1.9 they kept the round-3 freeze's numbers and named unrelated lines of the
  landed runbook, and they now cite the lines that carry the claims (SM-1, and outside their lenses SK-8 and SL-6); the
  landing paragraph says so (SM-2). §5's citation of the probe's AC-7 PASS now spans the two runbook lines it is split
  across (SM-6). The landing paragraph names lane SA's two `with` changes as an append through a hard link and a read, not
  two reads (SM-3). The evidence package's README says that five of the nine scripts named an absolute path and the other
  four their own directory (SM-4), and the README and §8.3 now credit only SA-C5's xattr write with leaving the mtime, the
  one change across which SA-C5 compared it (SM-5).
- **What else changed.** G22 now says that `mask`, its alternative to `systemctl disable --now`, fails while the unit file
  sits in `/etc/systemd/system/`, where §1.7's sketch puts it (SK-1). §2.5 no longer points to §6 for what the loopback
  listeners accept, which no trial tests; §6's record shows only whether a trial client opens such listeners (SK-2, the same
  defect as SL-5). §0's finding 2 applies its reasoning to the master's directories too: option 3's directories refuse the
  set of the client's attribute, so if the attribute is what decides sync, T-2 fails (SL-1). R12's impact now names every
  volume directly, whatever T-3 shows, since code running as `<client>` holds `rw-` on each, besides the account via R7
  (SL-2). §0 no longer says that G21's re-check may recur weekly: a version number counts releases, not installs, and no
  newer version has run since the 11-10 rebuild, so how often it recurs is not known (SL-3). §1.5 now says that under L2 its
  first candidate would make `/mnt/Backups/Ubuntu` itself the client's home, so L2 cannot take that candidate without
  breaking §1.3's `--x` row, G19 and R12 (SL-4). §1.7's LAN sync item counts 3c with pcalnon's client kept and 3a until path
  (d)'s last step among the cases with a second client on the host (SK-3), and §1.8's owner list keeps pcalnon's root under
  3c with pcalnon's client kept (SL-7).
- **Smaller corrections.** §8.2's H2 row records round 5's `ss -ltnup` reading (SK-4); §2.5 labels the link URL at the
  client's first start a lead and at later starts an inference (SK-5); R16 labels acl(5) `doc.` (SK-6); and §1.5 and §2.5
  cite the CLI's command list as read with H2 and H3 (SK-7).
- Lane SM's 7 fixes to the study were applied first, strictly, and lanes SK's 11 and SL's 9 after, leniently, in one run: 13
  applied, and 7 found their spans rewritten, SK-8's three and SL-6's three by SM-1 and SL-5's by SK-2, whose text already
  made each correction, so none needed a merge; at §1.5, SM-1's `933-935`, the runbook item that carries the claim, was kept
  over SK-8's `931-933`, the old span moved line for line. Apart from those spans, one paragraph received two lanes' fixes,
  §1.5's on where a client keeps its state (SK-7, SL-4), and they agree, so no hand merge was made. Lane SM's other 2 fixes
  went into the README.
