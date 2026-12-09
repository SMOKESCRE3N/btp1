# NUMERICAL RESULTS HANDBOOK
## AI-Enabled BMS–EMS Interface: Health-Aware Energy Management

**Revised:** 9 Dec 2026, after the SOH-leak fix (commit `ba9cd34`)
**Rule for this handbook:** every number is copied from `../data/VERIFIED_NUMBERS.md`. That file is regenerated from raw data by `../scripts/build_verified_numbers.py`. If a slide or answer quotes a number that is not here, check it before using it.

**Withdrawn numbers — do not quote:**

- "+1.87 % reward". This was an artefact of the leak.
- "LSTM robust on all cells / MAE 0.022–0.056 on every cell". In the raw data, B0006 has MAE 0.116.
- B0006 LSTM R² 0.085 and CNN-LSTM R² 0.577. These are not in any raw file.
- "13/13 tests". No script produces this count.
- "1 800 kg / 50 kWh vehicle". The simulated vehicle is 1 635 kg with an 18.4 kWh pack.
- "LSTM_SOH", "BMS trace from B0005" and "integration completed September 2024".

---

## QUICK REFERENCE

### Task 1 — leave-one-battery-out (LOBO) SOH estimation

| Quantity | Value |
|---|---|
| Cells / 20-cycle windows | 4 (B0005, B0006, B0007, B0018) / 556 |
| Runs completed | 23 of 24 (seed 123, B0018, CNN-LSTM missing) |
| Best model on 3 cells (B0006 excluded) | CNN-LSTM: MAE 0.019, R² 0.85, 46 401 parameters |
| LSTM on 3 cells (B0006 excluded) | MAE 0.026, R² 0.82, 167 105 parameters |
| Overall MAE, mean of all runs (Ridge excludes B0006) | Ridge 0.037 · LSTM 0.048 · CNN-LSTM 0.049 |
| B0006 (most-faded cell) | LSTM MAE 0.116 / R² −1.36 / bias +11.2 pp · CNN-LSTM 0.124 / −1.92 / +12.2 pp |
| Ridge on B0006 | MAE 1.42, predictions up to 14.9 |
| b3 hybrid under LOBO | mean MAE 0.087, mean R² −0.55; R² < 0 on all 4 cells |
| b3 paper claim | R² 0.983, RMSE 0.021 (within-cell split) |

### Task 2 — interface and trace

| Quantity | Value |
|---|---|
| Trace source | b3 hybrid checkpoint `best_model.pt`, all 4 cells concatenated |
| Trace samples / spacing | 556 / 72 000 s |
| Trace MAE / RMSE / max error | 0.054 / 0.066 / 0.149 |
| Share of trace windows in the training split | 80 % |
| Trace bias per cell | +2.5 / +6.2 / +7.0 / +4.5 pp (B0005 / 06 / 07 / 18) |
| Value the EMS actually reads (every cycle) | 0.9533; the plant starts at SOH 1.0, so the error is −4.67 pp |
| UDDS: TRUE vs BMS_EST reward | 1 272 724 vs 1 272 774 (+0.004 %) |
| UDDS: TRUE vs BMS_EST energy | 1.4221 vs 1.4216 kWh (−0.49 Wh) |
| UDDS: Δσ | +0.0047 |
| Pre-fix artefact (withdrawn) | +1.87 % reward |

### Task 3 — sensitivity (18 episodes)

| Quantity | Value |
|---|---|
| Episodes completed / constraint violations | 18 / 0 |
| Largest SOH error tested | −24.65 pp (BMS estimate − 20 pp) |
| Largest energy change | −2.67 Wh (−0.19 %), UDDS, −24.65 pp |
| Largest reward change | +0.021 %, UDDS, −24.65 pp |
| Δσ per unit SOH error | 0.100 (equal to the policy gain k) |
| Energy per pp of error | UDDS −0.109 Wh · WLTC −0.101 Wh · HWFET −0.013 Wh |
| Final true SOH spread within a cycle | ≤ 1.3 × 10⁻⁷ |

---

## SECTION 1: TASK 1

### 1.1 Dataset

| Cell | Windows | SOH first window | SOH last window | Minimum SOH | Discharge cut-off |
|---|---|---|---|---|---|
| B0005 | 148 | 0.995 | 0.714 | 0.693 | 2.7 V |
| B0006 | 148 | 0.962 | 0.583 | 0.567 | 2.5 V |
| B0007 | 148 | 0.995 | 0.757 | 0.741 | 2.2 V |
| B0018 | 112 | 0.933 | 0.723 | 0.723 | 2.5 V |

Each window is labelled with the SOH of its last cycle. SOH = capacity / the cell's first-cycle capacity. All cells are NASA PCoE 2 Ah LiCoO₂ 18650 cells, charged at 1.5 A CC-CV to 4.2 V and discharged at 2 A CC.

### 1.2 Preprocessing

| Step | Setting |
|---|---|
| Smoothing | Savitzky–Golay, window 15, order 3 |
| Grid | 300 points, 2.5–4.2 V, linear interpolation with extrapolation |
| Features | dQ/dV, dV/dQ, dI/dV (`np.gradient`) |
| Window | 20 cycles, step 1 → tensor (556, 20, 3, 300) |
| Scaling | StandardScaler per channel, fitted on training cells only |

### 1.3 Models and Training

| Model | Parameters | Notes |
|---|---|---|
| Ridge+PCA | PCA 100 components | α grid 0.01–100; chosen α = 100 (edge of the grid) |
| LSTM | 167 105 | Linear 900→128, LSTM 64, head 32→1, sigmoid |
| CNN-LSTM | 46 401 | Conv1D 3→32→64 (k = 5) + pooling, LSTM 64, head 32→1 |
| b3 hybrid | 150 465 | CNN → TCN (1, 2, 4, 8) → LSTM → additive attention |

Training: Adam, lr 1e-3, batch 64, up to 200 epochs, patience 20, gradient clip 5.0, MSE loss, ReduceLROnPlateau (0.5, 5).

### 1.4 Per-Cell Results (mean of seeds 42 and 123)

| Test cell | Model | MAE | RMSE | R² | Bias (pp) |
|---|---|---|---|---|---|
| B0005 | Ridge+PCA | 0.0235 | 0.0431 | 0.789 | −0.43 |
| B0005 | LSTM | 0.0315 | 0.0414 | 0.810 | +0.41 |
| B0005 | CNN-LSTM | 0.0220 | 0.0267 | 0.920 | −1.14 |
| B0006 | Ridge+PCA | 1.4188 | 3.4716 | −1092 | +139.7 |
| B0006 | LSTM | 0.1161 | 0.1611 | −1.356 | +11.19 |
| B0006 | CNN-LSTM | 0.1241 | 0.1795 | −1.921 | +12.19 |
| B0007 | Ridge+PCA | 0.0133 | 0.0154 | 0.960 | +0.77 |
| B0007 | LSTM | 0.0252 | 0.0310 | 0.839 | +1.29 |
| B0007 | CNN-LSTM | 0.0146 | 0.0206 | 0.929 | −1.05 |
| B0018 | Ridge+PCA | 0.0748 | 0.1316 | −2.900 | −4.08 |
| B0018 | LSTM | 0.0200 | 0.0291 | 0.809 | −0.18 |
| B0018 | CNN-LSTM | 0.0214 | 0.0448 | 0.548 | −1.55 (seed 42 only) |

**Per seed, B0006:**

| Model | Seed 42 MAE | Seed 123 MAE | Largest single error |
|---|---|---|---|
| LSTM | 0.1184 | 0.1138 | 0.37 |
| CNN-LSTM | 0.1303 | 0.1180 | 0.41 |

### 1.5 Overall

| Model | Runs | MAE | RMSE | R² | MAE without B0006 | R² without B0006 |
|---|---|---|---|---|---|---|
| Ridge+PCA (B0006 excluded) | 6 | 0.0372 | 0.0634 | −0.383 | 0.0372 | −0.383 |
| LSTM | 8 | 0.0482 | 0.0657 | 0.275 | 0.0256 | 0.819 |
| CNN-LSTM | 7 | 0.0490 | 0.0712 | 0.058 | 0.0189 | 0.849 |

### 1.6 b3 Hybrid and Ablation under LOBO (earlier pipeline, no feature scaling)

**Hybrid, per held-out cell:**

| Test cell | MAE | RMSE | R² |
|---|---|---|---|
| B0005 | 0.0974 | 0.1254 | −0.738 |
| B0006 | 0.0945 | 0.1096 | −0.090 |
| B0007 | 0.0619 | 0.0791 | −0.042 |
| B0018 | 0.0926 | 0.1014 | −1.316 |
| Mean | 0.0866 | 0.1039 | −0.546 |

**LSTM in the same unscaled pipeline:** MAE 0.080 / 0.125 / 0.046 / 0.082 and R² −0.09 / −1.03 / +0.44 / −1.27 (B0005 / 06 / 07 / 18).

**Ablation (mean over the 4 LOBO folds):**

| Variant | MAE | R² |
|---|---|---|
| CNN only | 0.076 | −0.16 |
| CNN-LSTM | 0.055 | +0.26 |
| CNN-TCN-LSTM | 0.084 | −0.40 |
| Full model | 0.081 | −0.52 |

### 1.7 How to Read These Results

- **Three cells are handled well.** On B0005, B0007 and B0018, held-out MAE is 1.3–3.1 % for the neural models.
- **B0006 fails.** Every model over-estimates it, because its late-life SOH (0.57–0.70) lies below anything in the training cells (minimum 0.69).
- **Scaling matters most.** The same LSTM moves from R² < 0 on three cells (unscaled) to R² ≈ 0.8 on three cells (scaled).
- **The b3 model does not reach its published accuracy on unseen cells.**

---

## SECTION 2: TASK 2

### 2.1 Vehicle (following Wu et al. Table 1)

| Parameter | Value |
|---|---|
| Mass | 1 635 kg |
| Cd / A | 0.25 / 2.16 m² |
| f / wheel radius | 0.016 / 0.325 m |
| Pack | 72 Ah × 255.5 V ≈ 18.4 kWh (2-RC model). b1 quotes 128 kWh, which does not match; the 72 Ah / 255.5 V values come from Wu et al., Applied Energy 2024 |
| SOC limits | 0.2–0.9 |
| Minimum battery and motor SOH | 0.8 |
| Reward weights K₁…K₅ | 1, 100, 1000, 1000, 0.001 |

### 2.2 Policy

σ_tor = 0.5 + k·(1 − SOH_observed), with k = 0.1 in Tasks 2–3 (the class default is 0.3).

| Observed SOH | σ_tor (k = 0.1) |
|---|---|
| 1.000 | 0.5000 |
| 0.953 | 0.5047 |
| 0.900 | 0.5100 |
| 0.753 | 0.5247 |

### 2.3 Trace

| Property | Value |
|---|---|
| File | `ems_yash/hev-rl-project/data/bms_soh_trace.npz` |
| Generator / model | `generate_bms_trace.py` / b3 hybrid `best_model.pt` |
| Samples | 556 (B0005 148, B0006 148, B0007 148, B0018 112) |
| Time step / span | 72 000 s / 11 100 h |
| First value (predicted / measured) | 0.9533 / 0.9951 |
| MAE / RMSE / max | 0.0541 / 0.0658 / 0.1485 |
| MAE on training-split windows / other windows | 0.0541 / 0.0539 |
| Per-cell MAE | 0.029 / 0.063 / 0.074 / 0.049 |
| Per-cell bias | +0.025 / +0.062 / +0.070 / +0.045 |

### 2.4 Matched UDDS Pair (post-fix)

| Metric | TRUE_PHYSICAL | BMS_ESTIMATED | Difference |
|---|---|---|---|
| Steps | 1 369 | 1 369 | 0 |
| Reward | 1 272 724.1 | 1 272 774.3 | +50.2 (+0.0039 %) |
| Energy | 1.42209 kWh | 1.42160 kWh | −0.49 Wh |
| Final SOC | 0.522696 | 0.522722 | +0.000027 |
| Final true SOH | 0.99971259 | 0.99971260 | 1.5 × 10⁻⁸ |
| Mean σ_tor | 0.500016 | 0.504669 | +0.004653 |
| Violations | 0 | 0 | 0 |

### 2.5 Verification Results (9 Dec 2026)

| Script | Outcome |
|---|---|
| `validate_phase3b_integration.py` | all routing checks PASS |
| `test_phase3a_rl_env.py` | PASS |
| `test_battery_model.py`, `test_constraints.py`, `test_constraint_integration.py` | PASS |
| `test_health_interface.py` | 4 PASS, 1 out-of-date test (expects NotImplementedError) |
| `validate_task3.py` | 5 / 5 PASS |
| `run_task3_fixed.py` re-run | matches committed CSVs within 0.2 Wh and 16 reward points |
| All 31 unit-test scripts in `src/` | 25 pass · 4 import errors (mixed import styles) · 2 out of date (`test_health_interface` test 5, `test_rl_environment` reward == 0) |

---

## SECTION 3: TASK 3

### 3.1 Scenarios

| Scenario | Observed SOH | Error vs true SOH (pp) |
|---|---|---|
| TRUE_SOH | true | 0 |
| BMS_EST_SOH | 0.9533 | −4.65 |
| NEGATIVE_BIAS_1PP | 0.9433 | −5.65 |
| NEGATIVE_BIAS_3PP | 0.9233 | −7.65 |
| NEGATIVE_BIAS_5PP | 0.9033 | −9.65 |
| NEGATIVE_BIAS_20PP | 0.7533 | −24.65 |

### 3.2 Baselines

| Cycle | Steps | Distance | Energy | Wh/km | Reward | Final SOC | Final true SOH |
|---|---|---|---|---|---|---|---|
| UDDS | 1 369 | 11.99 km | 1.4221 kWh | 118.6 | 1 272 724 | 0.5227 | 0.999713 |
| HWFET | 765 | 16.51 km | 2.3188 kWh | 140.5 | 633 291 | 0.4740 | 0.999707 |
| WLTC Class 3b | 1 800 | 23.27 km | 3.3344 kWh | 143.3 | 1 614 462 | 0.4187 | 0.999471 |

### 3.3 Changes vs TRUE_SOH

| Cycle | Scenario | Δσ | ΔEnergy (Wh) | ΔEnergy (%) | ΔReward (%) |
|---|---|---|---|---|---|
| UDDS | BMS_EST | +0.0047 | −0.49 | −0.035 | +0.0039 |
| UDDS | −1 pp | +0.0057 | −0.61 | −0.043 | +0.0048 |
| UDDS | −3 pp | +0.0077 | −0.83 | −0.059 | +0.0067 |
| UDDS | −5 pp | +0.0097 | −1.06 | −0.074 | +0.0084 |
| UDDS | −20 pp | +0.0247 | −2.67 | −0.188 | +0.0212 |
| HWFET | BMS_EST | +0.0047 | −0.05 | −0.002 | +0.0014 |
| HWFET | −1 pp | +0.0057 | −0.06 | −0.003 | +0.0018 |
| HWFET | −3 pp | +0.0077 | −0.11 | −0.005 | +0.0026 |
| HWFET | −5 pp | +0.0097 | −0.14 | −0.006 | +0.0034 |
| HWFET | −20 pp | +0.0247 | −0.32 | −0.014 | +0.0073 |
| WLTC 3b | BMS_EST | +0.0046 | −0.33 | −0.010 | +0.0031 |
| WLTC 3b | −1 pp | +0.0056 | −0.42 | −0.012 | +0.0038 |
| WLTC 3b | −3 pp | +0.0076 | −0.59 | −0.018 | +0.0053 |
| WLTC 3b | −5 pp | +0.0096 | −0.78 | −0.023 | +0.0069 |
| WLTC 3b | −20 pp | +0.0246 | −2.33 | −0.070 | +0.0184 |

### 3.4 Pre-Fix vs Post-Fix (UDDS)

| Item | Before the fix | After the fix |
|---|---|---|
| BMS_EST reward vs TRUE | +1.87 % (scored on the estimate) | +0.004 % (scored on true SOH) |
| −20 pp stress episode | ended at step 1 (constraint check read 0.75) | completes 1 369 steps |
| What the reward measured | the controller's own input | the vehicle |

---

## SECTION 4: LIMITATIONS IN NUMBERS

| Limitation | Number |
|---|---|
| Seeds | 2 (23 / 24 runs) |
| Cells | 4, one far outside the others' SOH range |
| Trace in-sample share | 80 % of windows were training windows; all 4 cells were in training |
| Distinct SOH values seen by the EMS per episode | 1 (0.9533) |
| Sign of error tested in Task 3 | negative only; Task 1's realistic failure is +12 pp |
| Policy gain | k = 0.1 (hand-set) |
| Episode length | 765–1 800 s |
| Ageing per episode | 3–5 × 10⁻⁴ SOH |

---

## SECTION 5: SOURCE FILES

| Number group | File |
|---|---|
| Task 1 per run | `bms_gtr/results/task1_bms_validation/raw_results/seed_*_*.json` |
| Task 1 summaries | `bms_gtr/results/task1_bms_validation/metrics_by_battery.csv`, `metrics_overall.csv` |
| b3 hybrid / ablation | `bms_gtr/results/final_summary/final_results.npz` |
| Trace | `ems_yash/hev-rl-project/data/bms_soh_trace.npz` |
| Task 3 | `results/task3_soh_error_sensitivity/TASK3_ALL_CYCLES_RESULTS.csv`, `TASK3_COMPARISON_VS_TRUE.csv` |
| Everything above, recomputed | `../data/VERIFIED_NUMBERS.md`, `../data/verified_numbers.json` |

To reproduce:

```
python results/final_defense_package/scripts/build_verified_numbers.py
python results/final_defense_package/scripts/make_figures.py
```

---

## APPENDIX: FORMULAS

- **SOH** = Q_cycle / Q_first-cycle
- **MAE** = mean |ŷ − y|
- **RMSE** = √mean(ŷ − y)²
- **R²** = 1 − Σ(ŷ − y)² / Σ(y − ȳ)². Below 0 means worse than predicting the cell's mean.
- **Bias** = mean(ŷ − y). Positive means the model over-estimates SOH.
- **Wu reward** r = 1 / (K₁ΔSOC + K₂ΔSOH_bat + K₃ΔSOH_M1 + K₄ΔSOH_M2 + K₅), evaluated on true states.
- **Policy** σ_tor = 0.5 + k·(1 − SOH_observed)
- **Energy** = ΔSOC × 72 Ah × 255.5 V / 1000 (kWh)
- **Error in pp** = 100 × (SOH_observed − SOH_true)
