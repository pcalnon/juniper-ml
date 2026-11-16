# Archived 2026-11-16: Phase 16 review, round 36, Lane 16P-R36A (replay and re-derivation, on b35c3e5e, of round 36's pre-launch pass, its replay, builder check, values, four gate runs, the slip's and the clause's evidence, record and figures, then of round 35's pass, its replay, the tools fork's move, the three forks and the edits after them, values, five gate runs and the size prediction, build, windows, records, lane o's archive, banners and figures) (lane 'a').
# Its own probe, copied from the lane's scratch path 'f1/s/g5_scope.py'; content unchanged below this header.
# Paths and ports inside are the lane's own. Archived by util/ad-hoc/2026-10-24_archive_phase16_lane_probes.py.
"""Fork F1 probe: G5's whole scope on a scratch tree, by the checker's own rule, without git.

Usage: python3 -B g5_scope.py <ls-tree -r output> <tree root> <baseline json>
Scope: tracked paths whose first component is util, scripts or .github, ending .bash/.sh/.py/.yml, not symlinks
(mode 120000). A literal line holds the needle and not the pragma. Prints the file count, literal-line count, files
over their baseline and files under it (counts only). The needle is built by concatenation and never printed.
Writes nothing.
"""

import json
import sys
from pathlib import Path

NEEDLE = ("/" + "home" + "/" + "pcal" + "non").encode()
PRAGMA = b"home-path-literal: allow"
DIRS = ("util", "scripts", ".github")
SUFS = (".bash", ".sh", ".py", ".yml")


def main():
    rows = [ln.split("\t", 1) for ln in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()]
    root = Path(sys.argv[2])
    base = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
    if isinstance(base, dict) and "files" in base and isinstance(base["files"], dict):
        base = base["files"]
    scope, lines, over, under, holding = 0, 0, [], 0, 0
    for meta, path in rows:
        mode = meta.split()[0]
        parts = path.split("/")
        if mode == "120000" or len(parts) < 2 or parts[0] not in DIRS or not path.endswith(SUFS):
            continue
        scope += 1
        data = (root / path).read_bytes()
        n = sum(1 for raw in data.split(b"\n") if NEEDLE in raw and PRAGMA not in raw)
        lines += n
        holding += n > 0
        allowed = int(base.get(path, 0))
        if n > allowed:
            over.append((path, n, allowed))
        elif n < allowed:
            under += 1
    print(f"scope {scope} files, {lines} literal lines in {holding} files; over baseline {len(over)}; under {under}")
    for o in over:
        print("OVER", o)
    print(f"baseline entries {len(base)}, baseline sum {sum(int(v) for v in base.values())}")


if __name__ == "__main__":
    main()
