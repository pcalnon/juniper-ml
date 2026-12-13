#!/usr/bin/env python3
"""
Verify the PUBLISHED juniper-ml 0.11.6: its ``[recurrence]`` floors, PyPI = TestPyPI = tag, and what pip resolves.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-11
Status: ad-hoc -- one-off (post-publication check of juniper-ml 0.11.6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/releases/RELEASE_NOTES_v0.11.6.md (the release this checks; archived by juniper-ml#2937);
         juniper-ml#2935 (the proposal, merge ``bd15d75e``); publish run 48831088708;
         prompts/thread-handoff_automated-prompts/HANDOFF_2026-12-11_lmu-followups-juniper-ml-0-11-6-at-pypi-gate-verify-next.md
         (remaining work item 2); util/ad-hoc/2026-11-07_verify_juniper_ml_0_11_4_published.py and
         util/ad-hoc/2026-12-08_verify_recurrence_app_0_9_0_published.py (the two patterns this joins)

Why this exists
---------------
juniper-ml 0.11.6 raises the ``[recurrence]`` pins to ``juniper-recurrence>=0.9.0,<0.10.0`` and
``juniper-recurrence-model>=0.8.0,<0.9.0`` (the Overtoad's ruling of 2026-12-09). 0.11.5's caps kept out app 0.9.0
and model 0.7.0 / 0.8.0. A Release is not a publish and a checkout is not a deployment, so this reads what the
indexes serve and checks:

1. PyPI's VERSION endpoint (``/pypi/juniper-ml/<version>/json``; the aggregate endpoint lags after a publish)
   names the version, and its ``requires_dist`` carries every ``--expect`` entry (by default the two floors);
2. PyPI lists exactly one wheel and one sdist, and each downloads with the sha256 PyPI states;
3. TestPyPI's wheel and sdist carry the same filenames and sha256 as PyPI's, so PyPI serves the build the
   workflow verified on TestPyPI, not a second build;
4. the wheel's ``METADATA`` and the sdist's ``PKG-INFO`` name the version, and the two declare the same
   ``Requires-Dist`` as PyPI's JSON, which also carries every ``--expect`` entry;
5. the tag (``v<version>``, read through ``gh api``) is what was built:
   - every source file of the sdist is blob-identical to the tag's tree, and the sdist holds every top-level
     ``tests/test*.py`` the tag tracks (setuptools' default sdist set);
   - the wheel's license file is the tag's ``LICENSE``, its METADATA description is the tag's ``README.md``, and
     its ``Requires-Dist`` is the tag's ``pyproject.toml`` dependencies and extras, requirement by requirement.

``--resolve EXTRA`` adds a consumer's view: ``pip install --dry-run`` of ``juniper-ml[EXTRA]==<version>`` against
real PyPI per Python version (Linux x86_64 wheels only, so nothing is built or installed). Unlike the 0.11.4
script's resolve, it discriminates: every ``--expect`` package must resolve to a version inside the expected
specifier (0.11.6's pins admit exactly juniper-recurrence 0.9.0 and juniper-recurrence-model 0.8.0 today).

``--version 0.11.5`` is the control. It runs every check above against 0.11.5's own tag and indexes, with 0.11.6's
expectations, so it must FAIL exactly the floor checks (1 and 4's ``--expect`` checks, and every resolve check),
while the publish-integrity checks (2, 3 and 5) pass: 0.11.5 went out through the same one-artifact publisher.

    python3 -I util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py --version 0.11.6 --resolve recurrence --resolve all
    python3 -I util/ad-hoc/2026-12-11_verify_juniper_ml_0_11_6_published.py --version 0.11.5 --resolve recurrence   # the control: exit 1

Nothing is installed, imported from an archive or written outside ``TMPDIR`` (pip's dry-run report and target
directory, removed on exit). Archives are read in memory.

Exit status: 0 when every check passes, 1 when any check fails, and 2 on anything else: a JSON, tree or file that
cannot be fetched, a download whose sha256 differs from the index's, or an unexpected error. So 1 always means a
check ran and failed.
"""

from __future__ import annotations

import argparse
import email.parser
import hashlib
import io
import json
import re
import subprocess  # nosec B404 - runs fixed argv lists (gh api, this interpreter's pip), never a shell
import sys
import tarfile
import tempfile
import tomllib
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

try:
    from packaging.requirements import Requirement
    from packaging.version import Version
except ImportError:  # pip vendors packaging, and --resolve needs pip anyway
    from pip._vendor.packaging.requirements import Requirement  # type: ignore[no-redef]
    from pip._vendor.packaging.version import Version  # type: ignore[no-redef]

INDEXES = {"PyPI": "https://pypi.org/pypi/juniper-ml/{version}/json", "TestPyPI": "https://test.pypi.org/pypi/juniper-ml/{version}/json"}
REPO = "pcalnon/juniper-ml"
TAG = "v{version}"
#: the two floors 0.11.6 exists to carry, exactly as setuptools writes them (specifiers sorted)
EXPECTED = ['juniper-recurrence<0.10.0,>=0.9.0; extra == "recurrence"', 'juniper-recurrence-model<0.9.0,>=0.8.0; extra == "recurrence"']
#: sdist members the build generates (not in any tree)
GENERATED = re.compile(r"(^PKG-INFO$|\.egg-info/|^setup\.cfg$)")
#: setuptools' default sdist test set: top-level tests/test*.py
SDIST_TESTS = re.compile(r"^tests/test[^/]*\.py$")
# pip treats --platform as an EXACT tag list (util/ad-hoc/2026-10-18_preflight_extras_against_pypi.py explains why every minor is named).
PLATFORMS = [f"manylinux_2_{minor}_x86_64" for minor in range(39, 16, -1)] + ["manylinux2014_x86_64", "manylinux_2_5_x86_64", "manylinux1_x86_64"]
WATCHED = ("juniper-recurrence", "juniper-recurrence-model", "juniper-recurrence-client", "juniper-model-core", "juniper-service-core")
FAILS: list[str] = []


def check(ok: bool, message: str) -> None:
    print(f"{'PASS' if ok else 'FAIL'}: {message}")
    if not ok:
        FAILS.append(message)


def refuse(message: str) -> None:
    print(f"REFUSED: {message}")
    sys.exit(2)


def fetch(url: str, timeout: int = 60) -> bytes:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:  # nosec B310 - fixed https index URLs and URLs from their JSON
            return resp.read()
    except urllib.error.HTTPError as exc:
        refuse(f"{url} answered {exc.code}")
    except Exception as exc:  # noqa: BLE001 - a failed fetch must not exit 1, the control's failing status
        refuse(f"cannot fetch {url}: {exc}")
    raise AssertionError("unreachable: refuse() exits")


def gh_api(path: str) -> dict:
    proc = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=120, check=False)  # nosec B603 B607 - fixed argv
    if proc.returncode != 0:
        refuse(f"gh api {path} failed: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def files_by_kind(meta: dict, index: str) -> dict[str, dict]:
    out = {}
    for kind, suffix in (("wheel", ".whl"), ("sdist", ".tar.gz")):
        hits = [u for u in meta["urls"] if u["filename"].endswith(suffix)]
        if len(hits) != 1:
            refuse(f"{index} lists {len(hits)} {kind} file(s) for juniper-ml {meta['info']['version']}, expected 1")
        out[kind] = hits[0]
    if len(meta["urls"]) != 2:
        refuse(f"{index} lists {len(meta['urls'])} files for juniper-ml {meta['info']['version']}, expected a wheel and an sdist")
    return out


def download(entry: dict) -> bytes:
    data = fetch(entry["url"], timeout=180)
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["digests"]["sha256"]:
        refuse(f"{entry['filename']} downloaded with sha256 {digest}, the index says {entry['digests']['sha256']}")
    return data


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def tag_files(version: str) -> tuple[str, dict[str, str]]:
    """(commit sha, path -> blob sha) for the tag's root files and its whole tests/ subtree."""
    commit = gh_api(f"repos/{REPO}/commits/{TAG.format(version=version)}")["sha"]
    root = gh_api(f"repos/{REPO}/git/trees/{commit}")
    if root.get("truncated"):
        refuse(f"{REPO}@{commit}: the root tree listing is truncated")
    files = {e["path"]: e["sha"] for e in root["tree"] if e["type"] == "blob"}
    tests = next((e["sha"] for e in root["tree"] if e["path"] == "tests" and e["type"] == "tree"), None)
    if tests is None:
        refuse(f"{REPO}@{commit} has no tests/ tree")
    sub = gh_api(f"repos/{REPO}/git/trees/{tests}?recursive=1")
    if sub.get("truncated"):
        refuse(f"{REPO}@{commit}: the tests/ tree listing is truncated")
    files.update({f"tests/{e['path']}": e["sha"] for e in sub["tree"] if e["type"] == "blob"})
    return commit, files


def tag_blob(commit: str, path: str) -> bytes:
    """One file's bytes at the commit, through the contents API's raw media type."""
    proc = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/{path}?ref={commit}"], capture_output=True, timeout=120, check=False)  # nosec B603 B607 - fixed argv
    if proc.returncode != 0:
        refuse(f"gh api contents/{path}@{commit} failed: {proc.stderr.decode('utf-8', 'replace').strip()[:300]}")
    return proc.stdout


def wheel_members(blob: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        return {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}


def sdist_members(blob: bytes) -> dict[str, bytes]:
    out = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for m in tar.getmembers():
            if m.isfile():
                out[m.name.split("/", 1)[1]] = tar.extractfile(m).read()  # strip the "<name>-<version>/" root
    return out


def normalized(requirement: str) -> str:
    """One requirement in packaging's canonical spelling (sorted extras and specifiers, normalized marker)."""
    return str(Requirement(requirement))


def declared_requirements(pyproject: bytes) -> set[str]:
    """The Requires-Dist set a build of this pyproject.toml must publish."""
    project = tomllib.loads(pyproject.decode("utf-8"))["project"]
    out = {normalized(r) for r in project.get("dependencies", [])}
    for extra, requirements in project.get("optional-dependencies", {}).items():
        for raw in requirements:
            req = Requirement(raw)
            marker = f'extra == "{extra}"' if req.marker is None else f'({req.marker}) and extra == "{extra}"'
            out.add(normalized(f"{str(req).split(';')[0]}; {marker}"))
    return out


def resolve(extra: str, version: str, python: str) -> tuple[bool, dict[str, str], str]:
    with tempfile.TemporaryDirectory(prefix="ml-0-11-6-resolve-") as tmp:  # under TMPDIR, the repo's tmp/
        report = Path(tmp) / "report.json"
        cmd = [sys.executable, "-m", "pip", "install", "--dry-run", "--ignore-installed", "--no-cache-dir", "--quiet", "--disable-pip-version-check", "--resume-retries", "10", "--report", str(report), "--python-version", python, "--only-binary=:all:", "--target", str(Path(tmp) / "target")]
        for platform in PLATFORMS:
            cmd += ["--platform", platform]
        proc = subprocess.run(cmd + [f"juniper-ml[{extra}]=={version}"], capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
        if proc.returncode != 0:
            tail = (proc.stderr or proc.stdout).strip().splitlines()
            return False, {}, tail[-1] if tail else f"pip exit {proc.returncode}"
        data = json.loads(report.read_text(encoding="utf-8"))
        return True, {re.sub(r"[-_.]+", "-", item["metadata"]["name"]).lower(): item["metadata"]["version"] for item in data["install"]}, ""


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").strip().splitlines()[0], epilog="See the module docstring for the checks and the control.")
    ap.add_argument("--version", required=True, help="the juniper-ml version to read: 0.11.6, or 0.11.5 for the control")
    ap.add_argument("--expect", action="append", default=None, metavar="REQUIREMENT", help=f"a requires_dist entry that must be published, exactly as setuptools writes it (repeatable; default: {EXPECTED})")
    ap.add_argument("--resolve", action="append", default=[], metavar="EXTRA", help="also dry-run resolve juniper-ml[EXTRA]==VERSION against PyPI (repeatable)")
    ap.add_argument("--python", action="append", default=[], help="Python versions for --resolve (repeatable; default: 3.12, 3.13, 3.14)")
    ap.add_argument("--list", metavar="PREFIX", help="with --resolve, also print every resolved package whose name starts with PREFIX (e.g. juniper-)")
    args = ap.parse_args()
    expected = args.expect or EXPECTED
    version = args.version
    print(f"== juniper-ml {version} (tag {REPO}@{TAG.format(version=version)}); expecting {expected}")

    # 1. PyPI's version endpoint and its requires_dist
    meta = json.loads(fetch(INDEXES["PyPI"].format(version=version)))
    check(meta["info"]["version"] == version, f"PyPI's version endpoint names {meta['info']['version']}")
    requires = set(meta["info"].get("requires_dist") or [])
    recurrence_entries = sorted(r for r in requires if r.startswith("juniper-recurrence"))
    for entry in expected:
        check(entry in requires, f"PyPI's requires_dist carries {entry!r}" if entry in requires else f"PyPI's requires_dist lacks {entry!r} (its recurrence entries: {recurrence_entries})")

    # 2. one wheel, one sdist, each matching PyPI's sha256
    files = files_by_kind(meta, "PyPI")
    blobs = {kind: download(entry) for kind, entry in files.items()}
    for kind, entry in files.items():
        print(f"  {kind}: {entry['filename']} ({len(blobs[kind])} bytes; sha256 {entry['digests']['sha256']} = PyPI's; uploaded {entry['upload_time_iso_8601']})")

    # 3. TestPyPI took the same files
    test = files_by_kind(json.loads(fetch(INDEXES["TestPyPI"].format(version=version))), "TestPyPI")
    for kind in ("wheel", "sdist"):
        ours, theirs = files[kind], test[kind]
        same = ours["digests"]["sha256"] == theirs["digests"]["sha256"] and ours["filename"] == theirs["filename"]
        check(same, f"TestPyPI's {kind} {theirs['filename']} carries PyPI's sha256 (TestPyPI upload {theirs['upload_time_iso_8601']})" if same else f"TestPyPI's {kind} {theirs['filename']} ({theirs['digests']['sha256']}) differs from PyPI's {ours['filename']} ({ours['digests']['sha256']})")

    # 4. the archives' own metadata
    wheel = wheel_members(blobs["wheel"])
    dist_info = f"juniper_ml-{version}.dist-info"
    if f"{dist_info}/METADATA" not in wheel:
        refuse(f"the wheel holds no {dist_info}/METADATA (members: {sorted(wheel)})")
    metadata = email.parser.Parser().parsestr(wheel[f"{dist_info}/METADATA"].decode("utf-8"))
    wheel_requires = set(metadata.get_all("Requires-Dist") or [])
    check(metadata["Version"] == version, f"the wheel's METADATA names Version {metadata['Version']}")
    check(wheel_requires == requires, f"the wheel's METADATA Requires-Dist equals PyPI's requires_dist ({len(wheel_requires)} entries)" if wheel_requires == requires else f"the wheel's METADATA and PyPI's JSON differ: only in METADATA {sorted(wheel_requires - requires)}, only in JSON {sorted(requires - wheel_requires)}")
    for entry in expected:
        check(entry in wheel_requires, f"the wheel's METADATA carries {entry!r}" if entry in wheel_requires else f"the wheel's METADATA lacks {entry!r}")
    sdist = sdist_members(blobs["sdist"])
    pkg_info = email.parser.Parser().parsestr(sdist.get("PKG-INFO", b"").decode("utf-8"))
    check(pkg_info["Version"] == version, f"the sdist's PKG-INFO names Version {pkg_info['Version']}")
    sdist_requires = set(pkg_info.get_all("Requires-Dist") or [])
    check(sdist_requires == wheel_requires, f"the sdist's PKG-INFO declares the wheel's Requires-Dist ({len(sdist_requires)} entries)" if sdist_requires == wheel_requires else f"PKG-INFO and METADATA differ: only in PKG-INFO {sorted(sdist_requires - wheel_requires)}, only in METADATA {sorted(wheel_requires - sdist_requires)}")

    # 5. the tag is what was built
    commit, tree = tag_files(version)
    print(f"  tag {TAG.format(version=version)} -> commit {commit}")
    source = {n: v for n, v in sdist.items() if not GENERATED.search(n)}
    differ = sorted(n for n, v in source.items() if tree.get(n) != blob_sha(v))
    check(not differ, f"the sdist's {len(source)} source files are blob-identical to the tag's tree" if not differ else f"{len(differ)} sdist source file(s) differ from the tag or are absent from it: {differ[:5]}")
    tracked_tests = {p for p in tree if SDIST_TESTS.match(p)}
    shipped_tests = {n for n in sdist if n.startswith("tests/")}
    check(tracked_tests == shipped_tests, f"the sdist holds every top-level tests/test*.py the tag tracks ({len(tracked_tests)})" if tracked_tests == shipped_tests else f"tests/ differ: tracked but not shipped {sorted(tracked_tests - shipped_tests)[:5]}, shipped but not tracked {sorted(shipped_tests - tracked_tests)[:5]}")
    license_name = f"{dist_info}/licenses/LICENSE"
    check(blob_sha(wheel.get(license_name, b"")) == tree.get("LICENSE"), f"the wheel's {license_name} is the tag's LICENSE")
    readme = tag_blob(commit, "README.md")
    if blob_sha(readme) != tree.get("README.md"):
        refuse("the contents API served a README.md whose blob sha differs from the tag's tree")
    check(metadata.get_payload() == readme.decode("utf-8"), f"the wheel's METADATA description is the tag's README.md ({len(readme)} bytes)")
    pyproject = tag_blob(commit, "pyproject.toml")
    if blob_sha(pyproject) != tree.get("pyproject.toml"):
        refuse("the contents API served a pyproject.toml whose blob sha differs from the tag's tree")
    declared, published = declared_requirements(pyproject), {normalized(r) for r in wheel_requires}
    check(declared == published, f"the wheel's Requires-Dist is the tag's pyproject.toml dependencies and extras ({len(declared)} requirements)" if declared == published else f"pyproject.toml and METADATA differ: only declared {sorted(declared - published)}, only published {sorted(published - declared)}")

    # the consumer's view
    for extra in args.resolve:
        for python in args.python or ["3.12", "3.13", "3.14"]:
            ok, pins, error = resolve(extra, version, python)
            if not ok:
                check(False, f"juniper-ml[{extra}]=={version} does not resolve on Python {python}: {error}")
                continue
            watched = ", ".join(f"{name} {pins.get(name, 'absent')}" for name in WATCHED)
            check(pins.get("juniper-ml") == version, f"juniper-ml[{extra}]=={version} resolves on Python {python} in {len(pins)} packages ({watched})")
            for entry in expected:
                req = Requirement(entry)
                name = re.sub(r"[-_.]+", "-", req.name).lower()
                got = pins.get(name)
                inside = got is not None and req.specifier.contains(Version(got), prereleases=True)
                check(inside, f"  [{extra}] on {python}: {name} {got} is inside {req.specifier}" if inside else f"  [{extra}] on {python}: {name} {got or 'absent'} is not inside {req.specifier}")
            if args.list:
                listed = sorted((n, v) for n, v in pins.items() if n.startswith(args.list))
                print(f"  {len(listed)} {args.list}* packages: " + ", ".join(f"{n} {v}" for n, v in listed))

    print(f"{'PASS' if not FAILS else 'FAIL'}: juniper-ml {version}, {len(FAILS)} failed check(s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    try:
        status = main()
    except SystemExit:
        raise
    except Exception as exc:  # noqa: BLE001 - an unexpected error must not exit 1, which means a failed check
        print(f"ERROR: {type(exc).__name__}: {exc}")
        status = 2
    raise SystemExit(status)
