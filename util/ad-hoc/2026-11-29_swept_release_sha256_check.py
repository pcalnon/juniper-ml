#!/usr/bin/env python3
"""Check a Release through a swept publisher: its run's jobs, and the build's SHA256SUMS against both indexes.

Project: juniper-ml
Sub-Project: ad-hoc tooling (publish artifact identity)
Author: Paul Calnon
Created: 2026-11-29
Status: ad-hoc — investigation (gap 16: the first Release through a swept publisher; reusable for each later one)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-10-04_JUNIPER-ECOSYSTEM_CONSOLIDATED-DEVELOPMENT-PLAN.md v1.15.20 (section 5, the note on
         the template sweep, "The first Release through a swept publisher");
         notes/JUNIPER_2026-11-23_JUNIPER-ECOSYSTEM_R-OBS-SC-2-FOLLOW-UPS-REMAINING-TASKS.md section 4, gap 16;
         util/ad-hoc/2026-11-26_publish_port_verify_all_mains.bash (the sweep's done-check, which reads the workflows)

Why
---
The one-artifact template sweep (juniper-cascor#777 and its 15 ports, 2026-11-24 to 2026-11-26) makes each publisher
build once, give TestPyPI and PyPI the same files, check each index against the build's SHA256SUMS, and test the
TestPyPI install in a job that cannot mint. The sweep's done-check proves what the workflows on ``main`` say; this
checks what one Release's run did, which no Release had done until juniper-ci-tools-v0.10.0 (2026-11-29).

What it checks (each judged; the exit status is theirs)
-------------------------------------------------------
1. The run ran a swept publisher: the tag's commit contains ``--port-merge`` (the merge that swept it), that merge
   changed the workflow file, and the file at the tag is the merge's (same blob).
2. The release run of ``--workflow`` on that commit: its job names are distinct; the build, TestPyPI, install and PyPI
   jobs succeeded and the republish job (dispatch only) was skipped; and each step that does a check or an upload
   (``REQUIRED_STEPS``) succeeded, since a job can succeed with a step skipped. Any other job fails the check, but
   juniper-data's notify-consumers jobs (``_NOTIFY``), the one extra job the port checker allows, which are printed.
   Each job's steps are printed.
3. The run's ``<package>-dist`` artifact, downloaded into a new directory: SHA256SUMS names at least one file, and each
   file it names is there once and has that sha256.
4. TestPyPI's and PyPI's files for ``--version`` (their JSON APIs): the same names and sha256 as SHA256SUMS, none yanked.

Printed, not judged: each index file's provenance publisher (repository, workflow, environment), evidence for the
trusted-publisher check, which needs the Overtoad's PyPI login; and the image digest each upload job pulled for the
publish action (the template's residual M11-E).

Usage
-----
    python3 -I util/ad-hoc/2026-11-29_swept_release_sha256_check.py --repo pcalnon/juniper-ml \\
        --tag juniper-ci-tools-v0.10.0 --package juniper-ci-tools --version 0.10.0 \\
        --workflow publish-ci-tools.yml --port-merge e2e463ea

- Network: read-only GitHub API GETs through ``gh``, one ``gh run download``, and anonymous GETs of PyPI's and
  TestPyPI's JSON and integrity APIs.
- Each run writes a NEW directory, ``tmp/swept-release-check/<tag>/<UTC stamp>/``, under this checkout's root
  (the artifact and ``result.txt``), and deletes nothing. The downloaded files are hashed, never run.
- Exit 0 when every judged check passes, 1 when one fails, 2 when it cannot start or stops on an error (a failed
  ``gh`` call, an unreadable SHA256SUMS, an HTTP error other than 404), which it records in ``result.txt``.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_UA = "juniper-swept-release-check"
_INDEXES = {"TestPyPI": "test.pypi.org", "PyPI": "pypi.org"}
# The template's job names (juniper-cascor's publish.yml; every port carries them, as the port checker requires).
EXPECTED_JOBS = {
    "Build and Validate": "success",
    "Publish to TestPyPI": "success",
    "Verify the TestPyPI install": "success",
    "Publish to PyPI": "success",
    "Republish the tested files (dispatch only)": "skipped",
}
_UPLOAD_JOBS = ("Publish to TestPyPI", "Publish to PyPI")
# The one extra job the port checker allows: juniper-data's publish.yml calls notify-consumers.yml after the PyPI job
# (the checker pins that file by sha256), and a run lists a called workflow's jobs as "<caller job> / <called job>",
# e.g. "Notify consumer repos / Dispatch juniper-data-published (juniper-recurrence)". Printed, not judged.
_NOTIFY = (("pcalnon/juniper-data", "publish.yml"), "Notify consumer repos / ")
# The steps that do the checking or the upload: a job can succeed with one of them skipped, so each is judged too.
# Each entry is the names one step goes by, and exactly one must be there. The install step's name is a port's own; on
# main on 2026-11-30 it is "Verify TestPyPI install" (cascor's publish.yml, canopy, data, data-client, cascor-client,
# cascor-worker and juniper-ml's publish.yml), "Verify install from TestPyPI" (cascor's protocol, recurrence's three and
# juniper-ml's ci-tools, config-tools, doc-tools, observability and service-core) or "Verify install from TestPyPI
# (no-deps, version-only import)" (cascor's model and juniper-ml's model-core).
REQUIRED_STEPS = {
    "Publish to TestPyPI": (("Verify the dist against SHA256SUMS",), ("Publish to TestPyPI",), ("Verify TestPyPI serves exactly these files",)),
    "Verify the TestPyPI install": (("Verify TestPyPI install", "Verify install from TestPyPI", "Verify install from TestPyPI (no-deps, version-only import)"),),
    "Publish to PyPI": (
        ("Verify the dist against SHA256SUMS",),
        ("Verify TestPyPI still serves exactly these files",),
        ("Publish to PyPI",),
        ("Verify PyPI serves exactly these files",),
    ),
}
# docker pull's own two lines, each after the log's timestamp: "Digest: sha256:..." then "Status: ... for <image>".
# download-artifact's "Expected Digest: sha256:..." (the artifact zip's digest) sits mid-line and does not match.
_PULL = re.compile(r"^\S+ Digest: (sha256:[0-9a-f]{64})\s*\r?\n\S+ Status: (?:Downloaded newer image|Image is up to date) for (\S+)\s*$", re.MULTILINE)


class Report:
    """Collects the printed lines and the judged failures."""

    def __init__(self) -> None:
        self.lines: list[str] = []
        self.failures = 0

    def say(self, line: str) -> None:
        print(line, flush=True)
        self.lines.append(line)

    def judge(self, ok: bool, line: str) -> None:
        self.say(("PASS " if ok else "FAIL ") + line)
        if not ok:
            self.failures += 1


def gh_json(path: str) -> object:
    out = subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def gh_text(path: str) -> str:
    return subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout


def blob_sha(repo: str, path: str, ref: str) -> str | None:
    """The blob sha of ``path`` at ``ref``, or None when the file is not there."""
    done = subprocess.run(["gh", "api", f"repos/{repo}/contents/{path}?ref={ref}", "--jq", ".sha"], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 and done.stdout.strip() else None


def http_json(url: str, accept: str = "application/json") -> object | None:
    request = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept": accept})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:  # nosec B310 -- fixed https index hosts
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def tag_commit(repo: str, tag: str) -> str:
    ref = gh_json(f"repos/{repo}/git/ref/tags/{tag}")["object"]
    while ref["type"] == "tag":  # an annotated tag points at a tag object first
        ref = gh_json(f"repos/{repo}/git/tags/{ref['sha']}")["object"]
    return ref["sha"]


def read_sums(path: Path) -> dict[str, str]:
    sums: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        digest, sep, name = line.partition("  ")
        if not sep or not re.fullmatch(r"[0-9a-f]{64}", digest) or not name or name in sums:
            raise ValueError(f"SHA256SUMS line not '<sha256>  <name>' or repeated: {line!r}")
        sums[name] = digest
    if not sums:
        raise ValueError("SHA256SUMS names no file")
    return sums


def index_files(host: str, package: str, version: str) -> tuple[dict[str, str], list[str]] | None:
    """The index's files for the version, by name, and the names it marks yanked; None when it has no such version."""
    data = http_json(f"https://{host}/pypi/{package}/{version}/json")
    if data is None:
        return None
    files = {entry["filename"]: entry["digests"]["sha256"] for entry in data["urls"]}
    return files, sorted(entry["filename"] for entry in data["urls"] if entry.get("yanked"))


def provenance(host: str, package: str, version: str, filename: str) -> str:
    url = f"https://{host}/integrity/{package}/{version}/{urllib.parse.quote(filename)}/provenance"
    data = http_json(url, "application/vnd.pypi.integrity.v1+json")
    if data is None:
        return "no provenance"
    publishers = [bundle.get("publisher", {}) for bundle in data.get("attestation_bundles", [])]
    return "; ".join(f"repository={p.get('repository')} workflow={p.get('workflow')} environment={p.get('environment')}" for p in publishers) or "no publisher"


def run_checks(args: argparse.Namespace, out: Path, report: Report) -> None:
    # 1. The run ran a swept publisher: the tag holds the port's merge, the merge changed the workflow, and the tag's
    #    workflow is the merge's.
    sha = tag_commit(args.repo, args.tag)
    compare = gh_json(f"repos/{args.repo}/compare/{args.port_merge}...{sha}")
    report.judge(compare["status"] in ("ahead", "identical"), f"tag commit {sha[:12]} contains the port merge {args.port_merge} ({compare['status']}, ahead by {compare['ahead_by']})")
    wf_path = f".github/workflows/{args.workflow}"
    merge = gh_json(f"repos/{args.repo}/commits/{args.port_merge}")
    at_merge = blob_sha(args.repo, wf_path, merge["sha"])
    at_parent = blob_sha(args.repo, wf_path, merge["parents"][0]["sha"])
    at_tag = blob_sha(args.repo, wf_path, sha)
    report.judge(at_merge is not None and at_merge != at_parent, f"the port merge {merge['sha'][:12]} changed {wf_path} ({str(at_parent)[:12]} -> {str(at_merge)[:12]})")
    report.judge(at_tag is not None and at_tag == at_merge, f"{wf_path} at the tag is the port merge's ({str(at_tag)[:12]})")

    # 2. The release run and its jobs and steps.
    runs = gh_json(f"repos/{args.repo}/actions/workflows/{args.workflow}/runs?event=release&head_sha={sha}&per_page=50")["workflow_runs"]
    runs = [run for run in runs if run["head_branch"] == args.tag]
    if not runs:
        report.judge(False, f"no release run of {args.workflow} for {args.tag} on {sha[:12]}")
        return
    run = max(runs, key=lambda item: item["created_at"])
    report.say(f"run {run['id']} attempt {run['run_attempt']} of {len(runs)} release run(s): {run['status']} {run['conclusion']} ({run['created_at']} to {run['updated_at']})")
    jobs = gh_json(f"repos/{args.repo}/actions/runs/{run['id']}/jobs?filter=latest&per_page=100")["jobs"]
    by_name = {job["name"]: job for job in jobs}
    report.judge(len(by_name) == len(jobs), f"{len(jobs)} job(s), {len(by_name)} distinct name(s)")
    for name, want in EXPECTED_JOBS.items():
        job = by_name.get(name)
        got = job["conclusion"] if job else "absent"
        report.judge(got == want, f"job '{name}': {got} (expected {want})")
        steps = job["steps"] if job else []
        for step in steps:
            report.say(f"       step {step['number']:>2} {step['conclusion']}: {step['name']}")
        for names in REQUIRED_STEPS.get(name, ()):
            found = [step for step in steps if step["name"] in names]
            got_step = found[0]["conclusion"] if len(found) == 1 else f"{len(found)} step(s) so named"
            report.judge(got_step == "success", f"job '{name}' step '{' | '.join(names)}': {got_step}")
    for name in sorted(set(by_name) - set(EXPECTED_JOBS)):
        if (args.repo, args.workflow) == _NOTIFY[0] and name.startswith(_NOTIFY[1]):
            report.say(f"       job '{name}': {by_name[name]['conclusion']} (juniper-data's notify-consumers, allowed)")
            continue
        report.judge(False, f"job '{name}' is not one of the template's")

    # 3. The build's artifact and its SHA256SUMS.
    artifact = f"{args.package}-dist"
    dest = out / "artifact"
    subprocess.run(["gh", "run", "download", str(run["id"]), "--repo", args.repo, "-n", artifact, "-D", str(dest)], check=True)
    sums = read_sums(dest / "SHA256SUMS")
    for name, digest in sorted(sums.items()):
        found_files = [path for path in dest.rglob(name) if path.is_file()]
        got = sha256_of(found_files[0]) if len(found_files) == 1 else f"{len(found_files)} files named so"
        report.judge(got == digest, f"artifact {name}: {got} (SHA256SUMS {digest})")

    # 4. Each index serves exactly SHA256SUMS' files, none yanked.
    for label, host in _INDEXES.items():
        listing = index_files(host, args.package, args.version)
        if listing is None:
            report.judge(False, f"{label} has no {args.package} {args.version}")
            continue
        served, yanked = listing
        report.judge(served == sums, f"{label} serves {len(served)} file(s), equal to SHA256SUMS: {served == sums}")
        report.judge(not yanked, f"{label} marks none of them yanked: {yanked or 'none'}")
        for name in sorted(served):
            report.say(f"       {label} {name} {served[name]}; provenance: {provenance(host, args.package, args.version, name)}")

    # Printed, not judged: the image each upload job pulled for the publish action, with its digest.
    for name in _UPLOAD_JOBS:
        job = by_name.get(name)
        if job:
            log = gh_text(f"repos/{args.repo}/actions/jobs/{job['id']}/logs")
            pulled = [f"{image} at {digest}" for digest, image in _PULL.findall(log)]
            report.say(f"       '{name}' pulled: {pulled or 'no image pull found in its log'}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--repo", required=True, help="owner/name of the publishing repository")
    ap.add_argument("--tag", required=True, help="the Release's tag")
    ap.add_argument("--package", required=True, help="the distribution name on the indexes")
    ap.add_argument("--version", required=True, help="the version the tag publishes")
    ap.add_argument("--workflow", required=True, help="the publisher's workflow file name, e.g. publish.yml")
    ap.add_argument("--port-merge", required=True, help="the merge commit that swept this publisher")
    args = ap.parse_args()

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = _ROOT / "tmp" / "swept-release-check" / args.tag / stamp
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        print(f"REFUSED: {out} exists (each run writes a new directory)", file=sys.stderr)
        return 2
    report = Report()
    report.say(f"{stamp}: {args.repo} {args.tag} ({args.package} {args.version}, {args.workflow}); output: {out}")
    try:
        run_checks(args, out, report)
    except (subprocess.CalledProcessError, ValueError, KeyError, IndexError, TypeError, OSError) as error:  # OSError: URLError, timeouts, a missing file
        report.say(f"STOPPED: {type(error).__name__}: {error}")
        report.say("RESULT: ERROR (the checks above ran; the rest did not)")
        (out / "result.txt").write_text("\n".join(report.lines) + "\n", encoding="utf-8")
        return 2
    report.say(f"RESULT: {'PASS' if report.failures == 0 else 'FAIL (' + str(report.failures) + ')'}")
    (out / "result.txt").write_text("\n".join(report.lines) + "\n", encoding="utf-8")
    return 0 if report.failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
