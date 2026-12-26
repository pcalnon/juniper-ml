#!/usr/bin/env python3
"""Create juniper-orchestrator's two standard rulesets, copied from juniper-ml's.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-26
Status:      ad-hoc, single use (phase O7 step 2)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§9.15)

Usage:       python3 util/ad-hoc/2026-12-26_orch_repo_rulesets.py [--apply]

Reads juniper-ml's live rulesets and builds juniper-orchestrator's from them. `juniper-orchestrator-rules` keeps
juniper-ml-rules' conditions, rules and bypass actors, with two changes: its required checks become the contexts
juniper-orchestrator's own workflows publish, and the juniper-release-train app is not a bypass actor (GitHub
refuses an app not installed on the repository). `juniper-no-direct-push` is copied as is. Without --apply it
prints both bodies. A ruleset of that name already present is left alone, so a second run changes nothing.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

SOURCE, TARGET = "pcalnon/juniper-ml", "pcalnon/juniper-orchestrator"
CHECKS = ["Quality Gate", "Pre-commit", "Tests (Python 3.12)", "Tests (Python 3.13)", "Tests (Python 3.14)", "Analyze (python)", "Guard PR base branch"]
ACTIONS_APP = 15368  # GitHub Actions, as juniper-ml's contexts name it


def gh(*args: str, body: dict | None = None) -> object:
    out = subprocess.run(["gh", "api", *args, *(["--input", "-"] if body is not None else [])], input=json.dumps(body) if body is not None else None, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.exit(f"gh api {' '.join(args)}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def bodies() -> list[dict]:
    rulesets = {r["name"]: gh(f"repos/{SOURCE}/rulesets/{r['id']}") for r in gh(f"repos/{SOURCE}/rulesets")}
    made = []
    for name, new_name in (("juniper-ml-rules", "juniper-orchestrator-rules"), ("juniper-no-direct-push", "juniper-no-direct-push")):
        src = rulesets[name]
        rules = []
        for rule in src["rules"]:
            if rule["type"] == "required_status_checks":
                rule = {**rule, "parameters": {**rule["parameters"], "required_status_checks": [{"context": c, "integration_id": ACTIONS_APP} for c in CHECKS]}}
            rules.append(rule)
        # GitHub refuses an Integration actor whose app is not installed on the repository (422: "must be part of the
        # ruleset source or owner organization"). juniper-ml's is juniper-release-train, which merges release pull
        # requests; juniper-orchestrator publishes nothing, so it is left out rather than installed.
        actors = [a for a in src.get("bypass_actors", []) if a["actor_type"] != "Integration"]
        made.append({"name": new_name, "target": src["target"], "enforcement": src["enforcement"], "conditions": src["conditions"], "bypass_actors": actors, "rules": rules})
    return made


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    present = {r["name"] for r in gh(f"repos/{TARGET}/rulesets")}
    for body in bodies():
        if body["name"] in present:
            print(f"{body['name']}: already present, left alone")
        elif args.apply:
            made = gh("-X", "POST", f"repos/{TARGET}/rulesets", body=body)
            print(f"{body['name']}: created, id {made['id']}")
        else:
            print(json.dumps(body, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
