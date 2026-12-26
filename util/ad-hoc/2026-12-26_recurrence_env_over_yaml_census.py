"""Census for juniper-recurrence's env-over-YAML flip: which launches set a JUNIPER_RECURRENCE_* variable and the same experiment-YAML service: key, and whether the values differ.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-26
Status: ad-hoc -- investigation (the juniper-recurrence env-over-YAML precedence flip)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-26_JUNIPER-RECURRENCE_ENV-OVER-YAML-PRECEDENCE-CENSUS.md; juniper-recurrence#282

What it reports
---------------
1. Every experiment YAML tracked on ``origin/main`` of each named repo that carries a ``schema_version`` and a
   ``service:`` mapping, with its ``service:`` values. YAMLs whose ``service:`` block holds cascor-only keys
   (``auto_start``) are cascor configs, which juniper-recurrence would refuse, and are left out.
2. Every recorded run directory under ``~/.local/state/juniper-experiments``: the recurrence leg's
   ``env/launch.env`` against the staged ``config/experiment.yaml``, key by key. A run whose env and YAML set
   the same key to different values is one whose effective settings change under the new order.

Usage
-----
    python3 util/ad-hoc/2026-12-26_recurrence_env_over_yaml_census.py <repo> [<repo> ...]

Needs PyYAML. Reads only; writes nothing.
"""

from __future__ import annotations

import collections
import glob
import os
import subprocess
import sys
from pathlib import Path

import yaml

RUN_ROOT = os.path.expanduser("~/.local/state/juniper-experiments")
PREFIX = "JUNIPER_RECURRENCE_"


def tracked_service_blocks(repo: str) -> collections.Counter:
    """Count distinct (path-or-cells, service block) pairs across the repo's tracked experiment YAMLs."""
    files = subprocess.run(["git", "-C", repo, "ls-tree", "-r", "--name-only", "origin/main"], capture_output=True, text=True, check=True).stdout.split()
    found: collections.Counter = collections.Counter()
    for path in files:
        if not path.endswith((".yaml", ".yml")) or path.startswith("tmp/"):
            continue
        blob = subprocess.run(["git", "-C", repo, "show", f"origin/main:{path}"], capture_output=True, text=True, check=False).stdout
        if "service:" not in blob:
            continue
        try:
            data = yaml.safe_load(blob)
        except yaml.YAMLError:
            continue
        if not (isinstance(data, dict) and "schema_version" in data and isinstance(data.get("service"), dict)):
            continue
        if "auto_start" in data["service"]:
            continue
        where = "<study cells>" if "/cells/" in path else path
        found[f"{os.path.basename(repo)} {where}: {data['service']}"] += 1
    return found


def parse(field: str, raw: str):
    """Parse an env value the way pydantic would for the fields the launcher sets."""
    if field in ("metrics_enabled", "rate_limit_enabled"):
        return raw.lower() in ("true", "1", "yes", "on")
    if field == "juniper_data_timeout_seconds":
        return float(raw)
    return raw


def recorded_runs() -> tuple[collections.Counter, list]:
    stats: collections.Counter = collections.Counter()
    differing = []
    for env_file in sorted(glob.glob(f"{RUN_ROOT}/*/env/launch.env")):
        run = os.path.dirname(os.path.dirname(env_file))
        parts = Path(env_file).read_text(encoding="utf-8").split("# juniper-recurrence", 1)
        if len(parts) < 2:
            continue
        env = dict(line.split("=", 1) for line in parts[1].splitlines() if line.startswith(PREFIX) and "=" in line)
        if not env.get(f"{PREFIX}CONFIG_FILE"):
            stats["recurrence launch, no YAML"] += 1
            continue
        try:
            service = (yaml.safe_load(Path(run, "config", "experiment.yaml").read_text(encoding="utf-8")) or {}).get("service") or {}
        except OSError:
            stats["recurrence launch, staged YAML missing"] += 1
            continue
        stats["recurrence launch with YAML"] += 1
        for key, raw in env.items():
            field = key[len(PREFIX) :].lower()
            if field == "config_file" or field not in service:
                continue
            stats[f"same key in env and YAML: {field}"] += 1
            if parse(field, raw) != service[field]:
                differing.append((run, field, raw, service[field]))
    return stats, differing


def main(repos: list[str]) -> int:
    print("== tracked experiment YAMLs with a recurrence service: block")
    for repo in repos:
        for line, count in tracked_service_blocks(repo).items():
            print(f"{count:4d}  {line}")
    stats, differing = recorded_runs()
    print(f"\n== recorded runs under {RUN_ROOT}")
    for key, value in stats.items():
        print(f"{value:4d}  {key}")
    print(f"\ndiffering env/YAML values: {len(differing)}")
    for row in differing:
        print("  ", row)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
