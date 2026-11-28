# Config Fields

| Field | Meaning |
|---|---|
| `model_name` | torchvision backbone key |
| `data_root` | dataset package root |
| `train_csv` / `val_csv` | metadata paths |
| `image_size` | input resolution |
| `batch_size` | per-device batch |
| `num_workers` | DataLoader workers |
| `seed` | random seed |
| `pretrained` | load ImageNet weights |
| `freeze_backbone` | run head-only stage first |
| `epochs_head` | frozen-stage epochs |
| `epochs_finetune` | full fine-tune epochs |
| `optimizer` | `adamw` (default) or `sgd` |
| `lr_head` | head LR in frozen stage |
| `lr_backbone` | backbone LR in fine-tune |
| `lr_head_finetune` | head LR in fine-tune |
| `weight_decay` | AdamW weight decay |
| `warmup_epochs` | linear warmup |
| `label_smoothing` | cross-entropy smoothing |
| `early_stopping_patience` | val macro-F1 patience |
| `use_class_weights` | weighted cross-entropy |
| `use_weighted_sampler` | balanced sampler (alternative) |
| `amp` | mixed precision on CUDA |

Do not tune on Test100.
