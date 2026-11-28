# Test100 v2 — Frozen Snapshot

**Date:** 2026-11-27  
**Status:** FROZEN — A labels; no second annotator by user request.  
**Use:** final test set; do **not** train or tune on it.

---

## 1. Composition

| Split | Total | Glacier | Mountain |
|---|---:|---:|---:|
| test_all | 100 | 30 | 70 |
| test_hard | 50 | 13 | 37 |
| test_easy | 50 | 17 | 33 |

Hard = snow + ghard.  
Easy = mrand + grand.

Total hard/easy = **50 / 50**.

---

## 2. Source

- 82 images from the A-reviewed Test100 v1 kept set (after removing 8 easy for balance).
- 18 new hard images from Intel `seg_test`:
  - 11 snow
  - 7 ghard.
- No image used in training/validation.
- No AI super-resolution.

---

## 3. Labels

- Label source: A (`A_review` for base, `A_hard30` for new hard).
- No second annotator (user decision).
- No `uncertain` in final test.
- Original official labels retained as `official` metadata only.

Class distribution:

```text
glacier 30
mountain 70
```

This is intentionally not balanced at the test level; report per-class recall and macro-F1.

---

## 4. Files

```text
images/                  100 images
metadata/test_all.csv
metadata/test_easy.csv
metadata/test_hard.csv
metadata/labels_final.csv
VERSION.md
MANIFEST.sha256
```

Columns:

```text
image_id, stratum, easy_hard, official, label, label_source, source_file, relative_path
```

---

## 5. Important

- This is the final Test100 v2 snapshot.
- Do not edit.
- Do not train on it.
- Do not use it for checkpoint selection.
- Report `test_all`, `test_easy`, `test_hard` separately.
- Single-annotator test is a stated limitation; do not claim expert-verified labels.

---

## 6. Integrity

`MANIFEST.sha256` covers all files.
