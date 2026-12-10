# Archived 2026-11-09: Phase 16 review, round 33, The orchestrator of round 33 (its report and lane archives with their excludes, the excluded files compared by blob and by bytes, the G5 fixes with their reverse check, the primaries' reflogs and pull-actor probes, the open PRs' paths and #2360's conflicts with main, its tools moved one round on, its fork's re-derivation of round 33's findings, its citation sweep, its building of the round-33 pass and banner, and the gate script's hand archive) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r33_fill_json.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 33 (orchestrator): run ``r33_fill_facts.py`` with the values of one JSON file as its ``KEY=value``
arguments, and ``r33_banners.py`` too if ``--banner`` names the keys it takes, so that no fill is run by an inline
``python3 -B -c`` (round 32's were: Lane 16P-R33A's MINOR 1). The record's template is first assembled from its two
parts (``orch/r33_record_part{1,2}.txt`` into ``orch/r33_record_src_tmpl.txt``), as round 32's was by ``cat``, so that
the fill always reads the parts as they stand. Written new by the session that writes round 33's pass. Usage, from
the juniper-ml worktree root:
    python3 -B tmp/phase16-round33/o/r33_fill_json.py <values.json> [--banner KEY,KEY,...] [--banner-check]
"""

import json
import subprocess  # nosec B404 - runs the round's own fill and banner tools with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round33/o")
ORCH = Path("tmp/phase16-round33/orch")


def main():
    values = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    args = sys.argv[2:]
    banner_keys = []
    if "--banner" in args:
        banner_keys = args[args.index("--banner") + 1].split(",")
    parts = [(ORCH / f"r33_record_part{n}.txt").read_text(encoding="utf-8") for n in (1, 2)]
    (ORCH / "r33_record_src_tmpl.txt").write_text("".join(parts), encoding="utf-8")
    # Every key, the banner's among them (each also occurs in the record), goes to the fill, which refuses a key
    # that occurs in neither template.
    r = subprocess.run([sys.executable, "-B", str(O / "r33_fill_facts.py"), *[f"{k}={v}" for k, v in values.items()]], check=False)  # nosec B603 - fixed argv
    if r.returncode:
        sys.exit(r.returncode)
    if banner_keys:
        argv = [sys.executable, "-B", str(O / "r33_banners.py"), *[f"{k}={values[k]}" for k in banner_keys]]
        if "--banner-check" in args:
            argv.insert(3, "--check")
        r = subprocess.run(argv, check=False)  # nosec B603 - fixed argv
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
