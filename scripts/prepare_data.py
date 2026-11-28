# -*- coding: utf-8 -*-
"""Reconstruct the GMVB image folders from the public Intel dataset.

Raw Intel images are not redistributed. Download the Intel dataset from Kaggle,
then run this script from the repository root:

    python scripts/prepare_data.py --intel-root /path/to/intel

The metadata files contain source_file, official, and relative_path, so the
frozen split can be reconstructed exactly without guessing.
"""
from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path


def find_split(root: Path, name: str) -> Path:
    candidates = [
        root / name / name,
        root / name,
        root / "intel" / name / name,
        root / "intel" / name,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"Cannot find {name} under {root}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--intel-root", required=True, type=Path)
    ap.add_argument("--repo-root", default=Path(__file__).resolve().parents[1], type=Path)
    args = ap.parse_args()

    train_root = find_split(args.intel_root, "seg_train")
    test_root = find_split(args.intel_root, "seg_test")
    repo = args.repo_root

    total = 0
    skipped = []
    for name in ("train", "val", "test_all"):
        rows = list(csv.DictReader(open(repo / "metadata" / f"{name}.csv", encoding="utf-8-sig")))
        for r in rows:
            if not r.get("source_file"):
                # 22 supplementary V3 images are not part of the Intel download.
                skipped.append(r["image_id"])
                continue
            src = (train_root if name != "test_all" else test_root) / r["official"] / r["source_file"]
            dst = repo / r["relative_path"]
            if not src.exists():
                raise FileNotFoundError(f"Missing source: {src}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            total += 1
    print(f"copied {total} images into {repo / 'data'}")
    if skipped:
        print(f"skipped {len(skipped)} supplementary images without an Intel source_file: {', '.join(skipped)}")
        print("These 22 images are not redistributed; request them from the authors if exact reproduction is required.")


if __name__ == "__main__":
    main()
