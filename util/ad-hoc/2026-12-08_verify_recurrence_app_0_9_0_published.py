#!/usr/bin/env python3
"""Verify the PUBLISHED juniper-recurrence 0.9.0 (the app): on PyPI, equal to TestPyPI, equal to its tag, carrying its floors.

Project: juniper-ml
Sub-Project: ad-hoc tooling (LMU follow-ups arc, R1-R5)
Author: Paul Calnon
Created: 2026-12-08
Status: ad-hoc -- one-off (post-publication check of the app release cut on 2026-12-08)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)
Related: util/ad-hoc/2026-12-07_verify_model_0_8_0_data_0_18_0_published.py (the pattern, copied and narrowed to one
         release); prompts/thread-handoff_automated-prompts/
         HANDOFF_2026-12-08_lmu-followups-app-0-9-0-at-pypi-gate-verify-next.md (remaining work item 2);
         notes/releases/RELEASE_NOTES_juniper-recurrence_v0.9.0.md

Why
---
juniper-recurrence 0.9.0 (juniper-recurrence#268, merge ``bb6116e6``; Release ``juniper-recurrence-v0.9.0``) waited at
the Overtoad's ``pypi`` gate in publish run 47956228155 after TestPyPI took the same files. A Release is not a publish
and a checkout is not a deployment, so once the gate is approved this reads what PyPI serves and checks:

1. the version's JSON answers, it lists exactly one wheel and one sdist, and each file's bytes hash to the sha256 the
   JSON gives;
2. PyPI's wheel and sdist equal TestPyPI's by sha256 (the one-artifact contract: the publish run builds once);
3. the wheel's ``METADATA`` Version and the sdist's ``PKG-INFO`` Version are the release's, the two declare the same
   Requires-Dist, and the import package's ``_version.py`` says the same version;
4. every file of the wheel's import package, and every source file of the sdist, is blob-identical to the release
   tag's tree (git blob sha1 of the bytes against ``git/trees/<tag>?recursive=1``), and no tracked source file of the
   package directory is missing from the wheel;
5. the release's own content is inside:
   - R19 (ruling 1 of 2026-11-09): ``juniper-service-core>=0.7.2,<0.8.0`` unconditionally, and
     ``juniper-observability[prometheus]>=0.4.2,<0.5.0`` under ``extra == "observability"``;
   - R3b (juniper-recurrence#266): all three ``juniper-recurrence-model`` requirements (plain, ``[torch]`` under
     ``torch``, ``[torch]`` under ``bench-torch``) at ``>=0.8.0,<0.9.0``; ``TrainRequest`` and ``CrossValRequest``
     take ``alignment`` (default ``"previous"``), ``ReadoutDiagnostics`` reports it, and ``_readout.py`` carries the
     WARNING text the Overtoad's ruling of 2026-12-04 asked for in place of a refusal;
   - #252 (juniper-recurrence#264): the ``null_model`` field describes the intercept-only abstention;
   - the PyPI page (the app README) says ``**Version**: 0.9.0``: it said ``0.2.0`` from 0.2.0 to 0.8.1.

Nothing is installed, imported or written: archives are read in memory, and the tag tree comes from ``gh api``.

    python3 -I util/ad-hoc/2026-12-08_verify_recurrence_app_0_9_0_published.py
    python3 -I util/ad-hoc/2026-12-08_verify_recurrence_app_0_9_0_published.py --control   # must exit 1

``--control`` checks the previous release (0.8.1, tag ``juniper-recurrence-v0.8.1``) against the same content checks:
it was cut before every change above, so check 5 must FAIL, while checks 1 to 4 pass (0.8.1 was published by the
one-artifact publisher: its PyPI and TestPyPI files share a sha256).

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
PKG = "juniper-recurrence"
REPO = "juniper-recurrence"
TAG = "juniper-recurrence-v{v}"
PKG_DIR = "juniper-recurrence"
IMPORT_PKG = "juniper_recurrence"
VERSION = "0.9.0"
CONTROL = "0.8.1"
#: sdist members the build generates (not in any tree)
GENERATED = re.compile(r"(^PKG-INFO$|\.egg-info/|^setup\.cfg$)")
#: name, [extras], specifiers, ; marker
REQUIREMENT = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(\[[^\]]*\])?\s*([^;]*?)\s*(?:;\s*(.*?))?\s*$")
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


def tag_tree(tag: str) -> dict[str, str]:
    """path -> blob sha of every file in the tag's tree."""
    argv = ["gh", "api", f"repos/pcalnon/{REPO}/git/trees/{tag}?recursive=1"]
    proc = subprocess.run(argv, capture_output=True, text=True, timeout=120, check=False)  # nosec B603 - fixed argv
    if proc.returncode != 0:
        refuse(f"gh api for {REPO}@{tag} failed: {proc.stderr.strip()[:300]}")
    tree = json.loads(proc.stdout)
    if tree.get("truncated"):
        refuse(f"{REPO}@{tag}: the tree listing is truncated")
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


def parse_requirement(text: str) -> tuple[str, frozenset[str], frozenset[str], str]:
    """(normalized name, extras, specifiers, marker with spaces dropped and double quotes) of one Requires-Dist."""
    m = REQUIREMENT.match(text)
    if not m:
        refuse(f"cannot parse the requirement {text!r}")
    name = re.sub(r"[-_.]+", "-", m.group(1)).lower()
    extras = frozenset(e.strip() for e in (m.group(2) or "[]")[1:-1].split(",") if e.strip())
    specs = frozenset(s.strip().replace(" ", "") for s in m.group(3).strip("() ").split(",") if s.strip())
    marker = (m.group(4) or "").replace(" ", "").replace("'", '"')
    return name, extras, specs, marker


def requires(metadata: str) -> list[str]:
    return [line.strip() for line in email.parser.Parser().parsestr(metadata).get_all("Requires-Dist") or []]


def verify(version: str) -> None:
    tag = TAG.format(v=version)
    print(f"== {PKG} {version} (tag {REPO}@{tag})")
    meta = fetch_json(INDEXES["pypi"].format(pkg=PKG, version=version))
    files = files_by_kind(meta)
    test = files_by_kind(fetch_json(INDEXES["testpypi"].format(pkg=PKG, version=version)))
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
    check(declared == version, "wheel METADATA Version", str(declared))
    sdist = sdist_members(blobs["sdist"])
    pkg_info = sdist.get("PKG-INFO", b"").decode("utf-8")
    sdist_declared = email.parser.Parser().parsestr(pkg_info).get("Version")
    check(sdist_declared == version, "sdist PKG-INFO Version", str(sdist_declared))
    wheel_reqs, sdist_reqs = sorted(requires(metadata)), sorted(requires(pkg_info))
    check(wheel_reqs == sdist_reqs, "wheel and sdist declare the same Requires-Dist", f"{len(wheel_reqs)} and {len(sdist_reqs)} lines")
    version_py = wheel.get(f"{IMPORT_PKG}/_version.py", b"").decode("utf-8")
    check(f'__version__ = "{version}"' in version_py, f"{IMPORT_PKG}/_version.py says {version}", next((ln for ln in version_py.splitlines() if ln.startswith("__version__")), "(absent)"))

    tree = tag_tree(tag)
    prefix = f"{PKG_DIR}/"
    pkg_files = {n: v for n, v in wheel.items() if n.startswith(f"{IMPORT_PKG}/")}
    mismatched = [n for n, v in pkg_files.items() if tree.get(prefix + n) != blob_sha(v)]
    check(not mismatched, f"wheel's {len(pkg_files)} {IMPORT_PKG}/ files are blob-identical to the tag", f"{len(mismatched)} differ or are absent: {mismatched[:5]}")
    tracked = sorted(p[len(prefix) :] for p in tree if p.startswith(f"{prefix}{IMPORT_PKG}/") and "/tests/" not in p[len(prefix) :] and not p.endswith(".md"))
    missing = [p for p in tracked if p not in wheel and p.endswith((".py", ".typed", ".json", ".yaml", ".yml", ".csv"))]
    check(not missing, f"every tracked {IMPORT_PKG}/ source file is in the wheel", f"{len(missing)} missing of {len(tracked)}: {missing[:5]}")
    source = {n: v for n, v in sdist.items() if not GENERATED.search(n)}
    differ = [n for n, v in source.items() if tree.get(prefix + n) != blob_sha(v)]
    check(not differ, f"sdist's {len(source)} source files are blob-identical to the tag", f"{len(differ)} differ or are absent: {differ[:5]}")

    parsed = [(raw, parse_requirement(raw)) for raw in requires(metadata)]

    def named(name: str) -> list[tuple[str, tuple[str, frozenset[str], frozenset[str], str]]]:
        return [(raw, p) for raw, p in parsed if p[0] == name]

    sc = named("juniper-service-core")
    check(len(sc) == 1 and sc[0][1][2] == {">=0.7.2", "<0.8.0"} and sc[0][1][3] == "", "Requires-Dist floors juniper-service-core>=0.7.2,<0.8.0 unconditionally (R19)", "; ".join(raw for raw, _ in sc) or "(absent)")
    obs = named("juniper-observability")
    check(len(obs) == 1 and obs[0][1][1] == {"prometheus"} and obs[0][1][2] == {">=0.4.2", "<0.5.0"} and obs[0][1][3] == 'extra=="observability"', 'Requires-Dist floors juniper-observability[prometheus]>=0.4.2,<0.5.0 under extra == "observability" (R19)', "; ".join(raw for raw, _ in obs) or "(absent)")
    model = named("juniper-recurrence-model")
    check(len(model) == 3 and all(p[2] == {">=0.8.0", "<0.9.0"} for _, p in model) and {p[3] for _, p in model} == {"", 'extra=="torch"', 'extra=="bench-torch"'}, "every juniper-recurrence-model requirement is >=0.8.0,<0.9.0 (plain, torch, bench-torch) (R3b)", "; ".join(raw for raw, _ in model) or "(absent)")

    schemas = wheel.get(f"{IMPORT_PKG}/schemas.py", b"").decode("utf-8")
    requests = schemas.count('alignment: AlignmentKind = Field(default="previous"')
    diagnostics = schemas.count("alignment: AlignmentKind = Field(description=")
    check(requests == 2 and diagnostics == 1, "TrainRequest and CrossValRequest take alignment (default 'previous'); ReadoutDiagnostics reports it (R3b, #266)", f"{requests} request field(s), {diagnostics} diagnostics field(s)")
    readout = wheel.get(f"{IMPORT_PKG}/_readout.py", b"").decode("utf-8")
    warned = "CURRENT_ALIGNMENT_GCV_WARNING = " in readout and "logger.warning(CURRENT_ALIGNMENT_GCV_WARNING)" in readout
    check(warned, "_readout.py logs the current+GCV WARNING rather than refusing (R3b; ruling of 2026-12-04)", f"{readout.count('CURRENT_ALIGNMENT_GCV_WARNING')} mention(s)")
    abstains = "beats every point of the GCV grid" in schemas and "(an abstention)" in schemas
    check(abstains, "ReadoutDiagnostics.null_model describes the intercept-only abstention (#252, #264)", "present" if abstains else "absent")
    page = [ln.strip() for ln in (meta["info"].get("description") or "").splitlines() if ln.strip().startswith("**Version**")]
    check(page == [f"**Version**: {version}"], f"the PyPI page says **Version**: {version}", "; ".join(page) or "(no Version line)")


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--control", action="store_true", help=f"check {CONTROL} instead; its content checks must fail")
    args = ap.parse_args()
    verify(CONTROL if args.control else VERSION)
    print(f"{len(FAILS)} failed check(s)" + (f": {FAILS}" if FAILS else ""))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
