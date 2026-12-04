#!/usr/bin/env python3
"""Where does Ubuntu's backport of the uutils mkdir fix stand? A read-only Launchpad digest.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (evidence for the uutils mkdir race report, sections 1 and 5)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-ECOSYSTEM_UUTILS-MKDIR-RACE-REPORT.md, Launchpad bug 2171333,
         uutils/coreutils#13970 and commit bf423f3

An SRU bug's task status alone misleads: on LP #2171333 the Ubuntu task reads "Fix Committed", set by the upstream
maintainer when the fix was released upstream, while nothing had been uploaded for 26.04. Re-check what actually
moves a fix to users before acting on the report:

    python3 util/ad-hoc/2026-12-03_launchpad_rust_coreutils_sru_probe.py [--bug 2171333] [--series resolute]
            [--package rust-coreutils] [--compare stonking]

Prints the bug's tasks, nominations, tags and activity; the series' upload queue for the package (New, Unapproved,
Accepted; the newest Done); and the versions each series publishes. A backport has reached users only when a newer
version is Published in the series' -updates pocket. Anonymous GETs against api.launchpad.net only; nothing is
written anywhere.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from typing import Any

API = "https://api.launchpad.net/1.0"
QUEUE_STATES = ("New", "Unapproved", "Accepted", "Done")


def get(url: str) -> Any:
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "launchpad-readonly-probe/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:  # nosec B310 -- a fixed https API base
        return json.load(response)


def entries(url: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    next_url: str | None = url
    while next_url:
        page = get(next_url)
        rows.extend(page.get("entries", []))
        next_url = page.get("next_collection_link")
    return rows


def query(base: str, **params: str) -> str:
    return f"{base}?{urllib.parse.urlencode(params)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--bug", type=int, default=2171333)
    parser.add_argument("--series", default="resolute", help="the stable series the backport targets (26.04 = resolute)")
    parser.add_argument("--package", default="rust-coreutils")
    parser.add_argument("--compare", default="stonking", help="a later series to list beside it (26.10 = stonking)")
    args = parser.parse_args(argv)

    bug = get(f"{API}/bugs/{args.bug}")
    print(f"LP #{args.bug}: {bug['title']}")
    for key in ("date_created", "date_last_updated", "message_count", "tags", "security_related", "heat", "users_affected_count"):
        print(f"  {key}: {bug.get(key)}")
    print("tasks:")
    for task in entries(f"{API}/bugs/{args.bug}/bug_tasks"):
        print(f"  {task['bug_target_name']}: {task['status']} (importance {task['importance']}; fix committed {task.get('date_fix_committed')}; fix released {task.get('date_fix_released')})")
    nominations = get(f"{API}/bugs/{args.bug}?ws.op=getNominations")
    print(f"series nominations: {len(nominations.get('entries', [])) if isinstance(nominations, dict) else nominations}")
    print("activity:")
    for act in entries(f"{API}/bugs/{args.bug}/activity"):
        print(f"  {act['datechanged'][:19]}Z {act.get('whatchanged')}: {str(act.get('oldvalue'))[:50]} -> {str(act.get('newvalue'))[:70]}")
    print("attachments:")
    for attachment in entries(f"{API}/bugs/{args.bug}/attachments"):
        print(f"  {attachment.get('title')} ({attachment.get('type')})")

    print(f"{args.series} upload queue for {args.package}:")
    for state in QUEUE_STATES:
        rows = entries(query(f"{API}/ubuntu/{args.series}", **{"ws.op": "getPackageUploads", "name": args.package, "exact_match": "true", "status": state}))
        shown = rows[:1] if state == "Done" else rows
        detail = "".join(f"; {row.get('date_created', '')[:10]} {row.get('pocket')} {row.get('display_version')}" for row in shown)
        print(f"  {state}: {len(rows)}{detail}")

    for series in (args.series, args.compare):
        rows = entries(query(f"{API}/ubuntu/+archive/primary", **{"ws.op": "getPublishedSources", "source_name": args.package, "exact_match": "true", "distro_series": f"{API}/ubuntu/{series}", "status": "Published"}))
        for row in rows:
            print(f"published {series} {row['pocket']}: {row['source_package_version']} (since {str(row.get('date_published'))[:10]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
