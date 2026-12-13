#!/usr/bin/env python3
"""Session 8: install the reviewed pre-registration v1.4 in the worktree (uncommitted), freezing v1.3 and the DRAFT.

Steps, each checked: the live file must be v1.3 (05304d7e...); v1.3 is copied to validation/frozen/prereg_v1_3.md; the
DRAFT the fidelity review read is copied to validation/frozen/prereg_v1_4_draft.md; the reviewed v1.4 replaces the live
file; the sidecar preregistration_phase1.sha256 is rewritten in its own format ("<sha256>  preregistration_phase1.md").
Refuses if any target already exists with other bytes. Usage (from the checkout root):
    python3 -B tmp/reeval/s8/install_v14.py REVIEWED_V14 DRAFT [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
LIVE = R / "preregistration_phase1.md"
SIDECAR = R / "preregistration_phase1.sha256"
FROZEN_V13 = R / "validation" / "frozen" / "prereg_v1_3.md"
FROZEN_DRAFT = R / "validation" / "frozen" / "prereg_v1_4_draft.md"
V13 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"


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
    v14 = Path(sys.argv[1]).read_bytes()
    draft = Path(sys.argv[2]).read_bytes()
    dry = "--dry-run" in sys.argv[3:]
    live = LIVE.read_bytes()
    if sha(live) == sha(v14):
        print("the live file is already the reviewed v1.4")
    elif sha(live) != V13:
        sys.exit(f"the live file is {sha(live)}, neither v1.3 nor the reviewed v1.4: refusing")
    else:
        put(FROZEN_V13, live, dry)
    put(FROZEN_DRAFT, draft, dry)
    if sha(live) != sha(v14):
        print(f"write {LIVE.relative_to(ROOT)} sha256 {sha(v14)}")
        if not dry:
            LIVE.write_bytes(v14)
    side = f"{sha(v14)}  preregistration_phase1.md\n".encode("utf-8")
    old_side = SIDECAR.read_bytes()
    if old_side not in (f"{V13}  preregistration_phase1.md\n".encode("utf-8"), side):
        sys.exit(f"the sidecar holds {old_side!r}: refusing")
    print(f"write {SIDECAR.relative_to(ROOT)}: {side.decode().strip()}")
    if not dry:
        SIDECAR.write_bytes(side)
    print(f"v1.4 sha256 {sha(v14)}; v1.3 frozen {sha(FROZEN_V13.read_bytes()) if FROZEN_V13.exists() else '(dry run)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
