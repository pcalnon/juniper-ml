#!/usr/bin/env python3
"""
LMU skill-study reevaluation arc, line L3 (topology visualisation, plan Part 8): the figure prototype (V1 to V7) and the
package-index re-read behind the line note's tool survey.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: line L3, topology visualisation)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 8: the specification);
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md (this line's note);
         util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (activate(), load_harness(), archive_paths());
         util/ad-hoc/2026-12-01_lmu_equities_harness.py (the study harness, loaded through load_harness())

Subcommands
-----------
``figures``  Activates the pinned environment (juniper-recurrence-model 0.6.0 and the hash-verified app, model-core,
             data-client and harness files) BEFORE numpy loads, verifies the extracted study archive, and writes under
             reports/2026-12-03_lmu-skill-reevaluation/l3/ (or ``--out-dir``) one PNG per figure plus the JSON behind it:

             * V1  the architecture, from an instrumented fit + predict of one study cell (array shapes recorded),
                   checked against ``describe_topology()``; Graphviz DOT and Mermaid text generated from the same
                   record, the PNG rendered by the host's ``dot``;
             * V2  the shifted Legendre basis of the paper's equation (3) at d 12 (its Figure 1), and the model's own
                   impulse response decoded through equation (3) at several theta', compared with the ideal delay (DC
                   gain, centroid, transfer-function error), every number by two independent paths;
             * V3  each mode's impulse response at the study's theta values for gaps of 1 and 3 days: the eigenmodes
                   of A and the memory columns (Legendre orders), the model's rollout against a scipy.linalg.expm
                   reference;
             * V4  the dead-mode map, drawn ONLY from L0's N7 JSON (reports/2026-12-03_lmu-skill-reevaluation/l0/);
                   PENDING when that table does not exist or its shape is not recognised;
             * V5  the memory trajectories of every feature over one real equities window (states scaled per feature;
                   no input value or state is written to any file, only hashes, identifiers, dates and gap counts);
             * V6  linear readout weights as a feature by Legendre-order heatmap, and for RFF readouts the mean absolute
                   gradient of the prediction with respect to each standardised memory column over the eval rows, for
                   study cells first reproduced bit for bit against the study's stored S1 records;
             * V7  PENDING (drawn from L5's T3.2 fits, Phase 2).

             The decision rules (dataset, window, cells, tolerances) were written before any figure was computed; they
             are stated in this line's note.
``index``    Re-reads the package index for every tool the survey names (PyPI's JSON API, the npm registry for
             mermaid-cli, GitLab's API for the Graphviz toolkit, two source files on GitHub for claims no index carries)
             with curl and a generic User-Agent; records each fetch's UTC time, HTTP status and sha256, and writes
             survey_index.json. The raw documents stay under tmp/reeval/l3/index/.
``compare``  Compares two output directories: PNG/DOT/MMD byte for byte and JSON after dropping volatile keys (times,
             durations, the manifest's own directory and its hashes of the time-stamped JSON files), so a review
             re-run can be checked against the committed outputs; survey_index.json (written by ``index``) and
             determinism_check.json (written by ``compare --out``) are not compared.

Every output records the plan's sha256 (line L3 is not gated by the Phase-1 pre-registration, whose PR-8.1 names LD,
L0 and L1; the orchestrator's instruction for L3 is to record the plan's sha256 instead) and activate()'s record.

Run from the checkout root, at one BLAS thread (activate()'s default):

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -I -B \
        util/ad-hoc/2026-12-03_lmu_reeval_l3_topology_viz.py figures
"""

from __future__ import annotations

import argparse
import functools
import gzip
import hashlib
import importlib.util
import json
import math
import platform
import re
import resource
import shutil
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"
PLAN = REPO / "notes" / "JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md"
#: The plan's sha256 (v0.5) when this script was written. Recorded beside the actual one; L3 does not refuse on a change.
PLAN_SHA256_WRITTEN_AGAINST = "7a63ae7521b144c4078f3014958f32d8e3388e81c39f5e92c740b642cc790e59"
REEVAL = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation"
OUT_DEFAULT = REEVAL / "l3"
L0_DIR = REEVAL / "l0"
STUDY = REPO / "reports" / "2026-12-01_lmu-equities-skill-study"
SCRATCH = REPO / "tmp" / "reeval" / "l3"
INDEX_RAW = SCRATCH / "index"
#: A generic client name: no project, owner or host detail leaves this machine.
USER_AGENT = "pkg-index-reader/1.0"
PREREG = {
    "checked": False,
    "reason": "line L3 is not among the lines the Phase-1 pre-registration gates (its PR-8.1 names LD, L0 and L1); per the orchestrator's instruction of 2026-12-03 this script records the plan's sha256 and activate()'s record instead",
}

#: The study's 12 development datasets (study README, "Reproduce").
DEV_DATASETS = tuple(f"{u}_{w}_lb{lb}" for u in ("aapl", "megacap5", "sector5") for w in ("2015-2022", "2017-2024") for lb in (32, 64))
#: The dataset of V1, V5 and V6 (decision rule 4).
CELL_DATASET = "aapl_2017-2024_lb64"
#: Carried rows of the study's G.1 table used by V1 and V6 (decision rule 5), matched against the stored S1 records.
CARRIED = (
    ("d", "linear/gcv", {"readout": "linear", "ridge": "gcv", "d": 16, "theta": None}),
    ("c", "rff ridge 1.0", {"readout": "rff", "ridge": 1.0, "d": 16, "theta": None, "rff_features": 256, "rff_gamma": "median"}),
    ("a", "rff ridge 1e5", {"readout": "rff", "ridge": 100000.0, "d": 16, "theta": None, "rff_features": 256, "rff_gamma": "median"}),
)
D_STUDY = 16
D_PAPER_FIG1 = 12
DECODE_RATIOS = (0.0, 0.25, 0.5, 0.75, 1.0)
GAPS = (1.0, 3.0)
#: Decision rule 7: a plotted model state is faithful when its normwise relative error against the reference is <= this.
STATE_TOL = 1e-6
#: Decision rule 5's tolerances.
COEF_TOL = 1e-8
GRAD_TOL = 1e-6
FD_STEP = 1e-4
#: V2 (c): the transfer function's numpy path against mpmath at 50 digits, absolute tolerance on H.
H_TOL = 1e-9
#: V2 (c): the "delay bandwidth" is the first theta*omega at which |H - exp(-j theta omega r)| exceeds this.
H_ERR_LEVEL = 0.1
#: Keys whose values change from run to run; ``compare`` ignores them.
VOLATILE_KEYS = frozenset({"generated_utc", "activated_utc", "verified_utc", "fetched_utc_start", "fetched_utc_end", "seconds", "wall_seconds", "cpu_seconds", "cpu_user_seconds", "cpu_system_seconds", "maxrss_kb"})
PNG_MAX_BYTES = 400 * 1024


# --------------------------------------------------------------------------------------------------------------------
# utilities
# --------------------------------------------------------------------------------------------------------------------


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def jsonable(obj: Any) -> Any:
    """Plain JSON types; numpy scalars and arrays through ``tolist``; a non-finite float as its repr (valid JSON)."""
    if isinstance(obj, dict):
        return {str(key): jsonable(value) for key, value in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(value) for value in obj]
    if isinstance(obj, (str, bool, int)) or obj is None:
        return obj
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else repr(obj)
    if isinstance(obj, complex):
        return {"re": jsonable(obj.real), "im": jsonable(obj.imag)}
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, Path):
        return rel(obj)
    if hasattr(obj, "tolist"):
        return jsonable(obj.tolist())
    return repr(obj)


def write_json(path: Path, obj: Any) -> None:
    path.write_text(json.dumps(jsonable(obj), indent=1, sort_keys=True) + "\n", encoding="utf-8")


def plan_record() -> dict[str, Any]:
    actual = sha256_file(PLAN)
    return {"path": rel(PLAN), "sha256": actual, "written_against_sha256": PLAN_SHA256_WRITTEN_AGAINST, "matches_written_against": actual == PLAN_SHA256_WRITTEN_AGAINST}


def load_pinned_env() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {HELPER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def tool_version(cmd: list[str]) -> str | None:
    """First line of a tool's version banner (stdout or stderr), or None when the tool is absent."""
    if shutil.which(cmd[0]) is None:
        return None
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603 - fixed argv, no shell
    text = (proc.stdout or proc.stderr).strip()
    return text.splitlines()[0] if text else None


def usage_record(t_wall0: float) -> dict[str, Any]:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return {"wall_seconds": round(time.time() - t_wall0, 3), "cpu_user_seconds": round(usage.ru_utime, 3), "cpu_system_seconds": round(usage.ru_stime, 3), "cpu_seconds": round(usage.ru_utime + usage.ru_stime, 3), "maxrss_kb": usage.ru_maxrss}


# --------------------------------------------------------------------------------------------------------------------
# the paper's mathematics, written from the paper (equation 3), independent of the model
# --------------------------------------------------------------------------------------------------------------------


def shifted_legendre_exact(i: int, r: Fraction) -> Fraction:
    """Equation (3)'s P_i(r) = (-1)^i sum_{j=0}^{i} C(i, j) C(i+j, j) (-r)^j, in exact rational arithmetic."""
    total = Fraction(0)
    for j in range(i + 1):
        total += math.comb(i, j) * math.comb(i + j, j) * (-r) ** j
    return total if i % 2 == 0 else -total


def decoder_exact(d: int, ratio: float) -> list[float]:
    """The equation-(3) decoder [P_0(r) .. P_{d-1}(r)] at the exact binary value of ``ratio``, rounded once to float."""
    r = Fraction(ratio)
    return [float(shifted_legendre_exact(i, r)) for i in range(d)]


def lmu_ab_from_paper(d: int) -> tuple[list[list[int]], list[int]]:
    """Equation (2): a_ij = (2i+1) * (-1 if i < j else (-1)^(i-j+1)); b_i = (2i+1)(-1)^i (integers, exact)."""
    a = [[(2 * i + 1) * (-1 if i < j else (-1) ** (i - j + 1)) for j in range(d)] for i in range(d)]
    b = [(2 * i + 1) * (-1) ** i for i in range(d)]
    return a, b


# --------------------------------------------------------------------------------------------------------------------
# index: the package-index re-read
# --------------------------------------------------------------------------------------------------------------------

#: (name, role in the survey, README pattern whose matching lines are kept as evidence)
PYPI_TOOLS: tuple[tuple[str, str, str], ...] = (
    ("netron", "viewer of serialised model files", r"(?i)(numpy|\.npz|browser|netron\.start|serve|export|install)"),
    ("torchview", "graph tracer for torch modules", r"(?i)(draw_graph|visual_graph|save_graph|\.render\(|install graphviz)"),
    ("torchviz", "autograd-graph tracer for torch", r"(?i)(make_dot|\.render\(|install graphviz)"),
    ("torchinfo", "layer summary of a torch module", r"(?i)(summary\(|print|input_size|text)"),
    ("tensorboard", "graph view of a traced torch / TensorFlow graph", r"(?i)(graph|browser|localhost|serve|web)"),
    ("keras", "plot_model (model plotting)", r"(?i)(plot_model|backend|jax|torch|tensorflow)"),
    ("keras-lmu", "the LMU as a Keras layer (K1)", r"(?i)(layer|LMUCell|keras\.layers|licen)"),
    ("nengo", "the simulator nengo-gui drives (K3)", r"(?i)(licen|gui|simulat)"),
    ("nengo-gui", "interactive network visualiser (K3 only)", r"(?i)(browser|interactive|nengo_gui|server|licen)"),
    ("nengolib", "delay networks / LMU tooling (K3)", r"(?i)(LegendreDelay|PadeDelay|delay|licen)"),
    ("graphviz", "Python writer of DOT that calls the dot binary", r"(?i)(render|executable|png|svg|install)"),
    ("pydot", "Python DOT writer / parser", r"(?i)(write_png|create_png|graphviz|dot)"),
    ("matplotlib", "static plots of the dynamics", r"(?i)(publication|static|png|backend|interactive)"),
)
NPM_TOOLS: tuple[tuple[str, str], ...] = (("@mermaid-js/mermaid-cli", "renders Mermaid text to PNG / SVG / PDF (Node, headless Chromium)"),)
GITLAB_PROJECTS: tuple[tuple[str, str], ...] = (("graphviz/graphviz", "the Graphviz toolkit (the dot binary)"),)
#: Claims no package index carries, read from the projects' own source on GitHub (raw files).
SOURCE_FILES: tuple[tuple[str, str, str, str], ...] = (
    ("keras plot_model", "https://raw.githubusercontent.com/keras-team/keras/master/keras/src/utils/model_visualization.py", r"(?i)(expand_nested|def plot_model|def model_to_dot|is_wrapped_model|Functional|Sequential)", "what expand_nested expands"),
    ("netron formats", "https://raw.githubusercontent.com/lutzroeder/netron/main/README.md", r"(?i)(numpy|npz|support|experimental|browser|python)", "which formats netron opens (NumPy among them?)"),
)


def curl_fetch(url: str, dest: Path, accept: str | None = None) -> dict[str, Any]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-sS", "--fail", "--location", "--max-time", "90", "-A", USER_AGENT, "-o", str(dest), "-w", "%{http_code}"]
    if accept:
        cmd += ["-H", f"Accept: {accept}"]
    cmd.append(url)
    start = datetime.now(timezone.utc).isoformat(timespec="seconds")
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)  # noqa: S603 - fixed argv, no shell
    end = datetime.now(timezone.utc).isoformat(timespec="seconds")
    ok = proc.returncode == 0 and dest.is_file()
    return {"url": url, "fetched_utc_start": start, "fetched_utc_end": end, "http_code": proc.stdout.strip(), "curl_returncode": proc.returncode, "curl_stderr": proc.stderr.strip()[:300], "ok": ok, "bytes": dest.stat().st_size if ok else None, "sha256": sha256_file(dest) if ok else None, "raw_copy": rel(dest) if ok else None}


def evidence_lines(text: str, pattern: str, limit: int = 12) -> list[str]:
    rx = re.compile(pattern)
    out: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("[![", "![", "<img", "<a ")):  # badges and images say nothing about the tool
            continue
        if stripped and rx.search(stripped):
            out.append(stripped[:220])
            if len(out) >= limit:
                break
    return out


def parse_utc(text: str | None) -> datetime | None:
    if not text:
        return None
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def _first_upload(files: list[dict[str, Any]]) -> str | None:
    times = sorted(f.get("upload_time_iso_8601") or f.get("upload_time") or "" for f in files)
    times = [t for t in times if t]
    return times[0] if times else None


def _req_name(req: str) -> str:
    return re.split(r"[\s;<>=!~\[(]", req.strip(), maxsplit=1)[0]


def pypi_summary(doc: dict[str, Any], fetched_end: str) -> dict[str, Any]:
    info = doc.get("info") or {}
    version = info.get("version")
    releases = doc.get("releases") or {}
    files = releases.get(version) or doc.get("urls") or []
    dates = {v: _first_upload(fs) for v, fs in releases.items() if fs}
    fetched = parse_utc(fetched_end)
    latest = parse_utc(_first_upload(files))
    in_window = {days: sum(1 for t in dates.values() if t and fetched is not None and 0 <= (fetched - parse_utc(t)).days <= days) for days in (365, 730)}
    requires = info.get("requires_dist") or []
    runtime = [r for r in requires if "extra" not in r.split(";", 1)[-1] or ";" not in r]
    wheels = [f for f in files if f.get("packagetype") == "bdist_wheel"]
    licence_text = info.get("license") or ""
    return {
        "name": info.get("name"),
        "summary": info.get("summary"),
        "latest_version": version,
        "latest_release_utc": _first_upload(files),
        "days_since_latest_release": (fetched - latest).days if fetched and latest else None,
        "latest_files_all_yanked": bool(files) and all(f.get("yanked") for f in files),
        "first_release_utc": min((t for t in dates.values() if t), default=None),
        "n_releases_with_files": len(dates),
        "releases_in_last_365_days": in_window[365],
        "releases_in_last_730_days": in_window[730],
        "license_field_first_line": licence_text.strip().splitlines()[0][:200] if licence_text.strip() else None,
        "license_field_length": len(licence_text),
        "license_expression": info.get("license_expression"),
        "license_classifiers": [c for c in info.get("classifiers") or [] if c.startswith("License ::")],
        "requires_python": info.get("requires_python"),
        "runtime_requirements": sorted({_req_name(r) for r in runtime}),
        "n_runtime_requirements": len({_req_name(r) for r in runtime}),
        "n_wheels_latest": len(wheels),
        "largest_wheel_bytes_latest": max((f.get("size") or 0 for f in wheels), default=None),
        "sdist_only_latest": bool(files) and not wheels,
        "project_urls": info.get("project_urls"),
    }


def npm_summary(doc: dict[str, Any], fetched_end: str) -> dict[str, Any]:
    latest = (doc.get("dist-tags") or {}).get("latest")
    times = doc.get("time") or {}
    manifest = (doc.get("versions") or {}).get(latest) or {}
    fetched = parse_utc(fetched_end)
    released = parse_utc(times.get(latest))
    return {
        "name": doc.get("name"),
        "latest_version": latest,
        "latest_release_utc": times.get(latest),
        "days_since_latest_release": (fetched - released).days if fetched and released else None,
        "license": manifest.get("license") or doc.get("license"),
        "dependencies": sorted((manifest.get("dependencies") or {}).keys()),
        "n_dependencies": len(manifest.get("dependencies") or {}),
        "peer_dependencies": manifest.get("peerDependencies"),
        "engines": manifest.get("engines"),
        "description": manifest.get("description"),
    }


def cmd_index(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    pinned = load_pinned_env()
    activation = pinned.activate(blas_threads="1")
    entries: list[dict[str, Any]] = []
    for name, role, pattern in PYPI_TOOLS:
        fetch = curl_fetch(f"https://pypi.org/pypi/{name}/json", INDEX_RAW / f"pypi__{name}.json")
        entry: dict[str, Any] = {"index": "PyPI JSON API", "package": name, "role": role, "fetch": fetch}
        if fetch["ok"]:
            with open(INDEX_RAW / f"pypi__{name}.json", encoding="utf-8") as fh:
                doc = json.load(fh)
            entry["record"] = pypi_summary(doc, fetch["fetched_utc_end"])
            entry["readme_evidence"] = evidence_lines((doc.get("info") or {}).get("description") or "", pattern)
        entries.append(entry)
    for name, role in NPM_TOOLS:
        dest = INDEX_RAW / f"npm__{name.replace('/', '__').lstrip('@')}.json"
        fetch = curl_fetch(f"https://registry.npmjs.org/{name.replace('/', '%2F')}", dest)
        entry = {"index": "npm registry", "package": name, "role": role, "fetch": fetch}
        if fetch["ok"]:
            with open(dest, encoding="utf-8") as fh:
                entry["record"] = npm_summary(json.load(fh), fetch["fetched_utc_end"])
        entries.append(entry)
    for project, role in GITLAB_PROJECTS:
        slug = project.replace("/", "%2F")
        rel_fetch = curl_fetch(f"https://gitlab.com/api/v4/projects/{slug}/releases?per_page=5", INDEX_RAW / "gitlab__graphviz__releases.json")
        proj_fetch = curl_fetch(f"https://gitlab.com/api/v4/projects/{slug}?license=true", INDEX_RAW / "gitlab__graphviz__project.json")
        entry = {"index": "GitLab API", "package": project, "role": role, "fetch": rel_fetch, "fetch_project": proj_fetch, "host_binary": tool_version(["dot", "-V"])}
        if rel_fetch["ok"]:
            with open(INDEX_RAW / "gitlab__graphviz__releases.json", encoding="utf-8") as fh:
                releases = json.load(fh)
            entry["record"] = {"latest_releases": [{"tag_name": r.get("tag_name"), "released_at": r.get("released_at")} for r in releases[:5]]}
        if proj_fetch["ok"]:
            with open(INDEX_RAW / "gitlab__graphviz__project.json", encoding="utf-8") as fh:
                project_doc = json.load(fh)
            entry.setdefault("record", {})["license"] = (project_doc.get("license") or {}).get("name")
            entry["record"]["last_activity_at"] = project_doc.get("last_activity_at")
        entries.append(entry)
    sources = []
    for label, url, pattern, question in SOURCE_FILES:
        dest = INDEX_RAW / ("source__" + re.sub(r"[^A-Za-z0-9]+", "_", label) + ".txt")
        fetch = curl_fetch(url, dest)
        item = {"label": label, "question": question, "fetch": fetch}
        if fetch["ok"]:
            item["evidence"] = evidence_lines(dest.read_text(encoding="utf-8", errors="replace"), pattern, limit=14)
        sources.append(item)
    out = {
        "what": "package-index re-read for the L3 tool survey (plan Part 8): each tool's latest version, its release date, licence fields, runtime requirements and README evidence, as the index served them at the recorded UTC times",
        "generated_utc": utc_now(),
        "user_agent": USER_AGENT,
        "curl": tool_version(["curl", "--version"]),
        "plan": plan_record(),
        "prereg": PREREG,
        "activate": activation,
        "script": {"path": rel(__file__), "sha256": sha256_file(__file__)},
        "maintenance_rule": "active: a release within 365 days of the fetch; slow: within 730 days; stale: none within 730 days",
        "tools": entries,
        "source_files": sources,
        "usage": usage_record(t0),
    }
    path = out_dir / "survey_index.json"
    write_json(path, out)
    failed = [e["package"] for e in entries if not e["fetch"]["ok"]] + [s["label"] for s in sources if not s["fetch"]["ok"]]
    print(json.dumps({"wrote": rel(path), "sha256": sha256_file(path), "failed": failed}, indent=1))
    return 1 if failed else 0


# --------------------------------------------------------------------------------------------------------------------
# figures: shared helpers (numpy and friends are imported only after activate())
# --------------------------------------------------------------------------------------------------------------------


class Ctx:
    """Everything the figure functions share: the modules loaded after activate(), the record, the output directory."""

    def __init__(self, out_dir: Path, pinned: Any, activation: dict[str, Any]) -> None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import mpmath
        import numpy as np
        import scipy
        import scipy.linalg

        from juniper_recurrence_model import readouts as model_readouts
        from juniper_recurrence_model.model import LMURegressor
        from juniper_recurrence_model.units.lmu_varstep import VariableStepLMUMemory, lmu_matrices

        self.np = np
        self.plt = plt
        self.mpmath = mpmath
        self.expm = scipy.linalg.expm
        self.VS = VariableStepLMUMemory
        self.lmu_matrices = lmu_matrices
        self.LMURegressor = LMURegressor
        self.readouts = model_readouts
        self.out_dir = out_dir
        self.pinned = pinned
        self.activation = activation
        self.H = pinned.load_harness()
        self.archive = pinned.archive_paths()
        self.outputs: list[Path] = []
        plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 7.5, "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False, "axes.spines.right": False})
        self.environment = {
            "matplotlib": matplotlib.__version__,
            "matplotlib_backend": matplotlib.get_backend(),
            "scipy": scipy.__version__,
            "mpmath": mpmath.__version__,
            "numpy": np.__version__,
            "graphviz_dot": tool_version(["dot", "-V"]),
            "python": platform.python_version(),
        }

    def record(self, what: str, seeds: dict[str, Any] | None = None) -> dict[str, Any]:
        return {
            "what": what,
            "generated_utc": utc_now(),
            "script": {"path": rel(__file__), "sha256": sha256_file(__file__)},
            "plan": plan_record(),
            "prereg": PREREG,
            "activate": self.activation,
            "archive": {k: self.archive.get(k) for k in ("archive_sha256", "members_verified", "registry_entries", "verified_utc")},
            "environment": self.environment,
            "seeds": seeds or {"none": "this figure uses no randomness"},
        }

    def save_png(self, fig: Any, name: str, dpi: int = 100) -> Path:
        """Render, then store as a 256-colour palette PNG (median cut, no dither: deterministic, about a third the size)."""
        import io

        from PIL import Image

        path = self.out_dir / name
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=dpi, metadata={"Software": None})
        self.plt.close(fig)
        buffer.seek(0)
        with Image.open(buffer) as image:
            palette = image.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            palette.save(path, format="PNG", optimize=True)
        self.outputs.append(path)
        return path

    def save_json(self, name: str, obj: Any) -> Path:
        path = self.out_dir / name
        write_json(path, obj)
        self.outputs.append(path)
        return path

    def save_text(self, name: str, text: str) -> Path:
        path = self.out_dir / name
        path.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
        self.outputs.append(path)
        return path

    # ---- memory numerics: the model's eigen route and an independent scipy.linalg.expm reference ----

    def zoh_expm(self, d: int, h: float) -> tuple[Any, Any]:
        """(Abar, Bbar) of theta m' = A m + B u held over a step of dt = h * theta: expm of the augmented system."""
        np = self.np
        a, b = lmu_ab_from_paper(d)
        aug = np.zeros((d + 1, d + 1))
        aug[:d, :d] = np.asarray(a, dtype=float) * h
        aug[:d, d] = np.asarray(b, dtype=float) * h
        e = self.expm(aug)
        return e[:d, :d], e[:d, d]

    def model_impulse(self, d: int, theta: float, gap: float, n_steps: int) -> Any:
        """The model's rollout_batch for a unit drive at step 0 and constant gaps: states (n_steps, d) at t_k = k*gap."""
        np = self.np
        u = np.zeros((1, n_steps, 1))
        u[0, 0, 0] = 1.0
        dt = np.zeros((1, n_steps))
        dt[0, 1:] = gap
        return self.VS(d, theta).rollout_batch(u, dt)[0, :, 0, :]

    def reference_impulse(self, d: int, theta: float, gap: float, n_steps: int) -> Any:
        """The same states by the ZOH recursion m_k = Abar m_{k-1} + Bbar u_{k-1}, Abar and Bbar from expm."""
        np = self.np
        abar, bbar = self.zoh_expm(d, gap / theta)
        out = np.zeros((n_steps, d))
        m = np.zeros(d)
        for k in range(1, n_steps):
            m = abar @ m + (bbar if k == 1 else 0.0)
            out[k] = m
        return out

    def reference_rollout(self, u: Any, dt: Any, d: int, theta: float) -> Any:
        """ZOH reference for one window: u (T, F), dt (T,) -> states (T, F, d); one expm per distinct gap."""
        np = self.np
        n_steps, n_feat = u.shape
        cache: dict[float, tuple[Any, Any]] = {}
        out = np.zeros((n_steps, n_feat, d))
        m = np.zeros((d, n_feat))
        for k in range(1, n_steps):
            gap = float(dt[k])
            if gap not in cache:
                cache[gap] = self.zoh_expm(d, gap / theta)
            abar, bbar = cache[gap]
            m = abar @ m + bbar[:, None] * u[k - 1][None, :]
            out[k] = m.T
        return out


def rel_err(np: Any, a: Any, ref: Any) -> float:
    denom = float(np.linalg.norm(ref))
    return float(np.linalg.norm(a - ref)) / denom if denom > 0 else float(np.linalg.norm(a - ref))


def stored_s1_record(dataset: str, want: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
    """The study's stored S1 record(s) for one service configuration on one dataset (every duplicate must agree)."""
    found: list[dict[str, Any]] = []
    with gzip.open(STUDY / "results" / "s1_ofat.jsonl.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            if rec.get("dataset") != dataset or not rec.get("ok"):
                continue
            cfg = rec.get("cfg") or {}
            if cfg.get("proto"):
                continue
            if all(cfg.get(k) == v for k, v in want.items()) and (want["readout"] != "linear" or not cfg.get("rff_features")):
                found.append(rec)
    if not found:
        return None, []
    first = found[0]
    agree = all(r["result"]["fold_r2"] == first["result"]["fold_r2"] for r in found)
    return (first if agree else None), [r["task_id"] for r in found]


def load_dataset(ctx: Ctx, name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    with open(ctx.archive["datasets_registry"], encoding="utf-8") as fh:
        registry = json.load(fh)
    entry = registry[name]
    path = Path(entry["path"])
    if sha256_file(path) != entry["npz_sha256"]:
        raise SystemExit(f"{path} does not match its registry sha256")
    arrays = ctx.H.load_arrays(str(path))
    return arrays, {"dataset": name, "dataset_id": entry.get("dataset_id"), "checksum": entry.get("checksum"), "npz_sha256": entry["npz_sha256"], "archive_member": rel(path)}


def pool_and_folds(ctx: Ctx, arrays: dict[str, Any], cfg: dict[str, Any]) -> tuple[Any, Any, Any, list[Any], dict[str, Any]]:
    """The harness's pool, target and folds for ``cfg`` exactly as ``run_crossval`` builds them."""
    np = ctx.np
    H = ctx.H
    proto = {**H.PROTO_DEFAULTS, **(cfg.get("proto") or {})}
    protocol = {**H.PROTOCOL_DEFAULTS, **{k: cfg[k] for k in H.PROTOCOL_DEFAULTS if k in cfg}}
    seq, X, y = H.prepare_pool(arrays, proto)
    folds, _spec = H.build_folds(seq, n_folds=protocol["n_folds"], scheme=protocol["scheme"], embargo=protocol["embargo"], min_train=protocol["min_train"], embargo_days=protocol["embargo_days"])
    aux = {key: np.asarray(value) for key, value in seq.fit_kwargs().items()}
    y2 = y if y.ndim > 1 else y[:, None]
    return seq, X, y2, list(folds), aux


def fold_theta(np: Any, dt_train: Any) -> float:
    """LMURegressor.fit's data-driven theta, written out: median over training windows of the window's summed gaps."""
    theta = float(np.median(np.sum(np.asarray(dt_train, dtype=float), axis=1)))
    return theta if theta > 0 else float(dt_train.shape[1])


def fit_fold(ctx: Ctx, cfg: dict[str, Any], X: Any, y2: Any, aux: dict[str, Any], fold: Any) -> dict[str, Any]:
    """One fold through the same calls as the harness's slow path (model.fit on the train slice, predict on eval)."""
    np = ctx.np
    train_idx = np.asarray(fold.train_idx)
    eval_idx = np.asarray(fold.eval_idx)
    model = ctx.H.make_model(cfg)
    fit_aux = {k: a[train_idx] for k, a in aux.items()}
    eval_aux = {k: a[eval_idx] for k, a in aux.items()}
    model.fit(X[train_idx], y2[train_idx], X_val=None, y_val=None, on_event=None, **fit_aux)
    pred = model.predict(X[eval_idx], **eval_aux) if eval_aux else model.predict(X[eval_idx])
    pred = np.asarray(pred, dtype=float)
    r2 = ctx.H.regression_metrics(y2[eval_idx], pred.reshape(y2[eval_idx].shape))["r2"]
    return {"model": model, "train_idx": train_idx, "eval_idx": eval_idx, "fit_aux": fit_aux, "eval_aux": eval_aux, "pred": pred, "r2": r2}


# --------------------------------------------------------------------------------------------------------------------
# V2: the basis and the impulse response against the ideal delay
# --------------------------------------------------------------------------------------------------------------------


def v2_figure(ctx: Ctx, thetas: dict[int, float]) -> dict[str, Any]:
    np = ctx.np
    plt = ctx.plt
    mp = ctx.mpmath
    out: dict[str, Any] = ctx.record("V2: the shifted Legendre basis of equation (3) at d 12 (the paper's Figure 1) and the model's impulse response decoded through equation (3), compared with the ideal delay")

    # (a) the basis, exact against the model's decode_weights
    grid = [k / 1000 for k in range(1001)]
    exact = np.array([decoder_exact(D_PAPER_FIG1, r) for r in grid])
    mem12 = ctx.VS(D_PAPER_FIG1, 1.0)
    model_w = np.array([mem12.decode_weights(r) for r in grid])
    out["basis"] = {"d": D_PAPER_FIG1, "grid": "theta'/theta = k/1000, k = 0..1000", "max_abs_diff_model_vs_exact_eq3": float(np.max(np.abs(model_w - exact))), "endpoints_exact": {"P_i(0)": [(-1) ** i for i in range(D_PAPER_FIG1)], "P_i(1)": [1] * D_PAPER_FIG1}, "endpoints_model": {"P_i(0)": model_w[0].tolist(), "P_i(1)": model_w[-1].tolist()}}

    ab_equal = {}
    for d in (D_PAPER_FIG1, D_STUDY):
        a_m, b_m = ctx.lmu_matrices(d)
        a_p, b_p = lmu_ab_from_paper(d)
        ab_equal[str(d)] = bool(np.array_equal(a_m, np.asarray(a_p, dtype=float)) and np.array_equal(b_m[:, 0], np.asarray(b_p, dtype=float)))
    out["model_A_B_equal_equation_2_exactly"] = ab_equal

    # (b) impulse responses: the model's rollout (path A) against expm resolvents (path B) and the ideal delay
    def impulse_case(d: int, theta: float, gap: float) -> dict[str, Any]:
        lam = ctx.VS(d, theta).lam
        slowest = float(np.max(lam.real))  # negative: the slowest-decaying mode
        n_steps = int(math.ceil(44.0 / abs(slowest) * theta / gap)) + 2  # envelope below exp(-44) ~ 8e-20 at the end
        states = ctx.model_impulse(d, theta, gap, n_steps)
        ref_states = ctx.reference_impulse(d, theta, gap, n_steps)
        abar, bbar = ctx.zoh_expm(d, gap / theta)
        eye = np.eye(d)
        x1 = np.linalg.solve(eye - abar, bbar)
        x2 = np.linalg.solve(eye - abar, x1)
        rows = []
        responses = {}
        for ratio in DECODE_RATIOS:
            c = np.asarray(decoder_exact(d, ratio))
            g = states @ c
            k = np.arange(n_steps, dtype=float)
            dc_a = float(np.sum(g))
            cen_a = float(np.sum(k * g) / dc_a)
            dc_b = float(c @ x1)
            cen_b = float((c @ x2) / dc_b)
            ideal_cen = ratio * theta / gap + 0.5
            peak = int(np.argmax(g))
            rows.append({
                "theta_prime_over_theta": ratio,
                "dc_gain": {"path_a_model_rollout_sum": dc_a, "path_b_expm_resolvent": dc_b, "ideal": 1.0, "error_vs_ideal_path_a": dc_a - 1.0, "error_vs_ideal_path_b": dc_b - 1.0, "path_a_minus_path_b": dc_a - dc_b},
                "centroid_steps": {"path_a_model_rollout": cen_a, "path_b_expm_resolvent": cen_b, "ideal_theta_prime_plus_half_step": ideal_cen, "error_vs_ideal_path_a": cen_a - ideal_cen, "error_vs_ideal_path_b": cen_b - ideal_cen, "path_a_minus_path_b": cen_a - cen_b},
                "peak_step": peak,
                "peak_time_over_theta": peak * gap / theta,
                "response_l1_norm": float(np.sum(np.abs(g))),
            })
            responses[ratio] = g
        return {"d": d, "theta": theta, "gap": gap, "dt_over_theta": gap / theta, "n_steps": n_steps, "state_rel_err_model_vs_expm": rel_err(np, states, ref_states), "state_tolerance": STATE_TOL, "state_within_tolerance": rel_err(np, states, ref_states) <= STATE_TOL, "per_theta_prime": rows, "_responses": responses}

    paper_case = impulse_case(D_PAPER_FIG1, 1.0, 1e-3)
    study_case = impulse_case(D_STUDY, thetas[64], 1.0)

    # (c) transfer function against exp(-j theta omega r): numpy solves (path A), mpmath at 50 digits (path B)
    x_grid = np.logspace(-2, 3, 2001)  # theta * omega

    def transfer(d: int, ratio: float, xs: Any) -> Any:
        amat, bmat = ctx.lmu_matrices(d)  # the model's own (A, B); path B below builds them from equation (2)
        bvec = bmat[:, 0]
        c = np.asarray(decoder_exact(d, ratio))
        eye = np.eye(d)
        return np.array([c @ np.linalg.solve(1j * x * eye - amat, bvec) for x in xs])

    def transfer_mp(d: int, ratio: float, xs: Any) -> Any:
        mp.mp.dps = 50
        a, b = lmu_ab_from_paper(d)
        amat = mp.matrix(a)
        bvec = mp.matrix(b)
        r = Fraction(ratio)
        c = [shifted_legendre_exact(i, r) for i in range(d)]
        vals = []
        for x in xs:
            lhs = mp.matrix(d, d)
            for i in range(d):
                for j in range(d):
                    lhs[i, j] = -amat[i, j] + (mp.mpc(0, mp.mpf(float(x))) if i == j else 0)
            sol = mp.lu_solve(lhs, bvec)
            vals.append(complex(mp.fsum(mp.mpf(ci.numerator) / ci.denominator * sol[i] for i, ci in enumerate(c))))
        return np.array(vals)

    freq: dict[str, Any] = {"grid": "theta*omega = logspace(-2, 3, 2001)", "error_level": H_ERR_LEVEL, "rows": []}
    curves = {}
    check_x = np.logspace(-2, 3, 26)
    for d in (D_PAPER_FIG1, D_STUDY):
        for ratio in DECODE_RATIOS:
            h = transfer(d, ratio, x_grid)
            err = np.abs(h - np.exp(-1j * x_grid * ratio))
            above = np.nonzero(err > H_ERR_LEVEL)[0]
            first = float(x_grid[above[0]]) if above.size else None
            h_a = transfer(d, ratio, check_x)
            h_b = transfer_mp(d, ratio, check_x)
            diff = float(np.max(np.abs(h_a - h_b)))
            freq["rows"].append({"d": d, "theta_prime_over_theta": ratio, "first_theta_omega_with_error_above_level": first, "that_over_d": None if first is None else first / d, "error_at_theta_omega_1": float(np.interp(0.0, np.log10(x_grid), err)), "max_abs_diff_numpy_vs_mpmath50": diff, "numpy_vs_mpmath_tolerance": H_TOL, "within_tolerance": diff <= H_TOL})
            curves[(d, ratio)] = err
    # In days: an input component of period P is reproduced at delay theta' within the error level only while
    # theta * 2 pi / P stays below the crossing, i.e. P > 2 pi theta / crossing (the study's d, both look-backs' theta).
    freq["shortest_period_days_within_level"] = [
        {"d": row["d"], "theta_days": theta, "lookback": lb, "theta_prime_over_theta": row["theta_prime_over_theta"], "period_days": 2.0 * math.pi * theta / row["first_theta_omega_with_error_above_level"]}
        for lb, theta in sorted(thetas.items())
        for row in freq["rows"]
        if row["d"] == D_STUDY and row["first_theta_omega_with_error_above_level"]
    ]

    # figure: 2 x 2
    fig, axes = plt.subplots(2, 2, figsize=(11.0, 8.2), constrained_layout=True)
    ax = axes[0, 0]
    cmap = plt.get_cmap("viridis")
    for i in range(D_PAPER_FIG1):
        ax.plot(grid, exact[:, i], color=cmap(i / (D_PAPER_FIG1 - 1)), lw=1.1, label=f"i = {i}" if i in (0, 1, 2, D_PAPER_FIG1 - 1) else None)
    ax.set_xlim(0, 1)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xlabel(r"$\theta'/\theta$")
    ax.set_ylabel(r"$P_i(\theta'/\theta)$")
    ax.set_title(f"(a) shifted Legendre basis, eq. (3), d = {D_PAPER_FIG1} (the paper's Figure 1)\nmodel decode_weights vs exact eq. (3): max |diff| = {out['basis']['max_abs_diff_model_vs_exact_eq3']:.1e}")
    ax.legend(loc="lower left", ncol=2)

    ax = axes[0, 1]
    colors = plt.get_cmap("plasma")
    h_step = paper_case["dt_over_theta"]
    for n, ratio in enumerate(DECODE_RATIOS):
        g = paper_case["_responses"][ratio]
        t = np.arange(g.size) * h_step
        keep = t <= 1.6
        ax.plot(t[keep], g[keep] / h_step, color=colors(n / (len(DECODE_RATIOS) - 0.5)), lw=1.2, label=fr"$\theta'/\theta$ = {ratio:g}")
        ax.axvline(ratio + h_step / 2, color=colors(n / (len(DECODE_RATIOS) - 0.5)), ls=":", lw=0.9)
    worst_dc = max(abs(r["dc_gain"]["error_vs_ideal_path_a"]) for r in paper_case["per_theta_prime"])
    worst_cen = max(abs(r["centroid_steps"]["error_vs_ideal_path_a"]) for r in paper_case["per_theta_prime"]) * h_step
    ax.set_xlabel(r"time since the impulse, $t/\theta$")
    ax.set_ylabel(r"decoded output $\times\ \theta/\Delta t$")
    ax.set_title(f"(b) model impulse response decoded at theta', d = {D_PAPER_FIG1}, dt/theta = 1e-3\ndotted: the ideal delay, theta' + dt/2\nworst |DC gain - 1| = {worst_dc:.1e}; worst |centroid - ideal| = {worst_cen:.1e} theta")
    ax.legend(loc="upper right")

    ax = axes[1, 0]
    for n, ratio in enumerate(DECODE_RATIOS):
        col = colors(n / (len(DECODE_RATIOS) - 0.5))
        ax.loglog(x_grid, curves[(D_PAPER_FIG1, ratio)], color=col, lw=1.2, label=fr"d = {D_PAPER_FIG1}, $\theta'/\theta$ = {ratio:g}")
        ax.loglog(x_grid, curves[(D_STUDY, ratio)], color=col, lw=0.9, ls="--")
    ax.axhline(H_ERR_LEVEL, color="0.4", lw=0.8, ls=":")
    ax.set_ylim(1e-14, 10)
    ax.set_xlim(0.3, 1000)
    ax.set_xlabel(r"$\theta\omega$ (rad)")
    ax.set_ylabel(r"$|H_{\theta'}(j\omega) - e^{-j\omega\theta'}|$")
    ax.set_title(f"(c) transfer function of (A, B) decoded at theta' against the ideal delay\nsolid d = {D_PAPER_FIG1}, dashed d = {D_STUDY}; dotted: the {H_ERR_LEVEL:g} level used for the delay bandwidth")
    ax.legend(loc="lower right", ncol=1)

    ax = axes[1, 1]
    for n, ratio in enumerate(DECODE_RATIOS):
        g = study_case["_responses"][ratio]
        days = np.arange(g.size) * study_case["gap"]
        keep = days <= 1.5 * study_case["theta"]
        col = colors(n / (len(DECODE_RATIOS) - 0.5))
        ax.plot(days[keep], g[keep], color=col, lw=0.9, marker="o", ms=1.6, label=fr"$\theta'$ = {ratio * study_case['theta']:.1f} d")
        ax.axvline(ratio * study_case["theta"] + 0.5, color=col, ls=":", lw=0.9)
    ax.set_xlabel("calendar days since the observation")
    ax.set_ylabel("decoded output (per unit observation, 1-day hold)")
    worst_dc_s = max(abs(r["dc_gain"]["error_vs_ideal_path_a"]) for r in study_case["per_theta_prime"])
    worst_cen_s = max(abs(r["centroid_steps"]["error_vs_ideal_path_a"]) for r in study_case["per_theta_prime"])
    ax.set_title(f"(d) the study's operating point: d = {D_STUDY}, theta = {study_case['theta']:g} days, 1-day gaps\nworst |DC gain - 1| = {worst_dc_s:.1e}; worst |centroid - ideal| = {worst_cen_s:.1e} days")
    ax.legend(loc="upper right")
    fig.suptitle("V2  Legendre basis and the memory's delay approximation (juniper-recurrence-model 0.6.0, pinned)", fontsize=10)
    png = ctx.save_png(fig, "v2_basis_and_delay.png", dpi=100)

    for case in (paper_case, study_case):
        case.pop("_responses")
    out.update({"impulse_paper_point": paper_case, "impulse_study_point": study_case, "transfer_function": freq, "png": png.name})
    ctx.save_json("v2_basis_and_delay.json", out)
    return {"status": "DONE", "png": png.name, "checks": {"basis_max_abs_diff": out["basis"]["max_abs_diff_model_vs_exact_eq3"], "paper_point_state_rel_err": paper_case["state_rel_err_model_vs_expm"], "study_point_state_rel_err": study_case["state_rel_err_model_vs_expm"], "worst_dc_error_paper": worst_dc, "worst_centroid_error_paper_theta": worst_cen, "worst_dc_error_study": worst_dc_s, "worst_centroid_error_study_days": worst_cen_s, "transfer_numpy_vs_mpmath_all_within": all(r["within_tolerance"] for r in freq["rows"])}}


# --------------------------------------------------------------------------------------------------------------------
# operating points (theta per look-back, gaps): measured from the 12 development datasets
# --------------------------------------------------------------------------------------------------------------------


def operating_points(ctx: Ctx) -> dict[str, Any]:
    np = ctx.np
    cfg = {"readout": "linear", "ridge": "gcv", "d": D_STUDY, "theta": None}
    thetas: dict[int, Counter] = {32: Counter(), 64: Counter()}
    gaps: dict[int, Counter] = {32: Counter(), 64: Counter()}
    per_dataset = {}
    for name in DEV_DATASETS:
        arrays, meta = load_dataset(ctx, name)
        lookback = int(name.rsplit("lb", 1)[1])
        _seq, _X, _y2, folds, aux = pool_and_folds(ctx, arrays, cfg)
        values = [fold_theta(np, aux["dt"][np.asarray(f.train_idx)]) for f in folds]
        thetas[lookback].update(values)
        gaps[lookback].update(float(g) for g in aux["dt"][:, 1:].ravel())
        per_dataset[name] = {"fold_thetas": values, "n_windows": int(aux["dt"].shape[0]), "dataset_id": meta["dataset_id"]}
    chosen = {lb: thetas[lb].most_common(1)[0][0] for lb in (32, 64)}
    return {
        "datasets": list(DEV_DATASETS),
        "theta_counts_per_lookback": {str(lb): {f"{k:g}": v for k, v in sorted(thetas[lb].items())} for lb in (32, 64)},
        "theta_most_frequent_per_lookback": {str(lb): chosen[lb] for lb in (32, 64)},
        "gap_counts_per_lookback_over_window_steps": {str(lb): {f"{k:g}": v for k, v in sorted(gaps[lb].items())} for lb in (32, 64)},
        "gap_note": "counted over every window-step of every train|val pool (overlapping windows count a date's gap up to look-back times); the shares, not the counts, are the information",
        "per_dataset": per_dataset,
        "_chosen": chosen,
    }


# --------------------------------------------------------------------------------------------------------------------
# V3: each mode's impulse response at the study's theta for gaps of 1 and 3 days
# --------------------------------------------------------------------------------------------------------------------


def v3_figure(ctx: Ctx, ops: dict[str, Any]) -> dict[str, Any]:
    np = ctx.np
    plt = ctx.plt
    mp = ctx.mpmath
    out: dict[str, Any] = ctx.record("V3: each mode's impulse response at the study's theta values for gaps of 1 and 3 days: the eigenmodes of A (their contributions to the state) and the memory columns (Legendre orders)")
    d = D_STUDY
    a, b = lmu_ab_from_paper(d)
    a_f = np.asarray(a, dtype=float)
    b_f = np.asarray(b, dtype=float)
    # path A: numpy (the model's own route: np.linalg.eig, then V^-1 B)
    lam_np, vec_np = np.linalg.eig(a_f)
    gain_np = np.linalg.solve(vec_np, b_f)
    amp_np = np.linalg.norm(vec_np, axis=0) * np.abs(gain_np)  # ||V_i|| |(V^-1 B)_i|: independent of the eigenvector scaling
    # path B: mpmath at 40 digits
    mp.mp.dps = 40
    lam_mp_raw, vec_mp = mp.eig(mp.matrix(a))
    gain_mp = mp.lu_solve(vec_mp, mp.matrix(b))
    lam_mp = np.array([complex(z) for z in lam_mp_raw])
    amp_mp = np.array([float(mp.norm(vec_mp[:, i]) * abs(gain_mp[i])) for i in range(d)])
    match = [int(np.argmin(np.abs(lam_mp - z))) for z in lam_np]
    lam_model = ctx.VS(d, 1.0).lam
    match_model = [int(np.argmin(np.abs(lam_mp - z))) for z in lam_model]
    eig_check = {
        "max_rel_diff_eigenvalues_numpy_vs_mpmath40": float(np.max(np.abs(lam_np - lam_mp[match]) / np.abs(lam_mp[match]))),
        "max_rel_diff_eigenvalues_model_lam_vs_mpmath40": float(np.max(np.abs(lam_model - lam_mp[match_model]) / np.abs(lam_mp[match_model]))),
        "max_rel_diff_modal_amplitude_numpy_vs_mpmath40": float(np.max(np.abs(amp_np - amp_mp[match]) / amp_mp[match])),
        "tolerance": STATE_TOL,
        "cond_V_numpy": float(np.linalg.cond(vec_np)),
    }
    eig_check["within_tolerance"] = max(eig_check["max_rel_diff_eigenvalues_model_lam_vs_mpmath40"], eig_check["max_rel_diff_modal_amplitude_numpy_vs_mpmath40"]) <= STATE_TOL
    upper = [i for i in range(d) if lam_mp[i].imag >= 0]  # one per conjugate pair (d is even: no real eigenvalue)
    pairs = sorted(((lam_mp[i].real, lam_mp[i].imag, amp_mp[i]) for i in upper), key=lambda p: -p[0])  # slowest first
    # the state norm of a unit-area impulse, theta * m(t) = expm(A t / theta) B (reference), against the modal sum
    t_unit = np.linspace(0.0, 2.0, 401)
    norm_ref = np.array([np.linalg.norm(ctx.expm(a_f * s) @ b_f) for s in t_unit])
    modal_sum = np.array([np.linalg.norm(np.real(vec_np @ (gain_np * np.exp(lam_np * s)))) for s in t_unit])
    cancel = {"max_modal_amplitude_over_norm_B": float(np.max(amp_mp) / np.linalg.norm(b_f)), "norm_B": float(np.linalg.norm(b_f)), "state_norm_rel_diff_modal_sum_numpy_vs_expm_max_over_t": float(np.max(np.abs(modal_sum - norm_ref) / norm_ref))}
    thetas = [ops["_chosen"][32], ops["_chosen"][64]]
    cases = []
    kernels = {}
    for theta in thetas:
        for gap in GAPS:
            n_steps = int(math.ceil(2.0 * theta / gap)) + 1
            states = ctx.model_impulse(d, theta, gap, n_steps)
            ref = ctx.reference_impulse(d, theta, gap, n_steps)
            err = rel_err(np, states, ref)
            kernels[(theta, gap)] = states
            cases.append({"theta": theta, "gap": gap, "n_steps": n_steps, "state_rel_err_model_vs_expm": err, "within_tolerance": err <= STATE_TOL, "per_step_abs_exp_z": [math.exp(p[0] * gap / theta) for p in pairs]})
    ratios = {}
    for theta in thetas:
        k1, k3 = kernels[(theta, 1.0)], kernels[(theta, 3.0)]
        common = [t for t in range(3, int(theta) + 1, 3)]
        r0 = [k3[t // 3, 0] / k1[t, 0] for t in common if abs(k1[t, 0]) > 0]
        ratios[f"{theta:g}"] = {"order0_gap3_over_gap1_at_common_days_3_to_theta": {"min": min(r0), "max": max(r0), "n": len(r0)}}
    out.update({
        "d": d,
        "thetas": thetas,
        "theta_source": "the most frequent fold-resolved theta per look-back (32, 64) over the 12 development datasets (decision rule 1); see operating_points",
        "operating_points": {k: v for k, v in ops.items() if not k.startswith("_")},
        "eigenvalues_A_d16_mpmath40": [{"re": z.real, "im": z.imag} for z in lam_mp],
        "eigenvalue_check": eig_check,
        "conjugate_pairs_sorted_slowest_first": [{"re": p[0], "abs_im": p[1], "modal_amplitude_norm_V_i_times_abs_Vinv_B_i": p[2], "e_folding_time_over_theta": -1.0 / p[0], "e_folding_days": {f"{th:g}": -th / p[0] for th in thetas}} for p in pairs],
        "cancellation": cancel,
        "cancellation_reading": "every eigenmode decays within days, yet the state holds an impulse for about theta: the window lives in the cancellation of modal terms up to max_modal_amplitude_over_norm_B times the state's own size (cond(V) above), the mechanism behind juniper-recurrence#248's loss of accuracy as d grows",
        "cases": cases,
        "held_observation_weight": ratios,
        "reading": "an observation is held until the next one (zero-order hold of u[k-1] over (t[k-1], t[k]]), so before a 3-day gap it enters the memory with about three times the weight of a weekday observation",
    })

    fig, axes = plt.subplots(3, 2, figsize=(11.0, 10.5), constrained_layout=True, sharex="col")
    cmap = plt.get_cmap("viridis")
    for col, theta in enumerate(thetas):
        ax = axes[0, col]
        t = t_unit * theta
        for n, (re_l, im_l, amp) in enumerate(pairs):
            ax.semilogy(t, amp * np.exp(re_l * t_unit), color=cmap(n / max(1, len(pairs) - 1)), lw=1.1, label=f"{re_l:.2f} +/- {im_l:.2f}j")
        ax.semilogy(t, norm_ref, color="k", lw=1.8, label="||state||")
        ax.axvline(theta, color="k", lw=0.8, ls=":")
        ax.set_ylim(1e-3, 1e9)
        ax.set_ylabel("magnitude (theta x state, unit-area impulse)")
        per_step = {gap: (math.exp(pairs[-1][0] * gap / theta), math.exp(pairs[0][0] * gap / theta)) for gap in GAPS}
        ax.set_title(f"eigenmode contributions to the state, d = {d}, theta = {theta:g} days\n||V_i|| |(V^-1 B)_i| exp(Re(lambda_i) t / theta); black: the state's norm\nper-step |exp(z)|: {per_step[1.0][0]:.2f}-{per_step[1.0][1]:.2f} (1-day gap), {per_step[3.0][0]:.2f}-{per_step[3.0][1]:.2f} (3-day gap)")
        if col == 0:
            ax.legend(loc="upper right", ncol=3, title="eigenvalue pair lambda (A's units)", fontsize=6.5)
        for row, gap in ((1, 1.0), (2, 3.0)):
            ax = axes[row, col]
            states = kernels[(theta, gap)]
            days = np.arange(states.shape[0]) * gap
            vmax = max(float(np.max(np.abs(kernels[(theta, 1.0)]))), float(np.max(np.abs(kernels[(theta, 3.0)]))))
            edges_t = np.concatenate([days - gap / 2, [days[-1] + gap / 2]])
            mesh = ax.pcolormesh(edges_t, np.arange(d + 1) - 0.5, states.T, cmap="RdBu_r", vmin=-vmax, vmax=vmax, shading="flat")
            ax.axvline(theta, color="k", lw=0.8, ls=":")
            ax.set_ylabel("memory column (Legendre order i)")
            ax.set_title(f"memory columns' impulse response, theta = {theta:g} days\na unit observation held {gap:g} day(s) (gap {gap:g}); dotted: t = theta")
            fig.colorbar(mesh, ax=ax, shrink=0.85, label="state m_i")
        axes[2, col].set_xlabel("calendar days since the observation")
    fig.suptitle("V3  Mode impulse responses at the study's theta (data-driven default per look-back) for 1- and 3-day gaps", fontsize=10)
    png = ctx.save_png(fig, "v3_mode_impulse_responses.png", dpi=95)
    out["png"] = png.name
    ctx.save_json("v3_mode_impulse_responses.json", out)
    return {"status": "DONE", "png": png.name, "checks": {"eigenvalue_check": eig_check, "state_rel_err_max": max(c["state_rel_err_model_vs_expm"] for c in cases), "thetas": thetas, "held_observation_weight": ratios}}


# --------------------------------------------------------------------------------------------------------------------
# V1: the architecture from an instrumented forward pass, checked against describe_topology()
# --------------------------------------------------------------------------------------------------------------------


def shape_text(shape: Any) -> str:
    """A recorded shape as "(n, 64, 15)" (no quotes around symbolic sizes; "(n,)" for one axis)."""
    items = [str(x) for x in (shape or [])]
    return "(" + ", ".join(items) + ("," if len(items) == 1 else "") + ")"


def describe_value(value: Any) -> Any:
    if value is None:
        return None
    if hasattr(value, "shape") and hasattr(value, "dtype"):
        return {"shape": list(value.shape), "dtype": str(value.dtype)}
    if isinstance(value, (list, tuple)):
        return [describe_value(v) for v in value]
    if hasattr(value, "__dataclass_fields__"):
        return {"class": type(value).__name__, **{k: describe_value(getattr(value, k)) for k in value.__dataclass_fields__}}
    if isinstance(value, (bool, int, float, str)):
        return value
    return {"class": type(value).__name__}


class ShapeLog:
    """Wraps model functions so each call's argument and return shapes are logged; restore() undoes every patch."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []
        self.phase = ""
        self._patched: list[tuple[Any, str, Any]] = []

    def _wrap(self, func: Any, label: str) -> Any:
        log = self

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            result = func(*args, **kwargs)
            log.calls.append({"phase": log.phase, "call": label, "args": [describe_value(a) for a in args], "kwargs": {k: describe_value(v) for k, v in kwargs.items()}, "returns": describe_value(result)})
            return result

        return wrapper

    def patch(self, owner: Any, name: str, label: str) -> None:
        original = owner.__dict__[name]
        if isinstance(original, staticmethod):
            replacement: Any = staticmethod(self._wrap(original.__func__, label))
        else:
            replacement = self._wrap(original, label)
        setattr(owner, name, replacement)
        self._patched.append((owner, name, original))

    def restore(self) -> None:
        for owner, name, original in reversed(self._patched):
            setattr(owner, name, original)
        self._patched.clear()

    def first(self, label: str, phase: str) -> dict[str, Any] | None:
        return next((c for c in self.calls if c["call"] == label and c["phase"] == phase), None)


def instrumented_fold(ctx: Ctx, cfg: dict[str, Any], X: Any, y2: Any, aux: dict[str, Any], fold: Any) -> tuple[dict[str, Any], ShapeLog]:
    log = ShapeLog()
    readouts = ctx.readouts
    targets = [
        (ctx.VS, "rollout_batch", "memory.rollout_batch"),
        (ctx.LMURegressor, "_readout_index", "LMURegressor._readout_index"),
        (ctx.LMURegressor, "_memory_block", "LMURegressor._memory_block"),
        (ctx.LMURegressor, "_side_channel", "LMURegressor._side_channel"),
        (readouts.LinearReadout, "fit", "LinearReadout.fit"),
        (readouts.LinearReadout, "predict", "LinearReadout.predict"),
        (readouts.RFFReadout, "fit", "RFFReadout.fit"),
        (readouts.RFFReadout, "predict", "RFFReadout.predict"),
        (readouts.RFFReadout, "_phi", "RFFReadout._phi"),
    ]
    module_targets = [("_standardize_fit", "readouts._standardize_fit"), ("_gcv_select", "readouts._gcv_select"), ("_assemble_design", "readouts._assemble_design"), ("_ridge_solve", "readouts._ridge_solve")]
    try:
        for owner, name, label in targets:
            log.patch(owner, name, label)
        for name, label in module_targets:
            log.patch(readouts, name, label)
        np = ctx.np
        train_idx = np.asarray(fold.train_idx)
        eval_idx = np.asarray(fold.eval_idx)
        model = ctx.H.make_model(cfg)
        fit_aux = {k: a[train_idx] for k, a in aux.items()}
        eval_aux = {k: a[eval_idx] for k, a in aux.items()}
        log.phase = "fit"
        model.fit(X[train_idx], y2[train_idx], X_val=None, y_val=None, on_event=None, **fit_aux)
        log.phase = "predict"
        pred = np.asarray(model.predict(X[eval_idx], **eval_aux), dtype=float)
    finally:
        log.restore()
    return {"model": model, "pred": pred, "train_idx": train_idx, "eval_idx": eval_idx, "fit_aux": fit_aux}, log


def topology_checks(ctx: Ctx, model: Any, log: ShapeLog, X: Any, dt_train: Any) -> dict[str, Any]:
    np = ctx.np
    topo = model.describe_topology()
    meta = topo["meta"]
    traj = log.first("memory.rollout_batch", "fit")["returns"]["shape"]
    block = log.first("LMURegressor._memory_block", "fit")["returns"]["shape"]
    theta_indep = fold_theta(np, dt_train)
    sums = np.sum(dt_train, axis=1)
    checks = {
        "nodes": [n["id"] for n in topo["nodes"]] == ["input", "memory", "output"],
        "edges": [(e["src"], e["dst"], e["recurrent"]) for e in topo["edges"]] == [("input", "memory", False), ("memory", "memory", True), ("memory", "output", False)],
        "meta_d_equals_trajectory_last_axis": meta["d"] == traj[-1],
        "meta_n_features_equals_X_features": meta["n_features"] == X.shape[2] == traj[2],
        "memory_block_width_is_F_times_d": block[1] == meta["n_features"] * meta["d"],
        "meta_theta_equals_memory_theta": meta["theta"] == model._memory.theta,
        "meta_theta_equals_independent_median_sum_dt": meta["theta"] == theta_indep,
        "meta_readout_kind": meta["readout"]["kind"],
        "meta_n_units": meta["n_units"],
        "meta_time_unit": meta["time_unit"],
        "dt_unit_evidence": {"window_steps": int(dt_train.shape[1]), "median_window_sum_dt": float(np.median(sums)), "distinct_gaps": sorted({float(g) for g in np.unique(dt_train[:, 1:])}), "reading": "a 64-step window spans about 91 units and the gaps take the values 1 to 4: the unit is the calendar day, not the step"},
        "time_unit_matches_dt": meta["time_unit"] != "steps",
    }
    omitted = [
        "the F parallel memories (one 'memory' node for F = %d identity-driven memories of order %d)" % (meta["n_features"], meta["d"]),
        "the per-feature identity read-in (D-WS4-1): feature f drives memory f, no trained projection",
        "the drive timing: step k integrates u[k-1] (the window's last observation never reaches the readout)",
        "the readout-step gather (many-to-one: only the state at the last valid step reaches the output)",
        "the concatenation M of width F*d",
        "the train-fold standardisation of M (every non-zero ridge and every RFF fit)",
        "the RFF feature map phi = sqrt(2/D) cos(Mz W + b) with its fixed random W and b (rff readouts)",
        "the target_dt side channel, appended after any non-linearity (D-WS4-2)",
        "the bias column and the ridge / GCV penalty selection",
    ]
    return {"describe_topology": topo, "checks": checks, "omitted_by_describe_topology": omitted}


def v1_dot(info: dict[str, Any]) -> str:
    lin = info["linear"]
    rff = info["rff"]
    feats = info["feature_names"]

    def q(text: str) -> str:
        return text.replace('"', "'")

    lines = [
        "digraph lmu_regressor {",
        '  graph [rankdir=TB, fontname="DejaVu Sans", fontsize=12, labelloc=t, nodesep=0.35, ranksep=0.42, label="V1  LMURegressor (juniper-recurrence-model 0.6.0, pinned): an instrumented fit + predict of fold %d, %s\\nshapes recorded at fit (n = %d training windows); predict repeats them with n = %d eval windows"];' % (info["fold"], info["dataset"], info["n_train"], info["n_eval"]),
        '  node [shape=box, style="rounded,filled", fillcolor="#ffffff", fontname="DejaVu Sans", fontsize=10];',
        '  edge [fontname="DejaVu Sans", fontsize=9];',
        '  subgraph cluster_input { label="describe_topology() node \'input\' (frozen)"; style="rounded,filled"; fillcolor="#e8f0fb"; color="#7d9cc9";',
        '    X [label="X  %s\\n%d raw levels: %s ... %s"];' % (shape_text(info["X_shape"]), len(feats), ", ".join(feats[:4]), ", ".join(feats[-2:])),
        '    dt [label="dt  %s\\ncalendar-day gaps (seen: %s); dt[:, 0] = 0"];' % (shape_text(info["dt_shape"]), ", ".join(f"{g:g}" for g in info["gaps_seen"])),
        '    tdt [label="target_dt  %s\\nforecast horizon (days)"];' % shape_text(info["target_dt_shape"]),
        "  }",
        '  subgraph cluster_memory { label="node \'memory\' (frozen) with its recurrent self-edge"; style="rounded,filled"; fillcolor="#e9f5e9"; color="#7fb07f";',
        '    readin [label="identity read-in (D-WS4-1)\\nfeature f drives memory f; no trained projection"];',
        '    mem [label="%d parallel Legendre memories, order d = %d\\nshared fixed A %s, B %s; theta = %g days (median window span)\\neigen route: lambda %s, V and Vinv %s"];' % (info["F"], info["d"], shape_text(info["A_shape"]), shape_text(info["B_shape"]), info["theta"], shape_text(info["lam_shape"]), shape_text(info["V_shape"])),
        '    traj [label="state trajectory  %s"];' % shape_text(lin["trajectory"]),
        '    gather [label="gather the readout step k = T - 1  (index %s)\\nM = concat over features  %s"];' % (shape_text(lin["readout_index"]), shape_text(lin["M"])),
        "  }",
        '  subgraph cluster_output { label="node \'output\' (the only trained part)"; style="rounded,filled"; fillcolor="#fdf0e2"; color="#d6a46b";',
        '    std [label="standardise M with train-fold mean, std  %s, %s"];' % (shape_text(lin["std_mean"]), shape_text(lin["std_std"])),
        '    gcv [label="linear (carried row d): GCV over logspace(-6, 3, 60)\\nfeatures [Mz | target_dt]  %s, centred; selected lambda = %g"];' % (shape_text(lin["gcv_features"]), lin["ridge_selected"]),
        '    coef [label="coef  %s = [%d memory | target_dt | bias]"];' % (shape_text(lin["coef"]), info["F"] * info["d"]),
        '    phi [label="rff (carried row c): phi = sqrt(2/D) cos(Mz W + b)\\nW %s, b %s, phi %s; gamma = %.4g"];' % (shape_text(rff["W"]), shape_text(rff["b"]), shape_text(rff["phi"]), rff["gamma"]),
        '    design [label="design [phi | target_dt | 1]  %s; ridge %g\\nbeta %s"];' % (shape_text(rff["design"]), rff["ridge"], shape_text(rff["beta"])),
        '    yhat [label="y_hat  %s  (predict: %s)"];' % (shape_text(lin["pred_fit"]), shape_text(lin["pred"])),
        "  }",
        '  topo [shape=note, style=filled, fillcolor="#f4f4f4", fontsize=9, label="%s"];' % q(info["topology_note"]),
        '  X -> readin [label=" u (n, T, F)"];',
        "  readin -> mem;",
        '  mem -> mem [label=" m_k = Abar(dt_k) m_(k-1) + Bbar(dt_k) u_(k-1)", fontcolor="#2d6a2d"];',
        '  dt -> mem [style=dashed, label=" Abar, Bbar per gap"];',
        "  mem -> traj;",
        "  traj -> gather;",
        "  gather -> std;",
        "  std -> gcv;",
        "  std -> phi;",
        "  gcv -> coef;",
        "  coef -> yhat;",
        "  phi -> design;",
        "  design -> yhat;",
        '  tdt -> gcv [style=dashed, label=" side channel"];',
        '  tdt -> design [style=dashed];',
        "  yhat -> topo [style=invis];",
        "}",
    ]
    return "\n".join(lines) + "\n"


def v1_mermaid(info: dict[str, Any]) -> str:
    lin = info["linear"]
    rff = info["rff"]
    return "\n".join([
        "%% V1  LMURegressor (juniper-recurrence-model 0.6.0, pinned), generated from an instrumented fit of fold " + str(info["fold"]) + " of " + info["dataset"],
        "flowchart TB",
        '  subgraph input["node input (frozen)"]',
        f'    X["X {shape_text(info["X_shape"])}"]',
        f'    DT["dt {shape_text(info["dt_shape"])}: calendar-day gaps"]',
        f'    TDT["target_dt {shape_text(info["target_dt_shape"])}"]',
        "  end",
        '  subgraph memory["node memory (frozen, recurrent)"]',
        f'    MEM["{info["F"]} parallel Legendre memories, d = {info["d"]}, theta = {info["theta"]:g} days"]',
        f'    TRAJ["trajectory {shape_text(lin["trajectory"])}"]',
        f'    M["gather step T-1, concat: M {shape_text(lin["M"])}"]',
        "  end",
        '  subgraph output["node output (trained)"]',
        '    STD["standardise M (train-fold mean, std)"]',
        f'    LIN["linear/gcv: coef {shape_text(lin["coef"])}"]',
        f'    PHI["rff: phi {shape_text(rff["phi"])}, W {shape_text(rff["W"])}"]',
        f'    BETA["rff: beta {shape_text(rff["beta"])}"]',
        f'    Y["y_hat {shape_text(lin["pred_fit"])}"]',
        "  end",
        "  X -->|identity read-in| MEM",
        '  MEM -->|"m_k = Abar m_k-1 + Bbar u_k-1"| MEM',
        "  DT -.-> MEM",
        "  MEM --> TRAJ --> M --> STD",
        "  STD --> LIN --> Y",
        "  STD --> PHI --> BETA --> Y",
        "  TDT -.->|side channel| LIN",
        "  TDT -.-> BETA",
    ]) + "\n"


def v1_figure(ctx: Ctx, arrays: dict[str, Any], meta_ds: dict[str, Any], cells: dict[str, dict[str, Any]]) -> dict[str, Any]:
    np = ctx.np
    out: dict[str, Any] = ctx.record("V1: the architecture from an instrumented fit + predict (array shapes recorded), checked against describe_topology()", seeds={"rff random_seed": "the model's default random_seed 0 (the harness's make_model); fixed across folds"})
    fold_index = 4
    info: dict[str, Any] = {"dataset": meta_ds["dataset"], "fold": fold_index}
    per_cell = {}
    for key in ("d", "c"):
        cfg = cells[key]["cfg"]
        _seq, X, y2, folds, aux = pool_and_folds(ctx, arrays, cfg)
        fold = folds[fold_index]
        instr, log = instrumented_fold(ctx, cfg, X, y2, aux, fold)
        plain = fit_fold(ctx, cfg, X, y2, aux, fold)
        transparent = bool(np.array_equal(instr["pred"], plain["pred"]))
        stored_r2 = cells[key]["stored"]["result"]["fold_r2"][fold_index]
        r2_instr = ctx.H.regression_metrics(y2[instr["eval_idx"]], instr["pred"].reshape(y2[instr["eval_idx"]].shape))["r2"]
        topo = topology_checks(ctx, instr["model"], log, X, instr["fit_aux"]["dt"])
        per_cell[key] = {"label": cells[key]["label"], "cfg": cfg, "instrumentation_transparent_bit_identical_predictions": transparent, "fold_r2_instrumented": r2_instr, "fold_r2_stored_s1": stored_r2, "fold_r2_equal_stored": r2_instr == stored_r2, "calls": log.calls, "topology": topo}
        model = instr["model"]
        if key == "d":
            info.update({"n_train": int(instr["train_idx"].size), "n_eval": int(instr["eval_idx"].size), "X_shape": ["n", X.shape[1], X.shape[2]], "dt_shape": ["n", X.shape[1]], "target_dt_shape": ["n"] if "target_dt" in aux else [], "F": int(X.shape[2]), "d": int(model.d), "theta": float(model.theta), "A_shape": list(ctx.lmu_matrices(model.d)[0].shape), "B_shape": list(ctx.lmu_matrices(model.d)[1].shape), "lam_shape": list(model._memory.lam.shape), "V_shape": list(model._memory.V.shape), "gaps_seen": sorted({float(g) for g in np.unique(instr["fit_aux"]["dt"][:, 1:])}), "feature_names": list(ctx.H.FEATURE_NAMES)})
            std_call = log.first("readouts._standardize_fit", "fit")
            gcv_call = log.first("readouts._gcv_select", "fit")
            info["linear"] = {
                "trajectory": ["n"] + log.first("memory.rollout_batch", "fit")["returns"]["shape"][1:],
                "readout_index": ["n"],
                "M": ["n", log.first("LMURegressor._memory_block", "fit")["returns"]["shape"][1]],
                "std_mean": std_call["returns"][0]["shape"],
                "std_std": std_call["returns"][1]["shape"],
                "gcv_features": ["n", gcv_call["args"][0]["shape"][1]],
                "ridge_selected": float(model.ridge),
                "coef": list(model._readout.coef.shape),
                "pred_fit": ["n", 1],
                "pred": ["n_eval", 1],
            }
            info["topology_note"] = ("describe_topology(): nodes input, memory, output; edges input->memory, memory->memory (recurrent), memory->output\\n"
                                     "meta: n_units %s, task_type %s, theta %g, d %s, time_unit '%s', n_features %s, readout {kind: %s}\\n"
                                     "checks against the instrumented pass: d %s, n_features %s, F*d %s, theta %s, time_unit %s\\n"
                                     "not represented: F parallel memories, read-in, drive timing u[k-1], step gather, standardisation,\\nRFF map, target_dt side channel, bias, ridge / GCV") % (
                topo["describe_topology"]["meta"]["n_units"], topo["describe_topology"]["meta"]["task_type"], topo["describe_topology"]["meta"]["theta"], topo["describe_topology"]["meta"]["d"], topo["describe_topology"]["meta"]["time_unit"], topo["describe_topology"]["meta"]["n_features"], topo["describe_topology"]["meta"]["readout"]["kind"],
                "OK" if topo["checks"]["meta_d_equals_trajectory_last_axis"] else "MISMATCH", "OK" if topo["checks"]["meta_n_features_equals_X_features"] else "MISMATCH", "OK" if topo["checks"]["memory_block_width_is_F_times_d"] else "MISMATCH", "OK" if topo["checks"]["meta_theta_equals_independent_median_sum_dt"] else "MISMATCH", "OK" if topo["checks"]["time_unit_matches_dt"] else "MISMATCH ('steps'; dt is calendar days)")
        else:
            phi_call = log.first("RFFReadout._phi", "predict")
            design_calls = [c for c in log.calls if c["call"] == "readouts._assemble_design" and c["phase"] == "fit"]
            info["rff"] = {"W": list(model._readout._W.shape), "b": list(model._readout._b.shape), "phi": ["n", phi_call["returns"]["shape"][1]] if phi_call else None, "gamma": float(model._readout.gamma), "ridge": float(model._readout.ridge), "design": ["n", design_calls[0]["returns"]["shape"][1]] if design_calls else None, "beta": list(model._readout._beta.shape)}
    dot_text = v1_dot(info)
    mmd_text = v1_mermaid(info)
    dot_path = ctx.save_text("v1_architecture.dot", dot_text)
    ctx.save_text("v1_architecture.mmd", mmd_text)
    png = ctx.out_dir / "v1_architecture.png"
    render = {"tool": tool_version(["dot", "-V"])}
    if shutil.which("dot"):
        proc = subprocess.run(["dot", "-Tpng", "-Gdpi=88", "-o", str(png), str(dot_path)], capture_output=True, text=True, check=False)  # noqa: S603, S607 - fixed argv
        render.update({"returncode": proc.returncode, "stderr": proc.stderr.strip()[:500]})
        if proc.returncode == 0:
            ctx.outputs.append(png)
    else:
        render["skipped"] = "no Graphviz dot on PATH: the DOT and Mermaid sources are written, the PNG is not"
    out.update({"dataset": meta_ds, "fold": fold_index, "cells": per_cell, "diagram_inputs": info, "render": render, "png": png.name if png.exists() else None})
    ctx.save_json("v1_architecture.json", out)
    ok_all = all(c["instrumentation_transparent_bit_identical_predictions"] and c["fold_r2_equal_stored"] for c in per_cell.values())
    return {"status": "DONE" if png.exists() else "DONE (no PNG)", "png": png.name if png.exists() else None, "checks": {"instrumentation_transparent_and_r2_equal_stored": ok_all, "topology_checks": {k: v["topology"]["checks"] for k, v in per_cell.items()}}}


# --------------------------------------------------------------------------------------------------------------------
# V5: memory trajectories over one real window (no input value or state is written to any file)
# --------------------------------------------------------------------------------------------------------------------


def v5_figure(ctx: Ctx, arrays: dict[str, Any], meta_ds: dict[str, Any], cell_d: dict[str, Any]) -> dict[str, Any]:
    np = ctx.np
    plt = ctx.plt
    out: dict[str, Any] = ctx.record("V5: memory trajectories of every feature over one real equities window (the newest window any fold evaluates); states scaled per feature; no input value or state is written to any file")
    cfg = cell_d["cfg"]
    seq, X, y2, folds, aux = pool_and_folds(ctx, arrays, cfg)
    # Decision rule 4 as amended after the first trial run: the newest window any fold evaluates (the pool's own last
    # window falls in no eval block: the folds split the pool into six equal blocks and drop the remainder).
    idx = int(max(int(np.max(np.asarray(f.eval_idx))) for f in folds))
    owner = [k for k, f in enumerate(folds) if idx in set(np.asarray(f.eval_idx).tolist())]
    if len(owner) != 1:
        raise SystemExit(f"window {idx} is in the eval block of folds {owner}, not exactly one")
    fold_k = owner[0]
    theta = fold_theta(np, aux["dt"][np.asarray(folds[fold_k].train_idx)])
    u = X[idx]
    dt = aux["dt"][idx]
    states = ctx.VS(D_STUDY, theta).rollout_batch(u[None], dt[None])[0]  # (T, F, d)
    ref = ctx.reference_rollout(u, dt, D_STUDY, theta)
    per_feature_err = [rel_err(np, states[:, f, :], ref[:, f, :]) for f in range(u.shape[1])]
    # How much of each feature's readout-step state the window's mean level alone explains, switched on at the first
    # row from the zero initial state (path A: the model's rollout; path B: the expm reference). Descriptive of this
    # one window only: the part NOT explained is what the price path adds on top of the level's switch-on transient.
    const_u = np.broadcast_to(u.mean(axis=0), u.shape).copy()
    const_a = ctx.VS(D_STUDY, theta).rollout_batch(const_u[None], dt[None])[0]
    const_b = ctx.reference_rollout(const_u, dt, D_STUDY, theta)
    level_share = {}
    for f in range(u.shape[1]):
        top_a = float(np.linalg.norm(states[-1, f]))
        top_b = float(np.linalg.norm(ref[-1, f]))
        if top_a == 0.0 or top_b == 0.0:
            level_share[ctx.H.FEATURE_NAMES[f]] = None
            continue
        share_a = float(np.linalg.norm(states[-1, f] - const_a[-1, f])) / top_a
        share_b = float(np.linalg.norm(ref[-1, f] - const_b[-1, f])) / top_b
        level_share[ctx.H.FEATURE_NAMES[f]] = {"path_a_model": share_a, "path_b_expm": share_b, "abs_diff": abs(share_a - share_b)}
    final_harness = ctx.H.final_memory_block(X[idx : idx + 1], aux["dt"][idx : idx + 1], D_STUDY, theta)[0]
    final_model = states[-1].reshape(-1)
    fitted = fit_fold(ctx, cfg, X, y2, aux, folds[fold_k])
    model_block = fitted["model"]._memory_block(X[idx : idx + 1], aux["dt"][idx : idx + 1], None, None)[0]
    days = np.concatenate([[0.0], np.cumsum(dt[1:])])
    end_date = int(np.asarray(seq.window_end_date)[idx]) if seq.window_end_date is not None else None
    gap_counts = Counter(float(g) for g in dt[1:])
    feats = list(ctx.H.FEATURE_NAMES)
    zero_input = [feats[f] for f in range(u.shape[1]) if not np.any(u[:, f])]
    out.update({
        "dataset": meta_ds,
        "window": {"rule": "the newest window any fold evaluates (decision rule 4 as amended: the pool's last window is in no eval block)", "pool_index": idx, "pool_size": int(X.shape[0]), "window_end_date_yyyymmdd": end_date, "steps": int(u.shape[0]), "span_days": float(days[-1]), "gap_counts": {f"{k:g}": v for k, v in sorted(gap_counts.items())}, "input_sha256_float64": hashlib.sha256(np.ascontiguousarray(u, dtype=np.float64).tobytes()).hexdigest(), "states_sha256_float64": hashlib.sha256(np.ascontiguousarray(states, dtype=np.float64).tobytes()).hexdigest()},
        "eval_fold": fold_k,
        "theta": theta,
        "theta_source": f"fold {fold_k}'s data-driven theta (the fold whose eval block holds the window): the theta the model used to predict it",
        "d": D_STUDY,
        "alignment": "previous (the service): step k integrates u[k-1]",
        "checks": {
            "per_feature_state_rel_err_model_vs_expm": dict(zip(feats, per_feature_err)),
            "max_state_rel_err": max(per_feature_err),
            "tolerance": STATE_TOL,
            "within_tolerance": max(per_feature_err) <= STATE_TOL,
            "final_state_equals_harness_final_memory_block_exactly": bool(np.array_equal(final_model, final_harness)),
            "final_state_equals_fitted_model_memory_block_exactly": bool(np.array_equal(final_model, model_block)),
        },
        "features_with_zero_input_in_window": zero_input,
        "readout_state_share_not_explained_by_window_mean_level": level_share,
        "readout_state_share_reading": "||m_final - m_final(constant input at the window's mean level)|| / ||m_final|| per feature: near 0 means the readout-step state is mostly the switch-on transient of a level (zero initial state, theta about the window's span), with the path a small perturbation on it",
        "scaling": "each feature's panel divides every state by that feature's max |state| over the window and the orders; the factors are not written",
        "data_policy": "no input value, state or price row is written to this file or any other: hashes, the window-end date, gap counts and errors only",
    })
    fig, axes = plt.subplots(3, 5, figsize=(15.0, 8.6), constrained_layout=True, sharex=True)
    cmap = plt.get_cmap("viridis")
    for f, ax in enumerate(axes.ravel()):
        s = states[:, f, :]
        scale = float(np.max(np.abs(s)))
        for i in range(D_STUDY):
            ax.plot(days, s[:, i] / scale if scale > 0 else s[:, i], color=cmap(i / (D_STUDY - 1)), lw=0.9)
        ax.axhline(0.0, color="0.6", lw=0.5)
        share = level_share.get(feats[f])
        ax.set_title(f"{feats[f]}" + ("  (input all zero)" if feats[f] in zero_input else f"  (not the level: {share['path_b_expm']:.2f})" if share else ""))
        if f % 5 == 0:
            ax.set_ylabel("state / max |state|")
        if f >= 10:
            ax.set_xlabel("calendar days from the window's first row")
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, D_STUDY - 1))
    fig.colorbar(sm, ax=axes, shrink=0.6, label="Legendre order i", location="right")
    fig.suptitle(f"V5  memory states m_i(t) of each feature over one window: {meta_ds['dataset']}, the newest window any fold evaluates (ends {end_date}), d = {D_STUDY}, theta = {theta:g} days (fold {fold_k}), raw inputs, zero initial state\n(not the level: x) = the share of the readout-step state's norm that a constant input at the window's mean level, switched on at the first row, does not explain", fontsize=10)
    png = ctx.save_png(fig, "v5_memory_trajectories.png", dpi=80)
    out["png"] = png.name
    ctx.save_json("v5_memory_trajectories.json", out)
    level_diffs = [v["abs_diff"] for v in level_share.values() if v]
    return {"status": "DONE", "png": png.name, "checks": out["checks"] | {"per_feature_state_rel_err_model_vs_expm": None, "level_share_paths_max_abs_diff": max(level_diffs) if level_diffs else None}, "level_share": {k: (None if v is None else round(v["path_b_expm"], 6)) for k, v in level_share.items()}}


# --------------------------------------------------------------------------------------------------------------------
# V6: readout weights (linear) and mean absolute gradients (RFF) per feature x Legendre order
# --------------------------------------------------------------------------------------------------------------------


def linear_coef_check(ctx: Ctx, model: Any, X: Any, aux_train: dict[str, Any], y_train: Any) -> dict[str, Any]:
    """Path B: the standardised design re-built here, then an augmented least-squares solve at the selected lambda."""
    np = ctx.np
    M = model._memory_block(X, aux_train.get("dt"), aux_train.get("readout_mask"), aux_train.get("seq_lengths"))
    mean = M.mean(axis=0)
    std = M.std(axis=0)
    std = np.where(std > 0.0, std, 1.0)
    stats_equal = bool(np.array_equal(mean, model._readout._mean) and np.array_equal(std, model._readout._std))
    side = model._side_channel(aux_train.get("target_dt"), M.shape[0])
    feats = np.concatenate([(M - mean) / std, side], axis=1)
    fmean = feats.mean(axis=0)
    ymean = y_train.mean(axis=0)
    lam = float(model.ridge)
    p = feats.shape[1]
    aug = np.concatenate([feats - fmean, math.sqrt(lam) * np.eye(p)], axis=0)
    rhs = np.concatenate([y_train - ymean, np.zeros((p, y_train.shape[1]))], axis=0)
    beta, *_ = np.linalg.lstsq(aug, rhs, rcond=None)
    bias = ymean - fmean @ beta
    coef_b = np.concatenate([beta, bias[None, :]], axis=0)
    err = rel_err(np, model._readout.coef, coef_b)
    return {"standardisation_stats_equal_model": stats_equal, "lambda": lam, "coef_rel_err_model_vs_augmented_lstsq": err, "tolerance": COEF_TOL, "within_tolerance": err <= COEF_TOL, "cond_centred_standardised_design": float(np.linalg.cond(feats - fmean))}


def rff_gradients(ctx: Ctx, model: Any, X_eval: Any, aux_eval: dict[str, Any]) -> tuple[Any, dict[str, Any]]:
    """Path A: the analytic gradient of the prediction w.r.t. each standardised memory column; path B: central differences."""
    np = ctx.np
    ro = model._readout
    M = model._memory_block(X_eval, aux_eval.get("dt"), aux_eval.get("readout_mask"), aux_eval.get("seq_lengths"))
    side = model._side_channel(aux_eval.get("target_dt"), M.shape[0])
    mz = (M - ro._mean) / ro._std
    width = ro._W.shape[1]
    phase = mz @ ro._W + ro._b
    grad = -math.sqrt(2.0 / width) * (np.sin(phase) * ro._beta[:width, 0][None, :]) @ ro._W.T  # (n_eval, F*d)
    fd = np.zeros_like(grad)
    for j in range(M.shape[1]):
        plus = M.copy()
        minus = M.copy()
        plus[:, j] += FD_STEP * ro._std[j]
        minus[:, j] -= FD_STEP * ro._std[j]
        fd[:, j] = (ro.predict(plus, side)[:, 0] - ro.predict(minus, side)[:, 0]) / (2.0 * FD_STEP)
    err = rel_err(np, grad, fd)
    pred_direct = ro.predict(M, side)
    pred_model = model.predict(X_eval, **aux_eval)
    return np.mean(np.abs(grad), axis=0), {"grad_rel_err_analytic_vs_central_difference": err, "fd_step_standardised_units": FD_STEP, "tolerance": GRAD_TOL, "within_tolerance": err <= GRAD_TOL, "readout_predict_equals_model_predict": bool(np.array_equal(pred_direct, np.asarray(pred_model).reshape(pred_direct.shape))), "gamma": float(ro.gamma), "D": int(width)}


def linear_contributions(ctx: Ctx, model: Any, X_eval: Any, aux_eval: dict[str, Any], pred: Any, y_eval: Any, feats: list[str]) -> tuple[Any, dict[str, Any]]:
    """|coef_j * Mz_j| over the eval rows (what a linear readout does with the rows it predicts), and its decomposition check.

    An addition to plan Part 8's V6 (which names the weights only): a weight says nothing about the eval rows, and a
    standardised column far outside its training support multiplies even a shrunk weight."""
    np = ctx.np
    ro = model._readout
    width = len(feats) * D_STUDY
    M = model._memory_block(X_eval, aux_eval.get("dt"), aux_eval.get("readout_mask"), aux_eval.get("seq_lengths"))
    mz = (M - ro._mean) / ro._std
    coef = ro.coef
    terms = mz * coef[:width, 0][None, :]
    side = model._side_channel(aux_eval.get("target_dt"), M.shape[0])
    recon = terms.sum(axis=1) + (side @ coef[width:-1, 0] if side.shape[1] else 0.0) + coef[-1, 0]  # path B: the sum of the parts
    contrib = np.abs(terms)
    peak = np.max(contrib, axis=0)
    j = int(np.argmax(peak))
    detail = {
        "decomposition_max_abs_diff_vs_model_predict": float(np.max(np.abs(recon - np.asarray(pred).reshape(-1)))),
        "largest_single_contribution": {"feature": feats[j // D_STUDY], "order": j % D_STUDY, "max_abs_contribution": float(peak[j]), "max_abs_standardised_value_of_that_column": float(np.max(np.abs(mz[:, j])))},
        "max_abs_standardised_value_any_column": float(np.max(np.abs(mz))),
        "prediction_std": float(np.std(pred)),
        "eval_target_std": float(np.std(y_eval)),
    }
    return contrib.mean(axis=0).reshape(len(feats), D_STUDY), detail


def v6_figure(ctx: Ctx, arrays: dict[str, Any], meta_ds: dict[str, Any], cells: dict[str, dict[str, Any]]) -> dict[str, Any]:
    np = ctx.np
    plt = ctx.plt
    out: dict[str, Any] = ctx.record("V6: linear readout weights (standardised memory columns) as a feature by Legendre-order heatmap; for RFF readouts the mean absolute gradient of the prediction w.r.t. each standardised memory column over the eval rows", seeds={"rff random_seed": 0, "note": "the model's default random_seed 0, fixed across folds (readouts.py: W and b drawn from default_rng(random_seed) inside fit)"})
    feats = list(ctx.H.FEATURE_NAMES)
    n_f = len(feats)
    results = {}
    panels = {}
    for key in ("d", "c", "a"):
        cell = cells[key]
        cfg = cell["cfg"]
        harness_result = ctx.H.run_crossval(arrays, cfg)
        stored = cell["stored"]["result"]["fold_r2"]
        _seq, X, y2, folds, aux = pool_and_folds(ctx, arrays, cfg)
        fold_rows = []
        for k, fold in enumerate(folds):
            fitted = fit_fold(ctx, cfg, X, y2, aux, fold)
            model = fitted["model"]
            row: dict[str, Any] = {"fold": k, "n_train": int(fitted["train_idx"].size), "n_eval": int(fitted["eval_idx"].size), "theta": float(model.theta), "r2_eval_this_loop": fitted["r2"], "r2_eval_run_crossval": harness_result["fold_r2"][k], "r2_eval_stored_s1": stored[k]}
            row["r2_equal_all_three"] = fitted["r2"] == harness_result["fold_r2"][k] == stored[k]
            if model._readout.kind == "linear":
                coef = model._readout.coef
                values = coef[: n_f * D_STUDY, 0].reshape(n_f, D_STUDY)
                row.update({"ridge_selected": float(model.ridge), "gcv_null_model": model._readout.null_model_, "gcv_at_edge": model._readout.gcv_at_edge_, "coef_target_dt": float(coef[n_f * D_STUDY, 0]) if coef.shape[0] == n_f * D_STUDY + 2 else None, "coef_bias": float(coef[-1, 0]), "coef_feature_by_order": values, "check": linear_coef_check(ctx, model, X[fitted["train_idx"]], fitted["fit_aux"], y2[fitted["train_idx"]])})
                contrib, detail = linear_contributions(ctx, model, X[fitted["eval_idx"]], fitted["eval_aux"], fitted["pred"], y2[fitted["eval_idx"]], feats)
                row.update({"eval_mean_abs_contribution_feature_by_order": contrib, "eval_contribution": detail})
                panels[("d_contrib", k)] = (contrib, row)
            else:
                mean_abs, check = rff_gradients(ctx, model, X[fitted["eval_idx"]], fitted["eval_aux"])
                values = mean_abs.reshape(n_f, D_STUDY)
                row.update({"ridge": float(model._readout.ridge), "mean_abs_grad_feature_by_order": values, "check": check})
            panels[(key, k)] = (values, row)
            fold_rows.append(row)
        results[key] = {"label": cell["label"], "cfg": cfg, "stored_task_ids": cell["task_ids"], "cv_r2_run_crossval": harness_result["cv_r2"], "cv_r2_stored_s1": cell["stored"]["result"]["cv_r2"], "reproduced_bit_for_bit": all(r["r2_equal_all_three"] for r in fold_rows), "folds": fold_rows}
    reproduced = all(r["reproduced_bit_for_bit"] for r in results.values())
    out.update({"dataset": meta_ds, "cells": results, "reproduced_all": reproduced, "layout": "column j of M is feature j // d, Legendre order j % d (LMURegressor._memory_block's reshape of (n, F, d))"})
    if not reproduced:
        out["png"] = None
        ctx.save_json("v6_readout_weights.json", out)
        return {"status": "NOT REPRODUCED (figure not drawn)", "png": None, "checks": {"reproduced_all": False}}
    fig, axes = plt.subplots(4, 5, figsize=(17.0, 13.6), constrained_layout=True)
    for row_i, key in enumerate(("d", "d_contrib", "c", "a")):
        for k in range(5):
            ax = axes[row_i, k]
            values, row = panels[(key, k)]
            if key == "d":
                vmax = float(np.max(np.abs(values))) or 1.0
                img = ax.imshow(values, cmap="RdBu_r", vmin=-vmax, vmax=vmax, aspect="auto", interpolation="nearest")
                flag = " null model" if row.get("gcv_null_model") else ""
                ax.set_title(f"(d) linear/gcv  fold {k}: lambda {row['ridge_selected']:g}{flag}\neval r2 {row['r2_eval_stored_s1']:.3f}", fontsize=8)
                fig.colorbar(img, ax=ax, shrink=0.85, label="coefficient" if k == 4 else None)
            elif key == "d_contrib":
                img = ax.imshow(values, cmap="magma", vmin=0.0, aspect="auto", interpolation="nearest")
                top = row["eval_contribution"]["largest_single_contribution"]
                ax.set_title(f"(d) mean |coef x Mz| over eval rows, fold {k}\nlargest: {top['feature']} i={top['order']}, max |z| {top['max_abs_standardised_value_of_that_column']:.3g}", fontsize=8)
                fig.colorbar(img, ax=ax, shrink=0.85, label="mean |contribution|" if k == 4 else None)
            else:
                img = ax.imshow(values, cmap="viridis", vmin=0.0, aspect="auto", interpolation="nearest")
                ax.set_title(f"({key}) {results[key]['label']}  fold {k}\neval r2 {row['r2_eval_stored_s1']:.4f}", fontsize=8)
                fig.colorbar(img, ax=ax, shrink=0.85, label="mean |d y_hat / d Mz|" if k == 4 else None)
            ax.set_yticks(range(n_f))
            ax.set_yticklabels(feats if k == 0 else [], fontsize=6.5)
            ax.set_xticks(range(0, D_STUDY, 3))
            if row_i == 3:
                ax.set_xlabel("Legendre order i")
    fig.suptitle(f"V6  readout sensitivity per feature x Legendre order, {meta_ds['dataset']}, every fold, d = {D_STUDY}, theta auto. Row 1: linear coefficients on standardised columns (signed); row 2 (an addition to plan Part 8):\nthe linear terms |coef x Mz| averaged over the eval rows; rows 3-4: RFF mean |gradient| w.r.t. standardised columns over the eval rows. Every fold's r2 equals the study's stored S1 record bit for bit. One colour scale per panel.", fontsize=9.5)
    png = ctx.save_png(fig, "v6_readout_weights.png", dpi=80)
    out["png"] = png.name
    ctx.save_json("v6_readout_weights.json", out)
    checks = {"reproduced_all": True, "linear_coef_within_tolerance_folds": [r["check"]["within_tolerance"] for r in results["d"]["folds"]], "linear_coef_rel_err": [r["check"]["coef_rel_err_model_vs_augmented_lstsq"] for r in results["d"]["folds"]], "linear_decomposition_max_abs_diff": [r["eval_contribution"]["decomposition_max_abs_diff_vs_model_predict"] for r in results["d"]["folds"]], "linear_largest_eval_contribution": [r["eval_contribution"]["largest_single_contribution"] for r in results["d"]["folds"]], "rff_grad_rel_err": {key: [r["check"]["grad_rel_err_analytic_vs_central_difference"] for r in results[key]["folds"]] for key in ("c", "a")}}
    return {"status": "DONE", "png": png.name, "checks": checks}


# --------------------------------------------------------------------------------------------------------------------
# V4: the dead-mode map, drawn from L0's N7 table only
# --------------------------------------------------------------------------------------------------------------------

#: The shape this plotter reads (L0's brief asks N7 to "write it as JSON too" without fixing keys, so the keys are an
#: assumption, matched loosely): somewhere in the file, a list of operating-point records, each with ``d``, ``theta``,
#: optionally a look-back (``lookback`` / ``look_back`` / ``lb``) and per-mode data under ``modes`` (a list of records
#: with an eigenvalue ``lambda_re`` / ``lambda_im`` (or ``re`` / ``im``) and ``abs_exp_z`` keyed by gap) or as parallel
#: lists ``lambda_re``, ``lambda_im`` and ``abs_exp_z`` (a dict gap -> list). Anything else: PENDING, with the reason.
N7_SHAPE_DOC = "a list of operating-point records with d, theta, an optional look-back, and per mode an eigenvalue (lambda_re, lambda_im) and |exp(z)| per gap (abs_exp_z: {gap: value}); see N7_SHAPE_DOC in the script"


def _n7_rows(doc: Any) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def visit(node: Any) -> None:
        if isinstance(node, dict):
            if "d" in node and "theta" in node and ("modes" in node or "abs_exp_z" in node or "lambda_re" in node):
                rows.append(node)
                return
            for value in node.values():
                visit(value)
        elif isinstance(node, list):
            for value in node:
                visit(value)

    visit(doc)
    parsed = []
    for row in rows:
        modes = []
        if isinstance(row.get("modes"), list):
            for m in row["modes"]:
                re_l = m.get("lambda_re", m.get("re"))
                im_l = m.get("lambda_im", m.get("im", 0.0))
                if re_l is None:
                    continue
                modes.append({"re": float(re_l), "im": float(im_l), "abs_exp_z": {str(k): float(v) for k, v in (m.get("abs_exp_z") or {}).items()}})
        elif isinstance(row.get("lambda_re"), list):
            ims = row.get("lambda_im") or [0.0] * len(row["lambda_re"])
            table = row.get("abs_exp_z") or {}
            for i, (re_l, im_l) in enumerate(zip(row["lambda_re"], ims)):
                modes.append({"re": float(re_l), "im": float(im_l), "abs_exp_z": {str(g): float(v[i]) for g, v in table.items() if isinstance(v, list) and i < len(v)}})
        if modes:
            lookback = row.get("lookback", row.get("look_back", row.get("lb")))
            parsed.append({"d": int(row["d"]), "theta": float(row["theta"]), "lookback": lookback, "modes": modes})
    return parsed


def v4_figure(ctx: Ctx) -> dict[str, Any]:
    np = ctx.np
    plt = ctx.plt
    candidates = sorted(p for p in L0_DIR.rglob("*.json") if "n7" in p.name.lower()) if L0_DIR.is_dir() else []
    if not candidates:
        return {"status": "PENDING", "reason": f"no N7 JSON under {rel(L0_DIR)} when the figures were generated", "expected_shape": N7_SHAPE_DOC}
    source = candidates[0]
    with open(source, encoding="utf-8") as fh:
        rows = _n7_rows(json.load(fh))
    if not rows:
        return {"status": "PENDING", "reason": f"{rel(source)} exists but no operating-point records of the expected shape were found", "source": rel(source), "source_sha256": sha256_file(source), "expected_shape": N7_SHAPE_DOC}
    gaps = sorted({g for r in rows for m in r["modes"] for g in m["abs_exp_z"]}, key=float)
    labels = [f"d {r['d']}, theta {r['theta']:g}" + (f", lb {r['lookback']}" if r["lookback"] is not None else "") for r in rows]
    fig, axes = plt.subplots(1, 1 + max(1, len(gaps[:2])), figsize=(13.0, 0.32 * len(rows) + 3.0), constrained_layout=True)
    ax = axes[0]
    for d in sorted({r["d"] for r in rows}):
        r0 = next(r for r in rows if r["d"] == d)
        ax.scatter([m["re"] for m in r0["modes"]], [m["im"] for m in r0["modes"]], s=10, label=f"d {d}")
    ax.set_xlabel("Re(lambda)")
    ax.set_ylabel("Im(lambda)")
    ax.set_title("eigenvalues of A (from N7)")
    ax.legend(fontsize=7)
    for gi, gap in enumerate(gaps[:2]):
        ax = axes[1 + gi]
        width = max(len(r["modes"]) for r in rows)
        grid = np.full((len(rows), width), np.nan)
        for ri, r in enumerate(rows):
            ordered = sorted(r["modes"], key=lambda m: -m["re"])
            for mi, m in enumerate(ordered):
                value = m["abs_exp_z"].get(gap)
                if value is not None and value > 0:
                    grid[ri, mi] = math.log10(value)
        img = ax.imshow(grid, aspect="auto", cmap="magma", interpolation="nearest")
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels(labels if gi == 0 else [], fontsize=6.5)
        ax.set_xlabel("mode (slowest first)")
        ax.set_title(f"log10 |exp(z)| per step, gap {gap} (from N7)")
        fig.colorbar(img, ax=ax, shrink=0.8)
    fig.suptitle(f"V4  dead-mode map, drawn from {rel(source)}", fontsize=10)
    png = ctx.save_png(fig, "v4_dead_mode_map.png", dpi=90)
    out = ctx.record("V4: the dead-mode map (eigenvalues of A and |exp(z)| per mode at the study's operating points), drawn from L0's N7 table")
    out.update({"source": rel(source), "source_sha256": sha256_file(source), "rows_parsed": len(rows), "gaps": gaps, "png": png.name})
    ctx.save_json("v4_dead_mode_map.json", out)
    return {"status": "DONE", "png": png.name, "source": rel(source), "source_sha256": out["source_sha256"]}


# --------------------------------------------------------------------------------------------------------------------
# figures: the driver
# --------------------------------------------------------------------------------------------------------------------


def cmd_figures(args: argparse.Namespace) -> int:
    t0 = time.time()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    pinned = load_pinned_env()
    activation = pinned.activate(blas_threads="1")  # before anything imports numpy, the model or the harness
    ctx = Ctx(out_dir, pinned, activation)
    import logging

    logging.getLogger("juniper_recurrence_model.readouts").setLevel(logging.ERROR)  # GCV edge warnings: recorded in the JSON instead
    status: dict[str, Any] = {}
    ops = operating_points(ctx)
    status["V2"] = v2_figure(ctx, ops["_chosen"])
    status["V3"] = v3_figure(ctx, ops)
    arrays, meta_ds = load_dataset(ctx, CELL_DATASET)
    cells = {}
    for key, label, want in CARRIED:
        stored, task_ids = stored_s1_record(CELL_DATASET, want)
        if stored is None:
            raise SystemExit(f"no unique stored S1 record for carried row ({key}) {label} on {CELL_DATASET}")
        cells[key] = {"label": label, "cfg": stored["cfg"], "stored": stored, "task_ids": task_ids}
    status["V1"] = v1_figure(ctx, arrays, meta_ds, cells)
    status["V5"] = v5_figure(ctx, arrays, meta_ds, cells["d"])
    status["V6"] = v6_figure(ctx, arrays, meta_ds, cells)
    status["V4"] = v4_figure(ctx)
    status["V7"] = {"status": "PENDING", "reason": "V7 is drawn from L5's T3.2 fits (Phase 2), which do not exist yet"}
    oversize = {p.name: p.stat().st_size for p in ctx.outputs if p.suffix == ".png" and p.stat().st_size > PNG_MAX_BYTES}
    manifest = ctx.record("L3 figure manifest: every output's sha256, each figure's status and headline checks")
    manifest.update({"out_dir": rel(out_dir), "figures": status, "png_over_400kb": oversize, "outputs": {p.name: {"sha256": sha256_file(p), "bytes": p.stat().st_size} for p in sorted(ctx.outputs)}, "usage": usage_record(t0), "decision_rules": "written before any figure was computed; stated in notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-TOPOLOGY-VISUALIZATION-SURVEY.md"})
    path = out_dir / "manifest.json"
    write_json(path, manifest)
    print(json.dumps({"manifest": rel(path), "sha256": sha256_file(path), "status": {k: v["status"] for k, v in status.items()}, "png_over_400kb": oversize, "usage": manifest["usage"]}, indent=1))
    return 0 if not oversize else 1


# --------------------------------------------------------------------------------------------------------------------
# compare: a review re-run against the committed outputs
# --------------------------------------------------------------------------------------------------------------------


#: Files ``figures`` does not write: a ``figures`` re-run is not expected to hold them.
NOT_COMPARED = {"survey_index.json": "written by index (a later fetch differs wherever the index moved)", "determinism_check.json": "written by compare --out"}


def _strip_volatile(node: Any) -> Any:
    if isinstance(node, dict):
        return {k: _strip_volatile(v) for k, v in node.items() if k not in VOLATILE_KEYS}
    if isinstance(node, list):
        return [_strip_volatile(v) for v in node]
    return node


def _normalise_manifest(doc: dict[str, Any]) -> dict[str, Any]:
    """The manifest names its own directory and hashes the JSON outputs, which embed times: neither is compared."""
    doc = dict(doc)
    doc.pop("out_dir", None)
    doc["outputs"] = {name: entry for name, entry in (doc.get("outputs") or {}).items() if not name.endswith(".json")}
    return doc


def cmd_compare(args: argparse.Namespace) -> int:
    a_dir, b_dir = Path(args.a).resolve(), Path(args.b).resolve()
    names = sorted({p.name for p in a_dir.iterdir() if p.is_file()} | {p.name for p in b_dir.iterdir() if p.is_file()})
    report = {}
    for name in names:
        pa, pb = a_dir / name, b_dir / name
        if name in NOT_COMPARED:
            report[name] = "NOT COMPARED: " + NOT_COMPARED[name]
        elif not (pa.is_file() and pb.is_file()):
            report[name] = "MISSING in " + ("b" if pa.is_file() else "a")
        elif name.endswith(".json"):
            with open(pa, encoding="utf-8") as fa, open(pb, encoding="utf-8") as fb:
                ja, jb = json.load(fa), json.load(fb)
            if name == "manifest.json":
                ja, jb = _normalise_manifest(ja), _normalise_manifest(jb)
            report[name] = "EQUAL (volatile keys ignored)" if _strip_volatile(ja) == _strip_volatile(jb) else "DIFFERENT"
        else:
            report[name] = "BYTE-EQUAL" if sha256_file(pa) == sha256_file(pb) else "DIFFERENT"
    ok = all(v.startswith(("EQUAL", "BYTE-EQUAL", "NOT COMPARED")) for v in report.values())
    result = {"what": "a figures re-run compared with another output directory: PNG, DOT and Mermaid byte for byte, JSON after dropping volatile keys (times, durations, the manifest's directory and JSON hashes)", "generated_utc": utc_now(), "script": {"path": rel(__file__), "sha256": sha256_file(__file__)}, "a": rel(a_dir), "b": rel(b_dir), "files": report, "all_equal": ok}
    if args.out:
        write_json(Path(args.out).resolve(), result)
    print(json.dumps(result, indent=1))
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    fig = sub.add_parser("figures", help="compute V1 to V7 under the pins and write PNG + JSON")
    fig.add_argument("--out-dir", default=str(OUT_DEFAULT), help="output directory (default: the committed l3/ evidence directory)")
    idx = sub.add_parser("index", help="re-read the package index for the survey's tools with curl")
    idx.add_argument("--out-dir", default=str(OUT_DEFAULT), help="where survey_index.json goes")
    cmp_parser = sub.add_parser("compare", help="compare two output directories (volatile keys ignored)")
    cmp_parser.add_argument("a")
    cmp_parser.add_argument("b")
    cmp_parser.add_argument("--out", default=None, help="also write the report as JSON here (e.g. the evidence directory's determinism_check.json)")
    args = parser.parse_args(argv)
    if args.cmd == "figures":
        return cmd_figures(args)
    if args.cmd == "index":
        return cmd_index(args)
    return cmd_compare(args)


if __name__ == "__main__":
    raise SystemExit(main())
