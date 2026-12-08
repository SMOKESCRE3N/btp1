"""
Task 3: SOH Error Sensitivity Analysis - Complete Implementation

Executes controlled SOH error scenarios with matched experimental conditions.

Scenarios:
  A. TRUE_SOH: EMS receives physical SOH (baseline)
  B. LSTM_SOH: EMS receives BMS LSTM predictions
  C. NEGATIVE_BIAS_1PP: EMS receives SOH_est - 0.01
  D. NEGATIVE_BIAS_3PP: EMS receives SOH_est - 0.03
  E. NEGATIVE_BIAS_5PP: EMS receives SOH_est - 0.05

Critical Design:
  - Physical battery ALWAYS uses SOH_true (all scenarios)
  - Only EMS observation receives scenario-specific SOH
  - Identical initial conditions across all scenarios
  - Deterministic health-aware policy isolates SOH effect

Usage:
  cd ems_yash/hev-rl-project
  python run_task3_sensitivity_complete.py
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from src.environment.rl_environment import EnergyManagementEnv
from src.agent.health_aware_policy import HealthAwareDeterministicPolicy
from src.bms_interface.task3_interface import Task3HealthInterface, SOHScenario
from src.bms_interface.soh_trace_adapter import SOHTraceAdapter
from src.environment.integrated_powertrain import IntegratedPowertrainParameters

# Output directory
OUTPUT_DIR = Path("../../results/task3_soh_error_sensitivity").resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Fixed initial conditions for matched experiment
INITIAL_SOC = 0.60
INITIAL_PHYSICAL_SOH = 1.00
VEHICLE_MASS_KG = 1800
BATTERY_CAPACITY_KWH = 50.0
TIMESTEP_SEC = 1.0

# Policy configuration
POLICY_BASE_SIGMA = 0.5
POLICY_SENSITIVITY = 0.1  # Note: Script has 0.1, policy file example shows 0.3

# Scenarios
SCENARIOS = [
    SOHScenario.TRUE_SOH,
    SOHScenario.LSTM_SOH,
    SOHScenario.NEGATIVE_BIAS_1PP,
    SOHScenario.NEGATIVE_BIAS_3PP,
    SOHScenario.NEGATIVE_BIAS_5PP,
]


def load_driving_cycle(cycle_name: str) -> np.ndarray:
    """
    Load driving cycle from CSV.

    Returns
    -------
    np.ndarray
        Shape (N, 3): [time_s, velocity_kmh, slope_rad]
    """
    cycle_path = project_root / "data" / "raw" / f"{cycle_name}_raw.csv"

    if not cycle_path.exists():
        raise FileNotFoundError(f"Cycle not found: {cycle_path}")

    df = pd.read_csv(cycle_path)

    # Parse velocity
    if 'velocity_kmh' in df.columns:
        velocity_kmh = df['velocity_kmh'].values
    elif 'velocity_mph' in df.columns:
        velocity_kmh = df['velocity_mph'].values * 1.60934
    elif 'speed_kmh' in df.columns:
        velocity_kmh = df['speed_kmh'].values
    else:
        # Assume second column is velocity
        velocity_kmh = df.iloc[:, 1].values
        # Check if it looks like mph (max < 100)
        if np.max(velocity_kmh) < 100:
            velocity_kmh *= 1.60934

    # Parse time
    if 'time_s' in df.columns:
        time_s = df['time_s'].values
    elif 'time' in df.columns:
        time_s = df['time'].values
    else:
        time_s = df.iloc[:, 0].values

    # Parse slope
    if 'slope_rad' in df.columns:
        slope_rad = df['slope_rad'].values
    else:
        slope_rad = np.zeros_like(time_s)

    cycle = np.column_stack([time_s, velocity_kmh, slope_rad])

    return cycle


def run_scenario_episode(
    env: EnergyManagementEnv,
    policy: HealthAwareDeterministicPolicy,
    scenario: SOHScenario
) -> Dict:
    """
    Run one complete episode and collect comprehensive metrics.

    Returns
    -------
    dict
        Episode results with all required metrics
    """

    print(f"\n{'='*70}")
    print(f"Running: {scenario.value}")
    print(f"{'='*70}")

    # Reset environment
    obs, info = env.reset()

    # Initial state
    initial_soc = obs.get('soc', INITIAL_SOC)
    initial_true_soh = env.health_interface.get_true_battery_soh()
    initial_ems_soh = obs['health_state']['battery_soh']

    print(f"Initial SOC: {initial_soc:.4f}")
    print(f"Initial True SOH: {initial_true_soh:.6f}")
    print(f"Initial EMS SOH: {initial_ems_soh:.6f}")
    print(f"Initial SOH Error: {initial_ems_soh - initial_true_soh:.6f}")
    print()

    # Episode storage
    episode_reward = 0.0
    timesteps = 0

    # Trajectory storage
    ems_soh_traj = []
    true_soh_traj = []
    soc_traj = []
    battery_current_traj = []
    motor1_torque_traj = []
    motor2_torque_traj = []
    sigma_tor_traj = []
    velocity_error_traj = []

    done = False
    truncated = False

    while not (done or truncated):
        # Store current observation
        ems_soh_traj.append(obs['health_state']['battery_soh'])
        true_soh_traj.append(env.health_interface.get_true_battery_soh())
        soc_traj.append(obs.get('soc', 0.0))

        # Policy decision (expects 6D state)
        # State: [velocity, torque_demand, soc, battery_soh, motor1_soh, motor2_soh]
        state_array = np.array([
            obs.get('velocity', 0.0),
            obs.get('torque_demand', 0.0),
            obs.get('soc', 0.6),
            obs['health_state']['battery_soh'],
            obs['health_state']['motor1_soh'],
            obs['health_state']['motor2_soh']
        ], dtype=np.float32)

        action = policy.select_action(state_array)

        # Step environment
        obs, reward, done, truncated, info = env.step(action)

        episode_reward += reward
        timesteps += 1

        # Extract info metrics
        if 'battery_current' in info:
            battery_current_traj.append(info['battery_current'])
        if 'motor1_torque' in info:
            motor1_torque_traj.append(info['motor1_torque'])
        if 'motor2_torque' in info:
            motor2_torque_traj.append(info['motor2_torque'])
        if 'sigma_tor' in info:
            sigma_tor_traj.append(info['sigma_tor'])
        elif len(action) > 0:
            sigma_tor_traj.append(float(action[0]))
        if 'velocity_error' in info:
            velocity_error_traj.append(info['velocity_error'])

        # Progress logging
        if timesteps % 200 == 0:
            print(f"  Step {timesteps:4d} | Reward: {episode_reward:12.2f} | "
                  f"EMS SOH: {ems_soh_traj[-1]:.6f} | True SOH: {true_soh_traj[-1]:.6f}")

    # Final values
    final_soc = soc_traj[-1] if soc_traj else INITIAL_SOC
    final_true_soh = true_soh_traj[-1] if true_soh_traj else INITIAL_PHYSICAL_SOH
    final_ems_soh = ems_soh_traj[-1] if ems_soh_traj else INITIAL_PHYSICAL_SOH

    # Compute metrics
    results = {
        "scenario": scenario.value,
        "timesteps": timesteps,
        "episode_reward": float(episode_reward),

        # Initial conditions
        "initial_soc": float(initial_soc),
        "initial_true_soh": float(initial_true_soh),
        "initial_ems_soh": float(initial_ems_soh),
        "initial_soh_error": float(initial_ems_soh - initial_true_soh),

        # Final state
        "final_soc": float(final_soc),
        "final_true_soh": float(final_true_soh),
        "final_ems_soh": float(final_ems_soh),
        "final_soh_error": float(final_ems_soh - final_true_soh),

        # SOC metrics
        "soc_change": float(final_soc - initial_soc),
        "soc_consumed": float(initial_soc - final_soc),

        # SOH metrics
        "true_soh_degradation": float(initial_true_soh - final_true_soh),
        "mean_ems_soh": float(np.mean(ems_soh_traj)) if ems_soh_traj else 0.0,
        "mean_true_soh": float(np.mean(true_soh_traj)) if true_soh_traj else 1.0,
        "mean_soh_error": float(np.mean(ems_soh_traj) - np.mean(true_soh_traj)) if ems_soh_traj and true_soh_traj else 0.0,
    }

    # Battery current metrics
    if battery_current_traj:
        battery_currents = np.array(battery_current_traj)
        results["peak_battery_current_A"] = float(np.max(np.abs(battery_currents)))
        results["rms_battery_current_A"] = float(np.sqrt(np.mean(np.square(battery_currents))))
        results["mean_abs_battery_current_A"] = float(np.mean(np.abs(battery_currents)))
    else:
        results["peak_battery_current_A"] = None
        results["rms_battery_current_A"] = None
        results["mean_abs_battery_current_A"] = None

    # Motor torque metrics
    if motor1_torque_traj and motor2_torque_traj:
        m1_torques = np.abs(motor1_torque_traj)
        m2_torques = np.abs(motor2_torque_traj)
        total_torques = m1_torques + m2_torques + 1e-10

        results["mean_motor1_torque_Nm"] = float(np.mean(m1_torques))
        results["mean_motor2_torque_Nm"] = float(np.mean(m2_torques))
        results["motor1_contribution_pct"] = float(100.0 * np.mean(m1_torques / total_torques))
        results["motor2_contribution_pct"] = float(100.0 * np.mean(m2_torques / total_torques))
    else:
        results["mean_motor1_torque_Nm"] = None
        results["mean_motor2_torque_Nm"] = None
        results["motor1_contribution_pct"] = None
        results["motor2_contribution_pct"] = None

    # Torque split ratio (sigma_tor)
    if sigma_tor_traj:
        results["mean_sigma_tor"] = float(np.mean(sigma_tor_traj))
        results["std_sigma_tor"] = float(np.std(sigma_tor_traj))
        results["min_sigma_tor"] = float(np.min(sigma_tor_traj))
        results["max_sigma_tor"] = float(np.max(sigma_tor_traj))
    else:
        results["mean_sigma_tor"] = None
        results["std_sigma_tor"] = None
        results["min_sigma_tor"] = None
        results["max_sigma_tor"] = None

    # Velocity tracking
    if velocity_error_traj:
        vel_errors = np.array(velocity_error_traj)
        results["mean_velocity_error_kmh"] = float(np.mean(np.abs(vel_errors)))
        results["rms_velocity_error_kmh"] = float(np.sqrt(np.mean(np.square(vel_errors))))
        results["max_velocity_error_kmh"] = float(np.max(np.abs(vel_errors)))
    else:
        results["mean_velocity_error_kmh"] = None
        results["rms_velocity_error_kmh"] = None
        results["max_velocity_error_kmh"] = None

    # Termination
    results["done"] = bool(done)
    results["truncated"] = bool(truncated)
    results["constraint_violations"] = info.get('constraint_violations', 0)
    results["episode_success"] = bool(done or truncated) and results["constraint_violations"] == 0

    # Print summary
    print(f"\n{'='*70}")
    print(f"EPISODE COMPLETE: {scenario.value}")
    print(f"{'='*70}")
    print(f"Timesteps:          {timesteps}")
    print(f"Total Reward:       {episode_reward:.2f}")
    print(f"Final SOC:          {final_soc:.4f} (Δ = {results['soc_change']:.4f})")
    print(f"Final True SOH:     {final_true_soh:.6f} (Δ = {results['true_soh_degradation']:.6f})")
    print(f"Final EMS SOH:      {final_ems_soh:.6f}")
    print(f"SOH Error:          {results['final_soh_error']:.6f}")
    if results["peak_battery_current_A"] is not None:
        print(f"Peak Current:       {results['peak_battery_current_A']:.2f} A")
        print(f"RMS Current:        {results['rms_battery_current_A']:.2f} A")
    if results["mean_sigma_tor"] is not None:
        print(f"Mean Sigma Tor:     {results['mean_sigma_tor']:.4f}")
    print(f"Violations:         {results['constraint_violations']}")
    print(f"Success:            {results['episode_success']}")
    print()

    return results


def compute_sensitivity_analysis(results: List[Dict]) -> Dict:
    """
    Compute percentage changes relative to TRUE_SOH baseline.

    Returns
    -------
    dict
        Sensitivity analysis results
    """

    # Find baseline
    baseline = None
    for r in results:
        if r['scenario'] == 'TRUE_SOH':
            baseline = r
            break

    if baseline is None:
        print("[WARNING] TRUE_SOH baseline not found, skipping sensitivity analysis")
        return {}

    analysis = {
        "baseline_scenario": baseline['scenario'],
        "comparisons": []
    }

    for result in results:
        if result['scenario'] == 'TRUE_SOH':
            continue

        comparison = {
            "scenario": result['scenario'],
            "soh_error": result['mean_soh_error'],
        }

        # Reward change
        if baseline['episode_reward'] != 0:
            comparison["reward_pct_change"] = 100.0 * (result['episode_reward'] - baseline['episode_reward']) / abs(baseline['episode_reward'])
        else:
            comparison["reward_pct_change"] = None

        # SOC consumption change
        comparison["soc_consumed_diff"] = result['soc_consumed'] - baseline['soc_consumed']

        # Current changes
        if baseline['peak_battery_current_A'] is not None and result['peak_battery_current_A'] is not None:
            if baseline['peak_battery_current_A'] != 0:
                comparison["peak_current_pct_change"] = 100.0 * (result['peak_battery_current_A'] - baseline['peak_battery_current_A']) / baseline['peak_battery_current_A']
            else:
                comparison["peak_current_pct_change"] = None

            if baseline['rms_battery_current_A'] != 0:
                comparison["rms_current_pct_change"] = 100.0 * (result['rms_battery_current_A'] - baseline['rms_battery_current_A']) / baseline['rms_battery_current_A']
            else:
                comparison["rms_current_pct_change"] = None
        else:
            comparison["peak_current_pct_change"] = None
            comparison["rms_current_pct_change"] = None

        # Torque split change
        if baseline['mean_sigma_tor'] is not None and result['mean_sigma_tor'] is not None:
            comparison["sigma_tor_diff"] = result['mean_sigma_tor'] - baseline['mean_sigma_tor']
            if baseline['mean_sigma_tor'] != 0:
                comparison["sigma_tor_pct_change"] = 100.0 * comparison["sigma_tor_diff"] / baseline['mean_sigma_tor']
            else:
                comparison["sigma_tor_pct_change"] = None
        else:
            comparison["sigma_tor_diff"] = None
            comparison["sigma_tor_pct_change"] = None

        # Motor contribution changes
        if baseline['motor1_contribution_pct'] is not None and result['motor1_contribution_pct'] is not None:
            comparison["motor1_contribution_diff"] = result['motor1_contribution_pct'] - baseline['motor1_contribution_pct']
        else:
            comparison["motor1_contribution_diff"] = None

        analysis["comparisons"].append(comparison)

    return analysis


def main():
    """Execute Task 3 sensitivity analysis."""

    print("=" * 70)
    print("TASK 3: SOH ESTIMATION ERROR SENSITIVITY ANALYSIS")
    print("=" * 70)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    print("Scenarios:")
    for scenario in SCENARIOS:
        print(f"  - {scenario.value}")
    print()

    # Load driving cycle
    print("Loading driving cycle...")
    cycle = load_driving_cycle("UDDS")
    print(f"  UDDS: {len(cycle)} timesteps, {cycle[-1, 0]:.1f} seconds")
    print()

    # Load BMS trace
    print("Loading BMS SOH trace...")
    bms_trace_path = project_root / "data" / "bms_soh_trace.npz"
    if not bms_trace_path.exists():
        raise FileNotFoundError(f"BMS trace not found: {bms_trace_path}")

    soh_trace_adapter = SOHTraceAdapter(trace_file=str(bms_trace_path))
    print(f"  Loaded: {len(soh_trace_adapter.time_seconds)} samples")
    print(f"  Duration: {soh_trace_adapter.time_seconds[-1]/3600:.1f} hours")
    print(f"  Initial BMS SOH: {soh_trace_adapter.get_soh_at_time(0.0):.6f}")
    print()

    # Create policy
    print("Creating health-aware policy...")
    policy = HealthAwareDeterministicPolicy(
        sigma_base=POLICY_BASE_SIGMA,
        soh_sensitivity=POLICY_SENSITIVITY
    )
    print(f"  {policy}")
    print()

    # Run scenarios
    print("=" * 70)
    print("RUNNING EXPERIMENTS")
    print("=" * 70)

    all_results = []

    for scenario in SCENARIOS:
        try:
            # Create health interface for this scenario
            health_interface = Task3HealthInterface(
                health_model=None,  # Will be set by environment
                scenario=scenario,
                soh_trace_adapter=soh_trace_adapter if scenario != SOHScenario.TRUE_SOH else None
            )

            # Create environment with matched conditions
            env = EnergyManagementEnv(
                driving_cycle=cycle,
                initial_soc=INITIAL_SOC,
                dt=TIMESTEP_SEC,
                health_interface=health_interface,
            )

            # Run episode
            result = run_scenario_episode(env, policy, scenario)
            all_results.append(result)

        except Exception as e:
            print(f"\n[ERROR] Scenario {scenario.value} failed:")
            print(f"  {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            print()

    # Sensitivity analysis
    print("=" * 70)
    print("SENSITIVITY ANALYSIS")
    print("=" * 70)
    print()

    sensitivity = compute_sensitivity_analysis(all_results)

    if sensitivity:
        for comp in sensitivity["comparisons"]:
            print(f"{comp['scenario']}:")
            print(f"  SOH Error:          {comp['soh_error']:.6f}")
            if comp['reward_pct_change'] is not None:
                print(f"  Reward Change:      {comp['reward_pct_change']:+.2f}%")
            if comp['sigma_tor_diff'] is not None:
                print(f"  Sigma Tor Change:   {comp['sigma_tor_diff']:+.4f} ({comp['sigma_tor_pct_change']:+.2f}%)")
            if comp['peak_current_pct_change'] is not None:
                print(f"  Peak Current:       {comp['peak_current_pct_change']:+.2f}%")
            if comp['motor1_contribution_diff'] is not None:
                print(f"  Motor 1 Contrib:    {comp['motor1_contribution_diff']:+.2f} pp")
            print()

    # Save results
    if all_results:
        # CSV
        df = pd.DataFrame(all_results)
        csv_path = OUTPUT_DIR / "TASK3_EXPERIMENT_RESULTS.csv"
        df.to_csv(csv_path, index=False)
        print(f"Saved CSV: {csv_path}")

        # JSON summary
        json_path = OUTPUT_DIR / "TASK3_SUMMARY.json"
        summary = {
            "experiment_date": datetime.now().isoformat(),
            "institution": "Netaji Subhas University of Technology (NSUT)",
            "project": "AI-Enabled BMS-EMS Interface",
            "task": "Task 3: SOH Estimation Error Sensitivity Analysis",
            "driving_cycle": "UDDS",
            "cycle_duration_s": float(cycle[-1, 0]),
            "num_scenarios": len(all_results),
            "initial_conditions": {
                "soc": INITIAL_SOC,
                "physical_soh": INITIAL_PHYSICAL_SOH,
                "vehicle_mass_kg": VEHICLE_MASS_KG,
                "battery_capacity_kwh": BATTERY_CAPACITY_KWH,
            },
            "policy": {
                "base_sigma": POLICY_BASE_SIGMA,
                "soh_sensitivity": POLICY_SENSITIVITY,
            },
            "scenarios": [r["scenario"] for r in all_results],
            "results": all_results,
            "sensitivity_analysis": sensitivity,
        }
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"Saved JSON: {json_path}")
        print()

    print("=" * 70)
    print("TASK 3 EXPERIMENT COMPLETE")
    print("=" * 70)
    print(f"Results saved to: {OUTPUT_DIR}")
    print()


if __name__ == "__main__":
    main()
