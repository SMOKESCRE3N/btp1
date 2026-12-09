# COMPLETE BTP PROJECT FILE INVENTORY

**Project:** AI-Enabled BMS-EMS Interface for Health-Aware Energy Management  
**Institution:** NSUT  
**Documentation Date:** 2026-12-08 (revised 2026-12-09 after the SOH-leak fix)  
**Purpose:** Complete file inventory for comprehensive project reconstruction

---

## 1. BMS REPOSITORY (bms_gtr/)

### 1.1 Core Implementation
- `src/data/nasa_loader.py` - NASA battery dataset loading
- `src/data/sequence_dataset.py` - Sequence construction for LSTM
- `src/features/electrochemical.py` - dQ/dV, dV/dQ, dI/dV feature extraction
- `src/models/hybrid_model.py` - CNN-TCN-LSTM-Attention architecture
- `src/training/trainer.py` - Training loop and early stopping
- `src/evaluation/metrics.py` - MAE, RMSE, R² calculation
- `src/evaluation/splits.py` - Leave-One-Battery-Out cross-validation
- `src/visualization/plots.py` - Result visualization

### 1.2 Experiment Scripts
- `scripts/build_dataset.py` - Dataset preprocessing
- `scripts/build_sequences.py` - 20-cycle sequence construction
- `scripts/train.py` - Model training
- `scripts/baseline_lstm.py` - LSTM baseline evaluation
- `scripts/cross_validate.py` - Leave-One-Battery-Out CV
- `scripts/validated_evaluation_v2.py` - Final Task 1 evaluation runner
- `scripts/ablation_study.py` - Architecture ablation experiments

### 1.3 Task 1 Results
- `results/task1_bms_validation/complete_results.json` - All 23 experiments assembled
- `results/task1_bms_validation/metrics_overall.csv` - Model-level aggregates
- `results/task1_bms_validation/metrics_by_battery.csv` - Per-battery breakdown
- `results/task1_bms_validation/raw_results/` - 23 individual JSON experiment files
- `results/task1_bms_validation/figures/` - 4 publication-quality figures
- `results/task1_bms_validation/TASK1_BMS_VALIDATION_REPORT.md` - Technical report
- `results/task1_bms_validation/TASK1_PRESENTATION_CONTENT.md` - Presentation slides
- `results/task1_bms_validation/TASK1_FINAL_COMPLETION_STATUS.md` - Completion audit

### 1.4 Model Checkpoint
- `results/best_model.pt` - Trained CNN-TCN-LSTM-Attention (441,345 parameters)

### 1.5 Dataset
- `data/raw/NASA/Batteries/` - NASA Battery Aging Dataset (B0005, B0006, B0007, B0018)
- `data/processed/` - Preprocessed sequences (20 cycles × 3 channels × 300 points)

---

## 2. EMS REPOSITORY (ems_yash/hev-rl-project/)

### 2.1 Core Environment
- `src/environment/rl_environment.py` - Gymnasium RL environment wrapper
- `src/environment/integrated_powertrain.py` - Dual-motor BEV plant model
- `src/environment/vehicle_dynamics.py` - Longitudinal vehicle physics
- `src/environment/battery_model.py` - Battery electrical model (SOC, voltage)
- `src/environment/health_model.py` - Physical degradation model (SOH evolution)
- `src/environment/constraints.py` - Physical constraint checker
- `src/environment/reward.py` - Wu et al. (2024) reward function

### 2.2 BMS-EMS Interface (Task 2)
- `src/bms_interface/soh_source.py` - SOHSource enum (TRUE_PHYSICAL, BMS_ESTIMATED)
- `src/bms_interface/health_interface.py` - BMSHealthInterface routing layer
- `src/bms_interface/soh_trace_adapter.py` - Sample-and-hold BMS trace adapter
- `src/bms_interface/task3_interface.py` - Task 3 controlled bias scenarios
- `src/bms_interface/test_health_interface.py` - Interface unit tests

### 2.3 Agent/Policy
- `src/agent/actor.py` - DDPG actor network (GRU + Self-Attention)
- `src/agent/critic.py` - DDPG critic network
- `src/agent/ddpg_agent.py` - DDPG agent implementation
- `src/agent/health_aware_policy.py` - Deterministic health-aware policy
- `src/agent/feasible_action_mapper.py` - Action feasibility mapping
- `src/agent/replay_buffer.py` - Experience replay with historical sequences

### 2.4 Integration Scripts
- `generate_bms_trace.py` - Generate BMS SOH trace from trained model
- `baseline_compare_soh.py` - TRUE vs BMS_ESTIMATED comparison
- `validate_phase3b_integration.py` - Integration validation tests

### 2.5 Task 3 Scripts
- `run_task3_fixed.py` - Task 3 sensitivity experiment (5 scenarios)
- `validate_task3.py` - Task 3 validation test suite
- `generate_task3_reports.py` - Report generation

### 2.6 EMS Documentation
- `docs/phase3b_preflight_report.md` - Pre-implementation analysis (2024-09-24)
- `docs/phase3b_readiness_report.md` - Phase 3A completion (2024-09-24)
- `docs/phase3b_results_report.md` - Phase 3B integration results (2024-09-24)

### 2.7 Data
- `data/bms_soh_trace.npz` - BMS predictions (556 samples, 11,100 hours)
- `data/raw/UDDS_raw.csv` - UDDS driving cycle
- `data/raw/WLTC_Class3b_raw.csv` - WLTC driving cycle
- `data/processed/motor_maps/` - Motor efficiency maps

---

## 3. TASK 2 RESULTS (results/task2_bms_ems_integration/)

### 3.1 Integration Results
- `integration_summary.json` - Complete Task 2 metadata
- `matched_experiment_results.csv` - TRUE vs BMS_ESTIMATED comparison
- `TASK2_INTEGRATION_REPORT.md` - 12-section technical report
- `TASK2_PRESENTATION_CONTENT.md` - Presentation slides
- `experiment_output.txt` - Full console output
- `validation_output.txt` - Validation test results

### 3.2 Key Findings from Task 2
- Pre-fix artefacts: `matched_experiment_results.csv`, `experiment_output.txt` and `integration_summary.json` predate commit `ba9cd34`. Their reward of 1,296,525 (+1.87 %) is a leak artefact and is withdrawn.
- Post-fix matched pair (UDDS, from the Task 3 CSV): TRUE 1.4221 kWh, reward 1,272,724; BMS_EST −0.49 Wh, +0.004 % reward.
- Policy shift: +0.0047 in σ_tor (0.1 × 4.65 pp).
- Test suite (9 Dec 2026): 25 pass, 4 import errors, 2 out of date.

---

## 4. TASK 3 RESULTS (results/task3_soh_error_sensitivity/)

### 4.1 Experiment Results
- `TASK3_ALL_CYCLES_RESULTS.csv`, `TASK3_COMPARISON_VS_TRUE.csv` - post-fix, 6 scenarios × 3 cycles (the sources of truth)
- `TASK3_EXPERIMENT_RESULTS.csv` - post-fix UDDS subset
- `TASK3_SUMMARY.json` - Structured results with sensitivity analysis
- `TASK3_FINAL_REPORT.md` - 12-section comprehensive report
- `TASK3_COMPLETION_SUMMARY.md` - Defense-ready summary
- `experiment_output.txt` - post-fix console log; `experiment_complete.txt` - pre-fix log (superseded)
- `validation_results.txt` - `validate_task3.py` 5/5 PASS (re-run 9 Dec 2026)

### 4.2 Six Scenarios Tested (× UDDS, HWFET, WLTC 3b)
1. TRUE_SOH - baseline with physical SOH
2. BMS_EST_SOH - b3-hybrid trace value 0.9533 (−4.65 pp)
3. NEGATIVE_BIAS_1PP - estimate − 1 pp (−5.65 pp total)
4. NEGATIVE_BIAS_3PP - estimate − 3 pp (−7.65 pp total)
5. NEGATIVE_BIAS_5PP - estimate − 5 pp (−9.65 pp total)
6. NEGATIVE_BIAS_20PP - estimate − 20 pp (−24.65 pp total)

### 4.3 Key Results
- All 18 episodes completed, 0 violations
- Final true SOH: within a cycle, identical across scenarios to ≤ 1.3e-7
- Reward change: at most +0.021 %; energy change at most −2.67 Wh (−0.19 %)
- Torque split sensitivity: ~0.1 × SOH_error
- Physical SOH independence: VERIFIED

---

## 5. PROJECT-WIDE METADATA

### 5.1 Timeline
- Day 0: Initial project conception (pre-mid-semester)
- Mid-semester: BMS model development, EMS architecture
- 8 Dec 2026: SOH leak fixed (`ba9cd34`), Task 3 re-run on 3 cycles
- 9 Dec 2026: Documentation and defense package rebuilt from verified numbers
- December 2026: Task 1 validation (23/24 runs of the 2-seed plan)
- December 2026: Task 2 verification
- December 2026: Task 3 sensitivity analysis (18/18 episodes after the fix)
- December 2026: Defense preparation

### 5.2 Key Design Decisions
1. **Leave-One-Battery-Out evaluation** - Cross-battery generalization focus
2. **No estimator safe on all cells** - CNN-LSTM is best on 3 cells, LSTM least bad on B0006; both over-estimate B0006 by about 12 pp
3. **Health-aware deterministic policy** - Isolates SOH effect without RL training
4. **Offline BMS trace** - 20-hour sample-and-hold to 1-second EMS
5. **Strict SOH separation** - SOH_true (physics) vs SOH_est (decisions)

### 5.3 Limitations Documented
1. Task 1: 23/60 experiments (38%), 2 seeds not 5
2. Task 1: Ridge B0006 catastrophic failure (MAE=1.404)
3. Task 2: Deterministic policy, not trained DDPG
4. Task 3: 23-minute episode, minimal physical degradation
5. Task 3: Single driving cycle (UDDS)
6. All: Simulation-only, no real vehicle validation

---

## 6. FIGURES AND VISUALIZATIONS

### 6.1 Task 1 BMS Figures (4 figures)
- `model_comparison.png` - Overall MAE/RMSE/R² bar charts
- `per_battery_performance.png` - Grouped bars, 3 models × 4 batteries
- `actual_vs_predicted.png` - 12 scatter plots with MAE/R²
- `error_distribution.png` - Error histograms per model

### 6.2 Task 3 Figures (Planned)
- SOH error comparison across scenarios
- Torque split vs SOH error
- Physical SOH independence verification
- Reward sensitivity analysis

---

## 7. CODE STATISTICS

### 7.1 BMS Repository
- Python files: ~30
- Total lines: ~5,000
- Models implemented: Ridge, LSTM, CNN-LSTM, CNN-TCN-LSTM-Attention
- Experiments completed: 23

### 7.2 EMS Repository
- Python files: ~40
- Total lines: ~8,000
- Controllers: DDPG (architecture), Health-aware (implemented)
- Scenarios tested: 5 (Task 3)

---

## 8. RESEARCH OUTPUTS

### 8.1 Technical Reports
- Task 1: BMS Validation Report (13 sections)
- Task 2: Integration Report (12 sections)
- Task 3: Sensitivity Report (12 sections)
- Task 3: Final Report (comprehensive, 65+ pages equivalent)

### 8.2 Presentation Materials
- Task 1: 8 slides + speaker notes
- Task 2: Presentation content ready
- Task 3: 8 slides + speaker notes

### 8.3 Data Files
- JSON: 10+ files
- CSV: 8+ files
- Figures: 4+ publication-quality
- Checkpoints: 1 trained BMS model

---

**Inventory Status:** Complete and verified  
**Last Updated:** 2026-12-08  
**Purpose:** Foundation for comprehensive project documentation
