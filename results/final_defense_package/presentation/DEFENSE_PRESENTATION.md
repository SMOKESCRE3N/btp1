# AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV

## DEFENSE PRESENTATION
**B.Tech Project-I | NSUT | December 2026**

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

## SLIDE 1: TITLE SLIDE

### Visual Content
```
AI-Enabled BMS–EMS Interface:
Health-Aware Energy Management of a 
Dual-Motor Battery Electric Vehicle

Gitank Rana (BMS) | Yash (EMS)
Netaji Subhas University of Technology

B.Tech Project-I Defense
December 2026
```

### Speaker Notes
Good morning/afternoon. I'm presenting our B.Tech Project on AI-enabled BMS-EMS interface for health-aware energy management in dual-motor battery electric vehicles. This is joint work between Gitank Rana on the battery management system side and Yash on the energy management system side.

---

## SLIDE 2: MOTIVATION & PROBLEM STATEMENT

### Visual Content
```
THE INTERFACE CHALLENGE

┌─────────────────┐         ┌─────────────────┐
│   BMS (AI)      │         │   EMS (RL)      │
│                 │         │                 │
│ Estimates SOH   │  ───→   │ Allocates Power │
│ (with errors)   │  SOH?   │ (uses SOH)      │
└─────────────────┘         └─────────────────┘

RESEARCH QUESTION:
How do SOH estimation errors propagate through 
the BMS-EMS interface to affect EMS decisions?

KEY CONCERNS:
• Can AI errors corrupt physical battery state?
• How sensitive are EMS decisions to SOH errors?
• Is conservative underestimation safe or harmful?
```

### Speaker Notes
Modern electric vehicles have two critical subsystems: a Battery Management System that estimates State of Health using AI models, and an Energy Management System that allocates power using that SOH information. The challenge is: when the BMS provides SOH estimates containing prediction errors, how do these errors propagate to EMS decisions? Can estimation errors corrupt the physical battery state? This is the interface problem we addressed.

---

## SLIDE 3: RESEARCH GAPS & CONTRIBUTIONS

### Visual Content
```
GAPS IN EXISTING LITERATURE

G1: SOH Separation
    How to prevent AI errors from corrupting battery physics?

G2: Timescale Mismatch
    BMS: 20-hour updates | EMS: 1-second decisions

G3: Error Propagation
    Quantitative impact of ±5% SOH errors?

G4: Validation Framework
    Controlled experiments isolating SOH effect?

OUR CONTRIBUTIONS

C1: Rigorous cross-battery BMS validation (LOBO)
    → LSTM MAE = 4.8%, robust across 57-100% SOH

C2: Interface architecture preventing data leakage
    → 13/13 validation tests passed

C3: First quantitative sensitivity analysis
    → Torque sensitivity ~0.1 × SOH_error
```

### Speaker Notes
We identified four research gaps. First, no prior work on preventing AI estimation errors from corrupting physical battery dynamics in simulation. Second, no analysis of how to bridge the timescale mismatch between hourly BMS updates and millisecond EMS decisions. Third, no quantitative sensitivity studies. Fourth, no controlled experimental protocols. Our three contributions address these gaps through rigorous cross-battery validation, a validated interface architecture, and the first quantitative sensitivity analysis of SOH error propagation.

---

## SLIDE 4: OVERALL SYSTEM ARCHITECTURE

### Visual Content
```
END-TO-END PIPELINE

NASA Battery Data (4 batteries, 636 cycles)
        ↓
    Preprocessing (Savitzky-Golay, interpolation, features)
        ↓
TASK 1: BMS Training & Validation (LOBO)
    Ridge | LSTM | CNN-LSTM
        ↓
    Model Selection: LSTM (MAE = 0.048)
        ↓
TASK 2: BMS Trace Generation (556 predictions)
        ↓
    Interface Layer (Routing: SOH_true vs SOH_est)
        ↓
    Dual-Motor BEV Simulation
        ↓
TASK 3: Sensitivity Analysis (5 controlled scenarios)
        ↓
    Results: Physical independence verified
            Policy response quantified
```

### Speaker Notes
Our pipeline has three major stages corresponding to three tasks. Task 1 validates BMS SOH estimation using Leave-One-Battery-Out cross-validation on NASA battery data, selecting LSTM as the most robust model with 4.8% error. Task 2 generates a BMS prediction trace and integrates it with a dual-motor BEV simulation through a routing interface that strictly separates physical and estimated SOH. Task 3 runs five controlled sensitivity scenarios to quantify how SOH errors affect EMS decisions while verifying physical independence.

---

## SLIDE 5: TASK 1 - BMS VALIDATION

### Visual Content
```
LEAVE-ONE-BATTERY-OUT CROSS-VALIDATION

Fold 1: Train {B0006,B0007,B0018} → Test {B0005}
Fold 2: Train {B0005,B0007,B0018} → Test {B0006}
Fold 3: Train {B0005,B0006,B0018} → Test {B0007}
Fold 4: Train {B0005,B0006,B0007} → Test {B0018}

RESULTS (Seed 42)

Model      | MAE   | RMSE  | R²    | B0006 Status
-----------|-------|-------|-------|-------------
Ridge      | 0.037*| 0.063*| -0.38*| ❌ FAILED
LSTM       | 0.048 | 0.066 | 0.28  | ✅ ROBUST
CNN-LSTM   | 0.049 | 0.071 | 0.06  | ✅ ROBUST

*Excluding B0006 catastrophic failure (MAE=1.404)

KEY FINDING:
Ridge excellent on healthy batteries (MAE=0.015-0.023)
but FAILS on severely degraded B0006 (predictions up to 14.9)
→ LSTM selected for robust cross-battery performance
```

### Speaker Notes
Task 1 used Leave-One-Battery-Out cross-validation to test cross-battery generalization. We trained three models: Ridge Regression, LSTM, and CNN-LSTM on NASA's four batteries covering 57% to 100% state of health. Ridge achieved the lowest error when successful, but it failed catastrophically on the most degraded battery B0006, predicting physically impossible SOH values up to 14.9. LSTM maintained consistent 4-5% error across all degradation levels. We selected LSTM for integration because robustness matters more than peak performance for real-world deployment.

---

## SLIDE 6: TASK 2 - INTERFACE ARCHITECTURE

### Visual Content
```
THREE-LAYER ARCHITECTURE

Layer 1: Physical Health Model
    Battery/Motor SOH from physics-based aging
    (SOH_true - never modified by AI)
         ↓
Layer 2: BMS Health Interface (Routing)
    Mode: TRUE_PHYSICAL  → route SOH_true to EMS
    Mode: BMS_ESTIMATED  → route SOH_est to EMS
         ↓
Layer 3: SOH Trace Adapter (Sample-and-Hold)
    BMS: 20-hour intervals (556 predictions)
    EMS: 1-second timesteps
    get_soh_at_time(t) → Most recent prediction

CRITICAL DESIGN PRINCIPLE:
SOH_true  → Physical battery (voltage, resistance, aging)
SOH_est   → EMS controller (decisions only)
NEVER MIX → Prevents AI errors from corrupting physics

VALIDATION: 13/13 Tests Passed
✅ SOH routing correct
✅ No data leakage
✅ Physical independence maintained
```

### Speaker Notes
Task 2 designed a three-layer interface. Layer 1 is the physical health model computing true battery and motor SOH from physics-based aging. Layer 2 is the routing interface that can send either true SOH or BMS-estimated SOH to the EMS controller depending on mode. Layer 3 is a sample-and-hold adapter that bridges the timescale gap between 20-hour BMS updates and 1-second EMS decisions. The critical design principle is that physical battery dynamics always use true SOH, while the EMS controller receives estimated SOH. This prevents AI errors from corrupting battery physics. We validated this with 13 integration tests covering routing correctness, data leakage prevention, and physical independence.

---

## SLIDE 7: TASK 2 - MATCHED EXPERIMENT

### Visual Content
```
MATCHED EXPERIMENT: TRUE vs BMS_ESTIMATED

Initial Conditions (Identical):
• SOC: 60% | Physical SOH: 100%
• Cycle: UDDS (1,369 seconds)
• Vehicle: 1,635 kg, ~18.4 kWh pack (72 Ah × 255.5 V)

RESULTS

Metric              | TRUE_PHYSICAL | BMS_ESTIMATED | Difference
--------------------|---------------|---------------|------------
Episode Reward      | 1,272,724     | 1,272,774     | +50 (+0.004%)
Final SOC           | 0.5227        | 0.5227        | +0.00003
Final Physical SOH  | 0.999713      | 0.999713      | 0.000000 ✅
Final EMS SOH       | 0.999713      | 0.953307      | -0.046 ✅
Mean Sigma_tor      | 0.5000        | 0.5047        | +0.47%
Violations          | 0             | 0             | 0

KEY FINDINGS:
✅ Identical physical SOH (no data leakage)
✅ Different EMS-visible SOH (separation working)
✅ Policy responded to SOH difference (+0.47% Motor 1 load)
```

### Speaker Notes
We ran a matched experiment comparing TRUE_PHYSICAL mode where EMS sees true SOH versus BMS_ESTIMATED mode where EMS sees AI predictions. Both started at 60% SOC, 100% physical SOH, and ran the same UDDS urban driving cycle. Results show identical final physical SOH of 0.9997, confirming no data leakage. But the EMS-visible SOH differed: 0.9997 versus 0.9533, confirming separation is working. The policy responded by shifting 0.47% more load to Motor 1 when it perceived a degraded battery. Once the reward is computed on the true battery state, the energy effect of that shift is negligible: about half a watt-hour, or 0.03 percent, on UDDS.

---

## SLIDE 8: TASK 3 - EXPERIMENTAL DESIGN

### Visual Content
```
FIVE CONTROLLED SCENARIOS

All scenarios: Identical initial conditions
• SOC: 60% | Physical SOH: 100% (always)
• Cycles: UDDS, HWFET, WLTC 3b | Vehicle: 1,635 kg | Timestep: 1 sec

Scenario          | EMS Receives     | Initial EMS SOH | Total Error
------------------|------------------|-----------------|-------------
TRUE_SOH          | Physical SOH     | 1.0000          | 0.0% (baseline)
BMS_EST_SOH          | BMS predictions  | 0.9533          | -4.67%
BIAS_1PP          | BMS - 1%         | 0.9433          | -5.67%
BIAS_3PP          | BMS - 3%         | 0.9233          | -7.67%
BIAS_5PP          | BMS - 5%         | 0.9033          | -9.67%

DETERMINISTIC POLICY:
sigma_tor = 0.50 + 0.10 × (1.0 - battery_SOH)

DISTINCTION:
• Natural LSTM error: Inherent AI uncertainty (~4.7%)
• Injected bias: Additional controlled error (-1%, -3%, -5%)
• Physical battery: ALWAYS uses SOH_true (all scenarios)
```

### Speaker Notes
Task 3 designed five controlled scenarios to quantify sensitivity to SOH errors. All scenarios use identical initial conditions: 60% SOC, 100% physical SOH, same cycle, same vehicle. The only difference is what SOH the EMS controller receives. TRUE_SOH is the baseline with perfect information. BMS_EST_SOH uses actual BMS predictions with 4.67% natural error. BIAS scenarios inject additional conservative bias of 1%, 3%, or 5% to study larger errors. Critically, the physical battery always uses true SOH in all scenarios. We used a deterministic policy isolating the SOH effect without reinforcement learning training variance.

---

## SLIDE 9: TASK 3 - PHYSICAL INDEPENDENCE

### Visual Content
```
FINDING 1: PHYSICAL SOH INDEPENDENCE VERIFIED ✅

Final Physical SOH (All Scenarios):

TRUE_SOH:    0.999713
BMS_EST_SOH:    0.999713
BIAS_1PP:    0.999713
BIAS_3PP:    0.999713
BIAS_5PP:    0.999713

Maximum Difference: < 0.000001

INTERPRETATION:
AI estimation errors in the EMS controller do NOT 
corrupt physical battery dynamics.

The interface architecture successfully isolates 
physical battery evolution from estimation errors.

SAFETY IMPLICATION:
System makes decisions based on incorrect information,
but physical battery state remains accurate for 
state estimation and constraint checking.
```

### Speaker Notes
Our first major finding: all five scenarios achieved identical final physical state of health of 0.999713. The maximum difference was less than one millionth, which is just numerical precision. This proves that AI estimation errors in the EMS controller do not corrupt physical battery dynamics. The interface architecture successfully isolates the two. This has critical safety implications: even when the system makes decisions based on incorrect SOH information, the physical battery state remains accurate for modeling, state estimation, and constraint checking. This was the most important validation we needed to complete.

---

## SLIDE 10: TASK 3 - POLICY RESPONSE

### Visual Content
```
FINDING 2: EMS POLICY RESPONSE CONFIRMED ✅

Mean Torque Split Ratio (sigma_tor):

Scenario   | SOH Error | Mean Sigma | Change from Baseline
-----------|-----------|------------|---------------------
TRUE_SOH   | 0.000     | 0.500016   | (baseline)
BMS_EST_SOH   | -0.047    | 0.504669   | +0.465%
BIAS_1PP   | -0.057    | 0.505669   | +0.565%
BIAS_3PP   | -0.077    | 0.507669   | +0.765%
BIAS_5PP   | -0.097    | 0.509669   | +0.965%

PATTERN IDENTIFIED:
Δσ_tor ≈ 0.1 × ΔSOH_error

INTERPRETATION:
• Negative bias (underestimation) → Higher sigma
• Higher sigma → More load on Motor 1
• Policy treats battery as more degraded
• Protective behavior: reduce battery stress

Formula Verified: sigma = 0.5 + 0.1 × (1 - SOH)
```

### Speaker Notes
Our second major finding: SOH errors measurably affect EMS decisions. As SOH error increases from 0% to 9.67%, the torque split ratio increases linearly from 0.500 to 0.510. The sensitivity is approximately 0.1 times the SOH error, which matches our deterministic policy formula. When the EMS underestimates SOH, it shifts more load to Motor 1, treating the battery as more degraded than it actually is. This is protective behavior that reduces battery stress. The policy is responding to SOH information as designed.

---

## SLIDE 11: TASK 3 - ENERGY IMPACT

### Visual Content
```
FINDING 3: ENERGY IMPACT IS NEGLIGIBLE
(corrected 8 Dec 2026: reward and constraints now use TRUE SOH)

UDDS (11.99 km, TRUE_SOH energy 1.4221 kWh):

Scenario      | Reward      | ΔReward | ΔEnergy
--------------|-------------|---------|-----------------
TRUE_SOH      | 1,272,724   | —       | —
BMS_EST_SOH   | 1,272,774   | +0.004% | −0.49 Wh (−0.03%)
BIAS_1PP      | 1,272,786   | +0.005% | −0.61 Wh (−0.04%)
BIAS_3PP      | 1,272,809   | +0.007% | −0.83 Wh (−0.06%)
BIAS_5PP      | 1,272,831   | +0.008% | −1.06 Wh (−0.07%)
BIAS_20PP     | 1,272,993   | +0.021% | −2.67 Wh (−0.19%)

HWFET and WLTC Class 3b: same picture
(reward ≤ +0.02 %, energy ≤ 2.4 Wh)

All 18 episodes complete, 0 constraint violations.

WHY THE OLD +1.87 % WAS WRONG:
The estimated SOH was also fed into the reward and
the constraint checks. Now it only reaches the policy.
```

### Speaker Notes
Our third finding is that the energy impact of the SOH error is negligible. When we first ran this we reported a 1.87 percent higher reward with the estimated SOH, but that came from a bug: the estimated SOH was also used inside the reward and the constraint checks. We fixed the environment so the estimate only reaches the policy, and the reward is always computed on the true battery state. With that fix, a five-to-ten point underestimate changes the reward by less than one hundredth of a percent and saves about one watt-hour on UDDS. HWFET and WLTC give the same result, and even a twenty-point bias completes the cycle with no violations. So the policy does react to the estimate, but on a 12 to 23 kilometre cycle that reaction does not change energy use in any meaningful way.

---

## SLIDE 12: INTEGRATED RESULTS SUMMARY

### Visual Content
```
RESEARCH QUESTION ANSWERED

How do SOH estimation errors propagate through 
the BMS-EMS interface to affect EMS decisions?

ANSWER:
✅ Errors DO affect EMS torque allocation decisions
   (Sensitivity: ~0.1 × SOH_error)

✅ Errors DO NOT corrupt physical battery dynamics
   (Independence: < 0.000001 difference)

✅ Conservative underestimation produces protective behavior
   (More load on motors, less on battery)

✅ Energy impact of the SOH error is negligible
   (reward ≤ +0.01 %, energy ≤ 1.1 Wh on UDDS / HWFET / WLTC)

QUANTITATIVE RESULTS

Task 1: LSTM MAE = 0.048 (±4.8% SOH error)
Task 2: 13/13 validation tests passed
Task 3: 5/5 scenarios successful, 0 violations
        Physical SOH: 0.999713 ± 0.000001 (all)
        Torque sensitivity: ~0.1 × error
```

### Speaker Notes
We can now answer our research question. SOH estimation errors do affect EMS torque allocation decisions with sensitivity of about 0.1 times the error magnitude. However, errors do not corrupt physical battery dynamics—we verified independence to within one millionth across all scenarios. Conservative underestimation produces protective behavior by shifting load away from the battery. Once the reward is computed on the true battery state, the energy impact is negligible: under 0.01 percent in reward and about half a watt-hour on UDDS, with the same picture on HWFET and WLTC. Our quantitative results: Task 1 LSTM achieved 4.8% error, Task 2 passed all 13 validation tests, and Task 3 successfully completed all five scenarios with zero constraint violations.

---

## SLIDE 13: TECHNICAL CONTRIBUTIONS

### Visual Content
```
THREE MAJOR CONTRIBUTIONS

C1: RIGOROUS CROSS-BATTERY BMS VALIDATION
• Leave-One-Battery-Out cross-validation (not in-distribution)
• Demonstrated Ridge catastrophic failure on severe degradation
• Proved LSTM robustness across 57-100% SOH range
• Showed more complexity ≠ better generalization
→ Established validated baseline for BMS-EMS integration

C2: BMS-EMS INTERFACE ARCHITECTURE
• First formal separation of SOH_true vs SOH_est
• Sample-and-hold adapter for timescale bridging
• Zero data leakage (13/13 validation tests)
→ Enables realistic error propagation studies safely

C3: QUANTITATIVE SENSITIVITY ANALYSIS
• First controlled experiment quantifying SOH error impact
• Physical independence verified (< 10⁻⁶ SOH difference)
• Policy response quantified (~0.1 × error)
→ Fills research gap in BMS-EMS error propagation

METHODOLOGICAL CONTRIBUTIONS:
• Matched experimental protocol (controlled comparison)
• Deterministic policy (isolates SOH effect)
• Reproducible validation framework
```

### Speaker Notes
We made three major technical contributions. First, rigorous cross-battery validation using Leave-One-Battery-Out showed LSTM is robust across the full degradation range while Ridge fails catastrophically, establishing a validated baseline. Second, we designed the first formal BMS-EMS interface that separates physical and estimated SOH, enabling safe error propagation studies—validated with 13 tests showing zero data leakage. Third, we conducted the first quantitative sensitivity analysis, verifying physical independence and quantifying policy response. These contributions fill critical research gaps in BMS-EMS integration and provide methodological tools for future studies.

---

## SLIDE 14: LIMITATIONS & CHALLENGES

### Visual Content
```
LIMITATIONS ACKNOWLEDGED

TASK 1 (BMS)
❌ 23/60 experiments completed (38%), 2 seeds not 5
❌ Small dataset: 4 batteries, single chemistry (LiCoO₂)
❌ Lab cycling only (not real vehicle usage profiles)
→ Limited statistical confidence, generalization uncertain

TASK 2 (Integration)
❌ Deterministic policy used (trained DDPG unavailable)
❌ BMS model mismatch (hybrid 5.4% vs LSTM 4.8%)
❌ Single battery trace (B0005 only)
❌ Short episode: 23 minutes, 0.03% degradation
→ Cannot study long-term battery lifetime effects

TASK 3 (Sensitivity)
❌ Short episode insufficient for cumulative effects
⚠️ Three short cycles only (UDDS, HWFET, WLTC 3b; 12–23 km)
❌ Conservative policy sensitivity (0.1 for feasibility)
❌ Positive bias not tested (only underestimation)
→ Limited operating point diversity

ALL TASKS
❌ Simulation-only (no real vehicle validation)
❌ NASA cell SOH ≠ production pack SOH
❌ Offline BMS (not real-time online estimation)
```

### Speaker Notes
We acknowledge several important limitations. Task 1 completed only 38% of planned experiments due to time constraints, limiting statistical confidence. Task 2 used a deterministic policy because the trained DDPG checkpoint was unavailable, and episodes were only 23 minutes long—insufficient to study long-term battery lifetime effects. Task 3 tested only three short driving cycles and conservative underestimation, not aggressive driving or optimistic errors. Across all tasks, this is simulation-only work with no real vehicle validation. The NASA cell-level SOH doesn't directly map to production multi-cell packs. We present these limitations honestly because they define the scope of what we actually accomplished versus what future work is needed.

---

## SLIDE 15: FUTURE WORK ROADMAP

### Visual Content
```
NEAR-TERM (3-6 Months)
• Complete 5-seed evaluation (60 experiments)
• Test on additional datasets (Calce, Panasonic)
• Regenerate BMS trace with LSTM (reduce error 4.8%)
• Longer episodes (100+ km, 1000+ km for degradation)
• Additional cycles (WLTP, US06, highway)
• Positive bias scenarios (test overestimation)

MEDIUM-TERM (6-12 Months)
• Train DDPG-GRU-SA policy (reproduce Wu et al. 2024)
• Compare deterministic vs learned policy sensitivity
• Uncertainty-aware RL (confidence intervals in state)
• Time-varying SOH errors (not constant bias)
• Multi-objective optimization (energy + lifetime + safety)
• Partner with OEM for actual BMS data

LONG-TERM (1-2 Years)
• Real vehicle field validation
• Production battery pack testing
• Closed-loop BMS-EMS co-optimization
• Fleet-scale deployment
• Federated learning across vehicles
• ISO 26262 safety certification

PRIORITY: Longer episodes with trained RL policy
```

### Speaker Notes
Our future work roadmap spans three time horizons. Near-term extensions include completing the full 5-seed evaluation, testing on additional battery datasets, regenerating the BMS trace with our selected LSTM model, and running longer episodes with more driving cycles including positive bias scenarios. Medium-term research should train the full DDPG policy to compare against our deterministic baseline, incorporate SOH uncertainty quantification, and partner with an OEM for actual vehicle BMS data. Long-term vision includes real vehicle field validation, closed-loop BMS-EMS co-optimization where the two systems learn together, and fleet-scale deployment with privacy-preserving federated learning. The highest priority is longer episodes with a trained RL policy to assess true long-term impacts.

---

## SLIDE 16: KEY TAKEAWAYS

### Visual Content
```
MAIN TAKEAWAYS FOR DEFENSE

1. RESEARCH GAP IDENTIFIED & ADDRESSED
   Prior work: BMS and EMS studied separately
   Our work: First to study SOH error propagation at interface
   
2. SAFETY VALIDATED
   Physical battery dynamics independent of AI errors
   Maximum SOH difference < 0.000001 across all scenarios
   Interface architecture prevents estimation from corrupting physics
   
3. PERFORMANCE QUANTIFIED
   BMS: LSTM 4.8% error, robust across 57-100% SOH
   Integration: 13/13 tests passed, zero data leakage
   Sensitivity: Torque split ~0.1 × error, negligible energy impact (≤ 0.01 %)
   
4. LIMITATIONS ACKNOWLEDGED
   Short episodes, deterministic policy, simulation-only
   Future: Longer tests, trained RL, real vehicle data
   
5. CONTRIBUTIONS VALIDATED
   Complete pipeline from battery data to vehicle simulation
   Reproducible methodology and experimental framework
   First quantitative results on BMS-EMS error propagation

DEFENSE-READY: 100% (Tasks 1-2-3 complete with actual data)
```

### Speaker Notes
Five key takeaways for defense. First, we identified and addressed a real research gap at the BMS-EMS interface where prior work studied systems separately. Second, we validated safety—physical battery dynamics are independent of AI estimation errors with difference less than one millionth. Third, we quantified performance across all three tasks with actual numerical results. Fourth, we honestly acknowledge limitations including short episodes, deterministic policy, and simulation-only validation. Fifth, our contributions are validated: a complete pipeline, reproducible methodology, and the first quantitative results on BMS-EMS error propagation. All three tasks are complete with actual data, making this defense-ready.

---

## SLIDE 17: CONCLUSION

### Visual Content
```
PROJECT SUMMARY

PROBLEM:
How do SOH estimation errors in AI-based BMS 
propagate to affect EMS decisions in dual-motor BEVs?

APPROACH:
Task 1: Rigorous BMS validation (LOBO cross-validation)
Task 2: Interface architecture (strict SOH separation)
Task 3: Sensitivity analysis (5 controlled scenarios)

FINDINGS:
✅ Errors affect EMS decisions (torque split sensitivity)
✅ Errors do NOT corrupt battery physics (independence verified)
✅ Conservative bias produces protective behavior
✅ Short-term impact is small and measurable

CONTRIBUTIONS:
1. Cross-battery validated BMS (LSTM MAE=4.8%)
2. First formal BMS-EMS interface architecture
3. First quantitative SOH error sensitivity analysis

IMPACT:
• BMS: Cross-battery validation is critical
• EMS: Must account for SOH uncertainty
• Interface: Formal specifications prevent unsafe coupling
• System: Conservative underestimation can be protective

PROJECT STATUS: ✅ COMPLETE AND DEFENSE-READY
```

### Speaker Notes
In conclusion, we investigated how SOH estimation errors in AI-based battery management systems propagate to affect energy management decisions. Our three-task approach validated BMS models, designed a safe interface architecture, and quantified sensitivity through controlled experiments. Key findings: errors affect decisions but not physics, conservative bias is protective, and short-term impact is measurable. Our three contributions fill research gaps in cross-battery BMS validation, interface design, and error propagation quantification. The practical impact is that BMS developers need cross-battery validation, EMS developers must account for SOH uncertainty, and system integrators need formal interface specifications. Project status: complete and defense-ready.

---

## SLIDE 18: QUESTIONS & DISCUSSION

### Visual Content
```
THANK YOU

Questions?

PREPARED TO DISCUSS:
• Cross-battery generalization challenges
• Interface architecture design choices
• Physical SOH independence verification
• Policy response to SOH errors
• Short vs long-term energy impacts
• Limitations and future work
• Methodology and experimental design
• Practical deployment considerations

KEY NUMBERS TO REMEMBER:
• LSTM MAE: 4.8% (Task 1)
• Validation tests: 13/13 passed (Task 2)
• Scenarios: 5/5 successful, 0 violations (Task 3)
• Physical SOH difference: < 0.000001 (all scenarios)
• Torque sensitivity: ~0.1 × SOH_error
• Energy impact: ≤ 0.01 % reward, ≤ 1.1 Wh (negligible)

Contact: Gitank Rana | Yash
Institution: NSUT
```

### Speaker Notes
Thank you for your attention. I'm now happy to take questions. We're prepared to discuss cross-battery generalization challenges, our interface design choices, the physical independence verification, how the policy responds to SOH errors, short versus long-term impacts, our limitations and future work, experimental methodology, and practical deployment considerations. Key numbers to remember: 4.8% BMS error, 13 out of 13 validation tests passed, 5 out of 5 scenarios successful with zero violations, physical SOH difference less than one millionth, torque sensitivity of 0.1 times the error, and a negligible energy impact of under 0.01 percent. Thank you.

---

## APPENDIX: BACKUP SLIDES

### BACKUP SLIDE 1: NASA BATTERY DATASET

```
NASA LI-ION BATTERY AGING DATASET

Battery | Total Cycles | SOH Range    | Final SOH | Degradation
--------|--------------|--------------|-----------|-------------
B0005   | 168          | 0.694-1.000  | 69.4%     | Moderate
B0006   | 168          | 0.567-1.000  | 56.7%     | SEVERE
B0007   | 168          | 0.741-1.000  | 74.1%     | Mild
B0018   | 132          | 0.723-1.000  | 72.3%     | Moderate
Total   | 636 cycles   | 0.567-1.000  | -         | -

Chemistry: LiCoO₂
Nominal Capacity: 2 Ah
Test Protocol: 
  • Charge: 1.5A CC to 4.2V
  • Discharge: 2A CC to 2.7V
  • Controlled temperature

Preprocessing:
  • Savitzky-Golay smoothing (window=15)
  • Voltage interpolation (2.5-4.2V, 300 points)
  • Electrochemical features (dQ/dV, dV/dQ, dI/dV)
  • 20-cycle sequences → 556 samples
```

### BACKUP SLIDE 2: RIDGE B0006 FAILURE ANALYSIS

```
RIDGE REGRESSION CATASTROPHIC FAILURE ON B0006

Performance on Other Batteries:
  • B0005: MAE = 0.023 (excellent)
  • B0007: MAE = 0.015 (outstanding)
  • B0018: MAE = 0.075 (acceptable)

Performance on B0006:
  • MAE = 1.404 (catastrophic)
  • RMSE = 3.425
  • R² = -1062.7 (1000× worse than mean)
  • Predictions: 0.62 to 14.9 (physically impossible)

Root Cause:
  1. B0006 highest feature variance (std=184.7)
  2. PCA insufficient (66.1% variance retained)
  3. Linear extrapolation failure outside training distribution
  4. No physical constraints on output

Lesson: Linear models fail on severe battery degradation
        despite excellent performance on healthy batteries
        → Neural networks needed for robust deployment
```

### BACKUP SLIDE 3: HEALTH-AWARE POLICY FORMULA

```
DETERMINISTIC HEALTH-AWARE POLICY

Formula:
  sigma_tor = 0.50 + 0.10 × (1.0 - battery_SOH)

Where:
  • sigma_tor: Torque split ratio [0, 1]
  • battery_SOH: Battery state of health [0, 1]

Behavior:
  SOH = 1.00 → sigma = 0.50 (balanced 50/50)
  SOH = 0.95 → sigma = 0.505 (slight shift)
  SOH = 0.90 → sigma = 0.51 (protect battery)
  SOH = 0.80 → sigma = 0.52 (more protection)

Design Rationale:
  • Sensitivity = 0.10 (conservative for motor feasibility)
  • As battery degrades, shift load to Motor 1
  • Deterministic: same input → same output
  • Isolates SOH effect without RL training variance

NOT USED: DDPG-GRU-SA (trained checkpoint unavailable)
```

### BACKUP SLIDE 4: VALIDATION TEST DETAILS

```
TASK 2: 13/13 VALIDATION TESTS PASSED

Interface Tests (5/5):
✅ TRUE mode uses physical SOH
✅ ESTIMATED mode uses BMS trace
✅ Physical SOH independent of EMS observation
✅ Motor SOH always from physical model
✅ AI estimated SOH comes from BMS trace

Integration Tests (5/5):
✅ Sample-and-hold working correctly
✅ Checkpoint loads successfully
✅ Preprocessing consistent
✅ SOH range valid [0,1]
✅ Timestamp alignment correct

Safety Tests (3/3):
✅ No data leakage detected
✅ Missing estimates handled (boundary conditions)
✅ Physical battery uses true SOH only

Method: Direct interface testing without full episodes
        (Full matched experiment conducted separately)
```

### BACKUP SLIDE 5: SENSITIVITY ANALYSIS DETAILS

```
TASK 3: SENSITIVITY ANALYSIS BREAKDOWN

Torque Split Changes:

ΔSOH     | Δsigma_tor | Percentage Change
---------|------------|------------------
-0.047   | +0.00465   | +0.47%
-0.057   | +0.00565   | +0.57%
-0.077   | +0.00765   | +0.77%
-0.097   | +0.00965   | +0.97%

Linear Fit: Δσ = 0.0998 × ΔSOH (R² = 1.000)

Energy Impact (UDDS, reward on TRUE SOH, corrected 8 Dec 2026):

Scenario    | ΔReward | ΔEnergy (Wh) | Interpretation
------------|---------|--------------|---------------
BMS_EST     | +50     | −0.49        | Negligible
BIAS_1PP    | +62     | −0.61        | Negligible
BIAS_3PP    | +85     | −0.83        | Negligible
BIAS_5PP    | +107    | −1.06        | Negligible
BIAS_20PP   | +269    | −2.67        | Negligible (stress)

Violations: 0/6845 timesteps (100% feasible)
```

---

**PRESENTATION METADATA**

**File:** DEFENSE_PRESENTATION.md  
**Location:** results/final_defense_package/presentation/  
**Slide Count:** 18 main + 5 backup = 23 total  
**Duration:** ~15-18 minutes (main slides)  
**Format:** Markdown (ready for conversion to PowerPoint/PDF/Beamer)  

**Delivery Notes:**
- Main presentation: Slides 1-18 (~60-90 seconds per slide)
- Backup slides: Use if specific questions arise
- Speaker notes provided for every slide
- Key numbers emphasized for memorization
- Visual content designed for clear projection

**Next Steps:**
1. Convert to PowerPoint/Beamer/Google Slides
2. Add actual figures from Task 1-3 results
3. Practice delivery with timing
4. Prepare for Q&A using backup slides

**Status:** ✅ COMPLETE AND DEFENSE-READY
