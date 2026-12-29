#!/usr/bin/env python3
"""Apply the Overtoad's rulings of 2026-12-27 on juniper-ml's tmp/: delete list A, prune one archive, move the kept ones.

Project:     juniper-ml
Sub-Project: ad-hoc tooling
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, one-off
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-26_backup-excludes-followups-tmp-hygiene.md (items 1, 2);
             util/ad-hoc/2026-12-27_tmp_inventory.py (the measurement the rulings were made on);
             notes/JUNIPER_2026-10-26_JUNIPER-ECOSYSTEM_REPO-TMP-DIRECTORY-CONVENTION.md (the retention rule)

The Overtoad ruled on 2026-12-27 (Amp thread T-01a2b90b-3d03-7524-837b-d13eaec51d0b): "Approve list A, prune the 11-30
archive, delete the scratchpad, move kept archives to Juniper/backups". Each step below is one line of those rulings.
Without --execute a step only writes its target list.

Steps (--step, repeatable; a step never runs unless named):

  a-terraform   terraform-primer: each `cold-init/.terraform` and `plugin-cache` directory, and the Ubuntu cloud image:
                what the entry's README calls re-downloadable. The other 35 `.terraform` directories hold only links
                into the cache and a modules.json, and stay as the record of which runs used the cache. The files
                removed are listed first, with sizes, in <record-dir>/terraform-primer-removed-files.tsv.
  a-p12-venvs   worktree-cleanup-2026-11-03-p12: each virtual environment (the directory holding pyvenv.cfg above a
                site-packages), or the site-packages alone where there is no pyvenv.cfg.
  a-ollama      ollama/0.40.22/ollama-linux-amd64.tar.zst.
  a-bytecode    site-packages and __pycache__ directories in five named entries.
  a-snapshots   top-level cascor-test-snapshots-<8 random> directories older than --min-age-days, here and in
                --cascor-tmp.
  a-tempfiles   top-level tempfile and mktemp leftovers older than --min-age-days, by exact name pattern.
  gitdirs       (no deletion) classify each git directory of the 2026-11-30 archive: OK when every ref tip and HEAD is a
                commit GitHub holds, or when nothing was ever committed (files were staged; they are still in the working
                tree); KEEP otherwise, and when git cannot read the directory. Writes the two lists the next step reads.
  r2-archive    worktree-archive-2026-11-30: venvs, node_modules and caches, and the git directories `gitdirs` called OK.
  r3-scratchpad claude-1000/s/311394752138/scratchpad.
  r4-move       rename each kept archive to --archive-home and leave a relative symlink at its old path.

Every step refuses a target that is not under the tmp/ it was given, is a symbolic link where a directory is expected,
or that a live process holds (cwd, argument or open file at or under it; /proc). Deletions never follow a link.
Each run appends its targets to <record-dir>/applied.tsv; a pruned entry also gets PRUNED_2026-12-27.tsv at its root.

Scope (the counting-script ruling of 2026-10-26): the named tmp/ directories alone; the citation search of a-tempfiles
reads --cite-root with each tmp/ excluded.

Usage: python3 util/ad-hoc/2026-12-27_tmp_cleanup_apply.py --tmp-dir REPO/tmp --record-dir DIR --step NAME [--execute]
"""

import argparse
import collections
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import time

STAMP = "2026-12-27"
PRUNED_NAME = f"PRUNED_{STAMP}.tsv"
ARCHIVE = "worktree-archive-2026-11-30"
BYTECODE_ENTRIES = ("graceful-meandering-hoare-p044-sim", "lmu-followups-20261204", "run-tests-conversions--twinkly-bubbling-gem", "worktree-archive-2026-11-23", "worktree-archive")
ARCHIVE_REGENERABLE = frozenset({"site-packages", "node_modules", "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".trunk", ".terraform", "plugin-cache"})
SNAPSHOT = re.compile(r"^cascor-test-snapshots-[A-Za-z0-9_]{8}$")
TEMPFILES = tuple(
    re.compile(pattern)
    for pattern in (
        r"^tmp[a-z0-9_]{8}$",
        r"^agents-md-date-[a-z0-9_]{8}$",
        r"^port-race-repro\.[A-Za-z0-9]{6,10}$",
        r"^uv-setuptools-[0-9a-f]{16}\.lock$",
        r"^tmp\.[A-Za-z0-9]{10}$",
        r"^tmp_[a-z0-9_]{6,10}\.json$",
        r"^lp-rc-[A-Za-z0-9_]{6,10}\.json$",
        r"^pymp-[a-z0-9_]{8}$",
    )
)
KEPT_ARCHIVES = re.compile(r"^(worktree-archive(-\d{4}-\d{2}-\d{2})?|worktree-cleanup-\d{4}-\d{2}-\d{2}(-[a-z0-9-]+)?|orchestrator-arc-archive|terraform-primer|2026-10-30-trio-stop|lmu-followups-20261204|r5-handoff-20261203|factcheck-handoff-2438-20261104|review2-handoff-launcher-20261104|prompt-validator-2026-11-04-handoff|handoff-audit-20261104-launcher)$")


def find_named(root: pathlib.Path, names: frozenset[str], also=None, skip=None) -> list[pathlib.Path]:
    """Directories under root whose name is in names (or that `also` accepts), outermost only.

    Links are not entered, and neither is a directory `skip` accepts.
    """
    found = []
    for current, dirs, _files in os.walk(root, followlinks=False):
        keep = []
        for name in dirs:
            path = pathlib.Path(current, name)
            if path.is_symlink():
                continue
            if name in names or (also and also(path)):
                found.append(path)
            elif not (skip and skip(path)):
                keep.append(name)
        dirs[:] = keep
    return sorted(found)


def is_git_dir(path: pathlib.Path) -> bool:
    return (path.name == ".git" or path.name.endswith(".git")) and (path / "HEAD").is_file() and (path / "objects").is_dir()


def live_paths(tmp_dirs: list[pathlib.Path]) -> dict[str, set[str]]:
    """Each path under one of tmp_dirs that a live process names (cwd, argument, open file) -> its "pid:comm" holders."""
    roots = [str(tmp_dir) + os.sep for tmp_dir in tmp_dirs]
    held: dict[str, set[str]] = collections.defaultdict(set)
    for proc in pathlib.Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name) == os.getpid():
            continue
        paths: list[str] = []
        comm = "?"
        try:
            paths.extend(arg for arg in (proc / "cmdline").read_bytes().decode(errors="replace").split("\0") if arg)
            comm = (proc / "comm").read_text().strip()
            paths.append(os.readlink(proc / "cwd"))
            paths.extend(os.readlink(fd) for fd in (proc / "fd").iterdir())
        except OSError:  # gone, or another user's: keep what was readable
            pass
        for path in paths:
            for root in roots:
                start = path.find(root)
                if start >= 0:
                    held[re.split(r"[\s:=,]", path[start:], maxsplit=1)[0].rstrip("/")].add(f"{proc.name}:{comm}")
    return held


def holders_of(target: pathlib.Path, held: dict[str, set[str]]) -> set[str]:
    text = str(target)
    return {holder for path, holders in held.items() if path == text or path.startswith(text + os.sep) for holder in holders}


def cited_names(names: list[str], roots: list[pathlib.Path]) -> set[str]:
    """The names that some file under the citation roots contains, each root's tmp/ excluded."""
    if not names or not roots:
        return set()
    done = subprocess.run(["rg", "--no-messages", "--fixed-strings", "--only-matching", "--no-filename", "--no-line-number", "--file", "-", "--glob", "!tmp/", "--", *map(str, roots)], input="\n".join(names), capture_output=True, text=True, check=False)
    return set(done.stdout.split()) & set(names)


def git_out(git_dir: pathlib.Path, *args: str) -> list[str]:
    done = subprocess.run(["git", f"--git-dir={git_dir}", *args], capture_output=True, text=True, check=False, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    return done.stdout.split() if done.returncode == 0 else []


def github_shas(juniper_root: pathlib.Path, extra_urls: set[str], log) -> set[str]:
    """Every commit GitHub holds for the Juniper repositories, as far as one host can list them.

    Per primary checkout: all commits reachable from its remote-tracking refs, plus every ref `git ls-remote origin`
    lists (branch and tag tips, and each pull request's head, which outlives its deleted branch). Per other remote
    URL: the refs `git ls-remote URL` lists.
    """
    known: set[str] = set()
    for git_dir in sorted(juniper_root.glob("juniper-*/.git")):
        if not git_dir.is_dir():
            continue
        reachable = git_out(git_dir, "rev-list", "--remotes")
        listed = [word for word in git_out(git_dir, "ls-remote", "origin") if re.fullmatch(r"[0-9a-f]{40}", word)]
        log(f"  {git_dir.parent.name}: {len(reachable)} commits under remote-tracking refs, {len(listed)} refs on origin")
        known.update(reachable, listed)
    for url in sorted(extra_urls):
        try:
            done = subprocess.run(["git", "ls-remote", url], capture_output=True, text=True, check=False, timeout=120, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
            listed = [word for word in done.stdout.split() if re.fullmatch(r"[0-9a-f]{40}", word)]
        except subprocess.TimeoutExpired:
            listed = []
        log(f"  {url}: {len(listed)} refs")
        known.update(listed)
    return known


def classify_gitdirs(archive: pathlib.Path, juniper_root: pathlib.Path, record_dir: pathlib.Path, log) -> None:
    git_dirs = find_named(archive, frozenset(), also=is_git_dir)
    tips: dict[pathlib.Path, set[str]] = {}
    unreadable: set[pathlib.Path] = set()
    urls: set[str] = set()
    for git_dir in git_dirs:
        tips[git_dir] = set(git_out(git_dir, "for-each-ref", "--format=%(objectname)")) | set(git_out(git_dir, "rev-parse", "--verify", "--quiet", "HEAD^{commit}"))
        if subprocess.run(["git", f"--git-dir={git_dir}", "for-each-ref"], capture_output=True, check=False).returncode != 0:
            unreadable.add(git_dir)  # git cannot read it, so "no tips" would prove nothing
        for url in git_out(git_dir, "config", "--get-all", "remote.origin.url"):
            if re.match(r"^(https://|git@|ssh://)", url) and "pcalnon/juniper" not in url:
                urls.add(url)
    log(f"{len(git_dirs)} git directories; {len(urls)} remote URLs outside the Juniper repositories")
    known = github_shas(juniper_root, urls, log)
    ok, keep = [], []
    for git_dir in git_dirs:
        unknown = tips[git_dir] - known
        (keep if unknown or git_dir in unreadable else ok).append((git_dir, len(tips[git_dir]), len(unknown)))
    for name, rows in (("gitdirs-ok.tsv", ok), ("gitdirs-keep.tsv", keep)):
        with (record_dir / name).open("w") as handle:
            handle.writelines(f"{git_dir}\t{count}\t{unknown}\n" for git_dir, count, unknown in rows)
    log(f"OK (every tip on GitHub, or nothing committed): {len(ok)}, {sum(1 for row in ok if not row[1])} of them with no commit; KEEP (a tip GitHub does not list, or git cannot read it): {len(keep)}")


def remove(path: pathlib.Path) -> None:
    def retry(function, failed, _error):  # a read-only directory: open it and try once more
        os.chmod(os.path.dirname(failed), stat.S_IRWXU)
        if not os.path.islink(failed):
            os.chmod(failed, stat.S_IRWXU)
        function(failed)

    if path.is_symlink() or not path.is_dir():
        path.unlink()
    else:
        shutil.rmtree(path, onexc=retry)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tmp-dir", type=pathlib.Path, required=True)
    parser.add_argument("--record-dir", type=pathlib.Path, required=True)
    parser.add_argument("--step", action="append", required=True, choices=["a-terraform", "a-p12-venvs", "a-ollama", "a-bytecode", "a-snapshots", "a-tempfiles", "gitdirs", "r2-archive", "r3-scratchpad", "r4-move"])
    parser.add_argument("--cascor-tmp", type=pathlib.Path, help="juniper-cascor's tmp/, for a-snapshots")
    parser.add_argument("--archive-home", type=pathlib.Path, help="the directory r4-move renames the kept archives into")
    parser.add_argument("--cite-root", type=pathlib.Path, action="append", default=[])
    parser.add_argument("--min-age-days", type=float, default=2.0)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    tmp_dir: pathlib.Path = args.tmp_dir.resolve()
    if tmp_dir.name != "tmp" or not tmp_dir.is_dir():
        parser.error(f"--tmp-dir must be a directory named tmp: {tmp_dir}")
    cascor_tmp = args.cascor_tmp.resolve() if args.cascor_tmp else None
    if cascor_tmp and cascor_tmp.name != "tmp":
        parser.error(f"--cascor-tmp must be a directory named tmp: {cascor_tmp}")
    allowed = [tmp_dir] + ([cascor_tmp] if cascor_tmp else [])
    record_dir: pathlib.Path = args.record_dir.resolve()
    record_dir.mkdir(parents=True, exist_ok=True)
    cutoff = time.time() - args.min_age_days * 86400

    def log(message: str) -> None:
        print(message, flush=True)

    def old_top_level(root: pathlib.Path, patterns) -> list[pathlib.Path]:
        return sorted(pathlib.Path(entry.path) for entry in os.scandir(root) if any(pattern.match(entry.name) for pattern in patterns) and not entry.is_symlink() and entry.stat(follow_symlinks=False).st_mtime < cutoff)

    for step in args.step:
        targets: list[pathlib.Path] = []
        pruned_entries: dict[pathlib.Path, list[pathlib.Path]] = collections.defaultdict(list)
        if step == "gitdirs":
            classify_gitdirs(tmp_dir / ARCHIVE, tmp_dir.parent.parent, record_dir, log)
            continue
        if step == "a-terraform":
            entry = tmp_dir / "terraform-primer"
            targets = [path for path in find_named(entry, frozenset({".terraform", "plugin-cache"})) if path.name == "plugin-cache" or path.parent.name == "cold-init"]
            targets.append(entry / "images" / "ubuntu-26.04-server-cloudimg-amd64.img")
            with (record_dir / "terraform-primer-removed-files.tsv").open("w") as handle:
                for target in targets:
                    for current, _dirs, files in os.walk(target) if target.is_dir() else [(str(target.parent), [], [target.name])]:
                        for name in files:
                            path = pathlib.Path(current, name)
                            handle.write(f"{path.lstat().st_size}\t{path.relative_to(entry)}\n")
            pruned_entries[entry] = targets
        elif step == "a-p12-venvs":
            entry = tmp_dir / "worktree-cleanup-2026-11-03-p12"
            for site in find_named(entry, frozenset({"site-packages"})):
                venv = next((parent for parent in list(site.parents)[:4] if (parent / "pyvenv.cfg").is_file() and entry in parent.parents), None)
                targets.append(venv or site)
            targets = sorted(set(targets))
            pruned_entries[entry] = targets
        elif step == "a-ollama":
            targets = [tmp_dir / "ollama" / "0.40.22" / "ollama-linux-amd64.tar.zst"]
        elif step == "a-bytecode":
            for name in BYTECODE_ENTRIES:
                if (tmp_dir / name).is_symlink() or not (tmp_dir / name).is_dir():
                    log(f"{step}: no directory {name}")
                    continue
                pruned_entries[tmp_dir / name] = find_named(tmp_dir / name, frozenset({"site-packages", "__pycache__"}))
                targets.extend(pruned_entries[tmp_dir / name])
        elif step == "a-snapshots":
            for root in allowed:
                targets.extend(path for path in old_top_level(root, (SNAPSHOT,)) if path.is_dir())
        elif step == "a-tempfiles":
            candidates = old_top_level(tmp_dir, TEMPFILES)
            cited = cited_names([path.name for path in candidates], args.cite_root)
            log(f"a-tempfiles: {len(candidates)} candidates, {len(cited)} named by a document and held back: {sorted(cited)[:10]}")
            targets = [path for path in candidates if path.name not in cited]
        elif step == "r2-archive":
            entry = tmp_dir / ARCHIVE
            ok_file = record_dir / "gitdirs-ok.tsv"
            ok_git = {pathlib.Path(line.split("\t")[0]) for line in ok_file.read_text().splitlines()} if ok_file.is_file() else set()
            targets = find_named(entry, ARCHIVE_REGENERABLE, also=lambda path, ok_git=ok_git: path in ok_git and is_git_dir(path), skip=is_git_dir)
            pruned_entries[entry] = targets
        elif step == "r3-scratchpad":
            targets = [tmp_dir / "claude-1000" / "s" / "311394752138" / "scratchpad"]
        elif step == "r4-move":
            if not args.archive_home:
                parser.error("r4-move needs --archive-home")
            targets = sorted(pathlib.Path(entry.path) for entry in os.scandir(tmp_dir) if KEPT_ARCHIVES.match(entry.name) and entry.is_dir(follow_symlinks=False))

        held = live_paths(allowed)
        applied, refused = [], []
        for target in targets:
            reason = ""
            if not any(root in target.parents for root in allowed) or target.parent.resolve() != target.parent:
                reason = "not under the tmp/ given, or reached through a link"
            elif not os.path.lexists(target):
                reason = "missing"
            elif target.is_symlink():
                reason = "is a symbolic link"
            elif holders_of(target, held):
                reason = "held by " + " ".join(sorted(holders_of(target, held)))
            (refused if reason else applied).append((target, reason))
        with (record_dir / "applied.tsv").open("a") as handle:
            for target, reason in applied + refused:
                handle.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')}\t{step}\t{'execute' if args.execute else 'dry-run'}\t{'REFUSED: ' + reason if reason else 'ok'}\t{target}\n")
        for target, reason in refused:
            log(f"{step}: REFUSED {target}: {reason}")
        log(f"{step}: {len(applied)} targets, {len(refused)} refused" + ("" if args.execute else " (dry run)"))
        if not args.execute:
            continue
        free_before = shutil.disk_usage(tmp_dir).free
        if step == "r4-move":
            home: pathlib.Path = args.archive_home.resolve()
            home.mkdir(parents=True, exist_ok=True)
            if os.stat(home).st_dev != os.stat(tmp_dir).st_dev:
                parser.error(f"--archive-home is on another filesystem, so a move would copy: {home}")
            for target, _reason in applied:
                destination = home / target.name
                if os.path.lexists(destination):
                    log(f"{step}: REFUSED {target}: {destination} exists")
                    continue
                os.rename(target, destination)
                os.symlink(os.path.relpath(destination, target.parent), target)
        else:
            for target, _reason in applied:
                remove(target)
            ok_targets = {target for target, _reason in applied}
            for entry, removed in pruned_entries.items():
                if not entry.is_dir() or not ok_targets.intersection(removed):
                    continue
                with (entry / PRUNED_NAME).open("a") as handle:
                    handle.write(f"# Removed {STAMP} on the Overtoad's ruling of that day (step {step} of util/ad-hoc/2026-12-27_tmp_cleanup_apply.py).\n")
                    handle.writelines(f"{step}\t{path.relative_to(entry)}\n" for path in removed if path in ok_targets)
        log(f"{step}: done; {(shutil.disk_usage(tmp_dir).free - free_before) / 1073741824:.2f} GiB freed on the filesystem since the step began")
    return 0


if __name__ == "__main__":
    sys.exit(main())
