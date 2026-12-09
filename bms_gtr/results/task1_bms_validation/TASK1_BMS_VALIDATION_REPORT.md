# TASK 1: BMS SOH ESTIMATION — VALIDATION REPORT

**Project:** AI-Enabled BMS–EMS Interface for Health-Aware Energy Management (NSUT B.Tech Project-I)
**Owner:** Gitank Rana (BMS)
**Revised:** 9 Dec 2026. All numbers are recomputed from `raw_results/*.json` by `results/final_defense_package/scripts/build_verified_numbers.py`.

> **What changed in this revision**
>
> - **B0006 table.** The earlier per-battery table (LSTM 0.056 / R² 0.085, CNN-LSTM 0.045 / R² 0.577) could not be traced to any raw file. In the raw predictions, every model fails on B0006.
> - **Recommendation.** "LSTM is robust across all batteries" is withdrawn.
> - **Parameter counts.** These are corrected: the CNN-LSTM has 46 k parameters and is the smaller model, not the larger one.

---

## 1. Objective

Measure how accurately battery SOH can be estimated **on a cell the model has never seen**, using the electrochemical-feature pipeline of Rahman et al. (2026, base paper b3). Then decide what the EMS can rely on.

## 2. Data and Preprocessing

The data are NASA PCoE cells B0005, B0006, B0007 and B0018 (2 Ah LiCoO₂ 18650s). Discharge cut-offs are 2.7, 2.5, 2.2 and 2.5 V respectively.

| Cell | Windows | SOH range (window labels) |
|---|---|---|
| B0005 | 148 | 0.693–0.995 |
| B0006 | 148 | **0.567**–0.962 |
| B0007 | 148 | 0.741–0.995 |
| B0018 | 112 | 0.723–0.933 |

**Preprocessing pipeline:**

1. Savitzky–Golay smoothing (window 15, order 3).
2. Interpolation onto a 300-point grid from 2.5 to 4.2 V. Points below a cell's cut-off are extrapolated.
3. Features computed with `np.gradient`: dQ/dV, dV/dQ, dI/dV.
4. Windows of 20 cycles, giving a tensor of shape (556, 20, 3, 300).
5. In evaluation v2, a per-channel StandardScaler is fitted on the training cells only.

## 3. Models

| Model | Parameters |
|---|---|
| Ridge + PCA(100), α ∈ {0.01 … 100} | — (α = 100 chosen on every fold, which is the edge of the grid) |
| LSTM (Linear 900→128, LSTM 64, head 32→1) | 167 105 |
| CNN-LSTM (Conv1D 3→32→64, LSTM 64, head 32→1) | 46 401 |
| b3 hybrid CNN-TCN-LSTM-Attention (earlier pipeline) | 150 465 |

**Training settings:** Adam with lr 1e-3, batch size 64, at most 200 epochs, early stopping with patience 20, gradient clipping at 5, MSE loss, ReduceLROnPlateau.

## 4. Protocol

- **Leave-one-battery-out (LOBO):** 4 folds. Each fold trains on three cells and tests on the fourth.
- **Inner split:** a random 80/20 split of the training-cell windows, used for early stopping. It is not grouped by cell, so overlapping windows can fall on both sides.
- **Seeds:** 42 and 123. 23 of 24 runs completed; seed 123 / B0018 / CNN-LSTM is missing.

## 5. Results

### 5.1 Per held-out cell (mean of seeds)

| Test cell | Model | MAE | RMSE | R² | Bias (pp) |
|---|---|---|---|---|---|
| B0005 | Ridge+PCA | 0.0235 | 0.0431 | 0.789 | −0.4 |
| B0005 | LSTM | 0.0315 | 0.0414 | 0.810 | +0.4 |
| B0005 | CNN-LSTM | 0.0220 | 0.0267 | 0.920 | −1.1 |
| B0006 | Ridge+PCA | 1.4188 | 3.4716 | −1092 | +139.7 |
| B0006 | LSTM | 0.1161 | 0.1611 | −1.356 | +11.2 |
| B0006 | CNN-LSTM | 0.1241 | 0.1795 | −1.921 | +12.2 |
| B0007 | Ridge+PCA | 0.0133 | 0.0154 | 0.960 | +0.8 |
| B0007 | LSTM | 0.0252 | 0.0310 | 0.839 | +1.3 |
| B0007 | CNN-LSTM | 0.0146 | 0.0206 | 0.929 | −1.1 |
| B0018 | Ridge+PCA | 0.0748 | 0.1316 | −2.900 | −4.1 |
| B0018 | LSTM | 0.0200 | 0.0291 | 0.809 | −0.2 |
| B0018 | CNN-LSTM | 0.0214 | 0.0448 | 0.548 | −1.6 (seed 42 only) |

### 5.2 Overall (mean over runs)

| Model | Runs | MAE | RMSE | R² | MAE without B0006 | R² without B0006 |
|---|---|---|---|---|---|---|
| Ridge+PCA (B0006 excluded) | 6 | 0.037 | 0.063 | −0.38 | 0.037 | −0.38 |
| LSTM | 8 | 0.048 | 0.066 | 0.28 | 0.026 | 0.82 |
| CNN-LSTM | 7 | 0.049 | 0.071 | 0.06 | 0.019 | 0.85 |

### 5.3 b3 hybrid under LOBO (earlier pipeline, no scaling)

| Test cell | B0005 | B0006 | B0007 | B0018 | Mean |
|---|---|---|---|---|---|
| MAE | 0.097 | 0.094 | 0.062 | 0.093 | 0.087 |
| R² | −0.74 | −0.09 | −0.04 | −1.32 | −0.55 |

Base paper b3 reports R² = 0.983, but with a within-cell split. In the same earlier pipeline, the LSTM also gave R² < 0 on three cells.

**Ablation** (mean R² over the 4 LOBO folds):

| Variant | Mean R² |
|---|---|
| CNN only | −0.16 |
| CNN-LSTM | +0.26 |
| CNN-TCN-LSTM | −0.40 |
| Full model | −0.52 |

### 5.4 Figures

All figures are in `results/final_defense_package/figures/`:

- `fig01_task1_lobo_per_cell.png`: per-cell MAE and R².
- `fig02_task1_lobo_predictions.png`: predicted vs measured SOH.
- `fig03_b3_hybrid_lobo_vs_paper.png`: b3 hybrid R² against the paper's figure.

The older figures in `figures/` are drawn from the same raw data but are no longer used by the defense package.

## 6. Analysis

1. **B0006 fails for every model.**
   - **What happens:** the neural models track B0006 down to SOH ≈ 0.71, then predict about 0.9 while the true SOH keeps falling to 0.57. The bias is +11 to +12 pp and the largest single error is 0.41.
   - **Why:** the training cells never go below 0.69, so the models must extrapolate.
   - **Why it matters:** this over-estimates SOH, which is the unsafe direction for a BMS.
2. **Ridge extrapolates without bound:**
   - B0006: predictions reach 14.9.
   - B0018: R² −2.9.
3. **Scaling matters more than architecture.** Training-only scaling raised the LSTM from R² < 0 on three cells to about 0.8 on three cells.
4. **A smaller model is enough.** The 46 k-parameter CNN-LSTM is the most accurate model on B0005 and B0007.
5. **b3's accuracy does not transfer** to cells the model has not seen.

## 7. Recommendation for the EMS

- **No estimator is safe on all four cells.**
- **Among the neural models:**
  - CNN-LSTM is preferred for accuracy and size.
  - LSTM is better on B0018 and less bad on B0006.
- **The current EMS trace uses neither model.** It comes from the b3 hybrid checkpoint `bms_gtr/results/best_model.pt`, trained on a random split of all four cells (in-sample).
- **Next step:** regenerate the trace from held-out LOBO predictions, so the EMS sees a realistic over-estimating SOH. See the core report §4.9 and §10.

## 8. Limitations

- Only 4 cells of one chemistry, with B0006 outside the range of the others.
- 2 seeds, with one run missing.
- The inner validation split is not grouped by cell.
- Grid points below the cut-off are extrapolated, and dV/dQ takes extreme values.
- The Ridge α sits at the edge of its search grid.

## 9. Reproduce

```
cd bms_gtr && python scripts/validated_evaluation_v2.py      # writes raw_results/*.json
python ../results/final_defense_package/scripts/build_verified_numbers.py
```
