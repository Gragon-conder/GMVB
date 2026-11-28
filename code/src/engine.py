"""Training/evaluation engine, optimizer and scheduler factories."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from tqdm import tqdm

from .metrics import compute_metrics


def make_optimizer(model: nn.Module, name: str, backbone_lr: float, head_lr: float,
                   weight_decay: float) -> torch.optim.Optimizer:
    name = name.lower()
    if name == "adamw":
        return torch.optim.AdamW(
            [
                {"params": [p for n, p in model.named_parameters() if p.requires_grad and not _is_head(n)],
                 "lr": backbone_lr},
                {"params": [p for n, p in model.named_parameters() if p.requires_grad and _is_head(n)],
                 "lr": head_lr},
            ],
            weight_decay=weight_decay,
        )
    if name == "sgd":
        return torch.optim.SGD(
            [p for p in model.parameters() if p.requires_grad],
            lr=head_lr,
            momentum=0.9,
            nesterov=True,
            weight_decay=weight_decay,
        )
    raise ValueError(f"Unknown optimizer: {name}")


def _is_head(param_name: str) -> bool:
    return param_name.startswith(("classifier", "fc", "heads"))


def make_scheduler(optimizer: torch.optim.Optimizer, total_epochs: int, warmup_epochs: int = 3):
    """Linear warmup + cosine decay, stepped once per epoch."""
    total_epochs = max(1, total_epochs)
    warmup_epochs = max(0, min(warmup_epochs, total_epochs - 1))

    def lr_lambda(epoch: int) -> float:
        if warmup_epochs > 0 and epoch < warmup_epochs:
            return float(epoch + 1) / float(warmup_epochs)
        progress = (epoch - warmup_epochs) / max(1, total_epochs - warmup_epochs)
        return 0.5 * (1.0 + math.cos(math.pi * min(1.0, max(0.0, progress))))

    return torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=lr_lambda)


class EarlyStopping:
    def __init__(self, patience: int = 5, min_delta: float = 1e-4, mode: str = "max"):
        self.patience = patience
        self.min_delta = min_delta
        self.mode = mode
        self.best = -float("inf") if mode == "max" else float("inf")
        self.counter = 0
        self.should_stop = False

    def step(self, value: float) -> bool:
        improved = (value > self.best + self.min_delta) if self.mode == "max" else (value < self.best - self.min_delta)
        if improved:
            self.best = value
            self.counter = 0
            return True
        self.counter += 1
        self.should_stop = self.counter >= self.patience
        return False


def train_one_epoch(model, loader: DataLoader, criterion, optimizer, device, use_amp: bool,
                    scaler, epoch: int, total_epochs: int) -> tuple[float, dict]:
    model.train()
    running_loss = 0.0
    y_true: list[int] = []
    y_pred: list[int] = []
    y_prob: list[np.ndarray] = []

    pbar = tqdm(loader, desc=f"train {epoch}/{total_epochs}", leave=False)
    for images, labels, _ in pbar:
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        optimizer.zero_grad(set_to_none=True)
        with torch.amp.autocast(device_type=device.type, enabled=use_amp):
            logits = model(images)
            loss = criterion(logits, labels)
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()

        running_loss += loss.item() * images.size(0)
        probs = torch.softmax(logits.detach().float(), dim=1).cpu().numpy()
        preds = probs.argmax(axis=1)
        y_true.extend(labels.detach().cpu().tolist())
        y_pred.extend(preds.tolist())
        y_prob.append(probs)
        pbar.set_postfix(loss=f"{running_loss / max(1, len(y_true)):.4f}")

    metrics = compute_metrics(y_true, y_pred, np.concatenate(y_prob, axis=0))
    return running_loss / max(1, len(loader.dataset)), metrics


@torch.no_grad()
def evaluate(model, loader: DataLoader, criterion, device, use_amp: bool) -> tuple[float, dict, np.ndarray, np.ndarray]:
    model.eval()
    running_loss = 0.0
    y_true: list[int] = []
    y_pred: list[int] = []
    y_prob: list[np.ndarray] = []

    for images, labels, _ in tqdm(loader, desc="eval", leave=False):
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        with torch.amp.autocast(device_type=device.type, enabled=use_amp):
            logits = model(images)
            loss = criterion(logits, labels)
        running_loss += loss.item() * images.size(0)
        probs = torch.softmax(logits.float(), dim=1).cpu().numpy()
        y_true.extend(labels.cpu().tolist())
        y_pred.extend(probs.argmax(axis=1).tolist())
        y_prob.append(probs)

    probs = np.concatenate(y_prob, axis=0)
    metrics = compute_metrics(y_true, y_pred, probs)
    return running_loss / max(1, len(loader.dataset)), metrics, probs, np.asarray(y_true)


def save_checkpoint(path: str | Path, model, model_name: str, config: dict, metrics: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "model_name": model_name,
            "state_dict": model.state_dict(),
            "class_names": ["glacier", "mountain"],
            "config": config,
            "metrics": metrics,
        },
        path,
    )
