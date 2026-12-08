"""
Task 3: SOH Error Sensitivity Analysis - Matched Experiment Runner

Runs controlled SOH error scenarios and collects comprehensive metrics.

Scenarios:
  A. TRUE_SOH: Baseline with physical SOH
  B. LSTM_SOH: BMS predictions
  C. NEGATIVE_BIAS_1PP: BMS - 1%
  D. NEGATIVE_BIAS_3PP: BMS - 3%
  E. NEGATIVE_BIAS_5PP: BMS - 5%

Usage:
  python run_task3_sensitivity_experiment.py
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import json
from datetime import datetime

# Add src to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from src.environment.rl_environment import EnergyManagementEnv
from src.agent.health_aware_policy import HealthAwareDeterministicPolicy
from src.bms_interface.task3_interface import Task3HealthInterface, SOHScenario
from src.bms_interface.soh_trace_adapter import SOHTraceAdapter
from src.environment.integrated_powertrain import IntegratedPowertrainParameters


# Output directory
OUTPUT_DIR = Path("D:/Desktop/btp_kaam/results/task3_soh_error_sensitivity")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Scenarios to test
SCENARIOS = [
    SOHScenario.TRUE_SOH,
    SOHScenario.LSTM_SOH,
    SOHScenario.NEGATIVE_BIAS_1PP,
    SOHScenario.NEGATIVE_BIAS_3PP,
    SOHScenario.NEGATIVE_BIAS_5PP,
]


def load_driving_cycle(cycle_name="UDDS"):
    """Load driving cycle data."""
    import pandas as pd

    cycle_path = project_root / "data" / "raw" / f"{cycle_name}_raw.csv"

    if not cycle_path.exists():
        raise FileNotFoundError(f"Cycle not found: {cycle_path}")

    df = pd.read_csv(cycle_path)

    # Convert to [time_s, velocity_kmh, slope_rad]
    if 'velocity_mph' in df.columns:
        velocity_kmh = df['velocity_mph'].values * 1.60934
    elif 'velocity_kmh' in df.columns:
        velocity_kmh = df['velocity_kmh'].values
    else:
        velocity_kmh = df.iloc[:, 1].values * 1.60934

    if 'time_s' in df.columns:
        time_s = df['time_s'].values
    else:
        time_s = df.iloc[:, 0].values

    if 'slope_rad' in df.columns:
        slope_rad = df['slope_rad'].values
    else:
        slope_rad = np.zeros_like(time_s)

    cycle = np.column_stack([time_s, velocity_kmh, slope_rad])

    print(f"Loaded {cycle_name}: {len(cycle)} timesteps, {cycle[-1, 0]:.1f} seconds")

    return cycle


def run_scenario_episode(env, policy, scenario_name):
    """
    Run one episode and collect metrics.

    Returns
    -------
    dict
        Episode metrics
    """

    obs, info = env.reset()

    done = False
    truncated = False

    # Metrics storage
    episode_reward = 0.0
    timesteps = 0

    # Track SOH values
    ems_soh_history = []
    true_soh_history = []

    # Track currents
    battery_currents = []

    # Track torques
    motor1_torques = []
    motor2_torques = []
    sigma_tors = []

    # Track SOC
    soc_history = []

    # Track velocity
    velocity_errors = []

    # Initial values
    initial_soc = obs.get('soc', 0.6)
    initial_true_soh = env.health_interface.get_true_battery_soh()

    while not (done or truncated):
        # Get action from policy
        action = policy.compute_action(obs)

        # Store current state
        ems_soh_history.append(obs['health_state']['battery_soh'])
        true_soh_history.append(env.health_interface.get_true_battery_soh())
        soc_history.append(obs.get('soc', 0.0))

        # Step environment
        obs, reward, done, truncated, info = env.step(action)

        episode_reward += reward
        timesteps += 1

        # Extract metrics from info if available
        if 'battery_current' in info:
            battery_currents.append(info['battery_current'])
        if 'motor1_torque' in info:
            motor1_torques.append(info['motor1_torque'])
        if 'motor2_torque' in info:
            motor2_torques.append(info['motor2_torque'])
        if 'sigma_tor' in info:
            sigma_tors.append(info['sigma_tor'])
        if 'velocity_error' in info:
            velocity_errors.append(info['velocity_error'])

        # Print progress
        if timesteps % 100 == 0:
            print(f"  Step {timesteps:4d} | Reward: {episode_reward:.2f} | "
                  f"EMS SOH: {ems_soh_history[-1]:.6f} | "
                  f"True SOH: {true_soh_history[-1]:.6f} | "
                  f"SOC: {soc_history[-1]:.4f}")

    # Final values
    final_soc = soc_history[-1] if soc_history else 0.0
    final_true_soh = true_soh_history[-1] if true_soh_history else 1.0
    final_ems_soh = ems_soh_history[-1] if ems_soh_history else 1.0

    # Compute aggregated metrics
    metrics = {
        "scenario": scenario_name,
        "timesteps": timesteps,
        "episode_reward": float(episode_reward),
        "initial_soc": float(initial_soc),
        "final_soc": float(final_soc),
        "soc_change": float(final_soc - initial_soc),
        "initial_true_soh": float(initial_true_soh),
        "final_true_soh": float(final_true_soh),
        "soh_degradation": float(initial_true_soh - final_true_soh),
        "final_ems_soh": float(final_ems_soh),
        "mean_ems_soh": float(np.mean(ems_soh_history)) if ems_soh_history else 0.0,
        "mean_true_soh": float(np.mean(true_soh_history)) if true_soh_history else 1.0,
        "soh_error_mean": float(np.mean(ems_soh_history) - np.mean(true_soh_history)) if ems_soh_history and true_soh_history else 0.0,
    }

    # Battery current metrics
    if battery_currents:
        metrics["peak_battery_current"] = float(np.max(np.abs(battery_currents)))
        metrics["rms_battery_current"] = float(np.sqrt(np.mean(np.square(battery_currents))))
        metrics["mean_battery_current"] = float(np.mean(np.abs(battery_currents)))

    # Motor torque metrics
    if motor1_torques and motor2_torques:
        total_torques = np.abs(motor1_torques) + np.abs(motor2_torques)
        motor1_contribution = np.abs(motor1_torques) / (total_torques + 1e-10)

        metrics["mean_motor1_torque"] = float(np.mean(np.abs(motor1_torques)))
        metrics["mean_motor2_torque"] = float(np.mean(np.abs(motor2_torques)))
        metrics["mean_motor1_contribution"] = float(np.mean(motor1_contribution))

    # Torque split metrics
    if sigma_tors:
        metrics["mean_sigma_tor"] = float(np.mean(sigma_tors))
        metrics["std_sigma_tor"] = float(np.std(sigma_tors))

    # Velocity tracking
    if velocity_errors:
        metrics["mean_velocity_error"] = float(np.mean(np.abs(velocity_errors)))
        metrics["rms_velocity_error"] = float(np.sqrt(np.mean(np.square(velocity_errors))))

    # Termination reason
    metrics["done"] = bool(done)
    metrics["truncated"] = bool(truncated)
    metrics["constraint_violations"] = info.get('constraint_violations', 0)

    print(f"\n{'='*70}")
    print(f"EPISODE COMPLETE: {scenario_name}")
    print(f"{'='*70}")
    print(f"  Timesteps: {timesteps}")
    print(f"  Total Reward: {episode_reward:.2f}")
    print(f"  Final SOC: {final_soc:.4f}")
    print(f"  Final True SOH: {final_true_soh:.6f}")
    print(f"  Final EMS SOH: {final_ems_soh:.6f}")
    print(f"  SOH Error: {final_ems_soh - final_true_soh:.6f}")
    if battery_currents:
        print(f"  Peak Battery Current: {metrics['peak_battery_current']:.2f} A")
    if sigma_tors:
        print(f"  Mean Sigma Tor: {metrics['mean_sigma_tor']:.4f}")
    print()

    return metrics


def main():
    """Run Task 3 sensitivity analysis."""

    print("=" * 70)
    print("TASK 3: SOH ERROR SENSITIVITY ANALYSIS")
    print("=" * 70)
    print()

    print("Scenarios:")
    for scenario in SCENARIOS:
        print(f"  - {scenario.value}")
    print()

    # Load driving cycle
    cycle = load_driving_cycle("UDDS")

    # Load BMS trace
    bms_trace_path = project_root / "data" / "bms_soh_trace.npz"
    soh_trace_adapter = SOHTraceAdapter(trace_file=str(bms_trace_path))
    print(f"Loaded BMS trace: {len(soh_trace_adapter.time_seconds)} samples")
    print()

    # Policy
    policy = HealthAwareDeterministicPolicy(base_sigma=0.5, sensitivity=0.1)
    print(f"Policy: {policy}")
    print()

    # Run experiments
    all_results = []

    for scenario in SCENARIOS:
        print(f"\n{'='*70}")
        print(f"SCENARIO: {scenario.value}")
        print(f"{'='*70}\n")

        # Create health interface for this scenario
        health_interface = Task3HealthInterface(
            health_model=None,  # Will be set by environment
            scenario=scenario,
            soh_trace_adapter=soh_trace_adapter if scenario != SOHScenario.TRUE_SOH else None
        )

        # Create environment
        env = EnergyManagementEnv(
            driving_cycle=cycle,
            initial_soc=0.6,
            dt=1.0,
            health_interface=health_interface,
        )

        # Run episode
        try:
            metrics = run_scenario_episode(env, policy, scenario.value)
            all_results.append(metrics)
        except Exception as e:
            print(f"[ERROR] Scenario {scenario.value} failed: {e}")
            import traceback
            traceback.print_exc()

    # Save results
    if all_results:
        # Save to CSV
        df = pd.DataFrame(all_results)
        csv_path = OUTPUT_DIR / "TASK3_EXPERIMENT_RESULTS.csv"
        df.to_csv(csv_path, index=False)
        print(f"\nSaved results to: {csv_path}")

        # Save to JSON
        json_path = OUTPUT_DIR / "TASK3_SUMMARY.json"
        summary = {
            "experiment_date": datetime.now().isoformat(),
            "driving_cycle": "UDDS",
            "num_scenarios": len(all_results),
            "scenarios": [r["scenario"] for r in all_results],
            "results": all_results
        }
        with open(json_path, 'w') as f:
            json.dump(summary, f, indent=2)
        print(f"Saved summary to: {json_path}")

    print("\n" + "=" * 70)
    print("TASK 3 EXPERIMENT COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    main()
