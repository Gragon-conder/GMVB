"""Model factory for the five planned backbones.

All models are torchvision models with ImageNet pretrained weights by default.
The classifier head is replaced with a 2-class linear layer.
"""
from __future__ import annotations

import torch
from torch import nn
from torchvision import models

MODEL_NAMES = (
    "densenet121",
    "resnet50",
    "efficientnet_b0",
    "convnext_tiny",
    "vit_b_16",
)

# Prefix of parameters that belong to the classification head.
HEAD_PREFIX = {
    "densenet121": "classifier",
    "resnet50": "fc",
    "efficientnet_b0": "classifier",
    "convnext_tiny": "classifier",
    "vit_b_16": "heads",
}


def create_model(name: str, num_classes: int = 2, pretrained: bool = True) -> nn.Module:
    """Create a torchvision backbone with a fresh 2-class head."""
    name = name.lower().strip()
    if name not in MODEL_NAMES:
        raise ValueError(f"Unknown model {name!r}; choose from {MODEL_NAMES}")

    if name == "densenet121":
        weights = models.DenseNet121_Weights.DEFAULT if pretrained else None
        model = models.densenet121(weights=weights)
        model.classifier = nn.Linear(model.classifier.in_features, num_classes)

    elif name == "resnet50":
        weights = models.ResNet50_Weights.DEFAULT if pretrained else None
        model = models.resnet50(weights=weights)
        model.fc = nn.Linear(model.fc.in_features, num_classes)

    elif name == "efficientnet_b0":
        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        model = models.efficientnet_b0(weights=weights)
        in_features = model.classifier[1].in_features
        model.classifier[1] = nn.Linear(in_features, num_classes)

    elif name == "convnext_tiny":
        weights = models.ConvNeXt_Tiny_Weights.DEFAULT if pretrained else None
        model = models.convnext_tiny(weights=weights)
        in_features = model.classifier[2].in_features
        model.classifier[2] = nn.Linear(in_features, num_classes)

    elif name == "vit_b_16":
        weights = models.ViT_B_16_Weights.DEFAULT if pretrained else None
        model = models.vit_b_16(weights=weights)
        in_features = model.heads.head.in_features
        model.heads.head = nn.Linear(in_features, num_classes)

    return model


def set_backbone_trainable(model: nn.Module, name: str, trainable: bool) -> None:
    """Freeze/unfreeze everything except the classification head."""
    prefix = HEAD_PREFIX[name.lower().strip()]
    if trainable:
        for param in model.parameters():
            param.requires_grad = True
        return
    for param_name, param in model.named_parameters():
        param.requires_grad = param_name.startswith(prefix)
    # Safety: ensure at least one trainable head parameter exists.
    if not any(p.requires_grad for p in model.parameters()):
        raise RuntimeError("No trainable parameters after freezing; check HEAD_PREFIX.")


def head_parameters(model: nn.Module, name: str):
    prefix = HEAD_PREFIX[name.lower().strip()]
    return [p for n, p in model.named_parameters() if n.startswith(prefix)]


def backbone_parameters(model: nn.Module, name: str):
    prefix = HEAD_PREFIX[name.lower().strip()]
    return [p for n, p in model.named_parameters() if not n.startswith(prefix)]


def count_parameters(model: nn.Module) -> tuple[int, int]:
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


def model_summary(model: nn.Module, name: str) -> str:
    total, trainable = count_parameters(model)
    return f"{name}: total={total:,}, trainable={trainable:,}"
