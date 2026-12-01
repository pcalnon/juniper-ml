#!/usr/bin/env python3
"""
Census the workflow shapes the run_tests 0.10.1 fixes touch, in exported repo trees, before and after the change.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon (authored via Claude Code)
Created: 2026-11-29
Status: ad-hoc -- the run_tests engine 0.10.1 fixes (juniper_ci_tools.run_tests; reports/2026-11-29_run-tests-engine-gap-survey/findings.txt)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-11-26_run_tests_engine_equivalence.py (the --list / --dry-run comparison this explains);
         util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_export_tree.py (exports the trees)

Why: the equivalence comparison shows WHAT changed in a converted repo's --list and --dry-run; this says WHERE each
fix can reach, so every difference (and every absence of one) has a workflow line behind it. For each tree given,
it reads ``.github/workflows/*.yml`` / ``*.yaml`` with PyYAML and prints, per job and step:

- G1: a ``run:`` holding ``|| VAR=$?`` (the initialised rc-capture);
- G2: a ``pytest`` argument that is a directory inside a package (an ``__init__.py`` beside it and above it);
- G4: an ``actions/checkout`` step with a ``path:`` (and its ``repository:``, if any);
- G5a: a ``pip install`` line that still holds ``$`` once the env: blocks are applied (checked by text: any ``$``);
- G9: a ``pip install -r`` / ``--requirement``;
- G10: every ``juniper-ci-tools`` requirement, with its range;
- G11: a ``pip install`` of a local path with extras whose pyproject names the package itself in one of them;
- G12: a job whose ``if:`` tests ``github.event_name`` only against events outside pull_request and push.

It reads the files only: nothing runs, nothing is written. Usage::

    python3 util/ad-hoc/2026-11-29_run_tests_engine_0_10_1_census.py tmp/exp/juniper-ml tmp/exp/juniper-recurrence ...
"""

from __future__ import annotations

import re
import shlex
import sys
import tomllib
from pathlib import Path

import yaml

EVENT = re.compile(r"github\.event_name\s*==\s*'([A-Za-z_]+)'")
GATING = {"pull_request", "push"}
CI_TOOLS = re.compile(r"juniper[-_.]ci[-_.]tools\s*([<>=!~][^\"'\s]*)?", re.I)
PIP = re.compile(r"\bpip3?\s+install\b")


def norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def logical(script: str) -> list[str]:
    """A run: block's lines with backslash continuations joined, as the engine reads them."""
    lines: list[str] = []
    parts: list[str] = []
    for raw in script.splitlines():
        text = raw.strip()
        if text.endswith("\\") and not text.endswith("\\\\"):
            parts.append(text[:-1].strip())
            continue
        parts.append(text)
        lines.append(" ".join(part for part in parts if part))
        parts = []
    if parts:
        lines.append(" ".join(part for part in parts if part))
    return lines


def self_extras(package_dir: Path, extras: list[str]) -> list[str]:
    """The self-references (``name[...]``) in the named extras of a package's pyproject.toml."""
    try:
        project = tomllib.loads((package_dir / "pyproject.toml").read_text(encoding="utf-8")).get("project") or {}
    except (OSError, tomllib.TOMLDecodeError):
        return []
    name = norm(str(project.get("name") or ""))
    found = []
    for extra in extras:
        for item in (project.get("optional-dependencies") or {}).get(extra) or []:
            head = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", str(item))
            if head and norm(head.group(1)) == name:
                found.append(f"[{extra}] = {item}")
    return found


def census(tree: Path) -> list[str]:
    out: list[str] = []
    workflows = sorted([*(tree / ".github" / "workflows").glob("*.yml"), *(tree / ".github" / "workflows").glob("*.yaml")])
    for path in workflows:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            out.append(f"{path.name}: unreadable ({exc})")
            continue
        jobs = (data or {}).get("jobs") if isinstance(data, dict) else None
        if not isinstance(jobs, dict):
            continue
        for job_id, job in jobs.items():
            if not isinstance(job, dict):
                continue
            where_job = f"{path.name} > {job_id}"
            condition = str(job.get("if") or "")
            events = set(EVENT.findall(condition))
            if events and not events & GATING and "!=" not in condition:
                out.append(f"G12  {where_job}: if: {condition}")
            default_dir = str(((job.get("defaults") or {}).get("run") or {}).get("working-directory") or "")
            for step in job.get("steps") or []:
                if not isinstance(step, dict):
                    continue
                title = str(step.get("name") or "(unnamed step)")
                where = f"{where_job} > {title}"
                uses = str(step.get("uses") or "")
                if uses.startswith("actions/checkout") and isinstance(step.get("with"), dict) and step["with"].get("path"):
                    out.append(f"G4   {where}: path: {step['with'].get('path')} repository: {step['with'].get('repository') or '(this repo)'}")
                run = str(step.get("run") or "")
                if not run:
                    continue
                cwd = tree / str(step.get("working-directory") or default_dir)
                for text in logical(run):
                    if re.search(r"\|\|\s*[A-Za-z_]\w*=\$\?", text):
                        out.append(f"G1   {where}: {text}")
                    if PIP.search(text):
                        if "$" in text.split("#", 1)[0]:
                            out.append(f"G5a  {where}: {text}")
                        if re.search(r"(?:^|\s)(?:-r|--requirement)(?:\s|=)", text):
                            out.append(f"G9   {where}: {text}")
                        for match in CI_TOOLS.finditer(text):
                            out.append(f"G10  {where}: juniper-ci-tools{match.group(1) or ' (no range)'}")
                        try:
                            words = shlex.split(text, comments=True)
                        except ValueError:
                            words = text.split()
                        for spec in words:
                            match = re.fullmatch(r"(\.|\.?/?[A-Za-z0-9_./-]*)\[([^\]]+)\]", spec)
                            if not match or not (match.group(1).startswith(".") or "/" in match.group(1)):
                                continue
                            target = (cwd / (match.group(1) or ".")).resolve()
                            refs = self_extras(target, [extra.strip() for extra in match.group(2).split(",")])
                            if refs:
                                out.append(f"G11  {where}: installs {spec}, and {target.name}'s pyproject has {'; '.join(refs)}")
                    if re.search(r"(?:^|\s)(?:python3?\s+-m\s+)?pytest(?:\s|$)", text):
                        for word in text.split():
                            if word.startswith("-") or "/" not in word:
                                continue
                            directory = (cwd / word.strip("'\"")).resolve()
                            if directory.is_dir() and (directory / "__init__.py").is_file() and (directory.parent / "__init__.py").is_file():
                                out.append(f"G2   {where}: pytest names {word}, a package inside the package {directory.parent.name}")
    return out


def main() -> int:
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for arg in sys.argv[1:]:
        tree = Path(arg)
        lines = census(tree)
        print(f"=== {tree.name}: {len(lines)} line(s)")
        for line in lines:
            print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
