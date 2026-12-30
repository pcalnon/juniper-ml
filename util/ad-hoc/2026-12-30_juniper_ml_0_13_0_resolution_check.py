#!/usr/bin/env python3
"""What a fresh install of each juniper-ml extra resolves: the published 0.12.1 against a checkout's pins.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc -- one-off (the juniper-ml 0.13.0 release proposal)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-30_juniper_ml_0_12_1_resolution_check.py (the 0.12.1 measurement; this is that script
         with 0.12.1 as the published side);
         notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md section 3.1 (release 9)

Why this exists
---------------
juniper-ml 0.13.0 publishes one cap that ``main`` widened after 0.12.1: ``juniper-recurrence<0.12.0`` in
``[recurrence]``, admitting juniper-recurrence 0.11.0. On the day of the cut PyPI also gained juniper-canopy 0.12.0,
juniper-data 0.19.0, juniper-cascor 0.17.1, juniper-cascor-worker 0.10.0, juniper-observability 0.5.1 and
juniper-service-core 0.9.1, which the published 0.12.1 already admits. The release notes say what a fresh install of
each extra resolves before and after. This measures it: for each extra it runs
``pip install --dry-run --ignore-installed --report`` once for ``juniper-ml[<extra>]==0.12.1`` from PyPI and once
for ``<checkout>[<extra>]``, and prints every ``juniper-*`` distribution the two resolutions hold, marking the ones
that differ. Nothing is installed. pip's cache and the reports go under ``<outdir>``.

Usage
-----
    python3 util/ad-hoc/2026-12-30_juniper_ml_0_13_0_resolution_check.py <checkout> <outdir> [--python PY] [--extra E ...]

Exit status: 0 every resolution succeeded; 1 one or more failed (its pip output is under ``<outdir>``).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

_PUBLISHED = "0.12.1"
_EXTRAS = ["doc-tools", "tools", "recurrence", "clients", "worker", "servers", "all"]


def _resolve(python: str, requirement: str, report: Path, log: Path, cache: Path) -> dict[str, str] | None:
    cmd = [python, "-m", "pip", "install", "--dry-run", "--ignore-installed", "--quiet", "--index-url", "https://pypi.org/simple", "--cache-dir", str(cache), "--report", str(report), requirement]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    log.write_text(done.stdout + done.stderr, encoding="utf-8")
    if done.returncode != 0:
        return None
    installs = json.loads(report.read_text(encoding="utf-8"))["install"]
    found = {item["metadata"]["name"].lower().replace("_", "-"): item["metadata"]["version"] for item in installs}
    return {name: version for name, version in found.items() if name.startswith("juniper-")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checkout", type=Path, help="juniper-ml checkout whose pyproject.toml holds the new pins")
    ap.add_argument("outdir", type=Path, help="where the reports, pip logs and pip cache go")
    ap.add_argument("--python", default=sys.executable, help="interpreter whose pip resolves (default: this one)")
    ap.add_argument("--extra", action="append", help=f"extra to resolve (repeatable; default: {' '.join(_EXTRAS)})")
    args = ap.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    cache = args.outdir / "pip-cache"
    version = subprocess.run([args.python, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], capture_output=True, text=True, check=True).stdout.strip()
    print(f"python {version}; published juniper-ml=={_PUBLISHED} against {args.checkout}")
    failed = 0
    for extra in args.extra or _EXTRAS:
        sides = {}
        for side, requirement in (("published", f"juniper-ml[{extra}]=={_PUBLISHED}"), ("checkout", f"{args.checkout.resolve()}[{extra}]")):
            stem = args.outdir / f"{extra}.{side}"
            sides[side] = _resolve(args.python, requirement, stem.with_suffix(f".{side}.report.json"), stem.with_suffix(f".{side}.pip.log"), cache)
        print(f"\n[{extra}]")
        if sides["published"] is None or sides["checkout"] is None:
            failed += 1
            print(f"  RESOLUTION FAILED: published={'ok' if sides['published'] is not None else 'FAILED'} checkout={'ok' if sides['checkout'] is not None else 'FAILED'}")
            continue
        for name in sorted(set(sides["published"]) | set(sides["checkout"])):
            if name == "juniper-ml":
                continue
            old, new = sides["published"].get(name, "-"), sides["checkout"].get(name, "-")
            print(f"  {name:32s} {old:10s} {new:10s} {'CHANGED' if old != new else ''}".rstrip())
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
