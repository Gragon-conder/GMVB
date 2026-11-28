"""Data loading utilities for the Glacier–Mountain benchmark."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Sequence

import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision import transforms

CLASS_NAMES = ["glacier", "mountain"]
LABEL_TO_IDX = {name: i for i, name in enumerate(CLASS_NAMES)}
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def read_manifest(path: str | Path, max_rows: int | None = None) -> list[dict]:
    """Read a metadata CSV and return rows with a valid binary label."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            label = (row.get("label") or "").strip().lower()
            if label not in LABEL_TO_IDX:
                continue
            rel = (row.get("relative_path") or "").strip()
            if not rel:
                continue
            row["label"] = label
            row["relative_path"] = rel
            rows.append(row)
            if max_rows is not None and len(rows) >= max_rows:
                break
    if not rows:
        raise ValueError(f"No valid binary rows in {path}")
    return rows


class ManifestImageDataset(Dataset):
    """Image dataset backed by a CSV manifest with relative_path/label columns."""

    def __init__(self, root: str | Path, rows: Sequence[dict], transform=None):
        self.root = Path(root)
        self.rows = list(rows)
        self.transform = transform
        missing = [r["relative_path"] for r in self.rows if not (self.root / r["relative_path"]).exists()]
        if missing:
            raise FileNotFoundError(f"{len(missing)} images missing; first: {missing[0]}")

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, index: int):
        row = self.rows[index]
        path = self.root / row["relative_path"]
        image = Image.open(path).convert("RGB")
        if self.transform is not None:
            image = self.transform(image)
        label = LABEL_TO_IDX[row["label"]]
        return image, torch.tensor(label, dtype=torch.long), row["image_id"]


def build_transforms(image_size: int = 224):
    """Standard ImageNet-style train/val transforms shared by all models."""
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(image_size, scale=(0.70, 1.0), ratio=(0.80, 1.25)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.02),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    val_tf = transforms.Compose([
        transforms.Resize(int(image_size * 256 / 224)),
        transforms.CenterCrop(image_size),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    return train_tf, val_tf


def compute_class_weights(rows: Sequence[dict], device: torch.device | None = None) -> torch.Tensor:
    counts = torch.zeros(len(CLASS_NAMES), dtype=torch.float32)
    for row in rows:
        counts[LABEL_TO_IDX[row["label"]]] += 1
    if torch.any(counts == 0):
        raise ValueError(f"Missing class in training rows: {counts.tolist()}")
    weights = counts.sum() / (len(CLASS_NAMES) * counts)
    if device is not None:
        weights = weights.to(device)
    return weights


def make_weighted_sampler(rows: Sequence[dict]) -> WeightedRandomSampler:
    counts = torch.zeros(len(CLASS_NAMES), dtype=torch.double)
    for row in rows:
        counts[LABEL_TO_IDX[row["label"]]] += 1
    class_weight = 1.0 / counts
    sample_weights = [float(class_weight[LABEL_TO_IDX[r["label"]]]) for r in rows]
    return WeightedRandomSampler(sample_weights, num_samples=len(sample_weights), replacement=True)


def make_loader(
    root: str | Path,
    rows: Sequence[dict],
    transform,
    batch_size: int,
    shuffle: bool,
    num_workers: int,
    sampler=None,
    pin_memory: bool = True,
) -> DataLoader:
    dataset = ManifestImageDataset(root, rows, transform=transform)
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle if sampler is None else False,
        sampler=sampler,
        num_workers=num_workers,
        pin_memory=pin_memory,
        drop_last=False,
        persistent_workers=num_workers > 0,
    )
