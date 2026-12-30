#!/usr/bin/env python3
"""Re-measure the static facts the 2026-12-30 security audit cites, against one tree per repo.

Project:     juniper-ml
Sub-Project: ad-hoc tooling
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-30
Status:      ad-hoc, investigation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-30_JUNIPER-ECOSYSTEM_SECURITY-AUDIT.md (appendix A lists which check backs which finding)

The audit's local checkouts were 1 to 30 commits behind their remotes, so every claim was re-measured against
``origin/main``. ``--root`` names a directory that holds one tree per repo at the commit under audit, for example
``git -C <repo> archive origin/main | tar -x -C <root>/<repo>`` (juniper-ml itself may be a symlink to a worktree).

The script only reads files. It prints one line per check, ``ID | observed value``, and judges nothing: the audit
document states what each value means. A check whose input file is missing prints ``MISSING <path>`` so a moved
file cannot pass silently.

Scope (the counting-script ruling of 2026-10-26): each repo tree with ``tmp/``, ``worktrees/``, ``.git/``, tests,
``util/ad-hoc/`` and ``backups/`` excluded from the source-code counts, as the audit's findings concern shipped code.

Usage:
    python3 util/ad-hoc/2026-12-30_security_audit_static_checks.py --root tmp/secaudit/snap
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

REPOS = [
    "juniper-cascor",
    "juniper-data",
    "juniper-data-client",
    "juniper-cascor-client",
    "juniper-cascor-worker",
    "juniper-ml",
    "juniper-canopy",
    "juniper-deploy",
    "juniper-recurrence",
    "juniper-harcot",
    "juniper-cambium",
    "juniper-orchestrator",
    "juniper-k8s",
    "juniper-slacker",
]
SKIP_PARTS = {"tmp", "worktrees", ".git", "tests", "ad-hoc", "backups", "node_modules", ".venv", "notes", "prompts", "reports"}

ROOT = Path()


def out(check: str, value: object) -> None:
    print(f"{check} | {value}")


def text(rel: str) -> str | None:
    path = ROOT / rel
    return path.read_text(errors="replace") if path.is_file() else None


def count(rel: str, pattern: str, flags: int = re.MULTILINE) -> str:
    body = text(rel)
    return f"MISSING {rel}" if body is None else str(len(re.findall(pattern, body, flags)))


def py_files(repo: str):
    base = ROOT / repo
    for path in base.rglob("*.py"):
        parts = set(path.relative_to(base).parts[:-1])
        if parts & SKIP_PARTS or path.name.startswith("test_"):
            continue
        yield path


def workflows(repo: str) -> list[Path]:
    return sorted((ROOT / repo / ".github" / "workflows").glob("*.yml"))


def check_ci() -> None:
    total = unpinned = 0
    risky_triggers = []
    for repo in REPOS:
        for wf in workflows(repo):
            body = wf.read_text(errors="replace")
            for ref in re.findall(r"^\s*-?\s*uses:\s*(\S+)", body, re.MULTILINE):
                if ref.startswith("./"):
                    continue
                total += 1
                if not re.search(r"@[0-9a-f]{40}$", ref):
                    unpinned += 1
            for trigger in ("pull_request_target", "workflow_run"):
                if re.search(rf"^\s{{2}}{trigger}:", body, re.MULTILINE):
                    risky_triggers.append(f"{repo}/{wf.name}:{trigger}")
    out("CI-01 action references, total / not pinned to a 40-hex SHA", f"{total} / {unpinned}")
    out("CI-02 workflows triggered by pull_request_target or workflow_run", risky_triggers or "none")

    gated, ungated = [], []
    for repo in REPOS:
        body = text(f"{repo}/.github/workflows/claude.yml")
        if body is None:
            continue
        (gated if "author_association" in body or "github.actor ==" in body else ungated).append(repo)
    out("CI-03 claude.yml with an author gate in its `if` / without", f"{len(gated)} / {len(ungated)} {ungated}")

    injected = []
    for repo in REPOS:
        for wf in workflows(repo):
            in_run = False
            for line in wf.read_text(errors="replace").splitlines():
                if re.match(r"^\s*(-\s*)?run:", line):
                    in_run = True
                elif re.match(r"^\s*(-\s*)?(name|uses|with|env|if|id|shell|working-directory):", line):
                    in_run = False
                if in_run and re.search(r"\$\{\{\s*github\.event\.(release\.tag_name|pull_request\.(title|body|head\.ref)|issue\.|comment\.)|\$\{\{\s*github\.head_ref", line):
                    injected.append(f"{repo}/{wf.name}")
    out("CI-04 workflows interpolating an event string inside a run script", sorted(set(injected)) or "none")

    for name in ("codeql.yml", "security-scan.yml", "lockfile-update.yml"):
        out(f"CI-05 repos without .github/workflows/{name}", [r for r in REPOS if not (ROOT / r / ".github/workflows" / name).is_file()])
    out("CI-06 repos without .github/dependabot.yml", [r for r in REPOS if not (ROOT / r / ".github/dependabot.yml").is_file()])
    docker_eco = [r for r in REPOS if "docker" in re.findall(r"package-ecosystem:\s*\"?([a-z-]+)", text(f"{r}/.github/dependabot.yml") or "")]
    out("CI-07 repos whose dependabot.yml covers the docker ecosystem", docker_eco or "none")
    out("CI-08 repos without SECURITY.md (root or .github/)", [r for r in REPOS if not ((ROOT / r / "SECURITY.md").is_file() or (ROOT / r / ".github/SECURITY.md").is_file())])
    for hook in ("gitleaks", "bandit"):
        out(f"CI-09 repos whose .pre-commit-config.yaml lacks {hook}", [r for r in REPOS if hook not in (text(f"{r}/.pre-commit-config.yaml") or "")])
    out("CI-10 repos with no workflow that runs gitleaks", [r for r in REPOS if not any("gitleaks" in wf.read_text(errors="replace") for wf in workflows(r))])
    out("CI-11 repos with no workflow that runs pip-audit", [r for r in REPOS if not any("pip-audit" in wf.read_text(errors="replace") for wf in workflows(r))])


def check_auth() -> None:
    defaults = {
        "juniper-cascor": "juniper-cascor/src/api/settings.py",
        "juniper-canopy": "juniper-canopy/src/settings.py",
        "juniper-recurrence": "juniper-recurrence/juniper-recurrence/juniper_recurrence/settings.py",
        "juniper-data": "juniper-data/juniper_data/api/settings.py",
    }
    for svc, rel in defaults.items():
        body = text(rel)
        if body is None:
            out(f"AUTH-01 {svc} require_auth default", f"MISSING {rel}")
            continue
        match = re.search(r"^\s*require_auth:\s*bool\s*=\s*(\S+)", body, re.MULTILINE)
        value = match.group(1) if match else "not found"
        if value.startswith("_"):
            resolved = re.search(rf"^{re.escape(value)}:\s*bool\s*=\s*(\S+)", body, re.MULTILINE)
            if resolved and resolved.group(1).startswith("_"):
                final = re.search(rf"^{re.escape(resolved.group(1))}:\s*bool\s*=\s*(\S+)", body, re.MULTILINE)
                value = f"{value} -> {resolved.group(1)} -> {final.group(1) if final else '?'}"
            elif resolved:
                value = f"{value} -> {resolved.group(1)}"
        out(f"AUTH-01 {svc} require_auth default", value)
        rate = re.search(r"^\s*rate_limit_enabled:\s*bool\s*=\s*(\S+)", body, re.MULTILINE)
        host = re.search(r"^\s*host:\s*str\s*=\s*(\S+)", body, re.MULTILINE)
        out(f"AUTH-02 {svc} rate_limit_enabled default / first `host` default", f"{rate.group(1) if rate else 'not found'} / {host.group(1) if host else 'not found'}")

    compose = text("juniper-deploy/docker-compose.yml") or ""
    out("AUTH-03 compose *_REQUIRE_AUTH defaults", sorted(set(re.findall(r"(JUNIPER_[A-Z]+_REQUIRE_AUTH):\s*\"\$\{[A-Z_]+:-(\w+)\}\"", compose))))
    helm = "".join(p.read_text(errors="replace") for p in sorted((ROOT / "juniper-deploy/k8s/helm/juniper").rglob("*.yaml")))
    out("AUTH-04 helm chart: REQUIRE_AUTH references / seccompProfile references", f"{helm.count('REQUIRE_AUTH')} / {helm.count('seccompProfile')}")
    out("AUTH-05 compose default file for grafana_admin_password", re.findall(r"GRAFANA_ADMIN_PASSWORD_FILE:-([^}]+)\}", compose))

    for svc, base in {"juniper-cascor": "juniper-cascor/src/api", "juniper-canopy": "juniper-canopy/src", "juniper-data": "juniper-data/juniper_data", "juniper-recurrence": "juniper-recurrence/juniper-recurrence/juniper_recurrence", "juniper-service-core": "juniper-ml/juniper-service-core/juniper_service_core"}.items():
        hits = sum(1 for p in (ROOT / base).rglob("*.py") if "tests" not in p.parts and re.search(r"bind_posture|non.?loopback", p.read_text(errors="replace"), re.IGNORECASE))
        xff = sum(1 for p in (ROOT / base).rglob("*.py") if "tests" not in p.parts and re.search(r"ProxyHeadersMiddleware|forwarded_allow_ips|proxy_headers\s*=", p.read_text(errors="replace")))
        out(f"AUTH-06 {svc}: files with a bind-posture guard / files that trust proxy headers", f"{hits} / {xff}")

    canopy = text("juniper-canopy/src/main.py") or ""
    out("AUTH-07 canopy session cookie: https_only=False occurrences / same_site=strict occurrences", f"{len(re.findall(r'https_only\s*=\s*False', canopy))} / {len(re.findall(r'same_site\s*=\s*.strict.', canopy))}")
    out("AUTH-08 canopy csrf.py binds a token to a session (mentions of `session`)", count("juniper-canopy/src/csrf.py", r"session"))
    out("AUTH-09 canopy import-url: follow_redirects=False / follow_redirects=True / dataset_import_url_enabled default", f"{canopy.count('follow_redirects=False')} / {canopy.count('follow_redirects=True')} / {re.findall(r'dataset_import_url_enabled:\s*bool\s*=\s*(\w+)', text('juniper-canopy/src/settings.py') or '')}")
    out("AUTH-10 canopy CSP default contains script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline'" in (text("juniper-canopy/src/canopy_constants.py") or ""))
    out("AUTH-11 canopy snapshot routes: `{snapshot_id}` routes / _sanitize_snapshot_name calls", f"{len(re.findall(r'@app\.\w+\(\"[^\"]*\{snapshot_id\}', canopy))} / {len(re.findall(r'= _sanitize_snapshot_name\(', canopy))}")
    training = text("juniper-cascor/src/api/models/training.py") or ""
    block = training.split("class TrainingParamUpdateRequest", 1)[-1].split("\nclass ", 1)[0]
    out("AUTH-12 cascor TrainingParamUpdateRequest: Field() count / with an upper bound (le= or lt=)", f"{len(re.findall(r'Field\(', block))} / {len(re.findall(r'Field\([^)]*\bl[et]=', block))}")
    out("AUTH-13 cascor WS control_stream validates through TrainingParamUpdateRequest (references)", count("juniper-cascor/src/api/websocket/control_stream.py", r"TrainingParamUpdateRequest"))
    core_app = text("juniper-ml/juniper-service-core/juniper_service_core/app.py") or ""
    out("AUTH-14 service-core create_app openapi_url / docs_url expressions", re.findall(r"(openapi_url|docs_url)=([^,\n]+)", core_app))
    storage = ROOT / "juniper-data/juniper_data/storage"
    out("AUTH-15 juniper-data storage modules calling _validate_dataset_id", sorted(p.name for p in storage.glob("*.py") if "_validate_dataset_id(" in p.read_text(errors="replace")))


def check_code() -> None:
    sinks = {
        "shell=True": r"shell\s*=\s*True",
        "os.system(": r"os\.system\(",
        "eval( (not .eval())": r"(?<![.\w])eval\(",
        "exec(": r"(?<![.\w])exec\(",
        "pickle.load(s)(": r"pickle\.loads?\(",
        "yaml.load(": r"yaml\.load\(",
        "verify=False": r"verify\s*=\s*False",
        "allow_pickle=True": r"allow_pickle\s*=\s*True",
        "np.load( without allow_pickle on the line": r"np\.load\((?![^\n]*allow_pickle)",
        "torch.load( without weights_only=True on the line": r"torch\.load\((?![^\n]*weights_only=True)",
    }
    totals = {name: [] for name in sinks}
    for repo in REPOS:
        for path in py_files(repo):
            body = "\n".join(line for line in path.read_text(errors="replace").splitlines() if not line.lstrip().startswith("#"))
            for name, pattern in sinks.items():
                hits = len(re.findall(pattern, body))
                if hits:
                    totals[name].append(f"{repo}/{path.relative_to(ROOT / repo)}:{hits}")
    for name, where in totals.items():
        out(f"CODE-01 {name}", where or "none")
    floors = []
    for path in sorted(ROOT.glob("*/pyproject.toml")) + sorted(ROOT.glob("*/*/pyproject.toml")):
        if set(path.relative_to(ROOT).parts) & SKIP_PARTS:
            continue
        for floor in re.findall(r"\"torch\s*>=\s*([0-9.]+)", path.read_text(errors="replace")):
            floors.append(f"{path.parent.name}>={floor}")
    out("CODE-02 declared torch floors", sorted(set(floors)))
    sandbox = text("juniper-orchestrator/util/orchestrator/sandbox.py") or ""
    out("CODE-03 orchestrator sandbox: `--ro-bind / /` / --unshare-all / --clearenv / --tmpfs", f"{'\"--ro-bind\", \"/\", \"/\"' in sandbox} / {'--unshare-all' in sandbox} / {'--clearenv' in sandbox} / {'--tmpfs' in sandbox}")
    amp = text("juniper-ml/.amp/settings.json") or ""
    out("CODE-04 juniper-ml tracked .amp/settings.json sets amp.dangerouslyAllowAll true", bool(re.search(r"\"amp\.dangerouslyAllowAll\"\s*:\s*true", amp)))
    recipients = set()
    for repo in REPOS:
        recipients |= set(re.findall(r"age1[a-z0-9]{58}", text(f"{repo}/.sops.yaml") or ""))
    out("CODE-05 repos with .sops.yaml / distinct age recipients across them", f"{sum(1 for r in REPOS if (ROOT / r / '.sops.yaml').is_file())} / {len(recipients)}")


def check_containers() -> None:
    compose_text = text("juniper-deploy/docker-compose.yml")
    if compose_text is None:
        out("CONT-01", "MISSING juniper-deploy/docker-compose.yml")
        return
    services = yaml.safe_load(compose_text)["services"]
    for name, svc in services.items():
        flags = [
            "cap_drop_all" if svc.get("cap_drop") == ["ALL"] else "no_cap_drop",
            "nnp" if "no-new-privileges:true" in (svc.get("security_opt") or []) else "no_nnp",
            "read_only" if svc.get("read_only") else "rw_rootfs",
            "pids_limit" if svc.get("pids_limit") else "no_pids_limit",
        ]
        out(f"CONT-01 compose {name}", f"{svc.get('image', '(build)')} {' '.join(flags)} ports={svc.get('ports', [])}")
    out("CONT-02 compose images pinned by digest", len(re.findall(r"image:.*@sha256:", compose_text)))
    for rel in ("juniper-cascor/Dockerfile", "juniper-data/Dockerfile", "juniper-canopy/Dockerfile", "juniper-cascor-worker/Dockerfile", "juniper-recurrence/juniper-recurrence/Dockerfile", "juniper-deploy/Dockerfile.test"):
        body = text(rel)
        if body is None:
            out(f"CONT-03 {rel}", "MISSING")
            continue
        froms = re.findall(r"^FROM\s+(\S+)", body, re.MULTILINE)
        out(f"CONT-03 {rel}", f"FROM={sorted(set(froms))} digest_pinned={sum('@sha256:' in f for f in froms)} USER={re.findall(r'^USER\s+(\S+)', body, re.MULTILINE)} require_hashes={'--require-hashes' in body}")
    for rel in ("juniper-cascor/requirements.lock", "juniper-data/requirements.lock", "juniper-canopy/requirements.lock", "juniper-cascor-worker/requirements.lock", "juniper-recurrence/juniper-recurrence/requirements.lock"):
        body = text(rel)
        if body is None:
            out(f"CONT-04 {rel}", "MISSING")
            continue
        pins = dict(re.findall(r"^(certifi|urllib3|pillow)==(\S+)", body, re.MULTILINE))
        out(f"CONT-04 {rel}", f"pins={len(re.findall(r'^[A-Za-z0-9_.-]+==', body, re.MULTILINE))} hashes={body.count('--hash=sha256')} {pins}")


def main() -> int:
    global ROOT
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, required=True)
    ROOT = parser.parse_args().root.resolve()
    for repo in REPOS:
        sha = ROOT / f"{repo}.sha"
        out(f"TREE {repo}", sha.read_text().strip()[:12] if sha.is_file() else ("present" if (ROOT / repo).exists() else "ABSENT"))
    check_ci()
    check_auth()
    check_code()
    check_containers()
    return 0


if __name__ == "__main__":
    sys.exit(main())
