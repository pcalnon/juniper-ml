"""
Record what juniper_logging.default_mode() returns in the context this process was started in.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-30
Status: ad-hoc — investigation
Retire when: RETAINED — ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-26_JUNIPER-ECOSYSTEM_LOGGING-IMPLEMENTATION-PLAN.md §1.2 (ruling C3 narrowed, 2026-12-30)

Appends one JSON line to OUT: the label, the juniper_logging file imported, whether INVOCATION_ID is set,
JOURNAL_STREAM, the device:inode of this process's stdout and stderr, and default_mode()'s answer. Run it once per
context, with the interpreter whose juniper-logging is under test:

    PY=<venv>/bin/python; P=$PWD/util/ad-hoc/2026-12-30_logging_default_mode_context_probe.py; OUT=$PWD/tmp/default_mode_probe.jsonl
    $PY $P "this shell" $OUT
    $PY $P "stdout and stderr redirected to a file" $OUT > tmp/probe.out 2>&1
    env -u INVOCATION_ID -u JOURNAL_STREAM $PY $P "both variables unset" $OUT
    systemd-run --user --wait -q --collect $PY $P "user service, output to the journal" $OUT
    systemd-run --user --wait -q --collect -p StandardOutput=append:$PWD/tmp/unit.out -p StandardError=append:$PWD/tmp/unit.out $PY $P "user service, output appended to a file" $OUT
    systemd-run --user --wait -q --collect -p StandardOutput=append:$PWD/tmp/unit.out -p StandardError=journal $PY $P "user service, stderr to the journal" $OUT

OUT belongs under the repo's tmp/, never a system temp directory.
"""

from __future__ import annotations

import json
import os
import sys

import juniper_logging


def _device_inode(fd: int) -> str:
    try:
        status = os.fstat(fd)
    except OSError as error:
        return f"error: {error}"
    return f"{status.st_dev}:{status.st_ino}"


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(f"usage: {argv[0]} LABEL OUT", file=sys.stderr)
        return 2
    row = {
        "where": argv[1],
        "juniper_logging": f"{juniper_logging.__version__} {juniper_logging.__file__}",
        "INVOCATION_ID": bool(os.environ.get("INVOCATION_ID")),
        "JOURNAL_STREAM": os.environ.get("JOURNAL_STREAM", ""),
        "stdout": _device_inode(1),
        "stderr": _device_inode(2),
        "default_mode": juniper_logging.default_mode(),
    }
    with open(argv[2], "a", encoding="utf-8") as out:
        out.write(json.dumps(row) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
