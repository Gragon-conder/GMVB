# GMVB — Glacier–Mountain Visual Benchmark

**A hard-negative benchmark for visible glacier vs. mountain image classification.**

GMVB is a frozen, difficulty-stratified evaluation protocol built from the public
[Intel Image Classification](https://www.kaggle.com/datasets/puneet6060/intel-image-classification)
dataset. It is designed to test whether a model recognizes **visible glacier ice**, not whether
it has learned “white = glacier” or “rock = mountain”.

- 224 training images, 40 validation images
- 100-image frozen test set
- **50 easy / 50 hard** test cases
- 30 glacier / 70 mountain (class imbalance is reported, not hidden)
- 5 ImageNet-pretrained backbones × 5 seeds = 25 runs
- Primary result: ViT-B/16 **93.6 ± 0.9%** overall and **92.4 ± 1.7%** hard
- No model is significantly better after Holm correction

> This repository contains code, frozen metadata, results, figures, and documentation.
> **Raw images are not redistributed.** `scripts/prepare_data.py` reconstructs the
> 342 Intel-sourced images from a local Intel download. The remaining 22 V3
> supplementary images are available from the authors on request.

---

## 1. What is in this repository

```text
.
├─ README.md
├─ CITATION.cff
├─ LICENSE                 MIT (code)
├─ DATA_LICENSE.md         CC BY 4.0 (metadata/docs)
├─ requirements.txt
├─ code/
│  ├─ src/                 training / evaluation / metrics
│  ├─ configs/             five model configs
│  └─ README.md
├─ metadata/
│  ├─ train.csv            224 rows
│  ├─ val.csv               40 rows
│  ├─ test_all.csv         100 rows
│  ├─ test_easy.csv         50 rows
│  ├─ test_hard.csv         50 rows
│  └─ labels_final.csv
├─ results/
│  ├─ five_seed_summary.csv
│  ├─ FIVE_SEED_RESULTS.md
│  ├─ mcnemar_holm.csv
│  ├─ cochran_q.json
│  ├─ friedman.json
│  └─ final_results.csv
├─ figures/
│  ├─ fig_five_seed_accuracy.png
│  └─ errors_convnext_seed42_gradcam.jpg
├─ tables/
├─ docs/
└─ scripts/
   └─ prepare_data.py
```

---

## 2. Reconstruct the image folders

Download the Intel dataset from Kaggle and extract it. The script accepts a root
containing `seg_train` and `seg_test` (nested or flat):

```powershell
python scripts/prepare_data.py --intel-root C:\path\to\intel
```

It reads `source_file`, `official`, and `relative_path` from the frozen metadata
and copies the Intel-sourced images into `data/train`, `data/val`, and `data/test`.
Rows without an Intel `source_file` are listed and skipped (22 V3 supplementary
images); these are not redistributed.

Expected result:

```text
data/train/  207 Intel images (+17 supplementary, on request)
data/val/     35 Intel images (+5 supplementary, on request)
data/test/   100 Intel images
```

The raw images remain subject to the Intel/Kaggle license.

---

## 3. Install and run

```powershell
python -m pip install -r requirements.txt
cd code
python -m src.smoke_test
```

Train one model:

```powershell
python -m src.train --config configs/densenet121.yaml
```

Evaluate on the frozen test set:

```powershell
python -m src.evaluate `
  --checkpoint outputs/densenet121/best.pt `
  --csv metadata/test_all.csv `
  --data-root ..
```

Use `metadata/test_easy.csv` and `metadata/test_hard.csv` for the split results.

The configs use `data_root: ..` and are intended to be run from `code/`.
Change `num_workers` if your platform requires it.

---

## 4. Results (5 seeds)

| Model | test_all Acc | test_hard Acc | test_hard Macro-F1 |
|---|---:|---:|---:|
| DenseNet121 | 0.912 ± 0.022 | 0.868 ± 0.030 | 0.826 ± 0.040 |
| ResNet50 | 0.918 ± 0.023 | 0.872 ± 0.044 | 0.844 ± 0.055 |
| EfficientNet-B0 | 0.912 ± 0.018 | 0.852 ± 0.050 | 0.798 ± 0.069 |
| ConvNeXt-Tiny | 0.934 ± 0.040 | 0.912 ± 0.058 | 0.879 ± 0.091 |
| **ViT-B/16** | **0.936 ± 0.009** | **0.924 ± 0.017** | **0.904 ± 0.017** |

Significance:

```text
Cochran's Q = 3.568, df = 4, p = 0.468
Friedman F = 7.167, p = 0.127
Holm-corrected pairwise McNemar: all p = 1.000
```

> No model is significantly better. The 100-image test cannot resolve 2–4 point
> differences. This is a benchmark/analysis result, not a state-of-the-art claim.

See `results/FIVE_SEED_RESULTS.md` for the full table and `tables/` for LaTeX.

---

## 5. Label policy (summary)

- **glacier:** visible ice body / glacier morphology is a main subject
- **mountain:** rock peak, ridge, or slope dominates; snow alone is not glacier
- **uncertain:** no visible ice structure, heavy occlusion, or genuine ambiguity

Labels follow a written visual protocol, not the original Intel folder name.
The final test set is **single-annotator**; this is a stated limitation.
The original Intel labels are kept as metadata only.

---

## 6. What this repository does not contain

- Raw Intel images (license/redistribution)
- Model checkpoints (`best.pt`, `outputs/`)
- The formatted manuscript (kept in the paper package)

The repository is intentionally small and reproducible.

---

## 7. Citation

Edit `CITATION.cff` with the final author list and repository DOI after creating
a Zenodo/ScienceDB release. Until then, cite this repository URL and the paper
title.

---

## 8. License

- **Code:** MIT (`LICENSE`)
- **Metadata, tables, docs:** CC BY 4.0 (`DATA_LICENSE.md`)
- **Intel images:** original Intel/Kaggle license; not redistributed here

---

## 9. Limitations

- 100 test images; 1 image = 1% overall, 2% per split
- single annotator; no inter-annotator agreement
- 30 glacier / 70 mountain; hard set 13/37
- five seeds; std with n=5 is still limited
- 150×150 images; no super-resolution or external data
- visual scene classification, not glacier mapping or glaciological measurement
