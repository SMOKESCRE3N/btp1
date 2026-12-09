# AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle

## CORE TECHNICAL REPORT

**Institution:** Netaji Subhas University of Technology (NSUT)  
**Project:** B.Tech Project-I  
**Authors:** Gitank Rana (BMS), Yash (EMS)  
**Date:** December 2026 (revised 9 Dec 2026 after the SOH-leak fix)  
**Status:** Defense documentation — every number traces to `../data/VERIFIED_NUMBERS.md`

---

> **About this revision.** The first version of this report was written before commit `ba9cd34` ("Fix SOH estimate leaking into EMS reward and constraints"). This version is rewritten against the post-fix code and data:
>
> - **Task 1.** The per-battery tables are recomputed from the 23 raw prediction files. The old B0006 numbers (LSTM R² 0.085, CNN-LSTM R² 0.577) could not be traced to any file; in the raw data every model fails on B0006. The "LSTM is robust" conclusion is withdrawn.
> - **Task 2.** The "+1.87 % reward" result came from the leak and is withdrawn. The SOH trace is described as it actually is: the hybrid CNN-TCN-LSTM-Attention model over all four cells, not an LSTM on B0005.
> - **Task 3.** The post-fix numbers are used throughout (18 episodes on three cycles).
> - **Figures.** All figures are regenerated from raw data by `../scripts/make_figures.py`.

---

## ABSTRACT

This project studies what happens when an AI-estimated battery State of Health (SOH) is passed from a Battery Management System (BMS) to a health-aware Energy Management System (EMS) of a dual-motor battery electric vehicle (BEV). The EMS side reproduces the vehicle, ageing models and reward of Wu et al. (2024) [1]. The BMS side follows the electrochemical-feature approach of Rahman et al. (2026) [2].

**Task 1 (BMS).** We evaluated SOH estimators with leave-one-battery-out (LOBO) cross-validation on four NASA cells: each model is tested on a cell it never saw in training.

- **The b3 hybrid model does not transfer.** The CNN-TCN-LSTM-Attention model of [2] reaches R² below 0 on every held-out cell (mean MAE 0.087), against the R² = 0.983 that [2] reports with a within-cell split.
- **Simpler models do better, except on B0006.**
  - With training-only feature scaling, a 46 k-parameter CNN-LSTM gives MAE 0.019 and an LSTM 0.026 on three of the four cells.
  - All models fail on B0006, the cell with the most fade. They over-estimate its SOH by about 12 percentage points (pp), which is the unsafe direction.

**Task 2 (interface).** We built an interface that gives the estimated SOH only to the policy's observation. The plant, the reward and the safety constraints use the true SOH.

- An earlier version also fed the estimate into the reward and the constraints. That produced an apparent +1.87 % reward gain, which disappeared once the leak was fixed.

**Task 3 (sensitivity).** We injected SOH errors of 4.7–24.7 pp on UDDS, HWFET and WLTC Class 3b with a rule-based health-aware policy.

- **Energy and reward barely move.** Energy changed by at most 2.7 Wh (0.19 %) and reward by at most 0.021 %. All 18 episodes completed with no constraint violation.
- **What this shows.** With the interface designed correctly and this controller, SOH estimation error of this size has a negligible effect on one drive cycle. Whether a trained DDPG-GRU-SA agent is equally insensitive remains open.

**Keywords:** battery management system, energy management strategy, state of health, leave-one-battery-out, dual-motor BEV, BMS–EMS interface, sensitivity analysis

---

## 1. INTRODUCTION

### 1.1 Background and Motivation

A BEV runs two pieces of software that both depend on battery health.

- **The BMS** estimates the state of charge (SOC) and the state of health. SOH is defined here as capacity divided by initial capacity. Data-driven estimators predict SOH from features of the charge–discharge curves, and their estimates contain error.
- **The EMS** decides how to share the traction torque between the motors.

A health-aware EMS, such as the DDPG-GRU-SA strategy of Wu et al. [1], adds battery and motor SOH to its state and penalises their degradation in its reward. Wu et al. assume that the EMS knows the true SOH. In a real vehicle the EMS only receives the BMS estimate.

### 1.2 Problem Statement

**How do errors in an AI-estimated SOH, passed from the BMS to a health-aware EMS, affect the energy-management decisions and outcomes of a dual-motor BEV?**

Sub-questions:

1. How well does a b3-style SOH estimator generalise to a cell it has not seen (Task 1)?
2. How must the interface be built so that the estimate affects only the controller, never the simulated vehicle or the scoring of it (Task 2)?
3. How sensitive are torque split, energy use and reward to SOH errors of a given size (Task 3)?

### 1.3 Research Objectives

- **O1:** Evaluate SOH estimators with leave-one-battery-out cross-validation on the NASA cells B0005, B0006, B0007 and B0018.
- **O2:** Design and test an interface that routes the estimated SOH only to the controller's observation.
- **O3:** Measure the change in torque split, energy and reward caused by controlled SOH errors on several driving cycles.
- **O4:** Connect the BMS output to the EMS simulation end to end.

### 1.4 Scope

**In scope:**

- three SOH estimators (Ridge+PCA, LSTM, CNN-LSTM) under LOBO, plus the b3 hybrid model under LOBO;
- a dual-motor BEV simulation that follows Wu et al. Table 1;
- an offline BMS trace;
- a rule-based health-aware policy;
- 18 sensitivity episodes.

**Out of scope:**

- real-vehicle data;
- online, on-board SOH estimation;
- pack-level balancing;
- lifetime (multi-month) simulation;
- training the DDPG-GRU-SA agent. It is implemented and unit-tested but has not been trained.

### 1.5 Contributions

- **C1 — Strict test of b3-style SOH estimation.**
  - The b3 hybrid architecture does not generalise across cells: R² is below 0 on all four held-out cells.
  - Smaller models with training-only feature scaling do much better on three cells.
  - All models fail on the cell with the most fade, B0006.
  - This shows that the within-cell split in [2] overstates real-world accuracy.
- **C2 — BMS–EMS interface with true/estimate separation.**
  - The interface passes the estimate only to the policy's observation.
  - An earlier version leaked the estimate into the reward and the constraints, and the fix and its effect are documented (§5.7).
  - The lesson: in a health-aware EMS study the reward and the constraints must be evaluated on the plant's true state, or estimation error shows up as a fake performance change.
- **C3 — Controlled sensitivity study on three cycles.**
  - SOH errors of up to 24.7 pp shift the torque split exactly as the policy rule prescribes (Δσ = 0.1 × ΔSOH).
  - Energy changes by at most 0.19 % and reward by at most 0.021 %.

---

## 2. LITERATURE AND RESEARCH GAP

### 2.1 SOH Estimation (base paper b3)

Rahman et al. [2] estimate SOH with a 1D-CNN → TCN → LSTM → additive-attention network.

- **Input features:** differential capacity (dQ/dV), differential voltage (dV/dQ) and differential current (dI/dV).
- **Preprocessing:** Savitzky–Golay smoothing (window 15, order 3), then interpolation onto a 300-point voltage grid between 2.5 and 4.2 V.
- **Reported results:** R² = 0.983, RMSE = 0.021, 0.35 M parameters and 0.63 mJ per inference.

Three things limit how far these numbers transfer:

- **The evaluation split.** The paper uses a "5-fold stratified cycle segmentation", so cycles from the same cell appear in both training and test. Neighbouring cycles of one cell are highly correlated, so this split rewards interpolation along a cell's own ageing curve rather than generalisation to a new cell.
- **Inconsistent numbers.** The RMSE is quoted as 0.021, 0.007 and 0.0061 in different places, and the list of NASA cells changes between sections (B0005–B0008 vs B0018).
- **Unrelated material.** Several tables (3, 6–8) concern EV charging-schedule optimisation rather than SOH.

We therefore treat [2] as the source of the feature pipeline and architecture, not as a performance benchmark.

### 2.2 Health-Aware EMS (base paper b1)

Wu et al. [1] propose DDPG-GRU-SA for a dual-motor BEV.

- **State:** [v, T_d, SOC, SOH_bat, SOH_M1, SOH_M2].
- **Action:** the torque-split coefficient σ_tor.
- **Reward:** r = 1 / (K₁ΔSOC + K₂ΔSOH_bat + K₃ΔSOH_M1 + K₄ΔSOH_M2 + K₅), with K = (1, 100, 1000, 1000, 0.001).
- **Ageing models:**
  - battery: Arrhenius energy throughput with Ea = 31 700 − 370.3·c and z = 0.55;
  - motors: cumulative loss ratio, SOH_mot = 1 − CLR.
- **Training and test cycles:** trained on WLTC + NEDC; tested on UDDS, HWFET, CLTC-P, FTP75 and one real-world cycle.
- **Results:** 96.9 % of dynamic programming's energy result, 96.8 % of its battery ageing result and 97.8 % of its motor ageing result.
- **The assumption we test:** the paper takes the SOH values in the state as exact.

### 2.3 Gap Addressed

[1] assumes perfect SOH, and [2] evaluates the estimator in isolation. Neither asks what the EMS does when it is given an imperfect estimate, or how the simulation must be built so that this question is answered correctly. We address:

- **G1: Separation.** The estimate must reach the controller but must not change the plant, the reward or the constraint checks.
- **G2: Timescale.** The BMS updates SOH every few cycles (hours), but the EMS acts every second.
- **G3: Error propagation.** How large is the effect of a given SOH error on torque split, energy and reward?

We do not claim that no earlier work exists on any of these points. The literature survey for this project was limited to the two base papers and standard references.

---

## 3. SYSTEM ARCHITECTURE

### 3.1 Pipeline

```
STAGE 1  NASA cells B0005, B0006, B0007, B0018
         → Savitzky–Golay (15, 3) → 300-point grid 2.5–4.2 V
         → features [dQ/dV, dV/dQ, dI/dV] per cycle
         → windows of 20 cycles: tensor (556, 20, 3, 300)

STAGE 2  Task 1 — leave-one-battery-out evaluation
         Ridge+PCA, LSTM, CNN-LSTM (seeds 42, 123) + b3 hybrid

STAGE 3  Task 2 — BMS trace
         hybrid model checkpoint (best_model.pt) → 556 SOH estimates
         → data/bms_soh_trace.npz (samples 72 000 s apart)

STAGE 4  Task 2 — EMS simulation (Wu et al. vehicle)
         Plant: battery (2-RC), 2 motors, longitudinal dynamics, ageing — TRUE SOH
         BMSHealthInterface: TRUE_PHYSICAL | BMS_ESTIMATED → policy observation only
         SOHTraceAdapter: sample-and-hold lookup in the trace
         Reward (Wu) and constraints: TRUE SOH
         Policy: σ_tor = 0.5 + 0.1·(1 − SOH_observed)

STAGE 5  Task 3 — 6 scenarios × 3 cycles = 18 episodes
```

### 3.2 Design Principles

1. **Separation.** SOH_true drives the plant, the reward and the constraints. SOH_est is used only in the policy's observation.
2. **Out-of-distribution testing.** Every Task 1 number is measured on a held-out cell.
3. **Matched conditions.**
   - Every scenario of a cycle starts from the same state: SOC 0.60, true SOH 1.00, the same cycle and the same 1 s step.
   - Only the SOH value the policy sees differs between scenarios.
4. **A deterministic policy.** The rule σ_tor = 0.5 + 0.1·(1 − SOH) removes training noise, so every difference between scenarios is caused by the SOH input. The price is that the policy's sensitivity is fixed by hand (see §6.6 and §9).

---

## 4. TASK 1: BMS SOH ESTIMATION

### 4.1 Objective

Measure how accurately SOH can be estimated on a battery that the estimator has never seen. Then decide which estimator should feed the EMS.

### 4.2 Dataset

The data are NASA PCoE ageing tests of 18650 LiCoO₂ cells (2 Ah nominal), cycled at room temperature [3]. SOH = discharge capacity / first-cycle capacity of the same cell. Each sample is a 20-cycle window labelled with the SOH of its last cycle.

| Cell | Windows | SOH at first window | SOH at last window | Minimum SOH | Discharge cut-off |
|---|---|---|---|---|---|
| B0005 | 148 | 0.995 | 0.714 | 0.693 | 2.7 V |
| B0006 | 148 | 0.962 | 0.583 | **0.567** | 2.5 V |
| B0007 | 148 | 0.995 | 0.757 | 0.741 | 2.2 V |
| B0018 | 112 | 0.933 | 0.723 | 0.723 | 2.5 V |
| **Total** | **556** | | | | |

B0006 fades the most and ends far below the other three cells. In a LOBO fold, its late-life SOH values therefore lie outside the range seen in training.

### 4.3 Preprocessing (`bms_gtr/src/features/electrochemical.py`)

1. **Smoothing.** Savitzky–Golay filter on voltage and current (window 15, order 3).
2. **Capacity.** Q = Σ I·dt / 3600.
3. **Interpolation.** Each cycle is interpolated onto `linspace(2.5, 4.2, 300)` using `interp1d(..., fill_value="extrapolate")`.
   - For cells whose discharge stops above 2.5 V (B0005 at 2.7 V), the lowest grid points are **extrapolated**, not measured.
   - The code computes a validity mask for this but does not use it (see §9.1).
4. **Features.** `np.gradient` gives dQ/dV, dV/dQ and dI/dV, stacked as 3 × 300 per cycle. dV/dQ reaches very large values (about 4.4 × 10⁴ V/Ah) where the capacity curve is flat.
5. **Windows.** 20 consecutive cycles with step 1, giving a (556, 20, 3, 300) tensor.
6. **Scaling (evaluation v2).** Each feature channel is standardised with a `StandardScaler` fitted on the training cells only. This step makes the biggest difference to the results in §4.6 (see §4.7).

### 4.4 Models (`bms_gtr/scripts/validated_evaluation_v2.py`)

| Model | Structure | Trainable parameters |
|---|---|---|
| Ridge+PCA | flatten 18 000 → StandardScaler → PCA(100) → Ridge, α ∈ {0.01, 0.1, 1, 10, 100} | ≈ 100 weights (after PCA) |
| LSTM | per-cycle flatten (900) → Linear 128 + ReLU + Dropout 0.2 → LSTM 64 → 32 → 1 (sigmoid) | **167 105** |
| CNN-LSTM | per-cycle Conv1D 3→32→64 (k = 5, BatchNorm) + adaptive pooling → LSTM 64 → 32 → 1 (sigmoid) | **46 401** |
| b3 hybrid (`src/models/hybrid_model.py`) | per-cycle CNN → TCN (dilations 1, 2, 4, 8) → LSTM 64 → additive attention → 64 → 32 → 1 | 150 465 |

The neural models were trained with Adam (lr 1e-3), batch size 64, at most 200 epochs, early stopping with patience 20, gradient clipping at 5.0, MSE loss and ReduceLROnPlateau (factor 0.5, patience 5).

For Ridge, the best α was 100 on every fold. That is the edge of the search grid, so the true optimum may be larger.

### 4.5 Evaluation Protocol

- **Leave-one-battery-out.** Four folds. Each fold trains on three cells and tests on the fourth.
- **Inner split.** Inside the three training cells, windows are split 80/20 at random for early stopping. Overlapping windows of the same cell therefore sit on both sides of this split, so validation loss is optimistic. This affects only early stopping, never the held-out test cell.
- **Scaling.** Scalers and PCA are fitted on training data only.
- **Seeds.** Seeds 42 and 123 were run. Of the planned 24 runs, 23 completed; seed 123 / B0018 / CNN-LSTM is missing.
- **Metrics.** MAE, RMSE, R² and bias (mean of prediction − truth), all on the held-out cell.

### 4.6 Results

**Fig. 1** (`../figures/fig01_task1_lobo_per_cell.png`) shows MAE and R² per held-out cell. **Fig. 2** (`../figures/fig02_task1_lobo_predictions.png`) shows the predicted curves.

**A. Per held-out cell (mean of seeds 42 and 123)**

| Test cell | Model | MAE | RMSE | R² | Bias (pp) |
|---|---|---|---|---|---|
| B0005 | Ridge+PCA | 0.024 | 0.043 | 0.79 | −0.4 |
| B0005 | LSTM | 0.031 | 0.041 | 0.81 | +0.4 |
| B0005 | CNN-LSTM | **0.022** | **0.027** | **0.92** | −1.1 |
| B0006 | Ridge+PCA | 1.42 | 3.47 | −1092 | +139.7 |
| B0006 | LSTM | **0.116** | **0.161** | **−1.36** | **+11.2** |
| B0006 | CNN-LSTM | 0.124 | 0.179 | −1.92 | +12.2 |
| B0007 | Ridge+PCA | **0.013** | **0.015** | **0.96** | +0.8 |
| B0007 | LSTM | 0.025 | 0.031 | 0.84 | +1.3 |
| B0007 | CNN-LSTM | 0.015 | 0.021 | 0.93 | −1.1 |
| B0018 | Ridge+PCA | 0.075 | 0.132 | −2.90 | −4.1 |
| B0018 | LSTM | **0.020** | **0.029** | **0.81** | −0.2 |
| B0018 | CNN-LSTM | 0.021 | 0.045 | 0.55 | −1.6 |

*The B0018 CNN-LSTM entry uses seed 42 only.*

**B. Overall (mean over runs)**

| Model | Runs | MAE | RMSE | R² | MAE without B0006 | R² without B0006 | Cells with R² < 0 |
|---|---|---|---|---|---|---|---|
| Ridge+PCA* | 6 | 0.037 | 0.063 | −0.38 | 0.037 | −0.38 | B0006, B0018 |
| LSTM | 8 | 0.048 | 0.066 | 0.28 | 0.026 | 0.82 | B0006 |
| CNN-LSTM | 7 | 0.049 | 0.071 | 0.06 | **0.019** | **0.85** | B0006 |

\* Ridge on B0006 is left out of the Ridge row. Its predictions reach 14.9 (a physically impossible SOH), giving MAE 1.42.

**C. The b3 hybrid under the same LOBO split.** This model ran in the earlier pipeline, which had no feature scaling. See **Fig. 3** (`../figures/fig03_b3_hybrid_lobo_vs_paper.png`).

| Test cell | MAE | RMSE | R² |
|---|---|---|---|
| B0005 | 0.097 | 0.125 | −0.74 |
| B0006 | 0.094 | 0.110 | −0.09 |
| B0007 | 0.062 | 0.079 | −0.04 |
| B0018 | 0.093 | 0.101 | −1.32 |
| **Mean** | **0.087** | **0.104** | **−0.55** |

In the same earlier pipeline, an ablation run under the same 4-fold LOBO split gave these mean R² values: CNN only −0.16, CNN-LSTM +0.26, CNN-TCN-LSTM −0.40, full model −0.52. Adding the TCN and attention blocks made the result worse, not better.

### 4.7 Discussion

1. **No model generalises to B0006.**
   - Both neural models track B0006 until about window 70 (SOH ≈ 0.71), which is close to the lowest SOH in the training cells (0.69, B0005).
   - Beyond that point they jump back up and over-predict by as much as 0.35–0.41 (Fig. 2).
   - This is extrapolation failure: the models have never seen the late-life feature patterns of B0006.
   - Over-estimating SOH is the unsafe direction for a BMS, because the vehicle would believe the battery is healthier than it is.
2. **Ridge fails worst.** Linear extrapolation of the PCA scores produces predictions above 14 on B0006 and R² = −2.9 on B0018.
3. **Feature scaling matters more than architecture.**
   - The same LSTM gave R² < 0 on three of four cells in the earlier unscaled pipeline (mean MAE 0.083), against R² ≈ 0.8 on three cells after scaling.
   - The raw dV/dQ channel spans several orders of magnitude, and without scaling it dominates the input.
4. **A smaller model is enough.** The 46 k-parameter CNN-LSTM is the most accurate model on B0005 and B0007 and close to best on B0018. It has about a quarter of the LSTM's parameters and about a third of the hybrid's.
5. **The b3 result does not transfer to an unseen cell.** The hybrid's R² falls from the reported 0.983 to between −1.32 and −0.04. The gap is consistent with the within-cell split used in [2].

### 4.8 Experiment Completion

- **Seed 42:** 12 of 12 runs.
- **Seed 123:** 11 of 12 runs (CNN-LSTM on B0018 is missing).
- **Total:** 23 of 24 planned runs.

The earlier plan of 5 seeds (60 runs) was not carried out. With 2 seeds, the spread between seeds is small next to the spread between cells (e.g. LSTM on B0006: MAE 0.114 and 0.118 for the two seeds). The cell-level conclusions are therefore stable, but confidence intervals are not reported.

### 4.9 Model Choice for the EMS

- **No estimator is safe on all four cells**, because all of them over-estimate B0006 by about 12 pp.
- **Among the neural models:**
  - CNN-LSTM is the most accurate on B0005 and B0007, and the smallest.
  - LSTM is better on B0018 and fails slightly less badly on B0006 (R² −1.36 vs −1.92).
- **The Task 2/3 trace came from neither of them.** It was generated earlier with the b3 hybrid checkpoint `best_model.pt` (§5.4).
  - That checkpoint was trained on a random 80/20 split of all four cells, so the trace is in-sample.
  - The trace does not represent the held-out accuracy measured here.
- **Next step (listed in §10):** regenerate the trace from the held-out LOBO predictions, e.g. CNN-LSTM with B0006 held out, so the EMS receives a realistic, out-of-sample and over-estimating SOH.

### 4.10 Key Findings

1. Under leave-one-battery-out, cross-cell SOH estimation works on three cells (MAE 0.013–0.031) and fails on the most-faded cell. On B0006 the error is about 12 pp and over-estimates SOH.
2. The b3 architecture does not reproduce its reported accuracy on an unseen cell (mean R² −0.55).
3. Training-only feature scaling matters more than model complexity.
4. Evaluation on a cell the model has not seen is essential: the within-cell split hides the B0006 failure.

---

## 5. TASK 2: BMS–EMS INTEGRATION

### 5.1 Objective

Connect the BMS output to the EMS so that the estimated SOH changes **only the controller's input**. The plant, the reward and the constraints must keep using the true SOH.

### 5.2 Vehicle and Plant (following Wu et al. Table 1)

| Item | Value |
|---|---|
| Vehicle mass | 1 635 kg |
| Drag coefficient / frontal area | 0.25 / 2.16 m² |
| Rolling resistance / wheel radius | 0.016 / 0.325 m |
| Battery pack | 72 Ah × 255.5 V ≈ 18.4 kWh, 2-RC equivalent circuit |
| Motors | two motors with efficiency maps; torque split σ_tor ∈ [0, 1] |
| Battery ageing | Arrhenius energy throughput (Ea = 31 700 − 370.3·c, z = 0.55) |
| Motor ageing | cumulative loss ratio, SOH = 1 − CLR |
| Constraints | 0.2 ≤ SOC ≤ 0.9; battery and motor SOH ≥ 0.8 |
| Reward | Wu reward, K = (1, 100, 1000, 1000, 0.001) |
| State / action | [v, T_wheel, SOC, SOH_bat, SOH_M1, SOH_M2] / σ_tor |

**Pack size caveat.** The b1 paper also quotes a battery energy of 128 kWh, which cannot be reconciled with 72 Ah × 255.5 V. The simulator uses the 72 Ah / 255.5 V / 0.0031 Ω values that Wu et al. publish in *Applied Energy* 376 (2024) 124306, and records the 128 kWh figure as a provenance caveat (`battery_model.py` docstring). All Task 3 numbers are therefore specific to this 18.4 kWh pack. A larger pack would change SOC swings, currents and losses, so we do not claim the absolute values carry over.

The paper's own driving data (Fig. 4c of [1]) was digitised for one cycle; see `ems_yash/hev-rl-project/DATASET_PROVENANCE.md`. The standard cycles are taken from public definitions.

### 5.3 Interface Design (`ems_yash/hev-rl-project/src/bms_interface/`)

```
 Health model (physics) ──SOH_true──┬──────────────► plant (battery, motors)
                                    ├──────────────► Wu reward
                                    ├──────────────► constraint checks
                                    │
 BMS trace ─► SOHTraceAdapter ─SOH_est─┐
                                       ▼
                       BMSHealthInterface (mode)
                         TRUE_PHYSICAL  → SOH_true
                         BMS_ESTIMATED  → SOH_est
                                       │
                                       ▼
                         policy observation only
```

- **`SOHSource`** selects TRUE_PHYSICAL or BMS_ESTIMATED.
- **`BMSHealthInterface`** returns the SOH the controller should see. `get_true_battery_soh()` always returns the physical value.
- **Motor SOH** always comes from the physical model, because the BMS does not estimate motors.
- **`EnergyManagementEnv._true_health()`** (added by the fix) supplies true health to the reward and to both the pre-step and post-step constraint checks. `info` reports both `battery_soh` (observed) and `true_battery_soh`.

### 5.4 The BMS Trace (`data/bms_soh_trace.npz`)

See **Fig. 4** (`../figures/fig04_bms_soh_trace.png`).

| Property | Value |
|---|---|
| Generator | `generate_bms_trace.py`, b3 hybrid checkpoint `bms_gtr/results/best_model.pt` |
| Data | all 556 windows, cells concatenated B0005 → B0006 → B0007 → B0018 |
| Time axis | `index × 20 × 3600` s, i.e. one sample every 72 000 s (20 h) |
| Error vs measured SOH | MAE 0.054, RMSE 0.066, max 0.149 |
| In-sample share | 80 % of the windows were in the checkpoint's training split (MAE 0.054 on those and 0.054 on the rest) |
| Bias per cell | B0005 +2.5 pp, B0006 +6.2 pp, B0007 +7.0 pp, B0018 +4.5 pp (over-estimates) |
| First value | 0.9533 (measured 0.9951) |

Three consequences follow for Tasks 2 and 3:

1. **The trace is not an out-of-sample estimate.** All four cells were in the checkpoint's training data.
2. **The windows overlap.** Consecutive windows are one cycle apart, but the time axis places them 20 h apart.
3. **The EMS only ever reads 0.9533.** Every simulated drive cycle is at most 1 800 s, far shorter than the 72 000 s spacing, so the controller reads only the first trace value.
   - The plant starts at true SOH 1.0, so in every BMS_EST episode the controller sees a **constant under-estimate of 4.67 pp**.
   - Positive (over-estimate) errors, which Task 1 shows are the realistic failure case, are not exercised.

### 5.5 Sample-and-Hold Adapter

`SOHTraceAdapter.get_soh_at_time(t)` returns the most recent trace value at or before t. Before the first sample it returns the first value; after the last sample it holds the last value. It scans forward from the last index, which is fast when time only increases. It uses no future information.

### 5.6 Health-Aware Policy (`src/agent/health_aware_policy.py`)

```
σ_tor = σ_base + k · (1 − SOH_observed),   σ_base = 0.5,  k = 0.1 (Tasks 2–3; class default 0.3)
```

A lower observed SOH shifts a slightly larger share of torque to motor 1. The DDPG-GRU-SA agent (actor and critic with GRU and self-attention) exists in `src/agent/` and passes its unit tests, but it has not been trained. The rule policy is therefore a stand-in: it isolates the effect of the SOH input, but its sensitivity k is chosen by hand.

### 5.7 The SOH-Leak Bug and Its Fix

**Before commit `ba9cd34`.** In BMS_ESTIMATED mode, the estimated SOH was fed into three places:

- the policy's observation (intended);
- the Wu reward (not intended);
- the safety-constraint checks (not intended).

Two artefacts followed:

1. **A fake reward gain.** The reward responds to ΔSOH, and the estimate is constant over a cycle, so the BMS episode was scored as if the battery barely aged. This produced the "+1.87 % reward" originally reported.
2. **A wrongly ended episode.** The −20 pp stress case ended at step 1, because the constraint check saw an SOH below 0.8.

**The fix.** The environment now computes the reward and both constraint checks from `_true_health()`, and only the observation uses the interface.

**After the fix,** on the UDDS matched pair:

| Metric | TRUE_PHYSICAL | BMS_ESTIMATED | Difference |
|---|---|---|---|
| Steps | 1 369 | 1 369 | 0 |
| Reward (true SOH) | 1 272 724 | 1 272 774 | +50 (+0.004 %) |
| Energy | 1.4221 kWh | 1.4216 kWh | −0.49 Wh (−0.035 %) |
| Final SOC | 0.52270 | 0.52272 | +0.00003 |
| SOH seen by the policy | 0.9997 at the end (tracks the plant) | 0.9533 (constant) | −4.65 pp on average |
| Final true SOH | 0.999713 | 0.999713 | 1.5 × 10⁻⁸ |
| Mean σ_tor | 0.50002 | 0.50467 | +0.0047 |
| Constraint violations | 0 | 0 | 0 |

The final true SOH differs only by about 10⁻⁸. That is the genuine physical effect of the slightly different torque split, not leakage.

The Task 2 folder's `experiment_output.txt` and `matched_experiment_results.csv` predate the fix and are kept only as a record.

### 5.8 Verification Run on 9 Dec 2026

Run with Python 3.14 and numpy 2.5. `np.trapz` was aliased to `np.trapezoid` at run time, because numpy 2.5 removed it; no repository code was changed.

| Check | Result |
|---|---|
| `validate_phase3b_integration.py` (interface routing: TRUE vs AI, physical SOH identical, motors physical, AI value from trace) | all PASS |
| `test_phase3a_rl_env.py` (6-D state, interface integrated, identical to baseline in TRUE mode) | PASS |
| `src/environment/test_battery_model.py`, `test_constraints.py`, `test_constraint_integration.py` | PASS |
| `src/bms_interface/test_health_interface.py` | tests 1–4 PASS; test 5 fails because it still expects BMS_ESTIMATED to raise `NotImplementedError` (the test was written before the adapter existed and is out of date) |
| `run_task3_fixed.py` re-run | all 18 episodes match the committed CSVs to within library-version noise (energy within 0.2 Wh, reward within 16 points of about 10⁶) |
| `validate_task3.py` | 5 of 5 PASS (scenario definitions, bounds, physical-SOH independence, bias application, motors physical) |
| All 31 unit-test scripts under `ems_yash/hev-rl-project/src/` | 25 pass. 4 cannot be imported as written: `test_networks`, `test_integrated_health`, `test_integrated_powertrain` and `test_motor_power` mix sibling and relative imports. 2 are out of date: `test_health_interface` test 5, and `test_rl_environment`, which still asserts the reward is 0 from before the reward was implemented. None fails on current behaviour. |
| `run_phase3b_experiment.py` (100-step TRUE vs AI) | completes; Δσ = 0.014 at k = 0.3; physical SOH difference 2.4 × 10⁻⁸. Its "[SUCCESS]" lines are printed unconditionally and are not counted as checks. |

The earlier claim of "13/13 tests passed" could not be matched to a script and is replaced by this table.

### 5.9 Key Findings

1. The separation works: physical SOH, reward and constraints are unaffected by the estimate except through the controller's action.
2. Leaking the estimate into the reward produces a spurious result of the same size as the effect being studied (+1.87 % vs a true effect of +0.004 %).
3. The current trace gives the EMS a single, constant, in-sample under-estimate. That limits what Task 3 can say (§6.9).

---

## 6. TASK 3: SOH ERROR SENSITIVITY

### 6.1 Objective and Question

How large an SOH error does it take to change the EMS's torque split, energy use and reward, and by how much?

### 6.2 Design (`ems_yash/hev-rl-project/run_task3_fixed.py`)

| Scenario | SOH seen by the policy | Error vs true SOH |
|---|---|---|
| TRUE_SOH | true physical SOH | 0 |
| BMS_EST_SOH | trace value (0.9533) | −4.65 pp |
| NEGATIVE_BIAS_1PP | trace − 0.01 | −5.65 pp |
| NEGATIVE_BIAS_3PP | trace − 0.03 | −7.65 pp |
| NEGATIVE_BIAS_5PP | trace − 0.05 | −9.65 pp |
| NEGATIVE_BIAS_20PP (stress) | trace − 0.20 | −24.65 pp |

- **Cycles:** UDDS (1 369 s, 11.99 km), HWFET (765 s, 16.51 km) and WLTC Class 3b (1 800 s, 23.27 km).
- **Initial state:** SOC 0.60 and true SOH 1.0 in every episode.
- **Policy:** k = 0.1.
- **Reward and constraints:** computed on true SOH.
- **Energy:** ΔSOC × 72 Ah × 255.5 V.

The bias scenarios are defined **relative to the BMS estimate**, so their error against the true SOH is the bias plus 4.65 pp.

### 6.3 Results

See **Fig. 5–7** (`../figures/fig05_task3_energy_vs_soh_error.png`, `fig06_task3_sigma_vs_soh_error.png`, `fig07_task3_reward_vs_soh_error.png`).

**Baselines (TRUE_SOH):**

| Cycle | Distance | Energy | Wh/km | Reward | Final true SOH |
|---|---|---|---|---|---|
| UDDS | 11.99 km | 1.4221 kWh | 118.6 | 1 272 724 | 0.999713 |
| HWFET | 16.51 km | 2.3188 kWh | 140.5 | 633 291 | 0.999707 |
| WLTC 3b | 23.27 km | 3.3344 kWh | 143.3 | 1 614 462 | 0.999471 |

**Changes versus TRUE_SOH:**

| Cycle | Scenario | Error (pp) | Δσ | ΔEnergy (Wh) | ΔEnergy (%) | ΔReward (%) |
|---|---|---|---|---|---|---|
| UDDS | BMS_EST | −4.65 | +0.0047 | −0.49 | −0.035 | +0.004 |
| UDDS | −1 pp | −5.65 | +0.0057 | −0.61 | −0.043 | +0.005 |
| UDDS | −3 pp | −7.65 | +0.0077 | −0.83 | −0.059 | +0.007 |
| UDDS | −5 pp | −9.65 | +0.0097 | −1.06 | −0.074 | +0.008 |
| UDDS | −20 pp | −24.65 | +0.0247 | −2.67 | −0.188 | +0.021 |
| HWFET | BMS_EST | −4.65 | +0.0047 | −0.05 | −0.002 | +0.001 |
| HWFET | −1 pp | −5.65 | +0.0057 | −0.06 | −0.003 | +0.002 |
| HWFET | −3 pp | −7.65 | +0.0077 | −0.11 | −0.005 | +0.003 |
| HWFET | −5 pp | −9.65 | +0.0097 | −0.14 | −0.006 | +0.003 |
| HWFET | −20 pp | −24.65 | +0.0247 | −0.32 | −0.014 | +0.007 |
| WLTC 3b | BMS_EST | −4.65 | +0.0046 | −0.33 | −0.010 | +0.003 |
| WLTC 3b | −1 pp | −5.65 | +0.0056 | −0.42 | −0.012 | +0.004 |
| WLTC 3b | −3 pp | −7.65 | +0.0076 | −0.59 | −0.018 | +0.005 |
| WLTC 3b | −5 pp | −9.65 | +0.0096 | −0.78 | −0.023 | +0.007 |
| WLTC 3b | −20 pp | −24.65 | +0.0246 | −2.33 | −0.070 | +0.018 |

### 6.4 Findings

1. **Torque split.** Δσ = 0.100 × |error| on all three cycles (fitted slope 0.1000). This is the policy rule itself, not a learned response.
2. **Energy.**
   - **Size:** at most 2.67 Wh (0.19 %), in the −24.65 pp stress case on UDDS.
   - **Per pp of error:** about −0.11 Wh on UDDS, −0.10 Wh on WLTC and −0.013 Wh on HWFET.
   - **Direction:** a lower observed SOH slightly *reduces* energy here. This implies the extra torque share on motor 1 runs at marginally better combined motor efficiency on these cycles; we did not analyse the operating points further.
   - **Cycle dependence:** the effect is largest on UDDS, the stop-and-go cycle with the most transients, and smallest on HWFET.
3. **Reward.** At most +0.021 %. The reward is now scored on true SOH, so this small change reflects the true energy and ageing outcome.
4. **Physical ageing.** Within each cycle, the final true SOH spreads by at most 1.3 × 10⁻⁷ across all six scenarios.
5. **Safety.** All 18 episodes completed with no constraint violation, including the −24.65 pp case that ended at step 1 before the fix.

### 6.5 Interpretation

With a correctly built interface and this controller, SOH errors of the size Task 1 produces have a negligible effect on one drive cycle. The reason is visible in the numbers:

- an error of 25 pp moves σ by only 0.025;
- the efficiency difference between the two motors at the operating points is small;
- ageing over one cycle is only 3–5 × 10⁻⁴ SOH, so the SOH terms of the Wu reward hardly change.

This result is **conditional**:

- it holds for a policy whose SOH sensitivity is fixed by hand at 0.1;
- it holds for single cycles, not vehicle life;
- it was tested only with under-estimates.

A trained DDPG-GRU-SA agent that learned to use SOH strongly, or a long-horizon study where SOH-dependent decisions accumulate, could be more sensitive.

### 6.6 Limitations of Task 3

- **The policy is rule-based (k = 0.1).** Its sensitivity is an input, not a finding.
- **Only under-estimates are tested.** Task 1's realistic failure mode, over-estimating B0006 by about 12 pp, is not simulated.
- **The estimate is constant within each episode,** because of the trace's time axis (§5.4).
- **Episodes are short** (at most 30 min), so lifetime ageing effects are not captured.
- **There is one initial state,** SOC 0.6 and SOH 1.0. A degraded starting battery was not tested.

---

## 7. COMBINED DISCUSSION

### 7.1 End-to-End Chain

1. NASA cells.
2. Features.
3. Task 1: LOBO accuracy on held-out cells is 1.3–3.1 % MAE, except B0006 at about 12 %.
4. Hybrid checkpoint, which produces the trace: in-sample, effectively 0.9533 for every drive cycle.
5. Interface: the estimate reaches the observation only.
6. Rule policy: Δσ = 0.1 × ΔSOH.
7. Plant: energy changes by at most 0.19 %, reward by at most 0.021 %.

### 7.2 Answer to the Research Question

For the simulated vehicle, the controller used and single drive cycles, **SOH estimation errors of up to about 25 pp do not materially change energy use or the true Wu reward**, provided the interface keeps the estimate out of the plant, the reward and the constraints. If it does not, the estimate itself manufactures a performance change of the same order as the quantity being measured (+1.87 %, against a true +0.004 %).

### 7.3 Relation to the Base Papers

- **b1.** We kept the vehicle, ageing models, reward and cycle set of [1] and removed its perfect-SOH assumption. We have not reproduced the DDPG-GRU-SA training, so its 96–98 % of dynamic programming is not re-tested here.
- **b3.** We kept the features and architecture of [2] but changed the protocol to a test on a cell the model has not seen. Under that protocol the reported accuracy does not hold. That is a finding about evaluation practice, not a failure of this project.

### 7.4 Numerical Summary

| Quantity | Value | Source |
|---|---|---|
| Best held-out MAE without B0006 | CNN-LSTM 0.019 (R² 0.85) | `metrics_by_battery.csv`, raw JSON |
| B0006 LSTM / CNN-LSTM | MAE 0.116 / 0.124; R² −1.36 / −1.92; bias +11.2 / +12.2 pp | raw JSON |
| b3 hybrid LOBO | mean MAE 0.087, R² −0.55 | `final_results.npz` |
| Trace MAE / first value | 0.054 / 0.9533 | `bms_soh_trace.npz` |
| Leak artefact (withdrawn) | +1.87 % reward | Task 2 logs, before the fix |
| Max ΔEnergy, post-fix | −2.67 Wh (−0.19 %) | `TASK3_COMPARISON_VS_TRUE.csv` |
| Max ΔReward, post-fix | +0.021 % | same |
| Δσ slope | 0.100 | same |
| Episodes completed | 18 / 18 | `TASK3_ALL_CYCLES_RESULTS.csv` |

---

## 8. CONTRIBUTIONS

**Technical:**

1. A LOBO evaluation of the b3 feature pipeline with three estimators and the b3 hybrid, with per-cell and per-seed results and saved predictions.
2. A reusable interface (`SOHSource`, `BMSHealthInterface`, `SOHTraceAdapter`) that keeps the true and estimated SOH apart.
3. The identification and fix of a leak of the estimate into the reward and constraints, with before-and-after evidence.
4. An 18-episode sensitivity matrix on three standard cycles.

**Methodological:**

1. Score the controller on the plant's true state, never on its own observation.
2. Test SOH estimators on held-out cells; report bias as well as MAE, because over-estimation is the unsafe direction.
3. Keep every reported number reproducible from raw files (`../scripts/build_verified_numbers.py`).

**Practical:**

- A BMS–EMS integration test should check what the EMS actually receives over time. Here, a time-axis mismatch reduced a 556-point trace to one constant value.

---

## 9. LIMITATIONS

### 9.1 Task 1

- **Data:** four NASA cells of one chemistry. One cell (B0006) lies outside the range of the others.
- **Seeds:** 2 instead of the planned 5, and one run is missing.
- **Inner validation split:** random, so overlapping windows of the same cell fall on both sides. Early stopping is optimistic.
- **Extrapolation:** voltage-grid points below a cell's cut-off are extrapolated, and the validity mask is unused. dV/dQ takes extreme values where the capacity curve is flat.
- **Ridge:** the chosen α sits at the edge of the search grid.
- **The b3 hybrid:** evaluated only in the earlier, unscaled pipeline.

### 9.2 Task 2

- **The trace:** generated in-sample by the hybrid model on all four cells concatenated, with a 20 h sample spacing for windows one cycle apart.
- **The policy:** rule-based. DDPG-GRU-SA is not trained.
- **Cell-to-pack mapping:** NASA cell SOH is applied directly as pack SOH.

### 9.3 Task 3

- The sensitivity is fixed by hand (k = 0.1).
- Only negative errors are tested.
- The estimate is constant within each episode.
- Single short cycles from one initial state.

### 9.4 Overall

- Everything is simulated; there is no hardware or vehicle data.
- The results support statements about this controller and these cycles, not about health-aware EMS in general.

---

## 10. FUTURE WORK

**Near term**

1. **Rebuild the trace from held-out estimates.** Use the LOBO predictions for one cell (B0006 is the hardest case), with a time axis of one window per cycle-equivalent. Then re-run Task 3 so the EMS sees a realistic, over-estimating, time-varying SOH.
2. **Add positive-bias scenarios** (+5, +12 and +20 pp), matching the B0006 failure mode.
3. **Complete the remaining seed run** and add three more seeds; report confidence intervals.
4. **Mask the extrapolated grid points** and use a grouped inner validation split.

**Medium term**

5. **Train DDPG-GRU-SA** with the fixed environment (500 episodes on WLTC + NEDC, as in [1]) and repeat Task 3 with the learned policy.
6. **Run multi-cycle or lifetime scenarios** that start from degraded SOH, so that SOH-dependent decisions accumulate.

**Long term**

7. **Train the estimator and the EMS together, with uncertainty.** For example, give the EMS a confidence interval for SOH and test the strategy on hardware-in-the-loop.

---

## 11. CONCLUSION

We connected a b3-style SOH estimator to a b1-style health-aware EMS and asked how estimation error propagates.

1. **Task 1.** Tested on a cell it had not seen, the b3 hybrid model does not reproduce its reported accuracy. Simpler, properly scaled models reach 1–3 % MAE on three cells but over-estimate the most-faded cell by about 12 pp.
2. **Task 2.** Building the interface correctly is essential. Letting the estimate into the reward and constraints produced a spurious +1.87 % result, which disappears once they use the true SOH.
3. **Task 3.** With the corrected interface and a rule-based health-aware policy, SOH errors up to 25 pp change energy by at most 0.19 % and reward by at most 0.021 % on UDDS, HWFET and WLTC.

The interface and evaluation framework are the lasting contribution. The quantitative insensitivity should be re-tested with an out-of-sample, time-varying SOH trace and a trained DDPG-GRU-SA agent before it is generalised.

---

## 12. REFERENCES

1. C. Wu, J. Peng, H. He, J. Ruan, J. Chen, C. Ma, "Health-awareness energy management strategy for battery electric vehicles based on self-attention deep reinforcement learning," *Journal of Power Sources*, vol. 623, 235463, 2024. (base paper b1)
2. T. Rahman, N. Deb, M. Moniruzzaman, H. A. Mengash, N. Md Jizat, A. A. M. Rahman, S. S. Al-Bawri, "Deep learning-based battery health prediction for enhancing electric vehicle performance," *Scientific Reports*, vol. 16, 9871, 2026. (base paper b3)
3. B. Saha, K. Goebel, "Battery Data Set," NASA Ames Prognostics Data Repository, NASA Ames Research Center, 2007.
4. T. P. Lillicrap et al., "Continuous control with deep reinforcement learning," ICLR, 2016 (DDPG).
5. S. Hochreiter, J. Schmidhuber, "Long short-term memory," *Neural Computation*, 9(8), 1997.
6. A. Savitzky, M. J. E. Golay, "Smoothing and differentiation of data by simplified least squares procedures," *Analytical Chemistry*, 36(8), 1964.

---

## 13. APPENDICES

### Appendix A — Numbers

`../data/VERIFIED_NUMBERS.md` and `../data/verified_numbers.json`, generated by `../scripts/build_verified_numbers.py`.

### Appendix B — Figures

`../figures/FIGURE_INDEX.md`, generated by `../scripts/make_figures.py`.

### Appendix C — Code Map

```
bms_gtr/
  src/features/electrochemical.py      feature extraction
  src/models/hybrid_model.py           b3 CNN-TCN-LSTM-Attention
  scripts/validated_evaluation_v2.py   Task 1 LOBO (Ridge, LSTM, CNN-LSTM)
  results/task1_bms_validation/        raw_results/*.json, metrics CSVs
ems_yash/hev-rl-project/
  src/environment/                     plant, reward, constraints, RL env
  src/bms_interface/                   SOHSource, BMSHealthInterface, SOHTraceAdapter
  src/agent/                           health-aware rule policy, DDPG-GRU-SA (untrained)
  generate_bms_trace.py                trace from best_model.pt
  run_task3_fixed.py                   Task 3 (post-fix)
results/
  task3_soh_error_sensitivity/         post-fix CSVs (source of Task 3 numbers)
  final_defense_package/               this package
```

### Appendix D — Reproduce

```
python bms_gtr/scripts/validated_evaluation_v2.py               # Task 1 (long)
cd ems_yash/hev-rl-project && python run_task3_fixed.py         # Task 3 (~5 min)
python results/final_defense_package/scripts/build_verified_numbers.py
python results/final_defense_package/scripts/make_figures.py
```

With numpy ≥ 2.4, `np.trapz` no longer exists. Run the EMS scripts as
`python -c "import numpy as np; np.trapz=np.trapezoid; import runpy; runpy.run_path('run_task3_fixed.py', run_name='__main__')"`.

### Appendix E — Abbreviations

| Abbreviation | Meaning |
|---|---|
| BMS / EMS | battery / energy management system |
| SOH / SOC | state of health / charge |
| LOBO | leave-one-battery-out |
| pp | percentage points |
| σ_tor | torque-split coefficient |
| DDPG-GRU-SA | deep deterministic policy gradient with gated recurrent unit and self-attention |
| TCN | temporal convolutional network |
