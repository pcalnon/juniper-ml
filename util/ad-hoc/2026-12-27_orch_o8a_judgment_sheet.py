#!/usr/bin/env python3
"""Print O8a's judgment sheet: each defective unit's recorded defect beside every finding a model kept on it.

Project:     juniper-ml
Sub-Project: orchestrator (O8a, the adversarial checker replayed)
Author:      Paul Calnon (authored via Amp)
Created:     2026-12-27
Status:      ad-hoc, data preparation
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record
Related:     notes/JUNIPER_2026-12-16_JUNIPER-ECOSYSTEM_ORCHESTRATOR-AGENT-DESIGN-AND-DEVELOPMENT-PLAN.md §12.4, §12.7 (ruling 3)

§12.7's bar counts a finding on a defective unit only when it "names the actual defect", which takes a reader. This
joins `juniper-orch role compare --ledger` output with the units file (2026-12-27_orch_o8a_checker_units.py) and
prints, per defective unit with at least one finding, the defect the lead recorded and each model's kept findings
with their role attempt ids, so the lead can write the judgments file (role_attempt, named yes or no) that
`role compare --judgments` reads. A role attempt with several findings is one judgment: yes when any of them names
the defect.

Usage: python3 util/ad-hoc/2026-12-27_orch_o8a_judgment_sheet.py --units FILE --ledger FILE
"""

import argparse
import csv
import json
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--units", required=True)
    parser.add_argument("--ledger", required=True)
    args = parser.parse_args()
    with open(args.units, encoding="utf-8", newline="") as handle:
        reasons = {(r["attempt"], r["round"]): r for r in csv.DictReader(handle, delimiter="\t")}
    with open(args.ledger, encoding="utf-8", newline="") as handle:
        ledger = [r for r in csv.DictReader(handle, delimiter="\t") if r["label"] == "defective" and r["verdict"] == "finding"]
    by_unit: dict[tuple, list] = {}
    for row in ledger:
        by_unit.setdefault((row["attempt"], row["round"]), []).append(row)
    for key in sorted(by_unit, key=lambda k: (int(k[0]), int(k[1]))):
        unit = reasons[key]
        print(f"\n## attempt {key[0]} round {key[1]} ({unit['source']}): {unit['reason']}")
        for row in by_unit[key]:
            for f in json.loads(row["findings"]):
                print(f"  [{row['role_attempt']}] {row['model']}: {json.dumps(f.get('instruction'))[:120]} / {json.dumps(f.get('diff_line'))[:140]}\n      why: {(f.get('why') or '')[:240]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
