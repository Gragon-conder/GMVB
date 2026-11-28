"""Evaluate a trained checkpoint on a metadata CSV.

By default, a Test100 file with status=pending_adjudication is refused.
Use --allow-pending-test only for diagnostic experiments, never for the final paper.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

from .data import CLASS_NAMES, build_transforms, make_loader, read_manifest
from .engine import evaluate
from .metrics import format_metrics
from .models import create_model

CODE_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--csv", required=True, help="metadata CSV, e.g. metadata/val.csv")
    parser.add_argument("--data-root", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--output", default=None)
    parser.add_argument("--allow-pending-test", action="store_true")
    args = parser.parse_args()

    data_root = Path(args.data_root)
    csv_path = Path(args.csv)
    if not csv_path.is_absolute():
        csv_path = data_root / csv_path

    # Refuse a pending Test100 by default.
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        raw = list(csv.DictReader(f))
    pending = [r for r in raw if r.get("status", "").startswith("pending")]
    if pending and not args.allow_pending_test:
        raise SystemExit(
            f"{csv_path} has {len(pending)} pending_adjudication rows. "
            "Do not use it as final test. Use --allow-pending-test only for diagnostics."
        )

    rows = read_manifest(csv_path)
    skipped = len(raw) - len(rows)
    print(f"rows={len(rows)} skipped_non_binary={skipped}")

    ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    model_name = ckpt["model_name"]
    class_names = ckpt.get("class_names", CLASS_NAMES)
    model = create_model(model_name, num_classes=len(class_names), pretrained=False)
    model.load_state_dict(ckpt["state_dict"])
    device = torch.device(args.device)
    model.to(device).eval()

    _, val_tf = build_transforms(int(ckpt.get("config", {}).get("image_size", 224)))
    loader = make_loader(data_root, rows, val_tf, args.batch_size, False, args.num_workers,
                         pin_memory=device.type == "cuda")
    criterion = nn.CrossEntropyLoss()
    loss, metrics, probs, y_true = evaluate(model, loader, criterion, device, use_amp=False)
    print(f"loss={loss:.4f}")
    print(format_metrics(metrics))

    output = Path(args.output) if args.output else Path(args.checkpoint).parent / "eval_metrics.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"saved {output}")


if __name__ == "__main__":
    main()
