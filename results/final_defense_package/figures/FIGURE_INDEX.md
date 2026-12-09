# FIGURE INDEX
## AI-Enabled BMS–EMS Interface: Health-Aware Energy Management

**Revised:** 9 Dec 2026. Every figure is regenerated from raw data by `../scripts/make_figures.py`, so none is copied from an earlier document. Run `build_verified_numbers.py` first, then `make_figures.py`.

**Removed from the earlier package:**

- **Old fig05–fig07** ("B0005 / B0006 catastrophic failure / B0007 prediction"). These were in-sample predictions of the hybrid `best_model.pt` (`bms_gtr/results/plots/batteries/`), presented as Task 1 results. They are not leave-one-battery-out (LOBO) results.
- **Old fig01–fig04.** These are replaced by figures drawn directly from the raw LOBO predictions. Earlier versions remain in git history and in `bms_gtr/results/task1_bms_validation/figures/`.

| # | File | Shows | Source data | Use in |
|---|---|---|---|---|
| 1 | `fig01_task1_lobo_per_cell.png` | MAE and R² on each held-out cell for Ridge+PCA, LSTM and CNN-LSTM (mean of seeds 42 and 123). Off-scale bars for Ridge on B0006 are labelled with their true values. | `raw_results/*.json` | Report §4.6, Slide 6 |
| 2 | `fig02_task1_lobo_predictions.png` | Measured vs predicted SOH on each held-out cell, LSTM and CNN-LSTM, seed 42. B0006 over-estimation is annotated. | `raw_results/seed_42_*.json` | Report §4.6–4.7, Slide 7 |
| 3 | `fig03_b3_hybrid_lobo_vs_paper.png` | R² of the b3 CNN-TCN-LSTM-Attention model on each held-out cell, against the R² = 0.983 reported in b3 | `bms_gtr/results/final_summary/final_results.npz` | Report §4.6C, Slide 8 |
| 4 | `fig04_bms_soh_trace.png` | The SOH trace given to the EMS (hybrid model, 4 cells concatenated) against measured SOH. Marks the single value (0.9533) the EMS reads. | `ems_yash/hev-rl-project/data/bms_soh_trace.npz` | Report §5.4, Slide 11 |
| 5 | `fig05_task3_energy_vs_soh_error.png` | Energy change vs SOH under-estimate for UDDS, HWFET and WLTC 3b | `TASK3_COMPARISON_VS_TRUE.csv` | Report §6.3, Slide 14 |
| 6 | `fig06_task3_sigma_vs_soh_error.png` | Torque-split change vs SOH under-estimate; all three cycles lie on the policy-rule line Δσ = 0.1 × ΔSOH | `TASK3_COMPARISON_VS_TRUE.csv` | Report §6.4, Slide 13 |
| 7 | `fig07_task3_reward_vs_soh_error.png` | Reward change (computed on true SOH) vs SOH under-estimate | `TASK3_COMPARISON_VS_TRUE.csv` | Report §6.3, Slide 14 |

## Reading Notes

- **Fig. 1.**
  - Ridge on B0006 has MAE 1.42 and R² −1092. Both bars are cut at the axis limit and labelled.
  - CNN-LSTM on B0018 is seed 42 only, because the seed-123 run is missing.
- **Fig. 2.** Both neural models track B0006 down to SOH ≈ 0.71, then jump back up to about 0.9 while the measured SOH keeps falling to 0.57. This is the central Task 1 failure.
- **Fig. 3.** This model ran in the earlier pipeline, which had no feature scaling. The b3 value comes from a within-cell split, so the two numbers are not from the same protocol. That difference is the point of the figure.
- **Fig. 4.** Samples are 72 000 s apart, while drive cycles last 765–1 800 s, so sample-and-hold never advances past the first value.
- **Figs. 5–7.** The x axis is the total error against true SOH: 4.65 pp from the BMS estimate plus the injected bias. Only under-estimates were tested.

## Style

The figures use a fixed categorical palette: blue `#257de0`, orange `#f47230`, aqua `#00b894`. Measured SOH is drawn in near-black. Every series is named in a legend, and line charts are also labelled directly, so colour is never the only cue. They are rendered with matplotlib at 200 dpi on a white background.

## Figures Not Yet Produced

- Task 3 with positive bias (over-estimation): those runs do not exist yet.
- Lifetime or multi-cycle SOH trajectories: those runs do not exist yet.
- DDPG-GRU-SA training curves: the agent has not been trained.
