# Split Protocol — GMVB v1.0

## 1. Input pool

The train/validation pool contains 264 unique images:

| Source | Images |
|---|---:|
| New training batches (Train160 + Supplement60 + Supplement40) | 205 |
| v2 adjudicated subset | 38 |
| v3 focused subset (A labels, uncertain excluded) | 22 |
| **Total** | **264** |

- `v1` 102 pilot images were **not** included in the final training pool (old protocol; would require audit).
- One near-duplicate pair (`TR006`/`TR090`) was removed; `TR006` kept.
- No image from Test100 is in train/validation.

---

## 2. Class balance

| Label | Count |
|---|---:|
| Glacier | 126 |
| Mountain | 138 |
| **Total** | **264** |

Ratio:

```text
mountain : glacier = 1.10 : 1
```

This is close enough for training with class weights; no further supplementation is required.

---

## 3. Split rule

```text
Train: 85%
Validation: 15%
Random seed: 42
Stratification: label × hard/regular
```

Result:

| Split | Total | Glacier | Mountain | Hard | Regular |
|---|---:|---:|---:|---:|---:|
| Train | 224 | 107 | 117 | 113 | 111 |
| Validation | 40 | 19 | 21 | 21 | 19 |

Hard strata include:

```text
snow-covered mountain
glacier + green/rock foreground
debris-covered glacier
ice cave / glacier lake
```

---

## 4. Leakage prevention

- No Test100 image in train/val.
- Near-duplicate removal before split (dHash check).
- Each `source_file` is unique in the 264-image pool.
- Split is fixed in `metadata/train.csv` and `metadata/val.csv`.
- Do not re-split for the paper; use the provided split.

---

## 5. Test100

Test100 is a separate 100-image snapshot:

```text
data/test100/
metadata/test100.csv
```

Status:

```text
frozen; 100 images; hard 50 / easy 50; 30 glacier / 70 mountain
```

Do not use it for:

- training;
- validation;
- hyperparameter search;
- early stopping.

Before final paper evaluation:

1. final test is Test100 v2 (frozen);
2. do not modify it;
3. use `test_all`, `test_easy`, `test_hard` from the frozen package.

---

## 6. Reproducibility

- Split generated with `random_state=42`.
- Stratification keys are stored in `metadata/dataset_master.csv` (`label`, `hard`).
- File integrity: `MANIFEST.sha256`.
- Do not edit the package; copy it for experiments.

---

## 7. Recommended usage

```python
train_df = pd.read_csv("metadata/train.csv")
val_df = pd.read_csv("metadata/val.csv")

# use val for checkpoint selection / early stopping
# use test100 only after adjudication
```
