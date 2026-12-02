# Offsite route, option 3 (a dedicated Dropbox user): evidence (2026-11-30)

These files are the evidence for
`notes/JUNIPER_2026-11-30_JUNIPER-ECOSYSTEM_BACKUP-DROPBOX-DEDICATED-USER-ROUTE-STUDY.md` (the study). Each is a
byte-for-byte copy of a working file from the study's arc, which lived in the repository's gitignored `tmp/`, so
every line number the study cites still holds. The host probes and the experiments ran on 2026-11-30 UTC
(2026-11-29 CST) on the host `yamaguchi`, as its interactive user, with no `sudo`. The experiments ran in scratch
directories on ext4 (`/dev/sdb3`). In their ACL entries, uid 4242 stands in for the client and gid 4243 for a named
group; no account or group holds either. Each experiment ended by stripping every ACL it set.

## The study's keys

**`dialog2_rulings_4_to_7.txt`**: the Overtoad's second dialog of the Phase E arc, rulings 4 to 7, asked
2026-11-26 and answered 2026-11-30: each question, its options and the answer, verbatim. It is the study's
`[Q:n]` key (line n of this file). The opening quotes Q:36-37 (the answer to ruling 5, which asked for this
study), and §0 quotes Q:33-35 (option 3 as put). From `tmp/phase-e/val-r3/dialog2_rulings_4_to_7.txt`. sha256
`370df78709ffa631e3e7fa305b0a06d41539230fb59acdfff56c2f0fa4006763`.

**`dialog1_rulings_1_to_3.txt`**: the first dialog, rulings 1 to 3, asked and answered 2026-11-26, verbatim.
§2.1 item 5(a) cites it once, at lines 11-12: the one-way-upload option's warning that retiring the client's view
of the old folder can make the client delete the cloud copy. From
`tmp/phase-e/val-r3/dialog1_rulings_1_to_3.txt`. sha256
`24d2e0ea02a72c0c8ec48ed9c7d991340628e90f8080a27713f1479be8643087`.

**`sources.txt`**: the drafter's one-line record of every source: the documents read, with their sha256; the web
pages fetched (U1 to U20, and those that failed); the searches (S1 to S8); the host commands (H1 to H8); the
scratch experiments (E1 to E5); and the checks run on the draft. §8 calls it "the full one-line list", and §8.2
points to it for the commands of H3 to H8. Its paths are relative to the drafter's worktree and name
the `tmp/` files this directory replaces: the outputs are under `experiments/` below. From
`tmp/phase-e/study/sources.txt`. sha256 `dce4923a878c2bad6e8f0230387b445c9efadf1bbe7827b74bd7b055c2f8a0d8`.

## `experiments/`: host probes (§8.2)

**`experiments/p01_identity_fs.out`**: host probe H1, read at 00:32 UTC: the date, the identities of the
interactive user and of `duplicati`, the filesystems of the backup tree, the scratch directory and `/home`, the
ext4 options, the tool versions and the inotify limits. It was produced by the read-only probe
`p01_identity_fs.bash`, whose commands are §8.2's H1 row and line 64 of `sources.txt`. From
`tmp/phase-e/study/probes/p01_identity_fs.out`. sha256
`b52c541f33c088b64664c2339b02a49a696375a00cad70697b9a348972d6a221`.

**`experiments/p02_dropbox_client.out`**: host probe H2: the running Dropbox client (version, status, process and
`/proc` status lines), how it starts, `stat` of its state and distribution directories and of the destination's
directories, and a line-numbered `grep` of `/usr/bin/dropbox` for its socket paths and command definitions. It
was produced by the read-only probe `p02_dropbox_client.bash`, whose commands are §8.2's H2 row and line 65 of
`sources.txt`. From `tmp/phase-e/study/probes/p02_dropbox_client.out`. sha256
`f53b244ddfa82560638a464f61391c531513566fa7b326f36246a253db837f62`.

## `experiments/`: scratch experiments and validation controls (§8.3)

**`experiments/e_acl_xattr_experiments.out`**: experiments E1 to E4, run at 00:37 UTC (run directory
`scratch/run-20261130T003743Z`): default-ACL inheritance under four umasks, E2's rows a to s (file write without
directory write), mask drift under `chmod` and `setfacl`, and the `user.*` xattr permission matrix. The script
that produced it is `util/ad-hoc/2026-11-30_dropbox_option3_e1_e4_acl_xattr_experiments.py`. From
`tmp/phase-e/study/probes/e_acl_xattr_experiments.out`. sha256
`144accf94fd624175444eae21598c7b7d06e37742d2ca0d6044d73f7aa02c9bd`.

**`experiments/e5_recommended_default_acl.out`**: experiment E5, run at 00:38 UTC: the default ACL the study
proposes for the master, with new volumes `0660` by `stat`, the client `rw-` and the group effective `r--`, under
umask 0017 and 0027 alike. Script: `util/ad-hoc/2026-11-30_dropbox_option3_e5_recommended_default_acl.py`. From
`tmp/phase-e/study/probes/e5_recommended_default_acl.out`. sha256
`a453e01e24f4fe5cd43cf8518e487d09f31afc03d686ec7a56a7ffe0e8ab36a3`.

**`experiments/sa_controls.out`**: validation round 1, lane SA, controls SA-C1 to SA-C3, run at 01:44 UTC: the
owner entry decides for the owner (C1), overwrite variants and links without directory write (C2), and D-14's
`chmod 0640` followed by a recalculating `setfacl` (C3). Script:
`util/ad-hoc/2026-11-30_dropbox_option3_sa_controls_c1_c3.py`. From
`tmp/phase-e/study-val-r1/lane-sa/sa_controls.out`. sha256
`8b4306958265cb1b748791430318cdf28a10a3e3da16e2f391a0cca8c78b5815`.

**`experiments/sa_control_c4.out`**: control SA-C4, run at 01:52 UTC: D-14's own default ACL gives `0640` volumes
under umask 0017 and 0027 (§1.4, consequence 1). Script: `util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c4.py`.
From `tmp/phase-e/study-val-r1/lane-sa/sa_control_c4.out`. sha256
`3ba8d21c3fb1411f381ce2bb37c7763015449964ccd734993903f729a2c6731c`.

**`experiments/sa_control_c5.out`**: control SA-C5, run at 02:01 UTC: a `user.*` xattr write and a same-mode
`chmod` move a file's ctime, and the xattr write leaves its mtime (G8). Script:
`util/ad-hoc/2026-11-30_dropbox_option3_sa_control_c5.py`. From
`tmp/phase-e/study-val-r1/lane-sa/sa_control_c5.out`. sha256
`a699251bbc8cdbbe215c2ed161a5b305c4cc6224d3cebd724e79884b78af0f00`.

**`experiments/sb_ctime_probe.out`**: validation round 1, lane SB's ctime probe, run at 01:49 UTC, cited by G8
(§4): a `user.*` xattr write, a `setfacl` and a `chmod` move the ctime, an identical `setfacl` does not, and none
moves the mtime, the size or the inode. Script: `util/ad-hoc/2026-11-30_dropbox_option3_sb_ctime_probe.py`. From
`tmp/phase-e/study-val-r1/lane-sb/sb_ctime_probe.out`. sha256
`d7bf94425c81c1d83cf2e595a29dc5731e0857c72653c6a8419dfb6d2ee6f448`.

**`experiments/sb_cp_a_xattr.out`**: lane SB's check, at 01:50 UTC, that `cp -a` (GNU coreutils 9.7) copies a
`user.*` xattr, here the stand-in `user.com.example.attrs`; §2.1 item 5(d)2 cites it. It lists the xattr names on
the source and on the copy. It came from an inline command in the lane's session, not from a script, and the
lane's files do not record that command. From `tmp/phase-e/study-val-r1/lane-sb/sb_cp_a_xattr.out`. sha256
`3e08d1471f065e2a6c101d7981596f07285f9cef58a6053f9f9ec4746ffd70c3`.

**`experiments/sc_controls.out`**: validation round 2, lane SC, controls SC-K1 to SC-K5, run at 02:30 UTC: D-14's
script lines over option 3's master shape (K1, which G3 rests on), D-14's default ACL alone (K2), ctime and mtime
(K3), hard links and an `r-x` directory (K4), and `user.*` xattrs (K5). Script:
`util/ad-hoc/2026-11-30_dropbox_option3_sc_controls_k1_k5.py`. From
`tmp/phase-e/study-val-r2/lane-sc/sc_controls.out`. sha256
`299d98cc8bee3f4821f4f1e17690bd206ece5fa08fbb6bf54db8fe5ac10ea25b`.

**`experiments/sc_control_k4b.out`**: control K4b, run at 02:46 UTC, which settles K4's rename: a different file
renamed over an entry in an `r-x` directory is refused, while a hard link to the same inode "succeeds" because
rename(2) makes that a no-op. Script: `util/ad-hoc/2026-11-30_dropbox_option3_sc_control_k4b.py`. From
`tmp/phase-e/study-val-r2/lane-sc/sc_control_k4b.out`. sha256
`b2704bde3f50da2b0df459dfd6583765ddee9b9897eb27e8f70bfde544e85713`.

**`experiments/se_controls.out`**: validation round 3, lane SE's controls, run at 03:32 UTC: a re-run of SC-K1
with G3's explicit mask added (C1); this host's `ls` (uutils) prints `+` for a lone `user.*` xattr on a directory
and on a file, where GNU `ls` (`gnuls`) does not (C2, which R2 in §3 cites); and GNU `cp -a` copies a `user.*`
xattr unless given `--no-preserve=xattr` (C3). Script: `util/ad-hoc/2026-11-30_dropbox_option3_se_controls_c1_c3.py`.
From `tmp/phase-e/study-val-r3/lane-se/se_controls.out`. sha256
`7df85e91984c2646f76d076153696856ebfa18374c7960dbfb7a9b0c11b6b35a`.

## Re-running the experiments

The nine scripts named above are the scripts that produced these outputs, adapted for the repository. Each
changed only in its header and in how it finds its directory: it now derives that directory from the repository
root. Five of them named an absolute path before; the other four (lane SB's ctime probe, lane SC's two and lane SE's) took the script's own directory, which is now `util/ad-hoc/`. The lane SA C1 to C3 script also closes its two files with `with`
statements. Each script writes only a new run directory under the repository's gitignored `tmp/` (its header names
where) and needs no privilege. They were re-run on 2026-11-30 between 04:15 and 04:30 UTC. Seven reproduced their
recorded output line for line once run-directory names and timestamps were normalized. The other two,
`sa_controls.out` and `sb_ctime_probe.out`, print inode numbers, and those numbers differed, but nothing else did,
and the same lines share an inode in both runs.

## Not in this directory

- The man pages the study quotes, read on the host with `man -P cat`: system documentation, cited by name and
  section.
- The host-probe scripts `p01_identity_fs.bash`, `p02_dropbox_client.bash` and `p03_manpages.bash` (H1, H2, H6):
  their commands are in §8.2's rows and in `sources.txt`.
- The scratch run directories, which hold only the experiments' files, stripped of every ACL. They are kept on the
  host under the gitignored `tmp/`.
- H9's journal read and the validation lanes' re-reads of H5. They are recorded only in the lanes' working notes,
  which are not published, and one of the re-read outputs carries host-unique identifiers. The study quotes the
  values it uses.
- The study's `[F:n]` source: an earlier agent's web research on the Dropbox Linux client (2026-11-26; 98 lines,
  sha256 `54242c13b773d6b6dcf696517aeff769f6bd1af171936c674034a52070eeba4e`), which the study cites three times, as
  leads only. One of its source links is a public mailing-list URL whose message identifier has the form of an
  email address, so the file stays on the host, in the gitignored `tmp/`.
