# TASK 1: BMS VALIDATION — FINAL STATUS

**Revised:** 9 Dec 2026. Numbers are from `raw_results/*.json`, via `results/final_defense_package/data/VERIFIED_NUMBERS.md`.

## Status

| Item | Status |
|---|---|
| LOBO runs (Ridge+PCA, LSTM, CNN-LSTM × 4 cells × 2 seeds) | 23 of 24 done; seed 123 / B0018 / CNN-LSTM missing |
| Raw predictions saved | yes, in `raw_results/` |
| Summary CSVs | `metrics_by_battery.csv` and `metrics_overall.csv` (they match the raw files) |
| b3 hybrid under LOBO | done in the earlier pipeline (`bms_gtr/results/final_summary/`) |
| Report | `TASK1_BMS_VALIDATION_REPORT.md` (revised) |
| Seeds 456, 789, 1024 | not run |

## Headline Results

- **Without B0006:**
  - CNN-LSTM: MAE 0.019, R² 0.85 (46 k parameters).
  - LSTM: MAE 0.026, R² 0.82 (167 k parameters).
- **B0006 (most faded):** every model fails.
  - LSTM: MAE 0.116, R² −1.36, bias +11 pp.
  - CNN-LSTM: MAE 0.124, R² −1.92, bias +12 pp.
  - Ridge: predictions up to 14.9.
- **Overall MAE, mean over runs:** Ridge 0.037 (B0006 excluded), LSTM 0.048, CNN-LSTM 0.049.
- **b3 hybrid under LOBO:** R² < 0 on all 4 cells (mean −0.55), against the paper's 0.983 with a within-cell split.

## Withdrawn Claims

- "LSTM robust on all batteries (MAE 0.022–0.056)": the B0006 MAE is 0.116.
- "B0006: CNN-LSTM MAE 0.045 / R² 0.577" and "LSTM R² 0.085": not in any raw file.
- "CNN-LSTM is more complex (~400 k parameters)": it has 46 k, the LSTM 167 k.

## Hand-off to Task 2

The EMS trace was generated from the b3 hybrid checkpoint `best_model.pt`, not from these models. That checkpoint was trained on all four cells, so the trace is in-sample. Regenerating the trace from held-out LOBO predictions is the open follow-up.
