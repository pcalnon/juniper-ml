"""force_kill -- tear down a process a launcher test started, and everything it has running.

The launcher suites (``tests/test_isolated_stack_script.py``,
``tests/test_experiment_stack_script.py``) drive scripts that ``nohup`` their services, then
clean up in a ``finally`` that runs INSIDE a ``TemporaryDirectory`` block. Anything the cleanup
leaves running races ``rmtree``: a stub that writes a marker after the directory was listed is
exactly ``OSError: [Errno 39] Directory not empty: '…/markers'``, which turned ``main`` red and
HALTed the juniper-ml 0.10.0 release ceremony (juniper-ml#2046).

Ten hand-copied ``_force_kill`` helpers preceded this one, across four suites. They sent
``os.killpg(pid)`` first and read its ``ProcessLookupError`` as "already dead" -- but ``killpg``
raises that for a pid that is alive and merely leads no process group, which is every service a
script launches with a bare ``nohup … &``. Handed such a pid, a copy killed nothing: the stub
outlived its test in 300 of 300 runs (``util/ad-hoc/2026-09-23_force_kill_orphan_writer_race.py``).
A census of every call site (``util/ad-hoc/2026-09-23_force_kill_survivor_census.py``) found two
copies handed a live one in passing runs -- ``TestDataUpLive``'s and the module-level copy in
``tests/test_experiment_stack_script.py`` -- with 8 stubs outliving their tests per run of the
two suites; and two more, ``TestDoUpPartialFailureTeardown``'s and ``TestDoUpFailClosedTeardown``'s,
that back up a teardown under test: handed a nohup'd pid the script normally kills first, they
fail exactly when their test does. #2046 named ``TestDataUpLive``'s and ``TestStopPort``'s, and
``TestStopPort`` is only ever handed ``setsid`` leaders. The five copies still in the tree
(``TestTeardownBehaviour``, ``TestTwoRunConcurrency``, two in ``tests/test_juniper_chop_all.py``,
one in ``tests/test_juniper_plant_all.py``) are handed nothing but ``setsid`` leaders, which
``killpg`` does reach, and were left alone.

Enforced by ``tests/test_isolated_stack_script.py`` ``TestForceKill``, which launches each shape
a real call site hands over; ``util/ad-hoc/2026-09-23_force_kill_mutation_check.py`` kills 5/5
mutants against it.

``kill_group`` reaches what ``force_kill`` cannot: a process already reparented, such as a stub's
own ``sleep 60`` after the teardown under test killed the stub (juniper-ml#2947). A launcher started
with ``start_new_session=True`` leads a new process group, and everything it starts without
``setsid`` stays in that group however it is reparented, so ``os.killpg`` on the launcher's pid
reaches exactly those processes. Enforced by ``tests/test_experiment_stack_script.py``
``TestKillGroup``. ``util/experiment_stack.bash`` starts each service with ``setsid`` since S-Q1
(juniper-ml#2763), so a service and its children are in a group the service leads, not in the
launcher's. The launcher records that group (``<svc>.leader.pid``, ``relays/<svc>.group``), and
``_run_own_group`` in that suite hands each recorded group to ``kill_group`` as well.

**Never clean up by scanning every process for a marker.** The first draft for #2947,
``kill_by_env``, SIGKILLed every process of this user whose environment held one entry. A
mutation run of it disabled its malformed-entry guard while a test handed it ``""``; an
``environ`` file ends in a NUL, so its last item is empty and that entry matched EVERY process.
On 2026-12-12 it twice killed the whole desktop session and every Claude Code session on the host.
The helpers here signal only a pid or a group the caller names, and the values ``kill_group`` must
refuse are tested through ``group_kill_refusal``, which signals nothing.

**Linux only.** ``group_kill_refusal`` reads every ancestor's group from ``/proc``, and the one refused
value a test hands ``kill_group`` itself, ``-4242``, is harmless only because glibc's ``killpg``
answers ``EINVAL`` for a negative id without signaling. FreeBSD's and Apple's libc
(``compat-43/killpg.c``) compute ``kill(-pgid, sig)`` instead, so there ``killpg(-4242, SIGKILL)`` is
``kill(4242, SIGKILL)``. And with no ``/proc`` (macOS has none) the ancestor walk finds no group at all,
so a check that trusted it would admit every group, the runner's own included. So the check refuses
every group when ``/proc`` does not show this process's own group, ``TestKillGroup`` runs only on
Linux, and ``util/ad-hoc/2026-12-13_kill_group_mutation_check.py`` refuses to run anywhere else.
"""

from __future__ import annotations

import os
import signal
import time
from pathlib import Path


def proc_stat(pid: int) -> "tuple[str, int, int] | None":
    """``(state, ppid, pgrp)`` from ``/proc/<pid>/stat``, or ``None`` once the pid is gone."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return None
    # comm (field 2) may hold spaces and parentheses; nothing after its LAST ")" can.
    state, ppid, pgrp = stat.rsplit(")", 1)[1].split()[:3]
    return state, int(ppid), int(pgrp)


def is_running(pid: int) -> bool:
    """True while ``pid`` exists and is not a zombie -- a zombie has closed its files and runs nothing."""
    info = proc_stat(pid)
    return info is not None and info[0] not in ("Z", "X")


def reachable_from(pid: int) -> "list[int]":
    """``pid``'s descendants, plus the members of the process group ``pid`` leads (if it leads one)."""
    table = {}
    for entry in Path("/proc").iterdir():
        if entry.name.isdigit():
            info = proc_stat(int(entry.name))
            if info is not None:
                table[int(entry.name)] = info
    # pgrp == pid only for a group pid LEADS, so this can never reach the runner's own group.
    found = {other for other, (_state, _ppid, pgrp) in table.items() if pgrp == pid and other != pid}
    descendants: "set[int]" = set()
    frontier = [pid]
    while frontier:
        parent = frontier.pop()
        for child, (_state, ppid, _pgrp) in table.items():
            if ppid == parent and child not in descendants:
                descendants.add(child)
                frontier.append(child)
    return sorted(found | descendants)


def force_kill(pid: int) -> None:
    """SIGKILL ``pid`` and everything it has running, then wait (bounded) for all of it to go.

    Three rules, each one learned:

    - **A** ``killpg`` **miss is not a death.** Only ``os.kill`` settles whether ``pid`` lives,
      so the kill below always reaches ``pid`` itself, whatever ``killpg`` said.
    - **What the process has in flight dies with it.** Stubs publish markers through ``mv``
      CHILDREN, and killing only the stub orphans one mid-rename. So ``pid`` is stopped first
      (it can fork no further writer), its descendants are read while it is still their
      parent, and every one of them is killed and waited for.
    - **Never widen the group kill to** ``os.killpg(os.getpgid(pid), …)``. A nohup'd stub shares
      the TEST RUNNER's process group, so that call kills the runner. ``os.killpg(pid)`` reaches
      only a group ``pid`` itself leads -- a ``setsid`` child's -- whose members need not be
      ``pid``'s descendants.

    A pid that is already gone is a no-op: at most call sites the script under test has
    killed the listener before the ``finally`` runs.
    """
    try:
        os.kill(pid, signal.SIGSTOP)
    except (ProcessLookupError, PermissionError):
        return
    for _ in range(20):
        info = proc_stat(pid)
        if info is None or info[0] in ("T", "t", "Z", "X"):
            break
        time.sleep(0.05)
    victims = [pid, *reachable_from(pid)]
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        # The usual answer for a nohup'd pid, which leads no group. It carries no verdict: the
        # per-victim kill below still reaches pid, and the wait after it decides.
        pass
    for victim in victims:
        try:
            os.kill(victim, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            # Already gone -- the group kill or its own exit got there first. The wait decides.
            pass
    for _ in range(40):
        if not any(is_running(victim) for victim in victims):
            return
        time.sleep(0.05)


def ancestor_groups() -> "set[int]":
    """The process group of this process and of each of its ancestors, up to (not including) pid 1."""
    groups: "set[int]" = set()
    seen: "set[int]" = set()
    current = os.getpid()
    while current > 1 and current not in seen:
        seen.add(current)
        info = proc_stat(current)
        if info is None:
            break
        _state, ppid, pgrp = info
        groups.add(pgrp)
        current = ppid
    return groups


def group_kill_refusal(pgid: int) -> "str | None":
    """Why ``kill_group`` must not signal ``pgid``, or ``None`` when it may.

    A pure check, which signals nothing. That is the point: a test can hand it every value that must
    never reach ``os.killpg`` -- ``0`` (which ``killpg`` reads as the CALLER's own group), ``1``, a
    negative id, this process's group or any ancestor's (the runner, its shell, the terminal) --
    and a regression in it fails that test without killing anything.

    The ancestors' groups come from ``/proc``, so the check first reads this process's own group there.
    When that is not ``os.getpgrp()`` -- there is no ``/proc``, or it is another PID namespace's -- the
    walk would come back empty or describe other processes, and every group is refused.
    """
    if isinstance(pgid, bool) or not isinstance(pgid, int):
        return f"not a process group id: {pgid!r}"
    if pgid <= 1:
        return f"{pgid} names no group a test made (0 is the caller's own group)"
    own = proc_stat(os.getpid())
    if own is None or own[2] != os.getpgrp():
        return f"/proc does not show this process's own group, so no ancestor's group can be read and {pgid} is refused"
    if pgid in ancestor_groups():
        return f"{pgid} is the process group of this process or of one of its ancestors"
    return None


def group_members(pgid: int) -> "list[int]":
    """The pids still running (not zombies) whose process group is ``pgid``. Read-only."""
    members = []
    for entry in Path("/proc").iterdir():
        if entry.name.isdigit():
            info = proc_stat(int(entry.name))
            if info is not None and info[2] == pgid and info[0] not in ("Z", "X"):
                members.append(int(entry.name))
    return sorted(members)


def kill_group(pgid: int) -> None:
    """SIGKILL the process group ``pgid``, then wait (bounded) until none of its members runs.

    For a launcher started with ``start_new_session=True``: its pid names the group it leads, and
    every process it starts without ``setsid`` stays in that group after its parent dies -- the
    reparented stub children ``force_kill`` cannot follow (juniper-ml#2947). Two properties make it
    exact. ``os.killpg`` delivers to that group's members and to nothing else, and Linux keeps a
    group's id reserved while any member lives, so the id cannot name another group until this one
    is gone (and pids are handed out in sequence, so it is not reused seconds later either).

    The kill is the one ``os.killpg`` call: the member scan only decides when to stop waiting, so no
    mistake in it can widen what is killed. A ``pgid`` that ``group_kill_refusal`` names raises
    ``ValueError`` before anything is signaled. A group already gone is a no-op.
    """
    reason = group_kill_refusal(pgid)
    if reason is not None:
        raise ValueError(f"kill_group refuses {pgid!r}: {reason}")
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        return
    for _ in range(40):
        if not group_members(pgid):
            return
        time.sleep(0.05)
