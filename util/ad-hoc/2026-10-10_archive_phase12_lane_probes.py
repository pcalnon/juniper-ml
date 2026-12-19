#!/usr/bin/env python
# ---------------------------------------------------------------------------
# Project     : Juniper
# Sub-Project : juniper-ml (ad-hoc)
# Application : canopy E2E validation arc
# Author      : Paul Calnon
# License     : MIT License
# Created     : 2026-10-10
# Status      : ad-hoc — provenance copy of one review's lane probes; RETAINED as provenance (owner policy 2026-08-25)
# ---------------------------------------------------------------------------
"""Copy the Phase 12 review lanes' own probe scripts out of tmpfs into ``util/ad-hoc/``, one round at a time.

The ledger's Phase 12 (``notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md``) rests in part on what
its review lanes executed: Lane 12-A2's own readers of the raw transcripts, Lane 12-A3's mutations, known-answer
runs and its live injector variant, and the B lanes' extraction and walk probes. Their scratch directories are
tmpfs, which a reboot deletes, so the scripts are copied here with a provenance header, the file's content otherwise
unchanged. A file holding a secret shape or an e-mail address (other than a ``noreply`` one) is refused, and the
run stops before writing anything. This is ``2026-10-05_archive_phase11_lane_probes.py``'s procedure, for Phase 12.

Copied: each lane's OWN scripts. Not copied: the copies the lanes made of repo or canopy files (Lane 12-A1's
``cc_*``, ``dm_*`` and ``tpg_*``, Lane 12-B1's ``cc_*``, ``dm_*`` and ``drive.py``, byte-identical to the latency
drive, and Lane 12-B2's ``const_*`` and ``dm_*``; every lane's tree of repo or canopy files), their outputs, and
Lane 12-A2's shell helper ``bin/canopy_py.bash``, which only runs a script in the canopy environment and would fall
under this repo's shellcheck hook. Lane 12-A3's live injector variant sat inside its copy of the repo's
``util/ad-hoc/`` so its imports resolved; it is copied from there.

Round 2's lanes (12-R2A and 12-R2B) are archived the same way, with ``--round 2``. Not copied from them: their copies
of canopy's and this repo's files (Lane 12-R2A's ``cc_*``, ``dm_*``, ``pre_edit/``, ``r1/`` and ``canopy25c/``; Lane
12-R2B's ``ex/`` and ``tree_*``), their replay and mutation trees, and their outputs.

Round 3's lanes (12-R3A and 12-R3B) likewise, with ``--round 3``. Not copied from them: Lane 12-R3A's ``ev/``,
``verbatim/`` and ``pass_r2.py``, and Lane 12-R3B's ``probes*/``, ``r2_corr.py``, ``census_v2.py``, ``fmc_probe.py``
and the six files in its ``bin/`` that are byte-identical copies of this repo's (``codeql_fixes``, ``prescreen``,
``release_trace``, ``deps_diff``, ``compare_wiring`` and ``e2e_finding_triage``). Lane 12-R3B's scratch directory kept
``mktemp``'s default name.

Round 4's lanes (12-R4A and 12-R4B) likewise, with ``--round 4``. Not copied from them: Lane 12-R4A's ``pass_r3.py``
and ``prescreen_tool/``, byte-identical copies of this repo's files, and its ``after/``, ``at5996/``, ``canopy/``,
``rebuild*/``, ``replay/`` and ``verbatim/`` trees; Lane 12-R4B's ``pass3.py``, ``prescreen.py``, ``release_trace.py``
and ``triage.py``, likewise byte-identical copies, its ``arch_r3/`` (the 16 archived round-3 probes, byte-identical),
and its ``c25/``, ``c4f/``, ``v070/``, ``v080/``, ``v081/``, ``census/`` and ``replay/`` trees. Lane 12-R4B made its
scratch directory under ``/tmp`` itself, outside the session's scratchpad, so its entry is an absolute path.

Round 5's lanes (12-R5A and 12-R5B) likewise, with ``--round 5``. Not copied from them: Lane 12-R5A's ``bin/archiver.py``,
``bin/codeql_fixes.py``, ``bin/e2e_finding_triage.py`` and ``bin/round4_corrections.py``, and Lane 12-R5B's
``codeql_prescreen.py``, ``e2e_finding_triage.py`` and ``pass_r4.py``, all byte-identical copies of this repo's
files; Lane 12-R5A's ``blobs/``, ``blobs5996/``, ``changed_at7942/``, ``canopy/`` and replay and rebuild trees, and
Lane 12-R5B's ``pre_r4/`` (20 files, byte-identical to the archive), ``canopy/`` and ``replay_tree/``.

Round 6's lanes (12-R6A and 12-R6B) likewise, with ``--round 6``. Not copied from them: Lane 12-R6A's
``scripts/archiver.py``, ``scripts/codeql_fixes.py``, ``scripts/e2e_finding_triage.py`` and ``scripts/round5_pass.py``,
and Lane 12-R6B's ``r5/``, ``tools/`` and ``ev/`` files, all byte-identical copies of this repo's files; Lane
12-R6A's ``verbatim_r5/`` (the archived round-5 probes before their CodeQL edits; corrected in round 7, Lane 12-R7A),
``pairs/`` and ``changed_at3e/``, which hold only copies, and its replay, rebuild and canopy trees, and Lane 12-R6B's
``arch5/`` (16 files, byte-identical to the archive), ``canopy/`` and ``replay_tree/``.

Round 7's lanes (12-R7A and 12-R7B) likewise, with ``--round 7``. Not copied from them: Lane 12-R7A's
``bin/e2e_finding_triage.py`` and ``bin/r6pass.py`` and Lane 12-R7B's ``pass6.py`` and ``triage.py``, byte-identical
copies of this repo's files; Lane 12-R7A's ``archived_edf/``, ``rebuild_verbatim/`` and ``ev/`` (copies of the
archive and of this repo's files at two commits), its ``at_edf/``, ``canopy/``, ``changed_at_edf/``, ``pairs/``,
``rebuild/`` and ``replay/`` trees and its empty ``at_3e7/``; and Lane 12-R7B's ``canopy/``, ``ev/`` and
``replay_tree/``. Every one of those trees holds only copies of this repo's or canopy's files, or the archiver's output
(the trees' list corrected in round 8, Lane 12-R8A).

Round 8's lanes (12-R8A and 12-R8B) likewise, with ``--round 8``. Not copied from them: Lane 12-R8B's ``pass_r7.py``
and ``bin/triage_r7.py``, byte-identical copies of this repo's files; Lane 12-R8A's ``archived_2df/``, ``at_2df/``,
``at_edf/``, ``canopy/``, ``ev/``, ``pairs/``, ``prescreen_tree/``, ``rebuild/``, ``replay/`` and ``verbatim_r7/``, and
Lane 12-R8B's ``after/``, ``canopy/``, ``orig/`` and ``replay/``, which hold only copies of this repo's or canopy's
files, the archiver's output and the probes' outputs, except that Lane 12-R8A's ``pairs/a_cmp_transcripts/`` and
``pairs/a_extract/`` hold two round-7 probes with one path constant re-pointed so that they could run (corrected in
round 9, Lane 12-R9A).

Round 9's lanes (12-R9A and 12-R9B) likewise, with ``--round 9``. Not copied from them: Lane 12-R9A's
``bin/archiver.py``, ``bin/codeql_fixes.py``, ``bin/e2e_finding_triage.py`` and ``pass/r8_pass.py`` and Lane 12-R9B's
``pass8.py`` and ``bin/triage.py``, byte-identical copies of this repo's files; Lane 12-R9B's ``dm_merge.py``,
``dm_parent.py``, ``dm_p9parent.py``, ``mp_merge.py`` and ``demo_mode.py``, byte-identical copies of canopy's; and Lane
12-R9A's ``after/``, ``archived/``, ``canopy/``, ``canopy_tree/``, ``ev/``, ``pairs_ev/``, ``prescreen_tree/``,
``rebuild/``, ``rebuild7/``, ``rep/``, ``replay/`` and ``verbatim_r8/`` and Lane 12-R9B's ``replay_tree/``, which hold
only copies of this repo's or canopy's files, the archiver's output and the probes' outputs.

Round 10's lanes (12-R10A and 12-R10B) likewise, with ``--round 10``. Not copied from them: Lane 12-R10A's
``src/constants_4f69524b.py``, ``src/dm_25c5c887.py``, ``src/dm_4f69524b.py``, ``src/mp_9fbd697a.py`` and
``src/mp_d11bfcd6.py`` and Lane 12-R10B's ``dm_merge.py``, ``dm_parent.py`` and ``mp_merge.py``, byte-identical copies
of canopy's files, and Lane 12-R10B's ``triage_3e566cd1.py``, this repo's triage tool as it stood at ``3e566cd1``; and
Lane 12-R10A's ``at2c/``, ``at80/``, ``ev/``, ``pairs/``, ``prescreen_tree/``, ``rebuild/``, ``rebuild78/``, ``rep/``,
``replay/``, ``tmp/`` and ``verbatim_r9/`` and Lane 12-R10B's ``replay/``, which hold only copies of this repo's or
canopy's files, the archiver's output and the probes' outputs.

Targets are ``util/ad-hoc/2026-10-10_phase12_r<round>_<lane>_<name>``. Paths and ports inside are the lane's own.

Usage:
    python3 util/ad-hoc/2026-10-10_archive_phase12_lane_probes.py [--round 1] [--dry-run]
"""

import argparse
import re
import sys
from pathlib import Path

SCRATCH = Path("/tmp/claude-1000/-home-pcalnon-Development-python-Juniper-juniper-ml/afdd6855-d0bf-4031-ba5a-00221554bed6/scratchpad")
OUT = Path(__file__).resolve().parent
DATE = "2026-10-10"
#: lane -> (its directory, its label, its own scripts, each relative to the directory)
LANES = {
    1: {
        "a1": ("lane12A1.zSMUqG", "Lane 12-A1 (measurement re-creation, source-first)", ["deps_diff.py", "pacer_hash.py", "phrase_search.py"]),
        "a2": (
            "lane12a2.a3XwwV",
            "Lane 12-A2 (measurement re-creation, raw-evidence-first)",
            [
                "bin/allow_reader.py",
                "bin/cadence_reader.py",
                "bin/census_reader.py",
                "bin/census_totals_mine.py",
                "bin/deps_diff.py",
                "bin/dump_range.py",
                "bin/extract.py",
                "bin/inj_early.py",
                "bin/inj_reader.py",
                "bin/peek.py",
                "bin/release_gap.py",
            ],
        ),
        "a3": (
            "lane12A3.NUjtl1",
            "Lane 12-A3 (instrument adequacy)",
            [
                "frozen/util/ad-hoc/lane12A3_fi_variant.py",
                "work/aa_dump.py",
                "work/at_check.py",
                "work/classify_all.py",
                "work/cs_from_tree.py",
                "work/cs_names.py",
                "work/deps_feeders.py",
                "work/episodes_by_writer.py",
                "work/fi_dump.py",
                "work/fi_gaps.py",
                "work/fi_live_check.py",
                "work/fi_live_timeline.py",
                "work/fm_dump.py",
                "work/full_diff.py",
                "work/gate_check.py",
                "work/lane_dump.py",
                "work/latency_probe.py",
                "work/linerefs.py",
                "work/mut_release_trace.py",
                "work/mut_totals.py",
            ],
        ),
        "b1": ("lane12b1.Lp9zxj", "Lane 12-B1 (analysis review, adversarial against closure)", ["status_limits.py"]),
        "b2": ("lane12B2.PE50ln", "Lane 12-B2 (analysis review, adversarial on universal claims and omissions)", ["extract.py", "extract_files.py", "push_walk.py", "scan_mentions.py"]),
    },
    2: {
        "a": (
            "lane12R2A.LFK2b7",
            "Lane 12-R2A (measurement re-creation, on round 1's corrections)",
            [
                "bin/clamp_and_110.py",
                "bin/cmp_dirs.py",
                "bin/find_census.py",
                "bin/garchive.py",
                "bin/gate_check.py",
                "bin/gx.py",
                "bin/inj_reader.py",
                "bin/my_census_reader.py",
                "bin/my_mutations.py",
                "bin/run_probe_pairs.py",
                "bin/run_trace_all.py",
            ],
        ),
        "b": (
            "lane12r2b.loIQUO",
            "Lane 12-R2B (analysis review, adversarial, on round 1's corrections)",
            ["cx.py", "extract.py", "fires_scan.py", "mirror.py", "release_scan.py", "run_trace.py"],
        ),
    },
    3: {
        "a": (
            "lane12R3A.LICwzA",
            "Lane 12-R3A (measurement re-creation, on round 2's corrections)",
            [
                "bin/cadence_periods.py",
                "bin/census_peek.py",
                "bin/cmp_archive.py",
                "bin/cmp_replay.py",
                "bin/extract.py",
                "bin/handler_gate.py",
                "bin/inflight.py",
                "bin/inj_dump.py",
                "bin/inj_summary.py",
                "bin/prescreen_all.py",
                "bin/req_window.py",
                "bin/shape.py",
            ],
        ),
        "b": (
            "tmp.ARbJPNm0rf",
            "Lane 12-R3B (analysis review, adversarial, on round 2's corrections)",
            ["bin/extract_probes.py", "bin/inj.py", "bin/periods.py", "bin/reverse_r2_edits.py"],
        ),
    },
    4: {
        "a": (
            "lane12R4A.B86lgL",
            "Lane 12-R4A (measurement re-creation, on round 3's corrections)",
            [
                "bin/extract.py",
                "bin/extract_canopy.py",
                "bin/pair_run.py",
                "bin/peek_json.py",
                "bin/prescreen_all.py",
                "bin/r3b_copies.py",
                "bin/rebuild_r2.py",
                "bin/rebuild_r3.py",
                "bin/report_chars.py",
                "bin/run_selftests.py",
                "bin/show.py",
                "bin/unarchived.py",
            ],
        ),
        "b": (
            "/tmp/tmp.ejIeInSlRr",
            "Lane 12-R4B (analysis review, adversarial, on round 3's corrections)",
            ["extract.py", "extract_census.py", "prescreen_lanes.py", "replay3.py", "run_selftests.py"],
        ),
    },
    5: {
        "a": (
            "lane12R5A.a1GyI5",
            "Lane 12-R5A (measurement re-creation, on round 4's corrections)",
            ["bin/cadence.py", "bin/extract_canopy.py", "bin/extract_ml.py", "bin/pair_run.py", "bin/prescreen_changed.py"],
        ),
        "b": (
            "lane12R5B.B29F57",
            "Lane 12-R5B (analysis review, adversarial, on round 4's corrections)",
            [
                "cadence_stats.py",
                "census_props.py",
                "census_req.py",
                "extract.py",
                "extract2.py",
                "extract_canopy.py",
                "peek_cadence.py",
                "peek_census.py",
                "prescreen_r4.py",
                "replay.py",
                "triage_run.py",
            ],
        ),
    },
    6: {
        "a": (
            "lane12R6A.EYWGbA",
            "Lane 12-R6A (measurement re-creation, on round 5's corrections)",
            [
                "scripts/census_store_writes.py",
                "scripts/cmp_archive.py",
                "scripts/lane_file_census.py",
                "scripts/own_counts.py",
                "scripts/pair_runs.py",
                "scripts/prescreen_changed.py",
                "scripts/replay_driver.py",
                "scripts/report_lengths.py",
            ],
        ),
        "b": (
            "lane12R6B.kagHIq",
            "Lane 12-R6B (analysis review, adversarial, on round 5's corrections)",
            ["census_props.py", "cgrep.py", "extract.py", "replay.py"],
        ),
    },
    7: {
        "a": (
            "lane12R7A.5JjGiQ",
            "Lane 12-R7A (measurement re-creation, on round 6's corrections)",
            [
                "bin/canopy_blobs.py",
                "bin/cmp_archived.py",
                "bin/cmp_transcripts.py",
                "bin/extract.py",
                "bin/extract_evidence.py",
                "bin/headers.py",
                "bin/lane_census.py",
                "bin/lines.py",
                "bin/own_counts.py",
                "bin/pair_runs.py",
                "bin/prescreen_changed.py",
                "bin/report_lengths.py",
            ],
        ),
        "b": (
            "lane12R7B.YMiD9P",
            "Lane 12-R7B (analysis review, adversarial, on round 6's corrections)",
            [
                "canopy_extract.py",
                "census_probe.py",
                "extract.py",
                "f055_probe.py",
                "f055_values.py",
                "inj_probe.py",
                "mc07_probe.py",
                "mentions.py",
                "replay.py",
                "show.py",
            ],
        ),
    },
    8: {
        "a": (
            "lane12R8A.KEhEbh",
            "Lane 12-R8A (measurement re-creation, on round 7's corrections)",
            [
                "bin/canopy_extract.py",
                "bin/census_props.py",
                "bin/cmp_reports.py",
                "bin/dir_census.py",
                "bin/extract.py",
                "bin/find_tool_runs.py",
                "bin/inj_reader.py",
                "bin/lane_census.py",
                "bin/own_counts.py",
                "bin/pair_r7.py",
            ],
        ),
        "b": (
            "lane12R8B.h5n4yT",
            "Lane 12-R8B (analysis review, adversarial, on round 7's corrections)",
            ["bin/canopy_extract.py", "bin/demo_epoch_rate.py", "bin/extract.py", "bin/lines.py"],
        ),
    },
    9: {
        "a": (
            "lane12R9A.qrbWIB",
            "Lane 12-R9A (measurement re-creation, on round 8's corrections)",
            [
                "bin/canopy_extract.py",
                "bin/census_inflight.py",
                "bin/cmp_archive.py",
                "bin/cmp_reports_r8.py",
                "bin/lane_census.py",
                "bin/lane_census_v2.py",
                "bin/outputs_census.py",
                "bin/own_counts.py",
                "bin/pair_r8.py",
                "bin/prescreen_changed.py",
            ],
        ),
        "b": (
            "lane12R9B.Bc7AbP",
            "Lane 12-R9B (analysis review, adversarial, on round 8's corrections)",
            ["bin/extract.py", "bin/inj.py", "bin/latency_epochs.py", "bin/latency_json.py", "bin/phase9.py", "bin/replay.py"],
        ),
    },
    10: {
        "a": (
            "lane12R10A.q2NCDN",
            "Lane 12-R10A (measurement re-creation, on round 9's corrections)",
            [
                "src/cmp_archive.py",
                "src/inj_read.py",
                "src/lane_census.py",
                "src/lines.py",
                "src/own_reader.py",
                "src/pair_runs.py",
                "src/phase9_read.py",
                "src/prescreen_changed.py",
            ],
        ),
        "b": (
            "lane12R10B.BoAldf",
            "Lane 12-R10B (analysis review, adversarial, on round 9's corrections)",
            ["bin/inj_gaps.py", "bin/peek_json.py", "bin/phase9_samples.py", "bin/replay_steps.py", "bin/run_pass.py"],
        ),
    },
}
SECRET = re.compile(
    r"(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}|(?<![A-Za-z0-9])hf_[A-Za-z0-9]{20,}|(?<![A-Za-z0-9])pypi-[A-Za-z0-9_-]{50,}"
    r"|xox[abposr]-[A-Za-z0-9-]{10,}|AGE-SECRET-KEY-|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,})"
)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def header(lane_label: str, rel: str, dirname: str, rnd: int) -> str:
    lines = [
        f"ARCHIVED VERBATIM, {DATE}: a probe from round {rnd} of the canopy E2E ledger's Phase 12 validation.",
        f"Source: a tmpfs scratch directory, {dirname}/{rel}",
        f"Written by {lane_label}, a review lane (a subagent), not by the orchestrator.",
        "Project: juniper-ml / Sub-Project: ad-hoc tooling / Author: Paul Calnon",
        "Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (owner policy 2026-08-25)",
        "Related: notes/JUNIPER_2026-08-09_JUNIPER-CANOPY_E2E-VALIDATION-EVIDENCE.md, Phase 12;",
        f"  reports/e2e-canopy-2026-09-02/consensus/{DATE}_validator_reports_phase12_round{rnd}.md",
        "Everything below this block is the lane's file, unmodified.",
    ]
    bar = "# " + "-" * 75
    return "\n".join([bar] + [f"# {x}" for x in lines] + [bar]) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", type=int, choices=sorted(LANES), default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    plan, refused, names = [], [], set()
    for lane, (dirname, label, files) in LANES[args.round].items():
        for rel in files:
            src = SCRATCH / dirname / rel
            text = src.read_text(encoding="utf-8")
            emails = [e for e in EMAIL.findall(text) if "noreply" not in e]
            if SECRET.search(text) or emails:
                refused.append(f"{dirname}/{rel}")
                continue
            body, shebang = text, ""
            if body.startswith("#!"):
                shebang, body = body.split("\n", 1)
                shebang += "\n"
            dst = OUT / f"{DATE}_phase12_r{args.round}_{lane}_{Path(rel).name}"
            if dst.name in names:
                refused.append(f"{dirname}/{rel} (target name taken)")
                continue
            names.add(dst.name)
            plan.append((dst, shebang + header(label, rel, dirname, args.round) + body))
    if refused:
        print("REFUSED:", ", ".join(refused), file=sys.stderr)
        return 1
    for dst, _content in plan:
        if dst.exists():
            print(f"REFUSED: {dst.name} exists", file=sys.stderr)
            return 1
    for dst, content in plan:
        print(("would write " if args.dry_run else "wrote ") + str(dst.relative_to(OUT.parents[1])))
        if not args.dry_run:
            dst.write_text(content, encoding="utf-8")
    print(f"{len(plan)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
