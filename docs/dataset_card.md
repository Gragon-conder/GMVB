# Dataset Card — Glacier–Mountain Visual Benchmark (GMVB) v1.0

## 1. Basic information

| Item | Value |
|---|---|
| Name | Glacier–Mountain Visual Benchmark (GMVB) |
| Version | 1.0 |
| Date | 2026-11-27 |
| Task | Binary image classification |
| Classes | `glacier`, `mountain`; `uncertain` allowed during annotation, excluded from train/val |
| Image resolution | 150×150 RGB (native Intel resolution) |
| Primary source | Intel Image Classification, `seg_train` / `seg_test` |
| Train / Val | 224 / 40 |
| Test snapshot | 100, `pending_adjudication` |
| Label definition | Visible glacier ice/morphology vs. mountain terrain |
| Primary annotator | A |
| Adjudicated subset | 15 historical priority images in v2 |
| Test annotation | A single annotator (user decision) |

---

## 2. Composition

### Train + validation (264 unique images)

| Label | Train | Val | Total |
|---|---:|---:|---:|
| Glacier | 107 | 19 | 126 |
| Mountain | 117 | 21 | 138 |
| **Total** | **224** | **40** | **264** |

### Hard / regular strata (train + val)

| Split | Hard | Regular |
|---|---:|---:|
| Train | 113 | 111 |
| Validation | 21 | 19 |
| **Total** | **134** | **130** |

Hard strata include:

```text
snow-covered mountain
glacier + green/rock foreground
debris-covered glacier
ice cave / glacier lake
```

### Test100 v2 (final)

| Label | Count |
|---|---:|
| Glacier | 31 |
| Mountain | 60 |
| Uncertain | 9 |
| **Total** | **100** |

Test100 strata:

```text
snow mountain 15
mountain random 35
green/rock glacier 20
glacier random 30
```

Status: frozen; 50 hard / 50 easy; 30 glacier / 70 mountain.

---

## 3. Label definition

### Glacier

- Visible ice body or glacier morphology:
  - ice tongue, crevasse, icefall, blue ice, ice cliff, icebergs;
- Ice is the main subject, not a tiny distant patch.

### Mountain

- Main subject is rock peak, ridge, slope, soil/vegetation terrain;
- Snow may be present, but no visible glacier ice/morphology;
- If the ice body is only a small background element, the image can still be mountain.

### Uncertain

- Cannot see ice structure;
- More than ~50% occluded by cloud/shadow/blur;
- Ambiguous boundary case.

Full protocol: `docs/annotation_protocol.md`.

---

## 4. Source and licensing

- **Dataset:** Intel Image Classification (Kaggle).
- **URL:** https://www.kaggle.com/datasets/puneet6060/intel-image-classification
- **Original classes used:** `glacier`, `mountain`.
- **Resolution:** 150×150.
- **License:** check the Kaggle dataset page and Intel terms before redistribution; this package is prepared for research use.
- **No external images** were added.
- **No AI super-resolution** was applied.

See `DATA_SOURCES.md`.

---

## 5. Annotation process (summary)

1. Written label guideline v0.1 → v0.2.
2. Pilot v1: 102 images; 3 annotators; identified label noise and ambiguous boundaries.
3. Pilot v2: 40 new images; 30 hard triple-labeled + 30 random double-labeled design; 15 priority images adjudicated.
4. Pilot v3: 24 focused green/debris images; protocol violations fixed but under-call of glacier persisted.
5. Training pool built from three batches:
   - Train160 (160 candidates; 131 kept);
   - Supplement60 (60 candidates; 55 kept);
   - Supplement40 (40 candidates; 19 kept).
6. Merged with v2 adjudicated labels (38) and v3 A labels (22, uncertain excluded).
7. Removed one near-duplicate pair (`TR006`/`TR090`); kept `TR006`.
8. Split 85/15, stratified by label and hard/regular, seed 42.
9. Test100 v2 frozen after balance repair.

Detailed history: `docs/project_history.md`.

---

## 6. Splits

| Split | Rule |
|---|---|
| Train | 85% of 264 |
| Validation | 15% of 264 |
| Test100 | separate, not used in training/validation |

- Random seed: 42.
- Stratification: `label × hard/regular`.
- No test image in train/val.
- Near-duplicate removal before split.
- Do not re-split for the paper; use provided `metadata/`.

Details: `docs/split_protocol.md`.

---

## 7. Intended use

- Train/evaluate CNN/Transformer backbones under one protocol.
- Study hard-negative errors (snow mountain, glacier + vegetation/rock, debris glacier).
- Explainability analysis (Grad-CAM/occlusion), calibration, robustness.

**Not intended for:**

- Clinical/safety-critical decisions;
- Official Intel label reproduction claims;
- Claims about all glaciers globally;
- Final paper test results until Test100 is adjudicated.

---

## 8. Known limitations

1. **Low resolution:** 150×150 limits visibility of crevasses and thin ice bodies.
2. **Single primary annotator:** most training labels are from A; no full inter-annotator agreement.
3. **Test100 v2 is single-annotator:** 100 images; 30 glacier / 70 mountain; hard 13/37; no second annotator by user decision.
4. **Official label noise:** Intel `glacier` includes scene-level snow/ice/lake images.
5. **Class imbalance:** 126 glacier vs 138 mountain in train+val (1.10:1); use class weights.
6. **Hard strata are not perfectly balanced:** hard 134 / regular 130 overall, but some sub-strata are small.
7. **No model results yet:** this package is data/protocol only.

More: `docs/limitations.md`.

---

## 9. Files and integrity

- `metadata/dataset_master.csv` — full manifest.
- `metadata/train.csv`, `val.csv`, `test100.csv`.
- `data/` — images organized by split and label.
- `MANIFEST.sha256` — file integrity.

Do not edit this package in place. Copy it for experiments and record changes.
