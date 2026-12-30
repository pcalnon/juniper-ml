#!/usr/bin/env python3
"""Dismiss the open Dependabot alerts raised on timestamped lockfile snapshots.

Project: juniper-ml
Sub-Project: CI tooling (lockfile snapshots)
Author: Paul Calnon (authored via Amp)
Created: 2026-12-29
Status: permanent utility
Related: .github/workflows/dependabot-snapshot-alerts.yml (the daily run); util/lockfile_snapshot_check.py
         (SNAPSHOT_PATHSPECS, the one definition of a snapshot); util/lockfile_pin_downgrade_check.py;
         tests/test_dependabot_snapshot_alert_dismiss.py; docs/REFERENCE.md § Lockfile Update

Why this exists
---------------
``conf/requirements_ci_<stamp>.txt`` records a past CI environment and nothing installs from it, but
GitHub's dependency graph reads it as a requirements file. When an advisory covers a version an old
snapshot pins, Dependabot raises an alert on the snapshot, and its security update then opens a PR
that rewrites every snapshot and lowers the live ``conf/requirements_ci.txt`` pin to the lowest
patched version (juniper-ml#3062, #3184). ``exclude-paths`` in ``.github/dependabot.yml`` stops
version updates only (dependabot/dependabot-core#14408), and an auto-triage rule matches one exact
manifest path, so it cannot cover a snapshot added next week. Dismissing the alerts is what stops
Dependabot raising the PR again.

What it does
------------
Lists the repository's open Dependabot alerts with ``gh api`` and selects those whose manifest path
matches ``lockfile_snapshot_check.SNAPSHOT_PATHSPECS``. An alert on ``conf/requirements_ci.txt``, or
on any other manifest, is never selected. Without ``--apply`` it prints what it would dismiss. With
``--apply`` it dismisses each selected alert as ``not_used``.

``gh`` needs a token that may write Dependabot alerts. A workflow's ``GITHUB_TOKEN`` can only read
them (``vulnerability-alerts: read``), so the workflow mints a GitHub App installation token.

Usage
-----
    python3 util/dependabot_snapshot_alert_dismiss.py --repo OWNER/NAME [--apply]

``--repo`` defaults to ``$GITHUB_REPOSITORY``.

Exit codes: 0 done (nothing to dismiss included); 1 a dismissal failed; 2 usage error, or the alerts
could not be listed.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import subprocess
import sys

from lockfile_snapshot_check import SNAPSHOT_PATHSPECS

DISMISSED_REASON = "not_used"
# GitHub caps dismissed_comment at 280 characters.
DISMISSED_COMMENT = "Timestamped conf/*_ci_<stamp> files are immutable snapshots of past CI environments; nothing installs from them. Dismissed by util/dependabot_snapshot_alert_dismiss.py (docs/REFERENCE.md, Lockfile Update)."
_LIST_JQ = ".[] | {number, manifest_path: .dependency.manifest_path, package: .dependency.package.name, ghsa: .security_advisory.ghsa_id} | @json"


def is_snapshot(manifest_path: str) -> bool:
    return any(fnmatch.fnmatchcase(manifest_path, pattern) for pattern in SNAPSHOT_PATHSPECS)


def _gh(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["gh", "api", *args], capture_output=True, text=True)


def open_alerts(repo: str) -> list[dict]:
    cp = _gh("--paginate", f"repos/{repo}/dependabot/alerts?state=open&per_page=100", "--jq", _LIST_JQ)
    if cp.returncode != 0:
        raise RuntimeError(f"listing Dependabot alerts for {repo} failed: {cp.stderr.strip() or cp.stdout.strip()}")
    return [json.loads(line) for line in cp.stdout.splitlines() if line.strip()]


def dismiss(repo: str, number: int) -> str | None:
    """Dismiss one alert; return the error text when GitHub refuses."""
    cp = _gh("-X", "PATCH", f"repos/{repo}/dependabot/alerts/{number}", "-f", "state=dismissed", "-f", f"dismissed_reason={DISMISSED_REASON}", "-f", f"dismissed_comment={DISMISSED_COMMENT}", "--silent")
    return None if cp.returncode == 0 else (cp.stderr.strip() or cp.stdout.strip() or f"gh exited {cp.returncode}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY"), help="OWNER/NAME (default: $GITHUB_REPOSITORY)")
    parser.add_argument("--apply", action="store_true", help="dismiss the selected alerts (default: only list them)")
    args = parser.parse_args(argv)
    if not args.repo:
        parser.error("--repo is required when $GITHUB_REPOSITORY is not set")

    try:
        alerts = open_alerts(args.repo)
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    selected = [a for a in alerts if is_snapshot(a["manifest_path"])]
    failures = 0
    for alert in selected:
        label = f"#{alert['number']} {alert['manifest_path']} ({alert['package']}, {alert['ghsa']})"
        if not args.apply:
            print(f"WOULD DISMISS: {label}")
            continue
        error = dismiss(args.repo, alert["number"])
        if error is None:
            print(f"DISMISSED: {label}")
        else:
            failures += 1
            print(f"FAILED: {label}: {error}", file=sys.stderr)

    print(f"{len(alerts)} open alert(s): {len(selected)} on lockfile snapshots, {len(alerts) - len(selected)} on other manifests left open.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
