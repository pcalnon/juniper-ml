#!/usr/bin/env python3
"""Fail when a pin in the live CI lockfile is lower than it is on the base commit.

Project: juniper-ml
Sub-Project: CI tooling (lockfile pins)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-29
Status: permanent utility
Related: .pre-commit-config.yaml (lockfile-pin-downgrade hook); util/lockfile_snapshot_check.py;
         util/dependabot_snapshot_alert_dismiss.py; tests/test_lockfile_pin_downgrade_check.py;
         docs/REFERENCE.md § Lockfile Update

Why this exists
---------------
A Dependabot security update for ``/conf`` sets every requirements file there to the lowest
patched version of the package an alert names. The alerts sit on the timestamped snapshots
(``.github/dependabot.yml``'s ``exclude-paths`` does not apply to security updates), so the same
PR also rewrites the live ``conf/requirements_ci.txt``, whose pin is usually newer. juniper-ml#3062
(2026-12-24) merged that way and moved ``pip`` from 26.3.1 down to 26.2; CI ran on the older pip
until the weekly refresh (#3181). juniper-ml#3184 would have done it again.
``util/lockfile_snapshot_check.py`` stops the snapshot edits; this check stops the downgrade.

What it checks
--------------
Every ``name==version`` pin in ``conf/requirements_ci.txt`` in the working tree is compared with the
same package's pin in that file on the base commit. A lower version (PEP 440 order) fails. A pin
that is added, removed, raised or unchanged passes, as does a file the base commit does not have.

The base commit is ``--base``, else ``$PRE_COMMIT_FROM_REF`` (set by ``pre-commit run --from-ref``,
which is how ci.yml's Pre-commit job runs on a pull request), else ``HEAD`` (a local commit).

Waiver
------
An intended downgrade (a yanked release, a rollback) is declared with a commit trailer on a commit
in ``<base>..HEAD``, naming each package::

    Allow-Pin-Downgrade: pip, PyYAML

``*`` waives nothing. A local commit has no message yet when the hook runs: skip the hook there
(``SKIP=lockfile-pin-downgrade git commit``) and write the trailer, which CI reads.

Usage
-----
    python3 util/lockfile_pin_downgrade_check.py [--root DIR] [--base REF]

Exit codes: 0 no pin is lower (or each lower pin is waived); 1 an unwaived pin is lower;
2 usage or git error, or a version that is not PEP 440.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version

LOCKFILE = "conf/requirements_ci.txt"
WAIVER_TRAILER = "Allow-Pin-Downgrade"

_PIN = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*==\s*([^\s;#]+)")
_WAIVER = re.compile(rf"^\s*{WAIVER_TRAILER}:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)


class CheckError(RuntimeError):
    pass


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def parse_pins(text: str, where: str) -> dict[str, tuple[str, Version]]:
    """Map each pinned package's canonical name to (name as written, version)."""
    pins: dict[str, tuple[str, Version]] = {}
    for line in text.splitlines():
        match = _PIN.match(line)
        if not match:
            continue
        name, raw = match.groups()
        try:
            pins[canonicalize_name(name)] = (name, Version(raw))
        except InvalidVersion as exc:
            raise CheckError(f"{where}: {name}=={raw} is not a PEP 440 version") from exc
    return pins


def base_text(root: Path, base: str) -> str | None:
    """The lockfile's content on ``base``, or None when ``base`` does not have the file."""
    if _git(root, "cat-file", "-e", f"{base}^{{commit}}").returncode != 0:
        raise CheckError(f"base commit {base!r} is not in this clone")
    cp = _git(root, "show", f"{base}:{LOCKFILE}")
    return cp.stdout if cp.returncode == 0 else None


def waived_packages(root: Path, base: str) -> set[str]:
    cp = _git(root, "log", "--no-show-signature", "--format=%B", f"{base}..HEAD")
    if cp.returncode != 0:
        raise CheckError(f"git log {base}..HEAD failed: {cp.stderr.strip()}")
    names = {part.strip() for value in _WAIVER.findall(cp.stdout) for part in value.split(",")}
    return {canonicalize_name(n) for n in names if n and n != "*"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="repository root (default: this checkout)")
    parser.add_argument("--base", default=os.environ.get("PRE_COMMIT_FROM_REF") or "HEAD", help="commit to compare against (default: $PRE_COMMIT_FROM_REF, else HEAD)")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    live = root / LOCKFILE
    if not live.is_file():
        print(f"OK: {LOCKFILE} does not exist; nothing to compare.")
        return 0
    try:
        old_text = base_text(root, args.base)
        if old_text is None:
            print(f"OK: {LOCKFILE} is not in {args.base}; nothing to compare.")
            return 0
        old = parse_pins(old_text, f"{args.base}:{LOCKFILE}")
        new = parse_pins(live.read_text(encoding="utf-8"), LOCKFILE)
        lowered = sorted(key for key in old.keys() & new.keys() if new[key][1] < old[key][1])
        waived = waived_packages(root, args.base) if lowered else set()
    except CheckError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    failed = [key for key in lowered if key not in waived]
    for key in lowered:
        verdict = f"WAIVED ({WAIVER_TRAILER})" if key in waived else "LOWERED"
        print(f"{verdict}: {new[key][0]} {old[key][1]} -> {new[key][1]} in {LOCKFILE} (base {args.base})")
    if failed:
        print(
            f"A pin in {LOCKFILE} may only move up. A Dependabot security update for /conf lowers it to the lowest patched version "
            "(juniper-ml#3062, #3184): close that PR, or restore the pin. "
            f"For an intended downgrade, name each package in a `{WAIVER_TRAILER}: <package>` commit trailer.",
            file=sys.stderr,
        )
        return 1
    print(f"OK: no pin in {LOCKFILE} is lower than in {args.base}" + (f" ({len(lowered)} waived)." if lowered else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
