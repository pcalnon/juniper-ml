# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_fill_json.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 34 (orchestrator): run ``r34_fill_facts.py`` with the values of one JSON file as its ``KEY=value``
arguments, and ``r34_banners.py`` too if ``--banner`` names the keys it takes, so that no fill is run by an inline
``python3 -B -c`` (round 32's were: Lane 16P-R33A's MINOR 1). The record's template is first assembled from its two
parts (``orch/r34_record_part{1,2}.txt`` into ``orch/r34_record_src_tmpl.txt``), as round 32's was by ``cat``, so that
the fill always reads the parts as they stand. Written new by the session that wrote round 33's pass; its round
words moved to round 34. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_fill_json.py <values.json> [--banner KEY,KEY,...] [--banner-check]
"""

import json
import subprocess  # nosec B404 - runs the round's own fill and banner tools with fixed argv
import sys
from pathlib import Path

O = Path("tmp/phase16-round34/o")
ORCH = Path("tmp/phase16-round34/orch")


def main():
    values = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    args = sys.argv[2:]
    banner_keys = []
    if "--banner" in args:
        banner_keys = args[args.index("--banner") + 1].split(",")
    parts = [(ORCH / f"r34_record_part{n}.txt").read_text(encoding="utf-8") for n in (1, 2)]
    (ORCH / "r34_record_src_tmpl.txt").write_text("".join(parts), encoding="utf-8")
    # Every key, the banner's among them (each also occurs in the record), goes to the fill, which refuses a key
    # that occurs in neither template.
    r = subprocess.run([sys.executable, "-B", str(O / "r34_fill_facts.py"), *[f"{k}={v}" for k, v in values.items()]], check=False)  # nosec B603 - fixed argv
    if r.returncode:
        sys.exit(r.returncode)
    if banner_keys:
        argv = [sys.executable, "-B", str(O / "r34_banners.py"), *[f"{k}={values[k]}" for k in banner_keys]]
        if "--banner-check" in args:
            argv.insert(3, "--check")
        r = subprocess.run(argv, check=False)  # nosec B603 - fixed argv
        sys.exit(r.returncode)


if __name__ == "__main__":
    main()
