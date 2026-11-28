# GMVB training code

Run all commands **from this `code/` directory**.

```text
code/
├─ src/
│  ├─ data.py
│  ├─ models.py
│  ├─ metrics.py
│  ├─ engine.py
│  ├─ train.py
│  ├─ evaluate.py
│  └─ smoke_test.py
├─ configs/
└─ requirements.txt
```

## 1. Install

```powershell
python -m pip install -r requirements.txt
```

## 2. Data

The repository does not redistribute Intel images. From the repository root:

```powershell
python scripts/prepare_data.py --intel-root C:\path\to\intel
```

This creates 342 Intel-sourced images:

```text
data/train/  207 Intel images (+17 supplementary, on request)
data/val/     35 Intel images (+5 supplementary, on request)
data/test/   100 images
```

The 22 V3 supplementary images are not redistributed; contact the authors for
exact reproduction of the full 224/40 split.

## 3. Smoke test

```powershell
python -m src.smoke_test
```

## 4. Train

```powershell
python -m src.train --config configs/densenet121.yaml
```

Five seeds:

```powershell
python -m src.train --config configs/densenet121.yaml --seed 42
python -m src.train --config configs/densenet121.yaml --seed 43 --output-dir outputs/seed43/densenet121
python -m src.train --config configs/densenet121.yaml --seed 44 --output-dir outputs/seed44/densenet121
python -m src.train --config configs/densenet121.yaml --seed 45 --output-dir outputs/seed45/densenet121
python -m src.train --config configs/densenet121.yaml --seed 46 --output-dir outputs/seed46/densenet121
```

## 5. Evaluate

```powershell
python -m src.evaluate `
  --checkpoint outputs/densenet121/best.pt `
  --csv metadata/test_all.csv `
  --data-root ..
```

Hard subset:

```powershell
python -m src.evaluate `
  --checkpoint outputs/densenet121/best.pt `
  --csv metadata/test_hard.csv `
  --data-root ..
```

## 6. Configs

`configs/` uses `data_root: ..`, i.e. the repository root.  
Edit only if your directory layout differs.

The five configs share the same protocol; only model-specific learning rates,
batch sizes, and weight decay differ. See the paper's Methods section.

## 7. Important

- Do not train on `metadata/test_*.csv`.
- Do not select checkpoints on the test set.
- The test set is single-annotator; report this limitation.
- Raw Intel images are subject to the original dataset license.
