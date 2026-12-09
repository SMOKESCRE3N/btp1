# TASK 3: SOH ESTIMATION ERROR SENSITIVITY — SUMMARY

**Revised:** 9 Dec 2026, post-fix. Full report: `TASK3_FINAL_REPORT.md`.

## Research Question

How do SOH estimation errors passed to the EMS change its torque split, energy use and reward?

## Setup

- **Scenarios (6):** TRUE_SOH, BMS_EST_SOH (0.9533, −4.65 pp), then the estimate minus 1, 3, 5 and 20 pp. Against true SOH, the last four are −5.65, −7.65, −9.65 and −24.65 pp.
- **Cycles (3):** UDDS, HWFET, WLTC Class 3b, giving 18 episodes.
- **Policy:** σ_tor = 0.5 + 0.1·(1 − SOH_observed).
- **Scoring:** reward and constraints use true SOH.
- **Vehicle:** 1 635 kg; pack 72 Ah × 255.5 V ≈ 18.4 kWh.

## Results

| Cycle | Baseline energy | ΔEnergy at −4.65 pp | ΔEnergy at −24.65 pp | ΔReward at −24.65 pp |
|---|---|---|---|---|
| UDDS | 1.4221 kWh | −0.49 Wh | −2.67 Wh (−0.19 %) | +0.021 % |
| HWFET | 2.3188 kWh | −0.05 Wh | −0.32 Wh (−0.01 %) | +0.007 % |
| WLTC 3b | 3.3344 kWh | −0.33 Wh | −2.33 Wh (−0.07 %) | +0.018 % |

- Δσ = 0.1 × |error|, which is the policy gain.
- The final true SOH agrees across scenarios to within 1.3 × 10⁻⁷.
- All 18 episodes completed, with 0 constraint violations.

## Conclusion

With the corrected interface and this rule-based policy, SOH errors up to about 25 pp have a negligible effect on energy and reward over a single drive cycle. The earlier "+1.87 %" was an artefact of the bug and is withdrawn.
