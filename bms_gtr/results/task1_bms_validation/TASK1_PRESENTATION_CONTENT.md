# TASK 1: BMS VALIDATION — PRESENTATION CONTENT

**Revised:** 9 Dec 2026. The full defense deck is `results/final_defense_package/presentation/DEFENSE_PRESENTATION.md`; the slides below are the Task 1 subset.

---

## SLIDE 1: Objective and Protocol

- **Goal:** estimate SOH on a battery the model has never seen.
- **Data:** NASA B0005, B0006, B0007 and B0018; 556 windows of 20 cycles each.
- **Features (from b3):** dQ/dV, dV/dQ and dI/dV on a 300-point grid from 2.5 to 4.2 V.
- **Protocol:** leave-one-battery-out, seeds 42 and 123, 23 of 24 runs complete.

*Speaker note:* a random split mixes cycles of the same cell into both training and test. Leave-one-battery-out does not, which is why we use it.

---

## SLIDE 2: Results per Held-Out Cell

Figure: `fig01_task1_lobo_per_cell.png`

| Cell | Ridge+PCA MAE | LSTM MAE | CNN-LSTM MAE |
|---|---|---|---|
| B0005 | 0.024 | 0.031 | **0.022** |
| B0006 | 1.42 | **0.116** | 0.124 |
| B0007 | **0.013** | 0.025 | 0.015 |
| B0018 | 0.075 | **0.020** | 0.021 |

*Speaker note:* on three cells the error is 1–3 %. B0006 is the exception.

---

## SLIDE 3: The B0006 Failure

Figure: `fig02_task1_lobo_predictions.png`

- The models track B0006 down to SOH ≈ 0.71, then predict about 0.9 while the true SOH falls to 0.57.
- Bias is +11 to +12 pp, so the models over-estimate SOH, which is the unsafe direction.
- **Cause:** B0006 goes below the lowest SOH in the training cells (0.69), so the models are extrapolating.

---

## SLIDE 4: The b3 Model under LOBO

Figure: `fig03_b3_hybrid_lobo_vs_paper.png`

- R² per held-out cell: −0.74, −0.09, −0.04 and −1.32 (mean −0.55).
- The paper reports 0.983, but with a within-cell split.
- The ablation shows that adding the TCN and attention blocks lowered R²: CNN-LSTM +0.26, full model −0.52.

---

## SLIDE 5: Conclusions

1. **Three cells:** held-out-cell SOH estimation reaches MAE 0.013–0.031.
2. **The most-faded cell:** every model fails and over-estimates.
3. **Training-only scaling** matters more than model complexity. The 46 k-parameter CNN-LSTM is enough.
4. **No model is safe on all cells.** The EMS should not assume the estimate is unbiased.
