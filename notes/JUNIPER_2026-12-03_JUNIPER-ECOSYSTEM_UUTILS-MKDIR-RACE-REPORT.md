# uutils coreutils on Ubuntu 26.04: `mkdir` is not exclusive under concurrency, and `cp` and `mv` share the pattern -- status report

**Project**: juniper-ml (investigation for juniper-ml#2752)
**Author**: Paul Calnon
**Created**: 2026-12-03 (UTC)
**Status**: Final draft for the Overtoad's approval. Ruling 1 of 2026-12-03 asked for a final, validated report, for approval. Any upstream report is the Overtoad's to file.
**Validation**:
- The first draft was written 04:40-05:10Z.
- Two independent review lanes, one on facts and one on conclusions, read it 05:10-05:40Z.
- Every finding was re-derived from its source before being applied, 15:12-16:30Z, after juniper-ml#2764 had merged (Appendix D).

## 1. Verdict

**Partly warranted**:
- `mkdir`: nothing new to report.
- `cp`: one new upstream report is warranted.
- `mv`: one addition to an open upstream issue.

| Utility | Upstream (uutils/coreutils) | Ubuntu 26.04 LTS | Proposed action |
|---|---|---|---|
| `mkdir` without `-p` | **Fixed**: #13970, PR #13986 (commit `bf423f3`), released in 0.11.0. #16344 is an open duplicate. | **Affected**: `/usr/bin/mkdir` is uutils 0.10.0. A backport is requested (LP #2171333) but has not started. | None upstream. Optional Launchpad actions: options 3 and 4. |
| `cp -n`, `--update=none`, `--update=none-fail` | **Same pattern on main.** No issue names it. Open PR #15330 would fix it as a side effect. | Not on `PATH`: `/usr/bin/cp` is GNU. **26.10 and later: affected.** | New issue, drafted in Appendix B. |
| `mv -n`, `--update=none`, `--update=none-fail` | **Same pattern on main.** #7791 (open) covers `-n` only. | Not on `PATH`: `/usr/bin/mv` is GNU. **26.10 and later: affected.** | Comment on #7791, drafted in Appendix C. |

**The 26.04 backport of the mkdir fix has been requested, not started** (Launchpad, read 2026-12-03 15:14Z and again at 16:15Z):
- LP #2171333 was filed 2026-10-18.
- **The debdiff.** A community debdiff for `0.10.0-1ubuntu2~26.04.2` backports `bf423f3`. Its author measured 39 of 100 rounds with more than one winner before the patch, and 0 of 100 after it, in an arm64 container.
  - It has been attached since 2026-11-03, and `~ubuntu-sponsors` is subscribed.
  - No sponsor has acted. The bug has four messages.
- **What "Fix Committed" means here.** The Ubuntu task has read Fix Committed since 2026-11-25.
  - The upstream maintainer set it in the same minute as the comment "Fixed in 0.11.0", the bug watch on #13970 and the upstream task.
  - It records the upstream release, which the development series already ships as 0.12.0. It does not record a 26.04 upload.
  - Contrast the previous rust-coreutils SRU, LP #2166202 ("[SRU] Backport 0.10.0 to Resolute"). It had a "rust-coreutils (Ubuntu Resolute)" task. That task went Fix Committed on 2026-09-14, when the upload entered `resolute-proposed`, and Fix Released on 2026-09-21. It carried the tag `verification-needed-resolute`.
- **What #2171333 lacks**: a Resolute task, a nomination, tags and an importance (Undecided).
- **What resolute publishes**:
  - Nothing is New, Unapproved or Accepted in resolute's upload queue for `rust-coreutils`.
  - `-updates` has published `0.10.0-1ubuntu2~26.04.1` since 2026-09-21, and `-security` the same version since 2026-11-11.
- No landing date can be inferred.

**Options.** None is needed for our repositories, which juniper-ml#2764 fixed (section 6).

1. File the `cp` issue (Appendix B).
2. Add the `mv` case to #7791 (Appendix C).
3. On LP #2171333, mark "This bug affects me". Optionally post Appendix A, which tells triage that the debdiff still needs a sponsor and a Resolute nomination.
4. When a fixed package reaches `resolute-proposed`, verify it (none is queued as of 2026-12-03):
   - in a disposable `ubuntu:26.04` container with `-proposed` enabled;
   - following the bug's own [Test Plan], with our reproducer as extra evidence;
   - then report `verification-done-resolute`.
5. For scripts outside our repositories, take locks with one of the following. All three are exclusive on 26.04 today:
   - `flock(1)`, from util-linux;
   - `set -C; : > "$lock"`: bash opens the file with `O_CREAT|O_EXCL`, measured with strace;
   - `/usr/bin/gnumkdir`.

**Not recommended**: switching the host to `coreutils-from-gnu`. The first draft offered it as option 4.
- A plain `apt install coreutils-from-gnu` does not resolve.
- The swap needs `--allow-remove-essential` to remove the Protected `coreutils-from-uutils`.
- It also removes `build-essential`, which on 26.04 depends on `coreutils-from-uutils`. A later install of `build-essential` reverts it.
- It would not fix GitHub's runners or `ubuntu:26.04` containers.

## 2. The `mkdir` defect

`mkdir DIR` without `-p` must fail when `DIR` exists. POSIX.1-2024, `mkdir`, EXIT STATUS: "0 All the specified directories were created successfully, or the -p option was specified and all the specified directories either already existed or were created successfully." That is what makes `mkdir` usable as a lock, an idiom older than most of the scripts that use it:

```sh
until mkdir "$lockdir" 2>/dev/null; do sleep 0.1; done
# critical section
rmdir "$lockdir"
```

uutils 0.10.0 does two things in sequence:

1. It checks `path.exists()` first, and errors out if the path exists and `-p` was not given.
2. Only then does it call `mkdir(2)`. When that call fails for any reason and the path is now a directory, it returns success, with or without `-p`.

So a process that passes the check while another process is creating the directory gets `EEXIST` from the kernel, sees a directory, and exits 0. Sequential use is unaffected, which is why the bug goes unnoticed: only concurrent callers see it.

**It is also a security-relevant race.** Scripts claim a private directory in a shared location with `mkdir -m 700 "$dir" || exit`.
- On 0.10.0, a directory that appeared in the window is reported as created, and it keeps its own owner and mode.
- Measured with `ENOENT` injected into the pre-check: `mkdir -m 700 x` on an existing `x` of mode 0775 exits 0, and `x` stays 0775. `gnumkdir -m 700 x` fails with "File exists".
- Across users, a script would then work inside a directory another user owns. For a privileged script that uses a guessable name, that is a time-of-check to time-of-use race (CWE-367).
- Not demonstrated across users: no second account was used.
- LP #2171333 is filed as not security-related.

## 3. Reproduction on this host

Environment:

- Ubuntu 26.04.1 LTS, kernel 7.0.0-31-generic, 16 cores.
- `/usr/bin/mkdir` resolves to `/usr/lib/cargo/bin/coreutils/mkdir` and reports `mkdir (uutils coreutils) 0.10.0`.
  - The package is `rust-coreutils` 0.10.0-1ubuntu2~26.04.1, selected by `coreutils-from-uutils` 0.0.0~ubuntu25.
  - The essential `coreutils` 9.5-1ubuntu2+0.0.0~ubuntu25 Pre-Depends on `coreutils-from-uutils | coreutils-from-gnu`, so apt takes uutils by default.
- The GNU control is `/usr/bin/gnumkdir`, from `gnu-coreutils` 9.7-3ubuntu2.1 (`mkdir (GNU coreutils) 9.7`).

**Natural race (no tracing).** In each round, N contenders `mkdir` one fresh path under the repository's `tmp/`. The kernel lets exactly one `mkdir(2)` succeed, so a round with more than one exit 0 is the binary reporting success for a failed system call.
- Barrier: `util/ad-hoc/2026-12-03_uutils_mkdir_race_reproducer.bash`, which releases every contender at once.
- Unsynchronized: LP #2171333's own [Test Plan] loop, which forks the contenders one after another.

| Run (2026-12-03, UTC) | Start | N x rounds | uutils: rounds with more than one exit 0 (max in a round) | GNU and `os.mkdir` |
|---|---|---|---|---|
| 05:06 (first draft) | barrier | 20 x 100 | 92 (14) | 0 and 0 |
| 05:11, 05:12 (review lane V1) | barrier | 20 x 100 | 92 (14), 94 (16) | 0 and 0 |
| 05:24 (review lane V2) | barrier | 20 x 100 | 98 (15) | not run |
| 15:35, load 7.9 | barrier | 20 x 100 | 55 (9) | 0 and 0 |
| V1; 15:35 | [Test Plan] loop | 20 x 100 | 87, 89; 73 | GNU 0 |
| V2; 15:36 | barrier | 2 x 200 | 60; 55 | not run |

Every round of every command had at least one winner. On this host the rate depends on load, not on how the contenders start. Other hosts measured far less:

| Who | Version and setting | Rate |
|---|---|---|
| Upstream #13970 | 0.8.0, tmpfs | 3 of 100 |
| LP reporter | 0.10.0, tmpfs `/tmp` | 4 of 100 |
| LP debdiff author | arm64 container | 39 of 100 |
| #16344 commenter | 2 CPUs | 69 of 200 |
| #16344 commenter | (not stated) | 21 of 400 |

**Deterministic (fault injection).** Make the directory first, then inject `ENOENT` into the pre-check. That is what a concurrent winner looks like from inside the loser:

```text
$ strace -P <dir>/x -e trace=mkdir,mkdirat,statx -e inject=statx:error=ENOENT:when=1 /usr/bin/mkdir <dir>/x
statx(AT_FDCWD, "<dir>/x", AT_STATX_SYNC_AS_STAT, STATX_ALL, ...) = -1 ENOENT (No such file or directory) (INJECTED)
mkdir("<dir>/x", 0777) = -1 EEXIST (File exists)
statx(AT_FDCWD, "<dir>/x", ..., {stx_mask=STATX_ALL|STATX_MNT_ID, stx_attributes=0, stx_mode=S_IFDIR|0775, ...}) = 0
+++ exited with 0 +++
$ /usr/bin/gnumkdir <dir>/x
gnumkdir: cannot create directory '<dir>/x': File exists        (exit 1)
```

## 4. Root cause and the upstream fix (`mkdir`)

Source: `src/uu/mkdir/src/mkdir.rs` in uutils/coreutils.

- **0.10.0**:
  - `create_dir` pre-checks at lines 198-204: `let path_exists = path.exists(); if path_exists && !config.recursive { return Err(... "mkdir-error-file-exists" ...) }`.
  - `create_single_dir`'s error arm, lines 342-360, is `Err(_) if path.is_dir() => { ... Ok(()) }`. It applies whether or not `-p` was given.
- **0.11.0 and 0.12.0**:
  - The arm is `Err(_) if config.recursive && path.is_dir()` (line 356), from commit `bf423f388d54`: "mkdir: do not ignore EEXIST on non-recursive creation", "Fixes #13970", PR #13986.
  - Without `-p`, a failed `mkdir(2)` is now an error.
  - The pre-check is still there (lines 212-213), but harmless.
- **0.13.0** (tagged 2026-11-19, published 2026-11-20) and **main** (`68296517`, 2026-12-03 15:07Z):
  - The pre-check is gone, and the arm is still gated on `config.recursive` (line 326).
  - `mkdir.rs` at main is byte-identical to 0.13.0's.

## 5. The same pattern in `cp` and `mv`

uutils `cp` and `mv` decide "the destination is absent" with a stat, then create it non-exclusively:
- `cp` opens it with `O_WRONLY|O_CREAT|O_TRUNC`, without `O_EXCL`;
- `mv` calls a plain `rename(2)`, without `RENAME_NOREPLACE`.

So their no-clobber modes overwrite a destination created between the check and the create. With `--update=none-fail` they then exit 0, although they were told to fail rather than replace. GNU creates exclusively in both cases and refuses.

**Fault injection** (`util/ad-hoc/2026-12-03_uutils_noclobber_cp_mv_probe.bash inject`, 2026-12-03):
- Setup: `dst` exists, holding `OLD`, and `ENOENT` is injected into every stat of `dst`.
- uutils is 0.10.0 (`/usr/lib/cargo/bin/coreutils/{cp,mv}`); GNU is 9.7 (`/usr/bin/gnucp`, `/usr/bin/gnumv`).

| Command | `-n` | `--update=none` | `--update=none-fail` | How |
|---|---|---|---|---|
| uutils `cp` | exit 0, `dst` overwritten | exit 0, overwritten | **exit 0, overwritten** | `openat("dst", O_WRONLY\|O_CREAT\|O_TRUNC\|O_CLOEXEC) = 4` |
| GNU `cp` | exit 1, `dst` kept | exit 1, kept | exit 1, kept | `openat("dst", O_WRONLY\|O_CREAT\|O_EXCL) = -1 EEXIST` |
| uutils `mv` | exit 0, `dst` replaced, `src` gone | exit 0, replaced | **exit 0, replaced** | `dst` now has `src`'s inode: a plain `rename` |
| GNU `mv` | exit 0, `dst` kept, `src` kept | exit 0, kept | exit 1, "not replacing" | `renameat2(..., RENAME_NOREPLACE) = -1 EEXIST` |

**Natural race** (`... race 20 50`, 2026-12-03 15:18Z, load 4.5): 20 contenders per round, each `IMPL FLAG src.<i> dst` into one fresh, absent `dst`, 50 rounds.
- An exclusive implementation lets exactly one exit 0 under `--update=none-fail`.
- An exclusive `mv` consumes exactly one source per round, so sources consumed minus 50 is the number of destinations clobbered.

| Command | Rounds with more than one exit 0 (max) | Sources consumed |
|---|---|---|
| uutils `cp --update=none-fail` | 31 of 50 (7) | n/a |
| GNU `cp --update=none-fail` | 0 of 50 (1) | n/a |
| uutils `mv --update=none-fail` | 29 of 50 (10) | 102: 52 destinations clobbered |
| GNU `mv --update=none-fail` | 0 of 50 (1) | 50 |
| uutils `mv -n` | all exit 0, by design | 96: 46 clobbered |
| GNU `mv -n` | all exit 0, by design | 50 |

Review lane V2 measured higher rates at 05:15Z: 43 and 39 of 50.

**Upstream source**, read at main `68296517` and at tags 0.10.0, 0.12.0 and 0.13.0, the same in each:
- **cp**:
  - `handle_copy_mode` decides `CopyMode::Update` with `if dest.exists() { ... UpdateMode::NoneFail => Err(...) } else { copy_helper(...) }`.
  - `OverwriteMode::NoClobber` is decided by `verify` on the same check.
  - The file is created by `uucore::safe_copy::create_dest_restrictive`, whose `DEST_FLAGS` are `WRONLY | CREATE | TRUNC | CLOEXEC`.
- **mv**:
  - `rename()` checks `to.symlink_metadata().is_ok()` on main; 0.10.0 to 0.13.0 check `to.exists()`.
  - Then `rename_with_fallback` calls `fs::rename(from, to)`.
  - The only `renameat2` use is `RenameFlags::EXCHANGE`, for `--exchange`.

**Upstream records** (searched 2026-12-03, issues and pull requests, open and closed):
- **mv**:
  - #7791 (open since 2025-04-19): "`mv`: `-n` (`--no-clobber`) is racy, unlike GNU `mv`". It covers `-n`, and does not mention `--update=none` or that `--update=none-fail` exits 0 after replacing.
  - PR #7832 ("mv: use `RENAME_NOREPLACE` when we can", "Fixes #7791") was closed unmerged on 2025-10-06 as a stale draft.
- **cp**:
  - No issue covers the no-clobber modes. Searched: "cp no-clobber race", "cp \"no-clobber\" racy", "cp clobber concurrent", "none-fail", "cp O_EXCL", "cp O_TRUNC race", "cp exclusive create", "cp \"create_new\"", "create_dest_restrictive", "safe_copy O_EXCL", "no-clobber race" and "update=none race".
  - The nearest is #15329 (open): "cp --remove-destination opens a file that appears after the removal".
  - Its fix, PR #15330 ("cp: create removed destinations exclusively"), sets `create_exclusive = initial_dest_metadata.is_none() || dest_removed`. A destination that was absent at the check is then created with `O_EXCL`, which would also close the no-clobber race.
  - #15330 is open (since 2026-10-14, last updated 2026-11-20, `mergeable_state` dirty: it needs a rebase). Its description and tests cover `--remove-destination` only.
- **Upstream asks contributors not to link GNU source code**, for licensing reasons (a contributor on #7791). The drafts in Appendices B and C describe GNU's observable behavior only.

**Exposure**:
- **Ubuntu 26.04**: `coreutils-from` 0.0.0~ubuntu25 links `/usr/bin/cp` to `gnucp` and `/usr/bin/mv` to `gnumv`, so `PATH` `cp` and `mv` are not affected. Only a direct call to `/usr/lib/cargo/bin/coreutils/{cp,mv}` is.
- **Ubuntu 26.10 (stonking) and later**: `coreutils-from` 2ubuntu1 links `usr/lib/cargo/bin/coreutils/cp` and `.../mv` to `/usr/bin/cp` and `/usr/bin/mv`. There they are uutils 0.12.0, with this pattern.
- **Our repositories**: no `cp -n`, `mv -n` or `--update=none*` is used as a claim in the 14 swept trees (section 6).

## 6. Our exposure

- **Incident** (juniper-ml#2752):
  - In run `20261202T013550Z` of the C1 confirmation suite (parallel x4), all 12 cells were handed data port 8110. The first four were launched in the same second, 01:35:50Z. Pairs also shared recurrence ports 8260 and 8261.
  - 10 of 12 cells failed (`degraded`, `failed`, `torn_down_early`).
  - Evidence: each run's `ports.json` in `reports/2026-12-01_lmu-equities-skill-study/service/suites/lmu-equities-c1-confirmation-2015-2022-20261202T013550Z/cells.tar.gz`.
  - The `mkdir` race is how concurrent launches were all granted one port lock. The first cell of each group to finish then tore down services its neighbors were using.
- **Fix**: juniper-ml#2764, merged 2026-12-03T14:12:03Z as `ae931cfe`.
  - `create_lockdir` (`util/experiment_stack.bash`) publishes each port lock whole. A private staging directory receives the `owner` file (the run id), then one `renameat2(RENAME_NOREPLACE)` moves it into place, failing with `EEXIST` if anything is there. No coreutils binary is involved.
  - Its tests put a deliberately non-exclusive `mkdir` first on `PATH`.
  - The same pull request made teardown kill and release only the run's own processes and locks.
- **Only checkouts that carry `ae931cfe` or later are protected.** `docs/REFERENCE.md` states it: a launcher from before the fix still races, so every checkout or worktree that runs suites must carry the fix.
- **Closed 2026-12-19 by juniper-ml#3013**: juniper-ml#2763, a teardown sweep by run identity. It covers a run that loses its port to a launcher outside the lock protocol, with another lock root or from before the fix: its server can be left idle with no socket while teardown records it as stopped.
- **Sweep of every active repository** (ruling 2 of 2026-12-03, "sweep all active repos for this bug"):
  - **Scope**: 14 repositories, those of the owner's 21 that are not archived and were pushed within 90 days. The tracked files at each default-branch head were fetched as tarballs into `tmp/`.
  - **Script**: `util/ad-hoc/2026-12-03_mkdir_lock_sweep.py`. Its self-test runs 18 cases, the first of them #2752's line.
  - **Findings**:
    - **Only one piece of code used `mkdir` as a lock**: juniper-ml's `util/experiment_stack.bash`, at the swept head `14d8f1bf` line 477, `elif mkdir "${lockdir}"`. #2764 fixed it.
    - Two retained one-off scripts also rely on it, weakly: `util/ad-hoc/2026-11-26_publish_port_check_pr_head.bash:57` and `util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash:47`. Each guards a fresh output directory with `mkdir "$out" || { echo REFUSED ...; }`, and `$out` is stamped to the UTC second, so two runs started in the same second could share one. They are left unchanged, as provenance.
    - juniper-harcot's exclusive study directory (`juniper_harcot/store.py`) uses `Path.mkdir()`, the system call, and is not affected.
    - **CI**: the 14 repositories' workflows hold 78 `mkdir` invocations, and their Dockerfiles 5, every one with `-p`. No workflow uses a `mkdir` lock.
  - **Method limits**:
    - The sweep's pattern does not match `/bin/mkdir` or `/usr/bin/mkdir`.
    - It does not count a plain `mkdir "$x"` under `set -e` as a lock, although errexit makes it one.
    - An independent census by review lane V1 covered both: path-qualified calls, `-p` parsed per command, errexit counted as consuming the status. It found the same three sites, and three plain `mkdir` lines under `set -e`, none of them a lock:
      - two inside a fresh `mktemp -d` tree (juniper-deploy's `scripts/test_recurrence_snapshots.sh` and `scripts/test_canopy_recurrence_smoke.sh`);
      - one in a single-operator hardware harness, right after an `rm -rf`.
    - Not swept: local-only branches and uncommitted work.
- **Every other `mkdir` lock** can admit two holders under contention on any Ubuntu 26.04 system on the default `coreutils-from-uutils`, until a fixed `rust-coreutils` reaches `resolute-updates`. None is queued.
  - **ubuntu:26.04 containers** are affected.
  - **GitHub's `ubuntu-latest` runners, where our CI runs, are very likely affected**:
    - A juniper-harcot job of 2026-12-03 15:23Z ran on `ubuntu-26.04` image 20261129.15.1, OS 26.04.1 LTS.
    - The image's software list has `coreutils` 9.5-1ubuntu2+0.0.0~ubuntu25, whose default provider is `coreutils-from-uutils`.
    - Code search finds neither `coreutils-from` nor `uutils` in `actions/runner-images`.
    - A #16344 commenter reports `mkdir (uutils coreutils) 0.10.0` on `ubuntu-latest` since image 20261111.
    - Not verified by running `mkdir --version` in a job of ours.
  - **Unaffected**: locks that use the system call (`os.mkdir`, `Path.mkdir`), `flock`, noclobber redirection or `/usr/bin/gnumkdir`.
  - **Correction**: the #2752 root-cause comment's "CI runners have GNU `mkdir`" was unverified. It is corrected on the issue (comment of 2026-12-03 14:12Z).

## Appendix A: optional comment for Launchpad #2171333

It contains no names, paths or project details. Post it only if you choose option 3.

> Also affected on 26.04.1 LTS (rust-coreutils 0.10.0-1ubuntu2~26.04.1, kernel 7.0.0-31-generic). With 20 contenders
> started together, more than one plain `mkdir DIR` exited 0 in 55 to 98 of 100 rounds across five runs; with this
> bug's own [Test Plan] loop, in 73 to 89 of 100 across three runs. `gnumkdir` had 0 in every run that included it.
>
> For triage: the Ubuntu task's "Fix Committed" was set when the fix was released upstream (0.11.0; the development
> series already ships 0.12.0). Nothing has been uploaded for resolute, so the attached debdiff for
> 0.10.0-1ubuntu2~26.04.2 still needs a sponsor and a Resolute nomination. Happy to run the [Test Plan] against a
> resolute-proposed build.

## Appendix B: draft upstream issue for uutils/coreutils (`cp`)

It contains no names, paths, project details or links to GNU source. File it only if you choose option 1.

**Title**: `cp`: `-n`, `--update=none` and `--update=none-fail` overwrite a destination created after the existence check, and `--update=none-fail` exits 0

> cp decides that the destination is absent with a stat, then creates it with `O_WRONLY|O_CREAT|O_TRUNC` and no `O_EXCL`. A destination that another process creates in between is truncated and overwritten. With `--update=none-fail`, cp then exits 0, although the file it was told not to replace has been replaced. GNU cp creates the destination with `O_EXCL` when its check found nothing, so it fails with `EEXIST` and leaves the file alone.
>
> Deterministic reproduction with strace fault injection. The destination exists first, and every stat of it is made to fail with `ENOENT`, which is what a destination created just after the check looks like:
>
> ```sh
> printf 'NEW\n' > src; printf 'OLD\n' > dst
> strace -f -qq -P dst -e inject=statx,newfstatat:error=ENOENT cp --update=none-fail src dst; echo "exit $?"; cat dst
> ```
>
> (strace injects only into system calls it traces, so a `-e trace=` filter must include `statx` and `newfstatat`.)
>
> uutils 0.10.0: `openat(AT_FDCWD, "dst", O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC, 0600) = 4`, exit 0, `dst` holds `NEW`.
> GNU coreutils 9.7: `openat(AT_FDCWD, "dst", O_WRONLY|O_CREAT|O_EXCL, 0664) = -1 EEXIST`, "cannot create regular file 'dst': File exists", exit 1, `dst` holds `OLD`.
> `-n` and `--update=none` behave the same way (uutils: exit 0, overwritten; GNU: exit 1, kept).
>
> Natural race, no tracing: 20 processes released together on one barrier, each running `cp --update=none-fail src.<i> dst` into one fresh, absent `dst`, for 50 rounds. uutils had more than one exit 0 in 31 of 50 rounds (up to 7 in one round); GNU in 0 of 50.
>
> Where: `handle_copy_mode` decides with `dest.exists()`, and the file is created by `uucore::safe_copy::create_dest_restrictive`, whose flags are `WRONLY | CREATE | TRUNC | CLOEXEC`. The same on 0.10.0, 0.12.0, 0.13.0 and main (68296517). Since Ubuntu 26.10, `/usr/bin/cp` is uutils.
>
> Related: #15330 creates a destination exclusively when nothing was there before (`create_exclusive = initial_dest_metadata.is_none() || dest_removed`), which looks like it would fix this too; its description and tests cover `--remove-destination` (#15329) only. A regression test for the no-clobber modes might be worth adding there. #7791 is the same race in `mv -n`.

## Appendix C: draft comment for uutils/coreutils#7791 (`mv`)

It contains no names, paths, project details or links to GNU source. Post it only if you choose option 2.

> The same check-then-rename race also defeats `--update=none` and `--update=none-fail`, and with `--update=none-fail` mv exits 0 after replacing the destination, so a caller cannot even detect it. On main (68296517), `rename()` checks `to.symlink_metadata().is_ok()`, then `rename_with_fallback` calls `fs::rename`.
>
> ```sh
> printf 'NEW\n' > src; printf 'OLD\n' > dst
> strace -f -qq -P dst -e inject=statx:error=ENOENT mv --update=none-fail src dst; echo "exit $?"; cat dst; ls src
> ```
>
> uutils 0.10.0: exit 0, `dst` holds `NEW` with `src`'s inode, `src` is gone. GNU coreutils 9.7: `renameat2(AT_FDCWD, "src", AT_FDCWD, "dst", RENAME_NOREPLACE) = -1 EEXIST`, "not replacing 'dst'", exit 1, both files kept.
>
> Natural race: 20 processes released together, each running `mv --update=none-fail src.<i> dst` into one fresh `dst`, for 50 rounds. uutils had more than one exit 0 in 29 rounds, and consumed 102 sources for 50 destinations (52 clobbered). GNU had 0 such rounds and consumed exactly 50. With `-n`, uutils consumed 96 (46 clobbered), GNU 50. `renameat2` with `RENAME_NOREPLACE`, falling back to the check where the filesystem returns `EINVAL`, as discussed above, would cover all three modes.

## Appendix D: evidence, and how this report was validated

**Scripts**, committed with this report:

- `util/ad-hoc/2026-12-03_uutils_mkdir_race_reproducer.bash`: the natural `mkdir` race (section 3).
- `util/ad-hoc/2026-12-03_uutils_noclobber_cp_mv_probe.bash`: `inject` and `race` for `cp` and `mv` (section 5).
- `util/ad-hoc/2026-12-03_launchpad_rust_coreutils_sru_probe.py`: a read-only Launchpad digest. Re-run it before acting on section 1: a backport has reached users only when a newer version is Published in `resolute-updates`.
- `util/ad-hoc/2026-12-03_mkdir_lock_sweep.py`: the sweep (section 6).
- `util/ad-hoc/2026-12-03_r5_residue_evaluation.py`: the evaluation behind rulings 3 and 4 of 2026-12-03, on the leaked server process and the stray test directory.
- `util/ad-hoc/2026-12-02_experiment_stack_port_race_repro.bash`, the launcher-level reproducer, came with juniper-ml#2764.

**Sources read**:

- Upstream `mkdir.rs` at 0.10.0, 0.11.0, 0.12.0, 0.13.0 and main (`34e539ae`, then `68296517`).
- `cp.rs`, `mv.rs`, `cp/src/platform/linux.rs` and `uucore/src/lib/features/safe_copy.rs` at 0.10.0, 0.12.0, 0.13.0 and main `68296517`.
- PR #15330's diff (head `328e0fc9`).
- Launchpad bugs 2171333 and 2166202, the resolute upload queue and published sources.
- `coreutils-from`'s `debian/coreutils-from-uutils.links` for resolute and stonking.
- `actions/runner-images`' `Ubuntu2604-Readme.md` at `ubuntu26/20261129.15`.

**Raw outputs** are not in git. They are retained in the primary checkout's `tmp/r5-handoff-20261203/`, copied from this arc's worktree (`tmp/r5/`).

**Validation**:

- Two review lanes read the first draft. V1 checked the facts and found 1 BLOCKER, 3 MAJOR and 9 MINOR findings. V2 checked the conclusions and found 1 BLOCKER, 6 MAJOR and 6 MINOR. Both BLOCKERs said our exposure was not yet closed, which was true until #2764 merged at 14:12Z.
- Every finding was re-derived from its source before it was applied. Where the re-derivation differs:
  - **`cp`**: V2 judged `cp`'s race unreported. That holds for issues, but open PR #15330 would fix it, which neither lane found (section 5).
  - **Rates**: the race rates measured this afternoon are lower than the morning's, at a higher load (sections 3 and 5).
  - **The drafted commands were run as written.** As first drafted, Appendix B's command did not reproduce. It had a `-e trace=openat` filter, and strace does not inject into a system call it is not tracing. The filter was removed.
- The re-derivation also added:
  - upstream main's move to `68296517`;
  - LP #2166202 as the reference for what Fix Committed means on an SRU bug;
  - the runner image of 2026-12-03;
  - a check that the bash noclobber redirection opens with `O_EXCL`.
