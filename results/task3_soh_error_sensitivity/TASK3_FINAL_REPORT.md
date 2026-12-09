# TASK 3: SOH ESTIMATION ERROR SENSITIVITY — FINAL REPORT

**Project:** AI-Enabled BMS–EMS Interface for Health-Aware Energy Management (NSUT B.Tech Project-I)
**Revised:** 9 Dec 2026, post-fix (commit `ba9cd34`). Numbers come from `TASK3_ALL_CYCLES_RESULTS.csv` and `TASK3_COMPARISON_VS_TRUE.csv`, written by `ems_yash/hev-rl-project/run_task3_fixed.py`.

> **Superseded result:** the earlier "+1.87 % reward" came from a bug in which the estimated SOH was used in the reward and constraint checks. It is withdrawn. All numbers below are from the corrected run.

---

## 1. Question

How much do the torque split, energy use and reward of a health-aware EMS change when the policy sees an SOH that is wrong by a known amount?

## 2. Setup

| Item | Value |
|---|---|
| Vehicle | 1 635 kg; Cd 0.25; A 2.16 m²; f 0.016; pack 72 Ah × 255.5 V ≈ 18.4 kWh (Wu et al., Applied Energy 2024; b1 quotes 128 kWh, which cannot be reconciled with these values) |
| Cycles | UDDS (1 369 s, 11.99 km) · HWFET (765 s, 16.51 km) · WLTC Class 3b (1 800 s, 23.27 km) |
| Initial state | SOC 0.60, true SOH 1.0 |
| Policy | σ_tor = 0.5 + 0.1·(1 − SOH_observed), a deterministic rule (DDPG-GRU-SA is not trained) |
| Reward | Wu reward on **true** SOH |
| Constraints | 0.2 ≤ SOC ≤ 0.9 and SOH ≥ 0.8, checked on **true** values |
| Energy | ΔSOC × 72 Ah × 255.5 V |

**Scenarios.** The biases are applied on top of the BMS estimate.

| Scenario | SOH seen by the policy | Error vs true SOH |
|---|---|---|
| TRUE_SOH | true | 0 |
| BMS_EST_SOH | 0.9533 (first trace value) | −4.65 pp |
| NEGATIVE_BIAS_1PP | 0.9433 | −5.65 pp |
| NEGATIVE_BIAS_3PP | 0.9233 | −7.65 pp |
| NEGATIVE_BIAS_5PP | 0.9033 | −9.65 pp |
| NEGATIVE_BIAS_20PP | 0.7533 | −24.65 pp |

**Note on the trace.** The trace samples are 72 000 s apart, and every cycle lasts at most 1 800 s. The estimated SOH is therefore constant within each episode (see the core report §5.4).

## 3. Results

**Baselines (TRUE_SOH):**

| Cycle | Energy | Wh/km | Reward | Final true SOH |
|---|---|---|---|---|
| UDDS | 1.4221 kWh | 118.6 | 1 272 724 | 0.999713 |
| HWFET | 2.3188 kWh | 140.5 | 633 291 | 0.999707 |
| WLTC 3b | 3.3344 kWh | 143.3 | 1 614 462 | 0.999471 |

**Changes versus TRUE_SOH:**

| Cycle | Scenario | Δσ | ΔEnergy (Wh) | ΔEnergy (%) | ΔReward (%) |
|---|---|---|---|---|---|
| UDDS | BMS_EST | +0.0047 | −0.49 | −0.035 | +0.004 |
| UDDS | −1 pp | +0.0057 | −0.61 | −0.043 | +0.005 |
| UDDS | −3 pp | +0.0077 | −0.83 | −0.059 | +0.007 |
| UDDS | −5 pp | +0.0097 | −1.06 | −0.074 | +0.008 |
| UDDS | −20 pp | +0.0247 | −2.67 | −0.188 | +0.021 |
| HWFET | BMS_EST | +0.0047 | −0.05 | −0.002 | +0.001 |
| HWFET | −1 pp | +0.0057 | −0.06 | −0.003 | +0.002 |
| HWFET | −3 pp | +0.0077 | −0.11 | −0.005 | +0.003 |
| HWFET | −5 pp | +0.0097 | −0.14 | −0.006 | +0.003 |
| HWFET | −20 pp | +0.0247 | −0.32 | −0.014 | +0.007 |
| WLTC 3b | BMS_EST | +0.0046 | −0.33 | −0.010 | +0.003 |
| WLTC 3b | −1 pp | +0.0056 | −0.42 | −0.012 | +0.004 |
| WLTC 3b | −3 pp | +0.0076 | −0.59 | −0.018 | +0.005 |
| WLTC 3b | −5 pp | +0.0096 | −0.78 | −0.023 | +0.007 |
| WLTC 3b | −20 pp | +0.0246 | −2.33 | −0.070 | +0.018 |

The figures are in `results/final_defense_package/figures/`: `fig05_task3_energy_vs_soh_error.png`, `fig06_task3_sigma_vs_soh_error.png` and `fig07_task3_reward_vs_soh_error.png`.

## 4. Findings

1. **Torque split.** Δσ = 0.100 × |error| on every cycle. This is the policy gain itself, so it confirms the pipeline rather than being a discovery.
2. **Energy.** The largest change is −2.67 Wh (−0.19 %), on UDDS at −24.65 pp. Per pp of error the change is about −0.11 Wh on UDDS, −0.10 Wh on WLTC and −0.013 Wh on HWFET.
3. **Reward.** The largest change is +0.021 %.
4. **Physical ageing.** Within each cycle, the final true SOH differs by at most 1.3 × 10⁻⁷ across scenarios. That is the real effect of the different torque split, not leakage.
5. **Safety.** All 18 of 18 episodes completed with no violations. Before the fix, the −20 pp case ended at step 1.

## 5. Interpretation and Limits

With the corrected interface and this controller, SOH errors up to about 25 pp have a negligible effect on single drive cycles. Four limits apply:

- the policy's SOH gain is set by hand at 0.1;
- only under-estimates were tested, whereas Task 1's realistic failure is a +12 pp over-estimate on B0006;
- the estimate is constant within each episode;
- there is a single initial state, and episodes are short.

A trained DDPG-GRU-SA agent, positive-bias runs and a time-varying, out-of-sample trace are the next steps.

## 6. Verification (9 Dec 2026)

- **Experiment re-run.** Re-running `run_task3_fixed.py` reproduced all 18 rows within library-version noise: energy within 0.2 Wh, reward within 16 points. Because numpy 2.5 removed `np.trapz`, the script needs the run-time alias `np.trapz = np.trapezoid`.
- **Validation script.** `validate_task3.py` passed 5 of 5 checks. The real output is now in `validation_results.txt` and `validation_output.txt`; both files previously held a console-encoding crash.

## 7. Files in This Folder

| File | What it is |
|---|---|
| `TASK3_ALL_CYCLES_RESULTS.csv`, `TASK3_COMPARISON_VS_TRUE.csv`, `TASK3_EXPERIMENT_RESULTS.csv`, `TASK3_SUMMARY.json` | Post-fix results (8 Dec 2026). These are the sources for this report. |
| `experiment_output.txt` | Console log of the post-fix run |
| `validation_results.txt`, `validation_output.txt` | `validate_task3.py` output, re-run 9 Dec 2026 |
| `experiment_complete.txt` | Log of the pre-fix run (7 Dec), kept as a record; its numbers are superseded |
| `experiment_log.txt` | Log of `run_task3_sensitivity_complete.py`, which failed with a TypeError; no results came from it |
| `TASK3_SENSITIVITY_REPORT.md`, `TASK3_COMPLETION_SUMMARY.md` | Short summaries (revised) |
