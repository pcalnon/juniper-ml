"""Load and validate conf/orchestrator/{tiers,triage,gates,services}.yaml.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O1 to O4)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§7.3);
             tests/test_orchestrator.py

Every file is validated whole at load, and the first problem raises ConfigError naming the file and key. The CLI
turns that into exit 2, as util/host_state_check.py does with expected.yaml, so a bad threshold never reaches a
routing decision.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

DEFAULT_DIR = Path(__file__).resolve().parents[2] / "conf" / "orchestrator"
DEPLOYED_FROM = ".deployed-from"


def checkout() -> Path:
    """The git checkout this code belongs to: the one it sits in, or, for the copy util/orchestrator/deploy_services.bash
    unpacks (not a repository), the primary checkout named in its DEPLOYED_FROM file. The CLI resolves revisions,
    worktrees and the launcher there; configuration still comes from beside the code (DEFAULT_DIR)."""
    here = Path(__file__).resolve().parents[2]
    marker = here / DEPLOYED_FROM
    return Path(marker.read_text(encoding="utf-8").strip()) if marker.is_file() else here
TIERS = ("T0", "T1", "T2", "T3", "T4")
EFFORTS = ("medium", "high", "max")
DIMENSIONS = ("size", "complexity", "criticality", "difficulty", "creativity")
# What a certification may require of a task before it runs live (tiers.yaml `certified[].requires`; triage.unmet()).
REQUIREMENTS = ("names-line",)


class ConfigError(Exception):
    pass


def _need(condition: bool, where: str, message: str) -> None:
    if not condition:
        raise ConfigError(f"{where}: {message}")


def _score(value, where: str) -> None:
    _need(isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 3 * len(DIMENSIONS), where, f"must be an integer from 0 to {3 * len(DIMENSIONS)}, got {value!r}")


def _positive(value, where: str) -> None:
    _need(isinstance(value, int) and not isinstance(value, bool) and value > 0, where, f"must be a positive integer, got {value!r}")


def _read(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise ConfigError(f"{path.name}: cannot read: {exc}") from exc
    _need(isinstance(data, dict), path.name, "must be a mapping")
    _need(data.get("schema_version") == 1, f"{path.name}: schema_version", f"must be 1, got {data.get('schema_version')!r}")
    return data


def validate_tiers(data: dict) -> None:
    f = "tiers.yaml"
    tiers = data.get("tiers")
    _need(isinstance(tiers, dict) and sorted(tiers) == list(TIERS), f"{f}: tiers", f"must define exactly {', '.join(TIERS)}")
    for name, tier in tiers.items():
        where = f"{f}: tiers.{name}"
        _need(isinstance(tier, dict), where, "must be a mapping")
        _need(tier.get("executor") in ("local", "cloud"), f"{where}.executor", "must be local or cloud")
        _need(isinstance(tier.get("model"), str) and tier["model"].strip() != "", f"{where}.model", "must be a non-empty string")
        efforts = tier.get("efforts")
        _need(isinstance(efforts, list) and all(e in EFFORTS for e in efforts), f"{where}.efforts", f"must be a list drawn from {', '.join(EFFORTS)}")
        if tier["executor"] == "local":
            _need(efforts == [], f"{where}.efforts", "must be empty for a local tier")
            _positive(tier.get("context_budget_tokens"), f"{where}.context_budget_tokens")
        else:
            _need(efforts != [], f"{where}.efforts", "must name at least one effort for a cloud tier")
    for name, executor in (("T0", "local"), ("T1", "local"), ("T2", "cloud"), ("T3", "cloud"), ("T4", "cloud")):
        _need(tiers[name]["executor"] == executor, f"{f}: tiers.{name}.executor", f"must be {executor}")
    _need(data.get("shadow_route") in TIERS and tiers.get(data.get("shadow_route"), {}).get("executor") == "cloud", f"{f}: shadow_route", "must name a cloud tier")
    certified = data.get("certified")
    _need(isinstance(certified, list), f"{f}: certified", "must be a list")
    for i, entry in enumerate(certified):
        where = f"{f}: certified[{i}]"
        _need(isinstance(entry, dict) and {"tier", "category", "model", "since"} <= set(entry) <= {"tier", "category", "model", "since", "requires"}, where, "must be a mapping with tier, category, model and since, and optionally requires")
        _need(entry["tier"] in TIERS and tiers[entry["tier"]]["executor"] == "local", f"{where}.tier", "must name a local tier")
        for key in ("category", "model"):
            _need(isinstance(entry[key], str) and entry[key].strip() != "", f"{where}.{key}", "must be a non-empty string")
        _need(isinstance(entry["since"], str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", entry["since"]) is not None, f"{where}.since", "must be a quoted YYYY-MM-DD date")
        if "requires" in entry:
            requires = entry["requires"]
            _need(isinstance(requires, list) and requires != [] and all(r in REQUIREMENTS for r in requires), f"{where}.requires", f"must be a non-empty list of {', '.join(REQUIREMENTS)}")
    pairs = [(e["tier"], e["category"]) for e in certified]
    _need(len(pairs) == len(set(pairs)), f"{f}: certified", "must certify each (tier, category) at most once")


def validate_triage(data: dict, tiers: dict) -> None:
    f = "triage.yaml"
    size = data.get("size")
    _need(isinstance(size, dict), f"{f}: size", "must be a mapping")
    max_files = size.get("max_files_for_2")
    _need(isinstance(max_files, int) and not isinstance(max_files, bool) and max_files >= 2, f"{f}: size.max_files_for_2", f"must be an integer of at least 2, got {max_files!r}")
    rules = data.get("tiers")
    _need(isinstance(rules, dict) and sorted(rules) == ["T0", "T1", "T2"], f"{f}: tiers", "must define exactly T0, T1 and T2")
    expected = {"T0": {"max_each", "max_total"}, "T1": {"max_total", "max_criticality", "max_complexity"}, "T2": {"max_criticality", "max_difficulty"}}
    for name, keys in expected.items():
        _need(isinstance(rules[name], dict) and set(rules[name]) == keys, f"{f}: tiers.{name}", f"must have exactly {', '.join(sorted(keys))}")
        for key in keys:
            value = rules[name][key]
            if key == "max_total":
                _score(value, f"{f}: tiers.{name}.{key}")
            else:
                _need(isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 3, f"{f}: tiers.{name}.{key}", f"must be an integer from 0 to 3, got {value!r}")
    _need(rules["T0"]["max_total"] <= rules["T1"]["max_total"], f"{f}: tiers.T0.max_total", "must not exceed tiers.T1.max_total")
    efforts = data.get("effort_by_max_score")
    _need(isinstance(efforts, dict) and sorted(efforts) == [0, 1, 2, 3], f"{f}: effort_by_max_score", "must map each of 0, 1, 2 and 3")
    _need(all(v in EFFORTS for v in efforts.values()), f"{f}: effort_by_max_score", f"values must be drawn from {', '.join(EFFORTS)}")
    ranks = [EFFORTS.index(efforts[k]) for k in (0, 1, 2, 3)]
    _need(ranks == sorted(ranks), f"{f}: effort_by_max_score", "must not fall as the score rises")
    cats = data.get("t4_categories")
    _need(isinstance(cats, list) and all(isinstance(c, str) and c.strip() for c in cats), f"{f}: t4_categories", "must be a list of non-empty strings")
    lead = data.get("min_lead_tier")
    _need(lead in TIERS and tiers[lead]["executor"] == "cloud", f"{f}: min_lead_tier", "must name a cloud tier")


def validate_gates(data: dict) -> None:
    f = "gates.yaml"
    floor = (data.get("coverage") or {}).get("changed_lines_floor_percent")
    _need(isinstance(floor, (int, float)) and not isinstance(floor, bool) and 0 < floor <= 100, f"{f}: coverage.changed_lines_floor_percent", f"must be a number in (0, 100], got {floor!r}")
    _positive((data.get("retry") or {}).get("max_local_attempts"), f"{f}: retry.max_local_attempts")
    _positive((data.get("probe") or {}).get("max_models"), f"{f}: probe.max_models")
    _positive((data.get("probe") or {}).get("max_minutes"), f"{f}: probe.max_minutes")
    models = data["probe"].get("models")
    _need(isinstance(models, list) and 2 <= len(models) <= data["probe"]["max_models"] and all(isinstance(m, str) and m.strip() for m in models), f"{f}: probe.models", "must list 2 to probe.max_models model names")
    cert = data.get("certification")
    _need(isinstance(cert, dict), f"{f}: certification", "must be a mapping")
    for key in ("shadow_attempts", "min_gate_passes", "min_approved_without_rework", "decertify_failures_in_last_10"):
        _positive(cert.get(key), f"{f}: certification.{key}")
    for key in ("min_gate_passes", "min_approved_without_rework"):
        _need(cert[key] <= cert["shadow_attempts"], f"{f}: certification.{key}", "must not exceed certification.shadow_attempts")
    _need(cert["decertify_failures_in_last_10"] <= 10, f"{f}: certification.decertify_failures_in_last_10", "must be at most 10")
    cloud = data.get("cloud") or {}
    for key in ("max_running_sessions", "max_t4_sessions_per_day"):
        _positive(cloud.get(key), f"{f}: cloud.{key}")
    _need(isinstance(cloud.get("keep_anthropic_api_key"), bool), f"{f}: cloud.keep_anthropic_api_key", "must be true or false")
    settle = cloud.get("launch_settle_seconds")
    _need(isinstance(settle, int) and not isinstance(settle, bool) and settle >= 0, f"{f}: cloud.launch_settle_seconds", f"must be an integer of at least 0, got {settle!r}")
    _need(isinstance((data.get("memory") or {}).get("local_models_write"), bool), f"{f}: memory.local_models_write", "must be true or false")


SERVICE_KEYS = {
    "worker": ("poll_seconds", "lease_seconds", "max_leases", "min_free_vram_mib", "verify_timeout_seconds"),
    "watchdog": ("heartbeat_stale_seconds", "attempt_budget_minutes", "sandbox_max_age_hours", "min_free_disk_gib", "gpu_wait_alert_minutes"),
}


def validate_services(data: dict) -> None:
    f = "services.yaml"
    for section, keys in SERVICE_KEYS.items():
        values = data.get(section)
        _need(isinstance(values, dict) and set(values) == set(keys), f"{f}: {section}", f"must have exactly {', '.join(keys)}")
        for key in keys:
            _positive(values[key], f"{f}: {section}.{key}")
    _need(data["worker"]["lease_seconds"] >= 60, f"{f}: worker.lease_seconds", "must be at least 60: the worker renews it every third")
    _need(data["watchdog"]["heartbeat_stale_seconds"] > data["worker"]["poll_seconds"], f"{f}: watchdog.heartbeat_stale_seconds", "must exceed worker.poll_seconds, or an idle worker reads as dead")


def load(config_dir: Path | str | None = None) -> dict:
    """Return {"tiers", "triage", "gates", "services", "hash"}; raise ConfigError on the first invalid value."""
    directory = Path(config_dir) if config_dir else DEFAULT_DIR
    tiers = _read(directory / "tiers.yaml")
    validate_tiers(tiers)
    triage = _read(directory / "triage.yaml")
    validate_triage(triage, tiers["tiers"])
    gates = _read(directory / "gates.yaml")
    validate_gates(gates)
    services = _read(directory / "services.yaml")
    validate_services(services)
    canonical = json.dumps({"tiers": tiers, "triage": triage, "gates": gates, "services": services}, sort_keys=True, default=str)
    return {"tiers": tiers, "triage": triage, "gates": gates, "services": services, "hash": hashlib.sha256(canonical.encode()).hexdigest()[:16]}
