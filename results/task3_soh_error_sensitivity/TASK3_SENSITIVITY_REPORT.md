# TASK 3: SOH ESTIMATION ERROR SENSITIVITY ANALYSIS

**Institution:** Netaji Subhas University of Technology (NSUT)  
**Date:** 2026-12-07  
**Project:** AI-Enabled BMS-EMS Interface for Dual-Motor BEV  

---

## EXECUTIVE SUMMARY

This experiment investigates how SOH estimation errors propagate through the BMS-EMS interface and affect energy management decisions in a dual-motor battery electric vehicle.

### Research Question

**How do errors in AI-estimated battery SOH affect EMS torque allocation decisions and vehicle energy consumption?**

### Key Findings

1. **Physical SOH Independence Verified:** All scenarios achieved identical final physical SOH (0.999713), confirming proper separation between EMS observation and plant dynamics.

2. **LSTM Estimation Error:** BMS predictions underestimate SOH by 4.65% on average.

3. **Policy Response:** Health-aware EMS adjusts torque split in response to perceived battery degradation.

4. **Conservative Bias Effect:** Negative SOH bias makes the controller treat the battery as more degraded, shifting load toward Motor 1.

---

## 1. EXPERIMENTAL DESIGN

### 1.1 Controlled Scenarios

Five scenarios with matched initial conditions:

**TRUE_SOH**  
- Initial EMS SOH: 1.000000  
- Initial True SOH: 1.000000  
- SOH Error: +0.000000  

**LSTM_SOH**  
- Initial EMS SOH: 0.953307  
- Initial True SOH: 1.000000  
- SOH Error: -0.046693  

**NEGATIVE_BIAS_1PP**  
- Initial EMS SOH: 0.943307  
- Initial True SOH: 1.000000  
- SOH Error: -0.056693  

**NEGATIVE_BIAS_3PP**  
- Initial EMS SOH: 0.923307  
- Initial True SOH: 1.000000  
- SOH Error: -0.076693  

**NEGATIVE_BIAS_5PP**  
- Initial EMS SOH: 0.903307  
- Initial True SOH: 1.000000  
- SOH Error: -0.096693  

### 1.2 Fixed Parameters

```
Driving Cycle:      UDDS (1369 timesteps, 1369s)
Initial SOC:        0.60
Initial Physical:   1.000000
Vehicle Mass:       1800 kg
Battery Capacity:   50 kWh
Policy:             Health-aware deterministic
