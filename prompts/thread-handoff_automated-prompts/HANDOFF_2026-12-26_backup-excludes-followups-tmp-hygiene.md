# Backups: follow-ups to the tmp and .git exclusions, and juniper-ml's 40 GB tmp/

Since juniper-ml#3155 (merged 2026-12-26 as `ead6c7513`), the project-tree backup no longer archives any repo's
top-level `tmp/` or `.git/` (`util/juniper-backup.bash` 1.2.0; the Contract in `docs/REFERENCE.md` § Juniper
Project-Tree Backup lists the whole excluded set). This session cleans up after that change. **Merge approval** is
granted for its pull requests. **Deleting anything under `tmp/` needs the Overtoad's approval of the list first**: the
retention rule (`Juniper/AGENTS.md` § Temporary files, and
`notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md`) keeps a `tmp/` file until no work arc
needs it and, where needed, it has been archived outside `tmp/`.

**Written**: 2026-12-26 by Amp thread `T-01a2a9f5-6358-7494-a223-f70f94a76403`
(<https://ampcode.com/threads/T-01a2a9f5-6358-7494-a223-f70f94a76403>), on yamaguchi.

## State at writing

- **Tier 2 is healthy.** Set `dda0b310` (2026-12-26 19:30, `result=OK`) holds all 11 repos on both sticks
  (EBC5-F0A3 and DFF3-2782), **325 MB** per stick. The 2026-12-06 set was 14.3 GB, 13.8 GB of it juniper-ml's
  `tmp/`. The installed `~/.local/bin/juniper-backup{,-scheduled}.bash` equal `main`'s. Free space: 218 GB and 47 GB.
- **Tier 3 has not run under the new exclusions.** Its drive (`dee46823-4119-4914-ac15-08194ee27d81`) was not mounted;
  last full set 2026-12-01, next due on or after 2027-01-01. It uses the same runner, so it will shrink the same way.
- **`cascor-snapshots/` stays archived** (Overtoad ruling, 2026-12-26). It is about 200 MB of juniper-cascor's
  235 MB archive.
- **juniper-cascor#845** fixes the source of the `cascor-test-snapshots-*` directories: `src/tests/conftest.py` now
  removes the directory it creates. Check it merged before item 2.
- `~/.local/state/juniper-backup/failures.log` has two entries from 2026-12-26 17:15 and 17:37. Both were runs this
  arc stopped on purpose, not failures.

## What the next session does

1. **Rescue reference material from juniper-ml's `tmp/`**, which no backup now covers. Candidates seen on 2026-12-26:
   `tmp/orchestrator-arc-archive/`, `tmp/worktree-archive/`, `tmp/worktree-archive-2026-11-23/`,
   `tmp/archive-0112.main.md`, `tmp/archive-0113.main.md`, and the handoff-named entries (`tmp/handoff-1010.md`,
   `tmp/apd-ml-002-handoff-0922.md`, `tmp/factcheck-handoff-2438-20261104/`, `tmp/handoff-audit-20261104-launcher/`,
   `tmp/prompt-validator-2026-11-04-handoff/`, `tmp/r5-handoff-20261203/`, `tmp/review2-handoff-launcher-20261104/`).
   Check the other repos' `tmp/` too (each is under 150 MB). For each, find whether a note, handoff or script cites it
   (`rg -l '<name>' notes prompts util docs`), then propose to the Overtoad where it goes (a `notes/` or `reports/`
   path, or out of the repo; note `reports/` is itself excluded from the backup) or that it can go.
2. **Shrink juniper-ml's `tmp/`** (about 40 GB). Measured 2026-12-26, partial: `terraform-primer/` 7.8 GB (an 807 MB
   cloud image), `worktree-cleanup-2026-11-03-p12/` 2.4 GB, `claude-1000/` 2.1 GB, `ollama/` 1.6 GB (an installer
   tarball), 4,360 `cascor-test-snapshots-*` (about 1.1 GB, pure test exhaust once #845 is in), plus run logs, venvs
   and worktree copies. Use `du` per entry with a timeout; a recursive `du`/`find` over all of `tmp/` took over ten
   minutes. Present the list with sizes and the citing documents, and delete only what the Overtoad approves.
   **Never touch a pid file or run directory a live process uses** (the orphan-reaper hazard in juniper-ml's
   `AGENTS.md`); check with `ss -tlnp` and the run-dir `*.pid` files first.
3. **Sync the two ad-hoc mirrors of the exclude list**: `util/ad-hoc/2026-08-28_extract_feb_archive.bash`
   (`BULK_DIRS`, "Mirrors EXCLUDE_DIRS in util/juniper-backup.bash") and `util/ad-hoc/2026-08-28_backup_footprint.bash`
   (`EXCLUDE_DIRS`) still lack `.git` and `tmp`.
4. **Fix a stale pointer**: `docs/REFERENCE.md` line 4493 (the `tests/test_p04_log_marker_census_tables.py` entry)
   cites "the `util/orchestrator/cli.py` entry of the Utility Script Reference", which since 2026-12-26 is a one-line
   pointer to juniper-orchestrator's `docs/REFERENCE.md`. Point it there.
5. When the Overtoad next connects the tier-3 drive, confirm `~/.local/state/juniper-backup-full/last-run.status`
   reads `result=OK` and the set's sizes are tier 2's order of magnitude.

## Verify the starting state

```bash
cat ~/.local/state/juniper-backup/last-run.status ~/.local/state/juniper-backup-full/last-run.status
cmp ~/.local/bin/juniper-backup.bash /home/pcalnon/Development/python/Juniper/juniper-ml/util/juniper-backup.bash && echo installed-current
grep -n '"tmp"' ~/.local/bin/juniper-backup.bash
gh pr view 845 -R pcalnon/juniper-cascor --json state --jq .state
ls /home/pcalnon/Development/python/Juniper/juniper-ml/tmp | grep -c cascor-test-snapshots
systemctl --user list-timers --no-pager | grep -i backup
```

## Rules

- Temp files in the repo's `tmp/`, never `/tmp`; ad-hoc scripts in `util/ad-hoc/`.
- Signed commits only; never `--no-gpg-sign`. Worktrees under `/home/pcalnon/Development/python/Juniper/worktrees/`.
  Merge with `util/safe_merge.py`; subscribe CI after each push and PR comments after each PR.
- **Never run `juniper-backup-scheduled.bash --dry-run` by hand**: it stamps a success with no archive written.
- Summaries name every document by filename and list changed files.
