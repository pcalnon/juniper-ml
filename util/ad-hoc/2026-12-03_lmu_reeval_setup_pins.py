#!/usr/bin/env python3
"""
Build the LMU skill-study reevaluation arc's pins and verified inputs (run once): the two PyPI wheels hash-checked, the
model source unpacked as the pin, the installed app proven identical to its wheel, the study's binary archive extracted
and verified, both registries rehomed, the committed pins manifest, the setup record and a bit-exact smoke parity test.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: shared infrastructure, plan Parts 4.3 and 4.4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Parts 4.3, 4.4);
         notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md (B.1, B.6);
         reports/2026-12-01_lmu-equities-skill-study/README.md ("The binary archive", "Rehome");
         util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (the helper every later in-process run imports)

Steps (each recorded in reports/2026-12-03_lmu-skill-reevaluation/infra/setup_record.json):

 a. ``pip download --no-deps`` the PyPI wheels juniper-recurrence-model 0.6.0 and juniper-recurrence 0.8.1 into
    tmp/reeval/pins/wheels/; each wheel's sha256 against PyPI's JSON API and each member against the wheel's RECORD;
    the model package unpacked to tmp/reeval/pins/model/juniper_recurrence_model/ (the pin).
 b. Every file of the installed juniper_recurrence package (this interpreter's site-packages) against the 0.8.1 wheel,
    byte for byte.
 c. The pin against the primary juniper-recurrence checkout that the editable install maps (read only, no git
    command: its HEAD is read from its .git files). Supplementary, through the GitHub API (``gh api``, read only): the
    pin against tag juniper-recurrence-model-v0.6.0 and against the study's model commit, and the installed
    juniper-data-client against the study's commit (both commits from the study's environment.json).
 d. The study's binary archive: sha256 against binaries_manifest.json, its member listing, ``tar -xzmf`` into
    tmp/reeval/archive/ (``-m`` restarts juniper-data's 7-day trust of the SEC cache files, README), every member's
    size and sha256, then both registries rehomed with 2026-12-01_lmu_equities_rehome.py.
 e. reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json: written only when a to d passed.

 Then, each in a fresh interpreter (the helper must run before numpy loads):
 - the smoke parity test (``--smoke``) -> smoke_parity.json: two stored study cells re-run through the harness's own
   functions under the pins, on the sweep's fast path and on the model's own fit / predict, every fold r2 compared
   for exact equality with the stored value; and every module the primary checkout's model has and the pin lacks
   must be refused by the helper's import guard;
 - the helper's refusal checks, in the setup record: a model already imported, a pre-registration whose sha256
   differs, numpy loaded at another BLAS thread count, load_harness() before activate(), a primary-only module; and
   one matching pre-registration, which must be accepted.

Usage (from the checkout root):
    PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 \\
        /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B util/ad-hoc/2026-12-03_lmu_reeval_setup_pins.py
    ... --smoke              only the smoke parity test (needs the manifest; BLAS threads are set by the helper)
    ... --archive PATH       the binary archive, when it is not where binaries_manifest.json says

Exit codes: 0 every check passed; 1 a check failed (setup_record.json lists each); 2 misuse.
"""

from __future__ import annotations

import argparse
import ast
import base64
import csv
import difflib
import gzip
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
import platform
import subprocess  # nosec B404 -- fixed argv: pip, tar, gh and this interpreter
import sys
import sysconfig
import tarfile
import time
import traceback
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
HARNESS = REPO / "util" / "ad-hoc" / "2026-12-01_lmu_equities_harness.py"
REHOME = REPO / "util" / "ad-hoc" / "2026-12-01_lmu_equities_rehome.py"
STUDY = REPO / "reports" / "2026-12-01_lmu-equities-skill-study"
BINARIES = STUDY / "binaries_manifest.json"
OUT_DIR = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "infra"
MANIFEST = OUT_DIR / "pins_manifest.json"
SETUP_RECORD = OUT_DIR / "setup_record.json"
SMOKE = OUT_DIR / "smoke_parity.json"
REEVAL_TMP = REPO / "tmp" / "reeval"
WHEELS = REEVAL_TMP / "pins" / "wheels"
PIN_ROOT = REEVAL_TMP / "pins" / "model"
ARCHIVE_ROOT = REEVAL_TMP / "archive"
REHOMED = {"datasets": ARCHIVE_ROOT / "datasets.rehomed.json", "confirmation": ARCHIVE_ROOT / "datasets_confirmation.rehomed.json"}
COMMITTED_REGISTRIES = {"datasets": STUDY / "datasets.json", "confirmation": STUDY / "datasets_confirmation.json"}

#: (distribution, version, top-level package)
MODEL = ("juniper-recurrence-model", "0.6.0", "juniper_recurrence_model")
APP = ("juniper-recurrence", "0.8.1", "juniper_recurrence")
CORE = ("juniper-model-core", "juniper_model_core")
CLIENT = ("juniper-data-client", "juniper_data_client")
#: The app files the harness's route replica calls or replicates (study note A.3).
KEY_APP_FILES = ("juniper_recurrence/_folds.py", "juniper_recurrence/routers/crossval.py", "juniper_recurrence/_readout.py")
EXPECTED_ENV = "JuniperCascor1"
ARCHIVE_SHA256_PREFIX = "6448748aa37d525a"
MODEL_TAG = "juniper-recurrence-model-v0.6.0"
GH_RECURRENCE = "pcalnon/juniper-recurrence"
GH_DATA_CLIENT = "pcalnon/juniper-data-client"
PYPI_INDEX = "https://pypi.org/simple/"
PYPI_JSON = "https://pypi.org/pypi/{name}/{version}/json"
THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
SEC_CACHE_TRUST_DAYS = 7  # juniper-data's trust of a cached SEC shares file by its mtime (study README)
DIFF_CAP = 400
TAIL_LINES = 40

#: Every s1_ofat record's fingerprint carries blas_threads "1": the harness's default, one thread per sweep worker.
SMOKE_BLAS_THREADS = "1"
SMOKE_CELLS = (
    {
        "label": "carried configuration (c), the baseline: rff readout, ridge 1.0, 256 features, median gamma, d 16, theta auto",
        "results": "results/s1_ofat.jsonl.gz",
        "dataset": "megacap5_2017-2024_lb64",
        "cfg": {"readout": "rff", "ridge": 1.0, "rff_features": 256, "rff_gamma": "median", "d": 16, "theta": None},
    },
    {
        "label": "carried configuration (d), the linear readout: ridge gcv, d 16, theta auto",
        "results": "results/s1_ofat.jsonl.gz",
        "dataset": "sector5_2015-2022_lb64",
        "cfg": {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None},
    },
)


# --------------------------------------------------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------------------------------------------------


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def blob_sha1(data: bytes) -> str:
    """git's blob id of ``data`` (no git command needed)."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def rel(path: Path | str) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def display(arg: str) -> str:
    """A command-line argument for the record: a path inside the checkout becomes checkout-relative."""
    return rel(arg) if os.path.isabs(arg) and Path(arg).resolve().is_relative_to(REPO) else arg


def tail(text: str) -> list[str]:
    return text.splitlines()[-TAIL_LINES:]


def child_env(threads: str | None = None) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if threads:
        env.update(dict.fromkeys(THREAD_VARS, threads))
    return env


def run(cmd: list[str], *, timeout: int = 600, env: dict[str, str] | None = None) -> dict[str, Any]:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env or child_env(), check=False)  # nosec B603
    return {"command": [display(c) for c in cmd], "returncode": proc.returncode, "stdout_tail": tail(proc.stdout), "stderr_tail": tail(proc.stderr)}


def write_json(path: Path, doc: Any) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return sha256_file(path)


def dist_version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def package_files(root: Path, package: str) -> dict[str, Path]:
    """Every file of ``root/package`` (``__pycache__`` excluded), keyed by its POSIX path relative to ``root``."""
    out: dict[str, Path] = {}
    for dirpath, dirnames, filenames in os.walk(root / package):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(filenames):
            full = Path(dirpath) / name
            out[full.relative_to(root).as_posix()] = full
    return out


def package_dirs(root: Path, package: str) -> set[str]:
    out = set()
    for dirpath, dirnames, _files in os.walk(root / package):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        out.add(Path(dirpath).relative_to(root).as_posix())
    return out


def read_bytes(files: dict[str, Path]) -> dict[str, bytes]:
    return {name: path.read_bytes() for name, path in files.items()}


def editable_package_dir(package: str) -> tuple[Path, str] | None:
    """The source directory an editable install maps ``package`` to, read from setuptools' finder (never imported)."""
    purelib = Path(sysconfig.get_paths()["purelib"])
    for finder in sorted(purelib.glob("__editable___*_finder.py")):
        for node in ast.parse(finder.read_text(encoding="utf-8")).body:
            target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
            if isinstance(target, ast.Name) and target.id == "MAPPING" and getattr(node, "value", None) is not None:
                mapping = ast.literal_eval(node.value)
                if package in mapping:
                    return Path(mapping[package]), finder.name
    return None


def read_git_head(start: Path) -> dict[str, Any] | None:
    """The commit and branch of the checkout holding ``start``, read from its .git files: no git command runs."""
    checkout = next((d for d in (start, *start.parents) if (d / ".git").exists()), None)
    if checkout is None:
        return None
    gitdir = checkout / ".git"
    if gitdir.is_file():  # a linked worktree: "gitdir: <path>"
        gitdir = (checkout / gitdir.read_text(encoding="utf-8").partition(":")[2].strip()).resolve()
    common = gitdir
    if (gitdir / "commondir").is_file():
        common = (gitdir / (gitdir / "commondir").read_text(encoding="utf-8").strip()).resolve()
    head = (gitdir / "HEAD").read_text(encoding="utf-8").strip()
    out: dict[str, Any] = {"checkout": str(checkout), "read_from": "the .git files (no git command)"}
    if not head.startswith("ref:"):
        return {**out, "branch": None, "commit": head}
    ref = head.partition(":")[2].strip()
    out["branch"] = ref.removeprefix("refs/heads/")
    for base in (gitdir, common):
        if (base / ref).is_file():
            return {**out, "commit": (base / ref).read_text(encoding="utf-8").strip()}
    if (common / "packed-refs").is_file():
        for line in (common / "packed-refs").read_text(encoding="utf-8").splitlines():
            if line.endswith(" " + ref):
                return {**out, "commit": line.split()[0]}
    return {**out, "commit": None}


def unified(a_text: str, b_text: str, a_name: str, b_name: str) -> dict[str, Any]:
    lines = list(difflib.unified_diff(a_text.splitlines(), b_text.splitlines(), a_name, b_name, n=0, lineterm=""))
    added = sum(1 for line in lines if line.startswith("+") and not line.startswith("+++"))
    removed = sum(1 for line in lines if line.startswith("-") and not line.startswith("---"))
    return {"lines_added": added, "lines_removed": removed, "diff_lines": len(lines), "diff": lines[:DIFF_CAP], "diff_truncated": len(lines) > DIFF_CAP}


def compare_trees(a: dict[str, bytes], b: dict[str, bytes], a_label: str, b_label: str) -> dict[str, Any]:
    shared = sorted(a.keys() & b.keys())
    differ = [k for k in shared if a[k] != b[k]]
    diffs = {k: {"bytes": [len(a[k]), len(b[k])], **unified(a[k].decode("utf-8", "replace"), b[k].decode("utf-8", "replace"), f"{a_label}:{k}", f"{b_label}:{k}")} for k in differ}
    return {
        "files_compared": len(shared),
        "identical": [k for k in shared if a[k] == b[k]],
        "differ": diffs,
        f"only_{a_label}": sorted(a.keys() - b.keys()),
        f"only_{b_label}": sorted(b.keys() - a.keys()),
        "byte_identical": not differ and a.keys() == b.keys(),
    }


# --------------------------------------------------------------------------------------------------------------------
# a. wheels
# --------------------------------------------------------------------------------------------------------------------


def pypi_release(name: str, version: str) -> dict[str, Any]:
    request = urllib.request.Request(PYPI_JSON.format(name=name, version=version), headers={"User-Agent": "wheel-pin-check/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:  # nosec B310 -- a fixed https URL
        return json.load(response)


def wheel_members(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        return {info.filename: archive.read(info) for info in archive.infolist() if not info.is_dir()}


def check_wheel_record(members: dict[str, bytes]) -> dict[str, Any]:
    """Every member against the sha256 its .dist-info/RECORD lists, and no member left out of RECORD."""
    names = [n for n in members if n.endswith(".dist-info/RECORD")]
    if len(names) != 1:
        return {"ok": False, "problems": [f"{len(names)} RECORD files"]}
    problems, listed = [], set()
    for row in csv.reader(io.StringIO(members[names[0]].decode("utf-8"))):
        if not row:
            continue
        listed.add(row[0])
        if not row[1]:
            continue  # RECORD lists itself without a hash
        algorithm, _, expected = row[1].partition("=")
        if row[0] not in members:
            problems.append(f"{row[0]}: listed in RECORD, absent from the wheel")
            continue
        actual = base64.urlsafe_b64encode(hashlib.new(algorithm, members[row[0]]).digest()).rstrip(b"=").decode()
        if actual != expected:
            problems.append(f"{row[0]}: {algorithm} differs from RECORD")
    problems += [f"{n}: in the wheel, absent from RECORD" for n in sorted(set(members) - listed)]
    unsafe = [n for n in members if n.startswith("/") or ".." in Path(n).parts]
    problems += [f"{n}: unsafe member name" for n in unsafe]
    return {"ok": not problems, "members": len(members), "problems": problems}


def download_wheel(dist: str, version: str, failures: list[str]) -> tuple[dict[str, Any], dict[str, bytes] | None]:
    entry: dict[str, Any] = {"distribution": dist, "version": version}
    try:
        release = pypi_release(dist, version)
    except (OSError, ValueError) as exc:
        failures.append(f"a: PyPI JSON for {dist} {version}: {exc}")
        return {**entry, "error": str(exc)}, None
    wheels = [u for u in release["urls"] if u["packagetype"] == "bdist_wheel"]
    if len(wheels) != 1:
        failures.append(f"a: {dist} {version}: {len(wheels)} wheels on PyPI, expected 1")
        return {**entry, "error": "wheel count"}, None
    wheel = wheels[0]
    entry.update(filename=wheel["filename"], pypi_sha256=wheel["digests"]["sha256"], pypi_upload_time=wheel["upload_time_iso_8601"], pypi_yanked=wheel.get("yanked"), pypi_url=wheel["url"], pypi_json=PYPI_JSON.format(name=dist, version=version))
    cmd = [sys.executable, "-I", "-B", "-m", "pip", "download", "--isolated", "--no-cache-dir", "--disable-pip-version-check", "--no-deps", "--only-binary=:all:", "--index-url", PYPI_INDEX, "--dest", str(WHEELS), f"{dist}=={version}"]
    entry["pip_download"] = run(cmd)
    path = WHEELS / wheel["filename"]
    if entry["pip_download"]["returncode"] != 0 or not path.is_file():
        failures.append(f"a: pip download of {dist} {version} failed (exit {entry['pip_download']['returncode']})")
        return entry, None
    entry["sha256"] = sha256_file(path)
    entry["sha256_matches_pypi"] = entry["sha256"] == wheel["digests"]["sha256"]
    if not entry["sha256_matches_pypi"]:
        failures.append(f"a: {wheel['filename']} sha256 {entry['sha256']} != PyPI {wheel['digests']['sha256']}")
    members = wheel_members(path)
    entry["record_check"] = check_wheel_record(members)
    if not entry["record_check"]["ok"]:
        failures.append(f"a: {wheel['filename']} members do not match its RECORD: {entry['record_check']['problems'][:5]}")
    return entry, members


def unpack_model(members: dict[str, bytes], failures: list[str]) -> dict[str, Any]:
    package = MODEL[2]
    files = {name: data for name, data in members.items() if name.startswith(package + "/")}
    target = PIN_ROOT / package
    if target.exists():
        existing = read_bytes(package_files(PIN_ROOT, package))
        status = "already present, identical to the wheel" if existing == files else "PRESENT AND DIFFERENT from the wheel"
        if existing != files:
            failures.append(f"a: {rel(target)} differs from the wheel; remove {rel(PIN_ROOT)} and re-run")
    else:
        for name, data in sorted(files.items()):
            dest = PIN_ROOT / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        status = "unpacked from the wheel"
    strays = sorted(entry.name for entry in PIN_ROOT.iterdir() if entry.name != package)
    if strays:
        failures.append(f"a: {rel(PIN_ROOT)} holds {strays} besides {package}")
    return {"status": status, "pin_root": rel(PIN_ROOT), "package_dir": rel(target), "files": {name: sha256_bytes(data) for name, data in sorted(files.items())}, "git_blob_sha1": {name: blob_sha1(data) for name, data in sorted(files.items())}, "strays": strays}


# --------------------------------------------------------------------------------------------------------------------
# c. GitHub comparisons (supplementary)
# --------------------------------------------------------------------------------------------------------------------


def gh_json(path: str) -> Any:
    proc = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=120, check=False)  # nosec B603 B607
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip()[:300])
    return json.loads(proc.stdout)


def compare_with_github(repo: str, ref: str, prefix: str, local: dict[str, bytes]) -> dict[str, Any]:
    """Local ``.py`` files (keyed relative to the package) against the tree of ``repo`` at ``ref``, by git blob id."""
    out: dict[str, Any] = {"repo": repo, "ref": ref, "prefix": prefix}
    try:
        tree = gh_json(f"repos/{repo}/git/trees/{ref}?recursive=1")
        remote = {e["path"][len(prefix) :]: e["sha"] for e in tree["tree"] if e["type"] == "blob" and e["path"].startswith(prefix) and e["path"].endswith(".py")}
        local_py = {k: v for k, v in local.items() if k.endswith(".py")}
        differ = sorted(k for k in local_py.keys() & remote.keys() if remote[k] != blob_sha1(local_py[k]))
        diffs = {}
        for name in differ:
            remote_text = base64.b64decode(gh_json(f"repos/{repo}/git/blobs/{remote[name]}")["content"]).decode("utf-8", "replace")
            diffs[name] = unified(remote_text, local_py[name].decode("utf-8", "replace"), f"{ref}:{name}", f"local:{name}")
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        return {**out, "checked": False, "error": f"{type(exc).__name__}: {exc}"}
    return {
        **out,
        "checked": True,
        "tree_truncated": tree.get("truncated"),
        "remote_py_files": len(remote),
        "identical": sorted(k for k in local_py.keys() & remote.keys() if remote[k] == blob_sha1(local_py[k])),
        "differ": diffs,
        "only_local": sorted(local_py.keys() - remote.keys()),
        "only_remote": sorted(remote.keys() - local_py.keys()),
    }


# --------------------------------------------------------------------------------------------------------------------
# d. archive
# --------------------------------------------------------------------------------------------------------------------


def step_archive(archive: Path, failures: list[str]) -> dict[str, Any]:
    with open(BINARIES, encoding="utf-8") as fh:
        binaries = json.load(fh)
    members = {m["arcname"]: m for m in binaries["members"]}
    out: dict[str, Any] = {"archive": str(archive), "binaries_manifest": rel(BINARIES), "binaries_manifest_sha256": sha256_file(BINARIES)}
    if not archive.is_file():
        failures.append(f"d: no archive at {archive}")
        return out
    digest = sha256_file(archive)
    out.update(sha256=digest, sha256_matches_manifest=digest == binaries["archive_sha256"], sha256_prefix_expected=ARCHIVE_SHA256_PREFIX)
    if digest != binaries["archive_sha256"] or not digest.startswith(ARCHIVE_SHA256_PREFIX):
        failures.append(f"d: archive sha256 {digest} != manifest {binaries['archive_sha256']} (expected prefix {ARCHIVE_SHA256_PREFIX})")
        return out
    with tarfile.open(archive, "r:gz") as tar:
        infos = tar.getmembers()
    names = [info.name for info in infos]
    listing = {
        "members": len(names),
        "not_regular_files": [info.name for info in infos if not info.isfile()],
        "unsafe_names": [n for n in names if n.startswith("/") or ".." in Path(n).parts],
        "missing_from_archive": sorted(set(members) - set(names)),
        "not_in_manifest": sorted(set(names) - set(members)),
        "duplicates": sorted({n for n in names if names.count(n) > 1}),
    }
    out["listing"] = listing
    if any(listing[k] for k in ("not_regular_files", "unsafe_names", "missing_from_archive", "not_in_manifest", "duplicates")):
        failures.append(f"d: the archive's member list does not match the manifest: { {k: v for k, v in listing.items() if v and k != 'members'} }")
        return out
    present = ARCHIVE_ROOT.is_dir() and any(ARCHIVE_ROOT.iterdir())
    if present:
        out["extraction"] = {"root": rel(ARCHIVE_ROOT), "extracted_now": False, "note": "an earlier extraction is present: verified, not re-extracted"}
    else:
        ARCHIVE_ROOT.mkdir(parents=True, exist_ok=True)
        out["extraction"] = {"root": rel(ARCHIVE_ROOT), "extracted_now": True, "tar_version": run(["tar", "--version"])["stdout_tail"][:1], **run(["tar", "-xzmf", str(archive), "-C", str(ARCHIVE_ROOT)])}
        if out["extraction"]["returncode"] != 0:
            failures.append(f"d: tar -xzmf exited {out['extraction']['returncode']}")
            return out
    bad = []
    for arcname, member in sorted(members.items()):
        path = ARCHIVE_ROOT / arcname
        if not path.is_file():
            bad.append(f"{arcname}: missing")
        elif path.stat().st_size != member["bytes"]:
            bad.append(f"{arcname}: {path.stat().st_size} bytes, manifest {member['bytes']}")
        elif sha256_file(path) != member["sha256"]:
            bad.append(f"{arcname}: sha256 differs from the manifest")
    allowed = set(members) | {p.relative_to(ARCHIVE_ROOT).as_posix() for p in REHOMED.values()}
    extra = sorted(p.relative_to(ARCHIVE_ROOT).as_posix() for p in ARCHIVE_ROOT.rglob("*") if p.is_file() and p.relative_to(ARCHIVE_ROOT).as_posix() not in allowed)
    out["members_verified"] = {"checked": len(members), "bad": bad, "extra_files": extra, "ok": not bad and not extra}
    if bad or extra:
        failures.append(f"d: {len(bad)} member(s) fail and {len(extra)} unexpected file(s) under {rel(ARCHIVE_ROOT)}: {(bad + extra)[:5]}")
        return out
    shares = sorted((ARCHIVE_ROOT / "equities-cache" / "shares").rglob("*.json"))
    if shares:
        mtimes = [p.stat().st_mtime for p in shares]
        out["sec_cache"] = {
            "files": len(shares),
            "mtime_utc_range": [time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(min(mtimes))), time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(max(mtimes)))],
            "trusted_by_juniper_data_until_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(min(mtimes) + SEC_CACHE_TRUST_DAYS * 86400)),
        }
    out["rehome"] = {}
    for key, committed in COMMITTED_REGISTRIES.items():
        result = run([sys.executable, "-I", "-B", str(REHOME), "registry", "--archive-root", str(ARCHIVE_ROOT), "--manifest", str(BINARIES), "--registry", str(committed), "--out", str(REHOMED[key])])
        entry: dict[str, Any] = {"committed": rel(committed), "rehomed": rel(REHOMED[key]), **result}
        if result["returncode"] == 0 and REHOMED[key].is_file():
            with open(REHOMED[key], encoding="utf-8") as fh:
                rehomed = json.load(fh)
            with open(committed, encoding="utf-8") as fh:
                original = json.load(fh)
            outside = [n for n, e in rehomed.items() if not Path(e["path"]).resolve().is_relative_to(ARCHIVE_ROOT.resolve()) or not Path(e["path"]).is_file()]
            entry.update(entries=len(rehomed), entries_committed=len(original), paths_outside_or_missing=outside, sha256=sha256_file(REHOMED[key]))
            if set(rehomed) != set(original) or outside:
                failures.append(f"d: rehomed {key} registry: names differ or {len(outside)} path(s) outside the extraction")
        else:
            failures.append(f"d: rehome of {rel(committed)} exited {result['returncode']}")
        out["rehome"][key] = entry
    return out


# --------------------------------------------------------------------------------------------------------------------
# the smoke parity test (a fresh interpreter: --smoke)
# --------------------------------------------------------------------------------------------------------------------


def load_helper() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {HELPER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def stored_records(results: Path, dataset: str, cfg: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    with gzip.open(results, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rec = json.loads(line)
                if rec.get("ok") and rec["dataset"] == dataset and rec["cfg"] == cfg:
                    out.append(rec)
    return out


def fold_comparison(stored: list[float], mine: list[float]) -> dict[str, Any]:
    same_length = len(stored) == len(mine)
    return {
        "exact": same_length and stored == mine,
        "fold_r2": mine,
        "fold_r2_hex": [float.hex(x) for x in mine],
        "differing_folds": [i for i, (a, b) in enumerate(zip(stored, mine)) if a != b] if same_length else "fold counts differ",
        "max_abs_diff": max((abs(a - b) for a, b in zip(stored, mine)), default=0.0) if same_length else None,
    }


def smoke_cell(harness: Any, registry: dict[str, Any], registry_path: str, spec: dict[str, Any]) -> dict[str, Any]:
    results = STUDY / spec["results"]
    copies = stored_records(results, spec["dataset"], spec["cfg"])
    cell: dict[str, Any] = {"label": spec["label"], "dataset": spec["dataset"], "cfg": spec["cfg"], "stored": {"file": rel(results), "copies": len(copies)}, "exact": False}
    if not copies:
        cell["error"] = "no stored record for this dataset and configuration"
        return cell
    first = copies[0]
    stored_r2 = first["result"]["fold_r2"]
    cell["stored"].update(
        task_id=first["task_id"],
        blocks=[c["tags"].get("block") for c in copies],
        copies_agree=all({k: v for k, v in c["result"].items() if k != "seconds"} == {k: v for k, v in first["result"].items() if k != "seconds"} for c in copies),
        harness_sha256=sorted({c["fingerprint"]["harness_sha256"] for c in copies}),
        blas_threads=sorted({c["fingerprint"]["blas_threads"] for c in copies}),
        numpy=sorted({c["fingerprint"]["numpy"] for c in copies}),
        python=sorted({c["fingerprint"]["python"] for c in copies}),
        finished_at=[c.get("finished_at") for c in copies],
        cv_r2=first["result"]["cv_r2"],
        fold_r2=stored_r2,
        fold_r2_hex=[float.hex(x) for x in stored_r2],
    )
    entry = registry[spec["dataset"]]
    npz_sha = sha256_file(entry["path"])
    cell["input"] = {
        "registry": rel(registry_path),
        "npz": rel(entry["path"]),
        "npz_sha256": npz_sha,
        "npz_sha256_matches_registry": npz_sha == entry["npz_sha256"],
        "checksum": entry["checksum"],
        "checksum_matches_stored_record": entry["checksum"] == first["checksum"],
        "task_id_recomputed_matches": harness.task_id(entry["checksum"], first["cfg"]) == first["task_id"],
    }
    task = {"task_id": first["task_id"], "dataset": spec["dataset"], "checksum": entry["checksum"], "path": entry["path"], "cfg": first["cfg"], "tags": first["tags"]}
    started = time.perf_counter()
    fast = harness._worker(task)  # the sweep's own task runner: the cached-memory fast path
    fast_seconds = time.perf_counter() - started
    if fast["ok"]:
        mine = json.loads(json.dumps(fast["result"]))
        differing = sorted(k for k in set(mine) | set(first["result"]) if k != "seconds" and mine.get(k) != first["result"].get(k))
        cell["fast_path"] = {"how": "harness._worker(task), the sweep's task runner (run_crossval with fast=True)", **fold_comparison(stored_r2, mine["fold_r2"]), "result_identical_except_seconds": not differing, "differing_result_keys": differing, "seconds": round(fast_seconds, 3)}
    else:
        cell["fast_path"] = {"exact": False, "error": fast["error"], "traceback": fast.get("traceback")}
    started = time.perf_counter()
    try:
        slow = json.loads(json.dumps(harness.run_crossval(harness.load_arrays(entry["path"]), first["cfg"])))
    except (ArithmeticError, LookupError, TypeError, ValueError, RuntimeError, OSError) as exc:
        cell["slow_path"] = {"exact": False, "error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc()}
    else:
        cell["slow_path"] = {
            "how": "harness.run_crossval(load_arrays(npz), cfg): the model's own LMURegressor.fit / predict (rollout_batch) on every fold",
            **fold_comparison(stored_r2, slow["fold_r2"]),
            "diagnostics_equal": [f["diagnostics"] for f in slow["folds"]] == [f["diagnostics"] for f in first["result"]["folds"]],
            "train_metrics_equal": [f["train_metrics"] for f in slow["folds"]] == [f["train_metrics"] for f in first["result"]["folds"]],
            "seconds": round(time.perf_counter() - started, 3),
        }
    cell["exact"] = bool(cell["fast_path"].get("exact") and cell["slow_path"].get("exact"))
    return cell


def guard_check() -> dict[str, Any]:
    """Every module or package the primary checkout's model has and the pin lacks must be refused under the pin.

    Without the helper's guard, setuptools' editable finder (after the path finder in ``sys.meta_path``) would serve
    such a name from the primary checkout; ``editable_finder_would_resolve`` records what that finder answers."""
    found = editable_package_dir(MODEL[2])
    if found is None:
        return {"checked": False, "reason": f"no editable finder maps {MODEL[2]}"}
    primary_root = found[0].parent
    names = {p[: -len(".py")].replace("/", ".").removesuffix(".__init__") for p in package_files(primary_root, MODEL[2]) if p.endswith(".py") and not (PIN_ROOT / p).exists()}
    names |= {d.replace("/", ".") for d in package_dirs(primary_root, MODEL[2]) - package_dirs(PIN_ROOT, MODEL[2])}
    editable_finders = [f for f in sys.meta_path if getattr(f, "__module__", "").startswith(f"__editable___{MODEL[2]}_")]
    results = {}
    for name in sorted(names):
        unguarded = editable_finders[0].find_spec(name) if editable_finders else None
        entry: dict[str, Any] = {"editable_finder_would_resolve": None if unguarded is None else (unguarded.origin or [str(p) for p in unguarded.submodule_search_locations or []])}
        try:
            module = importlib.import_module(name)
        except ImportError as exc:  # ModuleNotFoundError included
            entry.update(refused=True, error=f"{type(exc).__name__}: {exc}")
        else:
            entry.update(refused=False, imported_from=getattr(module, "__file__", None) or [str(p) for p in getattr(module, "__path__", [])])
        results[name] = entry
    return {"checked": True, "primary_root": str(primary_root), "primary_only_names": sorted(names), "results": results, "all_refused": all(r["refused"] for r in results.values())}


def run_smoke() -> int:
    helper = load_helper()
    activation = helper.activate(blas_threads=SMOKE_BLAS_THREADS)
    harness = helper.load_harness()
    archive = helper.archive_paths()
    with open(archive["datasets_registry"], encoding="utf-8") as fh:
        registry = json.load(fh)
    cells = [smoke_cell(harness, registry, archive["datasets_registry"], spec) for spec in SMOKE_CELLS]
    guard = guard_check()
    guard_ok = not guard.get("checked") or guard["all_refused"]
    passed = all(c["exact"] for c in cells)
    doc = {
        "what": "Smoke parity of the pinned environment: two stored study cells (study note G.1's carried configurations (c) and (d), on development datasets) re-run through the study harness's own functions under util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py, on the archive's verified NPZs.",
        "criterion": "PASS only if every fold r2 of both cells, on the fast path (the sweep's task runner, which wrote the stored values) and on the slow path (the model's own fit / predict), is bit-identical to the stored value. No tolerance.",
        "created_utc": utc_now(),
        "pass": passed,
        "blas_threads": SMOKE_BLAS_THREADS,
        "activation": activation,
        "harness_module_file": rel(harness.__file__),
        "archive": archive,
        "cells": cells,
        "guard": guard,
        "guard_ok": guard_ok,
    }
    write_json(SMOKE, doc)
    for cell in cells:
        print(f"{'EXACT' if cell['exact'] else 'DIFF '} {cell['dataset']:26s} fast={cell.get('fast_path', {}).get('exact')} slow={cell.get('slow_path', {}).get('exact')} {cell['label']}")
    print(f"guard: {'every primary-only name refused' if guard_ok else 'A PRIMARY-ONLY NAME WAS IMPORTED'} ({guard.get('primary_only_names')})")
    print(f"smoke parity: {'PASS' if passed else 'FAIL'} -> {rel(SMOKE)}")
    return 0 if passed and guard_ok else 1


#: Each snippet runs in a fresh interpreter with the helper loaded as ``H``; all but the last must raise ``PinError``.
REFUSAL_CHECKS = (
    ("a juniper_recurrence_model already imported (simulated, no code imported)", "import types\nsys.modules['juniper_recurrence_model'] = types.ModuleType('juniper_recurrence_model')\nH.activate()", "refused"),
    ("a pre-registration whose sha256 differs", "H.activate(prereg_path='util/ad-hoc/2026-12-01_lmu_equities_harness.py', prereg_sha256='0' * 64)", "refused"),
    ("numpy loaded at 2 BLAS threads, 1 asked for", "os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '2'\nimport numpy\nH.activate(blas_threads='1')", "refused"),
    ("load_harness() before activate()", "H.load_harness()", "refused"),
    ("a module only the primary checkout has, imported after activate()", "H.activate()\ntry:\n    importlib.import_module('juniper_recurrence_model.models')\nexcept ModuleNotFoundError as exc:\n    raise H.PinError(f'guard: {exc}') from exc", "refused"),
    ("a pre-registration whose sha256 matches", "rec = H.activate(prereg_path='util/ad-hoc/2026-12-01_lmu_equities_harness.py', prereg_sha256=H.sha256_file(H.REPO / 'util/ad-hoc/2026-12-01_lmu_equities_harness.py'))\nprint('prereg', rec['prereg'])", "accepted"),
)
REFUSAL_DRIVER = """
import importlib, importlib.util, os, sys
spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", sys.argv[1])
H = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = H
spec.loader.exec_module(H)
try:
    exec(compile(sys.argv[2], "<check>", "exec"))
except H.PinError as exc:
    print("REFUSED:", str(exc).strip().splitlines()[-1].strip())
    raise SystemExit(10)
print("ACCEPTED")
"""


def refusal_checks() -> dict[str, Any]:
    """The helper's refusals, each in a fresh interpreter (its checks depend on what is already imported)."""
    results = []
    for label, snippet, expected in REFUSAL_CHECKS:
        result = run([sys.executable, "-I", "-B", "-c", REFUSAL_DRIVER, str(HELPER), snippet], timeout=300, env=child_env(SMOKE_BLAS_THREADS))
        outcome = {10: "refused", 0: "accepted"}.get(result["returncode"], f"error (exit {result['returncode']})")
        results.append({"check": label, "snippet": snippet, "expected": expected, "outcome": outcome, "ok": outcome == expected, "stdout_tail": result["stdout_tail"], "stderr_tail": result["stderr_tail"][-5:]})
    return {"all_ok": all(r["ok"] for r in results), "checks": results}


# --------------------------------------------------------------------------------------------------------------------
# the build
# --------------------------------------------------------------------------------------------------------------------


def build(args: argparse.Namespace) -> int:
    failures: list[str] = []
    record: dict[str, Any] = {
        "what": "Setup of the LMU skill-study reevaluation arc's pinned environment (plan Parts 4.3 and 4.4): pinned model, verified app, verified archive extraction, rehomed registries, smoke parity.",
        "started_utc": utc_now(),
        "builder": {"path": rel(__file__), "sha256": sha256_file(Path(__file__).resolve())},
        "command": [display(a) for a in [sys.executable, *sys.orig_argv[1:]]],
        "interpreter": {"executable": sys.executable, "python": platform.python_version(), "build": sys.version, "prefix": sys.prefix, "purelib": sysconfig.get_paths()["purelib"], "flags": {"isolated": sys.flags.isolated, "dont_write_bytecode": sys.flags.dont_write_bytecode}},
        "packages": {name: dist_version(name) for name in ("numpy", "scipy", "pip", "PyYAML", MODEL[0], APP[0], CORE[0], CLIENT[0])},
        "host": {"platform": platform.platform(), "logical_cpus": os.cpu_count()},
        "steps": {},
    }
    try:
        build_steps(args, record, failures)
    except Exception as exc:  # recorded: the setup record is written whatever happened
        failures.append(f"unexpected {type(exc).__name__}: {exc}")
        record["traceback"] = traceback.format_exc()
    record.update(failures=failures, all_passed=not failures, finished_utc=utc_now())
    write_json(SETUP_RECORD, record)
    for line in failures:
        print(f"FAIL {line}")
    print(f"setup: {'every check passed' if not failures else f'{len(failures)} failure(s)'} -> {rel(SETUP_RECORD)}")
    return 0 if not failures else 1


def build_steps(args: argparse.Namespace, record: dict[str, Any], failures: list[str]) -> None:
    steps = record["steps"]

    # a. wheels and the pin
    WHEELS.mkdir(parents=True, exist_ok=True)
    model_entry, model_members = download_wheel(MODEL[0], MODEL[1], failures)
    app_entry, app_members = download_wheel(APP[0], APP[1], failures)
    steps["a_wheels"] = {"dest": rel(WHEELS), "pip": dist_version("pip"), "model": model_entry, "app": app_entry}
    pin = unpack_model(model_members, failures) if model_members is not None else None
    steps["a_pin"] = pin

    # b. installed app vs its wheel
    purelib = Path(sysconfig.get_paths()["purelib"])
    if app_members is not None:
        installed = read_bytes(package_files(purelib, APP[2]))
        wheel = {n: d for n, d in app_members.items() if n.startswith(APP[2] + "/")}
        comparison = compare_trees(installed, wheel, "installed", "wheel")
        key = {name: {"installed_sha256": sha256_bytes(installed[name]) if name in installed else None, "wheel_sha256": sha256_bytes(wheel[name]) if name in wheel else None, "identical": installed.get(name) is not None and installed.get(name) == wheel.get(name)} for name in KEY_APP_FILES}
        steps["b_app_vs_wheel"] = {"installed_root": str(purelib / APP[2]), "installed_version": dist_version(APP[0]), "py_files_compared": sum(1 for k in installed.keys() & wheel.keys() if k.endswith(".py")), "key_files": key, **comparison}
        if not comparison["byte_identical"] or not all(v["identical"] for v in key.values()):
            failures.append(f"b: the installed {APP[2]} differs from the {APP[1]} wheel: differ {sorted(comparison['differ'])}, only installed {comparison['only_installed']}, only wheel {comparison['only_wheel']}")

    # c. the pin vs the primary checkout (read only), and the supplementary GitHub comparisons
    client_dir = editable_package_dir(CLIENT[1])
    if pin is not None:
        pin_bytes = read_bytes(package_files(PIN_ROOT, MODEL[2]))
        found = editable_package_dir(MODEL[2])
        if found is None:
            steps["c_model_vs_primary"] = {"error": f"no editable finder maps {MODEL[2]} in {purelib}"}
        else:
            primary_dir, finder = found
            primary_bytes = read_bytes(package_files(primary_dir.parent, MODEL[2]))
            steps["c_model_vs_primary"] = {
                "primary_package_dir": str(primary_dir),
                "editable_finder": finder,
                "primary_checkout_head": read_git_head(primary_dir),
                "directories_only_in_primary": sorted(package_dirs(primary_dir.parent, MODEL[2]) - package_dirs(PIN_ROOT, MODEL[2])),
                "directories_only_in_pin": sorted(package_dirs(PIN_ROOT, MODEL[2]) - package_dirs(primary_dir.parent, MODEL[2])),
                **compare_trees(pin_bytes, primary_bytes, "pin", "primary"),
            }
        with open(STUDY / "environment.json", encoding="utf-8") as fh:
            study_dists = json.load(fh)["envs"][EXPECTED_ENV]["dists"]
        model_local = {k[len(MODEL[2]) + 1 :]: v for k, v in pin_bytes.items()}
        supplementary: dict[str, Any] = {"study_commits_from": rel(STUDY / "environment.json")}
        supplementary["pin_vs_tag"] = compare_with_github(GH_RECURRENCE, MODEL_TAG, "juniper-recurrence-model/juniper_recurrence_model/", model_local)
        supplementary["pin_vs_study_model_commit"] = compare_with_github(GH_RECURRENCE, study_dists[MODEL[0]]["checkout"]["commit"], "juniper-recurrence-model/juniper_recurrence_model/", model_local)
        if client_dir is not None:
            client_local = {k[len(CLIENT[1]) + 1 :]: v for k, v in read_bytes(package_files(client_dir[0].parent, CLIENT[1])).items()}
            supplementary["data_client_vs_study_commit"] = compare_with_github(GH_DATA_CLIENT, study_dists[CLIENT[0]]["checkout"]["commit"], "juniper_data_client/", client_local)
        steps["c_supplementary_github"] = supplementary

    # d. the archive
    with open(BINARIES, encoding="utf-8") as fh:
        archive_path = Path(args.archive or json.load(fh)["archive"])
    steps["d_archive"] = step_archive(archive_path, failures)

    # e. the manifest (only when a to d passed)
    if client_dir is None:
        failures.append(f"e: no editable finder maps {CLIENT[1]}")
    if failures:
        steps["e_manifest"] = {"written": False, "reason": "an earlier step failed"}
    else:
        client_root = client_dir[0].parent
        init_source = (client_root / CLIENT[1] / "__init__.py").read_text(encoding="utf-8")
        contract_module = next(node.module for node in ast.walk(ast.parse(init_source)) if isinstance(node, ast.ImportFrom) and any(a.name == "validate_npz_contract" for a in node.names))
        manifest = {
            "schema": 1,
            "what": "Pins of the LMU skill-study reevaluation arc (plan Parts 4.3, 4.4). util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py verifies every sha256 here before importing anything and refuses on a mismatch. Paths of files inside the checkout are relative to its root.",
            "built_utc": utc_now(),
            "builder": record["builder"],
            "interpreter": {"executable": sys.executable, "prefix": sys.prefix, "python": platform.python_version(), "purelib": str(purelib)},
            "numpy": dist_version("numpy"),
            "model": {"distribution": MODEL[0], "version": MODEL[1], "wheel": model_entry["filename"], "wheel_sha256": model_entry["sha256"], "pin_root": rel(PIN_ROOT), "files": pin["files"]},
            "app": {"distribution": APP[0], "version": APP[1], "wheel": app_entry["filename"], "wheel_sha256": app_entry["sha256"], "root": str(purelib), "identical_to_wheel": True, "files": {k: sha256_file(p) for k, p in package_files(purelib, APP[2]).items()}},
            "model_core": {"distribution": CORE[0], "version": dist_version(CORE[0]), "root": str(purelib), "imported_by": "the model (model.py), the app (_folds.py) and the harness (code_fingerprint)", "files": {k: sha256_file(p) for k, p in package_files(purelib, CORE[1]).items()}},
            "data_client": {
                "distribution": CLIENT[0],
                "version": dist_version(CLIENT[0]),
                "root": str(client_root),
                "located_by": f"editable install ({client_dir[1]})",
                "validate_npz_contract": f"{contract_module.replace('.', '/')}.py",
                "files": {k: sha256_file(p) for k, p in package_files(client_root, CLIENT[1]).items() if "/" not in k[len(CLIENT[1]) + 1 :] and k.endswith(".py")},
                "note": "the package's top-level modules (what `import juniper_data_client` loads; its testing/ subpackage is not imported)",
            },
            "harness": {"path": rel(HARNESS), "sha256": sha256_file(HARNESS)},
            "wheels": [{k: e.get(k) for k in ("distribution", "version", "filename", "sha256", "pypi_sha256", "sha256_matches_pypi", "pypi_upload_time")} for e in (model_entry, app_entry)],
            "archive": {
                "path": str(archive_path),
                "sha256": steps["d_archive"]["sha256"],
                "binaries_manifest": rel(BINARIES),
                "binaries_manifest_sha256": steps["d_archive"]["binaries_manifest_sha256"],
                "members": steps["d_archive"]["members_verified"]["checked"],
                "extraction_root": rel(ARCHIVE_ROOT),
                "equities_cache": rel(ARCHIVE_ROOT / "equities-cache"),
                "rehomed_registries": {k: rel(p) for k, p in REHOMED.items()},
                "committed_registries": {k: rel(p) for k, p in COMMITTED_REGISTRIES.items()},
            },
        }
        steps["e_manifest"] = {"written": True, "path": rel(MANIFEST), "sha256": write_json(MANIFEST, manifest)}

        # the smoke parity test, in a fresh interpreter (the helper must run before numpy loads); an earlier run's
        # output is removed first, so a crash cannot leave it to be read as this run's result
        SMOKE.unlink(missing_ok=True)
        smoke_run = run([sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--smoke"], timeout=3600, env=child_env(SMOKE_BLAS_THREADS))
        smoke: dict[str, Any] = {"run": smoke_run, "path": rel(SMOKE)}
        if smoke_run["returncode"] in (0, 1) and SMOKE.is_file():
            with open(SMOKE, encoding="utf-8") as fh:
                smoke_doc = json.load(fh)
            smoke.update(sha256=sha256_file(SMOKE), passed=smoke_doc["pass"], guard_ok=smoke_doc["guard_ok"], guard_primary_only_names=smoke_doc["guard"].get("primary_only_names"), cells=[{"dataset": c["dataset"], "label": c["label"], "exact": c["exact"], "fast_path_exact": c.get("fast_path", {}).get("exact"), "slow_path_exact": c.get("slow_path", {}).get("exact")} for c in smoke_doc["cells"]])
            record["blas"] = smoke_doc["activation"]["blas"]
            record["thread_env_in_smoke"] = smoke_doc["activation"]["thread_env"]
        if not smoke.get("passed"):
            failures.append(f"smoke parity did not pass (exit {smoke_run['returncode']}): see {rel(SMOKE)}")
        if not smoke.get("guard_ok"):
            failures.append(f"the import guard let a primary-only module through, or the smoke run failed (exit {smoke_run['returncode']}): see {rel(SMOKE)}")
        steps["smoke_parity"] = smoke
        steps["refusal_checks"] = refusal_checks()
        failures.extend(f"refusal check '{r['check']}': expected {r['expected']}, got {r['outcome']}" for r in steps["refusal_checks"]["checks"] if not r["ok"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--smoke", action="store_true", help="only the smoke parity test (needs the manifest)")
    parser.add_argument("--archive", default=None, help="the binary archive (default: where binaries_manifest.json says)")
    args = parser.parse_args(argv)
    if Path(sys.prefix).name != EXPECTED_ENV:
        print(f"run with the {EXPECTED_ENV} interpreter, not {sys.executable}", file=sys.stderr)
        return 2
    if not sys.flags.dont_write_bytecode:
        print("run with -B (and PYTHONDONTWRITEBYTECODE=1): no bytecode may be written into the pins or the checkouts", file=sys.stderr)
        return 2
    return run_smoke() if args.smoke else build(args)


if __name__ == "__main__":
    raise SystemExit(main())
