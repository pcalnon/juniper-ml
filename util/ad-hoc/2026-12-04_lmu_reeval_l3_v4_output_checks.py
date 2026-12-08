#!/usr/bin/env python3
"""
LMU skill-study reevaluation arc, line L3 follow-up (figure V4): the output checks C8 to C10 of V4's decision rules,
which compare L3 evidence directories file by file.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: line L3, figure V4)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py (``figures --only V4``; its VOLATILE_KEYS are read from
         it without running it); notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md (V4's
         row and decision rule (8)); reports/2026-12-03_lmu-skill-reevaluation/l3/

Subcommands
-----------
``untouched``  C9. BEFORE is a copy of the evidence directory taken before a ``figures --only`` run, AFTER the directory
               after it. Every file other than the redrawn figure's outputs and ``manifest.json`` must be byte-identical,
               and ``manifest.json`` may differ only under ``figures.<FIGURE>`` and in the redrawn files' ``outputs``
               entries: the manifest's text with those entries removed must be identical too.
``rerun``      C8. Two ``figures --only`` runs of one figure: its PNG byte-identical, its JSON equal once the volatile keys
               (times, CPU) are dropped.
``full``       C10. A full ``figures`` run (no ``--only``) against the evidence directory: every PNG, DOT and Mermaid
               file byte-identical; every JSON equal once the volatile keys and the script's own sha256 are dropped; the
               manifest compared the same way, without ``out_dir``, the hashes of its JSON outputs (they embed times)
               and the ``partial_run`` records of figures redrawn alone. ``--drop-plan-sha`` (added POST HOC, after the first
               comparison showed it) also drops ``plan.sha256`` and ``plan.matches_written_against``: the outputs record
               the plan's sha256 when they were generated, and the plan moved from v0.5 to v0.6 after L3's first run.

Each subcommand prints a JSON report, writes it with ``--out`` and exits 0 when the check passes.

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B \
        util/ad-hoc/2026-12-04_lmu_reeval_l3_v4_output_checks.py untouched BEFORE AFTER --figure V4 \
        --redrawn v4_dead_mode_map.png v4_dead_mode_map.json
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import time
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
L3_SCRIPT = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_l3_topology_viz.py"
#: Files the ``figures`` subcommand does not write (``index`` and ``compare --out`` do): absent from a figures-only run.
NOT_WRITTEN_BY_FIGURES = frozenset({"survey_index.json", "determinism_check.json"})
#: The Phase-1 pre-registration this script records (v1.1; written against v1.0: COMMON_RULES.md; the review's L3V4R-9). Recorded, not
#: enforced: the checks read no study data, only the L3 outputs and main's copies of them.
PREREG = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_VERSION = "v1.1"
PREREG_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"
BYTE_COMPARED = (".png", ".dot", ".mmd")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path) -> str:
    resolved = path.resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def volatile_keys() -> frozenset[str]:
    """VOLATILE_KEYS as the L3 script defines it, read from its source (the script is not run or imported)."""
    tree = ast.parse(L3_SCRIPT.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "VOLATILE_KEYS" for t in node.targets):
            call = node.value
            if isinstance(call, ast.Call) and call.args:
                return frozenset(ast.literal_eval(call.args[0]))
    raise SystemExit(f"VOLATILE_KEYS not found in {rel(L3_SCRIPT)}")


def load(path: Path) -> Any:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def strip(node: Any, drop: frozenset[str], drop_script_sha: bool, drop_plan_sha: bool = False) -> Any:
    """``node`` without the keys in ``drop`` (at any depth) and, optionally, without ``script.sha256`` and without
    ``plan.sha256`` and ``plan.matches_written_against``."""
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if key in drop:
                continue
            if drop_script_sha and key == "script" and isinstance(value, dict):
                value = {k: v for k, v in value.items() if k != "sha256"}
            if drop_plan_sha and key == "plan" and isinstance(value, dict):
                value = {k: v for k, v in value.items() if k not in ("sha256", "matches_written_against")}
            out[key] = strip(value, drop, drop_script_sha, drop_plan_sha)
        return out
    if isinstance(node, list):
        return [strip(value, drop, drop_script_sha, drop_plan_sha) for value in node]
    return node


def diff_paths(a: Any, b: Any, path: str = "") -> list[str]:
    """Every path at which two JSON values differ (a key present on one side only counts as a difference)."""
    if isinstance(a, dict) and isinstance(b, dict):
        out: list[str] = []
        for key in sorted(set(a) | set(b)):
            sub = f"{path}.{key}" if path else str(key)
            out += diff_paths(a[key], b[key], sub) if key in a and key in b else [sub]
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [path]
        out = []
        for i, (x, y) in enumerate(zip(a, b)):
            out += diff_paths(x, y, f"{path}[{i}]")
        return out
    return [] if a == b else [path]


def files_in(directory: Path) -> set[str]:
    return {p.name for p in directory.iterdir() if p.is_file()}


def finish(report: dict[str, Any], out: str | None) -> int:
    report["generated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    report["script"] = {"path": rel(Path(__file__)), "sha256": sha256_file(Path(__file__))}
    actual = sha256_file(PREREG) if PREREG.is_file() else None
    report["prereg"] = {"path": rel(PREREG), "version": PREREG_VERSION, "sha256": PREREG_SHA256, "actual_sha256": actual, "matches": actual == PREREG_SHA256}
    text = json.dumps(report, indent=1, sort_keys=True) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    print(text, end="")
    return 0 if report["pass"] else 1


def without_entries(manifest: dict[str, Any], figure: str, redrawn: set[str]) -> dict[str, Any]:
    out = json.loads(json.dumps(manifest))
    out.get("figures", {}).pop(figure, None)
    for name in redrawn:
        out.get("outputs", {}).pop(name, None)
    return out


def cmd_untouched(args: argparse.Namespace) -> int:
    before, after = Path(args.before).resolve(), Path(args.after).resolve()
    redrawn = set(args.redrawn)
    files: dict[str, dict[str, Any]] = {}
    for name in sorted(files_in(before) | files_in(after)):
        if name in redrawn or name == "manifest.json":
            continue
        a, b = before / name, after / name
        sha_a = sha256_file(a) if a.is_file() else None
        sha_b = sha256_file(b) if b.is_file() else None
        files[name] = {"before": sha_a, "after": sha_b, "byte_equal": sha_a is not None and sha_a == sha_b}
    manifest_a, manifest_b = load(before / "manifest.json"), load(after / "manifest.json")
    paths = diff_paths(manifest_a, manifest_b)
    allowed = [f"figures.{args.figure}"] + [f"outputs.{name}" for name in sorted(redrawn)]
    outside = [p for p in paths if not any(p == q or p.startswith((q + ".", q + "[")) for q in allowed)]
    text_a = json.dumps(without_entries(manifest_a, args.figure, redrawn), indent=1, sort_keys=True)
    text_b = json.dumps(without_entries(manifest_b, args.figure, redrawn), indent=1, sort_keys=True)
    report = {
        "check": "C9: every file of the evidence directory other than the redrawn figure's outputs and manifest.json byte-identical before and after a figures --only run; manifest.json changed only in figures.<FIGURE> and the redrawn files' outputs entries",
        "before": rel(before),
        "after": rel(after),
        "figure": args.figure,
        "redrawn": {name: {"before": sha256_file(before / name) if (before / name).is_file() else None, "after": sha256_file(after / name) if (after / name).is_file() else None} for name in sorted(redrawn)},
        "files": files,
        "manifest": {"before": sha256_file(before / "manifest.json"), "after": sha256_file(after / "manifest.json"), "diff_paths": paths, "diff_outside_allowed": outside, "text_without_those_entries_equal": text_a == text_b},
        "pass": all(v["byte_equal"] for v in files.values()) and not outside and text_a == text_b,
    }
    return finish(report, args.out)


def cmd_rerun(args: argparse.Namespace) -> int:
    a, b = Path(args.a).resolve(), Path(args.b).resolve()
    drop = volatile_keys()
    png_a, png_b = sha256_file(a / args.png), sha256_file(b / args.png)
    paths = diff_paths(strip(load(a / args.json), drop, False), strip(load(b / args.json), drop, False))
    report = {
        "check": "C8: two figures --only runs of one figure: PNG byte-identical, JSON equal once the volatile keys are dropped",
        "a": rel(a),
        "b": rel(b),
        "png": {"name": args.png, "a": png_a, "b": png_b, "byte_equal": png_a == png_b},
        "json": {"name": args.json, "volatile_keys_dropped": sorted(drop), "diff_paths": paths},
        "pass": png_a == png_b and not paths,
    }
    return finish(report, args.out)


def normalized_manifest(manifest: dict[str, Any], drop: frozenset[str], drop_plan_sha: bool) -> Any:
    out = json.loads(json.dumps(manifest))
    out.pop("out_dir", None)
    out["outputs"] = {name: entry for name, entry in (out.get("outputs") or {}).items() if not name.endswith(".json")}
    for entry in (out.get("figures") or {}).values():
        if isinstance(entry, dict):
            entry.pop("partial_run", None)
    return strip(out, drop, True, drop_plan_sha)


def cmd_full(args: argparse.Namespace) -> int:
    committed, full = Path(args.committed).resolve(), Path(args.full).resolve()
    drop = volatile_keys()
    files: dict[str, str] = {}
    for name in sorted(files_in(committed) | files_in(full)):
        a, b = committed / name, full / name
        if not b.is_file():
            files[name] = "NOT WRITTEN BY figures (expected)" if name in NOT_WRITTEN_BY_FIGURES else "MISSING from the full run"
        elif not a.is_file():
            files[name] = "ONLY in the full run"
        elif name.endswith(BYTE_COMPARED):
            files[name] = "BYTE-EQUAL" if sha256_file(a) == sha256_file(b) else "DIFFERENT"
        elif name == "manifest.json":
            paths = diff_paths(normalized_manifest(load(a), drop, args.drop_plan_sha), normalized_manifest(load(b), drop, args.drop_plan_sha))
            files[name] = "EQUAL (normalized)" if not paths else "DIFFERENT: " + ", ".join(paths[:12])
        elif name.endswith(".json"):
            paths = diff_paths(strip(load(a), drop, True, args.drop_plan_sha), strip(load(b), drop, True, args.drop_plan_sha))
            files[name] = ("EQUAL (volatile keys, script sha256 and plan sha256 dropped)" if args.drop_plan_sha else "EQUAL (volatile keys and script sha256 dropped)") if not paths else "DIFFERENT: " + ", ".join(paths[:12])
        else:
            files[name] = "BYTE-EQUAL" if sha256_file(a) == sha256_file(b) else "DIFFERENT"
    ok = all(v.startswith(("BYTE-EQUAL", "EQUAL", "NOT WRITTEN BY figures")) for v in files.values())
    report = {
        "check": "C10: a full figures run against the evidence directory: PNG, DOT and Mermaid byte-identical; JSON equal once volatile keys and the script's sha256 are dropped; the manifest normalized the same way (without out_dir, its JSON outputs' hashes and partial_run records)",
        "committed": rel(committed),
        "full": rel(full),
        "volatile_keys_dropped": sorted(drop),
        "plan_sha256_dropped": bool(args.drop_plan_sha),
        "files": files,
        "pass": ok,
    }
    return finish(report, args.out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    untouched = sub.add_parser("untouched", help="C9: before and after a figures --only run")
    untouched.add_argument("before")
    untouched.add_argument("after")
    untouched.add_argument("--figure", required=True)
    untouched.add_argument("--redrawn", nargs="+", required=True, help="the redrawn figure's output files")
    untouched.add_argument("--out", default=None)
    rerun = sub.add_parser("rerun", help="C8: two figures --only runs of one figure")
    rerun.add_argument("a")
    rerun.add_argument("b")
    rerun.add_argument("--png", required=True)
    rerun.add_argument("--json", required=True)
    rerun.add_argument("--out", default=None)
    full = sub.add_parser("full", help="C10: a full figures run against the evidence directory")
    full.add_argument("committed")
    full.add_argument("full")
    full.add_argument("--drop-plan-sha", action="store_true", help="POST HOC: also drop plan.sha256 and plan.matches_written_against (the plan moved from v0.5 to v0.6 after L3's first run)")
    full.add_argument("--out", default=None)
    args = parser.parse_args(argv)
    if args.cmd == "untouched":
        return cmd_untouched(args)
    if args.cmd == "rerun":
        return cmd_rerun(args)
    return cmd_full(args)


if __name__ == "__main__":
    raise SystemExit(main())
