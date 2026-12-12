# Model card: KC016-p512-250ep-gfp-alldata (KidneyCyst 0.3.0)

**Status: draft.** Replaces KC009 (0.1.0-0.2.0), kept below for reference.

| | |
|---|---|
| Task | Segment the zebrafish pronephros (kidney) and measure its area. |
| Architecture | nnU-Net v2, 2-D, patch 512 × 512 px, 250 epochs (`nnUNetTrainer_250epochs`, plans `nnUNetPlans_p512`); same recipe as KC009. |
| Model shipped | 1: `fold_all`, trained on all 1013 images. Checkpoint slimmed to inference weights. |
| Input | As KC009; larvae at 2 dpf (Runs 1-4) and 3 dpf (Run 5). |
| Training data | `Dataset505_KidneyCystGFP_5runs`: 686 images of Runs 2-4 (as KC009) + 91 of Run 1 + 236 of Run 5, outlines by Nikita Toločkovs (Dec 2026 batch for Runs 1 and 5). |

## Validation (leave-one-run-out, 5 models of the same recipe, n = 1013)

The shipped all-data model has no held-out images; these 5 models (folds 0-4, one run held out each) estimate it.
Area from mask pixels vs the rasterised manual outline (`scripts/score_heldout_505.py`).

| Images | n | within 10% | within 20% | median abs. error | median Dice |
|---|---|---|---|---|---|
| all | 1013 | 90.1% | 97.6% | 3.8% | 0.943 |
| Run 1 | 91 | 84.6% | 100% | 4.6% | 0.940 |
| Run 2 | 212 | 96.7% | 99.1% | 3.0% | 0.945 |
| Run 3 | 202 | 89.6% | 98.5% | 4.2% | 0.944 |
| Run 4 | 272 | 94.1% | 99.6% | 3.6% | 0.945 |
| Run 5 (3 dpf) | 236 | 82.2% | 92.4% | 4.2% | 0.934 |
| faint kidneys (Runs 1, 5) | 64 | 68.8% | 84.4% | 4.9% | 0.921 |

Versus KC009 on the new runs (which KC009 never saw): within 10% +5.5 points (95% CI +2.2 to +8.8, bootstrap by well);
on Runs 2-4 +0.4 (pre-registered tests, `experiments/KC016.yaml`). 4 Run-5 images got no outline.
Earlier evidence for shipping the all-data model instead of the fold average: KC014 (all-data, data v1) beat the KC009
3-model average on unseen images, 82.0% vs 77.1% within 10%.

---

# Previous model card: KC009-p512-250ep-gfp (KidneyCyst 0.1.0-0.2.0)

**Status: draft.** Validation section to be extended with the independent (blinded reader) evaluation when it is done.

| | |
|---|---|
| Task | Segment the zebrafish pronephros (kidney) and measure its area. Cyst detection and other measurements: planned, not included. |
| Architecture | nnU-Net v2, 2-D configuration, training patch 512 × 512 px, 250 epochs (`nnUNetTrainer_250epochs`, plans `nnUNetPlans_p512`). Same recipe as KC007 (100 epochs), trained longer. |
| Models shipped | 3 (one per left-out run, folds 0–2); the app averages them by default (`--folds 0` = one model, "fast mode"). Checkpoints slimmed to inference weights. |
| Input | GFP channel (channel 0) of z-projected TIFFs, 1080 × 1080 px, 1.19595 µm/px (Opera Phenix), zebrafish larvae at 2 dpf. Intensity scaling (x − 163) / 13700, same for every image, no clipping. |
| Output | Binary mask (raw, no largest-component step) → outline (find_contours) → area = mask px × px² / 1.02 (rasterisation correction calibrated against QuPath polygon areas). |
| Training data | 686 images, Runs 2–4 (Institut Imagine, ONO-AE3-208 toxicity experiments), one outline per image drawn in QuPath 0.6.0 by Nikita Toločkovs. Excluded: fuzzy/excluded rows, no outline, two outlines with different grades, unknown grade. |
| Splits | Leave-one-run-out, grouped by well (a well never appears in two folds). |

## Validation (leave-one-run-out cross-validation, n = 686 held-out images)

Area agreement with the hand-drawn QuPath area; every image measured by a single model that never saw its run.
All 686 images received an outline.

| Images | n | within 10% | within 20% | MAE | ICC(2,1) | Dice |
|---|---|---|---|---|---|---|
| all | 686 | 93.1% | 99.3% | 4.6% | 0.91 | 0.940 |
| Run 2 | 212 | 94.3% | 99.1% | 4.3% | 0.92 | 0.939 |
| Run 3 | 202 | 89.1% | 98.5% | 5.3% | 0.89 | 0.938 |
| Run 4 | 272 | 95.2% | 100% | 4.3% | 0.92 | 0.942 |
| cysts only | 68 | 86.8% | 97.1% | 5.8% | 0.91 | 0.938 |

Versus KC007 (100 epochs): within 10% +1.6 points (95% CI +0.2 to +3.1, bootstrap by well).
The default three-model average has not been validated separately on held-out runs.

Baseline: predicting the training-fold median area for every image is within 20% for 81% of images.
Source: `experiments/KC009.yaml`, `data/eval_kc009_p512_250ep_pred_px_raw.csv`.

## Limitations
- Single annotator: the model reproduces one person's outlining style; annotator noise vs model error is being
  separated by the blinded reader study (in progress).
- Harder runs/plates (more fuzzy images) are less accurate (Run 3: 89% within 10%).
- Not evaluated on other stages, microscopes, magnifications or reporter lines.
- Kidneys cut by the image border are measured up to the border (flagged "touches the image edge").
