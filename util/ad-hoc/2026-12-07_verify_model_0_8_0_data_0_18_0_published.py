#!/usr/bin/env python3
"""Verify the PUBLISHED juniper-recurrence-model 0.8.0 and juniper-data 0.18.0: on PyPI, equal to TestPyPI, equal to their tags.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc, R1-R5)
Author: Paul Calnon
Created: 2026-12-07
Status: ad-hoc -- one-off (post-publication check of the two releases cut on 2026-12-05)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
Related: util/ad-hoc/2026-11-15_verify_cascor_0_14_0_canopy_0_10_0_published.py (the pattern: read what the index
         serves, never a checkout); prompts/thread-handoff_automated-prompts/
         HANDOFF_2026-12-05_lmu-followups-model-0-8-0-data-0-18-0-at-pypi-gates-r3b-app-0-9-0-next.md (remaining
         work item 2); notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.8.0.md and
         notes/releases/RELEASE_NOTES_juniper-data_v0.18.0.md

Why
---
Both releases waited at the Overtoad's ``pypi`` gates after TestPyPI took the same files. A Release is not a publish
and a checkout is not a deployment, so once the gates are approved this reads what PyPI serves and checks, per release:

1. the version's JSON answers, it lists exactly one wheel and one sdist, and each file's bytes hash to the sha256 the
   JSON gives;
2. PyPI's wheel and sdist equal TestPyPI's by sha256 (the one-artifact contract: each publish run builds once);
3. the wheel's ``METADATA`` Version is the release's;
4. every file of the wheel's import package, and every source file of the sdist, is blob-identical to the release
   tag's tree (git blob sha1 of the bytes against ``git/trees/<tag>?recursive=1``), and no tracked file of the
   package directory is missing from the wheel;
5. the release's own content is inside: model 0.8.0's ``LMURegressor`` has the ``alignment`` property (R3a,
   juniper-recurrence#261); data 0.18.0 floors ``juniper-service-core>=0.7.2`` under ``[api]`` (R19) and its
   ``equities_seq`` generator knows ``log_return_range`` (R4, juniper-data#564).

Nothing is installed, imported or written: archives are read in memory, and the tag trees come from ``gh api``.

    python3 -I util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py
    python3 -I util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py --control   # must exit 1

``--control`` checks the previous releases (model 0.7.0, data 0.17.1) against the same content checks: both were cut
before those changes, so check 5 must FAIL. Measured 2026-12-07 17:2xZ: it does (exit 1). Check 2 also fails for data
0.17.1, and that is real: 0.17.1 predates juniper-data's one-artifact publish port (juniper-ml
``util/ad-hoc/2026-11-15_juniper-data_one_artifact_publish_port.py``), so its PyPI and TestPyPI archives are two builds
(sha256 ``cce2c167…`` against ``3b8f1a84…`` for the wheel), while check 4 shows every member of the PyPI pair
blob-identical to tag ``v0.17.1``. The real run (both releases published 2026-12-07 at 17:11Z) passes every check.

Exit status: 0 when every check passes; 1 when a check ran and failed; 2 when something could not be read.
"""

from __future__ import annotations

import argparse
import email.parser
import hashlib
import io
import json
import re
import subprocess  # nosec B404 - runs the fixed `gh api` argv below, never a shell
import sys
import tarfile
import urllib.error
import urllib.request
import zipfile

INDEXES = {"pypi": "https://pypi.org/pypi/{pkg}/{version}/json", "testpypi": "https://test.pypi.org/pypi/{pkg}/{version}/json"}

#: pkg -> (repo, tag template, package dir in the repo ("" = root), import package, version, control version)
RELEASES = {
    "juniper-recurrence-model": ("juniper-recurrence", "juniper-recurrence-model-v{v}", "juniper-recurrence-model", "juniper_recurrence_model", "0.8.0", "0.7.0"),
    "juniper-data": ("juniper-data", "v{v}", "", "juniper_data", "0.18.0", "0.17.1"),
}
#: sdist members the build generates (not in any tree)
GENERATED = re.compile(r"(^PKG-INFO$|\.egg-info/|^setup\.cfg$)")
FAILS: list[str] = []


def check(ok: bool, label: str, seen: str) -> None:
    print(f"  {'PASS' if ok else 'FAIL'} {label}: {seen}")
    if not ok:
        FAILS.append(label)


def refuse(message: str) -> None:
    print(f"REFUSED: {message}")
    sys.exit(2)


def fetch_json(url: str) -> dict:
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:  # nosec B310 - fixed https URL
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        refuse(f"{url} answered {exc.code}")
    except Exception as exc:  # noqa: BLE001 - a fetch failure is a refusal, never a check's failure
        refuse(f"cannot read {url}: {exc}")
    return {}


def files_by_kind(meta: dict) -> dict[str, dict]:
    out = {}
    for kind, suffix in (("wheel", ".whl"), ("sdist", ".tar.gz")):
        hits = [u for u in meta["urls"] if u["filename"].endswith(suffix)]
        if len(hits) != 1:
            refuse(f"the index lists {len(hits)} {kind}s for {meta['info']['name']} {meta['info']['version']}, expected 1")
        out[kind] = hits[0]
    return out


def download(entry: dict) -> bytes:
    try:
        with urllib.request.urlopen(entry["url"], timeout=180) as resp:  # nosec B310 - an https URL from the index's JSON
            data = resp.read()
    except Exception as exc:  # noqa: BLE001 - a failed download must not read as a failed check
        refuse(f"cannot download {entry['filename']}: {exc}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != entry["digests"]["sha256"]:
        refuse(f"{entry['filename']} downloaded with sha256 {digest}, the index says {entry['digests']['sha256']}")
    return data


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def tag_tree(repo: str, tag: str) -> dict[str, str]:
    """path -> blob sha of every file in the tag's tree."""
    argv = ["gh", "api", f"repos/pcalnon/{repo}/git/trees/{tag}?recursive=1"]
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=120, check=False)  # nosec B603 - fixed argv
    if proc.returncode != 0:
        refuse(f"gh api for {repo}@{tag} failed: {proc.stderr.strip()[:300]}")
    tree = json.loads(proc.stdout)
    if tree.get("truncated"):
        refuse(f"{repo}@{tag}: the tree listing is truncated")
    return {e["path"]: e["sha"] for e in tree["tree"] if e["type"] == "blob"}


def wheel_members(blob: bytes) -> dict[str, bytes]:
    archive = zipfile.ZipFile(io.BytesIO(blob))
    return {n: archive.read(n) for n in archive.namelist() if not n.endswith("/")}


def sdist_members(blob: bytes) -> dict[str, bytes]:
    out = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for m in tar.getmembers():
            if m.isfile():
                # strip the "<name>-<version>/" root directory
                out[m.name.split("/", 1)[1]] = tar.extractfile(m).read()
    return out


def requires(metadata: str) -> list[str]:
    return [line.strip() for line in email.parser.Parser().parsestr(metadata).get_all("Requires-Dist") or []]


def verify(pkg: str, version: str) -> None:
    repo, tag_tpl, pkg_dir, import_pkg, _, _ = RELEASES[pkg]
    tag = tag_tpl.format(v=version)
    print(f"== {pkg} {version} (tag {repo}@{tag})")
    files = files_by_kind(fetch_json(INDEXES["pypi"].format(pkg=pkg, version=version)))
    test = files_by_kind(fetch_json(INDEXES["testpypi"].format(pkg=pkg, version=version)))
    blobs = {}
    for kind in ("wheel", "sdist"):
        entry = files[kind]
        blobs[kind] = download(entry)
        print(f"  {kind} {entry['filename']}: {len(blobs[kind])} bytes, uploaded {entry['upload_time_iso_8601']}")
        ours, theirs = entry["digests"]["sha256"], test[kind]["digests"]["sha256"]
        check(ours == theirs, f"{kind} sha256 equals TestPyPI's", f"PyPI {ours[:16]}…, TestPyPI {theirs[:16]}…")

    wheel = wheel_members(blobs["wheel"])
    metadata = next(v for n, v in wheel.items() if n.endswith(".dist-info/METADATA")).decode("utf-8")
    declared = email.parser.Parser().parsestr(metadata).get("Version")
    check(declared == version, "METADATA Version", str(declared))

    tree = tag_tree(repo, tag)
    prefix = f"{pkg_dir}/" if pkg_dir else ""
    pkg_files = {n: v for n, v in wheel.items() if n.startswith(f"{import_pkg}/")}
    mismatched = [n for n, v in pkg_files.items() if tree.get(prefix + n) != blob_sha(v)]
    check(not mismatched, f"wheel's {len(pkg_files)} {import_pkg}/ files are blob-identical to the tag", f"{len(mismatched)} differ or are absent: {mismatched[:5]}")
    tracked = sorted(p[len(prefix) :] for p in tree if p.startswith(f"{prefix}{import_pkg}/") and "/tests/" not in p[len(prefix) :] and not p.endswith((".md",)))
    missing = [p for p in tracked if p not in wheel and p.endswith((".py", ".typed", ".json", ".yaml", ".yml", ".csv"))]
    check(not missing, f"every tracked {import_pkg}/ source file is in the wheel", f"{len(missing)} missing: {missing[:5]}")

    sdist = sdist_members(blobs["sdist"])
    source = {n: v for n, v in sdist.items() if not GENERATED.search(n)}
    differ = [n for n, v in source.items() if tree.get(prefix + n) != blob_sha(v)]
    check(not differ, f"sdist's {len(source)} source files are blob-identical to the tag", f"{len(differ)} differ or are absent: {differ[:5]}")

    if pkg == "juniper-recurrence-model":
        model_py = wheel.get(f"{import_pkg}/model.py", b"").decode("utf-8")
        check("def alignment(self) -> str:" in model_py and 'alignment: str = "previous"' in model_py, "LMURegressor has the alignment property and keyword (R3a, #261)", f"{model_py.count('alignment')} 'alignment' tokens in model.py")
    else:
        reqs = requires(metadata)
        sc = [r for r in reqs if r.lower().replace("_", "-").startswith("juniper-service-core")]
        check(any(">=0.7.2" in r.replace(" ", "") and 'extra=="api"' in r.replace(" ", "").replace("'", '"') for r in sc), "Requires-Dist floors juniper-service-core>=0.7.2 under [api] (R19)", "; ".join(sc) or "(absent)")
        gen = [v.decode("utf-8", "replace") for n, v in wheel.items() if n.startswith(f"{import_pkg}/generators/equities_seq/") and n.endswith(".py")]
        hits = sum(text.count("log_return_range") for text in gen)
        check(hits > 0, "equities_seq knows feature_set='log_return_range' (R4, #564)", f"{hits} occurrence(s) in {len(gen)} module(s)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--control", action="store_true", help="check the previous releases instead; their content checks must fail")
    args = ap.parse_args()
    for pkg, (_, _, _, _, version, previous) in RELEASES.items():
        verify(pkg, previous if args.control else version)
    print(f"{len(FAILS)} failed check(s)" + (f": {FAILS}" if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
