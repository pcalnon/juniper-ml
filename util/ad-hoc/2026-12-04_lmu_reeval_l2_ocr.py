#!/usr/bin/env python3
"""
Line L2 part A: optical character recognition of fetched sources that are image scans without a text layer (the
NBER technical working papers of Diebold and Mariano 1994, Newey and West 1986 and Newey and West 1993).

Project: juniper-ml
Sub-Project: ad-hoc tooling
Author: Paul Calnon
Created: 2026-12-04
Status: ad-hoc -- investigation (LMU skill-study reevaluation arc, line L2 part A: L1's claim discipline, plan Part 6)
Retire when: RETAINED -- ad-hoc scripts are kept as provenance of record (Overtoad policy 2026-08-25)
Related: util/ad-hoc/2026-12-04_lmu_reeval_l2_sources.py (fetches the scans and verifies excerpts against this
         script's text); tmp/reeval/l2/ocr_venv_freeze.txt (the isolated environment's packages)

Runs ONLY under the isolated environment tmp/reeval/venvs/l2_ocr (rapidocr-onnxruntime; the host has no tesseract),
with ``-I -B``, on files already fetched by the sources script: each page is rendered by ``pdftoppm`` at 300 dpi in
gray, recognized, and the recognized lines are written top to bottom into raw/<key>/text.txt, pages separated by form
feeds. The scan, the page images and the text stay under tmp/reeval/l2/raw/<key>/ (never committed). The engine's
Chinese-English recognition model can drop the spaces between English words, so the sources script matches an
excerpt in an OCR text also with all whitespace removed and records that it did ("nospace (OCR)").
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess  # nosec B404 -- runs pdftoppm only, with an argument list
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RAW = REPO / "tmp" / "reeval" / "l2" / "raw"
PREREG_PATH = REPO / "reports" / "2026-12-03_lmu-skill-reevaluation" / "preregistration_phase1.md"
PREREG_SHA256 = "705b5d9e6f39e8851c62e477bc611dd331ff22108c1301ffb6090b83b13bcf2d"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1 << 20)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def ocr_key(key: str, threads: int) -> dict[str, object]:
    from rapidocr_onnxruntime import RapidOCR  # the isolated environment only

    folder = RAW / key
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    source = folder / "source.bin"
    if sha256_file(source) != meta["sha256"]:
        raise SystemExit(f"{key}: raw bytes do not match their recorded sha256")
    pages_dir = folder / "pages"
    pages_dir.mkdir(exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png", str(source), str(pages_dir / "p")], check=True, capture_output=True, timeout=900)  # nosec B603 B607
    engine = RapidOCR(intra_op_num_threads=threads, inter_op_num_threads=1)
    texts: list[str] = []
    pages = sorted(pages_dir.glob("p-*.png"))
    for page in pages:
        result, _ = engine(str(page))
        lines: list[tuple[float, float, str]] = []
        for box, text, _score in result or []:
            ys = [pt[1] for pt in box]
            xs = [pt[0] for pt in box]
            lines.append((sum(ys) / len(ys), min(xs), text))
        lines.sort(key=lambda item: (round(item[0] / 12.0), item[1]))
        texts.append("\n".join(item[2] for item in lines))
        print(f"{key}: {page.name} {len(lines)} lines", flush=True)
    out = folder / "text.txt"
    out.write_text("\f".join(texts) + "\n", encoding="utf-8")
    meta["text_sha256"] = sha256_file(out)
    meta["text_chars"] = len(out.read_text(encoding="utf-8"))
    meta["text_method"] = "OCR: pdftoppm -r 300 -gray, rapidocr-onnxruntime (isolated venv tmp/reeval/venvs/l2_ocr)"
    meta["pages_ocr"] = len(pages)
    (folder / "meta.json").write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"key": key, "pages": len(pages), "text_sha256": meta["text_sha256"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="OCR of image-scan sources (isolated environment only)")
    parser.add_argument("keys", nargs="+")
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args(argv)
    if sha256_file(PREREG_PATH) != PREREG_SHA256:
        raise SystemExit("the pre-registration's sha256 differs from v1.1's: refusing")
    for key in args.keys:
        print(json.dumps(ocr_key(key, args.threads)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
