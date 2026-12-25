#!/usr/bin/env python3
"""
Verify the PUBLISHED juniper-cascor-model: PyPI = TestPyPI, and the wheel each index serves passes cascor#814's cases.

Project: juniper-ml
Sub-Project: ad-hoc tooling (cascor#814 logging arc)
Author: Paul Calnon
Created: 2026-12-25
Status: ad-hoc -- one-off (post-publication check of juniper-cascor-model 0.1.1)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: cascor#814; notes/releases/RELEASE_NOTES_juniper-cascor-model_v0.1.1.md (juniper-ml#3112);
         notes/JUNIPER_2026-12-24_JUNIPER-ECOSYSTEM_LOGGING-REQUIREMENTS.md (LR-33, LR-40, LR-42, LR-72, LR-73)

Why this exists
---------------
LR-72: a logging fix counts as delivered when the artifact consumers install carries it. For each index (PyPI and
TestPyPI) this script checks that the version's JSON lists one wheel and one sdist whose sha256 match what the index
states and that the two indexes serve the same files, then installs that index's wheel into a throwaway venv under
``--work`` (system site-packages for torch, ``--no-deps --ignore-installed`` so a same-version copy in the base env
cannot shadow it) and runs juniper-cascor's ``juniper-cascor-model/tests/test_logger_level_814.py`` as a script with
``JUNIPER_CASCOR_MODEL_TEST_WHEEL=1``: every case prints the ``__file__`` it imported and requires the venv's
site-packages. It also points ``JUNIPER_CASCOR_LOG_DIR`` at a read-only directory and requires ``Logger.info`` to
return, the record to reach stdout, and exactly one stderr notice (LR-42).

``--version 0.1.0`` is the control: the integrity checks pass, and on each index the #814 cases fail
(``set_level('ERROR')`` does not stop ``info()``) and the notice check fails (0.1.0 drops the file silently; its
"neither raises" check passes). Measured 2026-12-25: exit 1, exactly those 4 failed checks.
``--version 0.1.1`` (PyPI 2026-12-25, publish run 51701219411): exit 0, 0 of 21 checks failed.

    python3 -I util/ad-hoc/2026-12-25_verify_juniper_cascor_model_0_1_1_published.py --version 0.1.1 \\
        --python /opt/miniforge3/envs/JuniperCascor1/bin/python --cascor ../juniper-cascor
    python3 -I util/ad-hoc/2026-12-25_verify_juniper_cascor_model_0_1_1_published.py --version 0.1.0 ...   # control: exit 1

Exit status: 0 when every check passes, 1 when any check fails, and 2 on anything else.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess  # nosec B404
import sys
import urllib.request
from pathlib import Path

INDEXES = {"pypi": ("https://pypi.org", "https://pypi.org/simple/"), "testpypi": ("https://test.pypi.org", "https://test.pypi.org/simple/")}
NOTICE = "juniper-cascor: cannot write log file"
RO_CHILD = """
import log_config.logger.logger as m
from log_config.logger.logger import Logger
print("LOGGER_FILE", m.__file__)
Logger.set_level("INFO")
Logger.info("ro-record-1")
Logger.info("ro-record-2")
print("RETURNED")
"""

failures: list[str] = []


def check(ok: bool, what: str) -> None:
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


def files_of(base: str, version: str) -> dict[str, str]:
    with urllib.request.urlopen(f"{base}/pypi/juniper-cascor-model/{version}/json", timeout=60) as resp:  # nosec B310
        data = json.load(resp)
    out = {}
    for item in data["urls"]:
        with urllib.request.urlopen(item["url"], timeout=120) as resp:  # nosec B310
            digest = hashlib.sha256(resp.read()).hexdigest()
        check(digest == item["digests"]["sha256"], f"{base}: {item['filename']} matches its stated sha256")
        out[item["filename"]] = digest
    kinds = sorted(item["packagetype"] for item in data["urls"])
    check(kinds == ["bdist_wheel", "sdist"], f"{base}: one wheel and one sdist ({kinds})")
    return out


def verify_install(index: str, version: str, python: str, cascor: Path, work: Path) -> None:
    venv = work / f"venv-{index}-{version}"
    shutil.rmtree(venv, ignore_errors=True)
    subprocess.run([python, "-m", "venv", "--system-site-packages", str(venv)], check=True)  # nosec B603
    vpy = str(venv / "bin" / "python")
    simple = INDEXES[index][1]
    subprocess.run([vpy, "-m", "pip", "install", "-q", "--no-deps", "--ignore-installed", "--no-cache-dir", "--index-url", simple, f"juniper-cascor-model=={version}"], check=True)  # nosec B603
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "JUNIPER_CASCOR_LOG_DIR", "CASCOR_LOG_LEVEL")}
    env["JUNIPER_CASCOR_MODEL_TEST_WHEEL"] = "1"
    test = cascor / "juniper-cascor-model" / "tests" / "test_logger_level_814.py"
    proc = subprocess.run([vpy, str(test)], env=env, capture_output=True, text=True, timeout=900, check=False)  # nosec B603
    print(proc.stdout.strip())
    check(proc.returncode == 0 and proc.stdout.count("PASS ") == 3, f"{index} {version}: the #814 cases pass against the installed wheel" + ("" if proc.returncode == 0 else f" ({proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else proc.returncode})"))

    ro = work / f"ro-{index}-{version}"
    ro.mkdir(parents=True, exist_ok=True)
    ro.chmod(0o555)
    try:
        renv = {**env, "JUNIPER_CASCOR_LOG_DIR": str(ro), "JUNIPER_CASCOR_LOG_LEVEL": "INFO"}
        proc = subprocess.run([vpy, "-c", RO_CHILD], env=renv, cwd=work, capture_output=True, text=True, timeout=300, check=False)  # nosec B603
    finally:
        ro.chmod(0o755)
    logger_file = next((line.split(" ", 1)[1] for line in proc.stdout.splitlines() if line.startswith("LOGGER_FILE ")), "")
    print("  read-only probe imported", logger_file)
    check(logger_file.startswith(str(venv)), f"{index} {version}: the read-only probe imported the venv's wheel")
    check(proc.returncode == 0 and "RETURNED" in proc.stdout and "ro-record-2" in proc.stdout, f"{index} {version}: a read-only log directory neither raises nor loses the console record")
    check(proc.stderr.count(NOTICE) == 1, f"{index} {version}: exactly one stderr notice ({proc.stderr.count(NOTICE)})")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--version", default="0.1.1")
    parser.add_argument("--python", required=True, help="an interpreter that has torch, numpy and PyYAML")
    parser.add_argument("--cascor", type=Path, required=True, help="a juniper-cascor checkout with juniper-cascor-model/tests/test_logger_level_814.py")
    parser.add_argument("--work", type=Path, default=Path(__file__).resolve().parents[2] / "tmp" / "verify-cascor-model")
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)

    published = {index: files_of(base, args.version) for index, (base, _simple) in INDEXES.items()}
    check(published["pypi"] == published["testpypi"], "PyPI and TestPyPI serve the same files")
    for index in INDEXES:
        verify_install(index, args.version, args.python, args.cascor.resolve(), args.work.resolve())

    print(f"\n{len(failures)} failed check(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
