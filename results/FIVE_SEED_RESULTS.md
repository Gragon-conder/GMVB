# Five-Seed Results and Significance — Test100 v2

**Test:** 100 images, 30 glacier / 70 mountain, hard 50 / easy 50.  
**Seeds:** 42, 43, 44, 45, 46.  
**Primary values:** mean ± standard deviation across 5 seeds.  
**Labels:** A single annotator; no second annotator.

---

## 1. test_all

| Model | Acc | Macro-F1 | Glacier R | Mountain R | ECE |
|---|---:|---:|---:|---:|---:|
| DenseNet121 | 0.912 ± 0.022 | 0.894 ± 0.026 | 0.833 ± 0.033 | 0.946 ± 0.019 | 0.087 ± 0.041 |
| ResNet50 | 0.918 ± 0.023 | 0.904 ± 0.026 | 0.887 ± 0.038 | 0.931 ± 0.021 | 0.062 ± 0.037 |
| EfficientNet-B0 | 0.912 ± 0.018 | 0.892 ± 0.022 | 0.800 ± 0.000 | 0.960 ± 0.000 | 0.129 ± 0.036 |
| ConvNeXt-Tiny | 0.934 ± 0.040 | 0.920 ± 0.052 | 0.887 ± 0.067 | 0.954 ± 0.017 | 0.041 ± 0.017 |
| **ViT-B/16** | **0.936 ± 0.009** | **0.924 ± 0.010** | **0.900 ± 0.047** | 0.951 ± 0.035 | **0.036 ± 0.006** |

## 2. test_easy

| Model | Acc | Macro-F1 |
|---|---:|---:|
| DenseNet121 | 0.956 ± 0.036 | 0.951 ± 0.040 |
| ResNet50 | 0.964 ± 0.009 | 0.959 ± 0.010 |
| EfficientNet-B0 | 0.972 ± 0.018 | 0.968 ± 0.021 |
| ConvNeXt-Tiny | 0.956 ± 0.026 | 0.951 ± 0.029 |
| ViT-B/16 | 0.948 ± 0.018 | 0.941 ± 0.021 |

## 3. test_hard

| Model | Acc | Macro-F1 | Glacier R |
|---|---:|---:|---:|
| DenseNet121 | 0.868 ± 0.030 | 0.826 ± 0.040 | 0.723 ± 0.069 |
| ResNet50 | 0.872 ± 0.044 | 0.844 ± 0.055 | 0.862 ± 0.043 |
| EfficientNet-B0 | 0.852 ± 0.050 | 0.798 ± 0.069 | 0.646 ± 0.088 |
| ConvNeXt-Tiny | 0.912 ± 0.058 | 0.879 ± 0.091 | 0.800 ± 0.129 |
| **ViT-B/16** | **0.924 ± 0.017** | **0.904 ± 0.017** | **0.892 ± 0.039** |

---

## 4. Significance tests

### 4.1 Overall tests

**Cochran's Q** on per-image majority correctness across the five models:

```text
Q = 3.568, df = 4, p = 0.468
```

**Friedman test** on per-seed accuracy (5 seeds × 5 models):

```text
F = 7.167, p = 0.127
```

Neither is significant at α = 0.05.

### 4.2 Pairwise McNemar + Holm

- Unit: image.
- Each model's prediction = majority of its 5 seeds.
- 10 pairwise tests; Holm correction.

All pairwise `p_holm = 1.000`; **no pair is significant**.

| Pair | A correct/B wrong | A wrong/B correct | p raw | p Holm |
|---|---:|---:|---:|---:|
| DenseNet vs ResNet | 4 | 3 | 1.000 | 1.000 |
| DenseNet vs EfficientNet | 3 | 2 | 1.000 | 1.000 |
| DenseNet vs ConvNeXt | 3 | 6 | 0.508 | 1.000 |
| DenseNet vs ViT | 2 | 4 | 0.688 | 1.000 |
| ResNet vs EfficientNet | 5 | 5 | 1.000 | 1.000 |
| ResNet vs ConvNeXt | 2 | 6 | 0.289 | 1.000 |
| ResNet vs ViT | 1 | 4 | 0.375 | 1.000 |
| EfficientNet vs ConvNeXt | 3 | 7 | 0.344 | 1.000 |
| EfficientNet vs ViT | 3 | 6 | 0.508 | 1.000 |
| ConvNeXt vs ViT | 3 | 2 | 1.000 | 1.000 |

**Conclusion: no statistically significant model difference after correction.**

Majority-vote accuracy:

```text
DenseNet121     0.93
ResNet50        0.92
EfficientNet-B0 0.92
ConvNeXt-Tiny   0.96
ViT-B/16        0.95
```

---

## 5. What the 5 seeds changed

- 3-seed ranking had ConvNeXt first (94.7%).
- 5-seed ranking has **ViT-B/16 first (93.6%)**, ConvNeXt second (93.4%).
- ConvNeXt seed45 is an outlier: 87.0% overall, 82.0% hard.
- ViT is the most stable: std 0.9% overall, 1.7% hard.
- **Do not claim any model is significantly better.**
- Use the 5-seed mean ± std and report the non-significance.

---

## 6. Paper-ready claim

> Across five seeds, ViT-B/16 achieved the highest mean accuracy (93.6 ± 0.9% overall; 92.4 ± 1.7% hard), followed by ConvNeXt-Tiny (93.4 ± 4.0%; 91.2 ± 5.8%). Cochran's Q (p = 0.468), Friedman test (p = 0.127), and Holm-corrected pairwise McNemar tests (all p = 1.000) found no significant model differences. The benchmark therefore supports a hard-negative evaluation, not a claim that one backbone is universally superior.

---

## 7. Files

```text
five_seed/five_seed_summary.csv
five_seed/cochran_q.json
five_seed/friedman.json
five_seed/mcnemar_holm.csv
five_seed/majority_accuracy.json
```
