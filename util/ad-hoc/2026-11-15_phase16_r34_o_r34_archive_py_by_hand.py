# Archived 2026-11-15: Phase 16 review, round 34, The orchestrators of round 34 (the first launch's briefs; the pre-launch pass, its fork's probes, builder, banner and test, #2360's regression runner and the G-TMP count; the relaunch's brief builders; the archive of the reports and probes, their excludes compared by blob and by bytes, the CodeQL and G5 fixes; the pass's tools moved one round on with the builder test's T6, its fork's re-derivation and sweep, and the pass's build and banners) (lane 'o').
# Its own probe, copied from the lane's scratch path 'r34_archive_py_by_hand.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Round 29 (orchestrator): archive by hand one ``.py`` script that a lane-``o`` archive missed (Lane 16P-R29A's MINOR
3: round 28's one-off ``orch/r28_main_3_edits.py``, run after round 28's lane-``o`` archive and outside ``o/``). It
writes the archiver's own three header lines, built by its ``header()`` with the given date, round and label, the third
line naming the hand copy and the round that made it, then the script's body unchanged. It refuses to overwrite a file,
checks that the body below the header equals the source's, and prints both sha256s. ``r34_archive_bash.py``'s method
for a ``.py`` file, which has no shebang to keep. Usage, from the juniper-ml worktree root:
    python3 -B tmp/phase16-round34/o/r34_archive_py_by_hand.py <source .py> <target> <date> <round> <label file> <by round>
"""

import hashlib
import importlib.util
import sys
from pathlib import Path

ARCHIVER = Path("util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py")


def main():
    src, target, date, round_no, label_file, by_round = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5]), sys.argv[6]
    if target.exists():
        sys.exit(f"refusing to overwrite {target}")
    label = label_file.read_text(encoding="utf-8").strip()
    spec = importlib.util.spec_from_file_location("archiver", ARCHIVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    body = src.read_text(encoding="utf-8")
    head = mod.header(date, round_no, "o", label, src.name).split("\n")[:3]
    head[2] = (
        f"# Paths and ports inside are the lane's own. Archived by hand in round {by_round} with the header of "
        f"util/ad-hoc/{ARCHIVER.name}, after round {round_no}'s lane-o archive had run."
    )
    target.write_text("\n".join(head) + "\n" + body, encoding="utf-8")
    back = target.read_text(encoding="utf-8").split("\n", 3)[-1]
    if back != body:
        sys.exit("the body below the header differs from the source's")
    lens = [len(h) for h in head]
    print(f"{src} -> {target}: 3 header lines {lens}; body sha256 {hashlib.sha256(body.encode()).hexdigest()[:16]} (source's), {hashlib.sha256(back.encode()).hexdigest()[:16]} (archived)")


if __name__ == "__main__":
    main()
