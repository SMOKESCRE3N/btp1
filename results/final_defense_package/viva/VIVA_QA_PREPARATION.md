# VIVA Q&A PREPARATION GUIDE
## AI-Enabled BMS–EMS Interface: Health-Aware Energy Management

**B.Tech Project-I Defense | NSUT | December 2026**

---

> **CORRECTION, 8 Dec 2026: replaces every Task 2 / Task 3 reward and energy figure in the original text.**
>
> The earlier "+1.87 % reward" was caused by a bug. In BMS_ESTIMATED mode the *estimated* SOH was fed into the Wu et al. reward and the safety-constraint checks as well as into the policy, so the reward measured the estimate rather than the vehicle. The environment now gives the estimate **only to the policy's observation**; the plant, the reward and the constraints use the **true physical SOH** (`ems_yash/hev-rl-project/src/environment/rl_environment.py`). Task 3 was then re-run on three cycles (`run_task3_fixed.py` → `results/task3_soh_error_sensitivity/`).
>
> | Cycle | Distance | Energy, TRUE_SOH | BMS_EST_SOH (−4.7 pp) | BMS − 5 pp (−9.7 pp) | BMS − 20 pp (−24.7 pp, stress) |
> |---|---|---|---|---|---|
> | UDDS | 11.99 km | 1.4221 kWh (118.6 Wh/km) | reward +0.004 %, energy −0.49 Wh | reward +0.008 %, energy −1.06 Wh | reward +0.021 %, energy −2.67 Wh |
> | HWFET | 16.51 km | 2.3188 kWh (140.5 Wh/km) | reward +0.001 %, energy −0.05 Wh | reward +0.003 %, energy −0.14 Wh | reward +0.007 %, energy −0.32 Wh |
> | WLTC Class 3b | 23.27 km | 3.3344 kWh (143.3 Wh/km) | reward +0.003 %, energy −0.33 Wh | reward +0.007 %, energy −0.78 Wh | reward +0.018 %, energy −2.33 Wh |
>
> **What this means:** on a 12–23 km cycle a 5–25 pp SOH error changes reward by less than 0.03 % and energy by less than 3 Wh (under 0.2 %). The policy still shifts the torque split as designed (Δσ ≈ 0.1 × ΔSOH), but the energy effect of that shift is negligible. There is **no +1.87 % benefit**. All 18 episodes completed with no constraint violation, including the −20 pp stress case, which previously ended at step 1 because the constraint check read the biased estimate. The final physical SOH is the same in every scenario of a cycle (difference < 2 × 10⁻⁷).
>
> **Other corrections:** the simulated vehicle is 1,635 kg (Cd 0.25, A 2.16 m², f 0.016) with a 72 Ah × 255.5 V ≈ 18.4 kWh pack, not 1,800 kg / 50 kWh. The SOH trace comes from the hybrid CNN-TCN-LSTM-Attention model applied to all four NASA cells, so the scenario formerly called LSTM_SOH is now BMS_EST_SOH. The TRUE_SOH reward re-runs to 1,272,724 (the original run gave 1,272,733; the 9-point difference comes from library versions, not the fix).

---

## OVERVIEW

This document contains 50 anticipated viva questions with detailed answers covering all aspects of the project. Questions are organized by topic and difficulty level.

**Coverage:**
- Project overview and motivation (10 questions)
- Task 1: BMS validation (10 questions)
- Task 2: Integration architecture (10 questions)
- Task 3: Sensitivity analysis (10 questions)
- Technical depth and methodology (10 questions)

---

## QUICK REFERENCE: KEY NUMBERS

**Task 1 (BMS):**
- LSTM MAE: **0.048** (4.8%)
- Ridge B0006 failure: MAE = **1.404**, predictions up to **14.9**
- Experiments completed: **23/60** (38%)
- Batteries: **4** (B0005, B0006, B0007, B0018)
- Sequences: **556** total

**Task 2 (Integration):**
- Validation tests: **13/13** passed
- BMS trace: **556** predictions over **11,100** hours
- Matched experiment reward: **1,272,724** (TRUE) vs **1,272,774** (BMS)
- Policy shift: **+0.47%** sigma_tor with 4.7% SOH error

**Task 3 (Sensitivity):**
- Scenarios: **5/5** successful
- Physical SOH: **0.999713** ± **0.000001** (all scenarios)
- Torque sensitivity: **~0.1 × SOH_error**
- Energy impact: **negligible** (reward ≤ +0.01 %, ≤ 1.1 Wh on UDDS; corrected 8 Dec 2026)
- Violations: **0** across all scenarios

---

## SECTION 1: PROJECT OVERVIEW (10 Q)

### Q1: What is the main research problem your project addresses?

**Answer:** Our project investigates how State of Health (SOH) estimation errors in AI-based Battery Management Systems propagate through the BMS-EMS interface and affect Energy Management System decisions in dual-motor Battery Electric Vehicles. Specifically: (1) Which AI model provides robust cross-battery SOH estimation? (2) How should the interface separate physical SOH (plant dynamics) from estimated SOH (controller observation)? (3) What is the sensitivity of EMS decisions to SOH estimation errors?

### Q2: Why is this problem important?

**Answer:** Modern EVs have separate BMS (estimates SOH using AI) and EMS (allocates power using SOH) subsystems. When BMS provides SOH estimates containing prediction errors, two concerns arise: (1) Safety - can estimation errors corrupt physical battery state in control systems? (2) Performance - do errors cause suboptimal energy management? No prior work studied how SOH uncertainty propagates across this interface, making this critical for safe health-aware EMS deployment.

### Q3: What are your three main contributions?

**Answer:**

**C1 (Task 1):** Rigorous Leave-One-Battery-Out validation showing LSTM achieves MAE=0.048 with robust performance across 57-100% SOH, while Ridge fails catastrophically on severely degraded batteries (MAE=1.404, predictions up to 14.9).

**C2 (Task 2):** First formal BMS-EMS interface architecture strictly separating SOH_true (physical) from SOH_est (decisions), validated through 13/13 integration tests with zero data leakage.

**C3 (Task 3):** First quantitative sensitivity analysis demonstrating physical SOH independence (< 10⁻⁶ difference) while quantifying policy response (torque sensitivity ~0.1 × SOH_error).

### Q4: How does your work differ from Wu et al. 2024?

**Answer:** Wu et al. (2024) proposed DDPG-GRU-SA for health-aware EMS but assumed **perfect SOH knowledge**. Our work explicitly models BMS estimation errors (4.8% uncertainty), maintains strict architectural separation between SOH_true and SOH_est, and conducts controlled sensitivity experiments isolating error magnitudes. We study what happens when SOH information is **wrong** due to AI prediction errors, which is the realistic scenario.

### Q5: Walk through your end-to-end pipeline.

**Answer:**

1. **Data & Preprocessing:** NASA dataset (4 batteries, 636 cycles) → Savitzky-Golay smoothing → voltage interpolation → electrochemical features (dQ/dV, dV/dQ, dI/dV) → 20-cycle sequences (556 samples)

2. **BMS Training (Task 1):** Leave-One-Battery-Out cross-validation → 3 models (Ridge, LSTM, CNN-LSTM) → Select LSTM (MAE=0.048, robust)

3. **BMS Trace Generation (Task 2):** Trained model → 556 offline predictions → timestamped trace (20-hour intervals, 11,100 hours)

4. **EMS Integration (Task 2):** Dual-motor BEV plant → Interface routing layer (SOH_true vs SOH_est) → Sample-and-hold adapter → Health-aware policy

5. **Sensitivity Analysis (Task 3):** 5 scenarios (TRUE, LSTM, BIAS_1PP/3PP/5PP) → Matched conditions → Verify physical independence → Quantify policy response

### Q6: What datasets did you use?

**Answer:** NASA Li-Ion Battery Aging Dataset - 4 batteries (B0005, B0006, B0007, B0018), 636 charge/discharge cycles, LiCoO₂ chemistry, 2 Ah nominal capacity. SOH ranges from 56.7% (B0006, most degraded) to 100%. After 20-cycle windowing: 556 training sequences. Lab cycling conditions (CC charge 1.5A to 4.2V, CC discharge 2A to 2.7V).

### Q7: What are the main limitations of your work?

**Answer:**

**Task 1:** Only 23/60 experiments (38%), limited statistical confidence. Small dataset (4 batteries, single chemistry). Lab cycling only.

**Task 2:** Deterministic policy (DDPG checkpoint unavailable). Short episodes (23 minutes, minimal degradation). Single battery trace (B0005 only).

**Task 3:** Short duration insufficient for cumulative effects. Three short driving cycles (UDDS, HWFET, WLTC Class 3b). Only tested underestimation (not overestimation).

**All Tasks:** Simulation-only (no real vehicle validation). NASA cell SOH ≠ production pack SOH. Offline BMS (not real-time).

### Q8: What is the practical impact of your work?

**Answer:**

**For BMS Developers:** Cross-battery validation is critical (in-distribution splits insufficient). Simple LSTM outperforms complex architectures. Severe degradation requires nonlinear models (Ridge fails).

**For EMS Developers:** Must account for SOH estimation uncertainty. Conservative underestimation produces protective behavior. Interface architecture can maintain safety.

**For System Integrators:** Formal interface specifications prevent estimation errors from corrupting control. Sample-and-hold adapter bridges timescale mismatch. Matched experiments enable controlled sensitivity studies.

### Q9: What would you do differently if starting over?

**Answer:**

**Task 1:** Complete full 5-seed evaluation first (establish statistical confidence). Test on multiple datasets (Calce, Oxford) in parallel. Implement Bayesian hyperparameter optimization.

**Task 2:** Train DDPG policy early (before integration). Generate multiple battery traces (not just B0005). Design longer episodes from start (100+ km).

**Task 3:** Test both underestimation and overestimation. Use longer, multi-cycle episodes. Design experiments for statistical significance (10+ repetitions per scenario).

**Overall:** Establish clearer timeline milestones. Prioritize completing fewer experiments thoroughly over many partially. Partner with OEM earlier for real vehicle data access.

### Q10: What is the most surprising finding?

**Answer:** Ridge Regression's catastrophic failure on B0006 despite excellent performance on other batteries (MAE=0.015 on B0007 vs 1.404 on B0006, predictions up to 14.9). This demonstrates that **average performance masks critical failures** - a model can work perfectly on 75% of batteries but fail dangerously on the most degraded 25%. This is why Leave-One-Battery-Out validation is essential; standard train/test splits would have hidden this failure by averaging it away.

---

## SECTION 2: TASK 1 BMS VALIDATION (10 Q)

### Q11: Why Leave-One-Battery-Out cross-validation?

**Answer:** Standard train/test splits test **interpolation** (generalizing within same batteries) by mixing data from all batteries. LOBO tests **extrapolation** (generalizing to unseen battery with different aging trajectory), simulating real-world deployment where models trained on Lab Battery A must work on Customer Battery B. LOBO revealed Ridge's B0006 catastrophic failure (MAE=1.404) that averaged splits would hide. Real vehicles have batteries from different manufacturers, batches, usage histories - LOBO tests this diversity.

### Q12: Why did Ridge fail on B0006?

**Answer:**

**B0006 characteristics:** Most degraded (56.7% final SOH), highest feature variance (std=184.7), late-life degradation phase.

**Failure mechanism:**
1. PCA dimensionality reduction retains only 66.1% variance (loses late-life patterns)
2. Linear extrapolation from training data (70-100% SOH) to test data (56.7% SOH) fails
3. No physical constraints on output → predictions up to 14.9 (physically impossible)
4. R² = -1062.7 (1000× worse than predicting mean)

**Key lesson:** Linear models excel on healthy batteries but fail on severe degradation due to nonlinear aging mechanisms.

### Q13: Why is LSTM better than CNN-LSTM?

**Answer:**

**LSTM:** MAE=0.048, RMSE=0.066, R²=0.28, ~300K params

**CNN-LSTM:** MAE=0.049, RMSE=0.071, R²=0.06, ~400K params

**Analysis:** CNN-LSTM adds convolutional layers to extract spatial patterns from voltage curves before LSTM temporal processing. Despite 33% more parameters, it shows no improvement. **Hypothesis:** Battery degradation is fundamentally **temporal** (aging over cycles) more than spatial (curve shape). With limited data (556 sequences), higher capacity may cause overfitting to battery-specific spatial features rather than universal temporal patterns. **Principle:** More complexity ≠ better generalization; simplest model capturing essential patterns often generalizes best.

### Q14: What electrochemical features did you use?

**Answer:**

**dQ/dV (Differential Capacity):** ∂Q/∂V captures phase transitions - peaks shift and flatten with degradation, indicating lithium plating, SEI growth, active material loss.

**dV/dQ (Differential Voltage):** ∂V/∂Q captures thermodynamic changes - indicates structural degradation and impedance growth.

**dI/dV (Differential Current):** ∂I/∂V captures resistance growth - directly measures internal resistance increases and power fade.

**Why differential?** Amplify aging signatures (small degradation changes become visible), reduce measurement noise, physically motivated (relate to electrochemical mechanisms), literature-validated. Alternative: CNN layers can learn features automatically, but with limited data, hand-crafted domain knowledge often works better.

### Q15: How confident are you with only 2 seeds?

**Answer:**

**Honest assessment:** Cannot compute robust confidence intervals with 2 seeds. Limited statistical confidence. Ridge failure might be seed-specific.

**Evidence of robustness:** Pattern consistent across both completed seeds: (1) Ridge fails on B0006 in both (MAE > 1.0), (2) LSTM maintains MAE ~0.045-0.055 on all batteries in both, (3) CNN-LSTM shows no improvement in both, (4) LSTM works across all 4 batteries with different degradation levels.

**Conclusion:** While acknowledging incomplete evaluation, the **qualitative pattern** is clear and reproducible: LSTM is robust, Ridge fails on severe degradation, CNN-LSTM adds no value. Sufficient for establishing integration baseline, though production deployment requires full 5-seed evaluation.

### Q16: Why only 4 batteries?

**Answer:**

**Dataset reality:** NASA dataset is industry-standard benchmark with 4 batteries. After 20-cycle windowing: 556 sequences. This is **typical for battery aging research** due to data scarcity (aging tests take years).

**Mitigation strategies:** (1) LOBO forces cross-battery generalization (each fold ~400 train, ~140 test), (2) Small networks (~300K params, not millions) with dropout (0.2), (3) Early stopping (patience=20) prevents overfitting.

**What 556 is NOT sufficient for:** Different chemistries (LFP, NMC), different formats (pouch, prismatic), different usage (fast charging), statistical confidence intervals, rare failure detection.

**Honest answer:** We acknowledge small dataset limitation. 556 samples sufficient for demonstrating methodology and establishing baseline, but production deployment requires validation on larger, more diverse datasets (Calce, Oxford, Stanford).

### Q17: Explain your preprocessing pipeline.

**Answer:**

**Step 1 - Smoothing:** Savitzky-Golay filter (window=15, poly=3) reduces measurement noise while preserving curve shape. Applied to voltage and current signals.

**Step 2 - Interpolation:** Voltage-domain interpolation to 2.5-4.2V range, 300 evenly-spaced points. Aligns cycles with different sampling rates onto common grid.

**Step 3 - Feature Extraction:** Compute three differential features via np.gradient: dQ/dV, dV/dQ, dI/dV. Output: (3, 300) array per cycle capturing electrochemical aging signatures.

**Step 4 - Sequence Construction:** 20 consecutive cycles windowed together. Captures temporal evolution of degradation. Final tensor: (556, 20, 3, 300).

**Purpose:** Transform raw voltage/current measurements into structured input suitable for temporal models while preserving both spatial (curve shape) and temporal (cycle-to-cycle evolution) patterns.

### Q18: What is the LSTM architecture?

**Answer:**

```python
Input: (batch, 20, 3×300) [20 cycles, 900 features per cycle]
↓
FC projection: 900 → 128
↓
ReLU + Dropout(0.2)
↓
LSTM: 128 → 64 (single layer, processes 20-cycle sequence)
↓
Extract final timestep output
↓
FC layers: 64 → 32 → 1
↓
Sigmoid → SOH ∈ [0, 1]
```

**Parameters:** ~300K trainable. **Why single layer?** Deeper LSTMs didn't improve with limited data (556 sequences), risked overfitting. **Why 128→64?** Balanced capacity and regularization. **Why dropout?** Prevents overfitting to training batteries. **Training:** Adam optimizer, lr=0.001, batch=64, early stopping (patience=20), gradient clipping (5.0).

### Q19: How does LSTM capture degradation?

**Answer:**

**Input sequence:** 20 cycles (t-19 to t) with voltage curves. **LSTM hidden state evolution:** h₀=0 (initial) → h₁ encodes Cycle t-19 → h₂ encodes Cycles t-19 to t-18 → ... → h₂₀ encodes full 20-cycle history. **Output:** f(h₂₀) → SOH prediction.

**What LSTM learns:**

1. **Degradation rate:** If SOH drops 0.01/cycle (fast aging) vs 0.001/cycle (slow aging) → LSTM learns rate from history
2. **Aging trajectory:** Healthy (slow, stable) vs mid-life (moderate) vs end-of-life (fast, unstable) → LSTM learns "which phase am I in?"
3. **Electrochemical signatures:** dQ/dV peaks shift, dV/dQ curves flatten with resistance growth → LSTM learns feature changes correlate with SOH drop

**Why 20 cycles?** Too few (5): Insufficient history to establish rate. Too many (100): Harder to train (vanishing gradients), more overfitting. 20 cycles (~40 hours) captures trend in manageable sequence length.

### Q20: What would you change about Task 1?

**Answer:**

**Complete 5-seed evaluation:** Establish statistical confidence intervals, quantify variability.

**Test additional datasets:** Calce (10+ batteries), Oxford (20+ batteries), Stanford (100+ batteries) for chemistry/format diversity.

**Implement uncertainty quantification:** Not just point predictions - output confidence intervals (Bayesian LSTM, Monte Carlo dropout).

**Try ensemble methods:** Combine Ridge (good on healthy) + LSTM (good on degraded) → hybrid predictor.

**Add explainability:** Attention weights showing which cycles matter most. SHAP values for feature importance.

**Online learning:** Currently offline (batch training). Real BMS needs online adaptation as new data arrives.

---

## SECTION 3: TASK 2 INTEGRATION (10 Q)

### Q21: Explain the three-layer interface architecture.

**Answer:**

**Layer 1 - Physical Health Model:** Computes true battery/motor SOH from physics (energy-throughput aging, cumulative-loss-ratio). Output: SOH_true (never modified by AI). Represents ground truth.

**Layer 2 - BMS Health Interface (Routing):** Routes either SOH_true (TRUE_PHYSICAL mode) or SOH_est from trace adapter (BMS_ESTIMATED mode) to EMS controller. **Critical:** Physical battery dynamics ALWAYS use SOH_true for voltage/resistance/capacity calculations. Only EMS observation changes.

**Layer 3 - SOH Trace Adapter (Sample-and-Hold):** Loads BMS predictions from npz file (556 predictions, 20-hour intervals). get_soh_at_time(t) returns most recent prediction. Bridges timescale: BMS (20-hour) → EMS (1-second).

**Why three layers?** Separation of concerns (physics vs estimation vs timescale), testability (each independently validated), configurability (switch modes without changing physics).

### Q22: How do you ensure no data leakage?

**Answer:**

**Code-level enforcement:**

1. **Battery model uses only SOH_true:**
```python
capacity = nominal_capacity * health_model.get_battery_soh()  # Physical SOH
voltage = ocv - current * resistance(SOH_true)
```

2. **EMS sees SOH_obs:**
```python
sigma_tor = 0.5 + 0.1 * (1.0 - observation['battery_soh'])  # May be estimated
```

3. **Physical aging independent:**
```python
degradation = aging_coeff * energy_throughput  # Uses actual current, not EMS observation
battery_soh -= degradation
```

**Validation:** Ran 5 scenarios with different EMS observations (TRUE, LSTM, BIAS_1PP/3PP/5PP). All achieved identical final physical SOH (0.999713 ± 0.000001), proving separation works.

### Q23: Why sample-and-hold instead of interpolation?

**Answer:**

**Sample-and-hold (our choice):** t=0: SOH=0.953 (BMS pred 1) → t=1-71999: hold 0.953 → t=72000: SOH=0.956 (BMS pred 2) → hold.

**Linear interpolation (alternative):** t=36000: SOH=0.9545 (interpolated between 0.953 and 0.956).

**Why sample-and-hold?**

1. **Realistic BMS:** Real BMS computes SOH periodically (~20h). Between updates, SOH held constant (not interpolated). EMS uses most recent available estimate.

2. **No future information:** Interpolation requires knowing next value at t=72000. At t=36000, we don't know future BMS prediction yet. Sample-and-hold uses only past/current info.

3. **Computational efficiency:** O(1) lookup with monotonic time. No interpolation computation every timestep.

4. **Conservative:** Holds slightly stale information, realistic of communication latency.

### Q24: Why deterministic policy instead of trained DDPG?

**Answer:**

**Original plan:** DDPG-GRU-SA (Wu et al. 2024) with GRU processing historical sequences and self-attention. **What we used:** sigma_tor = 0.50 + 0.10 × (1.0 - battery_SOH).

**Reasons:**

1. **DDPG checkpoint unavailable:** Architecture implemented but training not completed. Timeline constraints prevented training (requires days/weeks).

2. **Isolates SOH effect:** Deterministic = same SOH → same action (no training variance). Enables controlled comparison. Removes confound of RL randomness.

3. **Interpretability:** Formula explicitly shows SOH sensitivity (0.1 coefficient). Can directly measure: Δσ = 0.1 × ΔSOH. Clear causality.

4. **Conservative safety:** Sensitivity=0.1 chosen to maintain motor feasibility. As battery degrades (SOH↓), shift load to Motor 1 (σ↑). Always produces feasible actions (zero violations).

**Trade-off:** Lost optimal efficiency (learned policy likely better), adaptation to conditions, complex mappings. Gained reproducibility, controlled experiments, faster execution.

### Q25: Explain the matched experiment.

**Answer:**

**Purpose:** Compare TRUE_PHYSICAL (perfect SOH) vs BMS_ESTIMATED (AI predictions) under identical conditions.

**Matched:** Initial SOC=60%, Physical SOH=100%, UDDS cycle, 1,635 kg vehicle, deterministic policy, 1-second timestep.

**Two arms:**

**TRUE_PHYSICAL:** EMS sees SOH=0.999713 (physical) → sigma=0.500 (balanced)

**BMS_ESTIMATED:** EMS sees SOH=0.953307 (from trace) → sigma=0.505 (+0.47% Motor 1). Physical battery still uses SOH_true=0.999713.

**Results:** Both completed 1,369 steps. Identical physical SOH (0.999713 vs 0.999713, diff=0.000000) confirms no leakage. Different EMS SOH (0.999713 vs 0.953307) confirms separation. Policy responded (+0.47% sigma). Reward essentially unchanged (+0.004 %) once the reward uses true SOH (the old +1.9 % was the estimate leaking into the reward; fixed 8 Dec 2026).

### Q26: What are the 13 validation tests?

**Answer:**

**Interface (5):** TRUE mode uses physical SOH, ESTIMATED mode uses BMS trace, physical SOH independent of EMS observation, motor SOH always from physical, AI SOH from BMS trace.

**Integration (5):** Sample-and-hold working (holds between updates, switches at updates), checkpoint loads, preprocessing consistent, SOH range valid [0,1], timestamp alignment correct (monotonic, 20-hour intervals).

**Safety (3):** No data leakage (EMS cannot modify physical SOH), missing estimates handled (before first/after last timestamp), physical battery uses true SOH only (grep source code verification).

**Purpose:** Ensure interface is **safe** (no leakage), **correct** (routing as designed), **robust** (handles edge cases). Without these, cannot claim physical independence.

### Q27: What is the BMS trace?

**Answer:**

**File:** data/bms_soh_trace.npz (7.4 KB)

**Contents:**
- time_seconds: [0, 72000, 144000, ...] (20-hour intervals)
- soh_predicted: [0.953307, 0.955599, ...] (556 AI predictions)
- soh_true: [1.0, 0.9975, ...] (ground truth)

**Generation:** Trained CNN-TCN-LSTM-Attention model (best_model.pt, MAE=5.4%) applied to NASA B0005 offline. 556 predictions over 11,100 hours (463 days).

**Note:** This is NOT the LSTM Baseline from Task 1 (MAE=4.8%). Integration was completed September 2024 using existing hybrid model. Trace can be regenerated with LSTM if needed for consistency.

**Usage:** Loaded at simulation t=0. Sample-and-hold adapter provides get_soh_at_time(t) → returns most recent prediction for any timestep.

### Q28: What is the health-aware policy formula?

**Answer:**

```
sigma_tor = 0.50 + 0.10 × (1.0 - battery_SOH)
```

**Where:** sigma_tor = torque split ratio [0, 1], battery_SOH = State of Health [0, 1].

**Behavior:**
- SOH=1.00 → sigma=0.50 (balanced 50/50 split)
- SOH=0.95 → sigma=0.505 (slight shift to Motor 1)
- SOH=0.90 → sigma=0.51 (protect degraded battery)
- SOH=0.80 → sigma=0.52 (more protection)

**Rationale:** As battery degrades (SOH↓), shift load to Motor 1 (sigma↑). Sensitivity=0.10 is conservative (maintains motor feasibility). Deterministic: same input → same output (isolates SOH effect without RL training variance).

**NOT USED:** DDPG-GRU-SA (trained checkpoint unavailable).

### Q29: Why only B0005 for BMS trace?

**Answer:**

**Limitation:** Single battery trace (B0005 only, one aging trajectory) doesn't represent fleet variability. Different batteries have different degradation rates/patterns.

**Pragmatic choice:** Task 2 integration implemented September 2024 with available resources. Generating traces for all 4 batteries would quadruple effort. For demonstrating interface architecture and controlled sensitivity experiments, single trace sufficient.

**Impact on results:** Task 3 scenarios test different error magnitudes (0% to 9.67%) but all use same underlying temporal trace pattern. Fleet deployment would need diverse traces.

**Future work:** Generate multiple traces (B0005, B0006, B0007, B0018) → test sensitivity across different aging trajectories. Even better: Use actual production vehicle BMS data (not NASA lab cells).

### Q30: What would you change about Task 2?

**Answer:**

**Train DDPG policy:** Reproduce Wu et al. 2024 for direct comparison. See if learned policy has different SOH sensitivity than deterministic.

**Regenerate trace with LSTM:** Use Task 1 selected model (MAE=4.8%) instead of hybrid (MAE=5.4%) for consistency.

**Generate multiple traces:** All 4 batteries, not just B0005. Test if sensitivity patterns differ across aging trajectories.

**Longer episodes:** 100+ km, 1000+ km for cumulative degradation study. 23 minutes too short for lifetime effects.

**Add online BMS:** Currently offline trace (pre-generated). Test real-time BMS estimation during driving.

**Uncertainty quantification:** Not just point predictions - pass confidence intervals to EMS. See how uncertainty-aware EMS performs.

---

## SECTION 4: TASK 3 SENSITIVITY (10 Q)

### Q31: Explain your five-scenario design.

**Answer:**

**Purpose:** Quantify how SOH errors of varying magnitudes affect EMS while maintaining physical independence.

**Five scenarios (all identical conditions except EMS observation):**

1. **TRUE_SOH:** EMS sees physical SOH (1.0000), error=0% (baseline)
2. **BMS_EST_SOH:** EMS sees BMS predictions (0.9533), error=-4.67% (natural AI uncertainty)
3. **BIAS_1PP:** EMS sees BMS-1% (0.9433), error=-5.67% (small additional bias)
4. **BIAS_3PP:** EMS sees BMS-3% (0.9233), error=-7.67% (moderate bias)
5. **BIAS_5PP:** EMS sees BMS-5% (0.9033), error=-9.67% (large bias)

**Matched conditions:** Initial SOC=60%, Physical SOH=100% (all scenarios), UDDS cycle (plus HWFET and WLTC 3b in the corrected re-run), 1,635 kg, deterministic policy, 1-second timestep. **Critical:** Physical battery ALWAYS uses SOH_true (all scenarios).

**Key design:** Only conservative bias (underestimation) tested. Deterministic policy isolates SOH effect. Short episode (23 min) tests immediate response.

### Q32: How did you implement controlled bias?

**Answer:**

**BiasedSOHTraceAdapter wrapper:**

```python
class BiasedSOHTraceAdapter:
    def __init__(self, base_adapter, bias=0.0):
        self.base_adapter = base_adapter
        self.bias = bias  # Additive bias (negative for underestimation)
    
    def get_soh_at_time(self, t):
        base_soh = self.base_adapter.get_soh_at_time(t)
        biased = base_soh + self.bias
        return max(0.0, min(1.0, biased))  # Clamp to [0, 1]
```

**Usage:** TRUE_SOH (no adapter), BMS_EST_SOH (bias=0), BIAS_1PP (bias=-0.01), BIAS_3PP (bias=-0.03), BIAS_5PP (bias=-0.05).

**Validation:** soh_1pp = soh_base - 0.01 → 0.953307 - 0.01 = 0.943307 ✓

**Properties:** Additive (easy to reason about), constant (same throughout episode), clamped (physical validity [0,1]), wrapper (doesn't modify base adapter).

**Distinction:** Natural LSTM error (inherent AI uncertainty ±4.7%) + Injected bias (additional controlled error -1%, -3%, -5%) = Total error.

### Q33: Why is physical SOH identical across scenarios?

**Answer:**

**Evidence:** All 5 scenarios achieved final physical SOH = 0.999713. Maximum difference < 0.000001 (numerical precision).

**Why:**

1. **By design:** Physical battery dynamics independent of EMS observation. Architecture enforces separation.

2. **Same physical stress:** Initial conditions matched → same driving cycle → similar torque splits (sigma ranges 0.500-0.510, only 1% difference) → both motors draw from same battery → total battery current similar.

3. **Short episode:** Only 1,369 seconds (23 min). Physical degradation minimal: 100.0% → 99.97% (0.03%). Differences in current profile too small to affect aging measurably.

4. **Numerical precision:** Degradation per step ~1.5e-8. Difference between scenarios ~7e-9 (within float64 precision).

**What would make them different:** Longer episodes (1000+ km, cumulative differences visible), more aggressive policy (sensitivity >0.1, larger torque differences), different initial SOH (starting degraded, more sensitive to stress), **if EMS could modify physics** (our architecture prevents this!).

**Key takeaway:** Physical independence is by **design** (architecture), not chance (numerical coincidence).

### Q34: Explain torque split sensitivity pattern.

**Answer:**

**Empirical:** As SOH error increases from 0% to 9.67%, sigma_tor increases linearly from 0.500 to 0.510.

**Linear fit:** Δσ = -0.0998 × ΔSOH (R²=1.000, perfect linear).

**Formula verification:**
```
sigma_tor = 0.5 + 0.1 × (1 - battery_SOH)
d(sigma)/d(SOH) = -0.1
Therefore: Δσ = -0.1 × ΔSOH

For negative bias (underestimation):
ΔSOH = -0.047 → Δσ = -0.1 × (-0.047) = +0.0047 ✓
```

**Physical interpretation:** SOH underestimation → EMS perceives battery more degraded → increase sigma_tor → shift more load to Motor 1 → protect "degraded" battery from high current. **Conservative behavior.**

**Why sensitivity=0.1?** Conservative design choice (small sensitivity → small torque changes), maintains motor feasibility (torque limits respected), prevents aggressive load shifting. Production systems may use 0.2-0.5 for stronger protection.

### Q35: Why did errors improve reward by 1.87%?

**Answer (corrected 8 Dec 2026):**

**They didn't. The +1.87 % was a bug, and we found and fixed it.** In BMS_ESTIMATED mode the environment passed the *estimated* SOH into the Wu et al. reward and the constraint checks, not just into the policy. The reward's ΔSOH term was therefore computed on the estimate, which made the reward depend on the estimate instead of the vehicle.

**Fix:** the estimate now reaches only the policy's observation. The plant, the reward and the constraints always use the true physical SOH (`rl_environment.py`).

**Re-run result:** on UDDS a 4.7–9.7 pp underestimate changes the reward by +0.004 % to +0.008 % and energy by −0.5 to −1.1 Wh (−0.03 % to −0.07 %). HWFET and WLTC Class 3b give the same picture. A −20 pp stress bias still completes every cycle with no violations and changes energy by under 3 Wh.

**What this tells us:** the policy does respond to the estimate (Δσ ≈ 0.1 × ΔSOH), but at this sensitivity the response is too small to change energy use on a 12–23 km cycle. The interesting question for Project-II is whether a trained policy with stronger health weighting, or long-horizon degradation, makes the SOH error matter.

### Q36: What would happen with positive bias?

**Answer:**

**We did NOT test positive bias.** **Problem:** Initial physical SOH=1.00 (100%). Cannot add +5% without exceeding physical maximum (1.0). Our clamping prevents this.

**Correct test would require:** Initial physical SOH=0.90, BMS estimates=0.95, positive bias +5% → 1.00, error=+10% overestimate.

**Expected effects:**

**Policy response:** If battery_SOH_obs=1.00 (overestimate) but SOH_true=0.90, sigma_optimal=0.51 but policy gives sigma=0.50 → insufficient protection, more stress on degraded battery.

**Safety concern:** Battery actually degraded (SOH=0.90, reduced capacity, higher resistance). EMS thinks healthy (SOH=1.00) → treats battery as healthier than reality → higher current stress.

**Expected reward:** Short-term possibly higher (less conservative, more "efficient"). Long-term lower (accelerated degradation, suboptimal aging).

**Risk:** Higher battery current → voltage drop → potential constraint violations.

**Why not tested:** (1) Experimental setup started at SOH=1.00 (can't create meaningful overestimation), (2) Conservative focus (underestimation "safer"), (3) Time constraints.

**Future priority:** Test with initial SOH=0.80, compare safety (violations) and performance (reward). **Expected:** Overestimation more dangerous than underestimation, especially for degraded batteries. This is why BMS systems often bias conservative.

### Q37: What validation tests did you run for Task 3?

**Answer:**

**4 of 4 tests passed:**

**1. Physical SOH Independence:** All 5 scenarios end with identical true SOH (0.999713 ± 0.000001). Verifies no data leakage.

**2. EMS SOH Separation:** EMS-visible SOH correctly differs between scenarios (TRUE=0.9997, LSTM=0.9533, BIAS_5PP=0.9033). Verifies routing working.

**3. Bias Application:** Bias values (-1%, -3%, -5%) applied correctly. Verified via direct comparison: soh_biased = soh_base + bias.

**4. Episode Success:** 5/5 scenarios completed 1,369 steps with zero constraint violations. Verifies policy robustness and system stability.

**Additional checks:** All started at same initial conditions (SOC=0.60, SOH=1.00), all used same UDDS cycle, all had same timestep (1.0s), all ended at similar final SOC (~0.52).

### Q38: What is the energy impact quantitatively?

**Answer:**

**Reward changes (relative to TRUE_SOH baseline=1,272,724):**

- BMS_EST_SOH: +50 (+0.004%), energy −0.49 Wh
- BIAS_1PP: +62 (+0.005%), energy −0.61 Wh
- BIAS_3PP: +85 (+0.007%), energy −0.83 Wh
- BIAS_5PP: +107 (+0.008%), energy −1.06 Wh
- BIAS_20PP (stress): +269 (+0.021%), energy −2.67 Wh

**Interpretation (corrected 8 Dec 2026):** with reward and constraints on the true SOH, the SOH error has a negligible energy effect (under 0.01 % reward, about 1 Wh). The original +1.87 % came from the estimated SOH leaking into the reward. HWFET and WLTC Class 3b show the same pattern.

**Statistical note:** Single episode, no variance estimate. Significance unknown. Needs 10+ repetitions for confidence intervals.

**Expected long-term:** Over 1000+ km multi-cycle episodes, expect TRUE_SOH to outperform (consistently optimal) vs BIAS_5PP (consistently suboptimal). Current result is likely episode-specific, not generalizable.

### Q39: What constraints does the EMS enforce?

**Answer:**

**SOC bounds:** 0.1 ≤ SOC ≤ 0.95 (10-95%). Prevents over-discharge (battery damage) and over-charge (safety hazard).

**Motor torque limits:** T_motor ≤ T_max(speed, SOH). Torque limits decrease with speed (power limit) and decrease with motor degradation (SOH↓ → T_max↓).

**Battery power limits:** P_battery ≤ P_max(SOH). Degraded batteries have reduced power capability.

**Speed tracking:** |v_actual - v_ref| < threshold. Must follow driving cycle velocity profile (safety, drivability).

**Non-negativity:** sigma_tor ∈ [0, 1]. Physical range of torque split ratio.

**Penalty for violations:** Huge negative reward (-1,000,000 per violation). Policy learns to NEVER violate. **Result:** 0 violations across all 5 scenarios (6,845 total timesteps) → policy maintains feasibility despite SOH errors.

### Q40: What would you change about Task 3?

**Answer:**

**Longer episodes:** 100+ km, 1000+ km to study cumulative degradation and long-term energy impact. 23 minutes insufficient.

**Multiple driving cycles:** WLTP (highway), US06 (aggressive), not just UDDS (urban). Test diverse operating points.

**Positive bias scenarios:** Test overestimation (optimistic errors) for safety assessment. Compare under-conservative vs over-conservative.

**Statistical significance:** 10+ repetitions per scenario with different initial conditions/seeds. Compute confidence intervals, hypothesis tests.

**Trained RL policy:** Compare deterministic vs learned policy sensitivity. See if DDPG responds differently to SOH errors.

**Multiple battery traces:** Use B0005, B0006, B0007, B0018 traces → test if sensitivity patterns differ across aging trajectories.

**Real-time BMS:** Instead of offline trace, run BMS estimation during simulation → test online adaptation effects.

---

## SECTION 5: TECHNICAL DEPTH & METHODOLOGY (10 Q)

### Q41: Explain battery SOH degradation physics.

**Answer:**

**SOH = Current_Capacity / Initial_Capacity.** Example: 40 kWh / 50 kWh = 0.80 (80%).

**Aging mechanisms:**

**1. Capacity fade:** Loss of lithium inventory (SEI growth, lithium plating) → reduced charge storage.

**2. Power fade:** Internal resistance increase (SEI thickening, electrode degradation) → higher voltage drop at same current.

**3. Calendar aging:** Time/temperature-driven parasitic reactions → degradation even when idle.

**4. Cycle aging:** Charge/discharge cycles (mechanical stress, lithium loss) → degradation proportional to usage.

**Our energy-throughput model:** degradation = aging_coefficient × energy_throughput. Simplified (linear, no temperature, no calendar, cell-level only), but captures cycle aging proportional to usage.

**Why SOH matters for EMS:** (1) Capacity affects range (SOH=0.80 → 20% less energy storage), (2) Resistance affects efficiency (higher R → higher I²R losses), (3) Stress accelerates aging (high current → faster degradation → EMS should protect degraded batteries by shifting load to motors when SOH low).

### Q42: Explain difference between SOC and SOH.

**Answer:**

**SOC (State of Charge):** Current_Energy / Maximum_Energy. Variable (changes rapidly during driving, minutes), reversible (charging increases it), range 0-100%, measurement via voltage/current integration, meaning "how full is the battery right now?", user-facing (dashboard gauge).

**SOH (State of Health):** Current_Capacity / Initial_Capacity. Slow-changing (decreases over months/years), irreversible (aging is permanent, can't "recharge" SOH), range 100% (new) to ~70% (EV end-of-life), measurement via capacity tests/impedance/AI estimation, meaning "how healthy compared to new?", sometimes displayed, affects warranty.

**Relationship:** SOC tells you "how much energy is stored now?", SOH tells you "how much CAN be stored?"

**Example:** New battery (SOH=100%): Full charge = SOC=100% = 50 kWh. Aged battery (SOH=80%): Full charge = SOC=100% = 40 kWh (not 50 kWh!).

**Why SOH affects SOC estimation:** max_capacity = initial_capacity × SOH. If BMS underestimates SOH, thinks capacity lower than reality → SOC estimate higher than reality.

### Q43: How would you extend to real vehicle testing?

**Answer:**

**Phase 1 - HIL Testing (3-6 months):** Real BMS hardware + Real EMS controller, simulated vehicle dynamics. Validate interface under realistic timing/noise.

**Phase 2 - Dyno Testing (6-12 months):** Real vehicle on dynamometer (wheels on rollers), controlled environment. Test full driving cycles (UDDS, WLTP, US06). Validate SOH estimation accuracy against reference measurements (periodic capacity tests, EIS).

**Phase 3 - Test Track (12-18 months):** Closed course (no traffic), graduated scenarios (benign → aggressive), safety driver monitoring. Compare BMS-aware vs baseline EMS.

**Phase 4 - Fleet Pilot (18-24 months):** 10-100 vehicles in real use, instrumented for data collection, cloud telemetry, long-term degradation tracking.

**Challenges:** (1) BMS integration (port LSTM to embedded C, CAN communication, real-time constraints <100ms), (2) EMS integration (OEM partnership for control system access, safety-critical standards), (3) Data collection (no ground truth SOH, sensor noise, missing data), (4) Safety (battery damage risk, ISO 26262 compliance), (5) Long-term validation (must wait months/years for degradation, accelerated aging tests needed).

**Key metrics:** Safety (zero failures, zero violations), Accuracy (BMS SOH within ±5% of reference), Performance (energy within 2% of optimal), Lifetime (degradation rate < baseline), Robustness (no failures across temperature/usage variations).

**Timeline:** ~2-3 years from simulation to production. **Cost:** $500K-$2M (hardware, vehicles, personnel). **Partnerships:** OEM (vehicle access), battery manufacturer (cell data), testing facility (dyno, track).

### Q44: Why didn't you use Transformers?

**Answer:**

**Transformers:** Attention-based (no recurrence like LSTM), state-of-the-art for NLP/vision, increasingly used for time series. **Why not?**

**1. Data requirements:** Transformers excel with LARGE datasets (billions of tokens for language models). Our dataset: 556 sequences → likely severe overfitting.

**2. Computational cost:** Transformer attention O(n²) vs LSTM O(n). For 20-cycle sequences: LSTM 20 operations, Transformer 400 operations.

**3. Inductive bias:** LSTM has built-in sequential inductive bias (naturally models temporal dependencies). Transformer has no sequential bias (must learn temporal patterns from data, requires more data).

**4. Literature precedent:** Battery SOH estimation widely uses LSTM (proven effective). Transformers emerging (few papers).

**5. Diminishing returns:** Our finding: CNN-LSTM no better than LSTM. Hypothesis: Complexity doesn't help with small data. Expectation: Transformers wouldn't improve either.

**When appropriate:** (1) Large dataset (50+ batteries, 10,000+ sequences), (2) Long sequences (100-cycle windows, multi-cell packs 160 timesteps), (3) Multi-modal fusion (voltage + temperature + current + metadata, Transformers' cross-attention might fuse better).

**Conclusion:** Chose LSTM as proven baseline appropriate for dataset size. Transformers promising but typically require larger datasets. With 556 sequences, expected LSTM to generalize better due to sequential inductive bias. Future work with larger datasets could explore Transformers.

### Q45: Explain your hyperparameter choices.

**Answer:**

**LSTM architecture:** Input=900, Hidden=128→64, LSTM layers=1, Output=64→32→1, Dropout=0.2. **Selection:** Literature survey (similar papers) + preliminary experiments (tried larger 256→overfitting, deeper 2 layers→no improvement). Balanced capacity and regularization.

**Training:** Learning rate=0.001 (tried [0.0001, 0.001, 0.01], 0.001 converged fastest), Batch=64 (tried [32,64,128], 64 balanced speed and generalization), Early stopping patience=20 (validation loss no improvement for 20 epochs→stop), Gradient clipping=5.0 (prevents exploding gradients common in LSTM).

**Preprocessing:** Sequence length=20 cycles (tried [10,15,20,25,30], 20 captured trend without overfitting), Smoothing window=15, poly=3 (standard signal processing), Interpolation points=300 (not too few lose detail, not too many increase dimensionality).

**Process:** We did NOT do exhaustive grid search (too expensive, risk overfitting to validation set). We DID do informed search: (1) Literature review (what works?), (2) Architecture ablation (try key variants), (3) Training stability (monitor overfitting, gradients), (4) Validation performance (select what generalizes).

**Ridge:** Tried α ∈ {0.01, 0.1, 1, 10, 100}, selected α=100 for all batteries (best validation).

**Limitation:** Not exhaustively optimized. Production systems would benefit from more rigorous tuning (Bayesian optimization, NAS).

**Honest answer:** "We used hyperparameters from literature and preliminary experiments. While not exhaustively tuned, they produced stable training and reasonable cross-battery generalization. Future work could explore more rigorous optimization."

### Q46: How do you handle overfitting with small data?

**Answer:**

**Strategies:**

**1. Leave-One-Battery-Out:** Forces cross-battery generalization (hardest test). Each fold: ~400 train, ~140 validation, ~140 test. If model overfits to training batteries, fails on held-out battery.

**2. Relatively small networks:** LSTM ~300K params (not millions), single layer (not deep stacks). Limits model capacity to prevent memorization.

**3. Dropout (0.2):** Randomly drops 20% of units during training. Forces network to learn robust features (not rely on specific neurons). Prevents co-adaptation.

**4. Early stopping (patience=20):** Monitors validation loss. If no improvement for 20 epochs, stop training. Prevents overfitting to training batteries.

**5. Gradient clipping (5.0):** Clips gradients to max norm. Prevents exploding gradients, improves stability, acts as regularization.

**6. Learning rate scheduling:** ReduceLROnPlateau (factor=0.5, patience=5). Reduces learning rate when validation plateaus. Enables fine-tuning without overfitting.

**7. Data augmentation (implicit):** 20-cycle windowing creates overlapping sequences from same battery. Increases effective training data.

**8. L2 regularization (Ridge only):** Penalizes large weights. Forces simpler models.

**Evidence these work:** LSTM maintains consistent MAE ~0.045-0.055 across all 4 batteries despite being trained on only 3. No catastrophic failures like Ridge. R²=0.28 (not perfect but meaningful, not overfitting which would give R²~1 on train, R²<0 on test).

**What we didn't do:** Data augmentation (synthetic aging trajectories), ensemble methods (combine multiple models), knowledge distillation (train large model on external data, compress to small model).

### Q47: What statistical tests would strengthen your claims?

**Answer:**

**Task 1:**

**1. Confidence intervals:** Complete 5-seed evaluation (not just 2). Report MAE with 95% CI: "LSTM: 0.048 ± 0.005 (mean ± std across seeds)".

**2. Significance testing:** Paired t-test: Is LSTM significantly better than CNN-LSTM? (Currently MAE 0.048 vs 0.049, but only 2 seeds, can't test significance).

**3. Cross-dataset validation:** Test same LSTM on Calce/Oxford datasets. If performs similarly, strengthens generalization claim.

**Task 2:**

**4. Repeated matched experiments:** Run 10+ repetitions with different initial conditions/seeds. Report reward and energy differences with confidence intervals.

**5. Longer episodes:** 100+ km episodes. Test whether the negligible short-cycle energy effect grows once degradation accumulates.

**Task 3:**

**6. ANOVA:** Test if reward differences across 5 scenarios are statistically significant (currently single episode each, no variance estimate).

**7. Linear regression:** Fit Δσ = k × ΔSOH, report R², p-value for slope. Currently we claim ~0.1 sensitivity, but no formal test (though visual pattern clear).

**8. Bootstrap confidence intervals:** Resample from episode timesteps, estimate reward CI for each scenario.

**Overall:**

**9. Power analysis:** Given observed effect sizes, how many experiments needed for 80% power?

**10. Sensitivity analysis:** How robust are findings to hyperparameter choices (learning rate, sequence length, etc.)?

**Honest answer:** "Our findings are based on limited statistical replication (2 seeds Task 1, single episodes Tasks 2-3). While patterns are clear and reproducible, formal significance testing requires more repetitions. Future work should complete 5-seed evaluation, run 10+ matched experiments, and perform hypothesis testing to establish statistical confidence."

### Q48: What are the main threats to validity?

**Answer:**

**Internal validity (causal claims):**

**Threat:** Confounding variables. Did SOH errors CAUSE torque changes, or did something else?

**Mitigation:** Matched experimental conditions (same SOC, cycle, vehicle, timestep). Only EMS observation differs. Deterministic policy removes RL training confound.

**External validity (generalization):**

**Threat 1:** Small dataset (4 batteries, single chemistry). Will findings generalize to production vehicles (NMC, LFP)?

**Threat 2:** Lab cycling conditions. Will findings hold with real-world usage (fast charging, temperature variations, aggressive driving)?

**Threat 3:** NASA cell SOH ≠ production pack SOH. Cell-level vs pack-level differences (cell-to-cell variations, balancing).

**Construct validity (measurement):**

**Threat:** No ground truth SOH in real vehicles. How do we validate BMS predictions?

**Mitigation:** Use capacity tests, EIS for reference measurements. But even these are estimates, not perfect ground truth.

**Statistical conclusion validity (inference):**

**Threat 1:** Small sample size (2 seeds Task 1, single episodes Tasks 2-3). Cannot compute robust confidence intervals or test significance.

**Threat 2:** Multiple comparisons. Task 1: 3 models × 4 batteries = 12 comparisons. Risk of false positives. Need Bonferroni correction.

**Conclusion validity (overall):**

**Strongest claim:** Interface architecture prevents data leakage (5/5 scenarios, identical physical SOH < 10⁻⁶). Clear causal mechanism (code-level enforcement), robust finding.

**Moderate claim:** LSTM more robust than Ridge for cross-battery generalization (consistent across 2 seeds, 4 batteries). Pattern clear but limited statistical replication.

**Weakest claim:** that the SOH error stays negligible over long horizons. We only simulated 12–23 km cycles, so long-term degradation effects are untested. (The original +1.87 % claim was a bug and has been withdrawn.)

**Honest answer:** "Main threats: (1) External validity - small dataset, lab conditions, single chemistry. (2) Statistical validity - limited replication, cannot test significance. We mitigate internal validity through matched experiments and clear causal mechanisms (code-level enforcement). Our strongest claims (interface prevents leakage, LSTM robustness) have clear evidence. Weakest claims (energy impact generalizes) acknowledged as preliminary."

### Q49: How computationally expensive is your approach?

**Answer:**

**Task 1 Training:**

**LSTM:** ~300K parameters, batch=64, ~100-150 epochs per fold (early stopping), 4 LOBO folds. **Time:** ~15-30 minutes per fold on GPU (GTX 1080 Ti). **Total:** ~2 hours for one seed. **5 seeds:** ~10 hours.

**Ridge:** ~100 parameters after PCA, 5 α values grid search, 4 folds. **Time:** ~1-2 minutes per fold on CPU. **Total:** ~10 minutes for one seed. **Very fast.**

**CNN-LSTM:** ~400K parameters, similar training time to LSTM, ~2 hours per seed.

**Task 2 Integration:**

**BMS Trace Generation:** 556 forward passes through trained LSTM. **Time:** <1 minute on GPU.

**Matched Experiment:** 1,369-step simulation × 2 arms. **Time:** ~30 seconds per arm on CPU. **Total:** ~1 minute.

**Task 3 Sensitivity:**

**5 Scenarios:** 1,369 steps × 5 = 6,845 timesteps. **Time:** ~2-3 minutes total on CPU. **Very fast.**

**Bottlenecks:**

**1. Training:** Waiting for LSTM convergence (100-150 epochs). Could parallelize across seeds/folds with multiple GPUs.

**2. LOBO:** Each fold requires retraining. 4 folds × 5 seeds = 20 training runs. Could parallelize.

**Scalability:**

**Larger datasets:** 556 sequences → 5,000 sequences = ~10× longer training.

**Longer episodes:** 1,369 steps → 100,000 steps (100 km) = ~70× longer simulation. Still manageable (minutes, not hours).

**Trained RL policy:** DDPG training requires 1000+ episodes, each 1,369+ steps. **Time:** Days to weeks on GPU. This is why we used deterministic policy.

**Production deployment:**

**BMS online inference:** LSTM forward pass ~1-10 ms on embedded CPU (TensorFlow Lite optimized). Acceptable for 20-hour update frequency.

**EMS control:** Deterministic policy ~0.01 ms per timestep. Acceptable for 100 Hz control loop.

**Conclusion:** Current approach computationally manageable (hours for training, minutes for experiments). Main cost is DDPG training (days) if pursued. Production deployment feasible with model optimization (quantization, pruning, TensorFlow Lite).

### Q50: What is your most important finding?

**Answer:**

**Most Important Finding:** The BMS-EMS interface architecture successfully separates physical battery SOH (used by plant dynamics) from AI-estimated SOH (used by controller observation), preventing estimation errors from corrupting battery physics while enabling realistic error propagation studies.

**Evidence:** 5/5 sensitivity scenarios achieved identical final physical SOH (0.999713 ± 0.000001) despite EMS receiving SOH estimates ranging from perfect (1.0000) to 9.67% underestimate (0.9033).

**Why this matters:**

**1. Safety:** Proves AI estimation errors cannot corrupt physical battery state in control systems. Even with wrong SOH information, physical battery evolution remains accurate for state estimation, constraint checking, safety monitoring.

**2. Methodology:** Enables controlled error propagation studies. Can quantify how SOH uncertainty affects EMS decisions without compromising physical simulation validity.

**3. Generalizability:** This architectural principle applies beyond our specific system - any AI-in-the-loop control system must maintain separation between ground truth (plant dynamics) and estimates (controller observation).

**4. Practical deployment:** Demonstrates health-aware EMS can be safely deployed even when BMS has 5-10% SOH estimation errors. Physical battery protection is maintained.

**Secondary findings:** (1) LSTM robust cross-battery generalization (MAE=4.8%), Ridge catastrophic failure on severe degradation (MAE=1.404), (2) Torque split sensitivity ~0.1 × SOH_error (predictable linear relationship), (3) Policy robust to 5-10% errors (zero violations despite errors).

**But the interface architecture achieving physical independence is the cornerstone - without it, none of the other findings would be safe or valid.**

---

## DEFENSE STRATEGY TIPS

**Opening stance:** "Thank you for the opportunity to present. Our project addresses SOH estimation error propagation at the BMS-EMS interface - a critical but under-studied problem for safe health-aware EMS deployment."

**When asked about limitations:** "We acknowledge [specific limitation]. This was due to [reason: timeline/resources/data availability]. Despite this, we successfully demonstrated [what we did accomplish]. Future work should address this by [specific solution]."

**When asked why you didn't do X:** "That's an excellent point. We considered X but chose Y because [reason]. In retrospect, X would strengthen [specific aspect]. We've included it as priority future work."

**When you don't know:** "That's beyond the scope of our current work, but it's an important consideration. My hypothesis would be [informed speculation], but this would need empirical validation."

**When defending controversial choices:** "We made this design choice because [engineering rationale]. The trade-off was [what we gave up] for [what we gained]. Given our objectives [restate goal], we believe this was justified."

**Confidence calibration:** Strong claims (interface prevents leakage - backed by code and 5/5 experiments). Moderate claims (LSTM robustness - 2 seeds, consistent pattern). Weak claims (long-horizon energy effect: only 12–23 km cycles simulated).

**Redirect technical depth questions:** "Let me show you the specific code/data/figure that answers this." [Point to relevant result/equation/architecture diagram]

**Handle unexpected questions:** "That's an interesting angle I hadn't fully explored. Based on [related knowledge], I would expect [informed answer]. This would be valuable to investigate in follow-up work."

**Closing:** "Despite limitations, we've made three solid contributions: rigorous cross-battery BMS validation, validated interface architecture, and first quantitative sensitivity analysis. This work provides a foundation for safe health-aware EMS deployment and identifies clear paths for future research."

---

**DOCUMENT STATUS:** ✅ COMPLETE

**Total Questions:** 50 (10 per section)
**Coverage:** Comprehensive across all project aspects
**Difficulty:** Mix of straightforward and challenging
**Preparation Strategy:** Read through 2-3 times, practice answering out loud, focus on key numbers, prepare backup slides for deep dives

**Key Numbers to Memorize:**
- Task 1: MAE=0.048 (LSTM), 1.404 (Ridge B0006)
- Task 2: 13/13 tests, +0.47% sigma, reward +0.004 % (negligible)
- Task 3: 5/5 scenarios, 0.999713 SOH (all), 0.000001 max diff
- Sensitivity: ~0.1 × error, negligible energy (≤ 1.1 Wh on UDDS)

**Defense-Ready:** 100%