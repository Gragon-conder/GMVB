# Evaluation Plan — GMVB v1.0

> Status: model training **not started**.  
> Test100 v2 is frozen; do not use it for training or model selection.

---

## 1. Models

Planned controlled comparison:

| Model | Role |
|---|---|
| DenseNet121 | original DenseHillNet-style backbone |
| ResNet50 | classic CNN baseline |
| EfficientNet-B0 | lightweight strong baseline |
| ConvNeXt-Tiny | modern CNN |
| ViT-B/16 | Transformer baseline |

Optional: MobileNetV3, Swin-T.

---

## 2. Shared protocol

All models use:

```text
train.csv / val.csv
same labels
same 224×224 input
same augmentation
same early stopping rule
same evaluation scripts
```

Model-specific:

```text
batch size
learning rate
backbone architecture
```

No model may use Test100 for tuning.

---

## 3. Training schedule

1. Freeze backbone; train classifier head (5–10 epochs).
2. Unfreeze; fine-tune with low learning rate.
3. Early stopping on validation macro-F1.
4. Save best checkpoint per model.
5. Run Test100 once after all models are selected.

Recommended seed: 42; repeat 3 seeds for mean ± std if time allows.

---

## 4. Metrics

Primary:

```text
Accuracy
Macro-F1
Glacier recall
Mountain recall
```

Secondary:

```text
Precision / Recall / F1 per class
Confusion matrix
ECE (calibration)
ROC-AUC
```

Hard-negative analysis:

```text
accuracy / recall on snow, green, debris, ice strata
Grad-CAM / occlusion examples
```

Efficiency:

```text
parameters
FLOPs
latency (if deployment is discussed)
```

---

## 5. Test reporting

When Test100 is finalized:

```text
test_all
test_easy 50
test_hard 50
```

Report all three. Do not select the best model using test results.

Test100 v2 is frozen: 100 images, hard 50 / easy 50, single-annotator.

---

## 6. Statistical comparison

- 5 seeds (42–46) → mean ± std.
- 95% bootstrap CI for accuracy/F1.
- McNemar test for paired model comparisons.
- Report effect size, not only p-values.

---

## 7. Ablations (after baseline)

Suggested:

```text
frozen vs fine-tuned
with/without hard-negative sampling
with/without class weights
with/without attribute auxiliary loss (optional)
```

Do not add complexity before a clean baseline exists.

---

## 8. Paper claims

Allowed:

> Under the GMVB visual definition, model X achieves Y on the held-out test set.

Not allowed until fixed:

> Model X solves glacier recognition.
> Official labels are wrong.
> Test100 is the final benchmark.

See `docs/limitations.md`.
