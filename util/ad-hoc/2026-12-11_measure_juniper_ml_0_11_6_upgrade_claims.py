#!/usr/bin/env python3
"""
Measure the juniper-ml 0.11.6 release notes' upgrade claims in two throwaway venvs, with pip's dry-run reports.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (post-publication measurement of juniper-ml 0.11.6's user-facing claims)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/releases/RELEASE_NOTES_v0.11.6.md (the claims; its Changed entry for the [recurrence] floors);
         util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py (the published-release verifier; a fresh
         install's resolution is checked there, not here);
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-at-pypi-gate-verify-next.md
         (remaining work item 2, its optional step)

Why this exists
---------------
The 0.11.6 notes make claims about environments that already hold something, which a fresh resolve cannot test:

* under 0.11.6, ``pip install -U "juniper-ml[recurrence]"`` (or ``[all]``) moves an environment that holds older
  releases to app 0.9.0 with model 0.8.0, and a ``[recurrence]``-only environment that holds juniper-service-core
  0.7.1 moves to 0.7.2 as well (app 0.9.0 floors ``>=0.7.2``);
* ``pip install -U juniper-ml`` alone leaves the recurrence packages where they are (a floor under an extra reaches
  only an install that names the extra);
* under 0.11.5's caps, ``pip install -U "juniper-ml[recurrence]"`` (or ``[all]``) moved an environment that holds
  app 0.9.0 back to 0.8.1, with model 0.6.0;
* ``pip check`` does not check a requirement under an extra.

Two venvs are seeded with real installs, then probed with ``pip install --dry-run --report`` (nothing moves):

* ``older``: ``juniper-ml[recurrence]==0.11.5`` and ``juniper-service-core==0.7.1`` (app 0.8.1, model 0.6.0);
* ``newer-app``: ``juniper-ml==0.11.5`` (no extra) with app 0.9.0 and model 0.8.0 installed beside it.

Each probe states which packages its install list must carry, at which version, and which it must not carry (a
package missing from a dry run's install list stays where it is). The ``older`` venv's ``==0.11.5`` probe is the
control for the service-core claim: under 0.11.5 nothing moves.

pip is this interpreter's own (``python3 -m pip --python <venv>``), so the measurement names the pip version it
used. The venvs live in a temporary directory under ``TMPDIR`` (the repo's tmp/) and are removed on exit unless
``--keep``; every report, ``pip list`` and ``pip check`` output goes to ``--out``.

    python3 -I util/ad-hoc/2026-12-11_measure_juniper_ml_0_11_6_upgrade_claims.py --out <dir>

Exit status: 0 when every expectation holds, 1 when one does not, 2 when a seed install or a probe cannot run.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess  # nosec B404 - runs fixed argv lists against this interpreter's pip, never a shell
import sys
import tempfile
from pathlib import Path

PIP = [sys.executable, "-m", "pip"]
QUIET = ["--disable-pip-version-check", "--no-cache-dir", "--resume-retries", "10"]
RECURRENCE = ("juniper-recurrence", "juniper-recurrence-model", "juniper-recurrence-client")
#: name -> (seed requirements, the versions the seed must hold, [(probe, pip install args, must carry, must not carry)])
SCENARIOS: dict[str, tuple[list[str], dict[str, str], list[tuple[str, list[str], dict[str, str], tuple[str, ...]]]]] = {
    "older": (
        ["juniper-ml[recurrence]==0.11.5", "juniper-service-core==0.7.1"],
        {"juniper-ml": "0.11.5", "juniper-recurrence": "0.8.1", "juniper-recurrence-model": "0.6.0", "juniper-service-core": "0.7.1"},
        [
            ("upgrade-recurrence", ["-U", "juniper-ml[recurrence]"], {"juniper-ml": "0.11.6", "juniper-recurrence": "0.9.0", "juniper-recurrence-model": "0.8.0", "juniper-service-core": "0.7.2"}, ()),
            ("upgrade-all", ["-U", "juniper-ml[all]"], {"juniper-ml": "0.11.6", "juniper-recurrence": "0.9.0", "juniper-recurrence-model": "0.8.0", "juniper-service-core": "0.7.2"}, ()),
            ("upgrade-bare", ["-U", "juniper-ml"], {"juniper-ml": "0.11.6"}, (*RECURRENCE, "juniper-service-core")),
            ("control-0.11.5-recurrence", ["-U", "juniper-ml[recurrence]==0.11.5"], {}, ("juniper-ml", *RECURRENCE, "juniper-service-core")),
        ],
    ),
    "newer-app": (
        ["juniper-ml==0.11.5", "juniper-recurrence==0.9.0", "juniper-recurrence-model==0.8.0"],
        {"juniper-ml": "0.11.5", "juniper-recurrence": "0.9.0", "juniper-recurrence-model": "0.8.0"},
        [
            ("0.11.5-recurrence", ["-U", "juniper-ml[recurrence]==0.11.5"], {"juniper-recurrence": "0.8.1", "juniper-recurrence-model": "0.6.0"}, ("juniper-ml",)),
            ("0.11.5-all", ["-U", "juniper-ml[all]==0.11.5"], {"juniper-recurrence": "0.8.1", "juniper-recurrence-model": "0.6.0"}, ("juniper-ml",)),
            ("upgrade-recurrence", ["-U", "juniper-ml[recurrence]"], {"juniper-ml": "0.11.6"}, ("juniper-recurrence", "juniper-recurrence-model")),
        ],
    ),
}
FAILS: list[str] = []


def check(ok: bool, message: str) -> None:
    print(f"{'PASS' if ok else 'FAIL'}: {message}", flush=True)
    if not ok:
        FAILS.append(message)


def refuse(message: str) -> None:
    print(f"REFUSED: {message}", flush=True)
    sys.exit(2)


def run(argv: list[str], log: Path) -> subprocess.CompletedProcess:
    proc = subprocess.run(argv, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    log.write_text(f"$ {' '.join(argv)}\n--- exit {proc.returncode}\n--- stdout\n{proc.stdout}\n--- stderr\n{proc.stderr}", encoding="utf-8")
    return proc


def canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def installed(python: Path, out: Path, tag: str) -> dict[str, str]:
    proc = run(PIP + ["--python", str(python), "list", "--format", "json", *QUIET[:1]], out / f"{tag}_pip_list.log")
    if proc.returncode != 0:
        refuse(f"pip list in {tag} failed; see {out / f'{tag}_pip_list.log'}")
    (out / f"{tag}_pip_list.json").write_text(proc.stdout, encoding="utf-8")
    return {canonical(item["name"]): item["version"] for item in json.loads(proc.stdout)}


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").strip().splitlines()[0], epilog="See the module docstring for the claims and the scenarios.")
    ap.add_argument("--out", required=True, type=Path, help="directory for the reports and logs (created)")
    ap.add_argument("--keep", action="store_true", help="keep the venvs (their path is printed)")
    args = ap.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)
    pip_version = subprocess.run(PIP + ["--version"], capture_output=True, text=True, check=False).stdout.strip()  # nosec B603 - fixed argv
    print(f"pip: {pip_version}\npython: {sys.version.split()[0]}", flush=True)
    (out / "pip_version.txt").write_text(pip_version + "\n", encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="ml-0-11-6-upgrade-claims-", delete=not args.keep) as tmp:  # under TMPDIR, the repo's tmp/
        for name, (seed, seed_expect, probes) in SCENARIOS.items():
            venv = Path(tmp) / name
            print(f"== {name}: seeding {seed} into {venv}", flush=True)
            if run([sys.executable, "-m", "venv", "--without-pip", str(venv)], out / f"{name}_venv.log").returncode != 0:
                refuse(f"cannot create the {name} venv; see {out / f'{name}_venv.log'}")
            python = venv / "bin" / "python"
            if run(PIP + ["--python", str(python), "install", "--quiet", *QUIET, *seed], out / f"{name}_seed.log").returncode != 0:
                refuse(f"the {name} seed install failed; see {out / f'{name}_seed.log'}")
            held = installed(python, out, f"{name}_seed")
            for pkg, want in seed_expect.items():
                check(held.get(pkg) == want, f"[{name}] the seed holds {pkg} {held.get(pkg, 'absent')} (want {want})")
            if name == "newer-app":
                proc = run(PIP + ["--python", str(python), "check", *QUIET[:1]], out / f"{name}_pip_check.log")
                check(proc.returncode == 0, f"[{name}] pip check passes although juniper-ml 0.11.5's [recurrence] caps juniper-recurrence <0.9.0 and 0.9.0 is installed (exit {proc.returncode}: {proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else proc.stderr.strip()[:200]})")
            for probe, install_args, carry, not_carry in probes:
                report = out / f"{name}_{probe}_report.json"
                proc = run(PIP + ["--python", str(python), "install", "--dry-run", "--quiet", *QUIET, "--report", str(report), *install_args], out / f"{name}_{probe}.log")
                if proc.returncode != 0:
                    refuse(f"[{name}] probe {probe} failed; see {out / f'{name}_{probe}.log'}")
                plan = {canonical(item["metadata"]["name"]): item["metadata"]["version"] for item in json.loads(report.read_text(encoding="utf-8"))["install"]}
                moves = ", ".join(f"{pkg} {held.get(pkg, 'absent')} -> {plan[pkg]}" for pkg in sorted(plan) if pkg.startswith("juniper-")) or "no juniper-* package"
                print(f"  [{name}] pip install {' '.join(install_args)} --dry-run: {len(plan)} to install; {moves}", flush=True)
                for pkg, want in carry.items():
                    check(plan.get(pkg) == want, f"[{name}] {probe}: the plan installs {pkg} {plan.get(pkg, '(nothing)')} (want {want})")
                for pkg in not_carry:
                    check(pkg not in plan, f"[{name}] {probe}: {pkg} stays at {held.get(pkg, 'absent')}" if pkg not in plan else f"[{name}] {probe}: the plan moves {pkg} {held.get(pkg, 'absent')} -> {plan[pkg]}")
        if args.keep:
            print(f"venvs kept under {tmp}", flush=True)

    print(f"{'PASS' if not FAILS else 'FAIL'}: {len(FAILS)} failed expectation(s)", flush=True)
    return 1 if FAILS else 0


if __name__ == "__main__":
    try:
        status = main()
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 - an unexpected error must not exit 1, which means a failed expectation
        print(f"ERROR: {type(exc).__name__}: {exc}")
        status = 2
    raise SystemExit(status)
