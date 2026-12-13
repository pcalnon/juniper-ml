#!/usr/bin/env python3
"""Session 9: install the reviewed pre-registration v1.5 in the worktree (uncommitted), freezing v1.4 and the DRAFT.

Steps, each checked: the live file must be v1.4 (03cfac65...); v1.4 is copied to validation/frozen/prereg_v1_4.md; the
DRAFT the fidelity review read is copied to validation/frozen/prereg_v1_5_draft.md; the reviewed v1.5 replaces the live
file; the sidecar preregistration_phase1.sha256 is rewritten in its own format ("<sha256>  preregistration_phase1.md").
Refuses if any target already exists with other bytes. Usage (from the checkout root):
    python3 -B tmp/reeval/s9/install_v15.py REVIEWED_V15 DRAFT [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
LIVE = R / "preregistration_phase1.md"
SIDECAR = R / "preregistration_phase1.sha256"
FROZEN_V14 = R / "validation" / "frozen" / "prereg_v1_4.md"
FROZEN_DRAFT = R / "validation" / "frozen" / "prereg_v1_5_draft.md"
V14 = "03cfac6505d317ad080b85c3726694509e43f56f7d5bafd4e8f21ff0239414ed"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def put(path: Path, data: bytes, dry: bool) -> None:
    if path.exists() and path.read_bytes() != data:
        sys.exit(f"{path.relative_to(ROOT)} exists with other bytes: refusing")
    print(f"write {path.relative_to(ROOT)} sha256 {sha(data)}")
    if not dry:
        path.write_bytes(data)


def main() -> int:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v15 = Path(sys.argv[1]).read_bytes()
    draft = Path(sys.argv[2]).read_bytes()
    dry = "--dry-run" in sys.argv[3:]
    live = LIVE.read_bytes()
    if sha(live) == sha(v15):
        print("the live file is already the reviewed v1.5")
    elif sha(live) != V14:
        sys.exit(f"the live file is {sha(live)}, neither v1.4 nor the reviewed v1.5: refusing")
    else:
        put(FROZEN_V14, live, dry)
    put(FROZEN_DRAFT, draft, dry)
    if sha(live) != sha(v15):
        print(f"write {LIVE.relative_to(ROOT)} sha256 {sha(v15)}")
        if not dry:
            LIVE.write_bytes(v15)
    side = f"{sha(v15)}  preregistration_phase1.md\n".encode("utf-8")
    old_side = SIDECAR.read_bytes()
    if old_side not in (f"{V14}  preregistration_phase1.md\n".encode("utf-8"), side):
        sys.exit(f"the sidecar holds {old_side!r}: refusing")
    print(f"write {SIDECAR.relative_to(ROOT)}: {side.decode().strip()}")
    if not dry:
        SIDECAR.write_bytes(side)
    print(f"v1.5 sha256 {sha(v15)}; v1.4 frozen {sha(FROZEN_V14.read_bytes()) if FROZEN_V14.exists() else '(dry run)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
