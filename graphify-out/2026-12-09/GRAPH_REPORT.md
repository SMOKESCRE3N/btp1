# Graph Report - btp_kaam  (2026-09-22)

## Corpus Check
- 146 files · ~182,427 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 48 file(s) not represented in the graph (top: .npz 15, .csv 15, .zip 6)

## Summary
- 684 nodes · 1351 edges · 59 communities (43 shown, 16 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 66 edges (avg confidence: 0.94)
- Token cost: 188,948 input · 0 output

## Community Hubs (Navigation)
- Battery SOH Training & Model Architecture
- HEV Environment & Constraints
- Ablation Study Architectures
- NASA Battery Datasets
- Battery Health Degradation Model
- Battery Electrical Model
- Integrated Powertrain System
- DDPG Actor-Critic Networks
- Visualization Scripts
- Dual Motor Model
- Vehicle Dynamics Rationale
- Dataset Processing Pipeline
- Actor Network Implementation
- Documentation & README
- Constraint Framework
- DDPG Agent Core
- Replay Buffer Testing
- Sequence Building & Summary
- History Encoder
- Action Feasibility Testing
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50

## God Nodes (most connected - your core abstractions)
1. `IntegratedPowertrain` - 49 edges
2. `EnergyManagementEnv` - 27 edges
3. `DDPGAgent` - 24 edges
4. `HealthDegradationModel` - 22 edges
5. `default_motor_map_paths()` - 22 edges
6. `BatteryElectricalModel` - 21 edges
7. `VehicleDynamics` - 20 edges
8. `HistoricalReplayBuffer` - 17 edges
9. `IntegratedPowertrainParameters` - 17 edges
10. `CNNTCNLSTMAttention` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Battery Health Prediction System` --semantically_similar_to--> `HEV Reinforcement Learning Project`  [INFERRED] [semantically similar]
  battery-health-cnn-tcn-lstm/README.md → ems(y)/hev-rl-project/README.md
- `Actor` --uses--> `HistoryEncoder`  [INFERRED]
  ems(y)/hev-rl-project/src/agent/actor.py → ems(y)/hev-rl-project/src/agent/history_encoder.py
- `DDPGAgent` --uses--> `Actor`  [INFERRED]
  ems(y)/hev-rl-project/src/agent/ddpg_agent.py → ems(y)/hev-rl-project/src/agent/actor.py
- `main()` --uses--> `Actor`  [INFERRED]
  ems(y)/hev-rl-project/src/agent/test_networks.py → ems(y)/hev-rl-project/src/agent/actor.py
- `Critic` --uses--> `HistoryEncoder`  [INFERRED]
  ems(y)/hev-rl-project/src/agent/critic.py → ems(y)/hev-rl-project/src/agent/history_encoder.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Standard EPA Driving Cycles** — ems_y_hev_rl_project_data_raw_ftp75_raw_ftp75_cycle, ems_y_hev_rl_project_data_raw_hwfet_raw_hwfet_cycle, ems_y_hev_rl_project_data_raw_udds_raw_udds_cycle [EXTRACTED 1.00]
- **Battery Data Preprocessing Pipeline** — battery_health_cnn_tcn_lstm_readme_savitzky_golay_smoothing, battery_health_cnn_tcn_lstm_readme_voltage_interpolation, battery_health_cnn_tcn_lstm_readme_electrochemical_features [EXTRACTED 1.00]
- **Ablation Study Architecture Variants** — cnn_only_architecture, cnn_lstm_architecture, cnn_tcn_lstm_architecture, full_model_with_attention [EXTRACTED 1.00]
- **Battery Test Dataset Collection** — battery_b0005_dataset, battery_b0006_dataset, battery_b0007_dataset, battery_b0018_dataset [EXTRACTED 1.00]
- **Cross-Validation Experimental Setup** — leave_one_battery_out_cv, battery_b0005_dataset, battery_b0006_dataset, battery_b0007_dataset, battery_b0018_dataset [EXTRACTED 1.00]

## Communities (59 total, 16 thin omitted)

### Community 0 - "Battery SOH Training & Model Architecture"
Cohesion: 0.07
Nodes (28): main(), LSTMBaseline, main(), train_and_test(), Trainer, main(), train_and_test(), main() (+20 more)

### Community 1 - "HEV Environment & Constraints"
Cohesion: 0.06
Nodes (37): ConstraintParameters, ConstraintResult, PhysicalConstraintChecker, Evaluate all physical constraints. All speed and torque limits are evaluated…, Physical boundary conditions from Wu et al. (2024)., Result of evaluating all physical constraints., Evaluate the physical boundary conditions defined by Wu et al., EnergyManagementEnv (+29 more)

### Community 2 - "Ablation Study Architectures"
Cohesion: 0.10
Nodes (13): AdditiveAttention, CNNBlock, CNNLSTM, CNNOnly, CNNTCNLSTM, FullModel, main(), Regressor (+5 more)

### Community 3 - "NASA Battery Datasets"
Cohesion: 0.10
Nodes (35): Battery B0005 Dataset, Battery B0006 Dataset, Battery B0007 Dataset, Battery B0018 Dataset, CNN-LSTM Architecture, CNN Only Architecture, CNN-TCN-LSTM Architecture, CNN-TCN-LSTM-Attention Model (+27 more)

### Community 4 - "Battery Health Degradation Model"
Cohesion: 0.09
Nodes (17): BatteryHealthState, HealthDegradationModel, MotorHealthState, Dynamic motor health state., Battery + dual-motor health model. Battery: Uses C-rate and internal battery…, Calculate absolute battery C-rate. c = |I| / Qbat, Obtain B(c) by linear interpolation of the explicitly available tabulated…, Wu et al. Eq. (6): Ea(c) = 31700 - 370.3*c (+9 more)

### Community 5 - "Battery Electrical Model"
Cohesion: 0.14
Nodes (9): Direction, BatteryElectricalModel, Research-grade 2-RC battery electrical model for the Wu et al. BEV EMS lineage.…, Battery electrical power under Wu convention. Positive = charging, negative =…, Solve P_batt = V_t * I for current. P_batt > 0 = charging. P_batt < 0 =…, Wu-sign-convention 2-RC battery model., approx(), main() (+1 more)

### Community 6 - "Integrated Powertrain System"
Cohesion: 0.13
Nodes (13): Integrated vehicle + dual-motor + battery powertrain model. Phase 2D --------…, MotorEfficiencyMap, Path, Motor efficiency-map lookup for the dual-motor BEV plant. The numerical contour…, Return efficiency as a fraction between 0 and 1., 2-D motor efficiency lookup from digitized contour data., Return motor efficiency in percent. Positive torque corresponds to motoring…, MotorPowerModel (+5 more)

### Community 7 - "DDPG Actor-Critic Networks"
Cohesion: 0.17
Nodes (18): Actor, Critic, device, map_action(), ndarray, Map normalized Actor action to feasible physical sigma_tor. Formula: sigma_tor…, main(), Phase 3E.4F-2 — DDPG feasible-action learning-path validation. Purpose -------… (+10 more)

### Community 8 - "Visualization Scripts"
Cohesion: 0.19
Nodes (3): matplotlib_pyplot, pandas, pathlib

### Community 9 - "Dual Motor Model"
Cohesion: 0.13
Nodes (13): DualMotorModel, DualMotorParameters, MotorParameters, Calculate motor speed from vehicle speed. N_motor = N_wheel * gear_ratio, Distribute required wheel torque between the two motors. sigma_tor = fraction…, Calculate the complete motor operating point., Parameters of one drive motor., Parameters of the complete dual-motor BEV. (+5 more)

### Community 10 - "Vehicle Dynamics Rationale"
Cohesion: 0.14
Nodes (11): Calculate road grade force., Calculate force required for vehicle acceleration., Calculate all longitudinal force components. Returns a dictionary containing…, Calculate required wheel torque. T_d = F_total * R, Longitudinal vehicle dynamics model. All internal velocity calculations use…, Convert velocity from km/h to m/s., Convert velocity from m/s to km/h., Calculate required acceleration. a = (v_target(t+1) - v(t)) / dt (+3 more)

### Community 11 - "Dataset Processing Pipeline"
Cohesion: 0.19
Nodes (11): main(), process_battery(), get_discharge_cycles(), load_battery(), calculate_derivative(), extract_features(), interpolate_voltage_domain(), smooth_signal() (+3 more)

### Community 12 - "Actor Network Implementation"
Cohesion: 0.19
Nodes (10): copy, Actor network for DDPG-GRU-SA. Architecture: historical state-action sequence ↓…, Critic network for DDPG-GRU-SA. Architecture: historical state-action sequence…, Phase 3C — DDPG Agent DDPG implementation for the DDPG-GRU-SA controller.…, GRU + self-attention history encoder. Pipeline: history ↓ GRU(50) ↓ Self-…, Recurrent history encoder for DDPG-GRU-SA. Wu et al. (2024): Historical…, Self-attention block for DDPG-GRU-SA. The attention mechanism follows: Hs =…, Phase 3A — DDPG-GRU-SA network validation. Validates: 1. GRU input/output… (+2 more)

### Community 13 - "Documentation & README"
Cohesion: 0.14
Nodes (16): NASA Li-ion Battery Aging Dataset, Battery Health Prediction System, CNN-TCN-LSTM-Attention Architecture, Cross-Battery Generalization, Electrochemical Features (dQ/dV, dV/dQ, dI/dV), Leave-One-Battery-Out Cross-Validation, Savitzky-Golay Smoothing, State of Health (SOH) Estimation (+8 more)

### Community 14 - "Constraint Framework"
Cohesion: 0.14
Nodes (10): dataclasses, Phase 3D.6 — Physical constraint handling. Reference: C. Wu et al., "Health-…, Dual-motor model for the BEV plant. Based on: C. Wu et al., Journal of Power…, Phase 3D.4 — Wu et al. (2024) reward function. Reference: C. Wu et al.,…, Phase 3D — Gymnasium RL Environment Wraps the validated integrated powertrain…, Vehicle longitudinal dynamics for the dual-motor BEV plant. Based on the…, gymnasium, math (+2 more)

### Community 15 - "DDPG Agent Core"
Cohesion: 0.20
Nodes (10): DDPGAgent, Perform one Critic update. Bellman target: y = r + gamma * (1-done) *…, Perform one Actor update. DDPG objective: maximize Q(s, Actor(s)) Therefore the…, DDPG agent for the GRU + Self-Attention architecture. Paper-aligned…, Soft-update target parameters: theta_target = tau * theta_source + (1-tau) *…, Soft-update both target networks., Perform one complete DDPG update., Mini-batch returned by the historical replay buffer. (+2 more)

### Community 16 - "Replay Buffer Testing"
Cohesion: 0.18
Nodes (13): build_powertrain(), calculate_sigma_min(), calculate_sigma_min_from_transition(), calculate_wheel_torque(), main(), Phase 3E.4F-3 — Replay / target-action information audit. Purpose -------…, Find the smallest feasible physical sigma_tor. Uses the validated production…, Complete reconstruction from immediate transition information. (+5 more)

### Community 17 - "Sequence Building & Summary"
Cohesion: 0.21
Nodes (9): main(), create_sequences(), load_and_sequence(), Phase 3B — Historical Replay Buffer Implements sequence-aware replay for DDPG-…, main(), make_history(), Phase 3B — Historical Replay Buffer Validation, Convert two scalar identifiers into a [2, 7] history. Each row represents:… (+1 more)

### Community 18 - "History Encoder"
Cohesion: 0.15
Nodes (9): Tensor, Encode historical state-action sequences using a GRU., Parameters ---------- history: Tensor with shape [batch, sequence_length,…, RecurrentEncoder, Tensor, Single self-attention block., Parameters ---------- x: [batch, sequence_length, hidden_dim] Returns -------…, SelfAttention (+1 more)

### Community 19 - "Action Feasibility Testing"
Cohesion: 0.25
Nodes (12): build_test_cycle(), calculate_wheel_torque(), evaluate_action(), find_sigma_min(), main(), ndarray, Phase 3E.4C — Action-feasibility strategy experiment. Purpose: Compare three…, Find the smallest feasible sigma in [0, 1]. Uses the validated motor operating-… (+4 more)

### Community 20 - "Community 20"
Cohesion: 0.23
Nodes (10): Calculate the minimum feasible physical torque split. Parameters ----------…, build_test_cycle(), find_sigma_min(), main(), map_actor_action(), ndarray, Phase 3E.4E — Feasibility-aware action-mapping interface validation. Purpose:…, default_motor_map_paths() (+2 more)

### Community 21 - "Community 21"
Cohesion: 0.21
Nodes (8): Compute the Wu et al. reward for one environment transition. State ordering:…, Reward coefficients from Wu et al. (2024), Eq. (25)., Implementation of the reward function from Wu et al. (2024). The reward is…, RewardParameters, WuReward, main(), Phase 3D.4 — Reward function validation. Validates the implementation of Wu et…, src_environment_reward

### Community 22 - "Community 22"
Cohesion: 0.20
Nodes (6): HistoricalReplayBuffer, device, ndarray, Store one transition., Randomly sample a mini-batch., Sequence-aware replay buffer for DDPG-GRU-SA. Parameters ---------- capacity :…

### Community 23 - "Community 23"
Cohesion: 0.27
Nodes (9): build_test_cycle(), calculate_wheel_torque(), find_feasible_sigma_interval(), main(), ndarray, Phase 3E.4A — Motor operating-point feasibility audit. Purpose: Determine which…, Same deterministic validation cycle used in Phase 3E. Columns: [time_s,…, Calculate the wheel torque required for one cycle transition. (+1 more)

### Community 24 - "Community 24"
Cohesion: 0.29
Nodes (9): build_test_cycle(), calculate_wheel_torque(), find_sigma_min(), main(), map_actor_action(), ndarray, Phase 3E.4D — Feasibility-aware action mapping validation. Purpose: Validate…, Map normalized Actor action [0, 1] to feasible sigma_tor. sigma = sigma_min + a… (+1 more)

### Community 25 - "Community 25"
Cohesion: 0.31
Nodes (8): build_history(), build_test_cycle(), main(), ndarray, Phase 3E.1 — RL environment / agent end-to-end smoke test. Validates the…, Small deterministic driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Create zero-padded initial history., src_agent_replay_buffer

### Community 26 - "Community 26"
Cohesion: 0.31
Nodes (8): build_initial_history(), build_test_cycle(), main(), ndarray, Phase 3E.2 — Full episode rollout validation. Validates that the DDPG-GRU-SA…, Deterministic driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Return the zero-padded initial history., src_agent_ddpg_agent

### Community 27 - "Community 27"
Cohesion: 0.28
Nodes (8): build_test_cycle(), main(), ndarray, Phase 3E.4B — Geared torque-capability validation. Purpose: Validate motor-…, IntegratedPowertrainParameters, Configuration for the complete Phase 2D plant., main(), src_environment_integrated_powertrain

### Community 28 - "Community 28"
Cohesion: 0.28
Nodes (7): BatteryHealthParameters, MotorHealthParameters, Phase 2E — Battery and Motor Health / Degradation Model Source: Wu et al.,…, Parameters for the energy-throughput battery aging model., Parameters for the motor cumulative-loss-ratio model., main(), Phase 2E — Health / Degradation Model Validation

### Community 29 - "Community 29"
Cohesion: 0.36
Nodes (7): build_initial_history(), build_test_cycle(), main(), ndarray, Phase 3E.3 — Training-loop validation. Validates the complete interaction and…, Deterministic short driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Initial zero-padded history.

### Community 30 - "Community 30"
Cohesion: 0.36
Nodes (7): build_initial_history(), build_test_cycle(), main(), ndarray, Phase 3E.4 — Multi-episode training stability validation. Purpose: Validate…, Deterministic short driving cycle. Columns: [time_s, velocity_kmh, slope_rad], Initial zero-padded historical state-action sequence.

### Community 31 - "Community 31"
Cohesion: 0.52
Nodes (6): load_results(), main(), plot_average_metrics(), plot_metric(), print_comparison(), save_comparison()

### Community 32 - "Community 32"
Cohesion: 0.29
Nodes (4): HistoryEncoder, Tensor, Encode L-step state-action history., history: [batch, L, state_dim + action_dim] returns: [batch, hidden_dim]

### Community 33 - "Community 33"
Cohesion: 0.60
Nodes (5): main(), plot_actual_vs_predicted(), plot_cross_validation(), plot_prediction_error(), plot_training_history()

### Community 34 - "Community 34"
Cohesion: 0.53
Nodes (5): main(), make_batch(), networks_different(), networks_identical(), Phase 3C — DDPG Agent Validation

### Community 35 - "Community 35"
Cohesion: 0.53
Nodes (5): create_dataframe(), load_wltc_class3b(), main(), Load the JRC WLTC Class 3b velocity trace., validate_wltc()

### Community 36 - "Community 36"
Cohesion: 0.33
Nodes (4): MotorPowerResult, Calculated motor power quantities., Convert rotational speed from rpm to rad/s., Calculate mechanical and electrical motor power. Positive torque: P_elec =…

### Community 37 - "Community 37"
Cohesion: 0.40
Nodes (4): _map_numpy(), _map_torch(), Tensor, Phase 3E.4F-1 — Feasibility-aware action mapper. Maps the Actor's normalized…

### Community 38 - "Community 38"
Cohesion: 0.50
Nodes (4): build_powertrain(), main(), Phase 2D + Phase 2E integration validation. Validates that the integrated…, Build the integrated powertrain using the processed motor maps.

### Community 39 - "Community 39"
Cohesion: 0.50
Nodes (3): no_grad, Tensor, Select an action from the Actor. Actor output is already constrained to [0, 1]…

### Community 40 - "Community 40"
Cohesion: 0.50
Nodes (3): PowertrainStepResult, Advance the complete physical plant by one timestep. Parameters ----------…, Complete result from one integrated simulation step.

### Community 42 - "Community 42"
Cohesion: 0.67
Nodes (3): Ablation Study Results, B0005 Ablation Prediction Chart, B0006 Ablation Prediction Chart

### Community 45 - "Community 45"
Cohesion: 0.67
Nodes (3): build_inputs(), Tensor, Build deterministic synthetic DDPG inputs. Returns ------- history: [B, L, 7]…

## Knowledge Gaps
- **23 isolated node(s):** `Graphify Skill`, `Extraction Specification`, `CNN-TCN-LSTM-Attention Architecture`, `State of Health (SOH) Estimation`, `Cross-Battery Generalization` (+18 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 247 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `IntegratedPowertrain` connect `Action Feasibility Testing` to `HEV Environment & Constraints`, `Battery Health Degradation Model`, `Battery Electrical Model`, `Integrated Powertrain System`, `DDPG Actor-Critic Networks`, `Dual Motor Model`, `Vehicle Dynamics Rationale`, `Actor Network Implementation`, `Constraint Framework`, `DDPG Agent Core`, `Replay Buffer Testing`, `Community 20`, `Community 23`, `Community 24`, `Community 27`, `Community 28`, `Community 38`, `Community 40`, `Community 41`?**
  _High betweenness centrality (0.189) - this node is a cross-community bridge._
- **Why does `EnergyManagementEnv` connect `HEV Environment & Constraints` to `Community 41`, `Constraint Framework`, `Action Feasibility Testing`, `Community 21`, `Community 25`, `Community 26`, `Community 27`, `Community 29`, `Community 30`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Why does `HealthDegradationModel` connect `Battery Health Degradation Model` to `Action Feasibility Testing`, `Community 28`, `Integrated Powertrain System`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `IntegratedPowertrain` (e.g. with `DDPGAgent` and `calculate_wheel_torque()`) actually correct?**
  _`IntegratedPowertrain` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 4 inferred relationships involving `EnergyManagementEnv` (e.g. with `PhysicalConstraintChecker` and `IntegratedPowertrain`) actually correct?**
  _`EnergyManagementEnv` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Graphify Skill`, `Extraction Specification`, `CNN-TCN-LSTM-Attention Architecture` to the rest of the system?**
  _23 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Battery SOH Training & Model Architecture` be split into smaller, more focused modules?**
  _Cohesion score 0.0701484895033282 - nodes in this community are weakly interconnected._