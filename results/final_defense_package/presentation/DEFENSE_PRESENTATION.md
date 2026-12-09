# AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV

## DEFENSE PRESENTATION (slide content + speaker notes)

**Revised:** 9 Dec 2026, after the SOH-leak fix. All numbers come from `../data/VERIFIED_NUMBERS.md`. All figures are in `../figures/`.
**Length:** 18 slides plus 5 backup slides, about 20 minutes.

---

## SLIDE 1: TITLE

### Visual Content

- **Title:** AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle
- **Subtitle:** How SOH estimation error propagates from the BMS to the EMS
- **Authors and institution:** Gitank Rana (BMS) · Yash (EMS) · NSUT B.Tech Project-I · December 2026
- **Base papers:** Wu et al., *J. Power Sources* 623 (2024) [b1] · Rahman et al., *Sci. Rep.* 16:9871 (2026) [b3]

### Speaker Notes

We connect an AI battery-health estimator to a health-aware energy manager and measure what its errors do.

---

## SLIDE 2: MOTIVATION AND PROBLEM

### Visual Content

- A health-aware EMS (b1) uses battery and motor SOH in its state and reward.
- b1 assumes that SOH is known exactly. In a real vehicle it comes from a BMS estimator, as in b3, which has errors.
- **Research question:** When the EMS receives an estimated SOH instead of the true one, how much do its decisions and their outcomes change?

### Speaker Notes

Two literatures meet here. The EMS papers assume perfect SOH, and the SOH papers evaluate the estimator alone. Nobody in our two base papers looks at the connection between them.

---

## SLIDE 3: GAPS AND CONTRIBUTIONS

### Visual Content

| Gap | What we did |
|---|---|
| b3 accuracy measured with a within-cell split | Re-tested its features and model on held-out cells (LOBO) |
| b1 assumes perfect SOH | Built an interface that feeds the estimate to the policy only |
| No measured error propagation | 18 controlled episodes, 3 cycles, errors up to −24.7 pp |

**Contributions:**

- **C1:** strict LOBO evaluation; the b3 model does not transfer.
- **C2:** an interface with true/estimate separation, plus a documented leak and its fix.
- **C3:** a sensitivity matrix showing energy changes of at most 0.19 %.

### Speaker Notes

Each task tests an assumption one of the base papers makes.

---

## SLIDE 4: SYSTEM ARCHITECTURE

### Visual Content

```
NASA cells → features (dQ/dV, dV/dQ, dI/dV) → SOH estimator ─► trace (.npz)
                                                                 │
                         SOHTraceAdapter (sample-and-hold) ◄─────┘
                                   │ SOH_est
                         BMSHealthInterface ──► policy observation only
Health model ── SOH_true ─────────────────────► plant · Wu reward · constraints
```

### Speaker Notes

The key rule: the estimate reaches only what the controller *sees*. The vehicle, the reward and the safety checks all use the true SOH.

---

## SLIDE 5: TASK 1 — SETUP

### Visual Content

- **Data:** 4 NASA cells, 556 windows of 20 cycles. B0006 fades to SOH 0.57; the others stay at or above 0.69.
- **Features:** b3 pipeline. Savitzky–Golay (15, 3), 300 points over 2.5–4.2 V, then dQ/dV, dV/dQ, dI/dV.
- **Models:**

| Model | Parameters |
|---|---|
| Ridge+PCA | PCA 100 |
| LSTM | 167 k |
| CNN-LSTM | 46 k |
| b3 hybrid | 150 k |

- **Protocol:** leave-one-battery-out (train on 3 cells, test on the 4th), seeds 42 and 123, 23 of 24 runs complete.

### Speaker Notes

LOBO answers the deployment question: how good is the estimate on a battery the model has never seen?

---

## SLIDE 6: TASK 1 — RESULTS

### Visual Content

**Figure:** `fig01_task1_lobo_per_cell.png`

| Held-out cell | LSTM MAE / R² | CNN-LSTM MAE / R² |
|---|---|---|
| B0005 | 0.031 / 0.81 | **0.022 / 0.92** |
| B0006 | **0.116 / −1.36** | 0.124 / −1.92 |
| B0007 | 0.025 / 0.84 | **0.015 / 0.93** |
| B0018 | **0.020 / 0.81** | 0.021 / 0.55 |

- Without B0006: CNN-LSTM MAE 0.019 (R² 0.85); LSTM MAE 0.026 (R² 0.82).
- Ridge on B0006: predictions up to 14.9.

### Speaker Notes

On three cells the error is 1–3 %. On B0006 every model fails.

---

## SLIDE 7: TASK 1 — THE B0006 FAILURE

### Visual Content

**Figure:** `fig02_task1_lobo_predictions.png`

- **Where it breaks:** the models track B0006 until SOH ≈ 0.71, then jump back up to about 0.9.
- **Size:** bias +11 to +12 pp; the largest single error is 0.41.
- **Why:** B0006's late life lies below anything in the training cells, so the models have to extrapolate.
- **Why it matters:** the model *over-estimates* SOH, which is the unsafe direction for a BMS.

### Speaker Notes

This is the most important Task 1 result. An honest evaluation shows where the estimator cannot be trusted.

---

## SLIDE 8: TASK 1 — THE b3 MODEL UNDER LOBO

### Visual Content

**Figure:** `fig03_b3_hybrid_lobo_vs_paper.png`

| Held-out cell | B0005 | B0006 | B0007 | B0018 | Mean |
|---|---|---|---|---|---|
| R² | −0.74 | −0.09 | −0.04 | −1.32 | −0.55 |

- The paper reports R² = 0.983 with a within-cell split.
- Ablation (R²): CNN only −0.16, CNN-LSTM +0.26, CNN-TCN-LSTM −0.40, full model −0.52. Adding TCN and attention made the result worse.
- The same unscaled pipeline also gave the LSTM R² < 0 on three cells. Feature scaling is what fixes it.

### Speaker Notes

b3's 0.983 relies on neighbouring cycles of the same cell appearing in both training and test. Under a held-out-cell test the model does not generalise.

---

## SLIDE 9: TASK 2 — INTERFACE

### Visual Content

- **`SOHSource`:** selects TRUE_PHYSICAL or BMS_ESTIMATED.
- **`BMSHealthInterface`:** returns the SOH the policy sees. `get_true_battery_soh()` always returns the physical value.
- **`SOHTraceAdapter`:** sample-and-hold lookup in the BMS trace; uses no future values.
- **`_true_health()`:** feeds the Wu reward and the pre-step and post-step constraint checks.
- **Motor SOH:** always physical.
- **Policy:** σ_tor = 0.5 + 0.1·(1 − SOH_observed). DDPG-GRU-SA is implemented but not trained.

### Speaker Notes

Three consumers of SOH — plant, reward and constraints — must stay on the truth. Only the observation changes.

---

## SLIDE 10: TASK 2 — THE LEAK AND ITS FIX

### Visual Content

| | Before the fix | After the fix |
|---|---|---|
| Reward computed on | the estimate | true SOH |
| Constraints checked on | the estimate | true SOH |
| UDDS BMS_EST vs TRUE reward | **+1.87 %** | **+0.004 %** |
| −20 pp stress episode | ended at step 1 | completes |

**Lesson:** if the controller is scored on its own input, estimation error looks like a performance change.

### Speaker Notes

We first reported a 1.87 % gain. It came from scoring the episode on the estimated SOH, which stays constant, so the battery appeared not to age. Once the reward uses the true state, the effect is about 470 times smaller.

---

## SLIDE 11: TASK 2 — WHAT THE EMS ACTUALLY RECEIVES

### Visual Content

**Figure:** `fig04_bms_soh_trace.png`

- **Source:** the trace comes from the b3 hybrid checkpoint over all 4 cells (in-sample; 80 % of windows were training windows). MAE 0.054.
- **Timing:** samples are 72 000 s apart, but every drive cycle is at most 1 800 s, so the EMS reads only **0.9533**.
- **Size of the error:** the plant starts at SOH 1.0, so the error is a constant −4.67 pp.

### Speaker Notes

This is a limitation we found while checking the work. Section 10 lists the fix: rebuild the trace from held-out estimates on a realistic time axis.

---

## SLIDE 12: TASK 3 — DESIGN

### Visual Content

- **Scenarios:** TRUE · BMS_EST (−4.65 pp) · −1 / −3 / −5 / −20 pp on top of the estimate (−5.65 / −7.65 / −9.65 / −24.65 pp in total).
- **Cycles:** UDDS (12.0 km) · HWFET (16.5 km) · WLTC Class 3b (23.3 km).
- **Initial state:** SOC 0.60 and SOH 1.0 for every episode; 18 episodes in total.
- **Scoring:** reward and constraints on true SOH.

### Speaker Notes

Only the value the policy sees changes between scenarios. Everything else is matched.

---

## SLIDE 13: TASK 3 — TORQUE SPLIT AND PHYSICAL SOH

### Visual Content

**Figure:** `fig06_task3_sigma_vs_soh_error.png`

- **Torque split:** Δσ = 0.100 × |error| on all three cycles. For −24.65 pp, Δσ = 0.025.
- **Physical SOH:** final true SOH is the same across scenarios to within 1.3 × 10⁻⁷.
- **Safety:** 18 of 18 episodes completed, 0 constraint violations.

### Speaker Notes

The slope is the policy gain we set, so this is a check that the pipeline works, not a discovery.

---

## SLIDE 14: TASK 3 — ENERGY AND REWARD

### Visual Content

**Figures:** `fig05_task3_energy_vs_soh_error.png`, `fig07_task3_reward_vs_soh_error.png`

| Cycle | ΔEnergy at −4.65 pp | ΔEnergy at −24.65 pp | ΔReward at −24.65 pp |
|---|---|---|---|
| UDDS | −0.49 Wh | −2.67 Wh (−0.19 %) | +0.021 % |
| HWFET | −0.05 Wh | −0.32 Wh (−0.01 %) | +0.007 % |
| WLTC 3b | −0.33 Wh | −2.33 Wh (−0.07 %) | +0.018 % |

### Speaker Notes

The effect is small on every cycle and largest on stop-and-go UDDS. A 25-point SOH error costs less than 3 Wh on a 12 km trip.

---

## SLIDE 15: ANSWER TO THE RESEARCH QUESTION

### Visual Content

- With a correct interface and this controller, SOH errors up to about 25 pp have a **negligible** effect: energy at most 0.19 %, reward at most 0.021 %.
- With a leaky interface, the error **creates** a fake effect (+1.87 %) about 470 times larger than the true one.
- **Caveat:** the policy's SOH gain is hand-set (0.1), only under-estimates were tested, and the estimate is constant per episode.

### Speaker Notes

The robust finding is about interface design. The numerical insensitivity holds for this controller and these cycles.

---

## SLIDE 16: LIMITATIONS

### Visual Content

1. **Data:** 4 cells and 2 seeds; B0006 lies outside the training range.
2. **Trace:** in-sample, built from 4 concatenated cells, with a time axis that makes it a single constant.
3. **Policy:** a rule-based stand-in; DDPG-GRU-SA is not trained.
4. **Errors tested:** negative only, whereas Task 1's realistic error is +12 pp.
5. **Episodes:** single cycles of 13–30 min; no lifetime ageing.
6. **Preprocessing:** voltage-grid extrapolation below the cut-off; the inner validation split is not grouped.

### Speaker Notes

These limitations come from our own verification. Each one maps to an item on the next slide.

---

## SLIDE 17: FUTURE WORK

### Visual Content

| When | Items |
|---|---|
| Near term | Rebuild the trace from held-out LOBO predictions (B0006), one value per cycle-equivalent · add +5 / +12 / +20 pp scenarios · more seeds |
| Medium term | Train DDPG-GRU-SA on WLTC + NEDC (500 episodes, as in b1) and repeat Task 3 · multi-cycle runs from a degraded starting battery |
| Long term | Uncertainty-aware SOH given to the EMS · hardware-in-the-loop |

### Speaker Notes

The first item is a small change that would test the realistic over-estimation case.

---

## SLIDE 18: CONCLUSION AND QUESTIONS

### Visual Content

1. **BMS:** tested on cells it has not seen, the b3-style estimator gives 1–3 % error on three cells and fails on the most-faded one (+12 pp). The b3 model's published accuracy does not hold under this test.
2. **Interface:** the estimate must stay out of the reward and constraints, or it fabricates results.
3. **EMS:** with a correct interface, SOH error up to 25 pp changes energy by at most 0.19 %.

**Questions?**

### Speaker Notes

The lasting contribution is the interface and the evaluation discipline. The next experiment is the out-of-sample, over-estimating trace with a trained agent.

---

## BACKUP SLIDES

### BACKUP 1: NASA DATASET

| Cell | Windows | SOH range | Discharge cut-off |
|---|---|---|---|
| B0005 | 148 | 0.69–0.995 | 2.7 V |
| B0006 | 148 | 0.57–0.96 | 2.5 V |
| B0007 | 148 | 0.74–0.995 | 2.2 V |
| B0018 | 112 | 0.72–0.93 | 2.5 V |

The cells were charged at 1.5 A CC-CV to 4.2 V and discharged at 2 A, with EOL at 30 % capacity fade.

### BACKUP 2: RIDGE ON B0006

- **What happened:** predictions reached 14.9 (MAE 1.42, R² −1092). α = 100 was chosen, at the edge of the grid.
- **Cause:** linear extrapolation of PCA scores far outside the training range.
- **Lesson:** a linear model gives no protection against out-of-range inputs, so it needs output clipping or an out-of-range detector.

### BACKUP 3: POLICY AND REWARD

- **Policy:** σ_tor = 0.5 + k·(1 − SOH_obs), with k = 0.1.

| Observed SOH | σ_tor |
|---|---|
| 1.0 | 0.500 |
| 0.953 | 0.5047 |
| 0.753 | 0.5247 |

- **Wu reward:** r = 1/(ΔSOC + 100·ΔSOH_bat + 1000·ΔSOH_M1 + 1000·ΔSOH_M2 + 0.001), computed on true states.

### BACKUP 4: VERIFICATION RUN (9 Dec 2026)

| Check | Outcome |
|---|---|
| `validate_phase3b_integration.py` (routing) | PASS |
| `test_phase3a_rl_env.py` | PASS |
| Battery, constraint and constraint-integration tests | PASS |
| `validate_task3.py` | 5 / 5 PASS |
| Task 3 re-run | matches the committed CSVs within 0.2 Wh |
| `test_health_interface.py` | 4 PASS, 1 out-of-date test |
| All 31 unit-test scripts in `src/` | 25 pass · 4 import errors · 2 out of date |

### BACKUP 5: FULL TASK 3 TABLE

See `../numerical_handbook/NUMERICAL_RESULTS_HANDBOOK.md` §3.3. Energy per pp of error: UDDS −0.109 Wh, WLTC −0.101 Wh, HWFET −0.013 Wh.
