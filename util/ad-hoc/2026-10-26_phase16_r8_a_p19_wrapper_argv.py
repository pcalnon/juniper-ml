#!/usr/bin/env python3
# Archived 2026-10-26: Phase 16 review, round 8, Lane 16P-R8A (replay and re-derivation of round 7's pass, records, probes and gate helpers) (lane 'a').
# Its own probe, copied from the lane's scratch path 'p19_wrapper_argv.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R8A probe 19: the archived archive wrapper against round 7's scratch wrapper, by the argv each hands to
subprocess.run and the output path each would write, in dry-run and --real modes.

Both run with subprocess.run and pathlib.Path.write_text STUBBED: nothing is executed, nothing is written (round 7's
scratch wrapper would otherwise write into round 7's scratchpad). Round 7's wrapper is read as text and exec'd.

usage: p19_wrapper_argv.py <round-7 scratch wrapper> <archived wrapper>
"""

import importlib.util
import pathlib
import subprocess  # nosec B404 - stubbed below, never called for real
import sys

R7 = "/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/1bb096b9-4c2f-4b8b-b51c-06c3dad5e03f/scratchpad"
LABEL_A = "Lane 16P-R7A (replay and re-derivation of round 6's pass, records and probes)"
LABEL_B = "Lane 16P-R7B (adversarial on round 6's changes: the reaper rule, the trio, the holders and the landing)"
EXCL = ["a=replay/*", "a=before/*", "a=after/*", "a=ext/*", "a=frozen_probes/*", "a=rebuild_prefix/*", "a=triage/*", "a=pass_r6.py",
        "b=out/*", "b=mdlint/*", "b=gl/*"]

captured = {"argv": None, "writes": []}


def fake_run(cmd, *args, **kwargs):
    captured["argv"] = list(cmd)
    return subprocess.CompletedProcess(cmd, 0, stdout="TOTAL stub\n", stderr="")


def fake_write_text(self, data, *args, **kwargs):
    captured["writes"].append(str(self))
    return len(data)


def run_scratch(path, real):
    captured.update(argv=None, writes=[])
    sys.argv = [path] + (["--real"] if real else [])
    src = pathlib.Path(path).read_text(encoding="utf-8")
    exec(compile(src, path, "exec"), {"__name__": "__main__"})  # nosec B102 - stubs in place; reads, never writes
    return captured["argv"], captured["writes"]


def run_archived(path, real):
    captured.update(argv=None, writes=[])
    spec = importlib.util.spec_from_file_location("p16wrapper", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["p16wrapper"] = mod
    spec.loader.exec_module(mod)
    sys.argv = [path, "--scratch", R7, "--round", "7", "--date", "2026-10-26",
                "--lane", f"a=lane16PR7A={LABEL_A}", "--lane", f"b=lane16PR7B={LABEL_B}"]
    for e in EXCL:
        sys.argv += ["--exclude", e]
    if real:
        sys.argv.append("--real")
    mod.main()
    return captured["argv"], captured["writes"]


def main():
    subprocess.run = fake_run
    pathlib.Path.write_text = fake_write_text
    scratch, archived = sys.argv[1], sys.argv[2]
    for real in (False, True):
        a1, w1 = run_scratch(scratch, real)
        a2, w2 = run_archived(archived, real)
        print(f"real={real}: argv equal={a1 == a2} (len {len(a1)} vs {len(a2)}); output path equal={w1 == w2} {w2}")
        if a1 != a2:
            for i, (x, y) in enumerate(zip(a1, a2)):
                if x != y:
                    print(f"   first difference at argv[{i}]: {x!r} vs {y!r}")
                    break
        print(f"   --blobs given: {a2.count('--blobs')}; --exclude given: {a2.count('--exclude')}; ends with --dry-run: {a2[-1] == '--dry-run'}")


if __name__ == "__main__":
    sys.exit(main())
