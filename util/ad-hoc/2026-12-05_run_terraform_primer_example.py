"""Extract the Terraform primer's worked example from the document and run it, statically and live.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-05
Status: ad-hoc -- documentation verification (retained: the primer's clean-room procedure points here)
Related: notes/JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md (section 6 and Appendix A)

The primer's worked example is only evidence if the code in the document is the code that ran.
This script extracts the example tree FROM THE DOCUMENT (not from a parallel copy that can drift)
and executes it. Extraction convention, shared with the API primer's harness: a fenced block is
exported when the line immediately before its opening fence is

    <!-- example-file: juniper-fleet/<relative path> -->

Commands (each logs every step to RUN_DIR/NN-<step>.log and RUN_DIR/summary.jsonl):

    extract   write the tree to WORK/extracted/ (from --doc)
    embed     authoring: copy every file of --source-dir into its marked block of --doc
    check-embed  fail unless every marked block of --doc equals the file in --source-dir
    static    make check + actionlint: no credentials, no infrastructure
    evidence  offline experiments behind claims the live run does not exercise (signature
              tiers, plugin cache vs lock file, stale plans, -policies exit codes, tfpolicy floors)
    up        LIVE on-prem run: preflight, state database, init, plan, policy gate, apply,
              wait for cloud-init, verify every server over SSH, Ansible check-mode baseline
    demo      LIVE: Terraform-visible drift, in-guest drift, state locking, a replacement
              plan, and a moved-block refactor plan
    down      LIVE: destroy (CONFIRM=yes), prove no libvirt object is left, remove the state DB
    all       static, up, demo, down

`up`, `demo` and `down` create, change and delete real VMs, a libvirt network and a storage pool
on this host, and a PostgreSQL container. They refuse to start if any object they would create
already exists. `demo` and `down` need the RUN_DIR that `up` printed (--run-dir).

Usage::

    python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py [--doc PATH] [--source-dir DIR] static
    python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --source-dir DIR [--doc PATH] check-embed
    python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --image <image> up
    python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --run-dir <dir> demo
    python3 util/ad-hoc/2026-12-05_run_terraform_primer_example.py --run-dir <dir> down

Exit codes: 0 success / 1 a step failed (the message names its log) / 2 misuse or extraction failure.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shlex
import shutil
import socket
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DOC = REPO_ROOT / "notes" / "JUNIPER_2026-12-05_JUNIPER-ECOSYSTEM_TERRAFORM-PRIMER.md"
DEFAULT_WORK = REPO_ROOT / "tmp" / "terraform-primer"
TREE_NAME = "juniper-fleet"

TERRAFORM_VERSION = "1.17.3"
LIBVIRT_URI = "qemu:///system"
PREFIX = "jf"
LAB_CIDR_PREFIX = "10.217.74"
PG_IMAGE = "postgres@sha256:64c8b0d31e4ab6ea665e8426ea406a94bf52de3c05b3a4a8bf713704eefa9328"  # postgres:18.7
PG_CONTAINER = "jf-tfstate-pg"
PG_VOLUME = "jf-tfstate-pg"
PG_PORT = 55432
CLOUDIMAGE_KEYRING = Path("/usr/share/keyrings/ubuntu-cloudimage-keyring.gpg")
IMAGE_NAME = "ubuntu-26.04-server-cloudimg-amd64.img"
SERVERS = {
    "data-01": {"role": "data", "host_index": 11},
    "compute-01": {"role": "compute", "host_index": 21, "vcpu": 2, "memory_mib": 2048},
}
ROLE_PORTS = {"data": 8100, "compute": 8201, "monitor": 8050}
# The sysctl baseline modules/cloud-init writes, in order, with the value each must read back.
SYSCTLS = {
    "kernel.kptr_restrict": "2",
    "kernel.dmesg_restrict": "1",
}

_MARKER_RE = re.compile(r"^<!--\s*example-file:\s*(?P<path>[A-Za-z0-9_./-]+)\s*-->\s*$")
_FENCE_RE = re.compile(r"^(?P<fence>`{3,}|~{3,})")
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class ExtractionError(RuntimeError):
    """The document's example blocks are malformed."""


class StepFailed(RuntimeError):
    """A step returned an unexpected exit code or failed an assertion."""


def extract(doc_text: str) -> dict[str, str]:
    """Return ``{relative path: content}`` for every marked fenced block."""
    lines = doc_text.splitlines(keepends=True)
    files: dict[str, str] = {}
    index = 0
    while index < len(lines):
        marker = _MARKER_RE.match(lines[index].rstrip("\n"))
        if not marker:
            index += 1
            continue
        path = marker.group("path")
        if path.startswith("/") or ".." in Path(path).parts or not path.startswith(TREE_NAME + "/"):
            raise ExtractionError(f"line {index + 1}: unsafe or foreign path {path!r}")
        fence = _FENCE_RE.match(lines[index + 1]) if index + 1 < len(lines) else None
        if not fence:
            raise ExtractionError(f"line {index + 1}: marker for {path} is not followed by a fence")
        closing = fence.group("fence")
        end = index + 2
        while end < len(lines) and lines[end].rstrip("\n") != closing:
            end += 1
        if end == len(lines):
            raise ExtractionError(f"line {index + 2}: unterminated fence for {path}")
        if path in files:
            raise ExtractionError(f"line {index + 1}: {path} is exported twice")
        files[path] = "".join(lines[index + 2 : end])
        index = end + 1
    if not files:
        raise ExtractionError("no example-file markers found")
    return files


class Runner:
    """Runs steps, logs each to RUN_DIR, and appends a summary record per step."""

    def __init__(self, run_dir: Path, env: dict[str, str]) -> None:
        self.run_dir = run_dir
        self.env = env
        self.step = len((run_dir / "summary.jsonl").read_text(encoding="utf-8").splitlines()) if (run_dir / "summary.jsonl").exists() else 0

    def run(self, name: str, argv: list[str], cwd: Path, ok: tuple[int, ...] = (0,), extra_env: dict[str, str] | None = None, timeout: int = 1800, unset: tuple[str, ...] = ()) -> subprocess.CompletedProcess[str]:
        self.step += 1
        env = {k: v for k, v in dict(self.env, **(extra_env or {})).items() if k not in unset}
        started = time.monotonic()
        proc = subprocess.run(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout, check=False)
        proc.stdout = _ANSI_RE.sub("", proc.stdout)  # Terraform colors its output; checks and logs read plain text
        seconds = round(time.monotonic() - started, 1)
        log = self.run_dir / f"{self.step:02d}-{name}.log"
        log.write_text(f"$ {shlex.join(argv)}\n(cwd {cwd})\n{proc.stdout}", encoding="utf-8")
        record = {"step": self.step, "name": name, "rc": proc.returncode, "seconds": seconds, "log": log.name, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with (self.run_dir / "summary.jsonl").open("a", encoding="utf-8") as summary:
            summary.write(json.dumps(record) + "\n")
        print(f"[{self.step:02d}] {name}: rc={proc.returncode} ({seconds}s)", flush=True)
        if proc.returncode not in ok:
            raise StepFailed(f"{name}: exit {proc.returncode} (expected {ok}); see {log}")
        return proc

    def expect(self, name: str, condition: bool, detail: str) -> None:
        self.step += 1
        record = {"step": self.step, "name": name, "rc": 0 if condition else 1, "check": detail}
        with (self.run_dir / "summary.jsonl").open("a", encoding="utf-8") as summary:
            summary.write(json.dumps(record) + "\n")
        print(f"[{self.step:02d}] {name}: {'PASS' if condition else 'FAIL'} -- {detail}", flush=True)
        if not condition:
            raise StepFailed(f"{name}: {detail}")


def embed(doc_path: Path, tree: Path, check: bool) -> int:
    """Fill (or, with check, compare) every marked block of the document from the files under tree's parent."""
    lines = doc_path.read_text(encoding="utf-8").splitlines(keepends=True)
    out: list[str] = []
    mismatched: list[str] = []
    index = 0
    while index < len(lines):
        out.append(lines[index])
        marker = _MARKER_RE.match(lines[index].rstrip("\n"))
        if not marker:
            index += 1
            continue
        fence = _FENCE_RE.match(lines[index + 1])
        if not fence:
            raise ExtractionError(f"line {index + 1}: marker not followed by a fence")
        end = index + 2
        while end < len(lines) and lines[end].rstrip("\n") != fence.group("fence"):
            end += 1
        source = (tree.parent / marker.group("path")).read_text(encoding="utf-8")
        if "".join(lines[index + 2 : end]) != source:
            mismatched.append(marker.group("path"))
        out.append(lines[index + 1])
        out.append(source)
        out.append(lines[end])
        index = end + 1
    def published(p: Path) -> bool:
        # Root modules commit their lock files (envs/*/.terraform.lock.hcl); reusable modules do not.
        if ".terraform" in p.parts or p.name.startswith("tfplan") or "inventory." in p.name:
            return False
        return not (p.name.endswith(".lock.hcl") and "modules" in p.parts)

    on_disk = {p.relative_to(tree.parent).as_posix() for p in tree.rglob("*") if p.is_file() and published(p)}
    embedded = {m.group("path") for m in (_MARKER_RE.match(line.rstrip("\n")) for line in lines) if m}
    missing = sorted(on_disk - embedded)
    if missing:
        print("files in the tree that the document does not embed: " + ", ".join(missing))
    if check:
        print("embedded blocks differ from the tree: " + (", ".join(mismatched) or "none"))
        return 1 if mismatched or missing else 0
    doc_path.write_text("".join(out), encoding="utf-8")
    print(f"embedded {len(embedded)} files into {doc_path} ({len(mismatched)} changed)")
    return 1 if missing else 0


def tool_env(work: Path) -> dict[str, str]:
    env = dict(os.environ)
    env["PATH"] = f"{work / 'bin'}{os.pathsep}{env.get('PATH', '')}"
    env["TF_PLUGIN_CACHE_DIR"] = str(work / "plugin-cache")
    env["TF_IN_AUTOMATION"] = "1"
    env["TF_INPUT"] = "0"
    env.pop("PG_CONN_STR", None)
    (work / "plugin-cache").mkdir(parents=True, exist_ok=True)
    return env


def resolve_tree(args: argparse.Namespace) -> Path:
    if args.source_dir:
        return Path(args.source_dir).resolve()
    files = extract(Path(args.doc).read_text(encoding="utf-8"))
    out = Path(args.work_dir) / "extracted"
    if (out / TREE_NAME).exists():
        shutil.rmtree(out / TREE_NAME)
    for rel, content in files.items():
        target = out / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    print(f"extracted {len(files)} files to {out / TREE_NAME}")
    return out / TREE_NAME


def new_run_dir(work: Path) -> Path:
    run_dir = work / "runs" / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (run_dir / "secrets").mkdir(parents=True)
    (run_dir / "secrets").chmod(0o700)
    return run_dir


def ssh_argv(run_dir: Path, address: str, command: str) -> list[str]:
    return ["ssh", "-i", str(run_dir / "secrets" / "id_ed25519"), "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "StrictHostKeyChecking=accept-new", "-o", f"UserKnownHostsFile={run_dir / 'known_hosts'}", f"ops@{address}", command]


def pg_env(run_dir: Path) -> dict[str, str]:
    password = (run_dir / "secrets" / "pg_password").read_text(encoding="utf-8").strip()
    return {"PG_CONN_STR": f"postgres://terraform:{password}@127.0.0.1:{PG_PORT}/terraform_state?sslmode=disable"}


def ansible_env(run_dir: Path) -> dict[str, str]:
    return {
        "ANSIBLE_PRIVATE_KEY_FILE": str(run_dir / "secrets" / "id_ed25519"),
        "ANSIBLE_SSH_ARGS": f"-o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile={run_dir / 'known_hosts'}",
        "ANSIBLE_NOCOLOR": "1",
    }


def address(server: dict) -> str:
    return f"{LAB_CIDR_PREFIX}.{server['host_index']}"


def cmd_static(tree: Path, runner: Runner) -> None:
    runner.run("terraform-version", ["terraform", "version"], tree)
    runner.run("make-check", ["make", "check"], tree, timeout=3600)
    # actionlint finds .github/actionlint.yaml from the git repository root; the extracted tree is no repository.
    runner.run("actionlint", ["actionlint", "-config-file", ".github/actionlint.yaml", ".github/workflows/terraform.yml"], tree)


def preflight(runner: Runner, image: Path, tree: Path) -> None:
    version = runner.run("preflight-terraform-version", ["terraform", "version", "-json"], tree)
    runner.expect("preflight-terraform-is-pinned", json.loads(version.stdout)["terraform_version"] == TERRAFORM_VERSION, f"terraform {TERRAFORM_VERSION}")
    names = runner.run("preflight-libvirt-objects", ["bash", "-c", f"virsh -c {LIBVIRT_URI} list --all --name; virsh -c {LIBVIRT_URI} net-list --all --name; virsh -c {LIBVIRT_URI} pool-list --all --name"], tree)
    clashes = [n for n in names.stdout.split() if n.startswith(f"{PREFIX}-")]
    runner.expect("preflight-no-name-clash", not clashes, f"no existing libvirt object named {PREFIX}-* (found {clashes})")
    route = runner.run("preflight-route", ["ip", "-4", "route", "show", f"{LAB_CIDR_PREFIX}.0/24"], tree)
    runner.expect("preflight-subnet-free", route.stdout.strip() == "", f"no route for {LAB_CIDR_PREFIX}.0/24 yet")
    with socket.socket() as probe:
        free = probe.connect_ex(("127.0.0.1", PG_PORT)) != 0
    runner.expect("preflight-db-port-free", free, f"127.0.0.1:{PG_PORT} is free")
    sums = image.parent / "SHA256SUMS"
    runner.run("preflight-image-signature", ["gpgv", "--keyring", str(CLOUDIMAGE_KEYRING), str(sums) + ".gpg", str(sums)], tree)
    runner.run("preflight-image-checksum", ["bash", "-c", f"grep ' \\*{IMAGE_NAME}$' SHA256SUMS | sed 's/ \\*/  /' | sha256sum -c -"], image.parent)


def cmd_up(tree: Path, runner: Runner, args: argparse.Namespace) -> None:
    run_dir = runner.run_dir
    image = Path(args.image).resolve()
    preflight(runner, image, tree)
    secrets_dir = run_dir / "secrets"
    (secrets_dir / "pg_password").write_text(secrets.token_hex(24) + "\n", encoding="utf-8")
    (secrets_dir / "pg_password").chmod(0o600)  # the image's entrypoint reads it as root, before dropping privileges
    runner.run("ssh-keygen", ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "jf-primer-run", "-f", str(secrets_dir / "id_ed25519")], run_dir)
    runner.run("state-db-start", ["docker", "run", "-d", "--name", PG_CONTAINER, "-e", "POSTGRES_USER=terraform", "-e", "POSTGRES_DB=terraform_state", "-e", "POSTGRES_PASSWORD_FILE=/run/secrets/pg_password", "-v", f"{secrets_dir / 'pg_password'}:/run/secrets/pg_password:ro", "-v", f"{PG_VOLUME}:/var/lib/postgresql", "-p", f"127.0.0.1:{PG_PORT}:5432", PG_IMAGE], run_dir)
    runner.run("state-db-ready", ["bash", "-c", f"for i in $(seq 1 60); do docker exec {PG_CONTAINER} pg_isready -q -h 127.0.0.1 -U terraform -d terraform_state && exit 0; sleep 1; done; exit 1"], run_dir)
    sha = next(line.split()[0] for line in (image.parent / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if line.endswith(IMAGE_NAME))
    tfvars = {"base_image_path": str(image), "base_image_sha256": sha, "ssh_authorized_keys": [(secrets_dir / "id_ed25519.pub").read_text(encoding="utf-8").strip()], "servers": SERVERS}
    (run_dir / "run.tfvars.json").write_text(json.dumps(tfvars, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(tree / "envs" / "onprem" / ".terraform", ignore_errors=True)
    db = pg_env(run_dir)
    var_file = f"VAR_FILE={run_dir / 'run.tfvars.json'}"
    runner.run("make-init", ["make", "init", "ENV=onprem"], tree, extra_env=db)
    runner.run("make-plan", ["make", "plan", "ENV=onprem", var_file], tree, extra_env=db)
    runner.run("make-policy", ["make", "policy", "ENV=onprem"], tree, extra_env=db)
    shutil.copy(tree / "envs" / "onprem" / "tfplan.json", run_dir / "tfplan.json")
    gated = runner.run("make-apply", ["make", "apply", "ENV=onprem"], tree, extra_env=db)
    runner.expect("apply-ran-the-policy-gate", "conftest test" in gated.stdout and gated.stdout.index("conftest test") < gated.stdout.index("Apply complete"), "make apply ran conftest before applying")
    for key, server in SERVERS.items():
        ip = address(server)
        runner.run(f"wait-ssh-{key}", ["bash", "-c", f"for i in $(seq 1 180); do {shlex.join(ssh_argv(run_dir, ip, 'true'))} 2>/dev/null && exit 0; sleep 5; done; exit 1"], run_dir, timeout=1000)
        runner.run(f"wait-cloud-init-{key}", ssh_argv(run_dir, ip, "cloud-init status --wait"), run_dir, timeout=1200)
        probe = "; ".join([
            "echo '## hostname'", "hostname", "echo '## addr'", "ip -4 -o addr show scope global",
            "echo '## ufw'", "sudo ufw status verbose", "echo '## sshd'", "sudo sshd -T",
            "echo '## upgrades'", "apt-config dump APT::Periodic::Unattended-Upgrade", "systemctl is-enabled apt-daily-upgrade.timer",
            "echo '## docker'", "docker --version", "echo '## sysctl'", "sudo sysctl -n " + " ".join(SYSCTLS),
        ])
        report = runner.run(f"verify-{key}", ssh_argv(run_dir, ip, probe), run_dir).stdout
        section = {chunk.split("\n", 1)[0].strip(): chunk.split("\n", 1)[1] if "\n" in chunk else "" for chunk in report.split("## ")[1:]}
        port = ROLE_PORTS[server["role"]]
        checks = {
            "hostname": section["hostname"].strip() == f"{PREFIX}-{key}",
            "address": f"inet {ip}/24" in section["addr"],
            "firewall-active": "Status: active" in section["ufw"] and "deny (incoming)" in section["ufw"],
            "firewall-ssh-and-role-port": all(re.search(rf"^{p}/tcp\s+ALLOW IN", section["ufw"], re.M) for p in (22, port)),
            "sshd-no-passwords": re.search(r"^passwordauthentication no$", section["sshd"], re.M) is not None,
            "sshd-no-root": re.search(r"^permitrootlogin no$", section["sshd"], re.M) is not None,
            "automatic-upgrades-on": 'APT::Periodic::Unattended-Upgrade "1";' in section["upgrades"] and re.search(r"^enabled$", section["upgrades"], re.M) is not None,
            "docker": "Docker version" in section["docker"],
            "sysctl-baseline": section["sysctl"].split() == [value for value in SYSCTLS.values()],
        }
        (run_dir / f"verify-{key}.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
        runner.expect(f"verified-{key}", all(checks.values()), ", ".join(f"{k}={v}" for k, v in checks.items()))
    runner.run("make-inventory", ["make", "inventory", "ENV=onprem"], tree, extra_env=db)
    runner.run("ansible-ping", ["ansible", "all", "-i", "ansible/inventory.onprem.yaml", "-m", "ansible.builtin.ping"], tree, extra_env=ansible_env(run_dir))
    baseline = runner.run("ansible-check-baseline", ["make", "converge", "ENV=onprem", "ANSIBLE_ARGS=--check --diff"], tree, extra_env=ansible_env(run_dir))
    runner.expect("baseline-already-converged", "changed=1" not in baseline.stdout and "changed=2" not in baseline.stdout, "a fresh server needs no Ansible change")


def cmd_demo(tree: Path, runner: Runner) -> None:
    run_dir = runner.run_dir
    db = pg_env(run_dir)
    var_file = f"VAR_FILE={run_dir / 'run.tfvars.json'}"
    data_ip = address(SERVERS["data-01"])
    runner.run("demo-init", ["make", "init", "ENV=onprem"], tree, extra_env=db)  # a fresh extraction has no .terraform/
    # A. Drift Terraform can see: a libvirt setting changed behind its back.
    booted_before = runner.run("drift-a-boot-time-before", ssh_argv(run_dir, data_ip, "uptime -s"), run_dir).stdout.strip()
    runner.run("drift-a-out-of-band-change", ["virsh", "-c", LIBVIRT_URI, "autostart", "--disable", f"{PREFIX}-data-01"], run_dir)
    seen = runner.run("drift-a-detect", ["make", "drift", "ENV=onprem", var_file], tree, ok=(2,), extra_env=db)
    runner.expect("drift-a-reported", "DRIFT:" in seen.stdout and "autostart" in seen.stdout, "plan shows the autostart change and the DRIFT marker")
    runner.run("drift-a-plan", ["make", "plan", "ENV=onprem", var_file], tree, extra_env=db)
    runner.run("drift-a-policy", ["make", "policy", "ENV=onprem"], tree)
    runner.run("drift-a-apply", ["make", "apply", "ENV=onprem"], tree, extra_env=db)
    runner.run("drift-a-clean", ["make", "drift", "ENV=onprem", var_file], tree, extra_env=db)
    # The provider applies a domain update by restarting the guest: wait for it, and record that it happened.
    runner.run("drift-a-wait-ssh", ["bash", "-c", f"for i in $(seq 1 120); do {shlex.join(ssh_argv(run_dir, data_ip, 'true'))} 2>/dev/null && exit 0; sleep 5; done; exit 1"], run_dir, timeout=700)
    booted_after = runner.run("drift-a-boot-time-after", ssh_argv(run_dir, data_ip, "uptime -s"), run_dir).stdout.strip()
    runner.expect("drift-a-update-restarted-the-guest", booted_after != booted_before, f"boot time {booted_before} -> {booted_after}")
    rebooted = runner.run("drift-a-baseline-after-reboot", ssh_argv(run_dir, data_ip, "sudo sysctl -n " + " ".join(SYSCTLS) + "; sudo ufw status | head -1"), run_dir).stdout.split()
    runner.expect("drift-a-baseline-survives-reboot", rebooted[: len(SYSCTLS)] == list(SYSCTLS.values()) and "active" in rebooted, "the kernel sysctls and an active firewall survive the reboot")
    # B. Drift Terraform cannot see: state inside the guest. A reset deletes every ufw rule and
    # disables the firewall; the playbook must re-open SSH before it enables default-deny again.
    runner.run("drift-b-out-of-band-change", ssh_argv(run_dir, data_ip, "sudo ufw --force reset"), run_dir)
    runner.run("drift-b-terraform-blind", ["make", "drift", "ENV=onprem", var_file], tree, extra_env=db)
    check = runner.run("drift-b-ansible-check", ["make", "converge", "ENV=onprem", "ANSIBLE_ARGS=--check --diff"], tree, extra_env=ansible_env(run_dir))
    runner.expect("drift-b-ansible-sees-it", re.search(rf"{PREFIX}-data-01\s*:.*changed=[1-9]", check.stdout) is not None, "check mode reports changes on data-01")
    runner.run("drift-b-converge", ["make", "converge", "ENV=onprem"], tree, extra_env=ansible_env(run_dir))
    again = runner.run("drift-b-idempotent", ["make", "converge", "ENV=onprem"], tree, extra_env=ansible_env(run_dir))
    runner.expect("drift-b-converged", re.search(r"changed=[1-9]", again.stdout) is None, "a second converge changes nothing")
    state = runner.run("drift-b-firewall", ssh_argv(run_dir, data_ip, "sudo ufw status verbose"), run_dir)
    runner.expect("drift-b-firewall-restored", "Status: active" in state.stdout and "deny (incoming)" in state.stdout and all(re.search(rf"^{p}/tcp\s+ALLOW IN", state.stdout, re.M) for p in (22, ROLE_PORTS["data"])), "ufw is active again, default-deny, with SSH and 8100 allowed")
    # C. State locking: an apply with a real pending change waits at its approval prompt, holding the lock.
    env = dict(runner.env, **db, TF_INPUT="1")
    holder = subprocess.Popen(["terraform", "apply", "-lock-timeout=0s", f"-var-file={run_dir / 'run.tfvars.json'}", '-replace=module.server["data-01"].terraform_data.config'], cwd=tree / "envs" / "onprem", env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    captured: list[str] = []
    prompted = threading.Event()

    def pump() -> None:
        while True:
            char = holder.stdout.read(1)
            if not char:
                return
            captured.append(char)
            if char == ":" and "Enter a value:" in "".join(captured[-20:]):
                prompted.set()

    reader = threading.Thread(target=pump, daemon=True)
    reader.start()
    try:
        runner.expect("lock-holder-at-prompt", prompted.wait(300), "the holding apply planned a change and is waiting for approval")
        runner.run("lock-held", ["docker", "exec", PG_CONTAINER, "psql", "-U", "terraform", "-d", "terraform_state", "-tAc", "select count(*) from pg_locks where locktype = 'advisory'"], run_dir)
        blocked = runner.run("lock-second-plan-refused", ["terraform", "plan", "-lock-timeout=3s", f"-var-file={run_dir / 'run.tfvars.json'}"], tree / "envs" / "onprem", ok=(1,), extra_env=db)
        runner.expect("lock-error-reported", "Error acquiring the state lock" in blocked.stdout, "the second run is refused with a lock error")
    finally:
        holder.stdin.write("no\n")
        holder.stdin.close()
        holder.wait(timeout=300)
        reader.join(timeout=10)
        held = _ANSI_RE.sub("", "".join(captured))
        (run_dir / f"{runner.step:02d}-lock-holder.log").write_text(held, encoding="utf-8")
    runner.expect("lock-holder-cancelled", "Apply cancelled" in held, "the holder was answered 'no' and changed nothing")
    # C2. The seed ISOs live in $TMPDIR (here SEED_DIR); losing them makes the next plan rebuild every seed.
    seeds = Path(runner.env["SEED_DIR"]) / "terraform-provider-libvirt-cloudinit"
    seeds.rename(seeds.with_name(seeds.name + ".moved"))
    try:
        lost = runner.run("seed-files-lost", ["make", "drift", "ENV=onprem", var_file], tree, ok=(2,), extra_env=db)
        runner.expect("seed-loss-plans-rebuild", "DRIFT:" in lost.stdout and lost.stdout.count("libvirt_cloudinit_disk.this will be created") == len(SERVERS), "every server's seed is planned again")
    finally:
        seeds.with_name(seeds.name + ".moved").rename(seeds)
    runner.run("seed-files-restored", ["make", "drift", "ENV=onprem", var_file], tree, extra_env=db)
    # D. A changed cloud-init input plans a rebuild (immutable servers), never an in-place edit.
    for stale in ("id_rotation", "id_rotation.pub"):
        (run_dir / "secrets" / stale).unlink(missing_ok=True)
    runner.run("replace-extra-key", ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "jf-primer-rotation", "-f", str(run_dir / "secrets" / "id_rotation")], run_dir)
    keys = json.loads((run_dir / "run.tfvars.json").read_text(encoding="utf-8"))["ssh_authorized_keys"] + [(run_dir / "secrets" / "id_rotation.pub").read_text(encoding="utf-8").strip()]
    rebuild = runner.run("replace-plan", ["terraform", "plan", "-lock-timeout=1m", f"-var-file={run_dir / 'run.tfvars.json'}", f"-var=ssh_authorized_keys={json.dumps(keys)}"], tree / "envs" / "onprem", extra_env=db)
    rebuilt = rebuild.stdout.count("libvirt_domain.this will be replaced due to changes in replace_triggered_by")
    runner.expect("replace-planned", rebuilt == len(SERVERS) and "libvirt_domain.this will be updated in-place" not in rebuild.stdout, f"a key rotation in cloud-init plans {rebuilt} domain replacements and no in-place domain edit")
    # D2. A deliberate rebuild of one server goes through make and the policy gate (the AMI rollout path of 9.9).
    rollout = runner.run("rollout-plan", ["make", "plan", "ENV=onprem", var_file, 'REPLACE=module.server["data-01"].terraform_data.config'], tree, extra_env=db)
    runner.expect("rollout-plans-one-server", "Plan: 4 to add, 0 to change, 4 to destroy." in rollout.stdout, "make plan REPLACE=<address> plans that server's rebuild and nothing else")
    runner.run("rollout-policy", ["make", "policy", "ENV=onprem"], tree, extra_env=db)
    # E. Refactor without rebuilding: rename module "server" to "servers" with a moved block.
    refactor = tree / "envs" / "onprem-refactor"
    shutil.rmtree(refactor, ignore_errors=True)
    shutil.copytree(tree / "envs" / "onprem", refactor, ignore=shutil.ignore_patterns(".terraform", "tfplan*"))
    main_tf = refactor / "main.tf"
    main_tf.write_text(main_tf.read_text(encoding="utf-8").replace('module "server" {', 'module "servers" {'), encoding="utf-8")
    runner.run("refactor-init", ["terraform", "init"], refactor, extra_env=db)
    unmoved = runner.run("refactor-plan-without-moved", ["terraform", "plan", "-lock-timeout=1m", f"-var-file={run_dir / 'run.tfvars.json'}"], refactor, extra_env=db)
    runner.expect("refactor-without-moved-destroys", re.search(r"Plan: \d+ to add, 0 to change, [1-9]\d* to destroy", unmoved.stdout) is not None, "a bare rename plans destroy + create")
    (refactor / "moved.tf").write_text('moved {\n  from = module.server\n  to   = module.servers\n}\n', encoding="utf-8")
    moved = runner.run("refactor-plan-with-moved", ["terraform", "plan", "-lock-timeout=1m", f"-var-file={run_dir / 'run.tfvars.json'}"], refactor, extra_env=db)
    runner.expect("refactor-with-moved-is-a-no-op", "has moved to" in moved.stdout and "0 to add, 0 to change, 0 to destroy" in moved.stdout, "the moved block turns the rename into a no-op")
    shutil.rmtree(refactor)


def cmd_evidence(tree: Path, runner: Runner, work: Path) -> None:
    """Offline experiments behind the primer's claims that the live run does not exercise."""
    base = runner.run_dir / "evidence"
    shutil.rmtree(base, ignore_errors=True)
    base.mkdir()
    providers = 'terraform {\n  required_providers {\n    libvirt = { source = "dmacvicar/libvirt", version = "0.9.9" }\n    aws     = { source = "hashicorp/aws", version = "6.75.0" }\n  }\n}\n'
    # 1. Signature tiers, as a cold `terraform init` (no plugin cache) reports them.
    cold = base / "cold-init"
    cold.mkdir()
    (cold / "main.tf").write_text(providers, encoding="utf-8")
    out = runner.run("evidence-cold-init", ["terraform", "init", "-input=false"], cold, unset=("TF_PLUGIN_CACHE_DIR",)).stdout
    runner.expect("evidence-signature-tiers", "dmacvicar/libvirt v0.9.9 (self-signed" in out and "hashicorp/aws v6.75.0 (signed by HashiCorp)" in out, "libvirt: self-signed; aws: signed by HashiCorp")
    # 2. The plugin cache is used only for providers the lock file already records.
    for name, with_lock in (("cache-without-lock", False), ("cache-with-lock", True)):
        scratch = base / name
        scratch.mkdir()
        (scratch / "main.tf").write_text(providers, encoding="utf-8")
        if with_lock:
            shutil.copy(cold / ".terraform.lock.hcl", scratch / ".terraform.lock.hcl")
        out = runner.run(f"evidence-{name}", ["terraform", "init", "-input=false"], scratch).stdout
        runner.expect(f"evidence-{name}-behaves", ("from the shared cache directory" in out) == with_lock, f"cache {'used' if with_lock else 'not used'} when the lock file {'records' if with_lock else 'lacks'} the providers")
    # 3. A saved plan made before the state changed is refused.
    stale = base / "stale-plan"
    stale.mkdir()
    (stale / "main.tf").write_text('variable "v" {\n  type = string\n}\n\nresource "terraform_data" "x" {\n  input = var.v\n}\n', encoding="utf-8")
    runner.run("evidence-stale-init", ["terraform", "init", "-input=false"], stale)
    runner.run("evidence-stale-plan-a", ["terraform", "plan", "-var", "v=a", "-out=a.tfplan"], stale)
    runner.run("evidence-stale-plan-b", ["terraform", "plan", "-var", "v=b", "-out=b.tfplan"], stale)
    runner.run("evidence-stale-apply-b", ["terraform", "apply", "b.tfplan"], stale)
    refused = runner.run("evidence-stale-apply-a", ["terraform", "apply", "a.tfplan"], stale, ok=(1,)).stdout
    runner.expect("evidence-stale-plan-refused", "Saved plan is stale" in refused, "applying the older plan fails with 'Saved plan is stale'")
    # 4. `plan -policies` with no usable policy engine: an error message, but exit code 0.
    pol = base / "policies"
    pol.mkdir()
    (pol / "main.tf").write_text("terraform {}\n", encoding="utf-8")
    shutil.copytree(tree / "policy" / "tfpolicy", pol / "policy")
    runner.run("evidence-policies-init", ["terraform", "init", "-input=false"], pol)
    terraform = str(work / "bin" / "terraform")
    absent = runner.run("evidence-policies-no-plugin", [terraform, "plan", "-detailed-exitcode", "-policies=policy"], pol, extra_env={"PATH": "/usr/bin:/bin"}).stdout
    runner.expect("evidence-policies-no-plugin-exit-0", "Failed to connect to policy engine" in absent, "plugin absent: error printed, exit 0")
    present = runner.run("evidence-policies-with-plugin", ["terraform", "plan", "-detailed-exitcode", "-policies=policy"], pol).stdout
    runner.expect("evidence-policies-entitlement-exit-0", "entitlement check failed" in present, "plugin present, no HCP Terraform: entitlement error printed, exit 0")
    # 5. tfpolicy checks test values against both ends of each provider's version range.
    floor = base / "tfpolicy-floor"
    shutil.copytree(tree / "policy" / "tfpolicy", floor)
    policy_file = floor / "fleet.policy.hcl"
    policy_file.write_text(policy_file.read_text(encoding="utf-8").replace('">= 0.9.9, < 0.10.0"', '">= 0.9.0, < 0.10.0"'), encoding="utf-8")
    rejected = runner.run("evidence-tfpolicy-floor-0.9.0", ["tfpolicy", "test", f"--policies={floor}"], base, ok=(1,)).stdout
    runner.expect("evidence-tfpolicy-floor-rejected", "minimum version" in rejected, "a 0.9.0 floor is rejected: devices.graphics was an object in 0.9.0")
    # 6. `providers lock` in a root module that calls local modules needs `init` first.
    copy = base / "tree"
    shutil.copytree(tree, copy, ignore=shutil.ignore_patterns(".terraform", "*.lock.hcl", "tfplan*"))
    runner.run("evidence-lock-before-init", ["terraform", "providers", "lock", "-platform=linux_amd64"], copy / "envs" / "onprem", ok=(1,))


def cmd_down(tree: Path, runner: Runner, args: argparse.Namespace) -> None:
    run_dir = runner.run_dir
    db = pg_env(run_dir)
    runner.run("down-init", ["make", "init", "ENV=onprem"], tree, extra_env=db)  # a fresh extraction has no .terraform/
    runner.run("destroy-needs-confirm", ["make", "destroy", "ENV=onprem"], tree, ok=(2,), extra_env=db)
    runner.run("make-destroy", ["make", "destroy", "ENV=onprem", "CONFIRM=yes", f"VAR_FILE={run_dir / 'run.tfvars.json'}"], tree, extra_env=db)
    state = runner.run("state-empty", ["terraform", "state", "list"], tree / "envs" / "onprem", extra_env=db)
    runner.expect("state-is-empty", state.stdout.strip() == "", "no resource left in state")
    names = runner.run("libvirt-objects-after", ["bash", "-c", f"virsh -c {LIBVIRT_URI} list --all --name; virsh -c {LIBVIRT_URI} net-list --all --name; virsh -c {LIBVIRT_URI} pool-list --all --name"], tree)
    left = [n for n in names.stdout.split() if n.startswith(f"{PREFIX}-")]
    runner.expect("libvirt-clean", not left, f"no {PREFIX}-* domain, network or pool remains (found {left})")
    runner.expect("pool-dir-removed", not Path("/var/lib/libvirt/images/juniper-fleet").exists(), "the pool directory is gone")
    if not args.keep_db:
        runner.run("state-db-remove", ["docker", "rm", "-f", PG_CONTAINER], run_dir)
        runner.run("state-db-volume-remove", ["docker", "volume", "rm", PG_VOLUME], run_dir)
        for name in ("pg_password", "id_ed25519", "id_rotation"):
            (run_dir / "secrets" / name).unlink(missing_ok=True)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--doc", default=str(DEFAULT_DOC), help="primer to extract the example from; embed's target (default: %(default)s)")
    parser.add_argument("--source-dir", help="run this tree instead of extracting one from --doc; embed's source")
    parser.add_argument("--work-dir", default=str(DEFAULT_WORK), help="tools in WORK/bin, runs in WORK/runs (default: %(default)s)")
    parser.add_argument("--run-dir", help="reuse a run directory (required by demo and down)")
    parser.add_argument("--image", help=f"path of the verified {IMAGE_NAME}, with SHA256SUMS and SHA256SUMS.gpg beside it (required by up)")
    parser.add_argument("--keep-db", action="store_true", help="down: keep the state database container and volume")
    parser.add_argument("command", choices=["extract", "embed", "check-embed", "static", "evidence", "up", "demo", "down", "all"])
    args = parser.parse_args(argv)

    work = Path(args.work_dir).resolve()
    if args.command in ("embed", "check-embed"):
        if not args.source_dir:
            print("embed and check-embed need --source-dir (the tree to copy from) and use --doc as the target", file=sys.stderr)
            return 2
        try:
            return embed(Path(args.doc), Path(args.source_dir).resolve(), check=args.command == "check-embed")
        except (ExtractionError, OSError) as exc:
            print(f"embed failed: {exc}", file=sys.stderr)
            return 2
    try:
        tree = resolve_tree(args)
    except (ExtractionError, OSError) as exc:
        print(f"extraction failed: {exc}", file=sys.stderr)
        return 2
    if args.command == "extract":
        return 0
    if args.command in ("demo", "down") and not args.run_dir:
        print("demo and down need --run-dir (printed by up)", file=sys.stderr)
        return 2
    if args.command in ("up", "all") and not args.image:
        print("up needs --image", file=sys.stderr)
        return 2
    run_dir = Path(args.run_dir).resolve() if args.run_dir else new_run_dir(work)
    print(f"run directory: {run_dir}")
    env = tool_env(work)
    # Durable seed directory for the provider's cloud-init ISOs: the Makefile reads SEED_DIR, and
    # direct terraform calls must see the same TMPDIR or they would plan every seed again. Keep the
    # path short: Terraform's plugins create Unix sockets in TMPDIR, and a socket path over ~108
    # bytes makes every provider fail its handshake (observed with this run directory's path).
    seed = Path.home() / ".local" / "state" / "juniper-fleet" / run_dir.name
    seed.mkdir(parents=True, exist_ok=True)
    env["SEED_DIR"] = env["TMPDIR"] = str(seed)
    runner = Runner(run_dir, env)
    try:
        if args.command in ("static", "all"):
            cmd_static(tree, runner)
        if args.command in ("evidence", "all"):
            cmd_evidence(tree, runner, work)
        if args.command in ("up", "all"):
            cmd_up(tree, runner, args)
        if args.command in ("demo", "all"):
            cmd_demo(tree, runner)
        if args.command in ("down", "all"):
            cmd_down(tree, runner, args)
    except (StepFailed, subprocess.TimeoutExpired) as exc:
        print(f"FAILED: {exc}", file=sys.stderr)
        return 1
    finally:
        for leftover in sorted(seed.rglob("*"), reverse=True):  # only empty directories go
            if leftover.is_dir() and not any(leftover.iterdir()):
                leftover.rmdir()
        if not any(seed.iterdir()):
            seed.rmdir()
    print(f"OK: {args.command} (run directory {run_dir})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
