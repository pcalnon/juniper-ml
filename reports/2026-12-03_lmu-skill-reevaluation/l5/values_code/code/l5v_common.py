#!/usr/bin/env python3
"""
Shared constants, the open-point option registry (no defaults), refusals, the V3 cell enumeration and I/O helpers for
line L5's values computation; holds NO value arithmetic, so that paths A and B share nothing that computes a value.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-13
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L5 values preparation, lane L5VP; brought to
        draft v0.3 rev4 and rulings L5V-Q1 to Q11 by lane L5VC, 2026-12-21; re-pinned to rev5 the same day; brought to
        draft v0.3 rev6 (candidate) and rulings L5V-Q12 and L5V-Q13 by lane L5VC6, 2026-12-22; re-pinned to draft v0.3 rev7
        as landed by lane L5VC6B, round 6, 2026-12-24; re-pinned to draft v0.3 rev8 as landed and answers_l5v 11da3044...,
        round 11, 2026-12-26)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: tmp/reeval/l5/values_code_rev6b/DESIGN.md (the design of record); tmp/reeval/l5/values_code_rev6/REPIN_DONE_REV6.txt;
         tmp/reeval/l5/values_code_rev6b/REPIN_DONE_REV7.txt (round 6's re-pin to rev7);
         tmp/reeval/l5/values_code_rev6b/REPIN_DONE_REV8.txt (round 11's re-pin to rev8);
         tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md; tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt; pinned to rev8 as landed (lane L5VC6B round 11, 2026-12-26; the section numbers above are rev8's, unchanged from rev7's); rev7 as landed (tmp/reeval/s14/*_rev7.*) and rev6 as landed (tmp/reeval/s13/) superseded (l5v_common.py DRAFT, VALUES_SPEC);
         tmp/reeval/l5/values_code_rev6b/TOLERANCES.json; tmp/reeval/l5/prereg_v0_3_rev/REPIN_LIST_rev3.txt (the work order R1 to R18);
         reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt (rulings L5V-Q1 to Q13 and L5V-Q15 to Q17)

When the values lane installs this module it becomes util/ad-hoc/<its date>_lmu_reeval_l5_values_common.py; nothing
here depends on where it lives: the checkout root is found by walking up to the directory holding AGENTS.md and util/.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
from pathlib import Path
from typing import Any


def find_repo(start: Path | None = None) -> Path:
    """The checkout root: the nearest ancestor holding both AGENTS.md and util/ad-hoc/."""
    here = (start or Path(__file__)).resolve()
    for parent in (here, *here.parents):
        if (parent / "AGENTS.md").is_file() and (parent / "util" / "ad-hoc").is_dir():
            return parent
    raise RuntimeError(f"no checkout root above {here}")


REPO = find_repo()

# --------------------------------------------------------------------------------------------------------------------
# documents of record (each checked by sha256 before use)
# --------------------------------------------------------------------------------------------------------------------

PREREG_PATH = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_VERSION = "v1.5"
PREREG_SHA256 = "837bb5de74b4d6a62e00809aaa329cbabd8370cb85501483f16d86ebbc05b645"

# R1/R2 (lane L5VC): the draft and its VALUES_SPEC the values code runs against, in ONE place. The re-pin to the next
# revision (rev5, done 2026-12-21; rev6's candidate, lane L5VC6, 2026-12-22; rev6 as landed under tmp/reeval/s13/ likewise;
# rev7 as landed under tmp/reeval/s14/, lane L5VC6B round 6, 2026-12-24; rev8 as landed under tmp/reeval/s14/, lane
# L5VC6B round 11, 2026-12-26: REPIN_DONE_REV8.txt) changes exactly these two constants (DRAFT and
# VALUES_SPEC below), nothing else: DRAFT (path, version,
# sha256) and VALUES_SPEC (path, sha256). Every other mention below derives from them. The driver refuses any other
# bytes in a real run, and refuses in every mode a pin that names a superseded file (SUPERSEDED below: R3, R15).
DRAFT = ("tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev8.md", "v0.3 rev8 (2026-12-24 to 2026-12-26; lane L5F8's and lane L5F8F's editor passes with lanes L5R8C's and L5R8FC's checked fixes)", "f7a2b491d00af709218eedf461f319920060fbc71c9f1646c63bd41aeda2d60f")
VALUES_SPEC = ("tmp/reeval/s14/VALUES_SPEC_v0_3_rev8.txt", "bc645e29d021cfdc2a13f30045b9798aafd7e7566bd9e36504eb04a05bf5df1a")
DRAFT_PATH, DRAFT_VERSION, DRAFT_SHA256 = DRAFT

#: Inputs, each with the sha256 the run refuses to differ from. The values lane may update a constant only with the
#: file it re-checked (a moved input is a new input).
INPUTS = {
    "catalogue": ("reports/2026-12-03_lmu-skill-reevaluation/l1/catalogue.json", "26932cab3a6ff9bd591440d66caedace7874fcbefceafc6e71a504d75bbd4bcc"),
    "determinability": ("reports/2026-12-03_lmu-skill-reevaluation/l1/determinability.json", "a3bf3f5d1f58cfeb11f4c23cfce027a85c8c01756e1ec876d093d304c2ddd213"),
    "vol_truth": ("reports/2026-12-03_lmu-skill-reevaluation/l2/sims/vol_truth.json", "4299635fbd83d3cb06cbb1fe933706d94a9f7c48034eb7c2118e9ca80bd64009"),
    "v0": ("tmp/reeval/l5/unverified/V0.json", "7811f0a30045f4d9e0f25984486942d6712928539c440fea6624fd6f1cd8dbf9"),
    "answers": ("reports/2026-12-03_lmu-skill-reevaluation/validation/l5-prereg-rulings/ANSWERS.txt", "1a44e8141bba27259b9f303edeb2365b541bcbac4298a44e7014e8fd0e640456"),
    "ld_rulings": ("reports/2026-12-03_lmu-skill-reevaluation/ld/rulings_and_corrections.json", "40cb07b44f17f787a1082fbf7250ce3e2adbd01a31d309010979f4e8ae42866d"),
    "values_spec": VALUES_SPEC,
    "answers_l5p": ("reports/2026-12-03_lmu-skill-reevaluation/validation/l5-open-points-rulings/ANSWERS.txt", "d8be70a98581166910cdba7e68b1880e7e1d656957443dc9a3a326c0d0c85017"),
    "answers_l5v": ("reports/2026-12-03_lmu-skill-reevaluation/validation/l5-values-rulings/ANSWERS.txt", "11da3044997cb6e2404a84322a2cc5a515f957ed3aa7be6f24b47d0cb7f4481a"),
    "l2_stats": ("util/ad-hoc/2026-12-04_lmu_reeval_l2_stats.py", "cba45516f9e47343b4bba5eec642fdf0115b2d609c476d5c21d16b27d7fe8bcf"),
    "plan": ("notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md", "fe7ab9bf7854b46368e4635ddb657c77de39735d6775aaa242a29c05d73287ec"),
    # R16 (lane L5VC6): the checked predictor table of draft L5-0.7 (2b) (ruling L5V-Q6), drafted by lane L5V12D and
    # checked and corrected by lane L5V12C; VALUES_SPEC V12 and G6 name it
    "v12_table": ("tmp/reeval/l5/v12_table_check/TABLE_checked.json", "d454e6cdeb76d0bb8cba97924d2647ce14c3840c887a49ac3d06acc04f6417af"),
}
# answers_l5v: re-pinned by lane L5VC6 (was 43c8a1bd..., the file before juniper-ml#3061 added rulings L5V-Q12 and Q13).
# Lane L5VC6B, round 4: the Overtoad's ruling L5V-Q15 of 2026-12-24T00:54:06Z (A) ("Printed floor, both paths": both
# paths' q read NF_h's printed value; each path's own NF_h recorded beside q) is recorded in
# tmp/reeval/s14/ANSWERS_L5V_dialog8.txt and archived in the pinned ANSWERS.txt above (juniper-ml#3091, squash
# f4ff5d2e); its ruled text (tmp/reeval/l5/q15_check/candidate_fixes_checked_v2_A_*.json, after
# settled_fixes_*_checked.json) is in the pinned rev7 draft and VALUES_SPEC (DRAFT and VALUES_SPEC above; round 6).
# Round 7: answers_l5v re-pinned to that archive, 7933c2e9... (measured with sha256sum; was 0c8ca655..., the file before
# juniper-ml#3091, which holds no L5V-Q15). As at lane L5VC6's re-pin, the old sha256 is recorded here, not in
# SUPERSEDED, which holds superseded drafts and VALUES_SPECs only (REPIN_DONE_REV7.txt). The
# code is l5v_driver.py Runner._compare_q and _q_nf_as_decided (printed_a, printed_b). No option carries it, so RULED has no entry.
# Round 11 (2026-12-26): answers_l5v re-pinned to 11da3044... (measured with sha256sum), the archive holding the Overtoad's
# rulings L5V-Q16 of 2026-12-24T10:25:30Z (A) and L5V-Q17 of 2026-12-26T14:12:44Z (A) (juniper-ml#3139, squash c496113b);
# was 7933c2e9... (round 7), and main passed through cb09344c... between them (L5V-Q16 alone). Both old sha256s are recorded
# here, not in SUPERSEDED, as at rounds 7 and lane L5VC6's re-pin (REPIN_DONE_REV8.txt). Ruling L5V-Q16 A is
# l5v_driver.py Runner._compare_q's judging by parts (rounds 9 and 10); ruling L5V-Q17 A is what _compare_q already
# writes (path A's q and m_U3, path B's in q_by_path / m_u3_by_path); their ruled texts are in the pinned rev8.
#: R2/R16: inputs declared but NOT yet pinned; a real run refuses while any is (check_real_documents). Empty since lane
#: L5VC6 pinned v12_table above.
INPUTS_UNPINNED: dict[str, str] = {}
#: R3/R15: superseded drafts and VALUES_SPECs, refused by path and by sha256 (every mode), and any file under v0.2's
#: directory. "open_points" (v0.2's OPEN_POINTS.txt, under that directory) left INPUTS with it (R2).
SUPERSEDED = {
    "tmp/reeval/l5/prereg_v0_2/l5_preregistration_DRAFT_v0_2.md": "f722a0494b01f676f086cdcae15526612dca9c3032bbc318a6e1b55b44278461",
    "tmp/reeval/l5/prereg_v0_2/VALUES_SPEC.txt": "5ec41f8ff3528eedd109ddcaa45af043e57dd5f8559ac995338d93ac60cc4d3d",
    "tmp/reeval/l5/prereg_v0_3_pass2/l5_preregistration_DRAFT_v0_3_pass3.md": "cc1172422a9d8d11c0700bcb03a067cf627d0001de2fc2ee59453c7507b23c73",
    "tmp/reeval/l5/prereg_v0_3_pass2/VALUES_SPEC_v0_3_pass3.txt": "28ef03974b6eaa98b9454ecb6f3b5b8830ef1a0053b2d4f60669e2fbbab624d7",
    "tmp/reeval/l5/prereg_v0_3_rev/l5_preregistration_DRAFT_v0_3_rev.md": "85506261538955a4302d9e990d1465ea3c67f259b78f25b85126be9b0e169f49",
    "tmp/reeval/l5/prereg_v0_3_rev/VALUES_SPEC_v0_3_rev.txt": "fe8c354d7e6059c900137ee4431874d98a6f86b60459bc0dd983cab01b771133",
    "tmp/reeval/l5/prereg_v0_3_rev/l5_preregistration_DRAFT_v0_3_rev2.md": "8c7368762e3737f841548b383ba1525f5759f480eb0a9b94d5005e7f0c179417",
    "tmp/reeval/l5/prereg_v0_3_rev/VALUES_SPEC_v0_3_rev2.txt": "4d97af941f4a2d4d85edda9f7118cdfa4058076153557bf605a765085989df0c",
    "tmp/reeval/l5/prereg_v0_3_rev/l5_preregistration_DRAFT_v0_3_rev3.md": "36049fdbb43f47b6c58cc3e5ce31235959f9f6ddbb01d0957f618daeeb9f0491",
    "tmp/reeval/l5/prereg_v0_3_rev/VALUES_SPEC_v0_3_rev3.txt": "915a92b2f886ed6957d62003ebefa2882a2c7b8ec3de5a72d74d25a63b6f7919",
    "tmp/reeval/s11/l5_preregistration_DRAFT_v0_3_rev4.md": "13bc2909a9113ff1a1ed213e5527ffb369dcdf6b16bba8bb7ff43552c8edb134",
    "tmp/reeval/s11/VALUES_SPEC_v0_3_rev4.txt": "34dcf3669f345356471216bdc72f344956c9c5c82ba8fdca6e66ffe13027c03d",
    # lane L5VC6 (re-pin to rev6): rev5's draft and VALUES_SPEC
    "tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev5.md": "ef5540d7f08fd830e7c31af1aab5f22e799ced407a0f7dd5ddf8d60edfbea601",
    "tmp/reeval/s12/VALUES_SPEC_v0_3_rev5.txt": "0f6bcce6946cb6fa8c9e7c7f0fbf4f41f96ea937c85803dd805216a17ac16432",
    # lane L5VC6 (re-pin to rev6 as landed): lane L5F6's candidates, before lane L5R6C's checked fixes
    "tmp/reeval/l5/rev6_edit/l5_preregistration_DRAFT_v0_3_rev6_candidate.md": "62f0dd3f561b2935d375aaf076b2eeb1a31b99debd0bd6ea3de06c1e341eefc6",
    "tmp/reeval/l5/rev6_edit/VALUES_SPEC_v0_3_rev6_candidate.txt": "282031f6b98568ba2f262091c914d4bf1bfe101789d3a5db52accb4cdc345610",
    # lane L5VC6B round 6 (re-pin to rev7 as landed under tmp/reeval/s14/): rev6 as landed, and lane L5F7's base and
    # candidates before lane L5R7C's checked fixes
    "tmp/reeval/s13/l5_preregistration_DRAFT_v0_3_rev6.md": "db2313ace7821b138e04e9b4340bfe10fdd6131fc6fc62d2e815dcfa3014fb24",
    "tmp/reeval/s13/VALUES_SPEC_v0_3_rev6.txt": "9fe3962023f84b4bc575b70861c5d6546a53c68bf5fa3dc182bc2001436a1d95",
    "tmp/reeval/l5/rev7_edit/l5_preregistration_DRAFT_v0_3_rev7_base.md": "6de24dba9bc8f75d810134d9be4a0fee6abf9cb9eadfb4403aea6ded173d22d6",
    "tmp/reeval/l5/rev7_edit/VALUES_SPEC_v0_3_rev7_base.txt": "0a662d973ded2208783f1100aad8a78b3a073416bd4ff1c883e6d9ac8c229938",
    "tmp/reeval/l5/rev7_edit/l5_preregistration_DRAFT_v0_3_rev7_candidate.md": "548fc397587a5cda7b50d6b4f35b5cfa57ce9b1b0740d93aadc71d8df0d5bfe8",
    "tmp/reeval/l5/rev7_edit/VALUES_SPEC_v0_3_rev7_candidate.txt": "4f22581af2a12a97932a536d571c36966e2fb8eb7f99a4696aa9afbc602303ac",
    # lane L5VC6B round 8 (lane L5VR6B4's L5VR6B4-4): rev6's base, as rev7's base above (each sha256 measured)
    "tmp/reeval/s12/l5_preregistration_DRAFT_v0_3_rev6_base.md": "a23a1ce53e29865c480b5a3648a9929db3a37a43a645f5b0056d3ac415ab6170",
    "tmp/reeval/s12/VALUES_SPEC_v0_3_rev6_base.txt": "3d946fa20d50b93ae53c6bbdd2a0928cfc243ecfdac439439838bc1a33fc0865",
    # lane L5VC6B round 11 (re-pin to rev8 as landed under tmp/reeval/s14/; each sha256 measured): rev7 as landed; lane
    # L5F8's base and candidates and lane L5R8C's checked copies and proved L5V-Q17 candidates; lane L5F8F's base and
    # candidates (rev8_final/'s step-1 files carry the rev8f base's bytes). rev8f_check/'s checked copies are rev8's
    # landed bytes: refused by path only (SUPERSEDED_DIRS)
    "tmp/reeval/s14/l5_preregistration_DRAFT_v0_3_rev7.md": "3c9f07bedc6b1ed44729d9ef00edbd75f5ab45c12e4e497a42f45878f4daa766",
    "tmp/reeval/s14/VALUES_SPEC_v0_3_rev7.txt": "4106235a6fad0b11daac94993d98813cc9269126edb167ebc3522fc81a4f86c4",
    "tmp/reeval/l5/rev8_edit/l5_preregistration_DRAFT_v0_3_rev8_base.md": "408020151bff4732951fe1658780d4925394e4955e80ff78a4a414e10b4dacc9",
    "tmp/reeval/l5/rev8_edit/VALUES_SPEC_v0_3_rev8_base.txt": "65295b3b15b66f9a029dc333baaf29be844e6636e5e542e8bb88774e65b83270",
    "tmp/reeval/l5/rev8_edit/l5_preregistration_DRAFT_v0_3_rev8_candidate.md": "35b4c330f3e36894a708d6e527e0e4532e0542fa5cc3737ce6e806eaa5ecdd1e",
    "tmp/reeval/l5/rev8_edit/VALUES_SPEC_v0_3_rev8_candidate.txt": "eb79868209d8e8287456f8c8f3f17a9183d25070540dc9cb8165cb804b20c3f1",
    "tmp/reeval/l5/rev8_check/rev8_checked_draft.md": "50e492bb7dd6fec83536b5b9894d61f63bd322db7c4bec0ae9c110607c368684",
    "tmp/reeval/l5/rev8_check/rev8_checked_values_spec.txt": "c43590af9274804bded8d608a700a6f49e9e58af422b47c8fa0598ca30326df7",
    "tmp/reeval/l5/rev8_check/proved/draft_Q17_A.md": "98362f7997d441fe0a1a3de19e42e76032057ef43313a7106aa52f4d4d36006d",
    "tmp/reeval/l5/rev8_check/proved/draft_Q17_B.md": "b06d9d2a8a4b09e3a51ac27ea3e84e2a4a692c27a95b87163342f820609f5ca6",
    "tmp/reeval/l5/rev8_check/proved/draft_Q17_C.md": "66058ac30fec1998e0dc0590a0e203dbfb33d470d46f7df03f4260e752c28fc9",
    "tmp/reeval/l5/rev8_check/proved/draft_Q17_D.md": "4b1e47b2899b801ca8e89fd8a32e9121fd0ec06ebca7772d1f84b9c6065647d2",
    "tmp/reeval/l5/rev8_check/proved/vs_Q17_A.txt": "d9a0e3b7ea39e9e3c54d01e8f8fa581fbc19018a5387c1410fd9ebece9fdcee6",
    "tmp/reeval/l5/rev8_check/proved/vs_Q17_B.txt": "51b70b8b5c5bbfbf9c9473f26cb7e2b43d6f104f2ed1e0552651fcacc35d63f1",
    "tmp/reeval/l5/rev8_check/proved/vs_Q17_C.txt": "3ef95382b5084779bc61bb66c1babbb1da66c014f07ffd21c043572b6b29e419",
    "tmp/reeval/l5/rev8_check/proved/vs_Q17_D.txt": "62050b2933ccd7579e6bb04856e676baba7b45cede6726ed2bbbe0f405ccf69f",
    "tmp/reeval/l5/rev8_final/step1_draft.md": "ed95755084b6228f9dfc23ea7388c0193e22063de73ad75297036fb95b97346f",
    "tmp/reeval/l5/rev8_final/step1_values_spec.txt": "889bd21e0a8c711124b9931fe18cb28b1b0a2e1d310bc101667770aa02d713e1",
    "tmp/reeval/l5/rev8f_edit/l5_preregistration_DRAFT_v0_3_rev8f_base.md": "ed95755084b6228f9dfc23ea7388c0193e22063de73ad75297036fb95b97346f",
    "tmp/reeval/l5/rev8f_edit/VALUES_SPEC_v0_3_rev8f_base.txt": "889bd21e0a8c711124b9931fe18cb28b1b0a2e1d310bc101667770aa02d713e1",
    "tmp/reeval/l5/rev8f_edit/l5_preregistration_DRAFT_v0_3_rev8_candidate.md": "62b7acfdfb496b03c5b0561fc698a8451b1ad3b3ba01fde2783d755f421712fd",
    "tmp/reeval/l5/rev8f_edit/VALUES_SPEC_v0_3_rev8_candidate.txt": "f8d5479ba052391af812a98ece723e41a8ded0c503765e022fe51374709ee8f6",
}
#: Refused by path (any file under them). Round 6 adds lane L5F7's rev7_edit/ (its replay/ copies draft_step*.md and
#: vs_step*.txt) and lane L5R7C's rev7_check/ (its replay/ copies and its checked copies rev7_checked_draft.md and
#: rev7_checked_values_spec.txt). The checked copies are refused by PATH ONLY: they are byte-identical to the landed
#: rev7 pinned above (sha256 3c9f07be... and 4106235a...), so a sha refusal would refuse rev7 itself.
#: Round 8 (L5VR6B4-4) adds rev6's replay and trial copies (tmp/reeval/s12/rev6/, s12/rev6_trial/, l5/rev6_edit/replay/,
#: l5/rev6_check/replay/; none holds rev6's or rev7's landed bytes, measured). Scope rule (REPIN_DONE_REV7.txt): every
#: landed draft and VALUES_SPEC before the pin, the base and candidates of the rev6 and rev7 editor passes, and those
#: passes' replay, trial and checked copies. Older intermediates (e.g. the proved/ copies of single checks) are not
#: listed; the DRAFT and VALUES_SPEC sha256 pins refuse any other bytes in a real run.
#: Round 11 (re-pin to rev8 as landed) adds the rev8 passes' directories rev8_edit/, rev8_check/, rev8_final/, rev8f_edit/
#: and rev8f_check/ (their replay/, steps/ and proved/ copies, and rev8f_check/'s checked copies rev8f_checked_draft.md
#: and rev8f_checked_values_spec.txt, which are byte-identical to the landed rev8 pinned above, sha256 f7a2b491... and
#: bc645e29..., so refused by PATH ONLY, as rev7_check's were). The scope rule extends to the rev8 passes
#: (REPIN_DONE_REV8.txt).
SUPERSEDED_DIRS = ("tmp/reeval/l5/prereg_v0_2/", "tmp/reeval/l5/rev7_edit/", "tmp/reeval/l5/rev7_check/", "tmp/reeval/s12/rev6/", "tmp/reeval/s12/rev6_trial/", "tmp/reeval/l5/rev6_edit/replay/", "tmp/reeval/l5/rev6_check/replay/", "tmp/reeval/l5/rev8_edit/", "tmp/reeval/l5/rev8_check/", "tmp/reeval/l5/rev8_final/", "tmp/reeval/l5/rev8f_edit/", "tmp/reeval/l5/rev8f_check/")


def superseded_problems() -> list[str]:
    """R3/R15: every pin (DRAFT, VALUES_SPEC, INPUTS) that names a superseded file, by path or by sha256, or a file under
    a superseded directory. Empty when none does. The driver calls it in every mode, before any input is read."""
    pins = [("draft", DRAFT[0], DRAFT[2])] + [(key, path, sha) for key, (path, sha) in INPUTS.items()]
    bad_sha = {sha: path for path, sha in SUPERSEDED.items()}
    out = []
    for key, path, sha in pins:
        if path in SUPERSEDED:
            out.append(f"{key} is pinned to the superseded {path}")
        elif sha in bad_sha:
            out.append(f"{key} is pinned to sha256 {sha}, the superseded {bad_sha[sha]}")
        elif any(path.startswith(d) for d in SUPERSEDED_DIRS):
            out.append(f"{key} is pinned to {path}, under the superseded {SUPERSEDED_DIRS}")
    return out


PINNED_ENV_HELPER = "util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py"
N8_HELPER = "util/ad-hoc/2026-12-03_lmu_reeval_l0_n8_recompute.py"

# --------------------------------------------------------------------------------------------------------------------
# the ratified parameters (PR-1.3, rows of 2026-12-04): decimal STRINGS, so that path B can take them exactly
# --------------------------------------------------------------------------------------------------------------------

RATIFIED = {"cost_round_trip": "0.0005", "sharpe_a": "0.40", "delta_s2_a": "0.0425", "delta_3": "0.02", "sessions_per_year": "252"}
GRID = (1, 2, 3, 5, 10, 21, 42, 63)
KINDS = ("own-ticker", "cross-sectional", "market-wide")
#: L5-4.3's base grid of T1.2 levels (R2), in its order; V13 removes a value level equal to one of them.
BASE_GRID = ("0", "0.0005", "0.001", "0.002", "0.005", "0.01", "0.02", "0.03", "0.05", "0.1", "0.15", "0.2")
#: L5-2.3's table, way (iv): (effects, groups) per h of GRID, every cell at class 2.
WAY_IV = {
    "own-ticker": ((7, 7), (8, 8), (8, 8), (6, 6), (7, 7), (9, 9), (8, 8), (4, 4)),
    "cross-sectional": ((4, 4), (5, 5), (6, 6), (4, 4), (6, 6), (4, 4), (3, 3), (3, 3)),
    "market-wide": ((5, 5), (5, 5), (4, 4), (4, 4), (5, 5), (20, 18), (21, 19), (12, 11)),
}
WAY_IV_CLASS = 2
#: SESOI_U4's tolerances and delta_3, recorded as given (VALUES_SPEC.txt V1b), never computed.
FIXED_NUMBERS = {
    "sesoi_u3_delta_3": "0.02",
    "t1_1_factor": "1.25 (L5-3.4)",
    "t1_4_deterministic_rel": "1e-6 (L5-5.7)",
    "t1_4_adam_rel": "0.05 (L5-5.7)",
    "k1_reproduction_factor_of_0_0487": "1.25 (L5-6.2)",
    "e_e2_nrmse": "0.0049 (L5-6.3; its two printed forms: open point P23)",
    "c5_rung3_objective_rel": "1e-6 (L5-6.4)",
    "c5_rung3_predictions_rel": "1e-4 (L5-6.4)",
    "k1_identity_check_rel": "1e-6 (L5-6.4)",
    "t2_2_accuracy_points": "1 (L5-6.6)",
}

# --------------------------------------------------------------------------------------------------------------------
# datasets (L5-4.1; G4)
# --------------------------------------------------------------------------------------------------------------------

D_DATASETS = tuple(f"{u}_{p}_lb{lb}" for u in ("aapl", "megacap5", "sector5") for p in ("2015-2022", "2017-2024") for lb in (32, 64))
C_DATASETS = ("c1_2015-2022_lb32", "c1_2015-2022_lb64", "c2_2015-2022_lb32", "c2_2015-2022_lb64", "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64", "sector5_2019-2026_lb32", "sector5_2019-2026_lb64")
STUDY_DATASETS = D_DATASETS + C_DATASETS
POOLED_SOURCES = ("megacap5_2015-2022", "sector5_2015-2022", "c1_2015-2022", "c2_2015-2022")
#: Block C's twelve datasets whose ruled columns differ (L5-4.7 C).
RULED_DIFFER = tuple(f"aapl_{p}_lb{lb}" for p in ("2015-2022", "2017-2024") for lb in (32, 64)) + tuple(f"megacap5_{p}_lb{lb}" for p in ("2015-2022", "2017-2024") for lb in (32, 64)) + ("c1_2015-2022_lb32", "c1_2015-2022_lb64", "megacap5_2019-2026_lb32", "megacap5_2019-2026_lb64")


def pooled_names(lookbacks: tuple[int, ...]) -> tuple[str, ...]:
    return tuple(f"pooled_2015-2022_lb{lb}" for lb in lookbacks)


def lookback_of(name: str) -> int:
    return int(name.rsplit("_lb", 1)[1])


# --------------------------------------------------------------------------------------------------------------------
# the option registry: every option REQUIRED, none with a default (the brief's item 1 and item 3)
# --------------------------------------------------------------------------------------------------------------------

OPTIONS: dict[str, dict[str, Any]] = {
    "p4_estimator": {"point": "open point P4", "choices": ("one_minus_mean_pairwise_corr", "demeaned_variance_share"), "needed_by": "V7 V8 V9"},
    "p4_returns": {"point": "open point P4", "choices": ("y1_daily", "yh_each_h"), "needed_by": "V7"},
    "p4_dates": {"point": "open point P4", "choices": ("all_pool_rows", "training_rows"), "needed_by": "V7"},
    "p4_lookback_combination": {"point": "open point P4 with P7", "choices": ("per_lookback", "union_of_lookbacks"), "needed_by": "V7"},
    "p5_draws": {"point": "open point P5", "choices": ("level_free", "level:<j>"), "needed_by": "V3 V4 V6 V13"},
    "p6_block_g_arms": {"point": "open point P6", "choices": ("idiosyncratic_only", "both_arms"), "needed_by": "V3 V4 V13"},
    "p6_e5_cells": {"point": "open point P6", "choices": ("none", "pooled_both_arms_and_confirmation_every_h"), "needed_by": "V3 V4 V13"},
    "p7_pooled_lookbacks": {"point": "open point P7", "choices": ("32", "64", "both"), "needed_by": "every pooled-design value"},
    "p8a_fit_unit": {"point": "open point P8 (a)", "choices": ("dataset_ticker_eval_rows", "per_fold_eval_rows"), "needed_by": "V10 V11"},
    "p8b_B": {"point": "open point P8 (b)", "choices": ("<positive integer>",), "needed_by": "V10"},
    "p8b_b_rule": {"point": "open point P8 (b)", "choices": ("max_2_15_bpw", "max_2h_15_bpw"), "needed_by": "V10"},
    "p8b_b_and_2b": {"point": "open point P8 (b)", "choices": ("wider_of_b_and_2b", "b_only"), "needed_by": "V10"},
    "p8c_table_read": {"point": "open point P8 (c)", "choices": ("linear_in_inv_nu", "linear_in_nu", "nearest_grid_nu"), "needed_by": "V10 V11"},
    "p8d_pool_nf": {"point": "open point P8 (d)", "choices": ("row_own_ticker", "dataset_mean_of_tickers"), "needed_by": "V11"},
    "p8e_pooled_fits": {"point": "open point P8 (e)", "choices": ("reuse_where_rows_equal", "reuse_source_datasets", "own_fits"), "needed_by": "V10 V11"},
    "p9_even_median": {"point": "open point P9", "choices": ("mean_of_two_middle", "lower_middle", "upper_middle"), "needed_by": "V8 V9"},
    "p14_mh_unit": {"point": "open point P14", "choices": ("per_block", "per_row"), "needed_by": "V2"},
    "p15_mean_cs_r2": {"point": "open point P15", "choices": ("not_demeaned_form", "demeaned_form", "assert_none_counted"), "needed_by": "V9"},
    "g1_garch_convention": {"point": "gap L5VP-G1", "choices": ("l2_floor_m2_sample_variance_start",), "needed_by": "V10 V11"},
    "g2_har_variant": {"point": "gap L5VP-G2", "choices": ("full", "lagged", "stronger_of_both"), "needed_by": "V11"},
    "g2_h1_target": {"point": "gap L5VP-G2", "choices": ("rv1", "absret_k_g2"), "needed_by": "V11"},
    "g3_har_pooling": {"point": "gap L5VP-G3", "choices": ("per_ticker", "pooled_over_tickers"), "needed_by": "V11"},
    "g4_signal_standardization": {"point": "gap L5VP-G4 (a)", "choices": ("per_ticker_pool_rows", "dataset_pool_rows"), "needed_by": "V3"},
    "g4_column_scaling": {"point": "gap L5VP-G4 (b)", "choices": ("raw_columns", "standardized_columns"), "needed_by": "V3"},
    "g4_common_arm": {"point": "gap L5VP-G4 (c)", "choices": ("xs_mean_memory",), "needed_by": "V3 (blocks P and G)"},
    "g4_direction_sharing": {"point": "gap L5VP-G4 (d)", "choices": ("shared_across_tickers", "independent_per_ticker"), "needed_by": "V3 (multi-ticker datasets outside the pooled arms)"},
    "g7_seed_key": {"point": "gap L5VP-G7", "choices": ("v0_3_l5t",), "needed_by": "V3"},
    "e5_t33_xs_feature": {"point": "new point L5VC-N1 (NEW_POINTS.txt), settled by lane L5NT (tmp/reeval/l5/vc_points/TRIAGE.txt)", "choices": ("window_end_r_t", "xs_demeaned_r_t", "xs_rank_r_t"), "needed_by": "V3 (block P, T3.3's cross-sectional reversal)"},
    "g8_v12_match": {"point": "gap L5VP-G8", "choices": ("manual_table:<path>",), "needed_by": "V12"},
    # lane L5VC6: the pooled design's idiosyncratic arm for a unit fitted with one coefficient set, or read with one sign
    # on each date, across the pool (FIT_UNIT "pool"); a unit fitted per ticker keeps one direction per ticker under every
    # choice (draft L5-7.7, L5-7.9 (c), L5-4.4 (b)). shared_xs_demeaned is ruling L5V-Q13 B; shared_raw its candidate A;
    # per_ticker the construction of rev5 and earlier (candidate C), kept so that a test can tell them apart.
    "g4_pooled_idiosyncratic_arm": {"point": "ruling L5V-Q13 (tmp/reeval/s12/QUESTIONS_L5V_Q13_asked.txt)", "choices": ("shared_xs_demeaned", "shared_raw", "per_ticker"), "needed_by": "V3 (blocks P and G, the pooled idiosyncratic arm)"},
}


def option_flag(name: str) -> str:
    return "--" + name.replace("_", "-")


def validate_option(name: str, value: str | None) -> str | None:
    """None when ``value`` is a valid named choice of option ``name``; else the reason it is not."""
    spec = OPTIONS[name]
    if value is None or value == "":
        return f"{option_flag(name)} is not named ({spec['point']}; choices: {', '.join(spec['choices'])}; needed by {spec['needed_by']})"
    if name == "p8b_B":
        if not value.isdigit() or int(value) < 1:
            return f"{option_flag(name)} must be a positive integer, not {value!r}"
        return None
    if name == "p5_draws":
        if value == "level_free" or (value.startswith("level:") and value[6:].isdigit() and int(value[6:]) < len(BASE_GRID)):
            return None
        return f"{option_flag(name)} must be level_free or level:<j> with j a base-grid index 0..{len(BASE_GRID) - 1}, not {value!r}"
    if name == "g8_v12_match":
        return None if value.startswith("manual_table:") and len(value) > len("manual_table:") else f"{option_flag(name)} must be manual_table:<path>, not {value!r}"
    if value not in spec["choices"]:
        return f"{option_flag(name)} {value!r} is not one of {', '.join(spec['choices'])} ({spec['point']})"
    return None


#: R5/R6 (lane L5VC): the value every option takes in a REAL run, with the rule or ruling that fixes it; a real run
#: refuses any other value, and refuses an option with no entry here (one whose point is still open: NEW_POINTS.txt).
#: g8_v12_match's value is manual_table:<INPUTS v12_table's path>, unpinned until R16's table is checked.
RULED: dict[str, tuple[str, str]] = {
    "p4_estimator": ("one_minus_mean_pairwise_corr", "VALUES_SPEC V7, fix P04 (L5-2.6)"),
    "p4_returns": ("y1_daily", "VALUES_SPEC V7, fix P04"),
    "p4_dates": ("all_pool_rows", "VALUES_SPEC V7 (every date its rows hold, train and eval)"),
    "p4_lookback_combination": ("union_of_lookbacks", "VALUES_SPEC V7 (the union of the two pooled datasets' dates; L5P-Q2 A)"),
    "p5_draws": ("level_free", "L5-2.2 (a), L5P-Q1 A; level index 21, L5-1.10 (b)"),
    "p6_block_g_arms": ("both_arms", "VALUES_SPEC V3 block G, fix P06-a"),
    "p6_e5_cells": ("pooled_both_arms_and_confirmation_every_h", "VALUES_SPEC V3 block P, fixes P06-b, P06-c; L5-7.7"),
    "p7_pooled_lookbacks": ("both", "L5P-Q2 A (P_L = 2)"),
    "p8a_fit_unit": ("dataset_ticker_eval_rows", "L5-2.4 (a), fix P08-a"),
    "p8b_B": ("2000", "L5-2.4 (a)"),
    "p8b_b_rule": ("max_2_15_bpw", "L5-2.4 (a): b = max(2, 15, b_PW)"),
    "p8b_b_and_2b": ("wider_of_b_and_2b", "L5-2.4 (a)"),
    "p8c_table_read": ("linear_in_inv_nu", "L5-2.4 (a); below 2.5 read at 2.5 and counted, L5V-Q9 A"),
    "p8d_pool_nf": ("row_own_ticker", "L5-2.4 (b), fix P08-b"),
    "p8e_pooled_fits": ("reuse_where_rows_equal", "L5-2.4 (a), L5T-F4 (R9b)"),
    "p9_even_median": ("mean_of_two_middle", "L5-2.3, fix P09"),
    "p14_mh_unit": ("per_block", "L5-2.2 (a), L5P-Q3 A"),
    "p15_mean_cs_r2": ("assert_none_counted", "VALUES_SPEC V9 (open point P15 moot, fix P15)"),
    "g1_garch_convention": ("l2_floor_m2_sample_variance_start", "L5-2.4 (a), L5V-Q1 A (R10)"),
    "g2_har_variant": ("full", "L5-2.4 (b), L5-7.2 (HAR full)"),
    "g2_h1_target": ("rv1", "L5-2.4 (b), L5V-Q2 A"),
    "g3_har_pooling": ("per_ticker", "L5-7.2, L5V-Q3 A"),
    "g4_signal_standardization": ("per_ticker_pool_rows", "L5-4.4 (b), L5V-Q4 A"),
    "g4_column_scaling": ("raw_columns", "L5-4.4 (b): raw coordinates"),
    "e5_t33_xs_feature": ("window_end_r_t", "L5-7.7, L5-7.3, PR-2.3: lane L5NT's settlement of L5VC-N1"),
    "g4_common_arm": ("xs_mean_memory", "L5-7.9 (c), L5V-Q5 A"),
    "g4_direction_sharing": ("shared_across_tickers", "L5-4.4 (b): one direction per repetition shared by every ticker"),
    "g7_seed_key": ("v0_3_l5t", "L5-1.10 (b) (level index 21; configuration indices 5 to 18)"),
    "g4_pooled_idiosyncratic_arm": ("shared_xs_demeaned", "L5-7.7, L5-7.9 (c), L5-4.4 (b): the Overtoad's ruling L5V-Q13 of 2026-12-21T21:17:15Z (B)"),
    # R16 (lane L5VC6): the checked table pinned in INPUTS; a real run names exactly it (its sha256 is checked there)
    "g8_v12_match": ("manual_table:" + INPUTS["v12_table"][0], "L5-0.7 (2b), L5-2.7, ruling L5V-Q6 A; VALUES_SPEC G6, V12 (R16)"),
}


def ruled_problems(named: dict[str, str | None]) -> list[str]:
    """R5: in a real run, every option that differs from RULED or has no ruled value (g8_v12_match's ruled value is the
    table INPUTS pins, R16, lane L5VC6)."""
    out = []
    for name in OPTIONS:
        if name not in RULED:
            out.append(f"{option_flag(name)} has no ruled value yet ({OPTIONS[name]['point']}): a real run waits for it")
        elif named.get(name) != RULED[name][0]:
            out.append(f"{option_flag(name)} {named.get(name)!r} is not the ruled {RULED[name][0]!r} ({RULED[name][1]})")
    return out


def check_options(named: dict[str, str | None]) -> list[str]:
    """Every problem with the named options (missing or invalid); empty when all are named and valid."""
    return [problem for name in OPTIONS if (problem := validate_option(name, named.get(name))) is not None]


def pooled_lookbacks(options: dict[str, str]) -> tuple[int, ...]:
    value = options["p7_pooled_lookbacks"]
    return (32, 64) if value == "both" else (int(value),)


# --------------------------------------------------------------------------------------------------------------------
# the seed key (L5-1.10 (b)) under --g7-seed-key l5vp_v1 (gap L5VP-G7)
# --------------------------------------------------------------------------------------------------------------------

ENTROPY_PRIMARY = 20261212
ENTROPY_DUPLICATE = 20261213
BLOCK_INDEX = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 4, "F": 5, "G": 6, "P": 7}
STRUCTURE_INDEX = {"iid": 0, "in_span": 1, "non_linear": 2, "o3": 3, "representation": 4}
ARM_INDEX = {"as_run": 0, "ruled": 1, "idiosyncratic": 2, "common": 3, "previous": 4, "current": 5, "raw_input": 6, "logrel_input": 7}
#: R7: the level index reserved for p_h, one past the largest any T1.2 level uses (L5-1.10 (b): levels 0 to 20), was 999.
LEVEL_FREE = 21


def level_index(p5_draws: str) -> int:
    return LEVEL_FREE if p5_draws == "level_free" else int(p5_draws.split(":", 1)[1])


def seed_key(block: str, config_index: int, dataset_index: int, structure: str, arm: str, level: int, repetition: int) -> tuple[int, ...]:
    """L5-1.10 (b)'s k = (block, configuration, dataset, structure, arm, level, repetition), encoded l5vp_v1."""
    return (BLOCK_INDEX[block], int(config_index), int(dataset_index), STRUCTURE_INDEX[structure], ARM_INDEX[arm], int(level), int(repetition))


# --------------------------------------------------------------------------------------------------------------------
# configurations (L5-4.2) and the V3 cells (VALUES_SPEC.txt V3; L5-4.7): counts and keys only
# --------------------------------------------------------------------------------------------------------------------

#: Block A's five configurations (L5-4.2 (a) to (c)) as the harness's cfg dicts: only d, theta, features and alignment
#: shape the memory columns the in-span signal is drawn from; the readout never enters p_h.
CONFIGS = {
    "row_a": {"index": 0, "d": 16, "features": "raw", "alignment": "previous", "readout": "rff ridge 1e5"},
    "row_c": {"index": 1, "d": 16, "features": "raw", "alignment": "previous", "readout": "rff ridge 1.0"},
    "row_d": {"index": 2, "d": 16, "features": "raw", "alignment": "previous", "readout": "linear gcv"},
    "returns_min": {"index": 3, "d": 16, "features": "returns_min", "alignment": "previous", "readout": "linear ridge 1000"},
    "volctl_return": {"index": 4, "d": 16, "features": "ret_range", "alignment": "current", "readout": "linear gcv"},
}
#: R7/R8: E5's standard predictors after them in L5-7.7's order (L5-1.10 (b)): T3.1's (i) to (iv) 5 to 8, T3.3's two
#: statistics 9 and 10, T3.4's seven arms 11 to 17 in L5-7.4's order; a configuration PR-4.6's re-selection adds is 18.
#: Lane L5VC6 (draft v0.3 rev6), per predictor:
#:   'fit_unit'  "pool" (fitted with one coefficient set, or read with one sign on each date, across a pool) or
#:               "per_ticker" (L5-7.1: T3.1 (i) per ticker, (ii) to (iv) pooled; L5-7.3: the lag-1 autocorrelation per
#:               ticker, the cross-sectional reversal one sign per date; L5-7.4: T3.4's arms pooled; lane L5ES's
#:               settlement of L5Q12C-1 as lane L5Q13C checked it, L5Q13C-10). It picks the idiosyncratic arm's
#:               construction (--g4-pooled-idiosyncratic-arm, ruling L5V-Q13 B) and nothing else.
#:   'fixed_sign' +1 or -1 where the predictor fits no coefficient on its one column, so its direction draws no sign
#:               (L5-7.7: T3.1 (i) +1, lane L5Q13C's O1; T3.3's two statistics -1, the reversal's sign, lane L5TS's
#:               L5TS-1); None where a direction is drawn.
#:   'column_scaling' the scaling its direction is drawn over, where a ruling fixes it per predictor (L5-7.4: T3.4's (iii)
#:               and (iv) standardized on fold k's training rows, (i) and (ii) raw: ruling L5V-Q12 A); None takes
#:               --g4-column-scaling (L5-4.4 (b): raw coordinates).
#:   'builder'   how the signal generator builds its columns (l5v_signals.py e5_feature_matrix, or the returns_min
#:               configuration's memory block for T3.4 (ii)); every predictor is prepared since lane L5VC6 (L5VC-N2).
E5_PREDICTORS = {
    "t31_hist_mean": {"index": 5, "family": "T3.1 (i)", "feature": "the ticker's historical mean of r through t (expanding, recursively updated)", "prepared": True, "fit_unit": "per_ticker", "fixed_sign": 1, "column_scaling": None, "builder": "feature_matrix"},
    "t31_ar1": {"index": 6, "family": "T3.1 (ii)", "feature": "r_t (the one-session lag)", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": None, "builder": "feature_matrix"},
    "t31_reversal": {"index": 7, "family": "T3.1 (iii)", "feature": "the trailing 5-session return r_t + ... + r_{t-4} (L5P-Q4 A)", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": None, "builder": "feature_matrix"},
    "t31_ridge_lags": {"index": 8, "family": "T3.1 (iv)", "feature": "own lagged returns 1 to 21: r_t ... r_{t-20}", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": None, "builder": "feature_matrix"},
    "t33_lag1_autocorr": {"index": 9, "family": "T3.3 lag-1 autocorrelation", "feature": "r_t, read with the reversal's sign (forecast -r_t: L5-7.7, L5TS-1)", "prepared": True, "fit_unit": "per_ticker", "fixed_sign": -1, "column_scaling": None, "builder": "feature_matrix"},
    "t33_xs_reversal": {"index": 10, "family": "T3.3 cross-sectional reversal", "feature": "r_t, the window-end return both T3.3 statistics read, read with the reversal's sign (--e5-t33-xs-feature window_end_r_t: L5VC-N1 as lane L5NT settled it and lane L5Q12C corrected its grounds; L5-7.7, L5TS-1)", "prepared": True, "fit_unit": "pool", "fixed_sign": -1, "column_scaling": None, "builder": "feature_matrix"},
    "t34_i_ridge_ar_with_last_day": {"index": 11, "family": "T3.4 (i)", "feature": "the returns_min inputs (the window's daily log returns, close to close, its first row open to close) at lags 1 to the look-back", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "raw_columns", "builder": "feature_matrix"},
    "t34_i_ridge_ar_without_last_day": {"index": 12, "family": "T3.4 (i)", "feature": "the returns_min inputs at lags 2 to the look-back", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "raw_columns", "builder": "feature_matrix"},
    "t34_ii_gbt_memory": {"index": 13, "family": "T3.4 (ii)", "feature": "the returns_min configuration's memory block (d 16, theta auto per fold, previous)", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "raw_columns", "builder": "returns_min_memory"},
    "t34_iii_linear_engineered": {"index": 14, "family": "T3.4 (iii)", "feature": "the engineered own-ticker set of L5-7.4 (b): 27 columns from days up to t - 1", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "standardized_columns", "builder": "feature_matrix"},
    "t34_iii_gbt_engineered": {"index": 15, "family": "T3.4 (iii)", "feature": "the engineered own-ticker set of L5-7.4 (b): 27 columns from days up to t - 1", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "standardized_columns", "builder": "feature_matrix"},
    "t34_iv_linear_engineered_market": {"index": 16, "family": "T3.4 (iv)", "feature": "(iii) plus the 20-ticker and source-pool mean returns at lags 2 to 6: 37 columns", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "standardized_columns", "builder": "feature_matrix"},
    "t34_iv_gbt_engineered_market": {"index": 17, "family": "T3.4 (iv)", "feature": "(iii) plus the 20-ticker and source-pool mean returns at lags 2 to 6: 37 columns", "prepared": True, "fit_unit": "pool", "fixed_sign": None, "column_scaling": "standardized_columns", "builder": "feature_matrix"},
}
T31_PREDICTORS = ("t31_hist_mean", "t31_ar1", "t31_reversal", "t31_ridge_lags")
RESELECTED_CONFIG_INDEX = 18
#: The pooled design's configurations (L5D-Q18): returns_min at ridge 1,000 and the volatility control's readout.
POOLED_CONFIGS = ("returns_min", "volctl_return")
#: Lane L5VC6: each pooled configuration fits one readout on all 20 tickers' training rows (L5-7.9 (b); `run_crossval`).
POOLED_CONFIG_FIT_UNIT = {"returns_min": "pool", "volctl_return": "pool"}
#: The pooled design's ticker codes are offset by this per source, in POOLED_SOURCES order (l5v_driver.py load_arrays):
#: T3.4 (iv)'s source-pool mean reads a row's source as its code // POOLED_CODE_OFFSET (L5-7.4 (b), L5-7.9 (a)).
POOLED_CODE_OFFSET = 5


def fit_unit(config: str) -> str:
    """Lane L5VC6: "pool" or "per_ticker" for a pooled configuration or an E5 predictor (see E5_PREDICTORS)."""
    base = config.replace("_d32", "")
    if base in E5_PREDICTORS:
        return str(E5_PREDICTORS[base]["fit_unit"])
    return POOLED_CONFIG_FIT_UNIT[base]


def idiosyncratic_construction(config: str, option: str) -> str:
    """Lane L5VC6: the in_span_signal arm of the pooled design's idiosyncratic arm for ``config`` under
    --g4-pooled-idiosyncratic-arm ``option`` (ruled shared_xs_demeaned, L5V-Q13 B): a unit fitted per ticker keeps one
    direction per ticker ('idiosyncratic') whatever the option; a pooled unit takes 'shared_xs_demeaned', 'shared'
    (candidate A) or 'idiosyncratic' (per ticker, the rev5 construction)."""
    if fit_unit(config) == "per_ticker":
        return "idiosyncratic"
    return {"shared_xs_demeaned": "shared_xs_demeaned", "shared_raw": "shared", "per_ticker": "idiosyncratic"}[option]


def e5_column_scaling(pred: str, option: str) -> str:
    """Lane L5VC6: the column scaling an E5 predictor's direction is drawn over: its own where ruling L5V-Q12 A fixes it
    (T3.4's arms), else --g4-column-scaling ``option``."""
    own = E5_PREDICTORS[pred]["column_scaling"]
    return str(own) if own is not None else option


ROWS_ACD = ("row_a", "row_c", "row_d")


def dataset_index(name: str) -> int:
    """L5-4.1's listing order: D's twelve, C's eight, then the pooled design (20 + its look-back index)."""
    if name in STUDY_DATASETS:
        return STUDY_DATASETS.index(name)
    return 20 + (0 if name.endswith("lb32") else 1)


def cells_v3(options: dict[str, str]) -> list[dict[str, Any]]:
    """Every V3 unit (block, configuration, dataset, structure, arm, h) with the key of its signal (cells sharing a signal
    share a key: blocks E and F, whose detection arms see one signal). E5's predictors per --p6-e5-cells carry their
    'prepared' flag (every one True since lane L5VC6 wrote T3.4's builders: L5VC-N2, L5-0.7 (2c))."""
    pls = pooled_names(pooled_lookbacks(options))
    out: list[dict[str, Any]] = []

    def add(block: str, config: str, dataset: str, structure: str, arm: str, h: int, signal_arm: str | None = None, prepared: bool = True) -> None:
        sig_arm = signal_arm or arm
        # The O3 arm's signal is the dataset's standardized window-end return (L5-4.4 (d)): one per dataset, whatever
        # the configuration that detects it, and drawn from no seed.
        sig_cfg = "-" if structure == "o3" else config
        out.append({"block": block, "config": config, "dataset": dataset, "structure": structure, "arm": arm, "h": h, "signal": (block, sig_cfg, dataset, structure, sig_arm), "prepared": prepared})

    for cfg in CONFIGS:
        for ds in STUDY_DATASETS:
            add("A", cfg, ds, "in_span", "as_run", 1)
    for cfg in CONFIGS:
        for ds in D_DATASETS:
            for st in ("iid", "non_linear"):
                add("B", cfg, ds, st, "as_run", 1)
    for cfg in ROWS_ACD:
        for ds in RULED_DIFFER:
            add("C", cfg, ds, "in_span", "ruled", 1)
    for cfg in ROWS_ACD:
        for ds in STUDY_DATASETS:
            add("D", cfg + "_d32", ds, "in_span", "as_run", 1)
        for ds in RULED_DIFFER:
            add("D", cfg + "_d32", ds, "in_span", "ruled", 1)
    for cfg in (*ROWS_ACD, "returns_min"):
        for ds in D_DATASETS:
            for arm in ("previous", "current"):
                add("E", cfg, ds, "o3", arm, 1, signal_arm="o3_signal")
    for cfg in ROWS_ACD:
        for ds in D_DATASETS:
            for arm in ("raw_input", "logrel_input"):
                add("F", cfg, ds, "representation", arm, 1, signal_arm="logrel_signal")
    for cfg in POOLED_CONFIGS:
        for ds in pls:
            for arm in ("idiosyncratic", "common"):
                add("P", cfg, ds, "in_span", arm, 1)
    g_arms = ("idiosyncratic",) if options["p6_block_g_arms"] == "idiosyncratic_only" else ("idiosyncratic", "common")
    for h in GRID[1:]:
        for cfg in CONFIGS:
            for ds in C_DATASETS:
                add("G", cfg, ds, "in_span", "as_run", h)
        for cfg in POOLED_CONFIGS:
            for ds in pls:
                for arm in g_arms:
                    add("G", cfg, ds, "in_span", arm, h)
    # R8: E5's 13 standard predictors on each pooled dataset in both arms, and T3.1's four on the eight confirmation
    # datasets (arm as_run), all in block P at every h (VALUES_SPEC V3 block P; L5-7.7; fixes P06-b, P06-c).
    if options["p6_e5_cells"] == "pooled_both_arms_and_confirmation_every_h":
        for h in GRID:
            for pred, spec in E5_PREDICTORS.items():
                for ds in pls:
                    for arm in ("idiosyncratic", "common"):
                        add("P", pred, ds, "in_span", arm, h, prepared=spec["prepared"])
            for pred in T31_PREDICTORS:
                for ds in C_DATASETS:
                    add("P", pred, ds, "in_span", "as_run", h)
    return out


def config_index(name: str) -> int:
    """L5-1.10 (b)'s configuration index: CONFIGS (a d-32 row keeps its d-16 row's), then E5_PREDICTORS."""
    base = name.replace("_d32", "")
    if base in CONFIGS:
        return int(CONFIGS[base]["index"])
    return int(E5_PREDICTORS[base]["index"])


def count_cells(cells: list[dict[str, Any]]) -> dict[str, Any]:
    """Units and distinct signals per block and h class (VALUES_SPEC.txt V3's counts)."""
    out: dict[str, Any] = {}
    for c in cells:
        key = f"{c['block']}|h{'1' if c['h'] == 1 else '>1'}|{'prepared' if c['prepared'] else 'not_prepared'}"
        entry = out.setdefault(key, {"units": 0, "signals": set()})
        entry["units"] += 1
        entry["signals"].add(c["signal"] + (c["h"],))
    return {k: {"units": v["units"], "distinct_signals": len(v["signals"])} for k, v in sorted(out.items())}


# --------------------------------------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------------------------------------


def utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def _json_default(obj: Any) -> Any:
    if hasattr(obj, "tolist"):
        return obj.tolist()
    if isinstance(obj, (set, frozenset, tuple)):
        return list(obj)
    raise TypeError(f"not JSON serializable: {type(obj).__name__}")


def _clean(obj: Any) -> Any:
    """Replace non-finite floats by None (strict JSON) recursively."""
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, dict):
        return {str(k): _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def write_json(path: Path | str, obj: Any) -> str:
    """Write ``obj`` as strict JSON atomically (a sibling temporary file, then a rename) and return its sha256."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(target.name + ".partial")
    text = json.dumps(_clean(json.loads(json.dumps(obj, default=_json_default))), indent=1, sort_keys=False, allow_nan=False)
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    os.replace(tmp, target)
    return sha256_file(target)


def load_tolerances(path: Path | str) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def compare(a: Any, b: Any, entry: dict[str, Any]) -> tuple[bool, Any]:
    """Compare two paths' results under one TOLERANCES.json entry; returns (agree, the difference recorded)."""
    how = entry["compare"]
    if how == "exact":
        return a == b, None if a == b else {"a": a, "b": b}
    if a is None or b is None:
        return a is None and b is None, {"a": a, "b": b}
    if how == "exact_membership_rel_values":
        if len(a) != len(b):
            return False, {"len_a": len(a), "len_b": len(b)}
        worst = 0.0
        for x, y in zip(a, b):
            scale = max(abs(x), abs(y))
            d = abs(x - y)
            worst = max(worst, d / scale if scale > 0 else d)
        return worst <= entry["rel"], worst
    diff = abs(float(a) - float(b))
    scale = max(abs(float(a)), abs(float(b)))
    ok = False
    if "rel" in entry and diff <= entry["rel"] * scale:
        ok = True
    if "abs" in entry and diff <= entry["abs"]:
        ok = True
    if how == "abs" and diff <= entry["abs"]:
        ok = True
    return ok, {"abs": diff, "rel": diff / scale if scale > 0 else 0.0}
