#!/usr/bin/env python3
"""Round-2 lane b: a stand-in for ``$PY $H <subcommand> ...`` used to drive the UNMODIFIED
util/ad-hoc/2026-12-02_lmu_equities_rerun_late_evidence.bash quickly. It writes the committed evidence back out
(so every comparison would pass) EXCEPT null_reference_ticker_dev.json, which gets one extra trailing newline -- a
deliberate difference. The question: does the script exit non-zero, as its header says ("Exits 1 on the first
difference")?

argv: [harness_path, subcommand, ...options]. Run from the worktree root (the script's relative paths need it).
"""
from __future__ import annotations

import gzip
import shutil
import sys

R = "reports/2026-12-01_lmu-equities-skill-study"


def opt(name: str) -> str:
    return sys.argv[sys.argv.index(name) + 1]


def main() -> int:
    cmd = sys.argv[2]
    out = opt("--out")
    confirm = "confirmation" in opt("--registry")
    if cmd == "sweep":
        src = f"{R}/results/g10_posthoc_{'confirm' if confirm else 'dev'}.jsonl.gz"
        with gzip.open(src, "rt") as fh, open(out, "a") as dst:
            dst.write(fh.read())
    elif cmd == "null":
        src = f"{R}/results/null_reference_ticker_{'confirm' if confirm else 'dev'}.json"
        shutil.copyfile(src, out)
        if not confirm:
            with open(out, "a") as fh:
                fh.write("\n")  # the deliberate difference
    elif cmd == "dm-lags":
        if confirm:
            open(out, "a").close()
        else:
            shutil.copyfile(f"{R}/validation/dm_lags.jsonl", out)
    else:
        print(f"fake harness: unexpected subcommand {cmd}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
