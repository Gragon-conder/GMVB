"""Train one backbone on the Glacier–Mountain benchmark.

Usage:
    python src/train.py --config configs/densenet121.yaml
    python src/train.py --config configs/densenet121.yaml --smoke-test --no-pretrained
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
import torch
import yaml
from torch import nn

from .data import (CLASS_NAMES, build_transforms, compute_class_weights,
                   make_loader, make_weighted_sampler, read_manifest)
from .engine import (EarlyStopping, evaluate, make_optimizer, make_scheduler,
                     save_checkpoint, train_one_epoch)
from .metrics import format_metrics
from .models import create_model, head_parameters, model_summary, set_backbone_trainable

CODE_ROOT = Path(__file__).resolve().parents[1]


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.benchmark = True


def load_config(path: str | Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if not isinstance(cfg, dict):
        raise ValueError("Config must be a YAML mapping")
    return cfg


def resolve(path: str | Path, base: Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else (base / p).resolve()


def log_row(path: Path, row: dict, header: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    exists = path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        if not exists:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in header})


def run_stage(
    *,
    stage: str,
    model,
    model_name: str,
    train_loader,
    val_loader,
    criterion,
    optimizer,
    scheduler,
    device,
    use_amp: bool,
    epochs: int,
    patience: int,
    output_dir: Path,
    config: dict,
    best_metrics: dict,
    log_path: Path,
    log_header: list[str],
) -> tuple[dict, bool]:
    scaler = torch.amp.GradScaler(device.type, enabled=use_amp)
    stopper = EarlyStopping(patience=patience, mode="max")
    best_path = output_dir / "best.pt"
    improved_any = False

    for epoch in range(1, epochs + 1):
        train_loss, train_metrics = train_one_epoch(
            model, train_loader, criterion, optimizer, device, use_amp, scaler, epoch, epochs
        )
        val_loss, val_metrics, _, _ = evaluate(model, val_loader, criterion, device, use_amp)
        lr = optimizer.param_groups[0]["lr"]
        print(
            f"[{stage}] epoch {epoch}/{epochs}  train_loss={train_loss:.4f}  "
            f"train_acc={train_metrics['accuracy']:.4f}  val_loss={val_loss:.4f}  "
            f"val_acc={val_metrics['accuracy']:.4f}  val_f1={val_metrics['macro_f1']:.4f}  lr={lr:.2e}"
        )
        log_row(log_path, {
            "stage": stage, "epoch": epoch, "train_loss": round(train_loss, 6),
            "train_acc": round(train_metrics["accuracy"], 6), "val_loss": round(val_loss, 6),
            "val_acc": round(val_metrics["accuracy"], 6), "val_macro_f1": round(val_metrics["macro_f1"], 6),
            "lr": lr,
        }, log_header)

        improved = stopper.step(val_metrics["macro_f1"])
        if improved:
            improved_any = True
            best_metrics = dict(val_metrics)
            best_metrics["stage"] = stage
            best_metrics["epoch"] = epoch
            save_checkpoint(best_path, model, model_name, config, best_metrics)
            print(f"  saved best: {best_path} (val_macro_f1={val_metrics['macro_f1']:.4f})")
        scheduler.step()
        if stopper.should_stop:
            print(f"  early stopping at epoch {epoch} (patience={patience})")
            break

    return best_metrics, improved_any


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True, help="YAML config path")
    parser.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--limit-train", type=int, default=None)
    parser.add_argument("--limit-val", type=int, default=None)
    parser.add_argument("--epochs-head", type=int, default=None)
    parser.add_argument("--epochs-finetune", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--num-workers", type=int, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--no-pretrained", action="store_true")
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = (CODE_ROOT / config_path).resolve()
    cfg = load_config(config_path)
    cfg["config_path"] = str(config_path)

    data_root = resolve(cfg["data_root"], CODE_ROOT)
    train_csv = resolve(cfg["train_csv"], data_root) if not Path(cfg["train_csv"]).is_absolute() else Path(cfg["train_csv"])
    val_csv = resolve(cfg["val_csv"], data_root) if not Path(cfg["val_csv"]).is_absolute() else Path(cfg["val_csv"])

    seed = args.seed if args.seed is not None else int(cfg.get("seed", 42))
    batch_size = args.batch_size or int(cfg.get("batch_size", 32))
    num_workers = args.num_workers if args.num_workers is not None else int(cfg.get("num_workers", 4))
    epochs_head = args.epochs_head if args.epochs_head is not None else int(cfg.get("epochs_head", 8))
    epochs_finetune = args.epochs_finetune if args.epochs_finetune is not None else int(cfg.get("epochs_finetune", 30))

    if args.smoke_test:
        args.limit_train = args.limit_train or 12
        args.limit_val = args.limit_val or 8
        epochs_head = min(epochs_head, 1)
        epochs_finetune = min(epochs_finetune, 1)
        batch_size = min(batch_size, 4)
        num_workers = 0
        args.no_pretrained = True

    set_seed(seed)
    device = torch.device(args.device)
    model_name = cfg["model_name"].lower().strip()
    image_size = int(cfg.get("image_size", 224))
    output_dir = Path(args.output_dir) if args.output_dir else CODE_ROOT / "outputs" / model_name
    output_dir.mkdir(parents=True, exist_ok=True)

    train_rows = read_manifest(train_csv, args.limit_train)
    val_rows = read_manifest(val_csv, args.limit_val)
    print(f"data_root={data_root}")
    print(f"train={len(train_rows)}  val={len(val_rows)}  classes={CLASS_NAMES}")
    print(f"device={device}  model={model_name}  image_size={image_size}  batch={batch_size}")

    train_tf, val_tf = build_transforms(image_size)
    class_weights = compute_class_weights(train_rows, device=device) if cfg.get("use_class_weights", True) else None
    sampler = make_weighted_sampler(train_rows) if cfg.get("use_weighted_sampler", False) else None
    train_loader = make_loader(data_root, train_rows, train_tf, batch_size, True, num_workers,
                               sampler=sampler, pin_memory=device.type == "cuda")
    val_loader = make_loader(data_root, val_rows, val_tf, batch_size, False, num_workers,
                             pin_memory=device.type == "cuda")

    model = create_model(model_name, num_classes=len(CLASS_NAMES),
                         pretrained=not args.no_pretrained and bool(cfg.get("pretrained", True))).to(device)
    print(model_summary(model, model_name))

    criterion = nn.CrossEntropyLoss(
        weight=class_weights,
        label_smoothing=float(cfg.get("label_smoothing", 0.0)),
    )
    log_path = output_dir / "metrics.csv"
    log_header = ["stage", "epoch", "train_loss", "train_acc", "val_loss", "val_acc", "val_macro_f1", "lr"]
    best_metrics: dict = {}
    use_amp = bool(cfg.get("amp", True)) and device.type == "cuda"
    patience = int(cfg.get("early_stopping_patience", 5))

    # Stage 1: frozen backbone, train head only.
    if epochs_head > 0 and cfg.get("freeze_backbone", True):
        set_backbone_trainable(model, model_name, False)
        head_params = [p for p in model.parameters() if p.requires_grad]
        print(f"stage1 trainable params={sum(p.numel() for p in head_params):,}")
        optimizer = torch.optim.AdamW(head_params, lr=float(cfg.get("lr_head", 1e-3)),
                                      weight_decay=float(cfg.get("weight_decay", 1e-4)))
        scheduler = make_scheduler(optimizer, epochs_head, int(cfg.get("warmup_epochs", 3)))
        best_metrics, _ = run_stage(
            stage="head", model=model, model_name=model_name, train_loader=train_loader,
            val_loader=val_loader, criterion=criterion, optimizer=optimizer, scheduler=scheduler,
            device=device, use_amp=use_amp, epochs=epochs_head, patience=patience,
            output_dir=output_dir, config=cfg, best_metrics=best_metrics,
            log_path=log_path, log_header=log_header,
        )

    # Stage 2: unfreeze all, fine-tune.
    if epochs_finetune > 0:
        set_backbone_trainable(model, model_name, True)
        print(f"stage2 trainable params={sum(p.numel() for p in model.parameters() if p.requires_grad):,}")
        optimizer = make_optimizer(
            model, cfg.get("optimizer", "adamw"),
            backbone_lr=float(cfg.get("lr_backbone", 1e-4)),
            head_lr=float(cfg.get("lr_head_finetune", 1e-4)),
            weight_decay=float(cfg.get("weight_decay", 1e-4)),
        )
        scheduler = make_scheduler(optimizer, epochs_finetune, int(cfg.get("warmup_epochs", 3)))
        best_metrics, _ = run_stage(
            stage="finetune", model=model, model_name=model_name, train_loader=train_loader,
            val_loader=val_loader, criterion=criterion, optimizer=optimizer, scheduler=scheduler,
            device=device, use_amp=use_amp, epochs=epochs_finetune, patience=patience,
            output_dir=output_dir, config=cfg, best_metrics=best_metrics,
            log_path=log_path, log_header=log_header,
        )

    if not best_metrics:
        raise RuntimeError("No training stage ran; check epochs_head/epochs_finetune")
    print("best metrics:")
    print(format_metrics(best_metrics))
    (output_dir / "best_metrics.json").write_text(json.dumps(best_metrics, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
