#!/usr/bin/env python3
"""
Render the release notes of the six sibling-repo releases that follow phase 3 of the logging plan.

Each note's "What's New" is the package's own CHANGELOG section for the version, read from a git
ref of the sibling checkout and rendered by ``util/release_train/notes_render.py`` (the renderer
the release train's ceremony uses for the in-repo packages). The Overview, Upgrade Notes and Known
Issues are written here, in ``RELEASES``. Output: ``notes/releases/RELEASE_NOTES_<pkg>_v<version>.md``.

The two in-repo packages of the same batch (juniper-observability 0.5.1, juniper-service-core 0.9.1)
are archived by the ceremony itself and are not rendered here.

Usage (from the juniper-ml checkout root; the siblings must hold the ref, a tag by default):

    python3 util/ad-hoc/2026-12-30_render_logging_phase3_release_notes.py
    python3 util/ad-hoc/2026-12-30_render_logging_phase3_release_notes.py --ref juniper-canopy=origin/release/v0.12.0

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc — one-off
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md §3.1 (releases 3 to 8)
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "util" / "release_train"))

import notes_render  # noqa: E402

PLAN = "`notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md`"
DATE = "2026-12-30"
# What PyPI served when the six Releases were cut (2026-12-30, about 10:45Z). juniper-logging 0.2.0 was published at 09:40Z.
OBS_051 = "On 2026-12-30 PyPI serves juniper-observability 0.5.0; 0.5.1 (Release `juniper-observability-v0.5.1`, cut 2026-12-30) waits at its `pypi` gate."
OBS_051_SC_091 = "On 2026-12-30 PyPI serves juniper-observability 0.5.0 and juniper-service-core 0.9.0; 0.5.1 and 0.9.1 (Releases `juniper-observability-v0.5.1` and `juniper-service-core-v0.9.1`, cut 2026-12-30) wait at their `pypi` gates."
MODEL_031 = "On 2026-12-30 PyPI serves juniper-cascor-model 0.3.0; 0.3.1 (Release `juniper-cascor-model-v0.3.1`, cut 2026-12-30) waits at its `pypi` gate."

RELEASES = [
    {
        "pkg": "juniper-cascor-model",
        "version": "0.3.1",
        "bump": "patch",
        "repo": "juniper-cascor",
        "tag": "juniper-cascor-model-v0.3.1",
        "changelog": "juniper-cascor-model/CHANGELOG.md",
        "overview": f"`juniper-cascor-model` v0.3.1 is a patch that lets juniper-logging 0.2.x install beside the package: the requirement is `juniper-logging>=0.1.1,<0.3.0`, where 0.3.0 capped `<0.2.0`. It is release 3 of the nine that follow phase 3 of juniper-ml's logging plan ({PLAN} §3.1). The package also gains one constant that nothing in it reads. `CandidateUnit` trains as in 0.3.0.",
        "breaking": "NO",
        "upgrade": [
            "`pip install -U juniper-cascor-model` moves the package and nothing else: the floor is unchanged, so pip keeps the juniper-logging the environment holds. To move to the 0.2 line afterwards, `pip install -U juniper-logging`.",
            "With juniper-logging 0.2.x installed, an unset mode is `12factor` under systemd only when `JOURNAL_STREAM` names the process's own stdout or stderr. A process that merely inherited `INVOCATION_ID` (an IDE terminal, an agent session, a `nohup` launch) defaults to `custom` and writes its log file. A mode named by any route still outranks the default.",
        ],
        "rollback": "`pip install juniper-cascor-model==0.3.0` (which needs `juniper-logging<0.2.0`).",
        "known": ["None known at time of release."],
    },
    {
        "pkg": "juniper-cascor",
        "version": "0.17.1",
        "bump": "patch",
        "repo": "juniper-cascor",
        "tag": "v0.17.1",
        "changelog": "CHANGELOG.md",
        "overview": f"`juniper-cascor` v0.17.1 is a patch, release 4 of the nine that follow phase 3 of juniper-ml's logging plan ({PLAN} §3.1). It lets juniper-logging 0.2.x install beside the service (`juniper-logging>=0.1.1,<0.3.0`, where 0.17.0 capped `<0.2.0`), and it carries the one other change merged since 0.17.0: a trained candidate whose largest weight or bias exceeds 20 is refused by the local and the remote result check alike (juniper-cascor#856).",
        "breaking": "NO in the API. A candidate with a weight or bias above 20 is now refused; 0.17.0 accepted up to 100 remotely and 1000 locally",
        "upgrade": [
            "`pip install -U juniper-cascor` keeps the juniper-logging the environment holds (the floor is unchanged). To move to the 0.2 line afterwards, `pip install -U juniper-logging juniper-observability`: juniper-cascor requires `juniper-observability>=0.4.4`, and 0.5.0 caps `juniper-logging<0.2.0`, so the environment needs juniper-observability 0.5.1 (or one below 0.5.0, which does not depend on juniper-logging).",
            "The image runs juniper-logging 0.1.2 (both locks pin it), so its default mode is unchanged.",
            "No measured run comes near the new weight bound: the largest weight across the golden and unit suites, the service at the REST defaults and the direct CLI spiral run was 2.4 (design note `notes/JUNIPER_2026-12-29_JUNIPER-CASCOR_CANDIDATE-WEIGHT-BOUND.md` in juniper-cascor).",
        ],
        "rollback": "`pip install juniper-cascor==0.17.0`, or pin the `0.17.0` image.",
        "known": [
            OBS_051,
            "A refused candidate still stalls its round (300 s locally; remotely the worker drops out of the pool), as in 0.17.0.",
            "The fix for security audit finding SEC-F35 (juniper-cascor#863: `GET /v1/health/live` returned an exception's text in its 503 body) merged after this release's commit and is not in 0.17.1.",
        ],
    },
    {
        "pkg": "juniper-cascor-worker",
        "version": "0.10.0",
        "bump": "minor",
        "repo": "juniper-cascor-worker",
        "tag": "v0.10.0",
        "changelog": "CHANGELOG.md",
        "overview": f"`juniper-cascor-worker` v0.10.0 is PR 3.4 of juniper-ml's logging plan ({PLAN}), release 5 of the nine in its §3.1. The CLI sets logging up through juniper-logging instead of `logging.basicConfig`: `--log-level` takes the whole level table, `JUNIPER_CASCOR_WORKER_LOG_<PARAM>` and `JUNIPER_LOG_<PARAM>` set every logging parameter, and records go to stdout in juniper-logging's line. The wire protocol is unchanged.",
        "breaking": "YES for anything that reads the worker's output (stdout, not stderr; a different line). NO in the wire protocol",
        "upgrade": [
            "A reader of the worker's output must read **stdout** and the line `[file: function:line] (2026-12-30T03:59:59.045Z) [LEVEL] message`. It was stderr and `2026-12-30 03:59:59,045 [LEVEL] logger.name: message`.",
            "Outside a container, Kubernetes or a journal-connected unit the worker now also writes `cascor-worker.<pid>.log` under `$XDG_STATE_HOME/juniper/cascor-worker/logs`. `JUNIPER_CASCOR_WORKER_LOG_MODE=12factor` keeps it to stdout.",
            "Code that imported `constants.VALID_LOG_LEVELS`, `constants.LOG_FORMAT` or `constants.CANDIDATE_UNIT_LOG_LEVEL` must use juniper-logging's table.",
        ],
        "rollback": "`pip install juniper-cascor-worker==0.9.0`, or pin the `0.9.0` image.",
        "known": [
            "`pip install -U juniper-cascor-worker` keeps juniper-cascor-model 0.3.0 where it is installed (the floor is `>=0.3.0`), and 0.3.0 caps `juniper-logging<0.2.0`. juniper-logging 0.2.x installs beside the worker only with juniper-cascor-model 0.3.1.",
            MODEL_031,
            "The image runs juniper-logging 0.1.2 and juniper-cascor-model 0.3.0 (both locks pin them).",
        ],
    },
    {
        "pkg": "juniper-data",
        "version": "0.19.0",
        "bump": "minor",
        "repo": "juniper-data",
        "tag": "v0.19.0",
        "changelog": "CHANGELOG.md",
        "overview": f"`juniper-data` v0.19.0 is PR 3.2 of juniper-ml's logging plan ({PLAN}), release 6 of the nine in its §3.1. The service logs through juniper-logging (by way of juniper-observability 0.5.x): two modes, the whole level table, and `JUNIPER_LOG_*` reaching the service. Its logging defaults change, which is the breaking part. No generator changes and no `generator_version` moves: `equities` stays at `5.0.0`, `equities_seq` at `6.0.0` and `arc_agi` at `4.0.0`, so every `dataset_id` is unchanged.",
        "breaking": "YES, in the logging defaults: records go to stdout in a different line, `Settings.log_level` and `log_format` default to `None`, and an unknown level or format stops startup. NO in the REST API or the NPZ contract",
        "upgrade": [
            "A reader of the service's log must read **stdout** and juniper-logging's line; records went to stderr as `<asctime> [<LEVEL>] <logger>: <message>`.",
            "Check every `JUNIPER_DATA_LOG_LEVEL`, `JUNIPER_DATA_LOG_FORMAT` and `--log-level` value against the table (TRACE, VERBOSE, DEBUG, INFO, STATUS, AUDIT, WARNING, ERROR, CRITICAL, FATAL; `text` or `json`). A value outside it was read as INFO or text and now stops startup.",
            "Code that reads `Settings.log_level` or `Settings.log_format` gets `None` when neither is set; the effective level is juniper-logging's to resolve.",
            "A deployment that relied on the image's `JUNIPER_DATA_LOG_LEVEL=INFO` outranking `JUNIPER_LOG_LEVEL` must set `JUNIPER_DATA_LOG_LEVEL` itself.",
            "Outside a container the service now also writes `data.<pid>.log` under `$XDG_STATE_HOME/juniper/data/logs`. `JUNIPER_DATA_LOG_MODE=12factor` keeps it to stdout.",
        ],
        "rollback": "`pip install 'juniper-data[api]==0.18.1'`, or pin the `0.18.1` image.",
        "known": [
            "`juniper-data[api]` requires `juniper-observability>=0.5.0,<0.6.0`, and 0.5.0 caps `juniper-logging<0.2.0`. juniper-logging 0.2.x installs beside the service only with juniper-observability 0.5.1 and juniper-service-core 0.9.1 (or a service-core below 0.9.0, which does not depend on juniper-logging).",
            OBS_051_SC_091,
            "The fix for security audit finding SEC-F35 (juniper-data#591: `GET /v1/health/live` returned an exception's text, for a missing storage directory the configured path, in its 503 body) merged after this release's commit and is not in 0.19.0.",
            "The image runs juniper-logging 0.1.2, juniper-observability 0.5.0 and juniper-service-core 0.9.0 (`requirements.lock`).",
        ],
    },
    {
        "pkg": "juniper-recurrence",
        "version": "0.11.0",
        "bump": "minor",
        "repo": "juniper-recurrence",
        "tag": "juniper-recurrence-v0.11.0",
        "changelog": "juniper-recurrence/CHANGELOG.md",
        "is_security": False,
        "overview": f"`juniper-recurrence` v0.11.0 (the application) is PR 3.3 of juniper-ml's logging plan ({PLAN}), release 7 of the nine in its §3.1. The service logs through juniper-logging with or without the `[observability]` extra. It also carries two changes that are not part of the logging plan: `juniper-recurrence serve` binds `127.0.0.1` by default (SEC-F28, juniper-recurrence#288), and the image lock pins a fixed `certifi` and `urllib3` (SEC-F24, juniper-recurrence#287). `juniper-recurrence-model` and `juniper-recurrence-client` are not released with it.",
        "breaking": "YES: `serve` binds `127.0.0.1` by default (was `0.0.0.0`), records go to stdout in a different line, `Settings.log_level` and `log_format` default to `None`, and an unknown level or format stops startup. NO in the REST API",
        "upgrade": [
            "**A host install that other machines reach must set `JUNIPER_RECURRENCE_HOST=0.0.0.0` or pass `--host 0.0.0.0`.** The image is unchanged: its Dockerfile sets the variable, as does juniper-deploy's compose file.",
            "A reader of the service's log must read **stdout** and juniper-logging's line; records went to stderr as `<asctime> [<LEVEL>] <logger>: <message>`.",
            "Check every `JUNIPER_RECURRENCE_LOG_LEVEL` and `_LOG_FORMAT` value, and the YAML's `service:` block, against the table (TRACE, VERBOSE, DEBUG, INFO, STATUS, AUDIT, WARNING, ERROR, CRITICAL, FATAL; `text` or `json`). A value outside it was read as INFO or text and now stops startup.",
            "`logging_config.init_logging` returns juniper-logging's `LoggingSetup`; it returned `None`.",
            "The `[observability]` extra now requires `juniper-observability[prometheus]>=0.5.0,<0.6.0` (was `>=0.4.2,<0.5.0`).",
        ],
        "rollback": "`pip install juniper-recurrence==0.10.0`, or pin the `0.10.0` image.",
        "known": [
            "**`juniper-ml[recurrence]` does not resolve 0.11.0 yet.** juniper-ml 0.12.1 caps `juniper-recurrence<0.11.0`; juniper-ml 0.13.0 widens it.",
            "juniper-observability 0.5.0 caps `juniper-logging<0.2.0`, so with the `[observability]` extra juniper-logging 0.2.x installs beside the service only with juniper-observability 0.5.1.",
            OBS_051,
            "The image runs juniper-logging 0.1.2, juniper-observability 0.5.0, juniper-service-core 0.7.2 and juniper-recurrence-model 0.8.0 (`juniper-recurrence/requirements.lock`).",
        ],
    },
    {
        "pkg": "juniper-canopy",
        "version": "0.12.0",
        "bump": "minor",
        "repo": "juniper-canopy",
        "tag": "v0.12.0",
        "changelog": "CHANGELOG.md",
        "overview": f"`juniper-canopy` v0.12.0 is PR 3.1 of juniper-ml's logging plan ({PLAN}), release 8 of the nine in its §3.1, and the last service to move: canopy's logging runs on juniper-logging. It also carries the Candidate Nodes card's \"Candidate Weights Kept\" setting, cascor's `candidate_weight_selection` (juniper-canopy#884), and it admits juniper-observability 0.5.x, which 0.11.0 capped out.",
        "breaking": "YES, in logging: one `juniper_canopy.<pid>.log` replaces `logs/system.log`, `logs/training.log` and `logs/ui.log`; the image writes no log file; the per-handler levels are gone; an unknown level name is an error. NO in the REST or WebSocket API",
        "upgrade": [
            "A reader of `logs/system.log`, `logs/training.log` or `logs/ui.log` must read `juniper_canopy.<pid>.log` under `$XDG_STATE_HOME/juniper/juniper-canopy/logs` (custom mode), or stdout (12-factor mode: the image, Kubernetes, a journal-connected unit). A text record no longer names its category; a JSON record does, in `logger`.",
            "Remove `CASCOR_CONSOLE_LOG_LEVEL`, `CASCOR_FILE_LOG_LEVEL` and the `console.level` / `file.level` keys of `conf/app_config.yaml`: a process has one level. The `logging` section is six flat keys (`level`, `mode`, `format`, `console`, `dir`, `file`).",
            "Check every level value against the table; an unknown name was read as INFO and is now an error.",
            "Canopy no longer rotates its application log: each process writes one file, and a restart starts a new one. Prune the log directory by other means.",
            "The audit log stays `logs/audit.log` in custom mode and goes to stdout, marked `[audit]`, in 12-factor mode.",
            "A deployment that relied on the image's `JUNIPER_CANOPY_LOG_LEVEL=INFO` outranking `JUNIPER_LOG_LEVEL` must set `JUNIPER_CANOPY_LOG_LEVEL` itself.",
        ],
        "rollback": "`pip install juniper-canopy==0.11.0` (which needs `juniper-observability<0.5.0`), or pin the `0.11.0` image.",
        "known": [
            "juniper-observability 0.5.0 caps `juniper-logging<0.2.0`, so juniper-logging 0.2.x installs beside canopy only with juniper-observability 0.5.1. The image runs juniper-logging 0.1.2 and juniper-observability 0.5.0 (`requirements.lock`).",
            OBS_051,
            "juniper-ml's five end-to-end drivers were not rerun against 0.12.0. Their needles were checked against the new record levels by inspection only.",
            "Against a juniper-cascor older than juniper-cascor#836, \"Candidate Weights Kept\" shows Last epoch, and an apply drops the key and reports it in `skipped`.",
        ],
    },
]


def _git_show(repo_dir: Path, ref: str, path: str) -> str:
    return subprocess.run(["git", "-C", str(repo_dir), "show", f"{ref}:{path}"], check=True, capture_output=True, text=True).stdout


def _version_section_as_unreleased(changelog: str, version: str) -> str:
    """The CHANGELOG with its FIRST ``## [<version>]`` heading renamed ``[Unreleased]`` and the real, empty
    ``[Unreleased]`` heading dropped, so ``notes_render.parse_unreleased`` reads the version's section.
    canopy's CHANGELOG also holds a 2025 section of the same number; the first one is the release."""
    heading = re.compile(rf"^## \[{re.escape(version)}\].*$", re.MULTILINE)
    match = heading.search(changelog)
    if match is None:
        raise SystemExit(f"no '## [{version}]' heading in the CHANGELOG")
    head = re.sub(r"^## \[Unreleased\][^\n]*\n", "", changelog[: match.start()], flags=re.MULTILINE)
    return head + "## [Unreleased]" + changelog[match.end() :]


def render(rel: dict, ecosystem_root: Path, ref: str) -> str:
    repo_dir = ecosystem_root / rel["repo"]
    changelog = _git_show(repo_dir, ref, rel["changelog"])
    sections = notes_render.parse_unreleased(_version_section_as_unreleased(changelog, rel["version"]))
    if not sections:
        raise SystemExit(f"{rel['pkg']}: the [{rel['version']}] section of {rel['changelog']} at {ref} is empty")
    base = f"https://github.com/pcalnon/{rel['repo']}/blob/{rel['tag']}"
    text = notes_render.render_notes(rel["pkg"], rel["version"], bump=rel["bump"], release_date=DATE, sections=sections, is_security=rel.get("is_security"), repo_root=REPO_ROOT, link_base=base, changelog_url=f"{base}/{rel['changelog']}", final=True)

    overview = re.compile(r"(## Overview\n\n).*?(\n\n---\n)", re.DOTALL)
    assert overview.search(text), rel["pkg"]
    text = overview.sub(lambda m: m.group(1) + rel["overview"] + m.group(2), text, count=1)

    breaking = re.compile(r"^- \*\*Breaking changes:\*\* .*$", re.MULTILINE)
    assert breaking.search(text), rel["pkg"]
    text = breaking.sub(lambda m: f"- **Breaking changes:** {rel['breaking']}", text, count=1)
    package = re.compile(r"^(- \*\*Package:\*\* .*)$", re.MULTILINE)
    assert package.search(text), rel["pkg"]
    text = package.sub(lambda m: f"{m.group(1)}, tag `{rel['tag']}` on pcalnon/{rel['repo']}", text, count=1)

    upgrade = "## Upgrade Notes\n\n" + "\n".join(f"- {line}" for line in rel["upgrade"]) + f"\n\n### Rollback Instructions\n\n{rel['rollback']}\n\n---\n\n"
    known = re.compile(r"## Known Issues\n\n.*?(\n\n---\n)", re.DOTALL)
    assert known.search(text), rel["pkg"]
    text = known.sub(lambda m: upgrade + "## Known Issues\n\n" + "\n".join(f"- {line}" for line in rel["known"]) + m.group(1), text, count=1)

    links = f"- [GitHub Release](https://github.com/pcalnon/{rel['repo']}/releases/tag/{rel['tag']})\n- [PyPI](https://pypi.org/project/{rel['pkg']}/{rel['version']}/)\n"
    archive = re.compile(r"^- Archive target: .*\n", re.MULTILINE)
    assert archive.search(text), rel["pkg"]
    return archive.sub(lambda m: links + m.group(0), text, count=1)


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--ecosystem-root", default=str(REPO_ROOT.parent), help="directory holding the sibling checkouts (default: the checkout's parent)")
    parser.add_argument("--ref", action="append", default=[], metavar="PKG=REF", help="read PKG's CHANGELOG at REF instead of its release tag (repeatable)")
    parser.add_argument("--package", action="append", default=[], metavar="PKG", help="render only PKG (repeatable)")
    args = parser.parse_args(argv)
    refs = dict(item.split("=", 1) for item in args.ref)
    for rel in RELEASES:
        if args.package and rel["pkg"] not in args.package:
            continue
        out = REPO_ROOT / notes_render.archive_relpath(rel["pkg"], rel["version"])
        out.write_text(render(rel, Path(args.ecosystem_root), refs.get(rel["pkg"], rel["tag"])), encoding="utf-8")
        print(f"wrote {out.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
