> **Single-seed exploratory results.** The primary paper results are three-seed mean ± std in `THREE_SEED_RESULTS.md`. Seed 42 alone is optimistic (e.g., ConvNeXt 97.0% vs. 3-seed mean 94.7%).

# Final Test Results — Test100 v2

**Date:** 2026-11-27  
**Test set:** `GMVB_Workspace/test100_v2_frozen`  
**Images:** 100 (30 glacier / 70 mountain)  
**Hard/Easy:** 50 / 50  
**Labels:** A single annotator (user decision); no second annotator.  
**Seed:** 42; one training run per model.

> These are final held-out test results. Test100 was not used for training, checkpoint selection, or hyperparameter tuning.

---

## 1. Test set composition

| Split | n | Glacier | Mountain |
|---|---:|---:|---:|
| test_all | 100 | 30 | 70 |
| test_easy | 50 | 17 | 33 |
| test_hard | 50 | 13 | 37 |

Hard = snow-covered mountain + glacier with green/rock/ICE context.  
Easy = random mountain + random glacier.

---

## 2. test_all

| Model | Acc | 95% CI | Macro-F1 | Glacier R | Mountain R | ECE |
|---|---:|---|---:|---:|---:|---:|
| DenseNet121 | 0.920 | 0.87–0.97 | 0.905 | 0.867 | 0.943 | 0.061 |
| ResNet50 | 0.880 | 0.82–0.94 | 0.860 | 0.833 | 0.900 | 0.122 |
| EfficientNet-B0 | 0.930 | 0.88–0.97 | 0.914 | 0.833 | 0.971 | 0.046 |
| **ConvNeXt-Tiny** | **0.970** | **0.93–1.00** | **0.965** | **0.967** | **0.971** | 0.044 |
| ViT-B/16 | 0.950 | 0.91–0.99 | 0.939 | 0.867 | 0.986 | **0.037** |

---

## 3. test_easy

| Model | Acc | Macro-F1 | Glacier R | Mountain R |
|---|---:|---:|---:|---:|
| DenseNet121 | **1.000** | 1.000 | 1.000 | 1.000 |
| ResNet50 | 0.960 | 0.955 | 0.941 | 0.970 |
| EfficientNet-B0 | 0.960 | 0.954 | 0.882 | 1.000 |
| ConvNeXt-Tiny | 0.980 | 0.978 | 1.000 | 0.970 |
| ViT-B/16 | 0.960 | 0.954 | 0.882 | 1.000 |

---

## 4. test_hard

| Model | Acc | Macro-F1 | Glacier R | Mountain R |
|---|---:|---:|---:|---:|
| DenseNet121 | 0.840 | 0.792 | 0.692 | 0.892 |
| ResNet50 | 0.800 | 0.752 | 0.692 | 0.838 |
| EfficientNet-B0 | 0.900 | 0.867 | 0.769 | 0.946 |
| **ConvNeXt-Tiny** | **0.960** | **0.948** | **0.923** | **0.973** |
| ViT-B/16 | 0.940 | 0.920 | 0.846 | 0.973 |

---

## 5. Main observations

1. **ConvNeXt-Tiny is best overall and on hard:** 97.0% all, 96.0% hard.
2. **DenseNet121 and ResNet50 collapse on hard:** 84.0% / 80.0%, with glacier recall 0.692.
3. **DenseNet121 is perfect on easy but 16 points lower on hard:** 1.000 → 0.840.
4. **EfficientNet-B0 is the most robust lightweight model:** 93.0% all, 90.0% hard.
5. **ViT-B/16 has the best calibration (ECE 0.037) and 94.0% hard.**
6. **ResNet50 has the worst calibration (ECE 0.122).**
7. **Glacier recall is the limiting factor**, not mountain recall; test is mountain-heavy (70/30).

---

## 6. McNemar tests (test_all)

| A vs B | A correct/B wrong | A wrong/B correct | p |
|---|---:|---:|---:|
| DenseNet vs ResNet | 4 | 0 | 0.125 |
| DenseNet vs EfficientNet | 3 | 4 | 1.000 |
| DenseNet vs ConvNeXt | 1 | 6 | 0.125 |
| DenseNet vs ViT | 3 | 6 | 0.508 |
| ResNet vs EfficientNet | 2 | 7 | 0.180 |
| **ResNet vs ConvNeXt** | **1** | **10** | **0.012** |
| **ResNet vs ViT** | **1** | **8** | **0.039** |
| EfficientNet vs ConvNeXt | 2 | 6 | 0.289 |
| EfficientNet vs ViT | 2 | 4 | 0.688 |
| ConvNeXt vs ViT | 4 | 2 | 0.688 |

**Only ResNet vs ConvNeXt and ResNet vs ViT are significant at p<0.05, uncorrected.**  
With 10 pairwise tests, multiple-comparison correction would remove these; do not overclaim.

---

## 7. Figure

`fig_accuracy_by_split.png` — grouped bars for all/easy/hard.

---

## 8. Limitations

- 100 test images; 1 image = 1% overall, 2% per split.
- 30 glacier / 70 mountain; macro-F1 and per-class recall are essential.
- Hard set has 13 glacier / 37 mountain.
- Single annotator (A), no second annotator; labels follow the project’s visual definition.
- One seed per model; no mean ± std.
- No multiple-comparison correction in McNemar table.
- Images are 150×150.

---

## 9. Paper-ready claim

> Under the GMVB visual definition and a fixed 100-image test set, ConvNeXt-Tiny achieved 97.0% accuracy and 0.965 macro-F1, outperforming DenseNet121 (92.0%/0.905) and ResNet50 (88.0%/0.860). The advantage was larger on the 50-image hard subset (96.0% vs 84.0%/80.0%). These results are from a single training seed and a single-annotator test set; they should not be interpreted as a general glacier-recognition claim.
