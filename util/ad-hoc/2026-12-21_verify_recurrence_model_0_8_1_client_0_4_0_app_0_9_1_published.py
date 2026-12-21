#!/usr/bin/env python3
"""Verify the PUBLISHED juniper-recurrence-model 0.8.1, juniper-recurrence-client 0.4.0 and juniper-recurrence 0.9.1.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc)
Author: Paul Calnon
Created: 2026-12-21
Status: ad-hoc -- one-off (post-publication check of the three releases cut on 2026-12-20)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
Related: util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py (the copy this is: same checks 1-4);
         prompts/thread-handoff_automated-prompts/
         HANDOFF_2026-12-20_lmu-followups-rec-model-0-8-1-client-0-4-0-app-0-9-1-at-pypi-gates.md (remaining work
         item 2); notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.8.1.md,
         RELEASE_NOTES_juniper-recurrence-client_v0.4.0.md, RELEASE_NOTES_juniper-recurrence_v0.9.1.md

Why
---
The three releases waited at the Overtoad's ``pypi`` gates after TestPyPI took the same files. Once the gates are
approved this reads what PyPI serves and checks, per release:

1. the version's JSON answers, it lists exactly one wheel and one sdist, and each file's bytes hash to the sha256 the
   JSON gives;
2. PyPI's wheel and sdist equal TestPyPI's by sha256 (the one-artifact contract);
3. the wheel's ``METADATA`` Version is the release's;
4. every file of the wheel's import package, and every source file of the sdist, is blob-identical to the release
   tag's tree, and no tracked source file of the import package is missing from the wheel;
5. the release's own content is inside: model 0.8.1's ``_gcv_select`` path fits a 1-D ``y`` as ``y[:, None]``
   (juniper-recurrence#271); client 0.4.0's ``train`` and ``crossval`` take ``alignment`` (#270); app 0.9.1's PyPI
   description (the README in ``METADATA``) carries no ``**Version**`` line (#269).

Nothing is installed, imported or written: archives are read in memory, and the tag trees come from ``gh api``.

    python3 -I util/ad-hoc/2026-12-21_verify_recurrence_model_0_8_1_client_0_4_0_app_0_9_1_published.py
    python3 -I util/ad-hoc/2026-12-21_verify_recurrence_model_0_8_1_client_0_4_0_app_0_9_1_published.py --control   # must exit 1

``--control`` checks the previous releases (model 0.8.0, client 0.3.1, app 0.9.0): each predates its change, so
check 5 must FAIL for all three.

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
    "juniper-recurrence-model": ("juniper-recurrence", "juniper-recurrence-model-v{v}", "juniper-recurrence-model", "juniper_recurrence_model", "0.8.1", "0.8.0"),
    "juniper-recurrence-client": ("juniper-recurrence", "juniper-recurrence-client-v{v}", "juniper-recurrence-client", "juniper_recurrence_client", "0.4.0", "0.3.1"),
    "juniper-recurrence": ("juniper-recurrence", "juniper-recurrence-v{v}", "juniper-recurrence", "juniper_recurrence", "0.9.1", "0.9.0"),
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
        readouts = wheel.get(f"{import_pkg}/readouts.py", b"").decode("utf-8")
        check("_gcv_select(features, y[:, None])" in readouts, "the gcv path fits a 1-D y as y[:, None] (#271)", f"{readouts.count('y[:, None]')} 'y[:, None]' token(s) in readouts.py")
    elif pkg == "juniper-recurrence-client":
        client_py = wheel.get(f"{import_pkg}/client.py", b"").decode("utf-8")
        hits = client_py.count('alignment: Optional[Literal["previous", "current"]] = None')
        check(hits == 2, "train and crossval take alignment (#270)", f"{hits} alignment parameter(s) in client.py")
    else:
        description = email.parser.Parser().parsestr(metadata).get_payload()
        lines = [line for line in description.splitlines() if line.startswith("**Version**")]
        check(not lines and "juniper-recurrence" in description, "the PyPI description carries no **Version** line (#269)", repr(lines) if lines else f"none in {len(description)} characters")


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
