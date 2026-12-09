# VIVA Q&A PREPARATION GUIDE
## AI-Enabled BMS–EMS Interface: Health-Aware Energy Management

**Revised:** 9 Dec 2026, after the SOH-leak fix. Every number in this guide comes from `../data/VERIFIED_NUMBERS.md`.
**How to use it:** answer in the first two sentences, then give the number. If a question touches a limitation, say so directly. The examiners will have read the code.

---

## QUICK REFERENCE: KEY NUMBERS

| Topic | Number |
|---|---|
| Cells / windows | 4 NASA cells / 556 twenty-cycle windows |
| LOBO without B0006 | CNN-LSTM MAE 0.019 (R² 0.85) · LSTM 0.026 (R² 0.82) |
| B0006 | LSTM MAE 0.116, R² −1.36, bias +11.2 pp · CNN-LSTM 0.124, −1.92, +12.2 pp |
| Overall mean over runs | Ridge 0.037 (B0006 excluded) · LSTM 0.048 · CNN-LSTM 0.049 |
| b3 hybrid under LOBO | mean R² −0.55; below 0 on all 4 cells (paper reports 0.983) |
| Parameters | LSTM 167 k · CNN-LSTM 46 k · b3 hybrid 150 k |
| Trace | b3 hybrid, in-sample, 4 cells, MAE 0.054, 72 000 s spacing → EMS sees 0.9533 |
| Leak artefact | +1.87 % reward before the fix → +0.004 % after |
| Task 3 maximum effect | energy −2.67 Wh (−0.19 %), reward +0.021 %, both at −24.65 pp on UDDS |
| Δσ slope | 0.100 (the policy gain) |
| Episodes | 18 / 18 completed, 0 violations |
| Vehicle | 1 635 kg, 72 Ah × 255.5 V ≈ 18.4 kWh |

---

## SECTION 1: PROJECT OVERVIEW

### Q1: What problem does the project address?
Health-aware EMS strategies such as Wu et al. (b1) put battery SOH in the controller's state and reward and assume it is known exactly. In a vehicle, SOH comes from a BMS estimator, as in b3, which has errors. We measure what those errors do to the EMS's decisions and their outcomes, and how the simulation must be built so the measurement is correct.

### Q2: Why does it matter?
SOH is often reported to within a few percent, but on a cell the model has not seen, our estimators were off by 12 pp. If an EMS uses SOH, we need to know whether errors of that size change its behaviour.

### Q3: What are your three contributions?
1. A held-out-cell (LOBO) evaluation of the b3 feature pipeline and model. b3's reported accuracy does not hold under it.
2. An interface that feeds the estimate only to the policy, together with the documented leak and its fix.
3. An 18-episode sensitivity matrix: errors up to 25 pp change energy by at most 0.19 %.

### Q4: How does this differ from Wu et al.?
We keep their vehicle, ageing models, reward and cycles, but drop their assumption that SOH is perfect. We have not trained their DDPG-GRU-SA agent and use a rule policy instead, so we do not re-test their 96–98 % of DP.

### Q4b: Your pack is 18.4 kWh, but Wu et al. (b1) say 128 kWh. Why?
b1 quotes 128 kWh but gives no cell or pack data that produce it. Their companion paper (Applied Energy 2024) publishes the battery model itself: 72 Ah, 255.5 V, 0.0031 Ω. We use those values, because they are the ones the model needs, and we record the mismatch in `battery_model.py`. Our numbers are specific to that pack. With a 128 kWh pack the SOC swing per trip would be about 7 times smaller and currents and losses would differ, so we do not claim our absolute values carry over.

### Q5: How does it differ from Rahman et al.?
We keep their features and architecture but test on a held-out cell instead of a within-cell split. Under that test their model gives R² < 0 on every cell.

### Q6: Walk through the pipeline.
1. NASA cells → Savitzky–Golay smoothing → 300-point voltage grid → dQ/dV, dV/dQ, dI/dV → 20-cycle windows.
2. Task 1: LOBO evaluation of the estimators.
3. Task 2: hybrid checkpoint → SOH trace → sample-and-hold adapter → interface → policy observation. The plant, reward and constraints use true SOH.
4. Task 3: six SOH scenarios × three cycles.

### Q7: What datasets did you use?
- NASA PCoE cells B0005, B0006, B0007 and B0018 (2 Ah LiCoO₂).
- UDDS, HWFET and WLTC Class 3b driving cycles.
- One real-world cycle digitised from Fig. 4c of b1 (see `DATASET_PROVENANCE.md`).

### Q8: What are the main limitations?
- The SOH trace is in-sample and effectively constant.
- The policy is a hand-set rule.
- Only under-estimates were tested.
- 4 cells and 2 seeds.
- Single short cycles.
Each of these has a planned fix (see Q49).

### Q9: What was the most surprising finding?
That a simulation bug produced a 1.87 % "benefit" of SOH error, which became 0.004 % once the reward was computed on true SOH. The second surprise was that b3's model does not transfer to an unseen cell.

### Q10: What would you do differently?
- Generate the trace from held-out predictions, with a realistic time axis.
- Score on true state from day one.
- Use a grouped inner validation split.
- Run 5 seeds.

---

## SECTION 2: TASK 1 — BMS

### Q11: Why leave-one-battery-out?
A deployed BMS sees batteries it was not trained on. LOBO measures that. A random split puts neighbouring cycles of the same cell in both training and test, so it measures interpolation along a curve the model already knows.

### Q12: What were the results?
- On B0005, B0007 and B0018 the neural models reach MAE 0.015–0.031, with R² 0.55–0.93.
- On B0006 all models fail: LSTM MAE 0.116 / R² −1.36, CNN-LSTM 0.124 / −1.92, Ridge predictions up to 14.9.

### Q13: Why does every model fail on B0006?
B0006 fades to SOH 0.57, while the training cells never go below 0.69. Beyond about window 70 (SOH ≈ 0.71), the models must extrapolate. They jump back up to about 0.9 and over-estimate by up to 0.41. This is a coverage problem, not a tuning problem.

### Q14: Is over-estimation worse than under-estimation?
Yes, for safety. Over-estimating SOH makes the BMS and EMS treat a worn battery as healthier, which could allow more power or depth of discharge than is safe. Both neural models over-estimate B0006 by about 12 pp.

### Q15: Which model do you recommend, and why?
- None is safe on all four cells.
- Among the neural models, CNN-LSTM is the most accurate on B0005 and B0007 (MAE 0.019 without B0006) and the smallest (46 k parameters).
- LSTM is better on B0018 and slightly less bad on B0006.
- I would not claim either is "robust". The earlier documents said the LSTM was robust; the raw data does not support that, and we withdrew the claim.

### Q16: The old report had B0006 R² 0.085 for the LSTM. Where did that come from?
We could not trace it to any file. The 23 raw prediction files give R² −1.45 and −1.27 for the two seeds. The corrected tables are recomputed from those files by `build_verified_numbers.py`.

### Q17: Why did Ridge predict 14.9?
PCA + Ridge is linear. B0006's late-life features project far outside the training range, and linear extrapolation is unbounded. The chosen α = 100 is also at the edge of the grid. A clipped output or an out-of-distribution check would prevent this.

### Q18: Why does the b3 model fail under LOBO?
- **The split.** Its reported 0.983 uses cycles from the same cell for training and test.
- **Scaling.** Our run of it was in the earlier pipeline, without feature scaling, and the same pipeline also gave the LSTM R² < 0 on three cells.
- **Complexity.** In the ablation, adding TCN and attention made results worse (CNN-LSTM +0.26 vs full model −0.52).
So we cannot isolate how much is architecture and how much is scaling, but neither version reproduces 0.983.

### Q19: What changed between the earlier pipeline and evaluation v2?
- Per-channel StandardScaler fitted on training cells only.
- Ridge got its own scaler and PCA.
- Two seeds.
- Saved per-run predictions.
Scaling alone took the LSTM from R² < 0 on three cells to R² ≈ 0.8 on three cells.

### Q20: Explain the features.
- **dQ/dV** (incremental capacity): peaks mark electrode phase transitions; their shrinkage tracks loss of active material.
- **dV/dQ:** valley positions track loss of lithium inventory.
- **dI/dV:** shape changes reflect resistance growth.
All three are computed on a common 2.5–4.2 V grid so cycles can be compared.

### Q21: Are there issues with the preprocessing?
Yes, two:
1. Grid points below a cell's cut-off (2.7 V for B0005) are extrapolated, and the validity mask is unused.
2. dV/dQ reaches about 4 × 10⁴ V/Ah where capacity is flat. Scaling reduces but does not remove this.

### Q22: How confident are you with two seeds?
For the cell-level conclusions, quite. The spread between seeds is small compared with the spread between cells (LSTM on B0006: MAE 0.114 and 0.118). We do not report confidence intervals. One run (seed 123, CNN-LSTM on B0018) is missing.

### Q23: Is there any leakage in Task 1?
- **None into the test cell.** Scalers and PCA are fitted on training cells only, and the test cell is never seen.
- **The inner validation split is random.** Overlapping windows of the same training cell appear in both inner training and validation, so early stopping is a little optimistic. This does not touch the held-out-cell metrics.

---

## SECTION 3: TASK 2 — INTEGRATION

### Q24: Explain the interface.
- `SOHSource` selects TRUE_PHYSICAL or BMS_ESTIMATED.
- `BMSHealthInterface` returns the SOH the policy observes; `get_true_battery_soh()` always returns the physical value.
- `SOHTraceAdapter` holds the latest trace value at or before time t.
- The environment's `_true_health()` feeds the reward and the constraint checks.
- Motor SOH is always physical.

### Q25: What was the leak?
In BMS_ESTIMATED mode, the estimate was used in the Wu reward and in the constraint checks, not just the observation. The reward penalises ΔSOH, and the estimate was constant, so the episode looked as if the battery did not age. That produced the +1.87 %. The −20 pp stress case also ended at step 1, because the constraint check read 0.75 < 0.8.

### Q26: How was it fixed, and how do you know the fix works?
- **The fix (commit `ba9cd34`):** the reward and both constraint checks now use `_true_health()`.
- **Evidence it works:**
  - The UDDS BMS_EST reward difference is now +0.004 %.
  - The −20 pp case completes.
  - Final true SOH agrees across scenarios to 1.3 × 10⁻⁷.
  - Re-running `run_task3_fixed.py` on 9 Dec reproduced every CSV row within 0.2 Wh.

### Q27: Isn't a 10⁻⁸ difference in final true SOH evidence of leakage?
No. A different observed SOH gives a different torque split, which changes battery current slightly, and that genuinely changes ageing. A leak would show up as the plant *using* the estimate, which it does not.

### Q28: Which model produced the trace, and from what data?
- **Model:** the b3 hybrid checkpoint `best_model.pt`, not the Task 1 LSTM.
- **Training:** that checkpoint was trained on a random 80/20 split of all 556 windows from all four cells, so 80 % of the trace windows were training data.
- **Data:** the trace runs B0005 → B0006 → B0007 → B0018, concatenated.
- **Error:** MAE 0.054, over-estimating each cell by +2.5 to +7.0 pp.
The earlier documents called it "LSTM_SOH" and "B0005 only"; both labels were wrong.

### Q29: What does the EMS actually see from the trace?
One value: 0.9533. The trace places samples 72 000 s apart, and every drive cycle is at most 1 800 s, so sample-and-hold never advances. Against a plant SOH of 1.0, that is a constant −4.67 pp error.

### Q30: Why sample-and-hold?
A BMS updates SOH slowly, over cycles or hours, while the EMS acts every second. Holding the last estimate is what a real controller would do. Interpolating between samples would use a future estimate.

### Q31: Why a rule policy instead of DDPG-GRU-SA?
The agent is implemented and unit-tested but has not been trained; training as in b1 means 500 episodes. The rule σ = 0.5 + 0.1·(1 − SOH) has no training noise, so any difference between scenarios is caused by the SOH input. The drawback is that its sensitivity is set by hand.

### Q32: What tests did you run?
On 9 Dec 2026:
- interface routing (`validate_phase3b_integration.py`): PASS;
- RL environment integration: PASS;
- battery model, constraints and constraint integration: PASS;
- `validate_task3.py`: 5 / 5;
- `test_health_interface.py`: tests 1–4 PASS. Test 5 is out of date: it expects BMS_ESTIMATED to be unimplemented.
- Across all 31 unit-test scripts in `src/`: 25 pass, 4 fail to import (mixed import styles) and 2 are out of date. None fails on current behaviour.
The earlier "13/13" count could not be matched to a script and is no longer quoted.

---

## SECTION 4: TASK 3 — SENSITIVITY

### Q33: Explain the scenarios.
- TRUE.
- BMS_EST (0.9533, −4.65 pp).
- Biases of −1, −3, −5 and −20 pp applied on top of the estimate, i.e. −5.65, −7.65, −9.65 and −24.65 pp against true SOH.
These run on UDDS, HWFET and WLTC 3b, all from SOC 0.6 and SOH 1.0: 18 episodes.

### Q34: What did you find?
- **Torque split:** Δσ = 0.1 × |error|.
- **Energy:** changes by at most −2.67 Wh (−0.19 %), on UDDS at −24.65 pp.
- **Reward:** changes by at most +0.021 %.
- **Physical SOH:** identical to within 1.3 × 10⁻⁷.
- **Safety:** no violations.

### Q35: Is the Δσ = 0.1 × error relationship a finding?
No. It is the policy gain we chose, and the experiment confirms the pipeline applies it. The findings are the energy and reward responses to that shift.

### Q36: Why does a lower SOH estimate slightly *reduce* energy?
A lower observed SOH shifts a little more torque to motor 1. On these cycles that operating point is marginally more efficient overall. The effect is 0.1 Wh per pp on UDDS and WLTC and 0.013 Wh per pp on HWFET. We did not analyse the operating points further, and the sign should not be read as "under-estimating SOH is good".

### Q37: Why is the effect so small?
Three reasons:
1. A 25 pp error moves σ by only 0.025.
2. The two motors' efficiencies differ only slightly at the operating points.
3. One cycle ages the battery by only 3–5 × 10⁻⁴ SOH, so the SOH terms of the reward hardly move.

### Q38: What about positive bias, i.e. over-estimation?
We did not test it, and it is the realistic case: Task 1 over-estimates B0006 by about 12 pp. With this rule, Δσ would be −0.1 × error, symmetric to what we measured, so we expect an energy effect of similar size. A trained agent or a lifetime study could behave differently. Adding positive-bias runs is the first item of future work.

### Q39: Can you generalise "SOH error doesn't matter"?
No. It holds for this controller (gain 0.1), single cycles and constant under-estimates. A learned policy that relies heavily on SOH, or a lifetime horizon, could be more sensitive. What does generalise is the interface rule: score on truth.

### Q40: What constraints does the EMS enforce?
SOC between 0.2 and 0.9, and battery and both motor SOH at least 0.8. After the fix, these are checked on true values before and after each step.

---

## SECTION 5: TECHNICAL DEPTH

### Q41: Explain the battery ageing model.
Following b1: Arrhenius-type capacity loss driven by energy throughput, with activation energy Ea = 31 700 − 370.3·c (c is the C-rate) and exponent z = 0.55. EOL is 20 % fade. Motor ageing uses a cumulative loss ratio, SOH = 1 − CLR.

### Q42: SOC vs SOH?
SOC is the charge remaining now, as a fraction of present capacity. It changes within a cycle. SOH is present capacity as a fraction of new capacity. It changes over hundreds of cycles.

### Q43: What is the Wu reward, and why does scoring on true state matter?
r = 1/(K₁ΔSOC + K₂ΔSOH_bat + K₃ΔSOH_M1 + K₄ΔSOH_M2 + K₅), with K = (1, 100, 1000, 1000, 0.001). If ΔSOH is computed from a frozen estimate, the battery appears not to age and the reward is inflated. That is the leak.

### Q44: Why not Transformers?
Four cells and 556 windows are too little data for a Transformer. Our results also suggest that extra capacity hurts generalisation here: the 46 k CNN-LSTM beat the 150 k hybrid.

### Q45: How do you handle overfitting with small data?
- Early stopping (patience 20), dropout 0.2 and gradient clipping.
- Small models.
- Training-only scaling.
- The real check is LOBO itself: overfitting to the training cells shows up as held-out error.

### Q46: How expensive is the approach?
The whole package runs on a CPU. The 18-episode Task 3 matrix re-ran in a few minutes on a laptop during verification. The models are small (46–167 k parameters), so inference cost is negligible next to the EMS step. We did not measure energy per inference the way b3 does.

### Q47: What are the main threats to validity?
- **Internal:** the in-sample trace and the hand-set policy.
- **External:** one chemistry, laboratory cells, and the cell-to-pack mapping.
- **Construct:** a single constant error rather than a time-varying one.

### Q48: How would you extend this to a real vehicle?
Use pack-level SOH from on-board data, then run the estimator online with an uncertainty estimate. Test the trained agent in hardware-in-the-loop with the same scoring rule.

### Q49: What is next, in order?
1. Rebuild the trace from held-out LOBO predictions with a per-cycle time axis.
2. Add positive-bias scenarios.
3. Train DDPG-GRU-SA and repeat Task 3.
4. Run multi-cycle scenarios from a degraded starting battery.
5. Add seeds and use grouped validation.

### Q50: What is your single most important finding?
In a health-aware EMS study, the controller must be scored on the true plant state. When it was not, an estimation error looked like a 1.87 % gain. When it was, the real effect was about 0.004 %.

---

## DEFENSE TIPS

- Lead with the corrected numbers. If asked about the old ones, say they were withdrawn after verification and explain why. Do not defend them.
- Separate what is a **finding** (B0006 failure, b3 non-transfer, the leak, small energy effect) from what is **by design** (the Δσ slope).
- When a limitation comes up, name the fix from Q49.
- Keep the figures at hand: fig02 (B0006), fig04 (trace), fig05 (energy).
