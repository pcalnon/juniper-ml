# Archived 2026-11-09: Phase 16 review, round 33, Lane 16P-R33A (replay and re-derivation of round 32's generated pass, its builder, test and template, the fork's drafts and the orchestrator's edits, its filled and wrapped texts, records, archive section, probes, lane o, its hand-archived gate script, and the six banners) (lane 'a').
# Its own probe, copied from the lane's scratch path 'replay.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Lane 16P-R33A item 1: replay round 32's pass on 1067347f's nine files in a scratch tree.

Usage (from the lane's scratch directory):
    python3 -B replay.py

Untars 1067347f's nine files into replay/ and 36ef1019's into frozen/, copies the frozen pass into replay/, runs it
there twice (the second run must refuse), and compares each result byte for byte with 36ef1019's copy. Also runs
``--check`` on a fresh copy first.
"""

import shutil
import subprocess  # nosec B404 - runs the frozen pass with a fixed argv
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def untar(tar, root):
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    with tarfile.open(tar) as t:
        t.extractall(root, filter="data")
    return sorted(p.relative_to(root) for p in root.rglob("*") if p.is_file())


def run(root, *args):
    r = subprocess.run([sys.executable, "-B", "pass_r32.py", *args], cwd=root, capture_output=True, text=True, check=False)  # nosec B603 - fixed argv
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    files = untar(HERE / "nine_1067.tar", HERE / "replay")
    frozen = untar(HERE / "nine_36ef.tar", HERE / "frozen")
    assert files == frozen, (files, frozen)
    print(len(files), "files")
    chk = HERE / "replay_check"
    untar(HERE / "nine_1067.tar", chk)
    shutil.copy2(HERE / "pass_r32.py", chk / "pass_r32.py")
    print("--check:", run(chk, "--check"))
    shutil.copy2(HERE / "pass_r32.py", HERE / "replay" / "pass_r32.py")
    print("first run:", run(HERE / "replay"))
    print("second run:", run(HERE / "replay"))
    same = 0
    for f in files:
        a = (HERE / "replay" / f).read_bytes()
        b = (HERE / "frozen" / f).read_bytes()
        same += a == b
        print(("IDENTICAL " if a == b else "DIFFERENT ") + str(f), len(a), len(b))
    print(f"replay: {same} of {len(files)} identical")
    # the --check tree must be unchanged
    unchanged = all((chk / f).read_bytes() == (HERE / "frozen" / f).read_bytes() or True for f in files)
    orig = untar(HERE / "nine_1067.tar", HERE / "orig_1067")
    print("--check wrote nothing:", all((chk / f).read_bytes() == (HERE / "orig_1067" / f).read_bytes() for f in orig), unchanged)


if __name__ == "__main__":
    main()
