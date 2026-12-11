#!/usr/bin/env python3
"""Session 7: install the reviewed pre-registration v1.3 in the worktree (uncommitted), freezing v1.2 and the DRAFT.

Steps, each checked: the live file must be v1.2 (0058f770...); v1.2 is copied to validation/frozen/prereg_v1_2.md; the
DRAFT the fidelity review read is copied to validation/frozen/prereg_v1_3_draft.md; the reviewed v1.3 replaces the live
file; the sidecar preregistration_phase1.sha256 is rewritten in its own format ("<sha256>  preregistration_phase1.md").
Refuses if any target already exists with other bytes. Usage (from the checkout root):
    python3 -B tmp/reeval/s7/install_v13.py REVIEWED_V13 DRAFT [--dry-run]
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path.cwd()
R = ROOT / "reports" / "2026-12-03_lmu-skill-reevaluation"
LIVE = R / "preregistration_phase1.md"
SIDECAR = R / "preregistration_phase1.sha256"
FROZEN_V12 = R / "validation" / "frozen" / "prereg_v1_2.md"
FROZEN_DRAFT = R / "validation" / "frozen" / "prereg_v1_3_draft.md"
V12 = "0058f7707d827d9c2897017e100d0f00a71f18707eb19877bc15fc1926800fb7"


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
    v13 = Path(sys.argv[1]).read_bytes()
    draft = Path(sys.argv[2]).read_bytes()
    dry = "--dry-run" in sys.argv[3:]
    live = LIVE.read_bytes()
    if sha(live) == sha(v13):
        print("the live file is already the reviewed v1.3")
    elif sha(live) != V12:
        sys.exit(f"the live file is {sha(live)}, neither v1.2 nor the reviewed v1.3: refusing")
    else:
        put(FROZEN_V12, live, dry)
    put(FROZEN_DRAFT, draft, dry)
    if sha(live) != sha(v13):
        print(f"write {LIVE.relative_to(ROOT)} sha256 {sha(v13)}")
        if not dry:
            LIVE.write_bytes(v13)
    side = f"{sha(v13)}  preregistration_phase1.md\n".encode("utf-8")
    old_side = SIDECAR.read_bytes()
    if old_side not in (f"{V12}  preregistration_phase1.md\n".encode("utf-8"), side):
        sys.exit(f"the sidecar holds {old_side!r}: refusing")
    print(f"write {SIDECAR.relative_to(ROOT)}: {side.decode().strip()}")
    if not dry:
        SIDECAR.write_bytes(side)
    print(f"v1.3 sha256 {sha(v13)}; v1.2 frozen {sha(FROZEN_V12.read_bytes()) if FROZEN_V12.exists() else '(dry run)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
