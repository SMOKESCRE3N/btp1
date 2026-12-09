# Graph Report - btp_kaam  (2026-12-09)

## Corpus Check
- 212 files · ~410,527 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 60 file(s) not represented in the graph (top: .csv 22, .npz 16, .zip 6)

## Summary
- 2028 nodes · 3328 edges · 169 communities (142 shown, 27 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 163 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4c26a565`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- validated_evaluation_v2.py
- EnergyManagementEnv
- ablation_study.py
- make_endsem_deck.py
- TASK 2: BMS-EMS INTEGRATION - FINAL REPORT
- SOHTraceAdapter
- run_task3_sensitivity_complete.py
- Actor
- numpy
- analyze_results.py
- TASK 2: BMS-EMS INTEGRATION - FINAL STATUS
- build_dataset.py
- ddpg_agent.py
- HealthDegradationModel
- IntegratedPowertrain
- DDPGAgent
- VehicleDynamics
- Phase 3B Readiness Report
- BMS Implementation Audit Report
- IntegratedPowertrainParameters
- AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle
- WuReward
- COMPLETE BTP PROJECT FILE INVENTORY
- DETAILED COMPLETION CHECKLIST
- Phase 3B Results Report
- test_end_to_end.py
- test_full_episode.py
- baseline_compare_soh.py
- RECOVERY STATUS REPORT
- run_task3_fixed.py
- NUMERICAL RESULTS HANDBOOK
- torch
- validated_evaluation.py
- PhysicalConstraintChecker
- TASK 1 PROGRESS SUMMARY
- TASK 2: BMS-EMS INTEGRATION - TEST RESULTS
- 🔋 BATTERY HEALTH PREDICTION
- BatteryElectricalModel
- HistoricalReplayBuffer
- sys
- Dataset Provenance and Processing Record
- calculate_metrics
- TASK 1: BMS SOH ESTIMATION — VALIDATION REPORT
- .__init__
- json
- .battery_soh_change
- SECTION 2: TASK 1 — BMS
- Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV"
- Extraction Specification
- ._build_state
- SECTION 1: PROJECT OVERVIEW
- CNNBlock
- map_action
- Phase 3B Completion Summary
- 4. TASK 1: BMS SOH ESTIMATION
- SECTION 5: TECHNICAL DEPTH
- Phase 3B Preflight Report
- test_action_feasibility.py
- AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle
- graphify reference: extra exports and benchmark
- build_correction_note.py
- Driving Cycle Data Sources
- diagnose_motor_map_issue.py
- .__init__
- 5. TASK 2: BMS–EMS INTEGRATION
- VERIFICATION REPORT — Final Defense Package
- SECTION 3: TASK 2 — INTEGRATION
- SECTION 4: TASK 3 — SENSITIVITY
- TASK 3: SOH ESTIMATION ERROR SENSITIVITY — FINAL REPORT
- Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV"
- 3. Documentation
- test_training_loop.py
- .calculate_operating_point
- Verified numbers (generated — do not edit by hand)
- TASK 2: BMS-EMS INTEGRATION - PRESENTATION CONTENT
- TASK 1: BMS VALIDATION — PRESENTATION CONTENT
- assemble_results.py
- model_comparison.py
- generate_bms_trace.py
- 6. TASK 3: SOH ERROR SENSITIVITY
- TASK 1: BMS VALIDATION — FINAL STATUS
- generate_plots.py
- graphify reference: query, path, explain
- 7. Recommended Phase 3B Experimental Configuration
- BiasedSOHTraceAdapter
- test_ddpg_agent.py
- extract_wltc.py
- MotorHealthState
- .calculate
- FIGURE INDEX
- BACKUP SLIDES
- 13. APPENDICES
- 1. INTRODUCTION
- TASK 3: SOH ESTIMATION ERROR SENSITIVITY — SUMMARY
- 10. Proposed Metrics
- 11. Blockers and Mitigation
- 1. EMS Policy Status
- 3. BMS Model and Dataset Requirements
- 6. Problems with Fixed Action for Phase 3B
- 1. Core Integration Components
- File Inventory
- Quick Reference
- test_integrated_health.py
- AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV
- 7. COMBINED DISCUSSION
- 9. LIMITATIONS
- VIVA Q&A PREPARATION GUIDE
- 2. Critical errors — must fix before the defense
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- 13. Recommended Next Steps
- 15. Summary: Phase 3B Readiness
- 2. Action/SOH Dependency Trace
- 4. Paper Reference (b1.pdf)
- 8. Proposed Phase 3B Data Flow (WITH TRAINED ACTOR)
- Key Technical Achievements
- Research Objectives Met
- Testing Protocol
- Validation Results Summary
- HEV Reinforcement Learning
- .get_efficiency
- .step
- 2. LITERATURE AND RESEARCH GAP
- Box
- CNNLSTM
- graphify reference: GitHub clone and cross-repo merge
- graphify reference: transcribe video and audio
- 9. Proposed Validation Tests
- Performance Characteristics
- Recommendations
- What This Enables
- .forward
- .forward
- .forward
- .forward
- SLIDE 10: TASK 2 — THE LEAK AND ITS FIX
- SLIDE 11: TASK 2 — WHAT THE EMS ACTUALLY RECEIVES
- SLIDE 12: TASK 3 — DESIGN
- SLIDE 13: TASK 3 — TORQUE SPLIT AND PHYSICAL SOH
- SLIDE 14: TASK 3 — ENERGY AND REWARD
- SLIDE 15: ANSWER TO THE RESEARCH QUESTION
- SLIDE 16: LIMITATIONS
- SLIDE 17: FUTURE WORK
- SLIDE 18: CONCLUSION AND QUESTIONS
- SLIDE 1: TITLE
- SLIDE 2: MOTIVATION AND PROBLEM
- SLIDE 3: GAPS AND CONTRIBUTIONS
- SLIDE 4: SYSTEM ARCHITECTURE
- SLIDE 5: TASK 1 — SETUP
- SLIDE 6: TASK 1 — RESULTS
- SLIDE 7: TASK 1 — THE B0006 FAILURE
- SLIDE 8: TASK 1 — THE b3 MODEL UNDER LOBO
- Env
- CLAUDE.md
- .claude/CLAUDE.md
- environment/__init__.py
- final_defense_package/README.md
- README_PRE_FIX_ARTEFACTS.md
- TASK3_COMPLETION_SUMMARY.md
- gymnasium

## God Nodes (most connected - your core abstractions)
1. `IntegratedPowertrain` - 53 edges
2. `EnergyManagementEnv` - 44 edges
3. `HealthDegradationModel` - 39 edges
4. `SOHTraceAdapter` - 38 edges
5. `BMSHealthInterface` - 33 edges
6. `SOHSource` - 28 edges
7. `slide_def()` - 28 edges
8. `IntegratedPowertrainParameters` - 27 edges
9. `text()` - 27 edges
10. `notes()` - 27 edges

## Surprising Connections (you probably didn't know these)
- `3.1 BMS Model Architecture` --references--> `CNNTCNLSTMAttention`  [INFERRED]
  ems_yash/hev-rl-project/docs/phase3b_preflight_report.md → bms_gtr/src/models/hybrid_model.py
- `5.1 Model Architecture` --references--> `CNNTCNLSTMAttention`  [INFERRED]
  ems_yash/hev-rl-project/docs/phase3b_readiness_report.md → bms_gtr/src/models/hybrid_model.py
- `Visual Content` --references--> `BMSHealthInterface`  [INFERRED]
  results/final_defense_package/presentation/DEFENSE_PRESENTATION.md → ems_yash/hev-rl-project/src/bms_interface/health_interface.py
- `5.3 Interface Design (`ems_yash/hev-rl-project/src/bms_interface/`)` --references--> `BMSHealthInterface`  [INFERRED]
  results/final_defense_package/report/CORE_TECHNICAL_REPORT.md → ems_yash/hev-rl-project/src/bms_interface/health_interface.py
- `8. CONTRIBUTIONS` --references--> `BMSHealthInterface`  [INFERRED]
  results/final_defense_package/report/CORE_TECHNICAL_REPORT.md → ems_yash/hev-rl-project/src/bms_interface/health_interface.py

## Import Cycles
- None detected.

## Communities (169 total, 27 thin omitted)

### Community 0 - "validated_evaluation_v2.py"
Cohesion: 0.11
Nodes (26): Complete the single missing experiment: Seed 123, B0018, CNN-LSTM Task 1…, cleanup_memory(), evaluate_neural_model(), evaluate_ridge_pca(), is_experiment_completed(), load_existing_results(), log_message(), main() (+18 more)

### Community 1 - "EnergyManagementEnv"
Cohesion: 0.09
Nodes (27): build_synthetic_cycle(), build_wltp_class3_excerpt(), main(), Phase 3A — TRUE-SOH Baseline Experiment Establishes a reproducible baseline for…, Load a deterministic excerpt from WLTP Class 3 driving cycle. For…, Fallback synthetic driving cycle for reproducibility. 30 timesteps with gentle…, Run TRUE-SOH baseline experiment. Parameters ---------- seed : int Random seed…, run_baseline_experiment() (+19 more)

### Community 2 - "ablation_study.py"
Cohesion: 0.10
Nodes (13): AdditiveAttention, CNNBlock, CNNLSTM, CNNOnly, CNNTCNLSTM, FullModel, main(), Regressor (+5 more)

### Community 3 - "make_endsem_deck.py"
Cohesion: 0.08
Nodes (78): add_content_slide(), add_table_slide(), Create Professional PowerPoint Presentation for Task 1 BMS Validation B.Tech…, Add slide with table., Add content slide with bullets and optional figure., pil, pptx, pptx_chart_data (+70 more)

### Community 4 - "TASK 2: BMS-EMS INTEGRATION - FINAL REPORT"
Cohesion: 0.04
Nodes (49): 10.1 Prerequisites, 10.2 Verify BMS Trace, 10.3 Run Integration Validation, 10.4 Run Matched Experiment, 10.5 Check Results, 10. REPRODUCTION INSTRUCTIONS, 11. FILE MANIFEST, 12. TASK 2 COMPLETION STATUS (+41 more)

### Community 5 - "SOHTraceAdapter"
Cohesion: 0.08
Nodes (27): BMSHealthInterface, Phase 3A — BMS-EMS Health Interface Interface between the physical health…, Always return the true physical battery SOH. This method bypasses the source…, Return true physical motor SOH values. Returns ------- tuple[float, float]…, Interface between health degradation model and EMS. Provides battery SOH to the…, Phase 3A — BMS-EMS Health Interface Provides a communication layer between the…, Enum, Phase 3A — SOH Source Configuration Defines the source of battery State of… (+19 more)

### Community 6 - "run_task3_sensitivity_complete.py"
Cohesion: 0.06
Nodes (32): compute_sensitivity_analysis(), load_driving_cycle(), main(), ndarray, Task 3: SOH Error Sensitivity Analysis - Complete Implementation Executes…, Run one complete episode and collect comprehensive metrics. Returns -------…, Compute percentage changes relative to TRUE_SOH baseline. Returns ------- dict…, Execute Task 3 sensitivity analysis. (+24 more)

### Community 7 - "Actor"
Cohesion: 0.15
Nodes (13): Actor, Tensor, Parameters ---------- history: [batch, L, state_dim + action_dim] state:…, build_inputs(), main(), Tensor, Phase 3E.4F-2 — DDPG feasible-action learning-path validation. Purpose -------…, Build deterministic synthetic DDPG inputs. Returns ------- history: [B, L, 7]… (+5 more)

### Community 8 - "numpy"
Cohesion: 0.09
Nodes (13): Phase 3B — SOH Trace Adapter Provides sample-and-hold access to BMS SOH…, check_cycle(), main(), Motor efficiency-map lookup for the dual-motor BEV plant. The numerical contour…, Phase 3D — Gymnasium RL Environment Wraps the validated integrated powertrain…, main(), Validation tests for the motor electrical-power model., matplotlib (+5 more)

### Community 9 - "analyze_results.py"
Cohesion: 0.06
Nodes (42): analyze_soh_range_performance(), compute_statistics(), generate_summary_statistics(), load_results(), main(), plot_actual_vs_predicted(), plot_error_distribution(), plot_model_comparison() (+34 more)

### Community 10 - "TASK 2: BMS-EMS INTEGRATION - FINAL STATUS"
Cohesion: 0.05
Nodes (43): 10. DEFENSE READINESS, 1. WHAT WAS INTEGRATED, 2. EXACT BMS CHECKPOINT USED, 3. HOW SOH_EST REACHES THE EMS, 4. HOW SOH_TRUE REMAINS IN PHYSICAL MODEL, 5. TESTS PASSED AND FAILED, 6. MATCHED EXPERIMENT RESULTS, 7. LIMITATIONS AND BLOCKERS (+35 more)

### Community 11 - "build_dataset.py"
Cohesion: 0.19
Nodes (11): main(), process_battery(), get_discharge_cycles(), load_battery(), calculate_derivative(), extract_features(), interpolate_voltage_domain(), smooth_signal() (+3 more)

### Community 12 - "ddpg_agent.py"
Cohesion: 0.14
Nodes (17): Actor network for DDPG-GRU-SA. Architecture: historical state-action sequence ↓…, Critic, Critic network for DDPG-GRU-SA. Architecture: historical state-action sequence…, Phase 3C — DDPG Agent DDPG implementation for the DDPG-GRU-SA controller.…, HistoryEncoder, GRU + self-attention history encoder. Pipeline: history ↓ GRU(50) ↓ Self-…, Encode L-step state-action history., Recurrent history encoder for DDPG-GRU-SA. Wu et al. (2024): Historical… (+9 more)

### Community 13 - "HealthDegradationModel"
Cohesion: 0.11
Nodes (33): 3.1 Phase 3A Interface Tests, main(), Phase 3A — BMS-EMS Interface Validation Test Validates that the…, Test that get_true_motor_soh() returns physical motor SOH., Test that BMS_ESTIMATED raises NotImplementedError in Phase 3A., Test that interface does not create duplicate battery SOH state., Test that interface reflects degradation in the physical model., Test that the interface initializes correctly. (+25 more)

### Community 14 - "IntegratedPowertrain"
Cohesion: 0.08
Nodes (33): dataclasses, BatteryElectricalParameters, BatteryState, Research-grade 2-RC battery electrical model for the Wu et al. BEV EMS lineage.…, Phase 2E — Battery and Motor Health / Degradation Model Source: Wu et al.,…, IntegratedPowertrain, Integrated vehicle + dual-motor + battery powertrain model. Phase 2D --------…, Complete physical plant for Phase 2D. The environment/agent layer will later… (+25 more)

### Community 15 - "DDPGAgent"
Cohesion: 0.08
Nodes (24): DDPGAgent, device, no_grad, Tensor, Calculate the minimum feasible physical torque split. Parameters ----------…, Select an action from the Actor. Actor output is already constrained to [0, 1]…, Perform one Critic update. Bellman target: y = r + gamma * (1-done) *…, Perform one Actor update. DDPG objective: maximize Q(s, Actor(s)) Therefore the… (+16 more)

### Community 16 - "VehicleDynamics"
Cohesion: 0.08
Nodes (24): build_powertrain(), calculate_sigma_min(), calculate_sigma_min_from_transition(), calculate_wheel_torque(), main(), Phase 3E.4F-3 — Replay / target-action information audit. Purpose -------…, Find the smallest feasible physical sigma_tor. Uses the validated production…, Complete reconstruction from immediate transition information. (+16 more)

### Community 17 - "Phase 3B Readiness Report"
Cohesion: 0.05
Nodes (39): 10.1 Recommended Implementation Order, 10.2 Exact Command for Next Prompt, 10. Phase 3B Implementation Plan, 1.1 Files Created, 1.3 Interface Verification, 1. Phase 3A Status, 3.2 Phase 3A Baseline Tests, 3.3 Phase 3A RL Environment Tests (+31 more)

### Community 18 - "BMS Implementation Audit Report"
Cohesion: 0.05
Nodes (38): 10.1 Immediate Actions (This Task), 10.2 Evaluation Protocol Improvements, 10.3 Cross-Battery Generalization Improvements, 10. Recommendations, 11.1 Key Scripts, 11.2 Saved Results, 11.3 Model Checkpoints, 11. Files and Locations (+30 more)

### Community 19 - "IntegratedPowertrainParameters"
Cohesion: 0.08
Nodes (34): build_test_cycle(), calculate_wheel_torque(), evaluate_action(), find_sigma_min(), main(), ndarray, Phase 3E.4C — Action-feasibility strategy experiment. Purpose: Compare three…, Find the smallest feasible sigma in [0, 1]. Uses the validated motor operating-… (+26 more)

### Community 20 - "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle"
Cohesion: 0.05
Nodes (37): 10. GAP CLOSURE ASSESSMENT, 11. CONTRIBUTIONS, 12. LIMITATIONS, 13. FUTURE SCOPE, 14. CONCLUSION, 15. REFERENCES, 1.1 Battery Electric Vehicles, 1.2 The Interface Problem (+29 more)

### Community 21 - "WuReward"
Cohesion: 0.19
Nodes (9): Phase 3D.4 — Wu et al. (2024) reward function. Reference: C. Wu et al.,…, Compute the Wu et al. reward for one environment transition. State ordering:…, Reward coefficients from Wu et al. (2024), Eq. (25)., Implementation of the reward function from Wu et al. (2024). The reward is…, RewardParameters, WuReward, main(), Phase 3D.4 — Reward function validation. Validates the implementation of Wu et… (+1 more)

### Community 22 - "COMPLETE BTP PROJECT FILE INVENTORY"
Cohesion: 0.05
Nodes (36): 1.1 Core Implementation, 1.2 Experiment Scripts, 1.3 Task 1 Results, 1.4 Model Checkpoint, 1.5 Dataset, 1. BMS REPOSITORY (bms_gtr/), 2.1 Core Environment, 2.2 BMS-EMS Interface (Task 2) (+28 more)

### Community 23 - "DETAILED COMPLETION CHECKLIST"
Cohesion: 0.06
Nodes (33): 10. Final Technical Report Contains Actual Results: ⚠️ PARTIAL, 11. PowerPoint-Ready Presentation Contains Actual Numbers: ⚠️ PARTIAL, 12. Justified Recommendation for BMS-EMS Integration: ❌ FAIL, 1. BMS Implementation and Dataset Audit: ✅ PASS, 2. Four NASA Batteries Evaluated: ✅ PASS, 3. LOBO Cross-Battery Evaluation Completed: ✅ PASS, 4. Ridge, LSTM and CNN-LSTM Results Available: ✅ PASS, 5. Actual MAE, RMSE and R² Values Available: ✅ PASS (+25 more)

### Community 24 - "Phase 3B Results Report"
Cohesion: 0.06
Nodes (30): Architecture, BMS Model Performance (on NASA Dataset), Comparison to Research Objectives, Conclusion, Created, Executive Summary, Experimental Design, Files Created/Modified (+22 more)

### Community 25 - "test_end_to_end.py"
Cohesion: 0.31
Nodes (8): build_history(), build_test_cycle(), main(), ndarray, Phase 3E.1 — RL environment / agent end-to-end smoke test. Validates the…, Small deterministic driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Create zero-padded initial history., src_agent_replay_buffer

### Community 26 - "test_full_episode.py"
Cohesion: 0.31
Nodes (8): build_initial_history(), build_test_cycle(), main(), ndarray, Phase 3E.2 — Full episode rollout validation. Validates that the DDPG-GRU-SA…, Deterministic driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Return the zero-padded initial history., src_agent_ddpg_agent

### Community 27 - "baseline_compare_soh.py"
Cohesion: 0.09
Nodes (23): compare_results(), load_udds_cycle(), main(), Phase 3B — TRUE vs AI SOH Comparison Experiment This experiment compares EMS…, Compare TRUE_PHYSICAL vs BMS_ESTIMATED results. Parameters ----------…, Run TRUE vs AI comparison experiment., Load UDDS driving cycle., Run one episode and collect metrics. Parameters ---------- env :… (+15 more)

### Community 28 - "RECOVERY STATUS REPORT"
Cohesion: 0.07
Nodes (29): 10. Risk Assessment, 11. Recommendation, 1. What Happened, 2.1 Single-Seed Results (Seed=42, COMPLETE), 2.2 Interrupted Multi-Seed Evaluation, 2. Existing Usable Results, 3.1 Missing Experiments for Full 5-Seed Evaluation, 3. What Needs to Be Run (+21 more)

### Community 29 - "run_task3_fixed.py"
Cohesion: 0.09
Nodes (24): datetime, compare(), load_cycle(), main(), Task 3: SOH Error Sensitivity Analysis - Fixed Implementation Uses existing…, Compare every scenario with TRUE_SOH on the same cycle., Execute Task 3 sensitivity analysis on all cycles., Load a driving cycle (time_s, velocity_kmh, slope_rad). (+16 more)

### Community 30 - "NUMERICAL RESULTS HANDBOOK"
Cohesion: 0.07
Nodes (28): 1.1 Dataset, 1.2 Preprocessing, 1.3 Models and Training, 1.4 Per-Cell Results (mean of seeds 42 and 123), 1.5 Overall, 1.6 b3 Hybrid and Ablation under LOBO (earlier pipeline, no feature scaling), 1.7 How to Read These Results, 2.1 Vehicle (following Wu et al. Table 1) (+20 more)

### Community 31 - "torch"
Cohesion: 0.15
Nodes (13): main(), main(), train_and_test(), main(), main(), main(), main(), battery_aware_split() (+5 more)

### Community 32 - "validated_evaluation.py"
Cohesion: 0.10
Nodes (18): CNNBlock, CNNLSTM, evaluate_neural_model(), evaluate_ridge_regression(), LSTMBaseline, main(), Validated BMS Evaluation Framework Task 1: Reproducible LOBO Cross-Validation…, CNN + LSTM model (best performer from ablation study). (+10 more)

### Community 33 - "PhysicalConstraintChecker"
Cohesion: 0.11
Nodes (19): ConstraintParameters, ConstraintResult, PhysicalConstraintChecker, Phase 3D.6 — Physical constraint handling. Reference: C. Wu et al., "Health-…, Evaluate all physical constraints. All speed and torque limits are evaluated…, Physical boundary conditions from Wu et al. (2024)., Result of evaluating all physical constraints., Evaluate the physical boundary conditions defined by Wu et al. (+11 more)

### Community 34 - "TASK 1 PROGRESS SUMMARY"
Cohesion: 0.09
Nodes (22): Critical Questions to Answer, Current Assessment, Current Status: Recovery Phase Complete, Evaluation In Progress, Estimated Completion Time, Existing Single-Seed Results (Seed=42, Previous Work), If Evaluation Completes Successfully ✓, If Evaluation Hits Memory Again (Low Risk), If Interrupted Again (+14 more)

### Community 35 - "TASK 2: BMS-EMS INTEGRATION - TEST RESULTS"
Cohesion: 0.09
Nodes (23): ARM A: TRUE_PHYSICAL, ARM B: BMS_ESTIMATED, CHECKPOINT LOADING TEST, COMPARISON, Conclusion, Critical Validations, EMS OBSERVATION CORRECTNESS TEST, INPUT PREPROCESSING TEST (+15 more)

### Community 36 - "🔋 BATTERY HEALTH PREDICTION"
Cohesion: 0.10
Nodes (20): Ablation Study, 👨‍💻 Author, 🔋 BATTERY HEALTH PREDICTION, CNN–TCN–LSTM with Attention for Lithium-Ion SOH Estimation, 🔋 Dataset, 🔮 Future Work, 🚀 Installation, 🔑 Key Findings (+12 more)

### Community 37 - "BatteryElectricalModel"
Cohesion: 0.19
Nodes (5): Direction, BatteryElectricalModel, Battery electrical power under Wu convention. Positive = charging, negative =…, Solve P_batt = V_t * I for current. P_batt > 0 = charging. P_batt < 0 =…, Wu-sign-convention 2-RC battery model.

### Community 38 - "HistoricalReplayBuffer"
Cohesion: 0.13
Nodes (14): HistoricalReplayBuffer, ndarray, Phase 3B — Historical Replay Buffer Implements sequence-aware replay for DDPG-…, Store one transition., Sequence-aware replay buffer for DDPG-GRU-SA. Parameters ---------- capacity :…, main(), make_history(), Phase 3B — Historical Replay Buffer Validation (+6 more)

### Community 39 - "sys"
Cohesion: 0.15
Nodes (14): main(), create_sequences(), load_and_sequence(), generate_presentation_content(), generate_sensitivity_report(), main(), Task 3: Generate Reports and Visualizations Creates comprehensive documentation…, Generate main sensitivity analysis report. (+6 more)

### Community 40 - "Dataset Provenance and Processing Record"
Cohesion: 0.11
Nodes (17): 10. Actual Driving Cycle, 11. Data Integrity, 12. Reproducibility Statement, 1. Purpose, 2. WLTC Class 3b, 3. NEDC, 4. Mixed Training Cycle, 5. UDDS (+9 more)

### Community 41 - "calculate_metrics"
Cohesion: 0.21
Nodes (8): LSTMBaseline, main(), train_and_test(), Trainer, main(), calculate_metrics(), plot_predictions(), plot_training_history()

### Community 42 - "TASK 1: BMS SOH ESTIMATION — VALIDATION REPORT"
Cohesion: 0.13
Nodes (14): 1. Objective, 2. Data and Preprocessing, 3. Models, 4. Protocol, 5.1 Per held-out cell (mean of seeds), 5.2 Overall (mean over runs), 5.3 b3 hybrid under LOBO (earlier pipeline, no scaling), 5.4 Figures (+6 more)

### Community 43 - ".__init__"
Cohesion: 0.18
Nodes (4): AdditiveAttention, CNNBlock, TCN, TCNBlock

### Community 44 - "json"
Cohesion: 0.16
Nodes (8): collections, glob, json, os, re, Recompute every number quoted in the final defense package from raw files. Run…, Check the defense documents against data/verified_numbers.json. Usage (from the…, sklearn_model_selection

### Community 45 - ".battery_soh_change"
Cohesion: 0.14
Nodes (7): Calculate absolute battery C-rate. c = |I| / Qbat, Obtain B(c) by linear interpolation of the explicitly available tabulated…, Wu et al. Eq. (6): Ea(c) = 31700 - 370.3*c, Wu et al. Eq. (7): Ah(c,Ta) = [ 20 / (B(c) * exp(-Ea(c)/(Rg*(Ta+273.15))))…, Wu et al. Eq. (8): N(c,Ta) = 3600 * Ah(c,Ta) / Qbat, Wu et al. Eq. (9): ΔSOH = - |I(t)| Δt / [2 N(c,Ta) Qbat] The simulation…, Update battery SOH and cumulative Ah throughput.

### Community 46 - "SECTION 2: TASK 1 — BMS"
Cohesion: 0.14
Nodes (14): Q11: Why leave-one-battery-out?, Q12: What were the results?, Q13: Why does every model fail on B0006?, Q14: Is over-estimation worse than under-estimation?, Q15: Which model do you recommend, and why?, Q16: The old report had B0006 R² 0.085 for the LSTM. Where did that come from?, Q17: Why did Ridge predict 14.9?, Q18: Why does the b3 model fail under LOBO? (+6 more)

### Community 47 - "Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV""
Cohesion: 0.15
Nodes (12): 1. Verdict in one paragraph, 2. Critical errors — must fix before the defense, 3. Major methodological issues — say them yourselves before the examiner does, 4. Where you are genuinely strong — lead with this, 5. What to do tonight (priority order, ~3–4 h), 6. Improvements for Project-II, 7. Likely examiner questions, with honest answers, C1. The per-battery Task 1 table is wrong; "LSTM is robust on B0006" is false (+4 more)

### Community 49 - "._build_state"
Cohesion: 0.26
Nodes (8): 1.2 Files Modified, Return health state for EMS consumption. Parameters ---------- simulation_time…, PowertrainStepResult, Advance the complete physical plant by one timestep. Parameters ----------…, Complete result from one integrated simulation step., Construct the six-dimensional RL observation. The observation is intentionally…, C2. The "+1.87 % reward with SOH error" is a reward bug, not a vehicle effect, C2. The "+1.87 % reward with SOH error" is a reward bug, not a vehicle effect

### Community 50 - "SECTION 1: PROJECT OVERVIEW"
Cohesion: 0.17
Nodes (12): Q10: What would you do differently?, Q1: What problem does the project address?, Q2: Why does it matter?, Q3: What are your three contributions?, Q4: How does this differ from Wu et al.?, Q4b: Your pack is 18.4 kWh, but Wu et al. (b1) say 128 kWh. Why?, Q5: How does it differ from Rahman et al.?, Q6: Walk through the pipeline. (+4 more)

### Community 51 - "CNNBlock"
Cohesion: 0.22
Nodes (3): CNNBlock, CNNLSTM, LSTMBaseline

### Community 52 - "map_action"
Cohesion: 0.25
Nodes (10): 2.1 Bug Description, 2.2 Fix Applied, 2. Pre-Existing Bug Fixed, map_action(), _map_numpy(), _map_torch(), ndarray, Tensor (+2 more)

### Community 53 - "Phase 3B Completion Summary"
Cohesion: 0.18
Nodes (10): Architecture Overview, Comparison to Research Paper, Conclusion, Dependencies Installed, Known Limitations, Mission Accomplished, Motor Efficiency Map Interpolation Issue, Phase 3B Completion Summary (+2 more)

### Community 54 - "4. TASK 1: BMS SOH ESTIMATION"
Cohesion: 0.18
Nodes (11): 4.10 Key Findings, 4.1 Objective, 4.2 Dataset, 4.3 Preprocessing (`bms_gtr/src/features/electrochemical.py`), 4.4 Models (`bms_gtr/scripts/validated_evaluation_v2.py`), 4.5 Evaluation Protocol, 4.6 Results, 4.7 Discussion (+3 more)

### Community 55 - "SECTION 5: TECHNICAL DEPTH"
Cohesion: 0.18
Nodes (11): Q41: Explain the battery ageing model., Q42: SOC vs SOH?, Q43: What is the Wu reward, and why does scoring on true state matter?, Q44: Why not Transformers?, Q45: How do you handle overfitting with small data?, Q46: How expensive is the approach?, Q47: What are the main threats to validity?, Q48: How would you extend this to a real vehicle? (+3 more)

### Community 56 - "Phase 3B Preflight Report"
Cohesion: 0.20
Nodes (9): 12.1 Core Implementation (IF USING TRAINED ACTOR), 12.2 Files to NOT Modify, 12. Files to Modify in Phase 3B, 14. Executive Decision Required, 5.1 Three-Way Comparison, 5.2 Key Discrepancies, 5. Differences: Paper vs Repository vs Local Baseline, Executive Summary (+1 more)

### Community 57 - "test_action_feasibility.py"
Cohesion: 0.27
Nodes (9): build_test_cycle(), calculate_wheel_torque(), find_feasible_sigma_interval(), main(), ndarray, Phase 3E.4A — Motor operating-point feasibility audit. Purpose: Determine which…, Same deterministic validation cycle used in Phase 3E. Columns: [time_s,…, Calculate the wheel torque required for one cycle transition. (+1 more)

### Community 58 - "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle"
Cohesion: 0.20
Nodes (9): 10. FUTURE WORK, 11. CONCLUSION, 12. REFERENCES, 3.1 Pipeline, 3.2 Design Principles, 3. SYSTEM ARCHITECTURE, ABSTRACT, AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor Battery Electric Vehicle (+1 more)

### Community 59 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 60 - "build_correction_note.py"
Cohesion: 0.25
Nodes (8): csv, html, compare_bars(), f(), Build the shareable correction note (HTML -> PDF via headless Edge/Chrome).…, Buggy vs fixed reward change for the plain estimated-SOH run, per cycle., results_table(), subprocess

### Community 61 - "Driving Cycle Data Sources"
Cohesion: 0.22
Nodes (8): Actual / Real-world, CLTC-P, Driving Cycle Data Sources, FTP75, HWFET, NEDC, UDDS, WLTC

### Community 62 - "diagnose_motor_map_issue.py"
Cohesion: 0.31
Nodes (8): check_map_coverage(), main(), Diagnose motor efficiency map interpolation failures during Phase 3B…, Check the actual coverage of the motor efficiency maps., Test whether zero-torque operation (coasting) is supported., Test motor operating points for a typical driving cycle., test_typical_driving_cycle(), test_zero_torque_operation()

### Community 63 - ".__init__"
Cohesion: 0.25
Nodes (5): ndarray, Path, Construct a fresh integrated powertrain. A new instance is used at the…, Construct the high-precision state used by the reward model. Unlike the…, Reset the environment to the beginning of the driving cycle.

### Community 64 - "5. TASK 2: BMS–EMS INTEGRATION"
Cohesion: 0.22
Nodes (9): 5.1 Objective, 5.2 Vehicle and Plant (following Wu et al. Table 1), 5.4 The BMS Trace (`data/bms_soh_trace.npz`), 5.5 Sample-and-Hold Adapter, 5.6 Health-Aware Policy (`src/agent/health_aware_policy.py`), 5.7 The SOH-Leak Bug and Its Fix, 5.8 Verification Run on 9 Dec 2026, 5.9 Key Findings (+1 more)

### Community 65 - "VERIFICATION REPORT — Final Defense Package"
Cohesion: 0.22
Nodes (8): 1. How to Re-run the Checks, 2. Results Re-derived from Raw Files, 3. Document Checks (`scripts/check_documents.py`), 4. Alignment with Base Paper b1 (Wu et al., J. Power Sources 623, 2024), 5. Alignment with Base Paper b3 (Rahman et al., Sci. Rep. 16:9871, 2026), 6. Open Limitations (stated in the documents), 7. Items for the Team, VERIFICATION REPORT — Final Defense Package

### Community 66 - "SECTION 3: TASK 2 — INTEGRATION"
Cohesion: 0.22
Nodes (9): Q25: What was the leak?, Q26: How was it fixed, and how do you know the fix works?, Q27: Isn't a 10⁻⁸ difference in final true SOH evidence of leakage?, Q28: Which model produced the trace, and from what data?, Q29: What does the EMS actually see from the trace?, Q30: Why sample-and-hold?, Q31: Why a rule policy instead of DDPG-GRU-SA?, Q32: What tests did you run? (+1 more)

### Community 67 - "SECTION 4: TASK 3 — SENSITIVITY"
Cohesion: 0.22
Nodes (9): Q33: Explain the scenarios., Q34: What did you find?, Q35: Is the Δσ = 0.1 × error relationship a finding?, Q36: Why does a lower SOH estimate slightly *reduce* energy?, Q37: Why is the effect so small?, Q38: What about positive bias, i.e. over-estimation?, Q39: Can you generalise "SOH error doesn't matter"?, Q40: What constraints does the EMS enforce? (+1 more)

### Community 68 - "TASK 3: SOH ESTIMATION ERROR SENSITIVITY — FINAL REPORT"
Cohesion: 0.22
Nodes (8): 1. Question, 2. Setup, 3. Results, 4. Findings, 5. Interpretation and Limits, 6. Verification (9 Dec 2026), 7. Files in This Folder, TASK 3: SOH ESTIMATION ERROR SENSITIVITY — FINAL REPORT

### Community 69 - "Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV""
Cohesion: 0.22
Nodes (8): 1. Verdict in one paragraph, 3. Major methodological issues — say them yourselves before the examiner does, 4. Where you are genuinely strong — lead with this, 5. What to do tonight (priority order, ~3–4 h), 6. Improvements for Project-II, 7. Likely examiner questions, with honest answers, Reviewer Report — "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV", Update, 8 Dec 2026: C2 and C4 fixed (branch `fix/true-soh-reward-constraints`)

### Community 70 - "3. Documentation"
Cohesion: 0.25
Nodes (8): 2. Validation and Testing, 3. Documentation, ✓ Comparison Experiment Script, ✓ Integration Validation Test, ✓ Phase 3B Preflight Report, ✓ Phase 3B Readiness Report, ✓ Phase 3B Results Report, What Was Delivered

### Community 71 - "test_training_loop.py"
Cohesion: 0.36
Nodes (7): build_initial_history(), build_test_cycle(), main(), ndarray, Phase 3E.3 — Training-loop validation. Validates the complete interaction and…, Deterministic short driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Initial zero-padded history.

### Community 72 - ".calculate_operating_point"
Cohesion: 0.25
Nodes (4): Calculate motor speed from vehicle speed. N_motor = N_wheel * gear_ratio, Distribute required wheel torque between the two motors. sigma_tor = fraction…, Calculate the complete motor operating point., Convert vehicle speed to wheel rotational speed. N_wheel = v / R * 60 / (2*pi)

### Community 73 - "Verified numbers (generated — do not edit by hand)"
Cohesion: 0.25
Nodes (7): b3 hybrid CNN-TCN-LSTM-Attention under LOBO (earlier pipeline, no feature scaling), BMS SOH trace fed to the EMS (`data/bms_soh_trace.npz`), Dataset (NASA PCoE, 20-cycle windows), Overall (mean over runs), Task 1 — leave-one-battery-out, mean over seeds, Task 3 — post-fix sensitivity (vs TRUE_SOH), Verified numbers (generated — do not edit by hand)

### Community 74 - "TASK 2: BMS-EMS INTEGRATION - PRESENTATION CONTENT"
Cohesion: 0.25
Nodes (8): APPENDIX: Supporting Data, SLIDE 1: Integration Objective & Architecture, SLIDE 2: BMS-to-EMS Data Interface, SLIDE 3: True vs Estimated SOH Separation, SLIDE 4: Integration Verification & Testing, SLIDE 5: Matched Experiment Results, SLIDE 6: Limitations, Conclusions & Future Work, TASK 2: BMS-EMS INTEGRATION - PRESENTATION CONTENT

### Community 75 - "TASK 1: BMS VALIDATION — PRESENTATION CONTENT"
Cohesion: 0.29
Nodes (6): SLIDE 1: Objective and Protocol, SLIDE 2: Results per Held-Out Cell, SLIDE 3: The B0006 Failure, SLIDE 4: The b3 Model under LOBO, SLIDE 5: Conclusions, TASK 1: BMS VALIDATION — PRESENTATION CONTENT

### Community 76 - "assemble_results.py"
Cohesion: 0.38
Nodes (6): load_all_raw_results(), main(), Assemble Results from Raw Individual Experiment Files Combines incremental…, Load all individual experiment results., Check completeness of results., validate_results()

### Community 77 - "model_comparison.py"
Cohesion: 0.52
Nodes (6): load_results(), main(), plot_average_metrics(), plot_metric(), print_comparison(), save_comparison()

### Community 78 - "generate_bms_trace.py"
Cohesion: 0.38
Nodes (6): generate_bms_soh_trace(), main(), Phase 3B — Generate BMS SOH Prediction Trace Uses the trained CNN-TCN-LSTM-…, Save BMS trace to file., Generate BMS SOH prediction trace from NASA battery data. Parameters ----------…, save_trace()

### Community 79 - "6. TASK 3: SOH ERROR SENSITIVITY"
Cohesion: 0.29
Nodes (7): 6.1 Objective and Question, 6.2 Design (`ems_yash/hev-rl-project/run_task3_fixed.py`), 6.3 Results, 6.4 Findings, 6.5 Interpretation, 6.6 Limitations of Task 3, 6. TASK 3: SOH ERROR SENSITIVITY

### Community 80 - "TASK 1: BMS VALIDATION — FINAL STATUS"
Cohesion: 0.33
Nodes (5): Hand-off to Task 2, Headline Results, Status, TASK 1: BMS VALIDATION — FINAL STATUS, Withdrawn Claims

### Community 81 - "generate_plots.py"
Cohesion: 0.60
Nodes (5): main(), plot_actual_vs_predicted(), plot_cross_validation(), plot_prediction_error(), plot_training_history()

### Community 82 - "graphify reference: query, path, explain"
Cohesion: 0.33
Nodes (5): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal

### Community 83 - "7. Recommended Phase 3B Experimental Configuration"
Cohesion: 0.33
Nodes (6): 7.1 OPTION A: Train DDPG-GRU-SA Locally (RECOMMENDED), 7.2 OPTION B: Implement Simple Health-Aware Policy, 7.3 OPTION C: Abandon DDPG, Use Existing Rule-Based Policy (if available), 7.4 OPTION D: Random Actor (NOT RECOMMENDED), 7.5 Final Recommendation, 7. Recommended Phase 3B Experimental Configuration

### Community 84 - "BiasedSOHTraceAdapter"
Cohesion: 0.33
Nodes (3): BiasedSOHTraceAdapter, Wrapper that applies bias to SOH trace., Get biased SOH value.

### Community 85 - "test_ddpg_agent.py"
Cohesion: 0.53
Nodes (5): main(), make_batch(), networks_different(), networks_identical(), Phase 3C — DDPG Agent Validation

### Community 86 - "extract_wltc.py"
Cohesion: 0.53
Nodes (5): create_dataframe(), load_wltc_class3b(), main(), Load the JRC WLTC Class 3b velocity trace., validate_wltc()

### Community 87 - "MotorHealthState"
Cohesion: 0.33
Nodes (5): BatteryHealthState, MotorHealthState, Dynamic motor health state., Reset all health states to fresh-component condition., Dynamic battery health state.

### Community 88 - ".calculate"
Cohesion: 0.33
Nodes (4): MotorPowerResult, Calculated motor power quantities., Convert rotational speed from rpm to rad/s., Calculate mechanical and electrical motor power. Positive torque: P_elec =…

### Community 89 - "FIGURE INDEX"
Cohesion: 0.33
Nodes (5): AI-Enabled BMS–EMS Interface: Health-Aware Energy Management, FIGURE INDEX, Figures Not Yet Produced, Reading Notes, Style

### Community 90 - "BACKUP SLIDES"
Cohesion: 0.33
Nodes (6): BACKUP 1: NASA DATASET, BACKUP 2: RIDGE ON B0006, BACKUP 3: POLICY AND REWARD, BACKUP 4: VERIFICATION RUN (9 Dec 2026), BACKUP 5: FULL TASK 3 TABLE, BACKUP SLIDES

### Community 91 - "13. APPENDICES"
Cohesion: 0.33
Nodes (6): 13. APPENDICES, Appendix A — Numbers, Appendix B — Figures, Appendix C — Code Map, Appendix D — Reproduce, Appendix E — Abbreviations

### Community 92 - "1. INTRODUCTION"
Cohesion: 0.33
Nodes (6): 1.1 Background and Motivation, 1.2 Problem Statement, 1.3 Research Objectives, 1.4 Scope, 1.5 Contributions, 1. INTRODUCTION

### Community 93 - "TASK 3: SOH ESTIMATION ERROR SENSITIVITY — SUMMARY"
Cohesion: 0.33
Nodes (5): Conclusion, Research Question, Results, Setup, TASK 3: SOH ESTIMATION ERROR SENSITIVITY — SUMMARY

### Community 94 - "10. Proposed Metrics"
Cohesion: 0.40
Nodes (5): 10.1 SOH Estimation Quality, 10.2 EMS Performance Comparison, 10.3 Action Sensitivity, 10.4 Interpretation Targets, 10. Proposed Metrics

### Community 95 - "11. Blockers and Mitigation"
Cohesion: 0.40
Nodes (5): 11.1 BLOCKER 1: No Trained Checkpoint, 11.2 BLOCKER 2: No Paper b1.pdf, 11.3 BLOCKER 3: EMS-BMS Time Mismatch, 11.4 BLOCKER 4: BMS Prediction Uncertainty, 11. Blockers and Mitigation

### Community 96 - "1. EMS Policy Status"
Cohesion: 0.40
Nodes (5): 1.1 Checkpoint Search Results, 1.2 Agent Architecture (Exists but Untrained), 1.3 Training Infrastructure, 1.4 Policy Status Classification, 1. EMS Policy Status

### Community 97 - "3. BMS Model and Dataset Requirements"
Cohesion: 0.40
Nodes (5): 3.1 BMS Model Architecture, 3.2 NASA Dataset, 3.3 Valid BMS SOH Trace Generation, 3.4 EMS-BMS Time Alignment Strategy, 3. BMS Model and Dataset Requirements

### Community 98 - "6. Problems with Fixed Action for Phase 3B"
Cohesion: 0.40
Nodes (5): 6.1 Scientific Invalidity, 6.2 What Fixed Action Actually Tests, 6.3 Consequence of Proceeding with Fixed Action, 6.4 Minimum Requirement for Valid Phase 3B, 6. Problems with Fixed Action for Phase 3B

### Community 99 - "1. Core Integration Components"
Cohesion: 0.40
Nodes (5): 1. Core Integration Components, ✓ BMS_ESTIMATED Mode, ✓ BMS SOH Trace Generation, ✓ Health-Aware Deterministic Policy, ✓ SOH Trace Adapter

### Community 100 - "File Inventory"
Cohesion: 0.40
Nodes (5): Data Files Created (1), Documentation Created (3), File Inventory, Files Modified (3), New Files Created (5)

### Community 101 - "Quick Reference"
Cohesion: 0.40
Nodes (5): Expected Result, Key Files, Key Metrics, Quick Reference, Run Validation Test

### Community 102 - "test_integrated_health.py"
Cohesion: 0.50
Nodes (4): build_powertrain(), main(), Phase 2D + Phase 2E integration validation. Validates that the integrated…, Build the integrated powertrain using the processed motor maps.

### Community 103 - "AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV"
Cohesion: 0.40
Nodes (4): AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV, DEFENSE PRESENTATION (slide content + speaker notes), SLIDE 9: TASK 2 — INTERFACE, Speaker Notes

### Community 104 - "7. COMBINED DISCUSSION"
Cohesion: 0.40
Nodes (5): 7.1 End-to-End Chain, 7.2 Answer to the Research Question, 7.3 Relation to the Base Papers, 7.4 Numerical Summary, 7. COMBINED DISCUSSION

### Community 105 - "9. LIMITATIONS"
Cohesion: 0.40
Nodes (5): 9.1 Task 1, 9.2 Task 2, 9.3 Task 3, 9.4 Overall, 9. LIMITATIONS

### Community 106 - "VIVA Q&A PREPARATION GUIDE"
Cohesion: 0.40
Nodes (4): AI-Enabled BMS–EMS Interface: Health-Aware Energy Management, DEFENSE TIPS, QUICK REFERENCE: KEY NUMBERS, VIVA Q&A PREPARATION GUIDE

### Community 107 - "2. Critical errors — must fix before the defense"
Cohesion: 0.40
Nodes (5): 2. Critical errors — must fix before the defense, C1. The per-battery Task 1 table is wrong; "LSTM is robust on B0006" is false, C3. The BMS trace is in-sample, mislabelled, and its time axis is wrong, C4. The vehicle description in the report and slides is wrong, C5. "Δσ ≈ 0.1 × ΔSOH" is not a finding

### Community 108 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 109 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 110 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 111 - "13. Recommended Next Steps"
Cohesion: 0.50
Nodes (4): 13.1 OPTION A: Train First, Then Phase 3B (RECOMMENDED), 13.2 OPTION B: Proof-of-Concept with Heuristic Policy, 13.3 OPTION C: Delay Phase 3B (SAFEST), 13. Recommended Next Steps

### Community 112 - "15. Summary: Phase 3B Readiness"
Cohesion: 0.50
Nodes (4): 15.1 Ready, 15.2 Not Ready, 15.3 Verdict, 15. Summary: Phase 3B Readiness

### Community 113 - "2. Action/SOH Dependency Trace"
Cohesion: 0.50
Nodes (4): 2.1 Complete Data Flow, 2.2 SOH Influence Points, 2.3 Critical Observation, 2. Action/SOH Dependency Trace

### Community 114 - "4. Paper Reference (b1.pdf)"
Cohesion: 0.50
Nodes (4): 4.1 Search Results, 4.2 Evidence from Code Comments, 4.3 Inferred Paper Information, 4. Paper Reference (b1.pdf)

### Community 115 - "8. Proposed Phase 3B Data Flow (WITH TRAINED ACTOR)"
Cohesion: 0.50
Nodes (4): 8.1 TRUE_PHYSICAL Mode, 8.2 BMS_ESTIMATED Mode, 8.3 Key Variables, 8. Proposed Phase 3B Data Flow (WITH TRAINED ACTOR)

### Community 116 - "Key Technical Achievements"
Cohesion: 0.50
Nodes (4): 1. Zero Data Leakage, 2. Timescale Bridging, 3. Minimal Integration Surface, Key Technical Achievements

### Community 117 - "Research Objectives Met"
Cohesion: 0.50
Nodes (4): ⚠ Blocked by Pre-Existing Issue, ✓ Primary Objectives, Research Objectives Met, ✓ Scientific Requirements

### Community 118 - "Testing Protocol"
Cohesion: 0.50
Nodes (4): BMS Trace Generation (Already Complete), SOH Trace Adapter Unit Tests, Testing Protocol, Validation Test

### Community 119 - "Validation Results Summary"
Cohesion: 0.50
Nodes (4): Results, Sample Data, Test Execution, Validation Results Summary

### Community 120 - "HEV Reinforcement Learning"
Cohesion: 0.50
Nodes (3): Environment, HEV Reinforcement Learning, Project Structure

### Community 123 - "2. LITERATURE AND RESEARCH GAP"
Cohesion: 0.50
Nodes (4): 2.1 SOH Estimation (base paper b3), 2.2 Health-Aware EMS (base paper b1), 2.3 Gap Addressed, 2. LITERATURE AND RESEARCH GAP

### Community 128 - "9. Proposed Validation Tests"
Cohesion: 0.67
Nodes (3): 9.1 Phase 3B Unit Tests, 9.2 Phase 3B Integration Tests, 9. Proposed Validation Tests

### Community 129 - "Performance Characteristics"
Cohesion: 0.67
Nodes (3): BMS Model, Integration Overhead, Performance Characteristics

### Community 130 - "Recommendations"
Cohesion: 0.67
Nodes (3): Future Enhancements, Immediate Next Steps, Recommendations

### Community 131 - "What This Enables"
Cohesion: 0.67
Nodes (3): Future Experiments (After Motor Map Fix), Immediate Capabilities, What This Enables

### Community 136 - "SLIDE 10: TASK 2 — THE LEAK AND ITS FIX"
Cohesion: 0.67
Nodes (3): SLIDE 10: TASK 2 — THE LEAK AND ITS FIX, Speaker Notes, Visual Content

### Community 137 - "SLIDE 11: TASK 2 — WHAT THE EMS ACTUALLY RECEIVES"
Cohesion: 0.67
Nodes (3): SLIDE 11: TASK 2 — WHAT THE EMS ACTUALLY RECEIVES, Speaker Notes, Visual Content

### Community 138 - "SLIDE 12: TASK 3 — DESIGN"
Cohesion: 0.67
Nodes (3): SLIDE 12: TASK 3 — DESIGN, Speaker Notes, Visual Content

### Community 139 - "SLIDE 13: TASK 3 — TORQUE SPLIT AND PHYSICAL SOH"
Cohesion: 0.67
Nodes (3): SLIDE 13: TASK 3 — TORQUE SPLIT AND PHYSICAL SOH, Speaker Notes, Visual Content

### Community 140 - "SLIDE 14: TASK 3 — ENERGY AND REWARD"
Cohesion: 0.67
Nodes (3): SLIDE 14: TASK 3 — ENERGY AND REWARD, Speaker Notes, Visual Content

### Community 141 - "SLIDE 15: ANSWER TO THE RESEARCH QUESTION"
Cohesion: 0.67
Nodes (3): SLIDE 15: ANSWER TO THE RESEARCH QUESTION, Speaker Notes, Visual Content

### Community 142 - "SLIDE 16: LIMITATIONS"
Cohesion: 0.67
Nodes (3): SLIDE 16: LIMITATIONS, Speaker Notes, Visual Content

### Community 143 - "SLIDE 17: FUTURE WORK"
Cohesion: 0.67
Nodes (3): SLIDE 17: FUTURE WORK, Speaker Notes, Visual Content

### Community 144 - "SLIDE 18: CONCLUSION AND QUESTIONS"
Cohesion: 0.67
Nodes (3): SLIDE 18: CONCLUSION AND QUESTIONS, Speaker Notes, Visual Content

### Community 145 - "SLIDE 1: TITLE"
Cohesion: 0.67
Nodes (3): SLIDE 1: TITLE, Speaker Notes, Visual Content

### Community 146 - "SLIDE 2: MOTIVATION AND PROBLEM"
Cohesion: 0.67
Nodes (3): SLIDE 2: MOTIVATION AND PROBLEM, Speaker Notes, Visual Content

### Community 147 - "SLIDE 3: GAPS AND CONTRIBUTIONS"
Cohesion: 0.67
Nodes (3): SLIDE 3: GAPS AND CONTRIBUTIONS, Speaker Notes, Visual Content

### Community 148 - "SLIDE 4: SYSTEM ARCHITECTURE"
Cohesion: 0.67
Nodes (3): SLIDE 4: SYSTEM ARCHITECTURE, Speaker Notes, Visual Content

### Community 149 - "SLIDE 5: TASK 1 — SETUP"
Cohesion: 0.67
Nodes (3): SLIDE 5: TASK 1 — SETUP, Speaker Notes, Visual Content

### Community 150 - "SLIDE 6: TASK 1 — RESULTS"
Cohesion: 0.67
Nodes (3): SLIDE 6: TASK 1 — RESULTS, Speaker Notes, Visual Content

### Community 151 - "SLIDE 7: TASK 1 — THE B0006 FAILURE"
Cohesion: 0.67
Nodes (3): SLIDE 7: TASK 1 — THE B0006 FAILURE, Speaker Notes, Visual Content

### Community 152 - "SLIDE 8: TASK 1 — THE b3 MODEL UNDER LOBO"
Cohesion: 0.67
Nodes (3): SLIDE 8: TASK 1 — THE b3 MODEL UNDER LOBO, Speaker Notes, Visual Content

## Knowledge Gaps
- **676 isolated node(s):** `graphify`, `For /graphify add`, `For --watch`, `Step 6b - Wiki (only if --wiki flag)`, `Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag)` (+671 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1134 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SOHTraceAdapter` connect `SOHTraceAdapter` to `run_task3_sensitivity_complete.py`, `numpy`, `HealthDegradationModel`, `Phase 3B Readiness Report`, `baseline_compare_soh.py`, `run_task3_fixed.py`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Why does `EnergyManagementEnv` connect `EnergyManagementEnv` to `PhysicalConstraintChecker`, `SOHTraceAdapter`, `run_task3_sensitivity_complete.py`, `test_training_loop.py`, `numpy`, `.step`, `IntegratedPowertrain`, `DDPGAgent`, `Phase 3B Readiness Report`, `._build_state`, `IntegratedPowertrainParameters`, `WuReward`, `test_end_to_end.py`, `test_full_episode.py`, `baseline_compare_soh.py`, `run_task3_fixed.py`, `.__init__`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Why does `SOHSource` connect `SOHTraceAdapter` to `EnergyManagementEnv`, `HealthDegradationModel`, `IntegratedPowertrain`, `baseline_compare_soh.py`, `run_task3_fixed.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `IntegratedPowertrain` (e.g. with `DDPGAgent` and `calculate_wheel_torque()`) actually correct?**
  _`IntegratedPowertrain` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 8 inferred relationships involving `EnergyManagementEnv` (e.g. with `10.1 Recommended Implementation Order` and `Components Implemented`) actually correct?**
  _`EnergyManagementEnv` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `HealthDegradationModel` (e.g. with `BMSHealthInterface` and `Task3HealthInterface`) actually correct?**
  _`HealthDegradationModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `graphify`, `For /graphify add`, `For --watch` to the rest of the system?**
  _676 weakly-connected nodes found - possible documentation gaps or missing edges._