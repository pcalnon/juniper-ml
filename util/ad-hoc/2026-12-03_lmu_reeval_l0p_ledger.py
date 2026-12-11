#!/usr/bin/env python3
"""
LMU skill-study reevaluation arc, line L0-P: the clause ledger (P1 to P14, J1 to J11) of juniper-recurrence's LMU
against Voelker, Kajic and Eliasmith (2019), and the disposition of the Overtoad's annotations, rendered from one source
with every quoted locator verified against the pinned, hash-checked files.

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-03
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc: line L0-P, the clause ledger)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md (Part 5: the specification);
         reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md (v1.3: PR-6.1, PR-6.2, PR-6.4, PR-0.7, PR-8.1; written against v1.0; v1.1 to v1.3 change none of these rules, but v1.1 adds PR-0.7 (18) to (20), v1.2 adds PR-0.7 (21) and v1.3 adds PR-0.7 (22));
         notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md (the L0 note);
         util/ad-hoc/2026-12-03_lmu_reeval_l0p_annotations.py (writes annotations/annotations.json, read here);
         util/ad-hoc/2026-12-03_lmu_reeval_pinned_env.py (activate(): the pre-registration and pin check)

What it does
------------
``run`` (the only subcommand):

1. calls ``activate()`` with the Phase-1 pre-registration's path and the sha256 this script checks
   (refusing on a mismatch: PR-8.1) and the pin check (PR-8.2); refuses too when a fetched code-of-record file (K0,
   ``abr/keras-lmu`` at 16ff3d40) or the HiPPO paper differs from the sha256 recorded when it was fetched;
2. verifies every locator of every ledger row: a code, design-record, harness or K0 locator's quote must be a substring
   of the cited line of the cited file (the pinned model, the installed juniper-recurrence 0.8.1 app files, this
   checkout's notes, K0's fetched files, K0's notebooks by cell and line); a paper or HiPPO quote must occur in the
   extracted text after whitespace is collapsed (its line is recorded). Any miss stops the run;
3. re-derives two items that the numeric checks N1 to N8 do not cover, from equation (2) written independently here
   (never imported from the model): the numerical abscissa of A and the 2-norm of expm(A h), which decide the
   docstring's "Abar is a contraction" (row J11b), and the paper's theta*omega/d at the study's default operating
   points (row P12's operating-regime lead);
4. writes ``ledger.json`` and ``ledger.md`` under reports/2026-12-03_lmu-skill-reevaluation/l0/, and
   ``annotations/disposition.md`` from ``annotations/annotations.json`` and the readings recorded below (every group
   and every stroke must be dispositioned, or the run stops); and the summary-table fragment for the L0 note under
   tmp/reeval/l0p/.

Grades that need line L0-N's numbers (N1 to N8) were written as "pending <check>" with the rule that would decide them,
before any of those numbers was read (COMMON_RULES; PR-0.5). At assembly, after line L0-N finished, ``load_l0n()``
hash-verifies L0-N's outputs against its ``checks_summary.md``, asserts every fact a decision rests on, and each row
keeps its rule verbatim beside the result and the decision; anything decided beyond a rule is labelled POST HOC.

Run from the checkout root (the pinned interpreter, bytecode off):

    PYTHONDONTWRITEBYTECODE=1 /opt/miniforge3/envs/JuniperCascor1/bin/python -B \\
        util/ad-hoc/2026-12-03_lmu_reeval_l0p_ledger.py run
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import importlib.util
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
HELPER = REPO / "util" / "ad-hoc" / "2026-12-03_lmu_reeval_pinned_env.py"

#: The Phase-1 pre-registration this script checks (v1.3; written against v1.0; PR-0.3, PR-8.1).
PREREG_PATH = "reports/2026-12-03_lmu-skill-reevaluation/preregistration_phase1.md"
PREREG_SHA256 = "05304d7e9b6e471806c21810c4016af0f034219266483d5d8620d4faf69c859b"
PREREG_VERSION = "v1.3"

OUT_DIR = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "l0"
ANNOT_DIR = OUT_DIR / "annotations"
SCRATCH = REPO / "tmp" / "reeval" / "l0p"
PAPER_PDF = REPO / "papers" / "NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper.pdf"
ANNOTATED_PDF = REPO / "papers" / "NeurIPS-2019-legendre-memory-units-continuous-time-representation-in-recurrent-neural-networks-Paper_annotated.pdf"
PAPER_TXT = REPO / "tmp" / "reeval" / "papers" / "lmu2019.txt"
K0_DIR = SCRATCH / "ext" / "k0"
HIPPO_DIR = SCRATCH / "ext" / "hippo"

#: K0, the paper's code of record: branch ``paper`` of ``abr/keras-lmu`` at this commit (read through the GitHub API).
K0_COMMIT = "16ff3d403afda4e857f99136a4a2b832d61eff87"
#: sha256 of each fetched file when it was fetched (2026-12-03); the run refuses if a file differs.
FETCHED_SHA256 = {
    "k0/lmu_lmu.py": "144c49c9ee02bd3aaf2c38b08a3bea5732f7994759eb1a22324f8f631246865b",
    "k0/experiments_capacity.ipynb": "8277d6e810fb86cea5dfe8e2d937139558a1a3a49b1bef0bb1d43fe89c501866",
    "k0/experiments_psMNIST-standard.ipynb": "15b251693e4d7a65b2c838845c5abc8e4b51a34441f5aa69a0dbe3422c4ee802",
    "hippo/hippo_2008.07669.pdf": "c207f881aa09c2b81e32bd7d882185b75b6e0cb206f45e2d10a15813aabd1827",
}
FETCHED_FROM = {
    "k0/lmu_lmu.py": f"GitHub API, repos/abr/keras-lmu/contents/lmu/lmu.py?ref={K0_COMMIT}",
    "k0/experiments_capacity.ipynb": f"GitHub API, repos/abr/keras-lmu/contents/experiments/capacity.ipynb?ref={K0_COMMIT}",
    "k0/experiments_psMNIST-standard.ipynb": f"GitHub API, repos/abr/keras-lmu/contents/experiments/psMNIST-standard.ipynb?ref={K0_COMMIT}",
    "hippo/hippo_2008.07669.pdf": "https://arxiv.org/pdf/2008.07669 (Gu, Dao, Ermon, Rudra and Re 2020, HiPPO); text by pdftotext -layout into hippo/hippo.txt",
}

#: Design-record and other repository documents cited by the rows (sha256 recorded in the output).
CITED_DOCS = [
    "notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md",
    "notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md",
    "notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md",
    "notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.1.0.md",
    "notes/JUNIPER_2026-12-01_JUNIPER-RECURRENCE_LMU-EQUITIES-SKILL-STUDY.md",
    "notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-SKILL-STUDY-REEVALUATION-PLAN.md",
    "util/ad-hoc/2026-12-01_lmu_equities_harness.py",
]

#: Line L0-N's outputs: its checks_summary.md lists each with its sha256, and the run refuses if a file differs from it.
L0N_SUMMARY = OUT_DIR / "checks_summary.md"
#: L0-N's decision rules (written before any N1 to N8 result), as checks_summary.md records them.
L0N_DECISION_RULES = REPO / "tmp" / "reeval" / "l0n" / "DECISION_RULES.md"
L0N_DECISION_RULES_SHA256 = "9f043451efd2eddb69c60eeb823e983e80de024c6a6ec21816ba77b485879e07"

VERDICTS = ("FAITHFUL", "EXTENSION", "DELIBERATE-OMISSION", "UNDOCUMENTED-DEVIATION", "DEFECT", "DOC-DEFECT")
GRADES = ("HIGH", "MEDIUM", "LOW", "NONE")


def sha256_file(path: Path | str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def rel(path: Path | str) -> str:
    resolved = Path(path).resolve()
    return resolved.relative_to(REPO).as_posix() if resolved.is_relative_to(REPO) else str(resolved)


def utc_now() -> str:
    return _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_pinned() -> Any:
    spec = importlib.util.spec_from_file_location("lmu_reeval_pinned_env", HELPER)
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load {HELPER}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


# ---------------------------------------------------------------------------------------------------------------------
# locator constructors (``src`` names the file family the verifier resolves)


def pin(file: str, line: int, quote: str) -> dict[str, Any]:
    """A line of the pinned juniper-recurrence-model 0.6.0 source (``juniper_recurrence_model/<file>``)."""
    return {"src": "pin", "file": file, "line": line, "quote": quote}


def app(file: str, line: int, quote: str) -> dict[str, Any]:
    """A line of the installed juniper-recurrence 0.8.1 wheel's app source (``juniper_recurrence/<file>``)."""
    return {"src": "app", "file": file, "line": line, "quote": quote}


def doc(file: str, line: int, quote: str) -> dict[str, Any]:
    """A line of a file in this checkout (a design-record note, the study, the study harness)."""
    return {"src": "repo", "file": file, "line": line, "quote": quote}


def paper(where: str, quote: str) -> dict[str, Any]:
    """A passage of the paper (Voelker, Kajic and Eliasmith 2019), checked in its extracted text."""
    return {"src": "paper", "where": where, "quote": quote}


def k0(line: int, quote: str) -> dict[str, Any]:
    """A line of K0's ``lmu/lmu.py`` at 16ff3d40."""
    return {"src": "k0", "file": "lmu/lmu.py", "line": line, "quote": quote}


def k0nb(notebook: str, cell: int, line: int, quote: str) -> dict[str, Any]:
    """A line of a code cell of one of K0's notebooks at 16ff3d40 (cell and line counted from 0)."""
    return {"src": "k0nb", "file": f"experiments/{notebook}", "cell": cell, "line": line, "quote": quote}


def hippo(where: str, quote: str) -> dict[str, Any]:
    """A passage of Gu et al. (2020), HiPPO, checked in its extracted text."""
    return {"src": "hippo", "where": where, "quote": quote}


DESIGN = "notes/JUNIPER_2026-06-14_JUNIPER-RECURRENCE_MODEL-DETAILED-DESIGN.md"
WS4 = "notes/JUNIPER_2026-06-15_JUNIPER-RECURRENCE_WS4-MODEL-BUILD-PLAN.md"
AUDIT = "notes/JUNIPER_2026-06-24_JUNIPER-RECURRENCE_FULL-AUDIT.md"
RELNOTES = "notes/releases/RELEASE_NOTES_juniper-recurrence-model_v0.1.0.md"
HARNESS = "util/ad-hoc/2026-12-01_lmu_equities_harness.py"
VARSTEP = "units/lmu_varstep.py"


# ---------------------------------------------------------------------------------------------------------------------
# the ledger rows (plan Part 5, Method 1). Verdicts by PR-6.1, grades by PR-6.2; each grade names the PR-6.2 clause it
# rests on (clause 1: the difference changes the memory, the readout's inputs or outputs, or the drive timing beyond
# N3's ADEQUATE gate at the study's operating points; clause 2: N8's rule finds a study statement changed; clause 3:
# an omission whose cost L4 or L5 must measure for E2 or E3). "n/a" marks a FAITHFUL row: there is no difference to
# grade. A row with sub-items carries its worst sub-item's verdict (DEFECT > UNDOCUMENTED-DEVIATION > DOC-DEFECT >
# DELIBERATE-OMISSION > EXTENSION > FAITHFUL), and every sub-item carries its own.

P_ROWS: list[dict[str, Any]] = [
    {
        "id": "P1",
        "clause": "Equation (1): theta m'(t) = A m(t) + B u(t), a scalar input u and a state m in R^d",
        "paper": [paper("section 2, equation (1), page 2", "θṁ(t) = Am(t) + Bu(t)"), paper("section 2, page 2", "where m(t) ∈ Rd is a state-vector with d dimensions")],
        "code": [pin(VARSTEP, 8, "theta * m'(t) = A @ m(t) + B * u(t)"), pin(VARSTEP, 89, "z_i      = lambda_i * dt / theta"), pin(VARSTEP, 121, "z = self.lam * (dt / self.theta)"), pin(VARSTEP, 126, "Bbar = (self.V * fac) @ self.VinvB"), pin(VARSTEP, 171, "this is the per-feature identity")],
        "design": [doc(DESIGN, 263, "obeys `θ·ṁ = A·m + B·u`")],
        "verdict": "FAITHFUL",
        "evidence": "The system integrated is equation (1) with A and B divided by theta: every step evaluates exp(A dt/theta) and A^-1 (exp(A dt/theta) - I) B through the eigenvalues (lines 89 to 91, 121 to 126), the exact zero-order hold of theta m' = A m + B u (theta cancels in Bbar: the design record's section 3.2). Each memory channel has one scalar drive (line 171; the read-in is P8's). How accurately the eigen route computes this is J2's: within N3's gates only to d 19 (the study's d 24 and d 32 fail), a failure counted once, in J2, as J11c's is, so this row's FAITHFUL is of the mathematics.",
        "checks": ["N3"],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL: no difference to grade (the numerics are graded in J2).",
        "study": [],
    },
    {
        "id": "P2",
        "clause": "Equation (2): the entries of A and B, indices 0 to d-1",
        "paper": [paper("section 2, equation (2), page 2", "aij = (2i + 1)"), paper("section 2, equation (2), page 2", "bi = (2i + 1)(−1)i , i, j ∈ [0, d − 1]")],
        "code": [pin(VARSTEP, 72, "B[i, 0] = (2 * i + 1) * ((-1) ** i)"), pin(VARSTEP, 74, "A[i, j] = (2 * i + 1) * (-1.0 if i < j else (-1.0) ** (i - j + 1))")],
        "design": [doc(DESIGN, 188, "equivalently the HiPPO-LegT operator, Gu et al. 2020")],
        "verdict": "FAITHFUL",
        "evidence": "Line 74 is equation (2)'s a_ij case for case (-1 for i < j, (-1)^(i-j+1) for i >= j, times 2i + 1) and line 72 its b_i, for i and j from 0 to d - 1 (lines 71 and 73). N1 checks exact equality for d 1 to 64 against an independent transcription.",
        "checks": ["N1"],
        "pending": [{"check": "N1", "rule": "FAITHFUL stands if N1 passes (exact equality); otherwise DEFECT, graded HIGH (the matrices enter every operating point: PR-6.2 clause 1).", "result": "N1 PASS: every entry of A and B equals equation (2) exactly for d 1 to 64, by two independent implementations (n1_matrices.json).", "decision": "FAITHFUL stands."}],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL (N1).",
        "study": [],
    },
    {
        "id": "P3",
        "clause": "Equation (3): decoding u(t - theta') through the shifted Legendre polynomials",
        "paper": [paper("section 2, equation (3), page 2", "0 ≤ θ0 ≤ θ, Pi (r) = (−1)i"), paper("section 2, page 2", "shifted Legendre polynomial [32]")],
        "code": [pin(VARSTEP, 239, "``w[i] = P_i(2*rho - 1)``"), pin(VARSTEP, 240, "(0 = now, 1 = the full window ago)"), pin(VARSTEP, 242, "x = 2.0 * float(rho) - 1.0"), pin(VARSTEP, 243, "Legendre.basis(i)(x)")],
        "design": [],
        "verdict": "DEFECT",
        "evidence": "decode_weights(rho) evaluates the standard Legendre P_i at 2 rho - 1, which is equation (3)'s shifted polynomial at r = rho = theta'/theta (the shifted Legendre polynomial of degree i is P_i(2r - 1)); rho = 0 reads the present (weights (-1)^i) and rho = 1 the full window. N2 checks the transfer function with decode_weights(1.0) against the [d-1/d] Pade approximant and with decode_weights(0.0) against 1 + O(s^d). The formula is the paper's, and the paper's mathematics passes N2 exactly; what fails is the float evaluation at rho = 0, which numpy's Legendre series rounds (the exact weights (-1)^i are not returned from d 5). The decoder is not on the regressor's prediction path: the readout is fitted (J6), so equation (3) shapes no study prediction.",
        "checks": ["N2"],
        "pending": [{"check": "N2", "rule": "FAITHFUL stands if N2 passes; otherwise DEFECT, graded LOW (decode_weights enters no study cell's prediction: PR-6.2's LOW, 'any other difference in what the code computes').", "result": "N2 (n2_transfer_function.json): the paper's mathematics passes exactly for d 1 to 64; the model's decode_weights(1.0) passes the float gate (at most 6.0e-16 per coefficient); the pre-stated exactness of the model's float decode_weights(0.0) fails from d 5, so N2's pass is false. POST HOC (L0-N's): per weight that error is at most 2.3e-14.", "decision": "By the rule: N2 did not pass, so DEFECT, graded LOW. The post hoc per-weight reading, under which the row would stay FAITHFUL (it grades weights; PR-6.3's float alternative grades the transfer function's coefficients, and on them the float decoder fails too: orders 1 to d - 1 come out 2.6e-19 where they are exactly 0, and order d's relative error is 2.0e-10 at d 12 and 289 at d 32, N2's post hoc fields, so DEFECT follows under both of N2's criteria), is reported and not used; flagged for the result review. Result review: DEFECT, LOW stands (lanes A and R: the pre-stated rules give DEFECT under both of N2's criteria, and PR-6.3's per-coefficient gate on the transfer function fails too, order d's relative error exceeding 1e-12 from d 9). Recorded dissent (lane L, L0R-L-1): FAITHFUL, because the per-weight deviation is at most 8.0e-15 (to d 32), PR-6.3 states its float64 alternative for N2 as a whole, and the exactness the rule demands of the theta' = 0 float decoder is stricter than float64 permits for it; the relevance is LOW either way."}],
        "grade": "LOW",
        "grade_reasoning": "By the rule fixed before N2's result: a difference in what the code computes that enters no study cell's prediction (PR-6.2's LOW).",
        "study": [],
        "routes": "E1 (PR-6.4: a DEFECT graded LOW; the HIGH DEFECTs J2 and J6 decide E1's presence)",
        "issue": "the merged docstring issue, ISSUES_TO_FILE.md item 5 (tmp/reeval/l0p/)",
    },
    {
        "id": "P4",
        "clause": "Equation (4): m_t = Abar m_{t-1} + Bbar u_t, the drive's timing",
        "paper": [paper("section 2, equation (4), page 2", "mt = Āmt−1 + B̄ut")],
        "k0": [k0(193, "u = (K.dot(inputs, self.input_encoders) +"), k0(197, "m = m + K.dot(m, self.AT) + K.dot(u, self.BT)"), k0(199, "h = self.hidden_activation("), k0(202, "K.dot(m, self.memory_kernel))")],
        "code": [pin(VARSTEP, 161, "m = Abar @ m + Bbar * u[k - 1]"), pin(VARSTEP, 232, "gain[:, :, None] * u[:, k - 1, :][:, None, :]"), pin(VARSTEP, 132, "Zero-order-hold convention: ``u[k-1]`` is held constant across the interval"), pin(VARSTEP, 84, "m_{k+1} = Abar(dt) @ m_k + Bbar(dt) * u_k"), pin("model.py", 130, "np.asarray(seq_lengths, dtype=int) - 1"), pin("model.py", 137, "return np.full(n, n_steps - 1, dtype=int)")],
        "design": [doc(DESIGN, 270, "m_{k+1} = Ā(Δt) · m_k + B̄(Δt) · u_k"), doc(DESIGN, 340, "u[k-1] held across (t[k-1], t[k]] of length dt[k]"), doc(WS4, 110, "(VinvB ⊙ u[:, k-1, :])")],
        "verdict": "UNDOCUMENTED-DEVIATION",
        "evidence": "Equation (4) adds u_t to the state that step t produces, and K0's cell does the same: it forms u from the current input, updates m, and only then lets the hidden state read the updated m (lmu.py lines 193 to 202). The model's step k adds u[k-1] (lines 161 and 232), so on a constant grid its state at step k is equation (4)'s state at step k - 1, and the state read at the last valid step (model.py lines 130 and 137) holds u[0..L-2]: the window's last observation never reaches the readout. On variable gaps the model holds u[k-1] over (t[k-1], t[k]] (units/lmu_varstep.py line 132), where equation (4)'s natural generalisation holds u[k] over that interval. The code's documentation states this as its own convention (units/lmu_varstep.py lines 84 and 132 to 134), and the design record states the same update (detailed design sections 3.2 and 3.5; WS4 plan section 4) without referring to equation (4) or to the difference, so no citation makes the difference deliberate: by PR-6.1's last sentence an UNDOCUMENTED-DEVIATION, not a DEFECT. Two statements could be read as claiming the standard LMU's timing: the module docstring (units/lmu_varstep.py lines 14 to 17: 'The only change needed for irregularly-sampled data is to evaluate them at the actual per-step gap') and the detailed design's section 3.2 (line 275, quoted for J1). Read so, they are the one basis for a DEFECT reading, under which PR-7.5 would credit the ALIGNMENT factor to E1 instead of E3. Both speak of Abar and Bbar ('them') and of what irregular sampling needs, not of which sample drives a step, and the documentation states the u[k-1] convention as the code's own (units/lmu_varstep.py lines 84 and 132 to 134), which PR-6.1's last sentence makes decisive: the verdict stands (result review, lanes L and A), and the counter-reading is recorded as the review's open question for S. The sentence is itself false, since the drive's pairing differs too (J11f). It changes the drive, not the architecture: E3 by PR-6.4, with the ALIGNMENT factor credited to E3 (PR-7.5).",
        "checks": ["N5"],
        "pending": [{"check": "N5", "rule": "the measured state at the readout for an impulse at the readout step (exactly zero) and the step before (non-zero), and the DC group delays, are reported from N5; the verdict and grade do not depend on them.", "result": "N5 PASS (n5_drive_timing.json): an impulse at the readout step leaves the readout state exactly 0 and one at the step before does not, in every case (no seq_lengths; seq_lengths with zero-gap padding; a readout mask); the DC group delay of the theta' = theta decoder is theta + 0.5 steps under the model's drive and theta - 0.5 under equation (4)'s (within 0.16 steps at theta 5 and 0.012 at theta 91; closed form and direct summation agree within 1e-9).", "decision": "UNDOCUMENTED-DEVIATION and HIGH stand; N5 measures the code half of O3 exactly."}],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: the drive timing differs by one whole step at every operating point (an impulse at the readout step leaves the state exactly zero), far beyond any numeric gate; not clause 3, which concerns omissions: its cost is the ALIGNMENT factor L5 measures for E3 (PR-7.5), and L4's C3, C4 and C5 rung 1 compare the two drives.",
        "study": ["A.2 (found)", "A.5 H2", "Part D (returns: alignment current changes no outcome; rff/1.0 -0.0948 to -0.1033)", "F.2 (volatility: +0.010 to +0.030 cv_r2; dm_t lower on 12 of 12 datasets for ret_range and absret)"],
        "routes": "E3 (PR-6.4; ALIGNMENT credited to E3 by PR-7.5, since O3 is not graded a DEFECT)",
        "issue": "juniper-recurrence#247 (R3: an opt-in alignment; the adjacent arc's)",
    },
    {
        "id": "P5",
        "clause": "Equation (5) and its text: Euler, zero-order hold, and the step relative to theta",
        "paper": [paper("section 2, equation (5), page 2", "Ā = (∆t/θ) A + I, B̄ = (∆t/θ) B."), paper("section 2, page 2", "zero-order hold (ZOH) as well as those that can"), paper("section 3, page 3", "Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)")],
        "k0": [k0(56, "method='zoh',"), k0(110, "self._realizer_result.realization, dt=1., method=method)")],
        "code": [pin(VARSTEP, 89, "z_i      = lambda_i * dt / theta"), pin(VARSTEP, 122, "Abar = (self.V * np.exp(z)) @ self.Vinv"), pin(VARSTEP, 126, "Bbar = (self.V * fac) @ self.VinvB"), pin(VARSTEP, 226, "z = lam * (dt[:, k][:, None] / self.theta)")],
        "design": [doc(DESIGN, 267, "(zero-order hold), the **exact** discrete update is:")],
        "verdict": "FAITHFUL",
        "evidence": "The paper's experiments discretise by zero-order hold (section 3; K0 calls cont2discrete(..., dt=1., method='zoh'), lmu.py lines 56 and 110), with the step entering as dt/theta (equation (5)); Euler is the text's example, not what the experiments use. The model's step matrices are the zero-order hold of equation (1) at dt/theta (lines 89 to 91 and 122 to 126), computed through the eigendecomposition rather than an augmented-matrix exponential: the mathematics is the paper's, the numerics are J2's (within N3's gates only to d 19; the study's d 24 and d 32 fail, counted once, in J2), so this row's FAITHFUL is of the mathematics.",
        "checks": ["N3"],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL: no difference to grade (the numerics are graded in J2).",
        "study": [],
    },
    {
        "id": "P6",
        "clause": "The approximation error, O(theta omega / d)",
        "paper": [paper("section 2, Approximation Error, page 3", "approximation error in equation 3 scales as"), paper("section 2, Approximation Error, page 3", "where ω is the frequency of the input u that is to be committed to memory [38]")],
        "code": [pin(VARSTEP, 26, "Verified reference: the numerics here match ``util/ad-hoc/verify_delta_t_reference_code.py``"), pin(VARSTEP, 28, "delayed-sinusoid reconstruction ``e_reg`` ≈ 0.035 and grid-invariant"), pin(VARSTEP, 236, "def decode_weights(self, rho: float) -> np.ndarray:")],
        "design": [doc(DESIGN, 372, "`e_reg` is ZOH-floor-limited (not order-limited)")],
        "verdict": "FAITHFUL",
        "evidence": "No code enforces or changes the bound: it is a property of the matrices (P2) and the decoder (P3), which the model reproduces. The docstring's verification figures (lines 26 to 29) come from a delayed sinusoid on one sampling grid, which the design record itself calls ZOH-floor-limited (detailed design section 3.7): they measure the sampling, not the O(theta omega/d) error, and they come from a copy of the same algorithm. N6 sweeps theta omega/d at dt/theta <= 1e-3 and compares the model's reconstruction with the reference's. The design record's statement that the paper reports 'an O(d/sqrt(m)) delay-approximation error bound' is a different quantity (row X1).",
        "checks": ["N6"],
        "pending": [{"check": "N6", "rule": "FAITHFUL stands if the reference's error falls with d at fixed theta omega and the model's equals it within N3's gates for every d the study ran (d <= 32); a departure inside that range is J2's DEFECT (numerics), not P6's.", "result": "N6 (n6_delay_reconstruction.json): the model's reconstruction equals the reference's within ADEQUATE up to d 16 and FAITHFUL up to d 4 (worst 4.5e-6 at d 20; 0.7% to 25% at d 28 and 1.6% to 88% at d 32); the reference's error falls with d except at one pair (theta omega 8, theta' = theta, d 8 to 12: 0.799 to 0.823, where the memory resolves the signal at neither d); the docstring's e_reg 0.035 equals its grid's half-sample floor at every d from 4 to 24.", "decision": "The model's departure from d 20 lies inside the study's range and is, by the rule, J2's DEFECT, not P6's. The rule's first condition fails at one pair; it concerns one noise realisation of the reference, not the paper's mathematics: the exact LMU's expected error on the same flat band falls with d there (0.899 at d 8, 0.863 at d 10, 0.814 at d 12, by two paths in the L0 result review, lane A), and the code equals the reference at both d within ADEQUATE, so nothing in PR-6.1 makes the code other than FAITHFUL. The rule stated no outcome for that case: keeping FAITHFUL is decided after the result (POST HOC) and flagged for the result review. Result review: FAITHFUL stands, still POST HOC (lane L agrees; lane A re-grounds it as above)."}],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL (a property of the faithful matrices; the numerics are J2's).",
        "study": [],
    },
    {
        "id": "P7",
        "clause": "Equation (6): the hidden state h_t = f(W_x x_t + W_h h_{t-1} + W_m m_t)",
        "paper": [paper("section 2, equation (6), page 3", "ht = f (Wx xt + Wh ht−1 + Wm mt ) (6)"), paper("section 3.1, Figure 3, page 4", "LMU-0 (T=100)"), paper("section 3.1, page 4", "encoders eh and em , set ex = 1, and set the")],
        "code": [pin("model.py", 14, "Only the readout is trained."), pin("model.py", 150, "trajectory = self._memory.rollout_batch(X, dt)"), pin("model.py", 152, "return trajectory[np.arange(n), idx].reshape(n, n_features * self.d)"), pin("model.py", 271, '"n_units": 0,'), pin("readouts.py", 394, "phi = np.sqrt(2.0 / d_out) * np.cos(mz @ self._W + self._b)"), pin("_readout_mlp.py", 51, "r = self.act(self.fc2(self.act(self.fc1(z_m))))")],
        "design": [doc(DESIGN, 201, "The full LMU cell couples this linear memory to a (small) nonlinear hidden state; for the Δt-native regression model the trained parts are the **read-in**"), doc(WS4, 61, "**Only the readout is trained.**")],
        "verdict": "DELIBERATE-OMISSION",
        "evidence": "There is no hidden state h, no kernels W_x, W_h, W_m and no recurrence through a nonlinearity: the memory feeds the readout directly (model.py lines 150 to 152) and the topology has no hidden node (n_units 0, line 271). The RFF and MLP readouts are static nonlinear maps of the readout-step memory (readouts.py line 394; _readout_mlp.py line 51), not equation (6)'s recurrent h_t. The nearest paper configuration is section 3.1's LMU-0 (W_x, W_h, e_h, e_m disabled, e_x = 1, f the identity), of which the linear readout is a one-step reading, once per feature (J3). The design record names the paper's hidden state and keeps only a trained read-in and readout (detailed design section 2.2), and D-WS4-1 trains the readout alone.",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 3: an omission whose cost L4 must measure for E2 (C5 rung 5: a tanh hidden cell with W_x, W_h, W_m; L5's T2.1). Not measured by the study: no study cell has a hidden state, and the MLP readout appears in no study grid.",
        "study": [],
        "routes": "E2 (PR-6.4)",
    },
    {
        "id": "P8",
        "clause": "Equation (7): the encoders u_t = e_x^T x_t + e_h^T h_{t-1} + e_m^T m_{t-1}",
        "paper": [paper("section 2, equation (7), page 3", "ut = ex T xt + eh T ht−1 + em T mt−1"), paper("section 2, page 3", "where ex , eh , em are learned encoding vectors")],
        "code": [pin(VARSTEP, 171, "this is the per-feature identity"), pin(VARSTEP, 232, "gain[:, :, None] * u[:, k - 1, :][:, None, :]"), pin("model.py", 12, "D-WS4-1 — per-feature identity read-in.")],
        "design": [doc(WS4, 59, "**D-WS4-1 — Per-feature identity read-in.**"), doc(WS4, 60, "No trained read-in projection"), doc(WS4, 93, "- **Read-in**: identity (feature = its own scalar drive). No parameters.")],
        "verdict": "DELIBERATE-OMISSION",
        "evidence": "Each feature is its own memory's drive (u = x_f, lines 171 and 232), so e_x is a fixed one-hot per memory and e_h and e_m do not exist (no h, no memory feedback). D-WS4-1 makes this deliberate and supersedes the trained read-in of the detailed design's section 3.4 (line 297; row X3). With e_x = 1 per feature this is section 3.1's LMU-0 read-in, once per feature. The module docstring still says the read-in is trained (row J11d).",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 3: C5 rungs 4 (a trained input encoder), 6 (e_h) and 7 (e_m) measure its cost for E2. Not measured by the study: its prototypes changed the inputs, not a trained read-in (Part D).",
        "study": [],
        "routes": "E2 (PR-6.4)",
    },
    {
        "id": "P9",
        "clause": "Which parameters train (Abar, Bbar and theta are not trained in the paper's experiments)",
        "paper": [paper("section 2, page 3", "may be trained to adapt their time-scales"), paper("section 2, page 3", "although we do not require this in our experiments"), paper("section 3, page 3", "We find that Ā, B̄, θ do not require")],
        "k0": [k0(65, "trainable_A=False,"), k0(66, "trainable_B=False,")],
        "code": [pin(VARSTEP, 65, "on ``d`` — they are not learned and not data-dependent."), pin(VARSTEP, 176, "The memory matrices are never differentiated (C1-clean)"), pin("model.py", 181, "self.theta = theta if theta > 0 else float(n_steps)")],
        "design": [doc(DESIGN, 293, "| `A`, `B` (memory matrices) | **Fixed.** Depend only on order `d`. Not learned, not data-dependent. |")],
        "verdict": "FAITHFUL",
        "evidence": "Abar, Bbar and theta are fixed when the model is fitted (theta resolved once from the training fold's dt, or pinned) and never trained, as in the paper's experiments (section 3: they 'do not require training'; K0's trainable_A and trainable_B are False, lmu.py lines 65 and 66). What the paper trains and the model omits is P7's and P8's.",
        "checks": [],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL: no difference to grade.",
        "study": [],
    },
    {
        "id": "P10",
        "clause": "Initialisation (section 3)",
        "paper": [paper("section 3, page 3", "Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)"), paper("section 3, page 3", "We recommend equation 3 as"), paper("section 3, page 3", "initialized to em = 0 to ensure stability")],
        "k0": [k0(69, "memory_encoders_initializer=Constant(0),")],
        "code": [pin(VARSTEP, 111, "A, B = lmu_matrices(self.d)"), pin("readouts.py", 279, "self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)"), pin("_readout_mlp.py", 103, "torch.manual_seed(0 if random_seed is None else int(random_seed))")],
        "design": [],
        "verdict": "FAITHFUL",
        "evidence": "Abar and Bbar come from equation (2) and the zero-order hold (P2, P5), as section 3 initialises them. The readout is solved in closed form (readouts.py lines 262 to 279; the RFF readout, lines 396 to 405), so the paper's optional equation-(3) initialisation of W_m does not arise; the MLP readout (in no study grid) starts from PyTorch's default initialisation, seeded (_readout_mlp.py line 103). The remaining initialisers (e_m = 0, Xavier-normal W_x and W_h, LeCun-uniform e_x and e_h) belong to components the model omits (P7, P8); theta's choice is J7's.",
        "checks": [],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL for the components the model has; the differences are graded in P7, P8, J6 and J7.",
        "study": [],
    },
    {
        "id": "P11",
        "clause": "Training by backpropagation through time",
        "paper": [paper("section 3, page 3", "We use the Adam optimizer [20] with default hyperparameters, monitor"), paper("section 4, page 6", "using backpropagation to learn their coupling"), paper("abstract, page 1", "Backpropagation through the ODE solver allows each")],
        "code": [pin(VARSTEP, 176, "The memory matrices are never differentiated (C1-clean)"), pin("readouts.py", 279, "self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)"), pin("_readout_mlp.py", 139, "opt = torch.optim.Adam(net.parameters(), lr=self.lr, weight_decay=self.weight_decay)")],
        "design": [doc(DESIGN, 423, "no BPTT through the memory at all, since `A`/`B` are fixed."), doc(WS4, 96, "- **Readout**: closed-form least squares (optionally L2-regularized ridge) from")],
        "verdict": "DELIBERATE-OMISSION",
        "evidence": "Nothing is trained through time: no trained parameter sits upstream of the memory (P8, P9), the readout sees only the readout-step state, and it is solved in closed form (minimum-norm least squares, or ridge or GCV on the train-fold-standardised block; the RFF readout likewise). Only the optional MLP readout uses Adam (with weight decay and validation early stopping), on that one step. The paper trains end to end with Adam on unpenalised loss and keeps the best-validation model (section 3). The design record omits backpropagation through time deliberately (detailed design section 5.2) and makes the closed-form readout the single trained surface (WS4 plan section 3).",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 3: L4's C5 ladder measures it for E2 through rungs 4 to 7, which train through the memory (the plan's C5: backpropagation through time is not a rung); rungs 3 and 3' measure the solver and the paper's training regime, which the plan credits to the solver and the regularisation regime, not to E2 (on the study's data the regularisation regime decides cv_r2, its D). The study measured the readout's regularisation (C.1, C.2, D, E), not training through time.",
        "study": ["C.1", "C.2", "Part D", "Part E (the readout's regularisation, not BPTT)"],
        "routes": "E2 (PR-6.4)",
    },
    {
        "id": "P12",
        "clause": "The choice of d and theta per task (sections 3.1 to 3.3)",
        "paper": [paper("section 3, page 3", "time-scale θ is initialized based on prior knowledge of the task"), paper("section 3.1, page 4", "100 dimensions for the memory."), paper("section 3.1, page 4", "The LMU solves this task near-perfectly, since θω = 10"), paper("section 3.2, page 5", "We set θ = 784 s with ∆t = 1 s"), paper("section 3.3, page 6", "We set θ = 4 time-steps, and"), paper("section 3.3, page 6", "did not try any other values of θ or d")],
        "k0": [k0nb("capacity.ipynb", 2, 60, "theta=sequence_length / self.data_length_factor - 0.5,  # nengolib/issues/169"), k0nb("psMNIST-standard.ipynb", 6, 5, "order=256,"), k0nb("psMNIST-standard.ipynb", 6, 6, "theta=n_pixels,")],
        "code": [pin("model.py", 93, "d: int = 16"), pin("model.py", 180, "theta = float(np.median(np.sum(np.asarray(window_dt, dtype=float), axis=1)))"), app("routers/crossval.py", 100, "d = req.d if req.d is not None else settings.default_d"), app("routers/crossval.py", 101, "theta = req.theta if req.theta is not None else settings.default_theta")],
        "design": [doc(DESIGN, 296, "`d ≈ 4…64`")],
        "verdict": "FAITHFUL",
        "evidence": "d and theta are per-model hyperparameters the caller sets per task, as the paper sets them per task; the model's defaults are d 16 and theta the median window span (J7). The paper sets theta to the sequence its task summarises (section 3.1: T steps, which K0's notebook sets to T - 0.5 for the drive's alignment; section 3.2: 784, the pixel count; section 3.3: 4 steps, untuned) and chooses d against theta omega (section 3.1: theta omega = 10, much less than d = 100). The study ran d 1 to 32, and theta data-driven (44 calendar days at look-back 32, 91 at look-back 64: its F.2) or pinned from 3 to 365 days (C.2, F.2). What that operating point means against the paper's theta omega/d is the lead in derivations.regime (not a code difference).",
        "checks": ["N6", "N7"],
        "pending": [{"check": "N6, N7", "rule": "the operating-regime lead (derivations.regime) is an order-of-magnitude reading of the paper's O(theta omega/d); N6 measures the reconstruction error against theta omega/d and N7 tabulates each study cell's theta and d. It decides no verdict here; it is passed to L2 and E3.", "result": "N7 (n7_operating_points.json): 44 datasets, gaps of 1, 2, 3 or 4 calendar days, 97 (d, theta, look-back) tables and 276 distinct (d, dt, theta) points. N6: at theta omega 8 the memory resolves the signal at neither d 8 nor d 12 (reconstruction error about 0.8).", "decision": "FAITHFUL stands; the lead passes to L2 and E3 with N7's tables."}],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL: the code leaves d and theta to the caller per task, as the paper does.",
        "study": ["C.2 (theta 5 to 365 and d 1 to 32 at RFF ridge 1.0: no trend)", "F.2 (volatility: d optimum in 2 to 8; theta plateau 10 to 63 days)"],
    },
    {
        "id": "P13",
        "clause": "Section 4's characteristics: linear-nonlinear processing; the d against n trade-off; optimality, uniqueness and the perturbation result; scalability to d = 10,240",
        "paper": [paper("section 4, page 6", "Linear units maximize the information capacity of dynamical sys"), paper("section 4, page 6", "d and n can be set independently to trade storage for parameters"), paper("section 4, page 6", "we reran the psMNIST benchmark with the diagonals of Ā perturbed by"), paper("section 4, page 7", "Equations 1 and 2 have been scaled to d = 10,240 to accurately maintain information")],
        "code": [pin("model.py", 271, '"n_units": 0,'), pin(VARSTEP, 58, "Practical range ~4..64;"), pin(VARSTEP, 112, "lam, V = np.linalg.eig(A)")],
        "design": [doc(DESIGN, 201, "The full LMU cell couples this linear memory to a (small) nonlinear hidden state"), doc(DESIGN, 356, "**Keep `d ≲ 64`.**"), doc(DESIGN, 531, "| Eigenvector conditioning at large `d` | Low | `d ≲ 64`; Padé scaling-squaring fallback (§3.6) |")],
        "verdict": "DELIBERATE-OMISSION",
        "evidence": "Section 4's linear-nonlinear coupling and its d against n trade-off presuppose n nonlinear hidden units trained by backpropagation; the model has none (n_units 0), by the design record's choice (P7, P11). Optimality and uniqueness are properties of (A, B) and the shifted Legendre basis, which the model inherits (P2, P3). The perturbation result has no code counterpart, but it bears on J2: the paper's own LMU degraded when Abar's diagonal was perturbed by 1e-3 and fell to chance at 1e-2 (psMNIST, theta 784 steps), and the eigen route's rounding error is such a perturbation. Scalability: the paper reaches d = 10,240 with an O(d) realisation that exploits (A, B)'s structure (its Figure 6); the eigen route is confined to d up to about 64 by the design record (sections 3.6 and 7.2), which names a scaling-and-squaring fallback for larger d that the code does not implement (the code also does not refuse d > 64: J11c).",
        "checks": ["N1", "N2", "N3"],
        "subitems": [
            {"id": "P13a", "item": "linear-nonlinear processing; the d against n trade-off", "verdict": "DELIBERATE-OMISSION", "note": "no hidden units (n = 0): P7, P11; detailed design section 2.2; D-WS4-1"},
            {"id": "P13b", "item": "optimality and uniqueness", "verdict": "FAITHFUL", "note": "inherited from P2 and P3: N1 passes and N2 passes the paper's mathematics exactly"},
            {"id": "P13c", "item": "the perturbation result", "verdict": "n/a (no code counterpart)", "note": "the model does not perturb Abar. Context for J2: the eigen route's step-matrix error at the study's d 32 is 0.11 normwise (N3), against the paper's additive 1e-3 (sub-optimal) and 1e-2 (chance) on Abar's diagonal; the measures differ, so this is context, not a measurement"},
            {"id": "P13d", "item": "scalability to d = 10,240", "verdict": "DELIBERATE-OMISSION", "note": "d limited to about 64 by the design record (sections 3.6, 7.2); the O(d) realisation is not implemented, and neither is the fallback section 3.6 names for larger d (Pade scaling-and-squaring of M dt, with a documented error bound): the record planned large-d support there rather than omitting it, so that gap is the code against the design record, outside the study's d (at most LOW; result review, lane A)"},
        ],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 3 (P13a): the coupling's cost is what L4's C5 rungs 5 to 7 measure for E2. P13d is outside the study's operating points (d <= 32).",
        "study": [],
        "routes": "E2 (PR-6.4)",
    },
    {
        "id": "P14",
        "clause": "Stacking layers (section 3.3)",
        "paper": [paper("section 3.3, page 6", "Each model stacks 4 layers and contains"), paper("section 2, page 3", "Each layer maintains its own hidden state and")],
        "code": [pin("model.py", 150, "trajectory = self._memory.rollout_batch(X, dt)"), pin("model.py", 268, '{"src": "memory", "dst": "output", "recurrent": False},')],
        "design": [doc(DESIGN, 201, "Memory order `d` is the single principled capacity knob"), doc(WS4, 67, "**D-WS4-3 — Standalone scope.**")],
        "verdict": "UNDOCUMENTED-DEVIATION",
        "evidence": "One memory stage feeds the readout; there is no second LMU layer and no way to configure one. The paper stacks four layers only in its Mackey-Glass model (section 3.3), its one forecasting task; its capacity and psMNIST models are single layers. No design-record citation addresses stacking LMU layers: the nearest, 'Memory order d is the single principled capacity knob' (detailed design section 2.2), concerns how capacity grows, not depth, and D-WS4-3 defers a grown-cascade form, a different construction. So no citation makes the omission deliberate (PR-6.1); it omits a component of the paper's architecture for that task: E2 by PR-6.4.",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 3: an omission whose cost L5 must measure for E2: T2.1 runs K1 in the paper's four-layer Mackey-Glass configuration against the model's readouts (the plan's Part 10); L4's C5 has no stacking rung. Not measured by the study.",
        "study": [],
        "routes": "E2 (PR-6.4)",
    },
]

#: The pending rule J2 is graded by (fixed before any N3, N4 or N8 number is read).
J2_RULE = (
    "Verdict: DEFECT if N3 or N4 grades DEFECT (a normwise relative error above 1e-6, or a graded column's signal-relative error above 1e-6) at any d the code documents as practical (4 to 64, lmu_varstep.py line 58) or at any (d, theta, dt) of a study cell (N7, cell_grades.json); otherwise FAITHFUL (within the gates). "
    "Grade (PR-6.2): HIGH if DEFECT at a (d, theta, dt) of a study cell, or if N8's PR-6.5 rule finds a study statement changed; MEDIUM if above 1e-12 but within 1e-6 at a study cell, or DEFECT only outside the study's cells but at d <= 64; LOW if above 1e-12 only outside the study's cells and within 1e-6 at every d <= 64; a DEFECT at d 100 alone (outside the documented range) is LOW."
)

J_ROWS: list[dict[str, Any]] = [
    {
        "id": "J1",
        "clause": "The variable-step zero-order hold (Approach C)",
        "paper": [paper("section 2, page 2", "adapt their internal time-steps [9]."), paper("section 3.2, page 5", "We set θ = 784 s with ∆t = 1 s")],
        "code": [pin(VARSTEP, 14, "Approach C — the irregular-Δt win."), pin(VARSTEP, 16, "evaluate them at the *actual* per-step gap ``dt_k``"), pin(VARSTEP, 121, "z = self.lam * (dt / self.theta)"), pin(VARSTEP, 226, "z = lam * (dt[:, k][:, None] / self.theta)")],
        "design": [doc(DESIGN, 275, "the only change for irregular sampling is to evaluate them at the actual gap `Δt_k`"), doc(WS4, 145, "the per-step ZOH gap")],
        "verdict": "EXTENSION",
        "evidence": "Each step's Abar and Bbar are the zero-order hold of equation (1) over that step's real gap (lines 121 and 226); at a constant gap this is the paper's fixed-step zero-order hold (P5), so nothing the paper defines changes, and the design record documents it (detailed design sections 2.4 and 3.2; WS4 plan sections 4 and 6). The paper's steps are uniform per task (section 3.2: dt = 1 s); its 'adapt their internal time-steps [9]' refers to learned steps, not irregular sampling.",
        "checks": ["N3", "N4", "N7"],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: at the study's operating points the gap varies (1, 3 and 4 calendar days and more: N7's dt distribution), and a 3-day step's Abar and Bbar differ from the unit step's by an O(1) factor, so the memory differs from a one-step-per-session discretisation at every weekend and holiday step. Its effect on skill was not isolated by the study (no fixed-step arm); the time unit itself is J8's.",
        "study": [],
    },
    {
        "id": "J2",
        "clause": "The eigendecomposition's numerics (juniper-recurrence#248)",
        "paper": [paper("section 3, page 3", "Equation 2 and ZOH are used to initialize the weights of the memory cell (Ā, B̄)")],
        "code": [pin(VARSTEP, 112, "lam, V = np.linalg.eig(A)"), pin(VARSTEP, 116, "self.Vinv = np.linalg.inv(V)"), pin(VARSTEP, 127, "return Abar.real, Bbar.real"), pin(VARSTEP, 223, "dtype=np.complex128"), pin(VARSTEP, 233, ".real.transpose(0, 2, 1)"), pin(VARSTEP, 58, "Practical range ~4..64;"), pin(VARSTEP, 59, "the eigenvector matrix of ``A`` becomes ill-conditioned for large ``d``.")],
        "design": [doc(DESIGN, 356, "**Keep `d ≲ 64`.**"), doc(DESIGN, 531, "| Eigenvector conditioning at large `d` | Low | `d ≲ 64`; Padé scaling-squaring fallback (§3.6) |"), doc(AUDIT, 225, "batched rollout matches the single-sequence oracle to ~1e-13.")],
        "verdict": "DEFECT",
        "evidence": "The step matrices and the rollout are formed through one eigendecomposition of the non-normal A (np.linalg.eig, then inv(V): lines 112 to 117), whose eigenvector matrix's conditioning grows with d (cond(V) 3.4e3 at d 8, 1.1e8 at d 16, 4.0e12 at d 24, 8.5e14 at d 32: N3); .real discards whatever imaginary residue rounding leaves (lines 127 and 233). The design record knows the risk (R-Delta-t-5: 'Keep d <~ 64') and grades it Low; the docstring calls d 4 to 64 practical. The full audit's 'batched rollout matches the single-sequence oracle to ~1e-13' compares two paths that share V and V^-1: a consistency check, not a correctness check (row X4). N3 graded the step matrices against an extended-precision reference, N4 the rollout (normwise and per column), G1 every study cell on its own inputs, and N8 recomputed every DEFECT cell with the reference memory.",
        "checks": ["N3", "N4", "N6", "N7", "N8"],
        "pending": [{"check": "N3, N4, N8", "rule": J2_RULE, "result": "N3 (n3_step_matrices.json): FAITHFUL to d 8, ADEQUATE d 9 to 19, DEFECT from d 20 (1.3e-6), 2.2e-4 at d 24, 9.5e-2 at d 32, 0.65 at d 64; at the study's 276 (d, dt, theta) points d 24 2.4e-4 and d 32 0.11 (DEFECT), d 16 5.5e-9 and d 12 1.8e-11 (ADEQUATE), d <= 8 FAITHFUL. N4 (n4_rollout.json): normwise DEFECT from d 19 (3.2e-4 at d 24, 0.21 at d 32), per column from d 8 (the constant 28.69 channel: 1.4e-6 at d 8, 1.5e-3 at d 16). G1 (cell_grades.json): 137 of the study's 1,004 cells DEFECT (674 of 4,960 records): every d 24 and d 32 cell, and 89 d 16 cells on near-constant columns (total_shares, cost_basis, week52_low, week52_high). N8 (n8_recompute.json): all 674 records reproduced bit for bit, then recomputed with the reference memory; PR-6.5 finds study statements changed (F.2's AAPL d 32 mean -0.0108 to +0.0019 (changed by this line's reading only: under PR-6.5 (b)'s count-or-direction test it holds); E.2's clamp-trio worst row becomes d 32 at -316.7 (the clamp readout's blow-up on the reference memory), so 'beat the pair on every d' holds on 9 of 10 d rows (13 of E.2's 20 rows; every theta row unchanged); 13 of the affected 12-dataset means move beyond the margin (12 worse on the reference memory, one better: E.1's null_abstain at theta 5); 42 cells change, 23 by rule (c) and 19 by the blow-up rule); no A.6 outcome flips and no cv_r2 or pooled R2 crosses 0.", "decision": "Verdict DEFECT (N3 and N4 grade DEFECT inside d 4 to 64 and at study cells). Grade HIGH, on two clauses: DEFECT at the (d, theta, dt) of study cells (clause 1), and N8's rule finds study statements changed (clause 2)."}],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: the memory differs beyond the ADEQUATE gate at the study's d 24 and d 32 cells and, per column, at 89 of its d 16 cells (G1); clause 2: N8's statement-change rule (PR-6.5) finds study statements changed (E.2 and 13 group means; F.2's AAPL mean by this line's reading), though no A.6 outcome, no sign of cv_r2 and no d trend's argmax changes.",
        "study": ["C.2 and F.2 (the d sweeps, to d 32)", "Part E (the S4/S4b grids g04, g05)", "C.3 (mechanism 1's constant-column rounding level: J6c)"],
        "routes": "E1 (PR-6.4: a DEFECT graded HIGH, or N3 or N4 DEFECT at a study cell, makes E1's presence SUPPORTED)",
        "issue": "juniper-recurrence#248, with the extension in tmp/reeval/l0p/ISSUES_TO_FILE.md item 1 (from line L0-N's draft) and the near-constant-column finding as item 2 (a comment on #245)",
    },
    {
        "id": "J3",
        "clause": "One memory per feature with shared A, B, theta and an identity read-in (D-WS4-1)",
        "paper": [paper("section 6, page 8", "proposed a single memory cell per layer, but in theory one can have multiple independent memory"), paper("section 3.1, page 4", "encoders eh and em , set ex = 1, and set the")],
        "code": [pin(VARSTEP, 168, "Rolls ``F`` independent input channels through this *same* fixed LMU memory"), pin(VARSTEP, 171, "this is the per-feature identity"), pin("model.py", 152, "reshape(n, n_features * self.d)")],
        "design": [doc(WS4, 59, "**D-WS4-1 — Per-feature identity read-in.**"), doc(WS4, 94, "- **Memory**: `F` parallel order-`d` memories sharing one fixed eigendecomposition")],
        "verdict": "EXTENSION",
        "evidence": "F memories, one per input feature, share A, B and one theta, and the readout sees their concatenation, F d columns (240 at the default d 16 on the study's 15 inputs). The paper has one memory per layer, driven by a learned projection, and sketches several independent memories on different time-scales only as future work (section 6). Each memory alone is section 3.1's LMU-0 read-in (e_x = 1); the missing trained read-in is P8's, and one shared theta is a narrower form of section 6's sketch. Documented by D-WS4-1.",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: the readout's inputs are F separate memories, not one memory of a learned drive, at every operating point. Measured in part by the study: fewer raw inputs (Part D: under linear/gcv, close only -0.0274 against all 15 -0.2162) and d (C.2, F.2); the plan's E6 sets the dimension F d against the fold sizes.",
        "study": ["Part D (feature_subset)", "C.2, F.2 (d)"],
    },
    {
        "id": "J4",
        "clause": "The readout at the last valid step (_readout_index) and the gather in _memory_block",
        "paper": [paper("section 3.2, page 5", "The hidden state is projected to")],
        "code": [pin("model.py", 128, "Per-sample index of the readout step (the last valid step, many-to-one)."), pin("model.py", 130, "np.asarray(seq_lengths, dtype=int) - 1"), pin("model.py", 137, "return np.full(n, n_steps - 1, dtype=int)"), pin("model.py", 152, "return trajectory[np.arange(n), idx].reshape(n, n_features * self.d)")],
        "design": [doc(WS4, 147, "equities_seq is many-to-one (final valid step)")],
        "verdict": "FAITHFUL",
        "evidence": "The readout reads the state at each window's last valid step (seq_lengths - 1, clipped; else the last true readout_mask step; else T - 1) and flattens it feature-major to F d columns. A many-to-one read at the end of the sequence is the paper's psMNIST pattern (the final hidden state is projected to the softmax). What the state at that step holds is P4's deviation. N5 checks the gather exactly against an independent per-window, per-feature indexing of the same trajectory.",
        "checks": ["N5"],
        "pending": [{"check": "N5", "rule": "FAITHFUL stands if the gather equals the independent indexing exactly; any mismatch is a DEFECT graded HIGH (it would misassign memory columns at every operating point: PR-6.2 clause 1).", "result": "N5 (n5_drive_timing.json): the gather equals an independent per-window, per-feature indexing of the same trajectory exactly.", "decision": "FAITHFUL stands."}],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL (N5).",
        "study": [],
    },
    {
        "id": "J5",
        "clause": "The target_dt side channel and the bias (D-WS4-2)",
        "paper": [paper("section 2, page 3", "and bias terms may also be considered for more challenging")],
        "code": [pin("model.py", 15, "D-WS4-2 — ``target_dt`` as a readout feature."), pin("model.py", 159, "return horizon[:, None]"), pin("readouts.py", 116, "np.concatenate([block, extra, np.ones((n, 1))], axis=1)"), pin("readouts.py", 123, "never regularise the bias column"), doc(HARNESS, 717, 'uses_target_dt = "target_dt" in aux')],
        "design": [doc(WS4, 64, "**D-WS4-2 — `target_dt` as a readout feature.**"), doc(WS4, 87, "Φ = [ M | target_dt | 1 ]")],
        "verdict": "EXTENSION",
        "evidence": "The readout's design matrix is [transform(M) | target_dt | 1]: a linear column for the forecast horizon (calendar days from the window's end to the target) and an unpenalised bias, both after any nonlinearity. The paper has neither a horizon input nor a bias (section 2 lists bias terms as a possible variant; K0's cell at 16ff3d40 has none). The study's equities datasets carry target_dt, so every study cell had the column (its A.2; the study harness, line 717). Documented by D-WS4-2 and the WS4 plan's section 3.",
        "checks": [],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: an extra readout input at every operating point, beyond any numeric gate. Not isolated by the study (no arm without target_dt).",
        "study": ["A.2"],
    },
    {
        "id": "J6",
        "clause": "The readouts: linear and RFF in closed form, the optional torch MLP by Adam",
        "paper": [paper("section 3, page 3", "We use the Adam optimizer [20] with default hyperparameters, monitor"), paper("section 3.1, page 4", "In fact, the LMU does not even need to be trained for this task")],
        "code": [pin("readouts.py", 205, "return _GCVSelection(coef=coef, ridge=best_lam"), pin("model.py", 82, "abstains as the null model"), pin("readouts.py", 142, "is an abstention."), pin("readouts.py", 166, "abstains (train r² ≈ 0);"), pin("readouts.py", 200, "null_model = bool(gcv_null < best_gcv)"), pin("readouts.py", 128, "Zero-variance columns get std=1 (no NaN)."), pin("readouts.py", 131, "std = np.where(std > 0.0, std, 1.0)"), pin("readouts.py", 279, "self._coef, *_ = np.linalg.lstsq(self._design(M, extra), y, rcond=None)"), pin("readouts.py", 268, "_standardize_fit(M)  # W5.8 (B): train-fold statistics"), pin("readouts.py", 391, "d_out = min(self.n_features_out, n)"), pin("_readout_mlp.py", 139, "opt = torch.optim.Adam(net.parameters(), lr=self.lr, weight_decay=self.weight_decay)"), app("settings.py", 210, "abstains instead (-0.195, lambda at the grid ceiling,"), app("settings.py", 213, 'default_ridge: float | Literal["gcv"] = "gcv"')],
        "design": [doc(WS4, 96, "- **Readout**: closed-form least squares (optionally L2-regularized ridge) from"), doc(DESIGN, 298, "| readout (memory `m` → output) | **Trained** (linear; optionally a small nonlinear hidden layer). |")],
        "verdict": "DEFECT",
        "evidence": "The readout forms are documented additions (J6a). J6b is a DEFECT by PR-6.1's first clause (the code implements W5.9's ratified 'the grid ceiling is to be reported, not raised', notes/JUNIPER_2026-10-03_JUNIPER-RECURRENCE_EQUITIES-END-TO-END-AUDIT-AND-DEVELOPMENT-PLAN.md, accepted 2026-10-18; but that record, which reads a null-model selection as train r2 ~ 0, and the docstrings present the returned fit as the abstention, which out of support it is not, so what the code returns, not only a sentence, is other than its documentation states; the competing DOC-DEFECT reading needs the code not wrong): when GCV's intercept-only value beats every grid point, the code returns the fit at the grid's ceiling (readouts.py lines 193 to 205), while its documentation says that fit 'is an abstention' (line 142) and 'abstains (train r2 ~ 0)' (line 166), and that the readout 'abstains as the null model' (model.py line 82). The study measured the difference: in fold 0 at theta 21 (AAPL 2017-2024, look-back 64) the returned fit scored r2 -3.9e13 with null_model true, against -0.00017 for the intercept-only model (its C.3). J6c is the mechanism that drove the eval rows there out of support. Part of the study's measurement of R2's prototype (Part E, null_abstain) ran on a memory the eigen route corrupted: N8 moves E.1's null_abstain row at d 16, theta 5 from -3.3e11 as run to -0.42 with the reference memory (J2), the only one of the nine moved d 16 means that improves: S1's theta 5 row without the prototype goes from -3.3e11 to -1.1e27 (result review). The defect lies in the readout, not the memory; PR-6.4's letter counts it toward E1's presence (a DEFECT row graded HIGH), as the plan's E1 row does (a Juniper item the code gets wrong, graded HIGH; its prior names the study's C.3 fixes): the result review (lane L) confirms that reading. The app repeats the claim and makes GCV the linear readout's default (settings.py lines 208 to 213). The defect is generic, not confined to C.3's fold: on study-shaped synthetic designs (15 channels, d 16, 189 and 1,000 training windows, a pure-noise target) all 12 linear GCV fits report null_model true at lambda 1e3 yet score train r2 0.063 to 0.207 and out-of-sample R2 -0.015 to -2.17 against the train mean, where an abstention scores about 0, while the RFF readout's null-model fits do abstain (train r2 at most 7e-4) (result review, lane L: its GCV check, whose outputs are archived as reports/2026-12-03_lmu-skill-reevaluation/validation/l0-review/lane-L_l0r_lane_l_gcv.json and lane-L_l0r_lane_l_gcv_summary.json).",
        "checks": [],
        "subitems": [
            {"id": "J6a", "item": "the readout forms: minimum-norm least squares; ridge and GCV on the train-fold-standardised block; RFF with D = min(256, n); the optional MLP by Adam with weight decay and validation early stopping", "verdict": "EXTENSION", "note": "documented: WS4 plan section 3; detailed design section 3.4; DP-3 for RFF and MLP (JUNIPER_2026-06-20_JUNIPER-RECURRENCE_DP3-READOUT-SPECTRUM-DESIGN.md). The linear readout's form is section 3.1's linear output layer (LMU-0's W_m), fitted in closed form instead of by Adam (P11)."},
            {"id": "J6b", "item": "the null-model abstention: the code returns the ceiling-lambda fit where its documentation says the readout abstains as the null model", "verdict": "DEFECT", "note": "readouts.py lines 142, 166, 193 to 205; model.py line 82; measured by the study's C.3 (-3.9e13 against -0.00017) and Part E (null_abstain at theta 21: -6.5e11 to -0.35); juniper-recurrence#246 (R2)"},
            {"id": "J6c", "item": "the documented treatment of a constant column ('Zero-variance columns get std=1') is applied only when the standard deviation is exactly 0, so a memory column constant up to rounding is standardised by its rounding noise", "verdict": "EXTENSION", "note": "not a DEFECT by PR-6.1: the code does what its docstring states (a std is replaced only when exactly 0, as 'Zero-variance columns get std=1 (no NaN)' says, the guard's stated purpose being 0/0), no document claims more and the paper has no standardisation; it is the documented train-fold standardisation (DP-3; W5.8 (B)) acting on a near-constant column, and the mechanism of J6b's measured blow-up. readouts.py lines 128 and 131 (with J6b): eval rows land 4e9 to 2e10 sigma out of support where the feature moves (the study's C.3 mechanism 1); the rounding level is J2's (N7's constant-column table); juniper-recurrence#245 (R1)"},
        ],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1 (J6b, J6c): at study operating points the returned fit's predictions differ from the documented null model's by orders of magnitude (C.3: -3.9e13 against -0.00017); measured by the study (C.3; Part E's null_abstain and const_guard prototypes). J6a's regularisation regime also decides cv_r2 on the study's data (C.1, C.2, D, E: clause 1), and L4's C5 rungs 3 and 3' measure it.",
        "study": ["C.1", "C.2", "C.3 (the GCV blow-up, mechanisms 1 to 3)", "Part D", "Part E (S4/S4b: clamp, const_guard, null_abstain)"],
        "routes": "E1 (PR-6.4: a DEFECT row graded HIGH makes E1's presence SUPPORTED; no factor of PR-6.6, which measures the MEMORY and ALIGNMENT main effects, measures its share: adding the readout's correction, the intercept-only fit when GCV prefers it, as a factor or an arm is an amendment candidate for L5's pre-registration, post hoc, by the result review; the pre-registration is not edited)",
        "issue": "juniper-recurrence#246 (R2) and #245 (R1), the adjacent arc's",
    },
    {
        "id": "J7",
        "clause": "The theta default, its units and the declared time_unit",
        "paper": [paper("section 3, page 3", "time-scale θ is initialized based on prior knowledge of the task"), paper("section 3.2, page 5", "We set θ = 784 s with ∆t = 1 s")],
        "code": [pin("model.py", 93, 'time_unit: str = "steps"'), app("_readout.py", 112, "return LMURegressor(d=d, theta=theta, ridge=resolved_ridge)"), app("_readout.py", 120, "return LMURegressor(d=d, theta=theta, readout=spec)"), app("_readout.py", 136, "return LMURegressor(d=d, theta=theta, readout=spec_mlp)"), pin("model.py", 87, "Declared real-time unit of ``dt`` / ``theta`` (carried in the topology meta)."), pin("model.py", 275, '"time_unit": self.time_unit,'), pin(VARSTEP, 102, "Memory window length, in the *same real-time units* as ``dt``"), pin("model.py", 68, "``None`` (default) resolves it data-drivenly at ``fit``: the median per-window total"), pin("model.py", 180, "theta = float(np.median(np.sum(np.asarray(window_dt, dtype=float), axis=1)))")],
        "design": [doc(DESIGN, 198, "θ sets the memory window in real-time units (the same unit as `dt`)."), doc(DESIGN, 445, '`time_unit` declared once in `meta.json` (e.g. `"calendar_days"`)'), doc(RELNOTES, 69, "data-driven `theta` default (median per-window elapsed time)")],
        "verdict": "DEFECT",
        "evidence": "J7a: theta is in the same units as dt (units/lmu_varstep.py line 102), as equation (5)'s dt/theta requires and as the paper states both (section 3.2: theta 784 s, dt 1 s). J7b: with theta unset, fit sets it to the median per-window elapsed time, the sum of each window's gaps (model.py line 180), which is the span the memory integrates (dt[0] is 0 and unused); the paper sets theta to the sequence its task summarises (sections 3.1 and 3.2), which this default reproduces in calendar time. The default is documented by the docstring and the model's 0.1.0 release notes, not by the design record. J7c: every app-built model declares time_unit 'steps', the constructor's default (model.py line 93), because the 0.8.1 app never passes it (_readout.py lines 112, 120 and 136; time_unit occurs nowhere in juniper_recurrence/), while its dt and theta are calendar days, as the design record says the unit should be declared (detailed design section 6.1). Metadata only: the memory uses dt/theta, so nothing it computes changes.",
        "checks": ["N7"],
        "subitems": [
            {"id": "J7a", "item": "theta's units: the same as dt's", "verdict": "FAITHFUL", "note": "lmu_varstep.py line 102; detailed design section 2.2 line 198"},
            {"id": "J7b", "item": "the data-driven default: theta = the median per-window elapsed time", "verdict": "FAITHFUL", "note": "model.py lines 68 to 70 and 178 to 181; the paper's theta = the sequence the task summarises (sections 3.1, 3.2). With dt absent the fallback theta = T exceeds the unit-spaced span T - 1 by one step (model.py lines 149, 180), outside every study cell. The study measured theta: C.2 (no trend on returns), F.2 (volatility: plateau 10 to 63 days; the default 44 at look-back 32 inside it, 91 at look-back 64 past it)"},
            {"id": "J7c", "item": "the declared time_unit is 'steps' for every app-built model, while dt and theta are calendar days", "verdict": "DEFECT", "note": "model.py lines 87, 93, 275; _readout.py lines 112, 120, 136; confirmed by N7 (the app's factory builds the model with time_unit 'steps'; no app file mentions it) and by line L3's instrumented fit"},
        ],
        "grade": "LOW",
        "grade_reasoning": "J7c is a DEFECT by the result review (lane L): the false declaration is emitted by code (describe_topology()'s meta, model.py line 275; the serializer's meta) because the app never passes the unit, against the model's docstring (model.py line 87) and the design record (detailed design section 6.1), so PR-6.1's DOC-DEFECT condition (the code is not wrong) fails. LOW: computed metadata, no number the memory, readout or drive uses changes (PR-6.2's LOW). J7a and J7b are FAITHFUL.",
        "study": ["C.2 (theta)", "F.2 (theta)"],
        "routes": "E1 (PR-6.4: a DEFECT graded LOW; the HIGH DEFECTs J2 and J6 decide E1's presence)",
        "issue": "merged with line L3's describe_topology draft: tmp/reeval/l0p/ISSUES_TO_FILE.md item 6",
    },
    {
        "id": "J8",
        "clause": "The time units: calendar days, with weekend and holiday gaps",
        "paper": [paper("section 3.2, page 5", "We set θ = 784 s with ∆t = 1 s")],
        "code": [pin("data.py", 15, "``dt_{split}`` is ``(W, L)`` with ``dt[:, 0] == 0``"), pin(VARSTEP, 102, "Memory window length, in the *same real-time units* as ``dt``"), pin(VARSTEP, 121, "z = self.lam * (dt / self.theta)")],
        "design": [doc(DESIGN, 450, "For equities, `dt` = per-step elapsed calendar days (Fri→Mon = 3, holiday = 4).")],
        "verdict": "EXTENSION",
        "evidence": "Time is calendar time: a Friday-to-Monday step advances the memory three days and a holiday weekend four, so the memory decays over non-trading days, where the paper's steps are uniform, one observation per step. The design record chose it (OQ-7's irregular-dt requirement; detailed design sections 2.1 and 6.1).",
        "checks": ["N7"],
        "grade": "HIGH",
        "grade_reasoning": "PR-6.2 clause 1: against a session clock (one step per trading session) the memory differs at every weekend and holiday step; the plan's E3 names the time units. Not isolated by the study (no session-clock arm).",
        "study": [],
    },
    {
        "id": "J9",
        "clause": "The input scale entering the memory (raw levels)",
        "paper": [paper("section 3.1, page 4", "band-limited to ω = 10 Hz")],
        "k0": [k0nb("capacity.ipynb", 2, 29, "x[...] /= np.max(np.abs(x))")],
        "code": [pin("model.py", 150, "trajectory = self._memory.rollout_batch(X, dt)"), pin(VARSTEP, 232, "gain[:, :, None] * u[:, k - 1, :][:, None, :]")],
        "design": [],
        "verdict": "FAITHFUL",
        "evidence": "The memory is driven by the inputs as given (model.py line 150), raw levels on the study's datasets (its A.2: 15 raw levels; market caps to 3.1e12 on the development datasets). Equation (1) is linear in u, so an input's scale scales its memory by the same factor, and the paper prescribes no input scale (its tasks' inputs are of order 1: K0's capacity input is normalised to max |x| = 1). Two consequences belong to other rows and lines: the numerics at large scale (the eigen route's error, magnified per column up to a feature's level-to-spread ratio) are J2's, graded per column by N4 (DEFECT from d 8 on a constant channel; every varying channel ADEQUATE at d 16) and in the study's cells by G1 (89 d 16 cells DEFECT per column on total_shares, cost_basis and the 52-week extremes); the representation (raw levels against scale-free inputs) is E3's, which the study measured (Part D: scale-free inputs reduce variance and never give return skill; F.1: raw inputs make linear/gcv fail on |r|, -0.9341 against +0.0772 for ret_range).",
        "checks": ["N4", "N7"],
        "grade": "n/a",
        "grade_reasoning": "FAITHFUL: no difference from the paper's mathematics; the numerics pass to J2 (N4's per-column grades fail the gate in 89 of the study's d 16 cells, counted once, in J2) and the representation to E3.",
        "study": ["A.2", "Part D (scale-free inputs)", "F.1 (raw inputs on |r|)"],
    },
    {
        "id": "J10",
        "clause": "The zero initial state, dt[0], the zero-gap padding and an interior zero gap",
        "paper": [],
        "k0": [k0(132, "self.state_size = (self.units, self.order)")],
        "code": [pin(VARSTEP, 155, "m = np.zeros((self.d, 1))"), pin(VARSTEP, 223, "p = np.zeros((n, self.d, n_channels), dtype=np.complex128)"), pin(VARSTEP, 133, "``dt[0]`` is unused (empty window);"), pin(VARSTEP, 186, "``dt == 0`` is a *no-op* step (the"), pin(VARSTEP, 187, "memory is held and the step's drive is ignored), so padded tails past"), pin(VARSTEP, 158, "if dt[k] <= 0:"), pin("data.py", 277, "if n_windows and np.any(dt[:, 0] != 0):")],
        "design": [doc(WS4, 118, "No `dt[:,0]` use (empty initial window); padded steps beyond `seq_lengths` contribute nothing")],
        "verdict": "UNDOCUMENTED-DEVIATION",
        "routes": "E3 (PR-6.4: at an interior zero gap it drops an observation, a change of the drive; none occurs in the study's data)",
        "evidence": "Every window's memory starts at zero (lines 155 and 223); the paper is silent, and K0's cell defines no initial state, so Keras starts it at zero (each of the paper's sequences starts empty). dt[0] is unused and 0 by contract (data.py line 277). A zero gap is a no-op step (units/lmu_varstep.py lines 186 to 187), which is the exact zero-order hold of a zero-length interval (Abar(0) = I, Bbar(0) = 0), so padded tails past seq_lengths change nothing at the readout; at an interior zero gap the step's drive is u[k-1] (P4), so rollout_batch drops the earlier of two same-time observations, where rollout refuses the same input (units/lmu_varstep.py line 158). Each docstring states its behaviour; the padding is documented by the WS4 plan (section 4), the interior zero gap by no design record, so J10d, and with it the row, is an UNDOCUMENTED-DEVIATION (result review, lane A).",
        "checks": ["N4", "N7"],
        "subitems": [
            {"id": "J10a", "item": "the zero initial state", "verdict": "FAITHFUL", "note": "the paper is silent; K0 (a Keras RNN cell with no initial-state override) starts at zero"},
            {"id": "J10b", "item": "dt[0] unused, 0 by contract", "verdict": "EXTENSION", "note": "lmu_varstep.py line 133; data.py line 277; WS4 plan section 4"},
            {"id": "J10c", "item": "zero-gap padding past seq_lengths", "verdict": "EXTENSION", "note": "a no-op step after the readout step; WS4 plan sections 4 and 6"},
            {"id": "J10d", "item": "an interior zero gap drops the earlier of two same-time observations (rollout refuses it)", "verdict": "UNDOCUMENTED-DEVIATION", "note": "no design-record citation: the detailed design and the WS4 plan never mention an interior zero gap (WS4 section 4 covers dt[:,0] and padding only); only rollout_batch's docstring (lines 186 to 188) states the no-op step, and PR-6.1's EXTENSION needs the design record. The exact zero-order hold of a zero-length interval; no study cell holds one (N7), so LOW"},
        ],
        "pending": [{"check": "N7", "rule": "LOW if no study cell's windows contain an interior zero gap (the difference lies outside the operating points; padding past the readout step changes nothing at the readout); HIGH if any does (PR-6.2 clause 1: an observation dropped at an operating point). N4 records the interior zero gap's handling.", "result": "N7 (n7_operating_points.json): no interior zero gap in any split of the study's 44 datasets (gaps of 1, 2, 3 or 4 calendar days). N4: at an interior zero gap rollout_batch drops the preceding observation exactly (perturbing it by 1000 leaves the output unchanged); rollout refuses it.", "decision": "LOW."}],
        "grade": "LOW",
        "grade_reasoning": "By the rule: the interior zero gap's handling is a difference in what the code computes that lies outside the study's operating points (PR-6.2's LOW).",
        "study": [],
    },
    {
        "id": "J11",
        "clause": "The docstrings' claims: 'HiPPO-LegT', 'Abar is a contraction', 'Practical range ~4..64', the trained read-in, and the notes they cite",
        "paper": [],
        "code": [pin(VARSTEP, 95, "``Abar`` is a contraction"), pin(VARSTEP, 23, "only the read-in (features -> drive ``u``) and the readout"), pin(VARSTEP, 24, "(memory -> output) are trained"), pin(VARSTEP, 94, "Stability is automatic for ``dt > 0`` because every eigenvalue has negative real"), pin(VARSTEP, 11, "HiPPO-LegT operator (Gu et al. 2020)"), pin(VARSTEP, 53, "Legendre (HiPPO-LegT) state matrices"), pin(VARSTEP, 58, "Practical range ~4..64;"), pin("model.py", 65, "Practical range ~4..64."), pin(VARSTEP, 30, "``notes/JUNIPER_RECURSE_DELTA_T_HANDLING_2026-06-05.md``"), pin(VARSTEP, 31, "``notes/JUNIPER_RECURRENCE_MODEL_DETAILED_DESIGN_2026-06-14.md``"), pin("model.py", 9, "``notes/JUNIPER_RECURRENCE_WS4_MODEL_BUILD_PLAN_2026-06-15.md``"), pin("model.py", 10, "``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md``"), pin("readouts.py", 6, "``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md``"), pin("_readout_mlp.py", 8, "``notes/JUNIPER_RECURRENCE_DP3_READOUT_SPECTRUM_DESIGN_2026-06-20.md``"), pin("_readout_mlp.py", 9, "``notes/JUNIPER_DECISIONS_RATIFIED_2026-06-23.md``"), pin(VARSTEP, 15, "The only change needed for"), pin(VARSTEP, 170, "evolves exactly as :meth:`rollout`")],
        "hippo": [hippo("section 2.3, Theorem 1 (LegT), page 4", "Equation (1) proves the LMU update [71, equation (1)]."), hippo("Appendix D.1, the second scaling", "This is exactly the LMU update equation."), hippo("Appendix C.3, 'Normalized dynamics'", "the LMU [71] used a different scaling. Appendix D.1 will recover the LMU by choosing")],
        "design": [doc(DESIGN, 188, "equivalently the HiPPO-LegT operator, Gu et al. 2020"), doc(DESIGN, 357, "`Ā` is a contraction; no blow-up."), doc(WS4, 60, "No trained read-in projection")],
        "verdict": "DOC-DEFECT",
        "evidence": "J11a: Gu et al. (2020) state HiPPO-LegT as dc/dt = -A c + B f with A_nk = (1/theta)(2n+1)(-1)^(n-k) for n >= k and (1/theta)(2n+1) for n <= k, and B_n = (1/theta)(2n+1)(-1)^n (Theorem 1, equation (1)): the paper's (A/theta, B/theta) with the sign of A absorbed, and their Appendix D.1 derives it with the scaling lambda_n = (2n+1)^(1/2)(-1)^n and says 'This is exactly the LMU update equation.' The docstring's claim is true of the paper it cites. The plan's lead (true only up to a diagonal change of basis and a factor 2 in theta) describes the S4 repository's code, transition('legt'), which uses HiPPO's orthonormal scaling (lambda_n = 1) and halves A and B: another normalisation of the same operator, not the statement cited. J11b: 'Abar is a contraction' is false in the Euclidean norm for every d >= 3 (derivations.contraction: the numerical abscissa of A is positive, so ||expm(A h)||_2 > 1 for small h > 0), and true only in the eigenvector-weighted norm ||V^-1 x||_2; stability (every eigenvalue's real part negative, so bounded states) holds and is what the sentence means to establish. J11c: the 'Practical range ~4..64' is false (N3 grades DEFECT from d 20, N4 from d 19): the code fails a gate inside its documented range, so the claim is counted in J2's DEFECT. J11d: the module docstring says the read-in is trained, but it is an untrained identity (rollout_batch's docstring, line 172; model.py lines 12 to 14; D-WS4-1). J11e: the five notes the docstrings cite by their pre-2026-07-04 names do not exist under those names (renamed by the notes naming convention; the targets are listed in the issue draft). J11f (result review, lane L): 'The only change needed for irregularly-sampled data is to evaluate them at the actual per-step gap' (lines 14 to 17; detailed design section 3.2, line 275) is false: the drive's pairing differs from equation (4)'s too (P4). J11g (result review, lane L): rollout_batch's 'Channel f of sequence i evolves exactly as rollout would' (lines 170 to 171) is false at an interior zero gap, which rollout refuses (line 158) and rollout_batch skips (lines 186 to 189), and beyond rounding at large d (N4: up to 3.8e-8 at d 16 and 1.06 at d 32; row X4).",
        "checks": ["N3", "N4"],
        "subitems": [
            {"id": "J11a", "item": "'the HiPPO-LegT operator (Gu et al. 2020)'", "verdict": "FAITHFUL", "note": "true of the cited paper (Theorem 1, equation (1); Appendix D.1); the plan's lead concerns the S4 code's normalisation; lead not confirmed"},
            {"id": "J11b", "item": "'Abar is a contraction'", "verdict": "DOC-DEFECT", "note": "false in the 2-norm for d >= 3 (derivations.contraction, float64 and exact; a third path, L0-N's N3-contraction, agrees: numerical abscissa +0.655 at d 3, the largest 2-norm of expm(A h) 1.089 to 2.282 from d 3 to 64, every eigenvalue's real part negative); also the detailed design's section 3.6 (row X2)"},
            {"id": "J11c", "item": "'Practical range ~4..64' for d", "verdict": "J2's DEFECT", "note": "rule fixed before the result: FAITHFUL if N3 and N4 grade every d <= 64 within the gates; otherwise the statement is false and the code fails a gate inside its documented range, which is J2's DEFECT (its fix carries the docstring: juniper-recurrence#248). Result: N3 grades DEFECT at every tested d from 20 to 64 (20 to 32, 48 and 64; N4 from d 19 normwise). Decision: the statement is false, and its failure is counted in J2, not again here"},
            {"id": "J11d", "item": "'only the read-in (features -> drive u) and the readout (memory -> output) are trained'", "verdict": "DOC-DEFECT", "note": "the read-in is an untrained identity (D-WS4-1); the detailed design's superseded section 3.4 (row X3)"},
            {"id": "J11e", "item": "five note references by pre-2026-07-04 names", "verdict": "DOC-DEFECT", "note": "lmu_varstep.py lines 30, 31; model.py lines 9, 10; readouts.py line 6; _readout_mlp.py lines 8, 9"},
            {"id": "J11f", "item": "'The only change needed ... is to evaluate them at the actual per-step gap'", "verdict": "DOC-DEFECT", "note": "lmu_varstep.py lines 14 to 17; detailed design section 3.2 line 275; the drive pairing differs from equation (4) too (P4); result review, lane L"},
            {"id": "J11g", "item": "rollout_batch: 'evolves exactly as rollout would'", "verdict": "DOC-DEFECT", "note": "lmu_varstep.py lines 170 to 171; false at an interior zero gap (rollout refuses it, line 158) and beyond rounding at large d (N4, row X4); result review, lane L"},
        ],
        "grade": "NONE",
        "grade_reasoning": "Documentation only (PR-6.2's NONE) for J11b, J11d, J11e, J11f and J11g; J11a is FAITHFUL; J11c's false range is counted in J2 (DEFECT, HIGH).",
        "study": [],
        "issue": "the merged docstring issue, tmp/reeval/l0p/ISSUES_TO_FILE.md item 5",
    },
]

#: Documentation findings outside the code (the design record and the prior audit), with their own verdicts.
X_ROWS: list[dict[str, Any]] = [
    {
        "id": "X1",
        "clause": "The design record's reading of the paper's error bounds",
        "paper": [paper("section 5, Neural Precision, page 7", "error scales as O(d/ m), as validated in Figure 5"), paper("section 2, Approximation Error, page 3", "approximation error in equation 3 scales as")],
        "code": [],
        "design": [doc(DESIGN, 201, "the paper reports an `O(d/√m)` delay-approximation error bound for the spiking implementation")],
        "verdict": "DOC-DEFECT",
        "evidence": "Section 5's O(d/sqrt(m)) is the RMSE with which m = p d Poisson neurons represent the d state variables (Neural Precision); it grows with d at a fixed m. The memory's delay-approximation error is O(theta omega/d) (section 2; P6). The design record calls the first 'an O(d/sqrt(m)) delay-approximation error bound' and cites it beside 'Memory order d is the single principled capacity knob'. No code depends on it. The annotated copy highlights this passage (p07-g02).",
        "checks": [],
        "grade": "NONE",
        "grade_reasoning": "Documentation only.",
        "study": [],
        "issue": "tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue)",
    },
    {
        "id": "X2",
        "clause": "The design record's 'Abar is a contraction'",
        "paper": [],
        "code": [],
        "design": [doc(DESIGN, 357, "`Ā` is a contraction; no blow-up.")],
        "verdict": "DOC-DEFECT",
        "evidence": "As J11b: false in the Euclidean norm for d >= 3 (derivations.contraction); the conclusion it supports, no blow-up, holds.",
        "checks": [],
        "grade": "NONE",
        "grade_reasoning": "Documentation only.",
        "study": [],
        "issue": "tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue)",
    },
    {
        "id": "X3",
        "clause": "The design record's trained read-in (section 3.4), superseded by D-WS4-1",
        "paper": [],
        "code": [],
        "design": [doc(DESIGN, 297, "| read-in (features → drive `u`) | **Trained** (linear projection). |"), doc(WS4, 60, "No trained read-in projection")],
        "verdict": "DOC-DEFECT",
        "evidence": "The detailed design (2026-06-14) makes the read-in a trained linear projection; D-WS4-1 (2026-06-15) made it an untrained identity, and the detailed design was not marked superseded on that point. The module docstring repeats the superseded statement (J11d).",
        "checks": [],
        "grade": "NONE",
        "grade_reasoning": "Documentation only.",
        "study": [],
        "issue": "tmp/reeval/l0p/ISSUES_TO_FILE.md item 7 (a juniper-ml issue)",
    },
    {
        "id": "X4",
        "clause": "The prior audit's 'The LMU math is exactly correct' (its section 6)",
        "paper": [],
        "code": [pin(VARSTEP, 112, "lam, V = np.linalg.eig(A)"), pin(VARSTEP, 116, "self.Vinv = np.linalg.inv(V)")],
        "design": [doc(AUDIT, 223, "**The LMU math is exactly correct and independently reproducible**"), doc(AUDIT, 225, "batched rollout matches the single-sequence oracle to ~1e-13.")],
        "verdict": "DOC-DEFECT",
        "evidence": "The evidence the audit cites, rollout_batch against rollout, compares two paths built on the same V and V^-1 (lines 112 to 117), so their agreement is consistency, not correctness, and the d it was measured at is not stated. Re-measured by N3 and N4 against independent references: the step matrices are DEFECT from d 20 and the rollout from d 19 (normwise), so 'exactly correct' is false there; N4 also finds rollout and rollout_batch differing by up to 3.8e-8 at d 16 and 1.06 at d 32 (7.6e-9 and 0.19 at theta 44 on irregular gaps; result review, lane R).",
        "checks": ["N3", "N4"],
        "pending": [{"check": "N3, N4", "rule": "DOC-DEFECT if N3 or N4 grades DEFECT at any d <= 64; otherwise the claim stands.", "result": "N3 DEFECT from d 20, N4 from d 19 (normwise).", "decision": "DOC-DEFECT (a statement of the prior audit; NONE)."}],
        "grade": "NONE",
        "grade_reasoning": "A statement in a prior audit: documentation only.",
        "study": [],
    },
]

# ---------------------------------------------------------------------------------------------------------------------
# the annotations: each group's reading (made by viewing its colour crop at 170 dpi; the printed text it covers, quoted
# as printed) and its disposition (ledger rows, or the reason it is out of scope)

TAP = "a stylus tap (two points, a 10 by 10 pt segment) over no printed text: no content to read"
DISPOSITION: dict[str, dict[str, Any]] = {
    "p01-g01": {"where": "above the title", "reading": "(none)", "rows": [], "out_of_scope": TAP},
    "p01-g02": {"where": "left margin, beside the affiliations", "reading": "(none)", "rows": [], "out_of_scope": TAP},
    "p01-g03": {"where": "left margin, beside the abstract", "reading": "(none)", "rows": [], "out_of_scope": TAP},
    "p02-g01": {"where": "section 1, the Delay Network sentence", "reading": "highlights the citation '[38]' in 'the Delay Network [38] embraces these mechanisms to approximate an ideal delay line'", "rows": ["P1", "P2", "P6"], "note": "[38] (Voelker and Eliasmith 2018) is the delay network the memory comes from: equations (1) and (2) derive from it and P6's bound is cited to it"},
    "p02-g02": {"where": "section 1, the time-cells sentence", "reading": "scribbles over the citation '[13, 38]' in 'This model reproduces properties of \"time cells\" ... cortex [13, 38]'", "rows": ["P1", "P2", "P6"], "note": "the citation, as p02-g01; the time-cells claim itself is neuroscience, out of scope", "extracted_differs": "the extracted text adds 'model' and 'and', touched by the scribble's ends"},
    "p02-g03": {"where": "section 1, the applies-the-memory-model sentence", "reading": "highlights '[38]' in 'This paper applies the memory model from [38] to the domain of deep learning', with four taps around it", "rows": ["P1", "P2", "P6"], "note": "the citation, as p02-g01"},
    "p02-g04": {"where": "section 1, last paragraph", "reading": "highlights 'We compare the efficiency and accuracy of this approach to state-of-the-art results on a number of benchmarks designed to stress-test the ability of recurrent architectures to learn temporal relationships spanning long intervals of time.'", "rows": ["P12"], "note": "the paper's benchmarks are long-interval memory tasks, each with its own d and theta (sections 3.1 to 3.3)", "extracted_differs": "the extracted text adds 'enables' from the line above, touched by the swipe's start"},
    "p03-g01": {"where": "top-left margin", "reading": "(none)", "rows": [], "out_of_scope": TAP},
    "p03-g02": {"where": "section 2, Layer Design", "reading": "highlights 'the state is a function of the input,'", "rows": ["P7"]},
    "p03-g03": {"where": "section 2, Layer Design", "reading": "highlights 'previous state, and current memory:'", "rows": ["P7"]},
    "p03-g04": {"where": "section 2, equation (6)", "reading": "highlights equation (6), 'h_t = f(W_x x_t + W_h h_{t-1} + W_m m_t) (6)'", "rows": ["P7"]},
    "p03-g05": {"where": "section 2, after equation (6)", "reading": "highlights 'where f is some chosen nonlinearity'", "rows": ["P7"]},
    "p03-g06": {"where": "section 2, Figure 2's caption and the right column beside it", "reading": "orange over Figure 2's caption, 'Time-unrolled LMU layer. An n-dimensional state-vector (h_t) is dynamically coupled with a d-dimensional memory vector (m_t). The memory represents a sliding window of u_t, projected onto the first d Legendre polynomials.', and over '(e.g., tanh) and W_x, W_h, W_m are learned kernels.'; blue over 'Note this decouples the size of the layer's hidden state (n) from the size of the layer's memory (d), and requires holding n + d variables in memory between time-steps.'", "rows": ["P7", "P3", "P13"], "note": "the caption and the kernels: P7; the memory as a projection onto the first d shifted Legendre polynomials: P3; n against d: P13"},
    "p03-g07": {"where": "section 2, equation (7)", "reading": "highlights equation (7), 'u_t = e_x^T x_t + e_h^T h_{t-1} + e_m^T m_{t-1} (7)'", "rows": ["P8"]},
    "p03-g08": {"where": "section 2, after equation (7)", "reading": "orange over 'where e_x, e_h, e_m are learned encoding vectors.'; blue over 'Intuitively, the kernels (W) learn to compute nonlinear functions across the memory, while the encoders (e) learn to project the relevant information into the memory.'; green over 'The parameters of the memory (Abar, Bbar, theta) may be trained to adapt their time-scales by backpropagating through the ODE solver [9], although we do not require this in our experiments.'", "rows": ["P8", "P7", "P9", "P11"]},
    "p03-g09": {"where": "section 2, the layer's last paragraph", "reading": "green over 'variants in the form of gating u_t, forgetting m_t, and bias terms may also be considered for more challenging tasks.'", "rows": ["P7", "P8", "J5"], "note": "variants the paper's experiments do not use; the model has none of them (its bias, J5, is a readout bias)"},
    "p04-g01": {"where": "section 3.1 heading", "reading": "yellow over the heading '3.1 Capacity Task'", "rows": ["P12"], "note": "section 3.1: d 100, theta T steps"},
    "p04-g02": {"where": "section 3.2 heading", "reading": "yellow over the heading '3.2 Permuted Sequential MNIST'", "rows": ["P12"], "note": "section 3.2: d 256, theta 784"},
    "p05-g01": {"where": "section 3.3 heading", "reading": "yellow over the heading '3.3 Mackey-Glass Prediction'", "rows": ["P12", "P14"], "note": "section 3.3: d 4, theta 4, four stacked layers"},
    "p05-g02": {"where": "section 3.3, first paragraph", "reading": "blue over 'The Mackey-Glass (MG) data set [27] is a time-series prediction task that tests the ability of a network to model chaotic dynamical systems. MG is commonly used to evaluate the nonlinear dynamical' (the sentence continues on page 6: p06-g01)", "rows": ["P12", "P14"], "note": "the paper's one forecasting task; that K0's notebook runs it as a recall (the plan's Part 3.3) is L4's and L5's (T2.1) to settle"},
    "p06-g01": {"where": "section 3.3, top of page 6", "reading": "blue over 'processing of reservoir computers [17].' (the end of p05-g02's sentence)", "rows": ["P12", "P14"]},
    "p06-g02": {"where": "section 4, Linear-Nonlinear Processing", "reading": "red over 'Linear units maximize the information capacity of dynamical systems, while nonlinearities are required to compute useful functions across this information [19]. The LMU formalizes this linear-nonlinear trade-off by decoupling the functional role of d linear memory units from that of n nonlinear hidden units, and then using backpropagation to learn their coupling.'", "rows": ["P13", "P7", "P11"]},
    "p06-g03": {"where": "section 4, Parameter-State Trade-offs", "reading": "red over 'd and n can be set independently to trade storage for parameters while balancing linear memory capacity with hidden nonlinear processing.'", "rows": ["P13"]},
    "p06-g04": {"where": "section 4, Optimality and Uniqueness", "reading": "red over 'the phase space of the memory maps onto the unique set of orthogonal polynomials over [0, theta] (the shifted Legendre polynomials) up to a constant scaling factor [24].'", "rows": ["P13", "P3"]},
    "p07-g01": {"where": "section 4, Scalability", "reading": "blue over 'Equations 1 and 2 have been scaled to d = 10,240 to accurately maintain information across theta = 512,000,000 time-steps, as shown in Figure 4 [37]. This implements the dynamical system using O(d) time and memory, by exploiting the structure of (A, B) as shown in Figure 6.'", "rows": ["P13", "J2", "J11"], "note": "the paper's O(d) realisation for very large d, against the eigen route's documented range of about 4 to 64 (J2, J11c)", "extracted_differs": "the extracted text adds 'We', the next sentence's first word"},
    "p07-g02": {"where": "section 5, Neural Precision", "reading": "blue over 'By the variance sum law, repeating this for d independent populations yields an overall RMSE of O(sqrt(d/p)). Letting m = pd be the total number of neurons, we find that the error scales as O(d/sqrt(m)), as validated in Figure 5. This grants access to a free parameter that trades precision for energy-efficiency, while scaling to the original network in the limit of large m [37].', with a vertical mark in the left margin", "rows": ["P6", "X1"], "note": "section 5's spiking-precision scaling, which the design record calls 'an O(d/sqrt(m)) delay-approximation error bound' (X1); the memory's delay-approximation error is O(theta omega/d) (P6). The spiking implementation itself is out of scope: the model has no spiking neurons"},
    "p08-g01": {"where": "section 6, last paragraph", "reading": "green over 'Lastly, we have proposed a single memory cell per layer, but in theory one can have multiple independent memory cells, each coupled to the same hidden state with a different set of encoders and kernels. Multiple memories would enable the same hidden units to write multiple streams in parallel, each along different time-scales, and compute across all of them simultaneously.'", "rows": ["J3", "P8", "P7"], "note": "the model's one memory per feature (J3) is a form of this, on one shared time-scale, with identity encoders and no hidden state", "extracted_differs": "the extracted text adds 'is' from the line above"},
    "p10-g01": {"where": "references", "reading": "red over reference [38], 'Aaron R. Voelker and Chris Eliasmith. Improving spiking dynamical networks: Accurate delays, higher-order synapses, and time cells. Neural computation, 30(3):569-609, 2018.'", "rows": ["P1", "P2", "P6"], "note": "the source of the memory model, as p02-g01 to p02-g03"},
}

#: The study's data-driven theta at each look-back (its F.2, K24), in calendar days; the study's d values (C.2, F.2).
STUDY_THETA_DEFAULTS = {"look-back 32": 44.0, "look-back 64": 91.0}
STUDY_D = (1, 2, 3, 4, 6, 8, 12, 16, 24, 32)


# ---------------------------------------------------------------------------------------------------------------------
# locator verification


def collapse(text: str) -> str:
    """Unicode NFC (pdftotext emits decomposed accents, such as m + COMBINING DOT ABOVE) with whitespace runs collapsed."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


class Sources:
    """Resolves and caches every file a locator can name; records each file's sha256."""

    def __init__(self, manifest: dict[str, Any]) -> None:
        self.pin_root = REPO / manifest["model"]["pin_root"] / "juniper_recurrence_model"
        self.app_root = Path(manifest["app"]["root"]) / "juniper_recurrence"
        self._lines: dict[Path, list[str]] = {}
        self.used: dict[str, str] = {}

    def path(self, loc: dict[str, Any]) -> Path:
        src = loc["src"]
        if src == "pin":
            return self.pin_root / loc["file"]
        if src == "app":
            return self.app_root / loc["file"]
        if src == "repo":
            return REPO / loc["file"]
        if src == "k0":
            return K0_DIR / "lmu_lmu.py"
        if src == "k0nb":
            return K0_DIR / ("experiments_" + loc["file"].split("/", 1)[1])
        if src == "paper":
            return PAPER_TXT
        if src == "hippo":
            return HIPPO_DIR / "hippo.txt"
        raise SystemExit(f"unknown locator source {src!r}")

    def lines(self, path: Path) -> list[str]:
        if path not in self._lines:
            self._lines[path] = path.read_text(encoding="utf-8").splitlines()
            self.used[rel(path)] = sha256_file(path)
        return self._lines[path]

    def verify(self, loc: dict[str, Any]) -> dict[str, Any]:
        path = self.path(loc)
        out = dict(loc)
        if loc["src"] in ("paper", "hippo"):
            lines = self.lines(path)
            want = collapse(loc["quote"])
            for i in range(len(lines)):
                if want in collapse(" ".join(lines[i : i + 4])):
                    out["found_at_line"] = i + 1
                    break
            else:
                raise SystemExit(f"quote not found in {rel(path)}: {loc['quote']!r}")
        elif loc["src"] == "k0nb":
            notebook = json.loads(path.read_text(encoding="utf-8"))
            self.used[rel(path)] = sha256_file(path)
            source = "".join(notebook["cells"][loc["cell"]]["source"]).splitlines()
            if loc["quote"] not in source[loc["line"]]:
                raise SystemExit(f"{rel(path)} cell {loc['cell']} line {loc['line']} does not hold {loc['quote']!r}: {source[loc['line']]!r}")
        else:
            lines = self.lines(path)
            if not 1 <= loc["line"] <= len(lines) or loc["quote"] not in lines[loc["line"] - 1]:
                got = lines[loc["line"] - 1] if 1 <= loc["line"] <= len(lines) else "<out of range>"
                raise SystemExit(f"{rel(path)}:{loc['line']} does not hold {loc['quote']!r}: {got!r}")
        out["verified"] = True
        return out


def label(loc: dict[str, Any]) -> str:
    """A locator's short name: file:line at its root, or the passage's description."""
    src = loc["src"]
    if src == "pin":
        return f"juniper_recurrence_model/{loc['file']}:{loc['line']}"
    if src == "app":
        return f"juniper_recurrence/{loc['file']}:{loc['line']}"
    if src == "repo":
        return f"{loc['file']}:{loc['line']}"
    if src == "k0":
        return f"K0 {loc['file']}:{loc['line']}"
    if src == "k0nb":
        return f"K0 {loc['file']} cell {loc['cell']} line {loc['line']}"
    if src == "paper":
        return f"paper, {loc['where']}"
    return f"HiPPO, {loc['where']}"


# ---------------------------------------------------------------------------------------------------------------------
# line L0-N's results (read only at assembly, after every pending rule above was written)


def load_l0n() -> dict[str, Any]:
    """Every L0-N output named in its checks_summary.md, hash-verified, and the facts the pending rules are decided on.

    Each fact the ledger's decisions rest on is asserted here, so a changed output stops the run instead of leaving a
    decision that no longer matches its evidence."""
    text = L0N_SUMMARY.read_text(encoding="utf-8")
    table = dict(re.findall(r"`(reports/2026-12-03_lmu-skill-reevaluation/l0/[^`]+\.json)` \| `([0-9a-f]{64})`", text))
    if len(table) != 10:
        raise SystemExit(f"{rel(L0N_SUMMARY)} lists {len(table)} outputs, not the 10 expected")
    hashes = {}
    for path, want in sorted(table.items()):
        got = sha256_file(REPO / path)
        if got != want:
            raise SystemExit(f"{path} has sha256 {got}, not the {want} its checks_summary.md records: refusing")
        hashes[path] = got
    rules_sha = sha256_file(L0N_DECISION_RULES)
    if rules_sha != L0N_DECISION_RULES_SHA256:
        raise SystemExit(f"{rel(L0N_DECISION_RULES)} has sha256 {rules_sha}, not {L0N_DECISION_RULES_SHA256}: refusing")

    def res(name: str) -> dict[str, Any]:
        return json.loads((OUT_DIR / f"{name}.json").read_text(encoding="utf-8"))["result"]

    n1, n2, n3, n3c, n4 = res("n1_matrices"), res("n2_transfer_function"), res("n3_step_matrices"), res("n3_contraction"), res("n4_rollout")
    n5, n6, n7, g1, n8 = res("n5_drive_timing"), res("n6_delay_reconstruction"), res("n7_operating_points"), res("cell_grades"), res("n8_recompute")
    per_d3 = {row["d"]: row for row in n3["per_d"]}
    per_d4 = {row["d"]: row for row in n4["per_d"]}
    splits = [sp for ds in n7["datasets"].values() for sp in ds["splits"].values()]
    a6_flips = sum(1 for c in n8["cells"] if c["a6_as_run"] != c["a6_recomputed"])
    c_cells = [c for c in n8["cells"] if "cv_r2_crosses_0" in c["change"]]
    blowup_cells = [c for c in n8["cells"] if "rank_order_changed" in c["change"]]
    if len(c_cells) + len(blowup_cells) != len(n8["cells"]):
        raise SystemExit("an N8 cell is judged by neither rule (c) nor the blow-up rule")
    crossings = sum(1 for c in c_cells if c["change"]["cv_r2_crosses_0"] or c["change"]["pooled_crosses_0"])
    blowup_changed = sum(1 for c in blowup_cells if c["change"]["changed"])
    c_changed = sum(1 for c in c_cells if c["change"]["changed"])
    delays = [g for g in n5["group_delays"] if g["d"] in (4, 16)]
    facts = {
        "N1": {"pass": n1["pass"], "grade": n1["grade"], "d_range": n1["d_range"]},
        "N2": {"pass": n2["pass"], "paper_mathematics_grade": n2["paper_mathematics_grade"], "model_theta1_grade": n2["model_theta1_grade"], "model_decoder_max_rel_coeff_error": n2["model_decoder_max_rel_coeff_error"], "theta0_model_exact_all_d": n2["theta0_all_d"], "posthoc": {k: n2["posthoc"][k] for k in ("model_decoder_per_weight_grade", "theta0_model_first_d_not_exact", "theta0_model_max_rel_weight_error")}},
        "N3": {"first_d_grid_defect": n3["first_d_grid_defect"], "last_d_grid_faithful": n3["last_d_grid_faithful"], "study_d_with_defect": n3["study_d_with_defect"], "n_study_points": n3["n_study_points"], "practical_range_defect_d": n3["practical_range_4_64_defect_d"], "grid_worst_error": {d: per_d3[d]["grid_worst_error"] for d in (8, 12, 16, 19, 20, 24, 32, 64, 100)}, "study_worst_error": {d: per_d3[d]["study_worst_error"] for d in (8, 12, 16, 24, 32)}, "study_worst_grade": {d: per_d3[d]["study_worst_grade"] for d in (8, 12, 16, 24, 32)}, "cond": {d: per_d3[d]["cond"] for d in (8, 16, 24, 32)}},
        "N3_contraction": {"first_d_not_a_contraction": n3c["first_d_not_a_contraction"], "all_stable": n3c["all_stable"]},
        "N4": {"first_d_normwise_defect": n4["first_d_normwise_defect"], "first_d_per_column_defect": n4["first_d_per_column_defect"], "per_d": {d: {k: per_d4[d][k] for k in ("grade", "normwise_max", "per_column_worst")} for d in (8, 16, 24, 32)}},
        "N5": {"pass": n5["pass"], "timing_pass": n5["timing_pass"], "gather_pass": n5["gather_pass"], "group_delay_paths_agree": n5["group_delay_paths_agree"], "group_delays_sample": [{k: g[k] for k in ("d", "theta_steps", "tau_model_drive_minus_theta", "tau_eq4_drive_minus_theta")} for g in delays]},
        "N6": {"pass": n6["pass"], "reference_falls_with_d": n6["reference_falls_with_d"], "violations": n6["violations"], "model_equals_reference_up_to_d": n6["model_equals_reference_up_to_d"]},
        "N7": {"n_tables": n7["n_tables"], "n_datasets": len(n7["datasets"]), "dt_values": sorted({v for sp in splits for v in sp["dt_values"]}), "interior_zero_gaps": sum(sp["n_interior_zero_gaps"] for sp in splits), "service_model_time_unit": n7["time_unit_check"]["service_model_time_unit"], "app_files_mentioning_time_unit": n7["time_unit_check"]["app_py_files_mentioning_time_unit"]},
        "G1": g1["counts"],
        "N8": {"status_counts": n8["status_counts"], "not_reproduced": len(n8["not_reproduced"]), "any_study_statement_changes": n8["any_study_statement_changes"], "a6_flips_recounted": a6_flips, "zero_crossings_recounted": crossings, "cells_by_rule": {"rule_c": len(c_cells), "blow_up": len(blowup_cells)}, "cells_changed_recounted": {"rule_c": c_changed, "blow_up": blowup_changed}, "cells_changed": len(n8["changed_cells"]), "cells_changed_by_c": n8["n_cells_changed_c"], "group_means_changed": len(n8["changed_group_means"]), "changed_statements": [{k: s[k] for k in ("statement", "as_run", "recomputed")} for s in n8["changed_statements"]], "changed_trends": [{k: t[k] for k in ("sweep", "variant", "check", "as_run", "recomputed")} for t in n8["changed_trends"]]},
    }
    # the facts each decision below rests on
    expect = [
        (facts["N1"]["pass"] is True, "N1 passes (P2)"),
        (facts["N2"]["paper_mathematics_grade"] == "FAITHFUL" and facts["N2"]["model_theta1_grade"] == "FAITHFUL" and facts["N2"]["theta0_model_exact_all_d"] is False and facts["N2"]["pass"] is False, "N2: the paper's mathematics and decode_weights(1.0) pass; the pre-stated exactness of decode_weights(0.0) fails (P3)"),
        (facts["N3"]["study_d_with_defect"] == [24, 32] and facts["N3"]["first_d_grid_defect"] == 20, "N3: DEFECT at the study's d 24 and 32, and from d 20 on the grid (J2, J11c, X4)"),
        (facts["N4"]["first_d_normwise_defect"] == 19 and facts["N4"]["first_d_per_column_defect"] == 8, "N4: normwise DEFECT from d 19, per column from d 8 (J2)"),
        (facts["N5"]["pass"] and facts["N5"]["gather_pass"] and facts["N5"]["timing_pass"], "N5 passes (P4's code half, J4's gather)"),
        (facts["N6"]["reference_falls_with_d"] is False and len(facts["N6"]["violations"]) == 1 and facts["N6"]["model_equals_reference_up_to_d"] == {"ADEQUATE": 16, "FAITHFUL": 4}, "N6: one non-monotone reference pair; model equals reference within ADEQUATE to d 16 (P6)"),
        (facts["N7"]["interior_zero_gaps"] == 0 and facts["N7"]["dt_values"] == [1.0, 2.0, 3.0, 4.0], "N7: no interior zero gap; gaps 1 to 4 days (J10)"),
        (facts["G1"]["by_grade"].get("DEFECT") == 137, "G1: 137 DEFECT cells (J2)"),
        (facts["N8"]["any_study_statement_changes"] is True and facts["N8"]["not_reproduced"] == 0 and facts["N8"]["a6_flips_recounted"] == 0 and facts["N8"]["zero_crossings_recounted"] == 0, "N8: statements changed under PR-6.5, every cell reproduced, no A.6 flip, no zero crossing (J2's grade)"),
        (facts["N3_contraction"]["first_d_not_a_contraction"] == 3 and facts["N3_contraction"]["all_stable"] is True, "N3-contraction agrees with derivations.contraction (J11b)"),
    ]
    failed = [what for ok, what in expect if not ok]
    if failed:
        raise SystemExit(f"L0-N's outputs no longer support: {failed}")
    return {"summary": {"path": rel(L0N_SUMMARY), "sha256": sha256_file(L0N_SUMMARY)}, "decision_rules": {"path": rel(L0N_DECISION_RULES), "sha256": rules_sha}, "outputs": hashes, "facts": facts, "facts_asserted": [what for _, what in expect]}


# ---------------------------------------------------------------------------------------------------------------------
# derivations (numpy and scipy are imported only after activate())


def paper_A(d: int) -> Any:
    """Equation (2)'s A, written here from the paper (not imported from the model)."""
    import numpy as np

    a = np.empty((d, d))
    for i in range(d):
        for j in range(d):
            a[i, j] = (2 * i + 1) * (-1.0 if i < j else (-1.0) ** (i - j + 1))
    return a


def exact_abscissa_sign() -> dict[str, str]:
    """The sign of the numerical abscissa of A for d 1 to 64 in exact rational arithmetic (a second, independent path)."""
    from fractions import Fraction

    import numpy as np

    signs: dict[str, str] = {}
    for d in range(1, 65):
        s = [[Fraction(0)] * d for _ in range(d)]
        for i in range(d):
            for j in range(d):
                a_ij = (2 * i + 1) * (-1 if i < j else (-1) ** (i - j + 1))
                a_ji = (2 * j + 1) * (-1 if j < i else (-1) ** (j - i + 1))
                s[i][j] = Fraction(a_ij + a_ji, 2)
        a = paper_A(d)
        vals, vecs = np.linalg.eigh((a + a.T) / 2.0)
        x = [Fraction(float(v)) for v in vecs[:, int(np.argmax(vals))]]
        quad = sum(x[i] * s[i][j] * x[j] for i in range(d) for j in range(d))
        if quad > 0:
            signs[str(d)] = "positive"
            continue
        neg = [[-s[i][j] for j in range(d)] for i in range(d)]
        if all(_det([row[:k] for row in neg[:k]]) > 0 for k in range(1, d + 1)):
            signs[str(d)] = "negative"
        else:
            signs[str(d)] = "undecided"
    return signs


def _det(m: list[list[Any]]) -> Any:
    """The determinant of a small square matrix of Fractions by exact Gaussian elimination."""
    from fractions import Fraction

    m = [row[:] for row in m]
    n = len(m)
    det = Fraction(1)
    for c in range(n):
        pivot = next((r for r in range(c, n) if m[r][c] != 0), None)
        if pivot is None:
            return Fraction(0)
        if pivot != c:
            m[c], m[pivot] = m[pivot], m[c]
            det = -det
        det *= m[c][c]
        for r in range(c + 1, n):
            factor = m[r][c] / m[c][c]
            for k in range(c, n):
                m[r][k] -= factor * m[c][k]
    return det


def derive_contraction() -> dict[str, Any]:
    """The numerical abscissa of A (the largest eigenvalue of its symmetric part) for d 1 to 64, and the largest
    2-norm of expm(A h) over h, which decide whether Abar = expm(A dt/theta) is a 2-norm contraction."""
    import numpy as np
    from scipy.linalg import expm

    abscissa = {}
    for d in range(1, 65):
        a = paper_A(d)
        abscissa[str(d)] = float(np.linalg.eigvalsh((a + a.T) / 2.0).max())
    peaks = {}
    grid = np.logspace(-4.0, 1.5, 221)
    for d in (1, 2, 3, 4, 8, 12, 16, 24, 32):
        a = paper_A(d)
        norms = [float(np.linalg.norm(expm(a * h), 2)) for h in grid]
        k = int(np.argmax(norms))
        fine = np.linspace(grid[max(k - 1, 0)], grid[min(k + 1, len(grid) - 1)], 81)
        fine_norms = [float(np.linalg.norm(expm(a * h), 2)) for h in fine]
        kf = int(np.argmax(fine_norms))
        peaks[str(d)] = {"max_norm": round(max(fine_norms[kf], norms[k]), 6), "at_h": float(fine[kf]) if fine_norms[kf] >= norms[k] else float(grid[k]), "norm_at_h_10": float(np.linalg.norm(expm(a * 10.0), 2))}
    study = {}
    for d in (4, 8, 16, 32):
        a = paper_A(d)
        for name, theta in STUDY_THETA_DEFAULTS.items():
            for dt in (1.0, 3.0, 4.0):
                study[f"d {d}, theta {theta:g} ({name}), dt {dt:g}"] = round(float(np.linalg.norm(expm(a * dt / theta), 2)), 6)
    first_positive = min(int(d) for d, v in abscissa.items() if v > 0)
    exact = exact_abscissa_sign()
    if any((abscissa[d] > 0) != (sign == "positive") for d, sign in exact.items()):
        raise SystemExit("the float and exact paths disagree on the sign of the numerical abscissa")
    return {
        "what": "Is Abar = expm(A dt/theta) a contraction in the Euclidean norm? A from equation (2) written here. The numerical abscissa omega(A) = lambda_max((A + A^T)/2) is the initial growth rate of ||expm(A h)||_2 at h = 0+, so omega(A) > 0 means ||Abar||_2 > 1 for small dt/theta. Computed with numpy.linalg.eigvalsh (a symmetric matrix: well conditioned) and scipy.linalg.expm with the 2-norm (float64).",
        "numerical_abscissa": abscissa,
        "abscissa_sign_exact": exact,
        "abscissa_sign_exact_method": "independent second path in exact rational arithmetic (fractions.Fraction) on S = (A + A^T)/2 from equation (2): a positive sign is proven by a witness x (the float eigenvector of the largest eigenvalue, converted exactly to rationals) with x^T S x > 0; a negative sign by Sylvester's criterion (every leading principal minor of -S positive). Agrees with the float path for every d from 1 to 64.",
        "first_d_with_positive_abscissa": first_positive,
        "all_positive_from_first": all(v > 0 for d, v in abscissa.items() if int(d) >= first_positive),
        "max_norm_over_h": peaks,
        "norm_at_study_defaults": study,
        "reading": "The abscissa is negative at d 1 and 2 and positive from d 3 to 64, so Abar is not a 2-norm contraction for small dt/theta at any d >= 3; the norm stays bounded and decays (norm_at_h_10), so the stability the docstring argues for holds. It is a contraction in the eigenvector-weighted norm ||V^-1 x||_2, where its factor is max |exp(z_i)| < 1.",
    }


def derive_regime() -> dict[str, Any]:
    """The paper's O(theta omega/d) at the study's default operating points: an order-of-magnitude reading."""
    import math

    table = []
    for name, theta in STUDY_THETA_DEFAULTS.items():
        for d in STUDY_D:
            omega_1 = d / theta
            table.append(
                {
                    "theta_days": theta,
                    "theta_source": name,
                    "d": d,
                    "omega_at_ratio_1_rad_per_day": round(omega_1, 4),
                    "period_at_ratio_1_days": round(2 * math.pi / omega_1, 1),
                    "theta_omega_over_d": {f"period {p} days": round(theta * (2 * math.pi / p) / d, 2) for p in (7, 30, 91)},
                }
            )
    return {
        "what": "The paper's approximation error scales as O(theta omega / d) (section 2). Taking theta omega / d = 1 as the order of the frequency above which the memory no longer represents its input, this tabulates, at the study's data-driven theta (44 and 91 calendar days: its F.2) and its d values, that frequency, its period, and theta omega / d for a weekly (7-day), monthly (30-day) and quarterly (91-day) period. An order-of-magnitude reading of an O() scaling, not a bound; N6 measures the reconstruction error against theta omega / d and N7 tabulates each cell's theta and d.",
        "table": table,
        "reading": "At the default d 16 the memory represents periods longer than about 17 calendar days at theta 44 and about 36 at theta 91; a weekly cycle sits at theta omega / d of about 2.5 and 5.1. The study's d (1 to 32) and theta therefore summarise the window's slow movement, not its day-to-day changes, and the readout never sees the window's last observation (P4). A lead for L2 and E3 (representation), not a finding of L0.",
    }


# ---------------------------------------------------------------------------------------------------------------------
# PR-6.4 bookkeeping (mechanical, from the verdicts and grades above)

ORDER = {"DEFECT": 5, "UNDOCUMENTED-DEVIATION": 4, "DOC-DEFECT": 3, "DELIBERATE-OMISSION": 2, "EXTENSION": 1, "FAITHFUL": 0}


PR64_TEXT = {
    "supported": "SUPPORTED when a ledger row is a DEFECT graded HIGH, or a numeric check grades DEFECT at an operating point the study ran (N3 or N4 at a (d, theta, dt) of its cells), or one of L4's comparisons (C1 to C3) disagrees beyond N3's gates there, or one of L5's regression checks (T1.1, T1.4) fails its pre-registered tolerance",
    "refuted": "REFUTED when every paper-clause row (P1 to P14) is FAITHFUL, EXTENSION or DELIBERATE-OMISSION, no DEFECT is graded above LOW, and every check and comparison passes its gate at every operating point the study ran (the plan's E1 row; DOC-DEFECT rows exempt: PR-0.7 (6)); otherwise, short of SUPPORTED, UNDETERMINED.",
    "routing": "DELIBERATE-OMISSION rows go to E2 (the plan's E1 row); an UNDOCUMENTED-DEVIATION goes to E2 where it omits or changes a component of the paper's architecture and to E3 where it changes the drive, the representation or the time units; O3 is credited as PR-7.5 says. None of them supports E1's presence.",
    "pr_0_7_6": "(6) DOC-DEFECT rows do not block E1's REFUTED (PR-6.4), and E1 can be reported \"present, low relevance\", a value the plan's E1 row does not have;",
    "plan_e1_title": "Implementation defect: the memory's mathematics, discretization, numerics or drive timing are wrong",
    "plan_e1_presence": "a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0, or a disagreement with a reference beyond N3's gates / every clause FAITHFUL, EXTENSION or DELIBERATE-OMISSION (the last passed to E2), no DEFECT graded above LOW, every comparison within N3's gates",
}


def pr64(rows: list[dict[str, Any]], facts: dict[str, Any]) -> dict[str, Any]:
    p_block = [r["id"] for r in rows if r["id"].startswith("P") and r["verdict"] not in ("FAITHFUL", "EXTENSION", "DELIBERATE-OMISSION")]
    p_ud = [r["id"] for r in rows if r["id"].startswith("P") and r["verdict"] == "UNDOCUMENTED-DEVIATION"]
    defects = []
    for r in rows:
        if r["verdict"] == "DEFECT":
            defects.append({"row": r["id"], "grade": r["grade"], "subitems": [s["id"] for s in r.get("subitems", []) if s["verdict"] == "DEFECT"]})
    high = [d["row"] for d in defects if d["grade"] == "HIGH"]
    memory_high = [x for x in high if x != "J6"]
    study_check_defect = bool(facts["N3"]["study_d_with_defect"]) or facts["G1"]["by_grade"].get("DEFECT", 0) > 0
    supported_by = [f"{x} (a DEFECT row graded HIGH)" for x in high]
    if study_check_defect:
        supported_by.append(f"N3 and N4 grading DEFECT at operating points the study ran (N3 at d {', '.join(str(d) for d in facts['N3']['study_d_with_defect'])}; {facts['G1']['by_grade']['DEFECT']} of the study's {facts['G1']['cells']} cells DEFECT on their own inputs)")
    # PR-6.4 has four values. REFUTED also needs L4's C1 to C3 and L5's T1.1 and T1.4, so L0 never decides it; where
    # L0's own rows already block it (a P row outside the three classes, or a DEFECT above LOW), a DEFECT graded only
    # MEDIUM or LOW gives "present, low relevance"; otherwise, short of SUPPORTED, UNDETERMINED.
    refuted_blocked = bool(p_block) or any(d["grade"] != "LOW" for d in defects)
    if supported_by:
        verdict = "SUPPORTED"
    elif defects and refuted_blocked and all(d["grade"] in ("MEDIUM", "LOW") for d in defects):
        verdict = "present, low relevance"
    else:
        verdict = "UNDETERMINED"
    question_a = {
        "question": "Do the UNDOCUMENTED-DEVIATION rows P4 and P14 bear on E1's presence at all?",
        "text": [PR64_TEXT["refuted"], PR64_TEXT["routing"], "PR-0.7 " + PR64_TEXT["pr_0_7_6"]],
        "reading_literal": "They never support E1's presence (the routing sentence: 'None of them supports E1's presence'), but they do bear on the REFUTED branch: REFUTED requires every P row to be FAITHFUL, EXTENSION or DELIBERATE-OMISSION, and an UNDOCUMENTED-DEVIATION is none of those. While P4 and P14 stand, REFUTED is unavailable, and E1 short of SUPPORTED would be 'present, low relevance' while a DEFECT graded LOW stands (P3, and J7 since the result review; PR-6.4: a DEFECT exists, every DEFECT MEDIUM or LOW, neither SUPPORTED nor REFUTED), and UNDETERMINED only with no DEFECT left.",
        "reading_purposive": "Being routed to E2 and E3, they lie outside E1 altogether: they neither support presence nor block REFUTED, which would then turn on the DEFECT grades and the checks alone.",
        "text_supports": "the literal reading. The REFUTED clause enumerates three classes, the routing sentence speaks only to support, and the pre-registration states one exemption from REFUTED's condition, for DOC-DEFECT rows (PR-0.7 (6), recorded as a departure from the plan): an exemption for UNDOCUMENTED-DEVIATION rows would have to be read in. The plan's E1 row has the same enumeration. So the ledger's earlier statement (REFUTED unavailable while P4 and P14 are UNDOCUMENTED-DEVIATIONs) stands; it concerns only the REFUTED branch, not support.",
        "verdict_under_literal": verdict,
        "verdict_under_purposive": verdict,
        "matters_now": False,
        "why_not_now": "E1's presence is SUPPORTED on grounds neither reading touches (the HIGH DEFECT rows and the checks at study operating points), so the readings differ only if those were withdrawn by the result review.",
    }
    question_b = {
        "question": "Does J6, a DEFECT of the readout, count toward E1, whose plan row is titled for the memory?",
        "text": [PR64_TEXT["supported"], "the plan's E1 row, title: " + PR64_TEXT["plan_e1_title"], "the plan's E1 row, presence: " + PR64_TEXT["plan_e1_presence"]],
        "reading_operative": "Yes: PR-6.4's test is 'a ledger row is a DEFECT graded HIGH', and the plan's presence column says 'a paper clause or Juniper item (J1 to J11) the code gets wrong, graded HIGH by L0'; J6 is a Juniper item and a ledger row, a DEFECT graded HIGH.",
        "reading_title": "No: E1 is 'the memory's mathematics, discretization, numerics or drive timing', and the readout is not the memory; J6 would then be recorded as a DEFECT outside E1 (with its fixes R1 and R2) and support no explanation's presence.",
        "text_supports": "the operative reading: the pre-registration's own test names any ledger row, and the plan's presence column names any Juniper item; the title describes the explanation but states no criterion. The plan's E1 prior also lists the study's C.3 and E.1 fixes (R1, R2), which repair this very readout, under E1. Against it: E1's share (PR-6.6) is the factorial's MEMORY main effect (and ALIGNMENT's where credited), so no factor measures a readout defect's share; under the operative reading J6 supports presence while its share has no estimand. The result review concurs with the operative reading (lanes L and A) and adds the consequence for S: E1's share, as PR-6.6 measures it, covers J2's correction (MEMORY) only, so J6's share is NOT MEASURED unless a logged amendment adds the readout's correction (the intercept-only fit when GCV prefers it) as a factor or an arm, an amendment candidate for L5's pre-registration (post hoc; the pre-registration is not edited). Moot for presence, which J2 alone makes SUPPORTED.",
        "verdict_under_operative": verdict,
        "verdict_under_title": "SUPPORTED" if (memory_high or study_check_defect) else "UNDETERMINED",
        "matters_now": False,
        "why_not_now": "J2, a DEFECT of the memory's numerics graded HIGH, and the checks at the study's operating points support presence under either reading.",
    }
    return {
        "rule": "PR-6.4, quoted: " + PR64_TEXT["supported"] + " ... " + PR64_TEXT["refuted"] + " " + PR64_TEXT["routing"],
        "verdict": verdict,
        "supported_by": supported_by,
        "p_rows_not_faithful_extension_or_omission": p_block,
        "p_rows_undocumented_deviation": p_ud,
        "defect_rows": defects,
        "question_a_undocumented_deviations": question_a,
        "question_b_readout_defect": question_b,
        "deliberate_omissions_and_deviations_to_E2": [r["id"] for r in rows if r["verdict"] == "DELIBERATE-OMISSION" or (r["verdict"] == "UNDOCUMENTED-DEVIATION" and "E2" in r.get("routes", ""))],
        "deviations_to_E3": [r["id"] for r in rows if r["verdict"] == "UNDOCUMENTED-DEVIATION" and "E3" in r.get("routes", "")],
        "pending": [r["id"] for r in rows if str(r["verdict"]).startswith("pending") or str(r["grade"]).startswith("pending")],
    }


# ---------------------------------------------------------------------------------------------------------------------
# rendering


def code(text: str) -> str:
    """An inline code span that shows ``text`` literally, whatever backticks it holds."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    fence = "`" * (longest + 1)
    pad = " " if text.startswith("`") or text.endswith("`") or longest else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def cell(text: str) -> str:
    """A markdown table cell: pipes escaped, newlines removed."""
    return str(text).replace("\n", " ").replace("|", "\\|")


def loc_line(loc: dict[str, Any]) -> str:
    where = f" (extracted text, line {loc['found_at_line']})" if "found_at_line" in loc else ""
    return f"{label(loc)}{where}: {code(loc['quote'])}"


def render_row(row: dict[str, Any]) -> list[str]:
    out = [f"### {row['id']} -- {row['clause']}", ""]
    out.append(f"- **Verdict**: {row['verdict']}. **Grade**: {row['grade']}. {row['grade_reasoning']}")
    for key, name in (("paper", "Paper"), ("k0", "K0 (abr/keras-lmu, branch `paper`, 16ff3d40)"), ("hippo", "HiPPO (Gu et al. 2020)"), ("code", "Code"), ("design", "Design record")):
        if row.get(key):
            out.append(f"- **{name}**:")
            out.extend(f"  - {loc_line(loc)}" for loc in row[key])
    if not row.get("paper") and row["id"].startswith("J"):
        out.append("- **Paper**: silent on this item (a Juniper item).")
    out.append(f"- **Evidence**: {row['evidence']}")
    if row.get("checks"):
        out.append(f"- **Line L0-N's checks**: {', '.join(row['checks'])}.")
    for item in row.get("pending", []):
        if "decision" in item:
            out.append(f"- **Rule fixed before {item['check']}'s result**: {item['rule']}")
            out.append(f"  - **Result**: {item['result']}")
            out.append(f"  - **Decision**: {item['decision']}")
        else:
            out.append(f"- **Pending {item['check']}**: {item['rule']}")
    if row.get("study"):
        out.append(f"- **Where the study measured it**: {'; '.join(row['study'])}.")
    if row.get("routes"):
        out.append(f"- **Routes to**: {row['routes']}.")
    if row.get("issue"):
        out.append(f"- **Issue**: {row['issue']}.")
    if row.get("subitems"):
        out += ["", "| Sub-item | What | Verdict | Note |", "| --- | --- | --- | --- |"]
        out += [f"| {s['id']} | {cell(s['item'])} | {s['verdict']} | {cell(s['note'])} |" for s in row["subitems"]]
    out.append("")
    return out


def summary_table(rows: list[dict[str, Any]]) -> list[str]:
    out = ["| Row | Clause | Paper | Code at the pin | Verdict | Grade | Routes to | L0-N checks |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in rows:
        paper_loc = r["paper"][0]["where"] if r.get("paper") else ("HiPPO; " if r.get("hippo") else "") + "silent"
        code_locs = ", ".join(label(loc).replace("juniper_recurrence_model/", "") for loc in r.get("code", [])[:2]) or ", ".join(label(loc) for loc in r.get("design", [])[:1])
        checks = ", ".join(r.get("checks", [])) or "-"
        routes = r.get("routes", "-").split(" (")[0]
        out.append(f"| {r['id']} | {cell(r['clause'])} | {cell(paper_loc)} | {cell(code_locs)} | {r['verdict']} | {r['grade']} | {cell(routes)} | {cell(checks)} |")
    return out


def render_pr64(p: dict[str, Any]) -> list[str]:
    """PR-6.4's verdict and the two questions of its reading, each with the verdict under either reading."""
    qa, qb = p["question_a_undocumented_deviations"], p["question_b_readout_defect"]
    return [
        f"**Verdict: {p['verdict']}**, supported by " + "; ".join(p["supported_by"]) + ". It holds under every reading of the two questions below.",
        "",
        f"- DEFECT rows: {'; '.join(d['row'] + ' (' + d['grade'] + (', sub-items ' + ', '.join(d['subitems']) if d['subitems'] else '') + ')' for d in p['defect_rows'])}.",
        f"- P rows that are not FAITHFUL, EXTENSION or DELIBERATE-OMISSION: {', '.join(p['p_rows_not_faithful_extension_or_omission'])} (UNDOCUMENTED-DEVIATION: {', '.join(p['p_rows_undocumented_deviation'])}).",
        f"- To E2 (deliberate omissions, and deviations that omit or change the architecture): {', '.join(p['deliberate_omissions_and_deviations_to_E2'])}. To E3 (deviations of the drive, representation or time units): {', '.join(p['deviations_to_E3'])}; the ALIGNMENT factor is E3's (PR-7.5), since O3 is not graded a DEFECT.",
        f"- Still pending: {', '.join(p['pending']) or 'none'}.",
        "",
        f"**(a) {qa['question']}** The text: " + " / ".join(code(t) for t in qa["text"]),
        "",
        f"- Literal reading: {qa['reading_literal']} Verdict: {qa['verdict_under_literal']}.",
        f"- Purposive reading: {qa['reading_purposive']} Verdict: {qa['verdict_under_purposive']}.",
        f"- The text supports {qa['text_supports']} {qa['why_not_now']} The result review concurs with the literal reading (lanes L and A); moot for presence, which J2 alone makes SUPPORTED.",
        "",
        f"**(b) {qb['question']}** The text: " + " / ".join(code(t) for t in qb["text"]),
        "",
        f"- Operative reading: {qb['reading_operative']} Verdict: {qb['verdict_under_operative']}.",
        f"- Title reading: {qb['reading_title']} Verdict: {qb['verdict_under_title']}.",
        f"- The text supports {qb['text_supports']} {qb['why_not_now']}",
    ]


def render_ledger_md(result: dict[str, Any]) -> str:
    rows, xrows = result["rows"], result["x_rows"]
    ct, rg = result["derivations"]["contraction"], result["derivations"]["regime"]
    lines = [
        "# L0 clause ledger: juniper-recurrence's LMU against Voelker, Kajic and Eliasmith (2019)",
        "",
        f"Generated {result['generated_utc']} by `{result['script']['path']}` (sha256 `{result['script']['sha256']}`), from the rows written in it; every locator below was verified against its file when this was written (a miss stops the run). Pre-registration `{PREREG_PATH}` {PREREG_VERSION}, sha256 `{PREREG_SHA256}` (checked by activate(), which also verified every pinned file against `reports/2026-12-03_lmu-skill-reevaluation/infra/pins_manifest.json`). The same content, with every source's sha256, is `ledger.json` beside this file.",
        "",
        "- **Code locators** are `file:line` in the pinned juniper-recurrence-model 0.6.0 source (`tmp/reeval/pins/model/juniper_recurrence_model/`) or in the installed juniper-recurrence 0.8.1 wheel's app (`juniper_recurrence/`, under JuniperCascor1's site-packages).",
        f"- **K0** is the paper's code of record, branch `paper` of `abr/keras-lmu` at `{K0_COMMIT[:8]}`, read through the GitHub API; **HiPPO** is Gu, Dao, Ermon, Rudra and Re (2020), arXiv 2008.07669, read from its PDF. Both are kept under `tmp/reeval/l0p/ext/` with their sha256 in `ledger.json`. A notebook locator counts its cell and its line from 0 (capacity.ipynb's cell 2, line 60 is the third cell's 61st line); every other locator counts lines from 1.",
        "- **Verdicts** follow PR-6.1 and **grades** PR-6.2 of the pre-registration; each grade names the PR-6.2 clause it rests on (clause 1: the difference changes the memory, the readout's inputs or outputs, or the drive timing beyond N3's ADEQUATE gate at the study's operating points; clause 2: N8's rule; clause 3: an omission L4 or L5 must measure for E2 or E3). `n/a` marks a FAITHFUL row. Where a verdict or grade needed line L0-N's numbers, the row keeps the rule written before any of those numbers was read, then the result and the decision the rule gives; anything decided beyond a rule is labelled POST HOC. Line L0-N's outputs are hash-verified against its `checks_summary.md` when this file is written, and every fact a decision rests on is asserted (`ledger.json`, `l0n`). The L0 result review's accepted fixes (2026-12-03, three lanes) are applied: each text it changed names the lane ('result review, lane L', 'R' or 'A'), and the review is recorded in section 13 of `notes/JUNIPER_2026-12-03_JUNIPER-RECURRENCE_LMU-VS-VOELKER-2019-IMPLEMENTATION-AUDIT.md`.",
        "- **Nothing here rests on the plan's Part 3.2 or 3.3** without a re-derivation: each row's evidence is the cited code, paper, K0, HiPPO or design-record text, a derivation below, or a check of line L0-N.",
        "",
        "## Summary",
        "",
        *summary_table(rows),
        "",
        "Documentation findings outside the code (the design record and the prior audit):",
        "",
        *summary_table(xrows),
        "",
        "## E1's presence (PR-6.4)",
        "",
        *render_pr64(result["pr_6_4"]),
        "",
        "## The rows",
        "",
    ]
    for row in rows:
        lines += render_row(row)
    lines += ["## Documentation findings outside the code", ""]
    for row in xrows:
        lines += render_row(row)
    lines += [
        "## Derivations (not N1 to N8)",
        "",
        "### derivations.contraction (row J11b)",
        "",
        ct["what"],
        "",
        "| d | numerical abscissa of A |",
        "| --- | --- |",
        *[f"| {d} | {v:+.4f} |" for d, v in ct["numerical_abscissa"].items() if int(d) in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64)],
        "",
        f"All 64 values are in `ledger.json`; the abscissa is positive for every d from {ct['first_d_with_positive_abscissa']} to 64: {ct['all_positive_from_first']}. Second path: {ct['abscissa_sign_exact_method']} Exact signs: {sum(1 for v in ct['abscissa_sign_exact'].values() if v == 'negative')} negative (d {', '.join(d for d, v in ct['abscissa_sign_exact'].items() if v == 'negative')}), {sum(1 for v in ct['abscissa_sign_exact'].values() if v == 'positive')} positive, {sum(1 for v in ct['abscissa_sign_exact'].values() if v == 'undecided')} undecided.",
        "",
        "| d | max over h of the 2-norm of expm(A h) | at h = dt/theta | 2-norm at h = 10 |",
        "| --- | --- | --- | --- |",
        *[f"| {d} | {v['max_norm']:.4f} | {v['at_h']:.4g} | {v['norm_at_h_10']:.3e} |" for d, v in ct["max_norm_over_h"].items()],
        "",
        "At the study's default theta (2-norm of Abar):",
        "",
        "| Operating point | 2-norm of Abar |",
        "| --- | --- |",
        *[f"| {k} | {v:.6f} |" for k, v in ct["norm_at_study_defaults"].items()],
        "",
        ct["reading"],
        "",
        "### derivations.regime (row P12's operating-regime lead)",
        "",
        rg["what"],
        "",
        "| theta (days) | d | omega at theta omega/d = 1 (rad/day) | its period (days) | theta omega/d, 7-day period | 30-day | 91-day |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        *[f"| {t['theta_days']:g} ({t['theta_source']}) | {t['d']} | {t['omega_at_ratio_1_rad_per_day']} | {t['period_at_ratio_1_days']} | {t['theta_omega_over_d']['period 7 days']} | {t['theta_omega_over_d']['period 30 days']} | {t['theta_omega_over_d']['period 91 days']} |" for t in rg["table"]],
        "",
        rg["reading"],
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"


def render_disposition_md(result: dict[str, Any], annotations: dict[str, Any], annotations_sha: str) -> str:
    groups = annotations["groups"]
    counts = annotations["counts"]
    in_scope = [g for g in groups if not DISPOSITION[g["group_id"]].get("out_of_scope")]
    lines = [
        "# The annotated paper: every stroke, its reading and its disposition",
        "",
        f"Generated {result['generated_utc']} by `{result['script']['path']}` from `annotations.json` (sha256 `{annotations_sha}`, written by `util/ad-hoc/2026-12-03_lmu_reeval_l0p_annotations.py`) and the readings recorded in the generating script. The annotated copy is `{rel(ANNOTATED_PDF)}` (sha256 `{sha256_file(ANNOTATED_PDF)}`). Pre-registration {PREREG_VERSION}, sha256 `{PREREG_SHA256}`.",
        "",
        "## How the strokes were found and read",
        "",
        f"- **Located**: every `/Ink` annotation's `/InkList` points read with pypdf ({counts['strokes']} strokes, all with appearance streams; no text and no author key), their bounding boxes in PDF points (origin at the page's bottom-left), grouped per page when their ink boxes come within {annotations['parameters']['join_pt']:g} pt ({counts['groups']} groups).",
        f"- **Rendered**: each annotated page by poppler's `pdftoppm` in grayscale; per group a crop with a {annotations['parameters']['margin_pt']:g}-pt context margin at {annotations['parameters']['crop_dpi']} dpi (`<group>.png`), and per page an overview at {annotations['parameters']['overview_dpi']} dpi with every group boxed and numbered (`pageNN_overview.png`); every PNG is under 400 KB. Colour crops at 170 dpi, used for reading, stay in scratch (`tmp/reeval/l0p/crops_color/`).",
        f"- **Read**: by viewing every group's colour crop. **No stroke is handwriting**: by shape, {counts['shapes']['swipe']} strokes are horizontal highlighter swipes (at least three times as wide as tall, zig-zagging over the lines they mark), {counts['shapes']['tap']} are taps (two points, a 10 by 10 pt segment), and {counts['shapes']['other']} are other marks (a scribble over a citation and two short marks in a margin and between columns, seen in the crops); no stroke is taller than {counts['max_stroke_height_pt']:.1f} pt. A reading is therefore the printed text a group highlights, quoted as printed. Nothing was illegible.",
        f"- **Cross-checked**: the printed words each stroke passes over (poppler's `pdftotext -bbox`; a word whose box centre lies within {annotations['parameters']['cover_tol_pt']:g} pt of the stroke's polyline) agree with every reading; where the extracted text adds a boundary word the swipe only touched, the row says so.",
        f"- **Colour**: five colours, used by topic: orange on pages 1 to 3 (the layer's equations and definitions, and citation [38]), blue on interpretive passages (n against d, kernels and encoders, Mackey-Glass, scalability, spiking precision), green on what the paper leaves optional (training the memory, variants, several memories), yellow on the three experiment headings, red on section 4 and reference [38]. No inference here rests on the colours. Strokes dated {counts['modified_range'][0]} to {counts['modified_range'][1]} (the `/M` key).",
        "",
        "| Page | Strokes | Groups |",
        "| --- | --- | --- |",
        *[f"| {p} | {counts['per_page_strokes'][p]} | {counts['per_page_groups'][p]} |" for p in counts["per_page_strokes"]],
        f"| all | {counts['strokes']} | {counts['groups']} |",
        "",
        f"All {counts['strokes']} strokes lie in exactly one group, and all {len(groups)} groups are dispositioned: {len(in_scope)} to ledger rows, {len(groups) - len(in_scope)} out of scope (taps with no content). Page 9 (references) carries no annotation.",
        "",
        "## The groups",
        "",
        "| Group | Page, where | Box (pt) [x0, y0, x1, y1] | Strokes (shapes) | Colour | Reading | Disposition | Crop |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for g in groups:
        disp = DISPOSITION[g["group_id"]]
        shapes = ", ".join(f"{n} {k}" for k, n in g["shapes"].items())
        if disp.get("out_of_scope"):
            verdict = f"out of scope: {disp['out_of_scope']}"
        else:
            verdict = "ledger " + ", ".join(disp["rows"]) + (f": {disp['note']}" if disp.get("note") else "")
        reading = disp["reading"] + (f" ({disp['extracted_differs']})" if disp.get("extracted_differs") else "")
        box = ", ".join(f"{v:.1f}" for v in g["bbox"])
        lines.append(f"| {g['group_id']} | {g['page']}, {cell(disp['where'])} | [{box}] | {len(g['stroke_ids'])} ({shapes}) | {', '.join(g['colours'])} | {cell(reading)} | {cell(verdict)} | `{g['crop']['file']}` |")
    rows_hit: dict[str, list[str]] = {}
    for gid, disp in DISPOSITION.items():
        for r in disp["rows"]:
            rows_hit.setdefault(r, []).append(gid)
    lines += [
        "",
        "## Ledger rows the annotations address",
        "",
        "| Row | Groups |",
        "| --- | --- |",
        *[f"| {r} | {', '.join(sorted(v))} |" for r, v in sorted(rows_hit.items(), key=lambda kv: (kv[0][0], int(re.sub(r'[^0-9]', '', kv[0]) or 0)))],
        "",
        "The annotations concentrate on the paper's layer (equations (6) and (7), the hidden state and the encoders: page 3), its characteristics (section 4) and its source (reference [38]), which are the components the model omits (P7, P8, P11, P13) and the derivation it keeps (P1 to P3, P6); no annotation marks the discretisation (equations (4) and (5)), where the drive-timing deviation lies (P4).",
        "",
    ]
    return "\n".join(lines).rstrip() + "\n"


def run(args: argparse.Namespace) -> None:
    pinned = load_pinned()
    activation = pinned.activate(prereg_path=PREREG_PATH, prereg_sha256=PREREG_SHA256, blas_threads="1")
    manifest = pinned.load_manifest()
    fetched = {}
    for name, want in FETCHED_SHA256.items():
        path = SCRATCH / "ext" / name
        got = sha256_file(path) if path.is_file() else None
        if got != want:
            raise SystemExit(f"{rel(path)} has sha256 {got}, not the {want} recorded when it was fetched: refusing")
        fetched[name] = {"path": rel(path), "sha256": got, "from": FETCHED_FROM[name]}
    sources = Sources(manifest)
    rows = []
    for row in [*P_ROWS, *J_ROWS]:
        checked = dict(row)
        for key in ("paper", "k0", "hippo", "code", "design"):
            checked[key] = [sources.verify(loc) for loc in row.get(key, [])]
        if checked["verdict"] not in VERDICTS and not str(checked["verdict"]).startswith("pending"):
            raise SystemExit(f"{row['id']}: unknown verdict {checked['verdict']!r}")
        if checked["grade"] not in (*GRADES, "n/a") and not str(checked["grade"]).startswith("pending"):
            raise SystemExit(f"{row['id']}: unknown grade {checked['grade']!r}")
        if checked["verdict"] != "FAITHFUL" and not (checked.get("code") or checked.get("design")):
            raise SystemExit(f"{row['id']}: a non-FAITHFUL row needs a code or design-record locator")
        rows.append(checked)
    want_ids = [f"P{i}" for i in range(1, 15)] + [f"J{i}" for i in range(1, 12)]
    if [r["id"] for r in rows] != want_ids:
        raise SystemExit(f"rows {[r['id'] for r in rows]} are not P1 to P14 and J1 to J11 in order")
    missing = [r["id"] for r in rows if not r.get("code") and not r.get("design")]
    if missing:
        raise SystemExit(f"rows without a code locator: {missing}")
    x_rows = []
    for row in X_ROWS:
        checked = dict(row)
        for key in ("paper", "k0", "hippo", "code", "design"):
            checked[key] = [sources.verify(loc) for loc in row.get(key, [])]
        x_rows.append(checked)

    annotations_path = ANNOT_DIR / "annotations.json"
    annotations = json.loads(annotations_path.read_text(encoding="utf-8"))
    group_ids = [g["group_id"] for g in annotations["groups"]]
    if sorted(group_ids) != sorted(DISPOSITION):
        raise SystemExit(f"groups without a disposition: {sorted(set(group_ids) - set(DISPOSITION))}; dispositions without a group: {sorted(set(DISPOSITION) - set(group_ids))}")
    stroke_groups = [s.get("group_id") for s in annotations["strokes"]]
    if None in stroke_groups or len(stroke_groups) != annotations["counts"]["strokes"]:
        raise SystemExit("a stroke lies in no group")
    known = {r["id"] for r in rows} | {r["id"] for r in x_rows}
    for gid, disp in DISPOSITION.items():
        if not disp["rows"] and not disp.get("out_of_scope"):
            raise SystemExit(f"{gid}: neither ledger rows nor an out-of-scope reason")
        unknown = [r for r in disp["rows"] if r not in known]
        if unknown:
            raise SystemExit(f"{gid}: unknown ledger rows {unknown}")

    derivations = {"contraction": derive_contraction(), "regime": derive_regime()}
    l0n = load_l0n()
    still_pending = [r["id"] for r in [*rows, *x_rows] if str(r["verdict"]).startswith("pending") or str(r["grade"]).startswith("pending")]
    if still_pending:
        raise SystemExit(f"rows still pending after assembly: {still_pending}")
    docs = {name: sha256_file(REPO / name) for name in CITED_DOCS}
    result: dict[str, Any] = {
        "what": "The L0 clause ledger (plan Part 5, Method 1): rows P1 to P14 and J1 to J11 with both locators, a verdict (PR-6.1) and a skill-relevance grade (PR-6.2), rows X1 to X4 for documentation outside the code, two derivations, and E1's presence by PR-6.4. Line L0-P; assembled after line L0-N finished: every verdict or grade that needed L0-N's numbers is decided by the rule written before them, from L0-N's hash-verified outputs.",
        "l0n": l0n,
        "generated_utc": utc_now(),
        "script": {"path": rel(__file__), "sha256": sha256_file(__file__)},
        "prereg": {"path": PREREG_PATH, "version": PREREG_VERSION, "sha256_written_against": PREREG_SHA256, "check": activation.get("prereg")},
        "activate": activation,
        "inputs": {
            "paper_pdf": {"path": rel(PAPER_PDF), "sha256": sha256_file(PAPER_PDF)},
            "annotated_pdf": {"path": rel(ANNOTATED_PDF), "sha256": sha256_file(ANNOTATED_PDF)},
            "paper_text": {"path": rel(PAPER_TXT), "sha256": sha256_file(PAPER_TXT)},
            "annotations_json": {"path": rel(annotations_path), "sha256": sha256_file(annotations_path)},
            "fetched": fetched,
            "cited_documents": docs,
            "files_read_for_locators": dict(sorted(sources.used.items())),
        },
        "rows": rows,
        "x_rows": x_rows,
        "derivations": derivations,
        "pr_6_4": pr64(rows, l0n["facts"]),
        "counts": {
            "verdicts": {v: sum(1 for r in rows if r["verdict"] == v) for v in (*VERDICTS, "pending N3, N4")},
            "grades": {g: sum(1 for r in rows if r["grade"] == g) for g in (*GRADES, "n/a")},
            "grades_pending": [r["id"] for r in rows if str(r["grade"]).startswith("pending")],
            "locators_verified": sum(len(r[k]) for r in [*rows, *x_rows] for k in ("paper", "k0", "hippo", "code", "design")),
        },
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    md_path = OUT_DIR / "ledger.md"
    md_path.write_text(render_ledger_md(result), encoding="utf-8")
    disp_path = ANNOT_DIR / "disposition.md"
    disp_path.write_text(render_disposition_md(result, annotations, sha256_file(annotations_path)), encoding="utf-8")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    fragment = SCRATCH / "ledger_summary_fragment.md"
    fragment.write_text("\n".join([*summary_table(rows), "", *summary_table(x_rows)]) + "\n", encoding="utf-8")
    result["outputs"] = {rel(p): sha256_file(p) for p in (md_path, disp_path, fragment)}
    json_path = OUT_DIR / "ledger.json"
    json_path.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    record = {"ledger.json": sha256_file(json_path), **result["outputs"]}
    (SCRATCH / "ledger_outputs.sha256.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"wrote": record, "counts": result["counts"], "e1_presence": result["pr_6_4"]["verdict"], "supported_by": result["pr_6_4"]["supported_by"]}, indent=1, ensure_ascii=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("run", help="verify every locator, derive, and write the ledger and the disposition")
    args = parser.parse_args()
    if args.command == "run":
        run(args)


if __name__ == "__main__":
    main()
