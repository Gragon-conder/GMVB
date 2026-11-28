"""Smoke tests: model heads, freeze/unfreeze, and one data batch."""
from __future__ import annotations

from pathlib import Path

import torch

from .data import build_transforms, read_manifest
from .models import MODEL_NAMES, create_model, head_parameters, model_summary, set_backbone_trainable

DATA_ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    device = torch.device("cpu")
    x = torch.randn(2, 3, 224, 224)
    for name in MODEL_NAMES:
        model = create_model(name, num_classes=2, pretrained=False).to(device)
        model.eval()
        with torch.no_grad():
            y = model(x)
        assert y.shape == (2, 2), (name, y.shape)
        set_backbone_trainable(model, name, False)
        head = head_parameters(model, name)
        assert len(head) > 0 and all(p.requires_grad for p in head)
        set_backbone_trainable(model, name, True)
        assert all(p.requires_grad for p in model.parameters())
        print(model_summary(model, name), "OK")

    train_rows = read_manifest(DATA_ROOT / "metadata" / "train.csv", max_rows=4)
    train_tf, _ = build_transforms(224)
    for row in train_rows:
        from PIL import Image
        image = Image.open(DATA_ROOT / row["relative_path"]).convert("RGB")
        tensor = train_tf(image)
        assert tensor.shape == (3, 224, 224)
    print(f"data sample OK: {len(train_rows)} images")
    print("ALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
