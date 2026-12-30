#!/usr/bin/env python3
"""Does `tar` over a live `.git` fail the backup, or restore a repository `git fsck` rejects?

Project:     juniper-ml
Sub-Project: ad-hoc tooling
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc, investigation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     util/juniper-backup.bash (EXCLUDE_DIRS; the build line `tar -cjf - ... | gpg -e` under `set -o pipefail`);
             docs/REFERENCE.md, "Juniper Project-Tree Backup", Contract

The Overtoad asked on 2026-12-30 to put `.git` back into the project backups. The runner pipes a live tar into gpg
under pipefail, and other sessions commit, fetch and repack while it runs. GNU tar exits 1 when a file changes or
disappears while it reads it, which fails the build. A tar that exits 0 can still hold refs and objects read at
different moments. This script measures both, and never writes into a repository it reads.

Two modes, both using the runner's tar flags (`-cjf`, `--exclude-backups --exclude-caches-all --ignore-failed-read`):

  live REPO [REPO ...]   Archive each REPO/.git as the runner would (members named `<leaf>/.git/...`), restore it under
                         --out, and run `git fsck --full` on the restored copy. Reports tar's exit code and stderr,
                         fsck's exit code, and the ref counts of the live and the restored repository.

  stress                 Build a scratch repository under --out and commit to it without pause from a second process
                         (plumbing only: hash-object, mktree, commit-tree, update-ref; branch create and delete;
                         `pack-refs --all`; `gc --prune=now` every --gc-every commits). Meanwhile archive, restore and fsck it --rounds times.
                         This is the worst case: real sessions write far less often.

  --via ordered          In either mode, hand tar the .git members in ordered_members' order: names first, objects last.
  --via bundle           In either mode, archive `git bundle create - --all` instead of the directory, and verify the
                         bundle by cloning it. For comparing a snapshot git takes itself with a copy of its files.

Output: one TSV row per archive on stdout (mode, name, round, tar_rc, seconds, bytes, stderr classes, fsck_rc,
refs_src, refs_restored, note) and a summary line on stderr. Everything else lands under --out.

Usage: python3 util/ad-hoc/2026-12-30_backup_live_git_tar_probe.py --out DIR live REPO [REPO ...]
       python3 util/ad-hoc/2026-12-30_backup_live_git_tar_probe.py --out DIR stress [--rounds N] [--seed-commits N]
"""

import argparse
import collections
import os
import shutil
import subprocess  # nosec B404 - fixed argv lists, no shell
import sys
import time
from pathlib import Path

TAR_FLAGS = ["--exclude-backups", "--exclude-caches-all", "--ignore-failed-read"]  # the runner's EXCLUDE_ARGS and IGNORE_FAILED_READ_ARG
STDERR_CLASSES = (
    ("changed", "file changed as we read it"),
    ("removed", "File removed before we read it"),
    ("shrank", "File shrank by"),
    ("cannot", "Cannot "),
)


def run(argv, **kwargs):
    return subprocess.run(argv, capture_output=True, text=True, check=False, **kwargs)  # nosec B603


def git(git_dir, *args, **kwargs):
    env = dict(os.environ, GIT_DIR=str(git_dir))
    for name in ("GIT_WORK_TREE", "GIT_INDEX_FILE"):
        env.pop(name, None)
    return run(["git", *args], env=env, **kwargs)


def classify(stderr):
    counts = collections.Counter()
    for line in stderr.splitlines():
        for label, needle in STDERR_CLASSES:
            if needle in line:
                counts[label] += 1
                break
        else:
            counts["other"] += 1
    return ",".join(f"{label}={count}" for label, count in sorted(counts.items())) or "-"


def ref_count(git_dir):
    out = git(git_dir, "for-each-ref", "--format=%(refname)")
    return len(out.stdout.split()) if out.returncode == 0 else -1


def ordered_members(parent, leaf):
    """The .git members in the order that keeps a copy consistent: everything that NAMES objects, then the objects.

    git writes an object before the ref, reflog line or index entry that names it, and removes an object only after
    a pack that holds it is in place. So refs, logs, the index and the worktree records are read first, the loose
    object directories next and `objects/pack` last: every object a name read earlier points at is then either still
    loose or in a pack that exists when the pack directory is listed. A pack listed and removed before it is read
    makes tar exit 1, which the caller sees.
    """
    git_dir = parent / leaf / ".git"
    names = sorted(entry for entry in os.listdir(git_dir) if entry != "objects" and not entry.endswith(".lock"))
    object_entries = sorted(os.listdir(git_dir / "objects"))
    loose = [entry for entry in object_entries if entry not in ("pack", "info")]
    last = [entry for entry in ("info", "pack") if entry in object_entries]
    return [f"{leaf}/.git/{name}" for name in names] + [f"{leaf}/.git/objects/{name}" for name in loose + last]


def archive_and_restore(parent, leaf, work, via):
    """Archive <parent>/<leaf>/.git as the runner would, restore it under work/restore, fsck it. One result row."""
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    restore = work / "restore"
    restore.mkdir()
    source_git = parent / leaf / ".git"
    refs_src = ref_count(source_git)
    started = time.monotonic()
    if via in ("tar", "ordered"):
        archive = work / "archive.tbz2"
        members = [f"{leaf}/.git"] if via == "tar" else ordered_members(parent, leaf)
        # --hard-dereference: git links a finished loose object from its temporary name, so for an instant the object has two
        #   links. tar then looks its inode up among the files it has archived, and an inode number reused from a ref deleted
        #   since makes it store the object as a hard link to that ref (measured: 9 of 12 restored copies failed fsck this way).
        extra = ["--exclude=*.lock", "--hard-dereference"] if via == "ordered" else []
        build = run(["tar", "-cjf", str(archive), *TAR_FLAGS, *extra, "-C", str(parent), *members])
        seconds = time.monotonic() - started
        (work / "tar.stderr").write_text(build.stderr)
        extract = run(["tar", "-xjf", str(archive), "-C", str(restore)])
        restored_git = restore / leaf / ".git"
        note = "" if extract.returncode == 0 else f"extract_rc={extract.returncode}"
    else:
        archive = work / "archive.bundle"
        with archive.open("wb") as handle:
            build = subprocess.run(["git", "bundle", "create", "-", "--all"], stdout=handle, stderr=subprocess.PIPE, text=True, check=False, env=dict(os.environ, GIT_DIR=str(source_git)))  # nosec B603 B607
        seconds = time.monotonic() - started
        (work / "bundle.stderr").write_text(build.stderr)
        restored_git = restore / "repo.git"
        clone = run(["git", "clone", "--quiet", "--mirror", str(archive), str(restored_git)])
        note = "" if clone.returncode == 0 else f"clone_rc={clone.returncode}"
    size = archive.stat().st_size if archive.exists() else 0
    if restored_git.is_dir():
        fsck = git(restored_git, "fsck", "--full", "--no-dangling", "--no-progress")
        (work / "fsck.out").write_text(fsck.stdout + fsck.stderr)
        fsck_rc = fsck.returncode
        refs_restored = ref_count(restored_git)
    else:
        fsck_rc, refs_restored = -1, -1
    classes = classify(build.stderr) if via != "bundle" else ("-" if build.returncode == 0 else "error")
    return [build.returncode, f"{seconds:.1f}", size, classes, fsck_rc, refs_src, refs_restored, note or "-"]


def emit(row):
    print("\t".join(str(cell) for cell in row), flush=True)


def mode_live(args):
    results = []
    for repo in args.repos:
        repo = Path(repo).resolve()
        if not (repo / ".git").is_dir():
            emit(["live", repo.name, 0, "-", "-", 0, "-", "-", "-", "-", "no .git directory"])
            continue
        row = archive_and_restore(repo.parent, repo.name, args.out / f"live-{args.via}" / repo.name, args.via)
        emit(["live", repo.name, 0, *row])
        results.append(row)
        if not args.keep:
            shutil.rmtree(args.out / f"live-{args.via}" / repo.name / "restore", ignore_errors=True)
            for leftover in (args.out / f"live-{args.via}" / repo.name).glob("archive.*"):
                leftover.unlink()
    return results


def churn(git_dir, stop_file, gc_every, blob_kib):
    """Commit without pause until stop_file exists. Plumbing only, so no signing, hook or work tree is involved."""
    env = dict(os.environ, GIT_DIR=str(git_dir), GIT_AUTHOR_NAME="probe", GIT_AUTHOR_EMAIL="probe@example.invalid", GIT_COMMITTER_NAME="probe", GIT_COMMITTER_EMAIL="probe@example.invalid")

    def plumb(*argv, data=None):
        done = subprocess.run(["git", *argv], input=data, capture_output=True, check=False, env=env)  # nosec B603 B607
        return done.stdout.decode().strip()

    parent = plumb("rev-parse", "--verify", "--quiet", "refs/heads/main")
    count = 0
    while not stop_file.exists():
        count += 1
        blob = plumb("hash-object", "-w", "--stdin", data=os.urandom((1 + count % 4) * blob_kib * 1024))
        tree = plumb("mktree", data=f"100644 blob {blob}\tpayload-{count % 50}.bin\n".encode())
        commit = plumb("commit-tree", tree, *(["-p", parent] if parent else []), "-m", f"churn {count}")
        plumb("update-ref", "-m", f"churn {count}", "refs/heads/main", commit)
        parent = commit
        if count % 5 == 0:
            plumb("update-ref", f"refs/heads/topic-{count}", commit)
        if count % 5 == 3 and count > 8:
            plumb("update-ref", "-d", f"refs/heads/topic-{count - 3}")
        if count % 20 == 0:
            plumb("pack-refs", "--all")
        if gc_every and count % gc_every == 0:
            plumb("gc", "--prune=now", "--quiet")
    return count


def mode_stress(args):
    base = args.out / f"stress-{args.via}-gc{args.gc_every}"
    shutil.rmtree(base, ignore_errors=True)
    source = base / "src"
    repo = source / "scratch-repo"
    repo.mkdir(parents=True)
    run(["git", "init", "--quiet", "--initial-branch=main", str(repo)])
    git_dir = repo / ".git"
    seed(git_dir, args.seed_commits)  # then one gc, so packs exist beside the loose objects the churn adds
    git(git_dir, "gc", "--quiet")
    stop_file = base / "stop"
    pid = os.fork()
    if pid == 0:
        churn(git_dir, stop_file, args.gc_every, args.blob_kib)
        os._exit(0)
    results = []
    try:
        time.sleep(1)
        for number in range(1, args.rounds + 1):
            row = archive_and_restore(source, "scratch-repo", base / f"round-{number:03d}", args.via)
            emit(["stress", "scratch-repo", number, *row])
            results.append(row)
            bad = row[0] != 0 or row[4] != 0
            if not (args.keep or bad):
                shutil.rmtree(base / f"round-{number:03d}", ignore_errors=True)
            elif bad:
                shutil.rmtree(base / f"round-{number:03d}" / "restore", ignore_errors=True)
    finally:
        stop_file.touch()
        os.waitpid(pid, 0)
    final = git(git_dir, "fsck", "--full", "--no-dangling", "--no-progress")
    print(f"source repository after the run: fsck rc={final.returncode}, {ref_count(git_dir)} refs, {git(git_dir, 'rev-list', '--count', 'main').stdout.strip()} commits on main", file=sys.stderr)
    return results


def seed(git_dir, commits):
    """Give the scratch repository `commits` commits of 16 KiB each before the churn starts."""
    env = dict(os.environ, GIT_DIR=str(git_dir), GIT_AUTHOR_NAME="probe", GIT_AUTHOR_EMAIL="probe@example.invalid", GIT_COMMITTER_NAME="probe", GIT_COMMITTER_EMAIL="probe@example.invalid")
    parent = ""
    for count in range(commits):
        blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], input=os.urandom(16384), capture_output=True, check=True, env=env).stdout.decode().strip()  # nosec B603 B607
        tree = subprocess.run(["git", "mktree"], input=f"100644 blob {blob}\tseed-{count % 50}.bin\n".encode(), capture_output=True, check=True, env=env).stdout.decode().strip()  # nosec B603 B607
        commit = subprocess.run(["git", "commit-tree", tree, *(["-p", parent] if parent else []), "-m", f"seed {count}"], capture_output=True, text=True, check=True, env=env).stdout.strip()  # nosec B603 B607
        subprocess.run(["git", "update-ref", "refs/heads/main", commit], check=True, env=env)  # nosec B603 B607
        parent = commit


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="scratch directory (under the repo's tmp/)")
    parser.add_argument("--via", choices=("tar", "ordered", "bundle"), default="tar", help="what is archived: the .git directory as tar walks it, the same members in ordered_members' order, or `git bundle create --all`")
    parser.add_argument("--keep", action="store_true", help="keep every archive and restored copy")
    sub = parser.add_subparsers(dest="mode", required=True)
    live = sub.add_parser("live")
    live.add_argument("repos", nargs="+")
    stress = sub.add_parser("stress")
    stress.add_argument("--rounds", type=int, default=40)
    stress.add_argument("--seed-commits", type=int, default=300)
    stress.add_argument("--gc-every", type=int, default=40, help="the churn runs `git gc --prune=now` every N commits; 0 for never")
    stress.add_argument("--blob-kib", type=int, default=8, help="the churn's blobs are 1 to 4 times this many KiB")
    args = parser.parse_args()
    args.out = args.out.resolve()
    if any(part in ("tmp", "var") for part in args.out.parts[:2]):
        parser.error("--out must be under a repo's tmp/, never the system temp directory")
    args.out.mkdir(parents=True, exist_ok=True)
    emit(["mode", "name", "round", "build_rc", "seconds", "bytes", "stderr", "fsck_rc", "refs_src", "refs_restored", "note"])
    results = mode_live(args) if args.mode == "live" else mode_stress(args)
    build_fail = sum(1 for row in results if row[0] != 0)
    fsck_fail = sum(1 for row in results if row[4] != 0)
    silent = sum(1 for row in results if row[0] == 0 and row[4] != 0)
    print(f"{args.mode} via {args.via}: {len(results)} archive(s); build rc != 0: {build_fail}; fsck rc != 0: {fsck_fail}; build rc 0 but fsck rc != 0: {silent}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
