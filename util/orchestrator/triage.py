"""Score a task on five dimensions and choose its tier, effort and route.

Project:     juniper-ml
Sub-Project: orchestrator
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-17
Status:      permanent utility (phases O1 and O6)
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md (§4);
             util/local_llm/triage.py (the hard exclusions imported here); conf/orchestrator/triage.yaml;
             tests/test_orchestrator.py

How a task is scored
--------------------
Each dimension (size, complexity, criticality, difficulty, creativity) gets 0 to 3 from deterministic signals:
the words in the task's title and description, the files and repositories it names, and whether it has a
mechanical check. Every score carries its reasons. A decomposer (a person now, a model later) may raise a score
with a reason; a raise never lowers one.

Hard exclusions come first. Every rule in util/local_llm/triage.py's EXCLUDED_TOPICS and EXCLUDED_PATHS, and the
orchestrator's own CRITICAL_TOPICS and CRITICAL_PATHS below, force criticality 3. The orchestrator adds rules the
route-B MCP server does not need: process signaling and the stack scripts the juniper-ml AGENTS.md hazard names,
because a wrong kill destroys work, and the data contract and security wording of §4.1's criticality 3.

Anything the signals cannot place scores high: no files named is size 2 and criticality 2. One cap goes the other
way: a task that changes only documentation has complexity at most 1, whatever subject its text names.

How a tier is chosen (§4.2)
---------------------------
In order: a T4 category, difficulty 3 or creativity 3 is T4; criticality 3, or difficulty 2 with complexity 3, is
T3; then T0, T1 and T2 by the thresholds in triage.yaml, T0 and T1 only with a mechanical check (T1 also caps
complexity, so concurrency work never reaches a local model by low criticality alone). A local tier runs
live only for a certified (tier, category) pair in tiers.yaml, on the model the certification names, and only
until that model fails decertify_failures_in_last_10 of its last 10 live attempts in the category (phase O6),
and only for a task that meets what the certification `requires` (unmet(): `names-line` asks the description to
name the one line to change, with its number and exact text, as §9.12's tightened tasks do); otherwise the task runs on tiers.yaml's shadow_route and the local tier attempts it in shadow (§6.3). A live
attempt that fails escalates its task to the shadow_route's tier (§4.5, escalate()).
"""

from __future__ import annotations

import fnmatch
import importlib.util
import re
from pathlib import Path

from orchestrator.config import DIMENSIONS, EFFORTS, TIERS

_LOCAL = Path(__file__).resolve().parents[1] / "local_llm" / "triage.py"
_spec = importlib.util.spec_from_file_location("juniper_local_llm_triage", _LOCAL)
local_triage = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(local_triage)

# (reason, description pattern), word-bounded and case-insensitive, on top of local_triage.EXCLUDED_TOPICS.
CRITICAL_TOPICS: list[tuple[str, str]] = [
    ("process signaling", r"\b(kill(s|ed|ing)?|killpg|sig(kill|term|int)|setsid|process groups?|pgids?)\b"),
    ("data contract", r"\b(data contract|npz|x_train|generator_version|dataset_id)\b"),
    ("security", r"\b(security|vulnerab\w*|cve-\d+|authenticat\w*|authori[sz]\w*)\b"),
]

# (reason, glob), on top of local_triage.EXCLUDED_PATHS.
CRITICAL_PATHS: list[tuple[str, str]] = [
    ("AGENTS.md hazard: services launched under nohup", "util/experiment_stack.bash"),
    ("AGENTS.md hazard: services launched under nohup", "util/isolated_stack.bash"),
    ("process signaling", "tests/process_cleanup.py"),
]

# Path classes for criticality below 3, first match wins; anything unmatched is shipped code (2).
PATH_CRITICALITY: list[tuple[int, str, str]] = [
    (0, "docs, notes or scratch", "*.md"),
    (0, "docs, notes or scratch", "notes/*"),
    (0, "docs, notes or scratch", "docs/*"),
    (0, "docs, notes or scratch", "prompts/*"),
    (0, "docs, notes or scratch", "reports/*"),
    (0, "docs, notes or scratch", "tmp/*"),
    (0, "docs, notes or scratch", "util/ad-hoc/*"),
    (1, "tests or tooling", "tests/*"),
    (1, "tests or tooling", "*/tests/*"),
    (1, "tests or tooling", "util/*"),
    (1, "tests or tooling", "scripts/*"),
    (1, "tests or tooling", "conf/*"),
]

# A task whose every file matches one of these changes prose only, so the subject its text names (a teardown, a
# protocol) does not make the work itself concurrent: complexity is capped at 1.
DOC_ONLY = ("*.md", "docs/*", "notes/*", "prompts/*")

MECHANICAL = r"\b(typos?|spelling|renam\w*|reword\w*|reformat\w*|docstrings?|comments?|version (stamps?|rows?)|changelog)\b"
UNIT = r"\b(docstrings?|typos?|comments?|one function|a single function|one line|a constant)\b"

COMPLEXITY = [
    (3, "concurrency, signals, state machines or protocols", r"\b(concurren\w*|races?|racy|locks?|locking|threads?|threading|async\w*|signal\w*|process groups?|setsid|kill\w*|teardown|state machines?|protocols?|websockets?|daemons?|leases?)\b"),
    (2, "interacting modules", r"\b(across|interfaces?|integration|refactor\w*|schemas?|migrations?|modules|wiring|pipelines?)\b"),
    (0, "mechanical", MECHANICAL),
]

DIFFICULTY = [
    (3, "no prior art", r"\b(no prior art|novel|research questions?|unexplored)\b"),
    (2, "root cause or decision unknown", r"\b(root[- ]causes?|unknown cause|not settled|unsettled|undecided|investigat\w*|flaky|intermittent\w*|diagnos\w*)\b"),
    (0, "known recipe", MECHANICAL),
]

CREATIVITY = [
    (3, "architecture or research design", r"\b(architect\w*|research design|system design)\b"),
    (2, "an API or file design", r"\b(design\w*|new (api|cli|schema|format|interface|command)|apis?)\b"),
    (1, "naming and wording", r"\b(nam(e|es|ing)|wording|prose|docs?|documentation|notes?|messages?|handoffs?|questions?|draft\w*|changelog|readme|entr(y|ies))\b"),
]


def _norm(path: str) -> str:
    return re.sub(r"^(\./)+", "", path)


def _first_match(rules, text: str, default: tuple[int, str]) -> tuple[int, str]:
    """The highest-scoring rule whose pattern matches; rules are ordered high to low except a trailing 0."""
    hits = [(score, label) for score, label, pattern in rules if re.search(pattern, text, flags=re.I)]
    high = [h for h in hits if h[0] > 0]
    if high:
        return max(high)
    return hits[0] if hits else default


def hard_exclusions(text: str, files: list[str]) -> list[str]:
    reasons = set()
    for reason, pattern in local_triage.EXCLUDED_TOPICS + CRITICAL_TOPICS:
        if re.search(pattern, text, flags=re.I):
            reasons.add(f"hard exclusion: {reason} (description)")
    for path in files:
        for reason, pattern in local_triage.EXCLUDED_PATHS + CRITICAL_PATHS:
            if fnmatch.fnmatch(path, pattern):
                reasons.add(f"hard exclusion: {reason} ({path})")
    return sorted(reasons)


def score(task: dict, cfg: dict) -> tuple[dict, dict, list[str], bool]:
    """Return (scores, reasons per dimension, hard exclusions, difficulty_ambiguous)."""
    text = f"{task.get('title') or ''}\n{task.get('description') or ''}"
    files = [_norm(f) for f in task.get("files") or []]
    repos = sorted(set(task.get("repos") or []))
    scores, reasons = {}, {d: [] for d in DIMENSIONS}

    max_files = cfg["triage"]["size"]["max_files_for_2"]
    if len(repos) > 1:
        scores["size"], why = 3, f"{len(repos)} repositories"
    elif len(files) > max_files:
        scores["size"], why = 3, f"{len(files)} files, more than {max_files}"
    elif len(files) >= 2:
        scores["size"], why = 2, f"{len(files)} files in one repository"
    elif len(files) == 1:
        unit = re.search(UNIT, text, flags=re.I)
        scores["size"], why = (0, "one block in one file") if unit else (1, "one file")
    else:
        scores["size"], why = 2, "no files named: scope unknown"
    reasons["size"].append(why)

    scores["complexity"], why = _first_match(COMPLEXITY, text, (1, "local logic"))
    if scores["complexity"] > 1 and files and all(any(fnmatch.fnmatch(p, g) for g in DOC_ONLY) for p in files):
        scores["complexity"], why = 1, f"documentation only, though its text names {why}"
    reasons["complexity"].append(why)

    excluded = hard_exclusions(text, files)
    if excluded:
        scores["criticality"] = 3
        reasons["criticality"].extend(excluded)
    elif files:
        classes = []
        for path in files:
            match = next(((c, label) for c, label, pattern in PATH_CRITICALITY if fnmatch.fnmatch(path, pattern)), (2, "shipped library or service code"))
            classes.append((match[0], f"{match[1]} ({path})"))
        top = max(c for c, _ in classes)
        scores["criticality"] = top
        reasons["criticality"].extend(label for c, label in classes if c == top)
    else:
        scores["criticality"] = 2
        reasons["criticality"].append("no files named: criticality unknown")

    hits = [(s, label) for s, label, pattern in DIFFICULTY if re.search(pattern, text, flags=re.I)]
    ambiguous = any(s == 0 for s, _ in hits) and any(s >= 2 for s, _ in hits)
    scores["difficulty"], why = _first_match(DIFFICULTY, text, (1, "a recipe with judgment"))
    reasons["difficulty"].append(why + (" (signals disagree: a probe candidate, §4.4)" if ambiguous else ""))

    scores["creativity"], why = _first_match(CREATIVITY, text, (0, "none"))
    reasons["creativity"].append(why)

    for dim, raise_ in (task.get("raises") or {}).items():
        level, why = int(raise_["score"]), raise_["reason"]
        if level > scores[dim]:
            reasons[dim].append(f"raised from {scores[dim]} to {level}: {why}")
            scores[dim] = level
        else:
            reasons[dim].append(f"raise to {level} ignored, already {scores[dim]}: {why}")
    return scores, reasons, excluded, ambiguous


def choose_tier(scores: dict, mechanical_check: bool, category: str | None, cfg: dict) -> tuple[str, str]:
    rules = cfg["triage"]["tiers"]
    total = sum(scores.values())
    if category and category in cfg["triage"]["t4_categories"]:
        return "T4", f"category {category} is a T4 category"
    if scores["difficulty"] == 3:
        return "T4", "difficulty 3"
    if scores["creativity"] == 3:
        return "T4", "creativity 3"
    if scores["criticality"] == 3:
        return "T3", "criticality 3"
    if scores["difficulty"] == 2 and scores["complexity"] == 3:
        return "T3", "difficulty 2 with complexity 3"
    if mechanical_check and max(scores.values()) <= rules["T0"]["max_each"] and total <= rules["T0"]["max_total"]:
        return "T0", f"every score at most {rules['T0']['max_each']}, total {total} at most {rules['T0']['max_total']}, a mechanical check"
    t1 = rules["T1"]
    if mechanical_check and total <= t1["max_total"] and scores["criticality"] <= t1["max_criticality"] and scores["complexity"] <= t1["max_complexity"]:
        return "T1", f"total {total} at most {t1['max_total']}, criticality {scores['criticality']} at most {t1['max_criticality']}, complexity {scores['complexity']} at most {t1['max_complexity']}, a mechanical check"
    if scores["criticality"] <= rules["T2"]["max_criticality"] and scores["difficulty"] <= rules["T2"]["max_difficulty"]:
        local = "" if mechanical_check else "; no mechanical check, so no local tier"
        return "T2", f"criticality {scores['criticality']} and difficulty {scores['difficulty']} within T2's limits{local}"
    return "T3", "above T2's limits"


def choose_effort(tier: str, scores: dict, cfg: dict) -> tuple[str | None, str | None]:
    allowed = cfg["tiers"]["tiers"][tier]["efforts"]
    if not allowed:
        return None, None
    top = max(scores.values())
    want = cfg["triage"]["effort_by_max_score"][top]
    if want in allowed:
        return want, f"highest score {top} -> {want}"
    ranks = sorted(allowed, key=EFFORTS.index)
    got = ranks[0] if EFFORTS.index(want) < EFFORTS.index(ranks[0]) else ranks[-1]
    return got, f"highest score {top} -> {want}, clamped to {tier}'s {got}"


def certification(cfg: dict, tier: str, category: str | None) -> dict | None:
    """tiers.yaml's certification that covers a task of `category` triaged to local `tier`: {tier, category, model,
    since}, or None. One at `tier` or a local tier above it covers it, the lowest first: a model trusted with
    a category's T1 tasks is trusted with its easier T0 ones, and runs them as it ran its evidence, at its own tier."""
    covering = [c for c in cfg["tiers"]["certified"] if c["category"] == category and TIERS.index(c["tier"]) >= TIERS.index(tier)]
    return min(covering, key=lambda c: TIERS.index(c["tier"]), default=None)


# "line N of FILE, which reads exactly:", a blank line, then the line itself (§9.12's wording).
NAMED_LINE = re.compile(r"\bline (\d+) of (\S+), which reads exactly:\n\n([^\n]+)\n")


def named_line(task: dict) -> tuple[str, int, str] | None:
    """(file, line number, exact text) of the one line the task's description names in one of its files, or None
    when it names none, or more than one."""
    found = [(m.group(2), int(m.group(1)), m.group(3)) for m in NAMED_LINE.finditer(task.get("description") or "") if m.group(2) in (task.get("files") or [])]
    return found[0] if len(found) == 1 else None


def unmet(cert: dict, task: dict) -> str | None:
    """Why `task` does not meet what certification `cert` requires before it may run live, or None."""
    if "names-line" in cert.get("requires", []) and named_line(task) is None:
        return 'its description does not name its one line ("line N of FILE, which reads exactly:" and the line)'
    return None


def decertified(record: list[bool], cfg: dict) -> str | None:
    """Why a certification is lost, or None: `record` is the model's live verdicts in the category since the
    certification, newest first, and failing gates.yaml's decertify_failures_in_last_10 of the last 10 loses it
    (§6.3). A lost certification stays lost: its model makes no more live attempts, so only the Overtoad's new
    certification, with a later `since`, starts a new record."""
    limit = cfg["gates"]["certification"]["decertify_failures_in_last_10"]
    last = record[:10]
    fails = last.count(False)
    return f"failed {fails} of its last {len(last)} live attempts, at or over gates.yaml's limit of {limit}" if fails >= limit else None


def triage(task: dict, cfg: dict, live_record=None) -> dict:
    """Triage one task: {"tier", "route_tier", "shadow_tier", "mode", "model", "effort", "scores", "reasons", ...}.
    `live_record(model, category, since)` returns a certified model's live verdicts, newest first (db.live_record);
    without it a certification counts as having no live attempts yet."""
    scores, reasons, excluded, ambiguous = score(task, cfg)
    mechanical = bool((task.get("check") or "").strip())
    category = task.get("category")
    tier, why = choose_tier(scores, mechanical, category, cfg)
    tiers = cfg["tiers"]
    route, shadow, mode = tier, None, "live"
    model = tiers["tiers"][tier]["model"]
    tier_reasons = [why]
    if tiers["tiers"][tier]["executor"] == "local":
        cert = certification(cfg, tier, category)
        lost = cert and decertified(live_record(cert["model"], category, cert["since"]) if live_record else [], cfg)
        short = cert and not lost and unmet(cert, task)
        if cert and not lost and not short:
            route, model = cert["tier"], cert["model"]
            tier_reasons.append(f"{route} is certified for category {category} with {model} since {cert['since']}" + (f", which covers {tier}" if route != tier else ""))
        else:
            route, shadow, mode = tiers["shadow_route"], tier, "shadow"
            model = tiers["tiers"][route]["model"]
            if lost:
                status = f"de-certified for category {category}: {cert['model']} {lost}"
            elif short:
                status = f"certified for category {category} with {cert['model']}, but {short}"
            else:
                status = f"not certified for category {category or '(none)'}"
            tier_reasons.append(f"{tier} is {status}: {route} does the work, {tier} attempts it in shadow")
    effort, effort_why = choose_effort(route, scores, cfg)
    if effort_why:
        tier_reasons.append(effort_why)
    reasons["tier"] = tier_reasons
    return {
        "tier": tier,
        "route_tier": route,
        "shadow_tier": shadow,
        "mode": mode,
        "model": model,
        "effort": effort,
        "scores": scores,
        "total": sum(scores.values()),
        "reasons": reasons,
        "hard_exclusions": excluded,
        "difficulty_ambiguous": ambiguous,
        "config_hash": cfg["hash"],
    }


def escalate(result: dict, cfg: dict, why: str) -> dict:
    """A live task's triage after its local attempt failed: the same scores, routed one tier up to tiers.yaml's
    shadow_route, the cloud tier that does the work while a local tier cannot (§4.5)."""
    route = cfg["tiers"]["shadow_route"]
    effort, effort_why = choose_effort(route, result["scores"], cfg)
    reasons = {**result["reasons"], "tier": [*result["reasons"]["tier"], f"escalated to {route}: {why}", *([effort_why] if effort_why else [])]}
    return {**result, "route_tier": route, "shadow_tier": None, "mode": "escalated", "model": cfg["tiers"]["tiers"][route]["model"], "effort": effort, "reasons": reasons, "config_hash": cfg["hash"]}


def triage_arc(arc: dict, cfg: dict) -> dict:
    """Triage an arc as a whole (§4.3): the lead is never below min_lead_tier; a T4 session decomposes it when
    the whole scores difficulty or creativity 3."""
    result = triage(arc, cfg)
    floor = cfg["triage"]["min_lead_tier"]
    lead = max(result["tier"], floor, key=TIERS.index)
    scores = result["scores"]
    decomposer = "T4" if scores["difficulty"] == 3 or scores["creativity"] == 3 else lead
    effort, _ = choose_effort(lead, scores, cfg)
    result.update({"lead_tier": lead, "lead_effort": effort, "decomposer_tier": decomposer})
    result["reasons"]["tier"].append(f"lead {lead} (never below {floor}); decomposer {decomposer}")
    return result
