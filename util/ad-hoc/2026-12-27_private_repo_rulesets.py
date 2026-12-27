#!/usr/bin/env python3
"""Create the standard ruleset pair on the four private Juniper repos, copied from juniper-ml's.

Project:     juniper-ml
Sub-Project: ecosystem rulesets
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, single use (ruleset parity for the private repos)
Related:     notes/JUNIPER_2026-12-27_JUNIPER-ECOSYSTEM_RULESET-PARITY-ALL-14-REPOS.md

Usage:       python3 util/ad-hoc/2026-12-27_private_repo_rulesets.py [--repo NAME ...] [--apply]

Reads juniper-ml's live rulesets and builds each private repo's pair from them. Without --apply it prints the
bodies (the dry run) and changes nothing. A ruleset whose name a repo already has is left alone, so a second run
changes nothing.

`<repo>-rules` keeps juniper-ml-rules' conditions, rules and bypass actors, with these differences:

* `code_scanning` and `code_quality` are left out. Code scanning is not enabled on these repos (the code-scanning
  API answers 403 "Code scanning is not enabled for this repository", 2026-12-27), and the account is a user
  account, which cannot buy GitHub Code Security for a private repo. Either rule would wait forever on a result
  no tool uploads.
* `required_status_checks` names the contexts the repo's own workflows publish (CHECKS). A repo with no workflows
  gets no such rule: a required context nothing reports would block every merge.
* The juniper-release-train app is not a bypass actor. Its installation covers the 8 publishing repos only, and
  GitHub refuses an Integration actor whose app is not installed on the repository (422).

`juniper-no-direct-push` is copied as is.

Before anything else, each required context is checked against the check runs of the repo's most recently closed
pull request: a context GitHub Actions did not publish there stops the script.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys

OWNER, SOURCE = "pcalnon", "juniper-ml"
ACTIONS_APP = 15368  # GitHub Actions, as juniper-ml's contexts name it
DROPPED_RULES = {"code_scanning", "code_quality"}
NARROW = ["~DEFAULT_BRANCH"]

_PYTHONS = ("3.12", "3.13", "3.14")
CHECKS: dict[str, list[str]] = {
    # ci.yml and pr-base-branch-guard.yml. The Python 3.15 leg is informational (continue-on-error) and stays out.
    "juniper-harcot": [
        "Quality Gate",
        "Pre-commit",
        "Documentation Lints",
        *(f"Unit Tests + Coverage (Python {v})" for v in _PYTHONS),
        "Contract Tests (juniper-ml runner)",
        "Build Package",
        "Guard PR base branch",
    ],
    "juniper-cambium": [
        "Quality Gate",
        "Pre-commit",
        *(f"Unit Tests + Coverage ({target}, Python {v})" for target in ("model", "bench") for v in _PYTHONS),
        "Guard PR base branch",
    ],
    # No .github/workflows/ at all: no required_status_checks rule.
    "juniper-k8s": [],
    "juniper-slacker": [],
}


def gh(*args: str, body: dict | None = None) -> object:
    out = subprocess.run(["gh", "api", *args, *(["--input", "-"] if body is not None else [])], input=json.dumps(body) if body is not None else None, capture_output=True, text=True, check=False)
    if out.returncode != 0:
        sys.exit(f"gh api {' '.join(args)}: {out.stderr.strip()}")
    return json.loads(out.stdout) if out.stdout.strip() else None


def unpublished(repo: str, checks: list[str]) -> list[str]:
    """The contexts in `checks` that GitHub Actions did not publish on the repo's most recently closed pull request."""
    pulls = gh(f"repos/{OWNER}/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=1")
    if not pulls:
        return checks
    runs = gh(f"repos/{OWNER}/{repo}/commits/{pulls[0]['head']['sha']}/check-runs?per_page=100")["check_runs"]
    seen = {r["name"] for r in runs if r["app"]["id"] == ACTIONS_APP}
    return [c for c in checks if c not in seen]


def bodies(repo: str, source: dict[str, dict]) -> list[dict]:
    made = []
    for name, new_name in ((f"{SOURCE}-rules", f"{repo}-rules"), ("juniper-no-direct-push", "juniper-no-direct-push")):
        src = source[name]
        if src["conditions"]["ref_name"]["include"] != NARROW:
            sys.exit(f"{SOURCE}'s {name} is scoped {src['conditions']['ref_name']['include']}, not {NARROW}: refusing to copy it")
        rules = []
        for rule in src["rules"]:
            if new_name != name and rule["type"] in DROPPED_RULES:
                continue
            if rule["type"] == "required_status_checks":
                if not CHECKS[repo]:
                    continue
                rule = {**rule, "parameters": {**rule["parameters"], "required_status_checks": [{"context": c, "integration_id": ACTIONS_APP} for c in CHECKS[repo]]}}
            rules.append(rule)
        actors = [a for a in src.get("bypass_actors", []) if a["actor_type"] != "Integration"]
        made.append({"name": new_name, "target": src["target"], "enforcement": src["enforcement"], "conditions": src["conditions"], "bypass_actors": actors, "rules": rules})
    return made


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", action="append", choices=sorted(CHECKS), help="limit to this repo (repeatable; default: all four)")
    ap.add_argument("--apply", action="store_true", help="create the rulesets (default: print the bodies)")
    args = ap.parse_args()
    repos = args.repo or list(CHECKS)

    for repo in repos:
        if missing := unpublished(repo, CHECKS[repo]):
            sys.exit(f"{repo}: its most recently closed pull request did not publish {missing}; requiring them would block every merge")

    source = {r["name"]: gh(f"repos/{OWNER}/{SOURCE}/rulesets/{r['id']}") for r in gh(f"repos/{OWNER}/{SOURCE}/rulesets")}
    for repo in repos:
        present = {r["name"] for r in gh(f"repos/{OWNER}/{repo}/rulesets")}
        for body in bodies(repo, source):
            if body["name"] in present:
                print(f"{repo}: {body['name']} already present, left alone")
            elif args.apply:
                made = gh("-X", "POST", f"repos/{OWNER}/{repo}/rulesets", body=body)
                print(f"{repo}: {body['name']} created, id {made['id']}")
            else:
                print(f"# {repo}: POST repos/{OWNER}/{repo}/rulesets")
                print(json.dumps(body, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
