#!/usr/bin/env python3
"""
Restart duplicati.service once an operation has finished, and only while the server is idle.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-31
Status: ad-hoc — wip (until Duplicati 2.4.2 is stable: it releases a finished operation's memory itself)
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/systemd/yamaguchi-idle-restart.{service,timer}; util/ad-hoc/yamaguchi_idle_restart_deploy.bash;
         https://github.com/duplicati/duplicati/pull/8035

WHY
    Duplicati 2.4.0.0 keeps the memory of a finished operation until the next one. On 2026-12-31 the server had
    been idle for four hours and still held 8.4 GB in swap; a restart gave it back.

WHAT MUST HOLD, all of it, or nothing is restarted
    - duplicati.service is active;
    - some job's log has an entry newer than the service's start, so each start is followed by at most one restart
      per finished operation, and a server that has done nothing since its start is left alone;
    - ProgramState is Running: a pause is the startup delay or an operator's, and neither is ours to end;
    - no task is active and none is queued;
    - no scheduled run is due within MIN_LEAD (the server holds runs back for 30 minutes after a start).
    The server state is read before the job logs, because reading a log takes the job database's lock (and answers
    400 while a backup holds it), and again last, immediately before the restart. An answer that is missing or has an
    unexpected shape is never read as idle.

    A run started by hand in the instant between the last read and the restart would be interrupted; the API offers no
    way to claim the server.

EXIT STATUS
    0  restarted, or a condition above does not hold (the line printed says which). A server that does not answer
       is in this group: it stops answering under the load of a backup, and yamaguchi_watchdog.py already alerts
       on one that is down.
    1  the state could not be judged (refused credential, HTTP error, unexpected answer), or the restart failed

    python3 util/ad-hoc/yamaguchi_idle_restart.py --check     # print the decision, restart nothing
"""

import argparse
import datetime as dt
import os
import subprocess
import sys
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yamaguchi_server_api as api  # noqa: E402 -- sibling module; path fixed one line above

SERVICE = "duplicati.service"
MIN_LEAD = dt.timedelta(minutes=60)


class Refused(Exception):
    """A condition for the restart does not hold."""


class Undetermined(Exception):
    """The server's answer cannot be judged."""


def service_properties():
    names = ("ActiveState", "ActiveEnterTimestamp", "MemoryCurrent", "MemorySwapCurrent")
    out = subprocess.run(["systemctl", "show", SERVICE, "--timestamp=unix", *(f"--property={n}" for n in names)], check=True, capture_output=True, text=True).stdout
    return dict(line.split("=", 1) for line in out.splitlines())


def memory(props):
    def gib(name):
        value = props.get(name, "")
        return f"{int(value) / 2**30:.1f} GiB" if value.isdigit() else "unknown"

    return f"{gib('MemoryCurrent')} in RAM, {gib('MemorySwapCurrent')} in swap"


def get(path, token, kind):
    status, body = api.req("GET", path, token)
    if status != 200 or not isinstance(body, kind):
        raise Undetermined(f"GET {path} answered {status} with a {type(body).__name__}")
    return body


def newest_log_time(token):
    """Epoch seconds of the newest log entry of any job; 0 when no job has one."""
    newest = 0
    for item in get("/api/v1/backups", token, list):
        backup_id = item["Backup"]["ID"]
        # Newest first. An entry's Timestamp is when its operation ended.
        for entry in get(f"/api/v1/backup/{backup_id}/log?pagesize=1", token, list):
            newest = max(newest, entry["Timestamp"])
    return newest


def require_idle(token):
    """Raise unless the server's state proves that nothing runs, waits, or is due soon."""
    state = get("/api/v1/serverstate", token, dict)
    now = dt.datetime.now(dt.timezone.utc)
    # Indexed, not .get(): a key this server does not send must not read as "no task".
    program, active, queue, schedule = (state[k] for k in ("ProgramState", "ActiveTask", "SchedulerQueueIds", "ProposedSchedule"))
    if active is not None:
        raise Refused(f"a task is running ({active})")
    if not isinstance(queue, list) or not isinstance(schedule, list):
        raise Undetermined(f"SchedulerQueueIds={queue!r}, ProposedSchedule={schedule!r}")
    if queue:
        raise Refused(f"a task is queued ({queue})")
    if program != "Running":
        raise Refused(f"the server is {program}, not Running")
    for item in schedule:
        due = dt.datetime.fromisoformat(item["Item2"])
        if due - now < MIN_LEAD:
            raise Refused(f"backup {item['Item1']} is due at {due.isoformat()}, less than {MIN_LEAD} away")


def require_restartable(props):
    if props["ActiveState"] != "active":
        raise Refused(f"{SERVICE} is {props['ActiveState']}")
    started = int(props["ActiveEnterTimestamp"].removeprefix("@"))
    token = api.login()
    require_idle(token)
    if newest_log_time(token) <= started:
        raise Refused("no operation has finished since the service started")
    require_idle(token)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Restart duplicati.service if an operation has finished and the server is idle.")
    ap.add_argument("--check", action="store_true", help="print the decision and restart nothing")
    args = ap.parse_args(argv)
    props = service_properties()
    try:
        require_restartable(props)
    except Refused as exc:
        print(f"not restarting: {exc}")
        return 0
    except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
        print(f"not restarting: the server did not answer ({exc})")
        return 0
    except (Undetermined, KeyError, TypeError, ValueError) as exc:
        print(f"not restarting: cannot judge the server's state: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    if args.check:
        print(f"would restart: idle after a finished operation, holding {memory(props)}")
        return 0
    print(f"restarting: idle after a finished operation, holding {memory(props)}", flush=True)
    # try-restart: a service stopped by the operator in the meantime stays stopped.
    subprocess.run(["systemctl", "try-restart", SERVICE], check=True)
    print(f"restarted: now holding {memory(service_properties())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
