# Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV"

**Reviewed:** repo `SMOKESCRE3N/btp1` @ `8dcb484`, final package `results/final_defense_package/`, mid-sem deck `Group_19_EE-2.pdf`, base papers B1 (Wu et al., *J. Power Sources* 623, 2024) and B3 (Rahman et al., *Sci. Rep.* 16:9871, 2026).
**Method:** I read every folder and recomputed the numbers from raw artifacts: the 23 Task-1 prediction JSONs, the processed NASA `.npz` files and the BMS trace. I also re-ran the Task-3 simulation on UDDS, HWFET and WLTC. Scripts are in `review/scripts/`.

---

## 1. Verdict in one paragraph

The research question is good and well posed: *how does imperfect SOH information change health-aware EMS decisions?* The mid-sem deck framed it carefully and honestly. The engineering infrastructure is substantial: a dual-motor plant on Wu's parameters, the Wu reward, a feasible-action mapper, the DDPG-GRU-SA architecture and a truth/estimate interface. The **final defense package, however, contains factual errors that a careful examiner will find in minutes.** Some are visible in your own Figure 02. The two headline claims, "LSTM is robust on all batteries" and "SOH error improves reward by +1.87 %", are **not supported by your own data and code**. Fix the narrative before tomorrow: present the true numbers and frame them as findings. Then the project is defensible and the honest version is more interesting. **As it stands: ~5.5/10. With the corrections below: ~7.5–8/10 for a B.Tech Project-I.**

---

## 2. Critical errors — must fix before the defense

### C1. The per-battery Task 1 table is wrong; "LSTM is robust on B0006" is false
The report (§4.6), slides and handbook give these B0006 numbers: LSTM MAE 0.056, R² 0.085; CNN-LSTM MAE 0.045, R² 0.577. Those numbers appear **nowhere in the raw results**. Values recomputed from `raw_results/*.json` match `metrics_by_battery.csv` and **your own fig02**:

| Battery | Model | MAE | RMSE | R² | Mean bias (pred − true) |
|---|---|---|---|---|---|
| B0005 | Ridge | 0.024 | 0.043 | 0.79 | ≈0 |
| B0005 | LSTM | 0.031 | 0.041 | 0.81 | +0.004 |
| B0005 | CNN-LSTM | **0.022** | **0.027** | **0.92** | −0.011 |
| **B0006** | Ridge | 1.42 | 3.47 | −1092 | +1.40 (predicts up to 14.9) |
| **B0006** | **LSTM** | **0.116** | **0.161** | **−1.36** | **+0.112** |
| **B0006** | **CNN-LSTM** | **0.124** | **0.179** | **−1.92** | **+0.122** |
| B0007 | Ridge | **0.013** | **0.015** | **0.96** | +0.008 |
| B0007 | LSTM | 0.025 | 0.031 | 0.84 | +0.013 |
| B0007 | CNN-LSTM | 0.015 | 0.021 | 0.93 | −0.011 |
| B0018 | Ridge | 0.075 | 0.132 | −2.90 | −0.041 |
| B0018 | LSTM | **0.020** | **0.029** | **0.81** | −0.002 |
| B0018 | CNN-LSTM | 0.021 | 0.045 | 0.55 | −0.016 (only 1 seed) |

(Mean over seeds 42 and 123. The tables labelled "Seed 42" are actually two-seed averages.)

**Correct reading:** *no* model generalises to B0006. Both neural nets **overestimate** B0006's SOH by about +11 to +12 pp. For a BMS that is the dangerous direction, because the controller thinks the pack is healthier than it is. The overall means in the report (LSTM 0.048, CNN-LSTM 0.049) are correct only because they were taken from the CSV. The per-battery text was not.

### C2. The "+1.87 % reward with SOH error" is a reward bug, not a vehicle effect
In `BMS_ESTIMATED` mode, `IntegratedPowertrain.step()` returns `health_interface.get_health_state()`, which is the **estimated** SOH. `rl_environment.py` then builds `reward_state_after` and the post-step constraint check from that value. The estimate is held constant (sample-and-hold), so ΔSOH = 0 and **the battery-aging term disappears from the Wu reward denominator**. That is why every bias level (−4.7 pp to −9.7 pp) gives the same +1.87 %. My re-run reproduces your numbers exactly and then corrects them:

| Cycle | Orig. reward Δ (EST vs TRUE) | Reward Δ computed on **true** states | Energy Δ |
|---|---|---|---|
| UDDS | +1.87 % | **+0.004 %** | −0.035 % (≈0.5 Wh) |
| HWFET | +3.20 % | **+0.001 %** | −0.002 % |
| WLTC 3b | +2.36 % | **+0.003 %** | −0.010 % |

Two more consequences:
- The **constraint checker also uses the estimated SOH**. With a −20 pp estimate (observed SOH < 0.8 = SOH_min), the episode **terminates on step 1** even though the physical battery is at 100 %. Your scenarios had zero violations only because the biases were small.
- This contradicts the mid-sem claim (slide 16) that "plant, reward and constraints use physical SOH" and the report's "strict separation" claim. The *plant dynamics* are separated. The *reward and constraints* are not.

**Fix (≈5 lines):** in `integrated_powertrain.py`, return the physical SOH (`health_model.get_health_state()`) in `PowertrainStepResult`. Pass the interface value only into the *observation* (`_build_state`). Re-run Task 3 and report **energy (kWh, Wh/km)**, not reward.

### C3. The BMS trace is in-sample, mislabelled, and its time axis is wrong
`data/bms_soh_trace.npz`:
- It was generated by `bms_gtr/results/best_model.pt`, the hybrid CNN-TCN-LSTM-Attention model. `scripts/train.py` trained that model with a **random 80/20 split over all 556 sequences of all 4 cells**, so the trace is mostly **in-sample**. It is not held out.
- It is labelled "LSTM_SOH" throughout Task 3, but it is the **hybrid** model, not the selected LSTM.
- The report says "Source battery: B0005". The file actually **concatenates all four cells** (`battery_name='combined'`). True SOH jumps 0.71→0.96, 0.58→0.995 and 0.76→0.93 at samples 148, 296 and 444.
- The time axis puts **20 h between samples**. Consecutive sliding windows are only **1 cycle** apart, so time is stretched 20×.
- `integrated_powertrain.py` calls `get_health_state()` **without the time argument**, so the adapter always returns sample 0. In a 1369 s episode it would return sample 0 anyway. So **"LSTM_SOH" in Tasks 2/3 is just a constant 0.9533**, and the trace dynamics are never exercised.
- The −4.7 pp "LSTM error" compares a NASA-cell prediction (0.953) with the simulated pack's SOH (1.0). Against its own label (0.995) the error is −4.2 pp. Your mid-sem slide 9 explicitly warned against treating a NASA trace as the vehicle's physical truth.

### C4. The vehicle description in the report and slides is wrong
"1,800 kg, 50 kWh, LiFePO₄" appears only as constants written into the metadata of `run_task3_sensitivity_complete.py`. That script **crashed** (`TypeError: unexpected keyword 'driving_cycle'`, see `experiment_log.txt`). The numbers actually came from `run_task3_fixed.py`, whose plant uses **1635 kg** (Wu's value), Cd 0.25 and a **72 Ah × 255.5 V ≈ 18.4 kWh** pack. UDDS consumption is 1.42 kWh = **118.6 Wh/km**, which is plausible and consistent with the mid-sem's ~1.4 kWh UDDS bar.

### C5. "Δσ ≈ 0.1 × ΔSOH" is not a finding
The policy is `σ = 0.5 + 0.1·(1 − SOH)`, so this result is true **by construction**. Present it as a *test that the interface routes the signal correctly*, not as a sensitivity result.

---

## 3. Major methodological issues — say them yourselves before the examiner does

1. **Feature-extraction artifacts.** `electrochemical.py` has four problems:
   - (a) It sorts a non-monotonic discharge trace by voltage. This mixes the post-cutoff relaxation tail (current ≈ 0, voltage rebounds) into the curve, which produces the spikes visible in mid-sem slide 4.
   - (b) It linearly **extrapolates** below each cell's cutoff. The NASA cutoffs are 2.7 / 2.5 / 2.2 / 2.5 V for B0005 / 06 / 07 / 18, but the grid starts at 2.5 V, so different cells get different amounts of fabricated data. The `valid` mask is computed but never used.
   - (c) dV/dQ = ∇V/∇Q explodes where Q is flat. The values reach **43,700 V/Ah** (physically ~0.1–10). This is the real root cause of Ridge predicting 14.9, not "nonlinear aging".
   - (d) Ridge output is never clipped to [0, 1].
2. **SOH label normalisation.** SOH = Q / Q_first-cycle *of that cell*. B0006 starts at **2.035 Ah**, while the others start at about 1.86 Ah. A model that learns absolute capacity from the training cells will overestimate B0006. Re-labelling B0006 against the training-cell mean C₀ cuts the LSTM bias from **+11.3 pp to +4.7 pp**. More than half the "B0006 failure" is a label-definition effect. Use rated capacity (2.0 Ah) as the reference, or say this clearly.
3. **The base-paper (B3) model was dropped silently.** Your hybrid CNN-TCN-LSTM-Attention under leave-one-battery-out (LOBO) gives **negative R² on all 4 cells** (`final_summary/final_results.txt`). The mid-sem reported hybrid RMSE 0.108 against Ridge 0.068. The final package omits the hybrid entirely. This is actually your **strongest BMS result**: B3 reports RMSE 0.021 using *"5-fold stratified cycle segmentation"* (B3, Table 2). That is a within-cell split, where adjacent cycles leak. Under a strict unseen-cell split the architecture does not reproduce. Present this, don't hide it.
4. **Inner validation is not purged.** The 80/20 inner split shuffles overlapping 20-cycle windows, so a window sharing 19 cycles with a training window lands in validation. Early stopping and α-selection are optimistic. (The outer LOBO split *is* clean; I checked.) The mid-sem claimed "purged inner validation".
5. **Statistics.** Two seeds, one with a missing run, and n = 4 cells. "LSTM selected for robustness" does not hold, because LSTM has the worst B0006 R² apart from CNN-LSTM. Defensible statement: *"no estimator generalises to the out-of-envelope cell; among those that don't blow up, LSTM and CNN-LSTM are statistically indistinguishable."*
6. **Degradation calibration.** Battery SOH drops 2.87×10⁻⁴ per UDDS (12 km), which means **20 % fade after ≈8,300 km**. Real packs last over 150,000 km. This is inherited from Wu's model, but it should be acknowledged, because "final true SOH identical" then proves very little (see next point).
7. **"Physical SOH identical (<10⁻⁶) proves separation" is weak evidence.** Torque split changes by under 1 % and degradation over 23 min is tiny, so identical final SOH is expected either way. Separation is proven by a *code-level test*, for example asserting that `health_model` never reads the adapter. An outcome match doesn't prove it.
8. **Scope drift from the mid-sem.** The mid-sem had 6 cycles × 5 arms and a 101-action grid reference that saved 7–10 % energy. The final package has 1 cycle and a hand-written rule. The DDPG-GRU-SA (B1's contribution) is implemented but **never trained**. Say this plainly as Project-II work.
9. **Housekeeping.** Remove these before submission: the "Integration completed September 2024" date, authors listed as only 2 of 4 members, "first ever…" novelty claims (soften to "to our knowledge"), the `graphify-out/` and `.claude/` folders, and ~290 MB of raw data in git.

---

## 4. Where you are genuinely strong — lead with this

- **Evaluation rigour is ahead of B3.** LOBO exposes what B3's cycle-split hides. B3 itself is internally inconsistent: it reports RMSE 0.021 (Table 4), 0.007 (Table 5) and 0.0061 (text) on the same NASA data, cells "B0005–B0008" vs "B0005–B0018", "10,000 cycles" vs ~170 per cell, and passages about EV-charging optimisation (Tables 3, 6–8) unrelated to SOH. You can say this respectfully.
- **Plant fidelity to B1.** Mass 1635 kg, Cd, frontal area, SOC/SOH bounds 0.2–0.9 / 0.8, reward coefficients K1…K5 = 1, 100, 1000, 1000, 0.001, and the training/test cycles (WLTC+NEDC / UDDS, HWFET, CLTC-P, FTP75) all match Wu et al. Your UDDS energy is physically plausible.
- **Problem framing.** Separating SOH_true from SOH_obs, and asking what estimation error does to control, is a real gap in B1, which assumes perfect SOH. The mid-sem stated it well.
- **Software discipline.** There is a large test suite, an explicit interface layer and resumable experiments.
- **The corrected result is itself a finding.** *For a σ-rule with sensitivity 0.1, even 10–25 pp SOH error changes energy by < 0.1 %. But if the reward or constraints read the estimate, the error drives reward by 2–3 % and can falsely terminate operation.* That is a concrete, quotable lesson about interface design.

---

## 5. What to do tonight (priority order, ~3–4 h)

1. **Replace the per-battery table** in report §4.6, slides and handbook with the table in C1. Change "LSTM robust" to "no model generalises to B0006; all overestimate SOH by 11–13 pp". Keep fig02, which is already correct.
2. **Apply the C2 fix and re-run Task 3 on UDDS, HWFET and WLTC.** Report kWh, Wh/km and Δ% versus TRUE, as in the table above. Drop "+1.87 %" everywhere, or keep it as a slide titled *"What happens if the reward sees the estimate"*.
3. **Rename "LSTM_SOH" to "Hybrid-model SOH (in-sample)"** and state that the episode sees a constant 0.953.
4. **Fix the vehicle facts**: 1635 kg, 18.4 kWh (72 Ah, 255.5 V), and Wu's parameters.
5. **Add a "B3 under strict evaluation" slide**: B3 claims 0.021 RMSE with a cycle split; your LOBO gives 0.08–0.13 RMSE and R² < 0.
6. **Add a "Limitations & corrections since draft" slide.** Examiners reward self-correction far more than they punish it.

Re-run commands (from `ems_yash/hev-rl-project`):
```
PYTHONPATH=../../review/scripts/shim python ../../review/scripts/replicate_task3.py "$(pwd -W)" UDDS,HWFET,WLTC_Class3b
python ../../review/scripts/recompute_task1.py ../../bms_gtr/results/task1_bms_validation/raw_results
```

## 6. Improvements for Project-II

- **BMS:** fix the features first: truncate at the current cutoff, use a common voltage window (e.g. 3.4–4.0 V, which B3 also suggests), compute dV/dQ on a Q-grid with regularisation, and clip outputs. Use the rated-capacity SOH label. Add a persistence baseline (last-cycle capacity) and a purged inner split. Use ≥5 seeds, report mean ± CI, and add more cells (NASA B0025–B0056, CALCE, Oxford) so that leaving one cell out still leaves real diversity.
- **Interface:** map cycles to time correctly (1 sample = 1 cycle), use one held-out cell per trace, and add a cell→pack mapping. Test delay, dropout and random (not only negative) bias, including **positive bias**, which is the safety-critical direction your B0006 result points to.
- **EMS:** train DDPG-GRU-SA with the predeclared protocol, compare it with DP and the grid reference (B1 Table 3 style), and check whether the *learned* policy is more SOH-sensitive than the 0.1 rule. Only then is "error propagation" a non-trivial quantity.
- **Physics:** calibrate battery and motor aging so EOL falls at a realistic mileage, and run multi-day or repeated-cycle episodes so aging differences become measurable.

## 7. Likely examiner questions, with honest answers

- *"Your table says LSTM R² 0.085 on B0006, but fig02 shows −1.4?"* → "The table was a drafting error; fig02 and the raw results are correct; we corrected it." Fix it before they ask.
- *"Why is the base-paper model so much worse than the paper?"* → Unseen-cell LOBO versus B3's cycle-level 5-fold split, plus our feature artifacts (C3 / §3.1).
- *"Why does a wrong SOH give higher reward?"* → It doesn't, once the reward is computed on physical states. Show the corrected table.
- *"What is your trace's error on unseen data?"* → It is in-sample. The LOBO numbers in the table are the honest estimate: ≈2–3 pp on in-envelope cells, ≈11–12 pp bias on B0006.
- *"Why not train DDPG?"* → Out of Project-I scope. The architecture and tests exist; training is the first Project-II milestone.

---

## Update, 8 Dec 2026: C2 and C4 fixed (branch `fix/true-soh-reward-constraints`)

- **Code:** in `ems_yash/hev-rl-project/src/environment/rl_environment.py` the estimated SOH now reaches only the policy's observation. The Wu reward state at reset and after each step, and the pre- and post-step constraint checks, read the true physical health (`_true_health()`). The observation is now also read at the current simulation time, where before it was always read at t = 0. `info` reports both `battery_soh` (what the policy sees) and `true_battery_soh`.
- **Runner:** `run_task3_fixed.py` now runs UDDS, HWFET and WLTC Class 3b with 6 scenarios: TRUE, BMS_EST, −1, −3, −5 and −20 pp. It records energy (kWh, Wh/km) and writes `TASK3_ALL_CYCLES_RESULTS.csv` and `TASK3_COMPARISON_VS_TRUE.csv`. `TASK3_EXPERIMENT_RESULTS.csv` keeps the UDDS rows.
- **Result:** all 18 episodes complete with no violations. Against TRUE_SOH on UDDS, BMS_EST changes reward by +0.004 % and energy by −0.49 Wh; −5 pp gives +0.008 % and −1.06 Wh; −20 pp gives +0.021 % and −2.67 Wh. HWFET and WLTC are similar or smaller. These match the independent `replicate_task3.py` numbers above.
- **Documents:** the report, handbook, slides and viva guide each carry a correction box. Their "+1.87 %" passages are rewritten, the vehicle is given as 1,635 kg / ≈ 18.4 kWh, and LSTM_SOH is renamed BMS_EST_SOH. Older Task 2/3 reports carry a "superseded" note.
- **Still open:** C1 (B0006 table), C3 (the in-sample, combined-cell trace), C5 wording, and M1–M9.
