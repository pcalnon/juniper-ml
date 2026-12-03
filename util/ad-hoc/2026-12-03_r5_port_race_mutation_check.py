#!/usr/bin/env python3
"""Mutation check for the R5 port-race fix (juniper-ml#2752): do the new tests catch each regression?

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (mutation evidence for the juniper-ml#2752 fix PR)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/experiment_stack.bash (create_lockdir, release_lockdir, allocate_port, pid_is_this_runs,
         record_listener_pid, kill_verified_pid, stop_service, bridge_down, teardown_run),
         util/experiments/run_suite.py (_keep_stack_log), util/experiments/list_runs.py (classify),
         tests/test_experiment_stack_script.py, tests/test_run_suite.py, tests/test_list_runs_classify_guards.py,
         juniper-ml#2752, juniper-ml#2763

Each mutation is applied to a COPY of the files the two suites read (never to the checkout, so a killed
run cannot leave a mutant behind), and only the test classes that pin that behavior are run, with
bytecode writing disabled. Every mutation declares its expected outcome: KILLED (the targeted tests
fail) for each regression, PASS for the unmutated baseline. The run exits 1 if any outcome deviates.

    python3 util/ad-hoc/2026-12-03_r5_port_race_mutation_check.py [--keep] [NAME ...]

Copies land under this checkout's tmp/ (2026-10-26 rule), and are removed afterwards unless --keep.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COPIED = (
    "util/experiment_stack.bash",
    "util/juniper_repo_tmp.bash",
    "util/recurrence_env_preflight.bash",
    "tests/test_experiment_stack_script.py",
    "tests/test_run_suite.py",
    "tests/test_list_runs_classify_guards.py",
    "tests/process_cleanup.py",
    "tests/redacted_env.py",
    "tests/recurrence_env_fakes.py",
    "tests/cascor_eval_fixtures.py",
)
COPIED_TREES = ("util/experiments",)

STACK = "util/experiment_stack.bash"
SUITE = "util/experiments/run_suite.py"
LISTER = "util/experiments/list_runs.py"
T = "tests.test_experiment_stack_script."
S = "tests.test_run_suite."
ALLOC = (T + "TestAllocatePort", T + "TestAllocatePortUnderANonExclusiveMkdir", T + "TestLockPrimitive")
OWN = (T + "TestListenerOwnership",)
TEARDOWN = (T + "TestTeardownBehaviour", T + "TestTwoRunConcurrency")
LIVE = (T + "TestDataUpLive", T + "TestCascorUpLive", T + "TestRecurrenceUpLive")
STACKLOG = (S + "StackLogTest",)
CLASSIFY = ("tests.test_list_runs_classify_guards.ClassifyGuardTest",)

# Review round 2 (lane A, F1): the round-1 primitive, which made the lock with os.mkdir and wrote its owner after.
# A stale release that read the lock in between took it for ownerless and deleted it under its new holder.
ROUND1_PRIMITIVE = """import os, sys
path, owner = sys.argv[1], sys.argv[2]
try:
    os.mkdir(path)
except FileExistsError:
    sys.exit(3)
except OSError as exc:
    sys.stderr.write("cannot create %s: %s\\n" % (path, exc.strerror))
    sys.exit(2)
if owner:
    try:
        with open(os.path.join(path, "owner"), "x") as handle:
            handle.write(owner + "\\n")
    except OSError as exc:
        sys.stderr.write("cannot record the owner of %s: %s\\n" % (path, exc.strerror))
        try:
            os.rmdir(path)
        except OSError:
            pass
        sys.exit(2)"""


def _current_primitive() -> str:
    """create_lockdir's Python program as the launcher holds it now (the mutant swaps it whole)."""
    text = (REPO / STACK).read_text()
    match = re.search(r"^create_lockdir\(\) \{\n    python3 -I -S -c '(.*?)' \"\$1\"", text, flags=re.MULTILINE | re.DOTALL)
    if match is None:
        raise SystemExit("create_lockdir's program moved; update this check")
    return match.group(1)


@dataclass(frozen=True)
class Mutation:
    name: str
    path: str
    old: str
    new: str
    tests: "tuple[str, ...]"
    expect: str = "KILLED"
    extra: "tuple[tuple[str, str], ...]" = ()  # further (old, new) edits in the same file, each matched exactly once


MUTATIONS = (
    Mutation("baseline", STACK, "", "", ALLOC + OWN + TEARDOWN + LIVE + STACKLOG + CLASSIFY, expect="PASS"),
    # the lock primitive
    Mutation("lock-is-the-mkdir-binary", STACK, 'create_lockdir "${lockdir}" "${RUN_ID:-}" || lock_rc=$?', 'mkdir "${lockdir}" 2>/dev/null || lock_rc=$?', ALLOC),
    Mutation("primitive-failure-read-as-held", STACK, "elif (( lock_rc != 3 )); then", "elif false; then", ALLOC),
    Mutation("held-is-success", STACK, "if err == errno.EEXIST:\n    sys.exit(3)\n", "if err == errno.EEXIST:\n    sys.exit(0)\n", ALLOC),
    Mutation("held-is-exit-1", STACK, "if err == errno.EEXIST:\n    sys.exit(3)\n", "if err == errno.EEXIST:\n    sys.exit(1)\n", ALLOC),
    Mutation("no-owner-recorded", STACK, 'create_lockdir "${lockdir}" "${RUN_ID:-}" || lock_rc=$?', 'create_lockdir "${lockdir}" "" || lock_rc=$?', ALLOC),
    Mutation("release-ignores-owner", STACK, '        if [[ "${holder}" != "${owner}" ]]; then\n', "        if false; then\n", ALLOC + OWN),
    Mutation("owner-read-prints-its-error", STACK, '        { IFS= read -r holder <"${lockdir}/owner"; } 2>/dev/null || true\n', '        IFS= read -r holder <"${lockdir}/owner" 2>/dev/null || true\n', ALLOC),
    Mutation("no-python3-preflight", STACK, "        require_cmd python3\n", "", ALLOC),
    # run identity
    Mutation("ownership-always-true", STACK, '    [[ "${pid}" =~ ^[0-9]+$ && -n "${run_dir}" ]] || return 1\n', "    return 0\n", OWN),
    Mutation("ownership-always-false", STACK, '    [[ "${pid}" =~ ^[0-9]+$ && -n "${run_dir}" ]] || return 1\n', "    return 1\n", OWN + TEARDOWN + LIVE),
    Mutation("no-cwd-key", STACK, '    if [[ -n "${cwd}" && ( "${cwd}" == "${run_dir}" || "${cwd}" == "${physical:-${run_dir}}" ) ]]; then', "    if false; then", OWN),
    Mutation("no-environment-key", STACK, '    [[ -r "/proc/${pid}/environ" ]] || return 1\n', "    return 1\n", OWN),
    Mutation("any-environment-key", STACK, '        [[ " ${keys[*]} " == *" ${key} "* ]] || continue\n', "", OWN),
    Mutation("run-dir-prefix-match", STACK, '            "${run_dir}" | "${run_dir}"/*) return 0 ;;', '            "${run_dir}"*) return 0 ;;', OWN),
    Mutation("no-physical-cwd", STACK, '"${cwd}" == "${physical:-${run_dir}}"', '"${cwd}" == "${run_dir}"', OWN),
    Mutation("no-physical-env-value", STACK, '            resolved="$(cd "${value}" 2>/dev/null && pwd -P || true)"\n', '            resolved=""\n', OWN),
    Mutation("no-run-id-validation", STACK, '    if [[ ! "${TARGET_RUN_ID}" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]]; then', "    if false; then", OWN),
    Mutation("no-trailing-slash-strip", STACK, '    while [[ "${TARGET_RUN_ID}" == */ ]]; do TARGET_RUN_ID="${TARGET_RUN_ID%/}"; done\n', "", OWN),
    # recording and teardown
    Mutation("record-first-listener", STACK, "        if pid_is_this_runs \"${candidate}\"; then\n            pid=", "        if true; then\n            pid=", OWN),
    Mutation("kill-without-ownership", STACK, '    if ! pid_is_this_runs "${pid}"; then', "    if false; then", OWN),
    Mutation("fallback-first-listener-only", STACK, 'for fallback_pid in $(port_listener_pids "${port}"); do', 'for fallback_pid in $(port_listener_pids "${port}" | head -n1); do', OWN),
    Mutation("reused-pid-reported-not-stopped", STACK, '        if [[ -n "${recorded}" && "$(proc_cmdline "${pid}")" != "${recorded}" ]] && ! pid_is_this_runs "${pid}"; then\n', "        if false; then\n", TEARDOWN),
    Mutation("reuse-ignores-run-identity", STACK, '        if [[ -n "${recorded}" && "$(proc_cmdline "${pid}")" != "${recorded}" ]] && ! pid_is_this_runs "${pid}"; then\n', '        if [[ -n "${recorded}" && "$(proc_cmdline "${pid}")" != "${recorded}" ]]; then\n', TEARDOWN),
    Mutation("refusal-reported-as-stopped", STACK, '            log "${svc}: NOT stopped — pid ${pid} (its pidfile) is still alive; kept ${pidfile}"\n            return 1\n', '            return 0\n', OWN + TEARDOWN),
    Mutation("relay-not-from-run-dir", STACK, '(cd "${RUN_DIR}" && exec nohup socat', "(exec nohup socat", OWN),
    Mutation("relay-refusal-drops-pidfile", STACK, '            log "relay/${svc}: NOT stopped — kept ${pidfile}"\n', '            rm -f "${pidfile}"\n', OWN),
    # run_suite evidence
    Mutation("up-log-not-kept", SUITE, 'row["stack_up_log"] = _keep_stack_log(', 'row["stack_up_log"] = None and _keep_stack_log(', STACKLOG),
    Mutation("down-log-not-kept", SUITE, 'row["stack_down_log"] = _keep_stack_log(', 'row["stack_down_log"] = None and _keep_stack_log(', STACKLOG),
    Mutation("transcript-drops-stderr", SUITE, "--- stderr ---\\n{proc.stderr or ''}", "--- stderr ---\\n", STACKLOG),
    Mutation("no-start-banner-fallback", SUITE, "up_banner = match or RUN_ID_START_BANNER.search(up.stdout + up.stderr)", "up_banner = match", STACKLOG),
    Mutation("unsafe-run-id-used", SUITE, "safe_id = run_id if run_id and _SAFE_RUN_ID.fullmatch(run_id) else None", "safe_id = run_id or None", STACKLOG),
    Mutation("run-id-prefix-match", SUITE, "_SAFE_RUN_ID.fullmatch(run_id)", "_SAFE_RUN_ID.match(run_id)", STACKLOG),
    Mutation("write-failure-raises", SUITE, "    except (OSError, ValueError) as exc:\n        print(f\"[suite] warning: could not keep", "    except ZeroDivisionError as exc:\n        print(f\"[suite] warning: could not keep", STACKLOG),
    Mutation("always-the-cell-dir", SUITE, '    if run_dir is not None and run_dir.is_dir() and not run_dir.is_symlink() and not (run_dir / "logs").is_symlink():\n        path = run_dir', "    if False:\n        path = run_dir", STACKLOG),
    # round 2 (juniper-ml#2752 review, lane C-tests): survivors of the suites above, each now pinned by its own test
    Mutation("bound-port-release-wrong-owner", STACK, '                    release_lockdir "${port}" "${RUN_ID:-}" || true\n                else\n', '                    release_lockdir "${port}" "${TARGET_RUN_ID:-}" || true\n                else\n', ALLOC),
    Mutation("lock-failure-only-exit-2", STACK, "            elif (( lock_rc != 3 )); then\n", "            elif (( lock_rc == 2 )); then\n", ALLOC),
    Mutation("owner-write-best-effort", STACK, '        sys.stderr.write("cannot record the owner of %s: %s\\n" % (path, exc.strerror))\n        discard()\n        sys.exit(2)\n', "        pass\n", ALLOC),
    Mutation("lock-is-an-absolute-mkdir", STACK, 'create_lockdir "${lockdir}" "${RUN_ID:-}" || lock_rc=$?', '/usr/bin/mkdir "${lockdir}" 2>/dev/null || lock_rc=3', ALLOC),
    Mutation("not-stopped-not-reset", STACK, '    TARGET_RUN_ID="${run_id}"\n    NOT_STOPPED=()\n', '    TARGET_RUN_ID="${run_id}"\n', OWN),
    Mutation("pidfile-success-skips-port-sweep", STACK, '                pid=""\n            else\n', '                pid=""\n                return 0\n            else\n', OWN),
    Mutation("stale-pidfile-after-fallback-kill", STACK, '    rm -f "${pidfile}" "${RUN_DIR}/${svc}.cmdline" 2>/dev/null || true\n    return 0\n}\n', "    return 0\n}\n", TEARDOWN, extra=(('the recorded process is gone"\n', 'the recorded process is gone"\n            rm -f "${pidfile}" "${RUN_DIR}/${svc}.cmdline" 2>/dev/null || true\n'),)),
    Mutation("unreadable-environ-is-ours", STACK, '    [[ -r "/proc/${pid}/environ" ]] || return 1\n', '    [[ -r "/proc/${pid}/environ" ]] || return 0\n', OWN),
    Mutation("missing-cmdline-record-counts-as-reused", STACK, '        if [[ -n "${recorded}" && "$(proc_cmdline "${pid}")" != "${recorded}" ]] && ! pid_is_this_runs "${pid}"; then\n', '        if [[ "$(proc_cmdline "${pid}")" != "${recorded}" ]] && ! pid_is_this_runs "${pid}"; then\n', OWN),
    Mutation("relay-pid-is-the-wrapper-subshell", STACK, '(cd "${RUN_DIR}" && exec nohup socat "TCP-LISTEN:${port},bind=${GATEWAY_IP},fork,reuseaddr" "TCP:127.0.0.1:${port}")', '(cd "${RUN_DIR}" && nohup socat "TCP-LISTEN:${port},bind=${GATEWAY_IP},fork,reuseaddr" "TCP:127.0.0.1:${port}"; :)', OWN),
    Mutation("safe-run-id-admits-dotdot", SUITE, '_SAFE_RUN_ID = re.compile(r"[0-9A-Za-z][0-9A-Za-z._-]*")', '_SAFE_RUN_ID = re.compile(r"[\\w.-]+")', STACKLOG),
    Mutation("transcript-capped-at-4000", SUITE, "            handle.write(transcript)\n", "            handle.write(transcript[-4000:])\n", STACKLOG),
    # round 2 (juniper-ml#2752 review, lane A-code: F1-F10, N1), each pinned by its own test
    Mutation("round1-primitive-mkdir-then-owner", STACK, _current_primitive(), ROUND1_PRIMITIVE, ALLOC),
    Mutation("rename-may-replace", STACK, "AT_FDCWD, RENAME_NOREPLACE = -100, 1\n", "AT_FDCWD, RENAME_NOREPLACE = -100, 0\n", ALLOC),
    Mutation("staging-dir-left-behind", STACK, "        os.rmdir(staging)\n", "        pass\n", ALLOC),
    Mutation("empty-owner-file-taken-for-ownerless", STACK, '        if [[ -z "${holder}" ]]; then\n            log "port ${port}: ${lockdir}/owner names no run — left in place"\n            return 5\n        fi\n        if [[ "${holder}" != "${owner}" ]]; then\n', '        if [[ -n "${holder}" && "${holder}" != "${owner}" ]]; then\n', ALLOC),
    Mutation("release-follows-a-symlinked-lockdir", STACK, '    if [[ -L "${lockdir}" || ! -d "${lockdir}" ]]; then\n', '    if [[ ! -d "${lockdir}" ]]; then\n', ALLOC),
    Mutation("release-ignores-stray-entries", STACK, "which no lock holds — left in place\"\n            return 5\n", "which no lock holds — left in place\"\n            :\n", ALLOC),
    Mutation("owner-entry-type-unchecked", STACK, '        if [[ -L "${lockdir}/owner" || ! -f "${lockdir}/owner" ]]; then\n', "        if false; then\n", ALLOC),
    Mutation("crlf-owner-not-trimmed", STACK, '        holder="${holder#"${holder%%[![:space:]]*}"}"\n        holder="${holder%"${holder##*[![:space:]]}"}"\n', "", ALLOC),
    Mutation("failed-rmdir-reported-released", STACK, '    if ! rmdir "${lockdir}" 2>/dev/null; then\n        log "port ${port}: could not remove ${lockdir} — left in place"\n        return 5\n    fi\n    return 0\n', '    rmdir "${lockdir}" 2>/dev/null || true\n    return 0\n', ALLOC),
    Mutation("kept-port-listed-released", STACK, '        if (( lock_rc == 0 )); then\n            released+=("${port}")\n        else\n            kept+=("${port}")\n        fi\n', '        released+=("${port}")\n', OWN),
    Mutation("release-status-ends-teardown-under-errexit", STACK, '        release_port_lock "${port}" || lock_rc=$?\n', '        release_port_lock "${port}"\n', OWN),
    Mutation("symlinked-run-id-accepted", STACK, '    if [[ -L "${RUN_ROOT}/${TARGET_RUN_ID}" ]]; then\n', "    if false; then\n", OWN),
    Mutation("all-mine-follows-symlinks", STACK, '            if [[ -L "${run_dir%/}" ]]; then\n', "            if false; then\n", OWN),
    Mutation("relay-pidfile-type-unchecked", STACK, '        if [[ -L "${pidfile}" || ! -f "${pidfile}" ]]; then\n', "        if false; then\n", OWN),
    Mutation("relative-env-value-accepted", STACK, '        [[ "${value}" == /* ]] || continue\n', "", OWN),
    Mutation("dotdot-env-value-accepted", STACK, "            */./* | */../*) continue ;;\n", "            */./*) continue ;;\n", OWN),
    Mutation("relay-reuse-unchecked", STACK, '        if [[ -n "${started}" && -n "${live}" && "${live}" != "${started}" ]]; then\n', "        if false; then\n", OWN),
    Mutation("relay-start-not-recorded", STACK, """    printf '%s\\n' "$(proc_starttime "${pid}")" >"${RUN_DIR}/relays/${svc}.start"\n""", "", OWN),
    Mutation("starttime-wrong-field", STACK, """    printf '%s' "${fields[19]:-}"\n""", """    printf '%s' "${fields[20]:-}"\n""", OWN),
    Mutation("survivor-classified-down", LISTER, '            return "not_stopped" if not_stopped else "down"\n', '            return "down"\n', CLASSIFY),
    Mutation("log-written-through-a-symlinked-dir", SUITE, ' and not run_dir.is_symlink() and not (run_dir / "logs").is_symlink():\n', ":\n", STACKLOG),
    Mutation("log-file-symlink-followed", SUITE, "os.O_TRUNC | os.O_NOFOLLOW | os.O_CLOEXEC", "os.O_TRUNC | os.O_CLOEXEC", STACKLOG),
    Mutation("unencodable-transcript-dropped", SUITE, 'errors="backslashreplace"', 'errors="strict"', STACKLOG),
)

def build_tree(dest: Path) -> None:
    for rel in COPIED:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, target)
    for rel in COPIED_TREES:
        shutil.copytree(REPO / rel, dest / rel, ignore=shutil.ignore_patterns("__pycache__"))


def apply(dest: Path, mutation: Mutation) -> None:
    if mutation.expect == "PASS":
        return
    path = dest / mutation.path
    text = path.read_text()
    for old, new in ((mutation.old, mutation.new), *mutation.extra):
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{mutation.name}: expected exactly one match in {mutation.path}, found {count}; the source moved, update this check")
        text = text.replace(old, new)
    path.write_text(text)


def run(dest: Path, mutation: Mutation) -> "tuple[str, str]":
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run([sys.executable, "-m", "unittest", *mutation.tests], cwd=dest, capture_output=True, text=True, env=env, timeout=900)
    outcome = "PASS" if proc.returncode == 0 else "KILLED"
    tail = [line for line in proc.stderr.splitlines() if line.startswith(("FAIL:", "ERROR:", "Ran ", "OK", "FAILED"))]
    return outcome, "; ".join(tail[:4])


def main(argv: "list[str]") -> int:
    keep = "--keep" in argv
    wanted = {a for a in argv if not a.startswith("--")}
    root_tmp = REPO / "tmp"
    root_tmp.mkdir(exist_ok=True)
    workdir = Path(tempfile.mkdtemp(prefix="r5-mutation-", dir=root_tmp))
    deviations = 0
    try:
        for mutation in MUTATIONS:
            if wanted and mutation.name not in wanted:
                continue
            dest = workdir / mutation.name
            build_tree(dest)
            apply(dest, mutation)
            outcome, detail = run(dest, mutation)
            ok = outcome == mutation.expect
            deviations += 0 if ok else 1
            print(f"{'ok ' if ok else 'BAD'} {mutation.name:34s} expected {mutation.expect:6s} got {outcome:6s} {detail}", flush=True)
    finally:
        if keep:
            print(f"copies kept under {workdir}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)
    print(f"{deviations} deviation(s)")
    return 1 if deviations else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
