#!/usr/bin/env python3
"""Compare this host's local-model setup with its record, conf/hosts/<host>/ollama.yaml.

Project:     juniper-ml
Sub-Project: local LLM hosting (Ollama)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-16
Status:      permanent utility
Related:     conf/hosts/yamaguchi/ollama.yaml; util/ollama/verify_ollama.bash (install checks);
             notes/JUNIPER_2026-12-15_JUNIPER-ECOSYSTEM_OLLAMA-LOCAL-LLM-INSTALL-AND-INTEGRATION-PLAN.md (§3.4);
             tests/test_ollama_host_record.py

verify_ollama.bash asks whether the install works. This asks whether the host still matches what was
recorded: the GPU the benchmarks ran on, the Ollama version, the service's whole environment, every model
by digest (an unrecorded model counts too), the role aliases, and the MCP server's installed copy and its
three registrations. Read-only; needs no sudo.

Usage:
  python3 util/ollama/check_host_record.py [--record FILE]

Exit codes: 0 every condition holds; 1 the host has drifted; 2 the record is invalid, or the host's
identity differs from it (a different machine, so the rest is not evaluated).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]


def _local_llm_source() -> Path:
    """juniper-orchestrator's util/local_llm/, the source of the installed MCP server since it left juniper-ml: the
    sibling of this repository's primary checkout (a worktree's parent is Juniper/worktrees/)."""
    common = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True, check=False)
    primary = Path(common.stdout.strip()).parent if common.returncode == 0 else REPO
    return primary.parent / "juniper-orchestrator" / "util" / "local_llm"

API = "http://127.0.0.1:11434"
SECTIONS = ("schema", "host", "identity", "ollama", "models", "aliases", "mcp")


class RecordError(Exception):
    pass


def tagged(name: str) -> str:
    return name if ":" in name else f"{name}:latest"


def load_record(path: Path) -> dict:
    try:
        doc = yaml.safe_load(path.read_text())
    except (OSError, yaml.YAMLError) as exc:
        raise RecordError(f"cannot read {path}: {exc}") from exc
    if not isinstance(doc, dict) or sorted(doc) != sorted(SECTIONS) or doc["schema"] != 1:
        raise RecordError(f"{path}: want exactly the sections {', '.join(SECTIONS)} with schema 1")
    unknown = [a for a, target in doc["aliases"].items() if target not in doc["models"]]
    if unknown:
        raise RecordError(f"{path}: alias target not among models: {', '.join(unknown)}")
    return doc


# ------------------------------------------------------------------------------------------- collect
def run(*cmd: str) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def api(path: str) -> dict:
    try:
        with urllib.request.urlopen(API + path, timeout=10) as resp:
            return json.loads(resp.read())
    except (OSError, ValueError):
        return {}


def sha256(path: Path) -> str | None:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None


def collect(record: dict) -> dict:
    """The live facts evaluate() compares; every value is None or empty when it cannot be read."""
    gpu = [f.strip() for f in run("nvidia-smi", "--query-gpu=name,memory.total,compute_cap", "--format=csv,noheader,nounits").split(",")]
    meminfo = Path("/proc/meminfo").read_text() if Path("/proc/meminfo").exists() else ""
    mem_kib = next((int(line.split()[1]) for line in meminfo.splitlines() if line.startswith("MemTotal:")), 0)
    env_line = run("systemctl", "show", "ollama", "-p", "Environment").removeprefix("Environment=")
    mcp = record["mcp"]
    install_dir = Path(os.path.expanduser(mcp["install_dir"]))
    registrations = {}
    for tool, where in mcp["registrations"].items():
        try:
            registrations[tool] = json.loads(Path(os.path.expanduser(where["file"])).read_text()).get(where["key"], {}).get(mcp["name"])
        except (OSError, ValueError):
            registrations[tool] = None
    return {
        "host": socket.gethostname().split(".")[0].lower(),
        "identity": {
            "gpu": gpu[0] if len(gpu) == 3 else None,
            "gpu_memory_mib": int(gpu[1]) if len(gpu) == 3 and gpu[1].isdigit() else None,
            "gpu_compute_capability": gpu[2] if len(gpu) == 3 else None,
            "cpus": os.cpu_count(),
            "memory_gib": mem_kib // (1024 * 1024),
        },
        "version": api("/api/version").get("version"),
        "service_environment": dict(pair.split("=", 1) for pair in env_line.split() if "=" in pair),
        "protect_system": run("systemctl", "show", "ollama", "-p", "ProtectSystem", "--value"),
        "tags": {m["name"]: m["digest"] for m in api("/api/tags").get("models", [])},
        "mcp_files": {name: (sha256(install_dir / name), sha256(_local_llm_source() / name)) for name in mcp["files"]},
        "registrations": registrations,
        "install_dir": str(install_dir),
    }


# ------------------------------------------------------------------------------------------ evaluate
def evaluate(record: dict, facts: dict) -> tuple[list[tuple[str, bool, str]], bool]:
    """Return (conditions, identity_ok). Each condition is (name, ok, detail)."""
    if facts["host"] != record["host"]:
        return [("host", False, f"this is {facts['host']}, the record is for {record['host']}")], False
    wrong = {k: (v, facts["identity"].get(k)) for k, v in record["identity"].items() if facts["identity"].get(k) != v}
    if wrong:
        return [("identity", False, "; ".join(f"{k}: recorded {a!r}, found {b!r}" for k, (a, b) in wrong.items()))], False

    out: list[tuple[str, bool, str]] = []
    o = record["ollama"]
    out.append(("ollama version", facts["version"] == o["version"], f"recorded {o['version']}, found {facts['version']}"))
    env_want, env_have = {k: str(v) for k, v in o["service_environment"].items()}, facts["service_environment"]
    diff = sorted(set(env_want.items()) ^ set(env_have.items()))
    out.append(("service environment", not diff, "differs: " + ", ".join(f"{k}={v}" for k, v in diff) if diff else "matches"))
    out.append(("ProtectSystem", facts["protect_system"] == o["protect_system"], f"recorded {o['protect_system']}, found {facts['protect_system']!r}"))

    tags = {tagged(n): d for n, d in facts["tags"].items()}
    aliases = {tagged(a): tagged(t) for a, t in record["aliases"].items()}
    models = {tagged(n): d for n, d in record["models"].items()}
    for name, digest in models.items():
        out.append((f"model {name}", tags.get(name) == digest, "present at the recorded digest" if tags.get(name) == digest else f"found {tags.get(name)!r}"))
    for alias, target in aliases.items():
        ok = alias in tags and tags[alias] == models[target]
        out.append((f"alias {alias} -> {target}", ok, "same digest" if ok else f"found {tags.get(alias)!r}"))
    extra = sorted(set(tags) - set(models) - set(aliases))
    out.append(("no unrecorded models", not extra, ", ".join(extra) if extra else "none"))

    mcp = record["mcp"]
    for name, (installed, repo) in facts["mcp_files"].items():
        ok = installed is not None and installed == repo
        out.append((f"MCP {name} installed copy", ok, "matches the checkout" if ok else "missing or different: rerun juniper-orchestrator's util/local_llm/install_mcp.bash"))
    server = os.path.join(facts["install_dir"], "mcp_server.py")
    for tool, entry in facts["registrations"].items():
        ok = isinstance(entry, dict) and server in entry.get("args", []) and (entry.get("env") or {}).get("JUNIPER_LOCAL_LLM_MODEL") == mcp["model"]
        out.append((f"MCP registered in {tool}", ok, f"runs the installed copy with model {mcp['model']}" if ok else f"found {entry!r}"))
    return out, True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--record", type=Path, help="default: conf/hosts/<this host>/ollama.yaml")
    args = parser.parse_args()
    path = args.record or REPO / "conf" / "hosts" / socket.gethostname().split(".")[0].lower() / "ollama.yaml"
    try:
        record = load_record(path)
    except RecordError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    conditions, identity_ok = evaluate(record, collect(record))
    for name, ok, detail in conditions:
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not identity_ok:
        print("Not evaluated further: the host is not the one recorded.")
        return 2
    failed = sum(not ok for _, ok, _ in conditions)
    print("The host matches its record." if not failed else f"{failed} condition(s) differ from the record.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
