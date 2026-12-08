"""
Task 3: SOH Error Sensitivity Analysis - Fixed Implementation

Uses existing baseline_compare_soh.py as template, extending to 5 scenarios.

Scenarios:
  A. TRUE_SOH: Physical SOH (baseline)
  B. LSTM_SOH: BMS predictions
  C. BIAS_1PP: BMS - 1%
  D. BIAS_3PP: BMS - 3%
  E. BIAS_5PP: BMS - 5%
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import json
from datetime import datetime

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))

from src.environment.rl_environment import EnergyManagementEnv
from src.agent.health_aware_policy import HealthAwareDeterministicPolicy
from src.bms_interface.soh_source import SOHSource
from src.bms_interface.soh_trace_adapter import SOHTraceAdapter
from src.environment.integrated_powertrain import IntegratedPowertrainParameters

OUTPUT_DIR = Path("../../results/task3_soh_error_sensitivity").resolve()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


class BiasedSOHTraceAdapter:
    """Wrapper that applies bias to SOH trace."""

    def __init__(self, base_adapter, bias=0.0):
        self.base_adapter = base_adapter
        self.bias = bias
        self.time_seconds = base_adapter.time_seconds

    def get_soh_at_time(self, t):
        """Get biased SOH value."""
        base_soh = self.base_adapter.get_soh_at_time(t)
        biased = base_soh + self.bias
        return max(0.0, min(1.0, biased))

    def reset(self):
        self.base_adapter.reset()


def load_udds():
    """Load UDDS driving cycle."""
    cycle_path = project_root / "data" / "raw" / "UDDS_raw.csv"
    df = pd.read_csv(cycle_path)

    if 'velocity_kmh' in df.columns:
        velocity = df['velocity_kmh'].values
    else:
        velocity = df.iloc[:, 1].values

    if 'time_s' in df.columns:
        time = df['time_s'].values
    else:
        time = df.iloc[:, 0].values

    slope = np.zeros_like(time)

    return np.column_stack([time, velocity, slope])


def run_scenario(cycle, policy, scenario_name, soh_source, soh_adapter=None):
    """Run one scenario episode."""

    print(f"\n{'='*70}")
    print(f"SCENARIO: {scenario_name}")
    print(f"{'='*70}")

    params = IntegratedPowertrainParameters(
        initial_soc=0.6,
        soh_source=soh_source,
        soh_trace_adapter=soh_adapter,
    )

    env = EnergyManagementEnv(
        cycle=cycle,
        project_root=project_root,
        powertrain_parameters=params,
    )

    obs, info = env.reset()

    # Initial state
    initial_soc = obs[2]
    initial_battery_soh = obs[3]

    # Storage
    episode_reward = 0.0
    timesteps = 0

    ems_soh = []
    true_soh = []
    soc_hist = []
    sigma_hist = []

    done = False
    truncated = False

    while not (done or truncated):
        # Store current state
        ems_soh.append(obs[3])
        # Get true SOH from powertrain
        true_battery_soh = env.powertrain.health_interface.get_true_battery_soh()
        true_soh.append(true_battery_soh)
        soc_hist.append(obs[2])

        # Policy action
        action = policy.select_action(obs)
        sigma_hist.append(float(action[0]))

        # Step
        obs, reward, done, truncated, info = env.step(action)

        episode_reward += reward
        timesteps += 1

        if timesteps % 200 == 0:
            print(f"  Step {timesteps:4d} | Reward: {episode_reward:12.2f} | "
                  f"EMS SOH: {ems_soh[-1]:.6f} | True SOH: {true_soh[-1]:.6f}")

    # Final state
    final_soc = soc_hist[-1]
    final_true_soh = true_soh[-1]
    final_ems_soh = ems_soh[-1]

    # Compute metrics
    results = {
        "scenario": scenario_name,
        "timesteps": timesteps,
        "episode_reward": float(episode_reward),
        "initial_soc": float(initial_soc),
        "initial_ems_soh": float(ems_soh[0]),
        "initial_true_soh": float(true_soh[0]),
        "final_soc": float(final_soc),
        "final_ems_soh": float(final_ems_soh),
        "final_true_soh": float(final_true_soh),
        "soc_consumed": float(initial_soc - final_soc),
        "true_soh_degradation": float(true_soh[0] - true_soh[-1]),
        "mean_ems_soh": float(np.mean(ems_soh)),
        "mean_true_soh": float(np.mean(true_soh)),
        "mean_soh_error": float(np.mean(ems_soh) - np.mean(true_soh)),
        "mean_sigma_tor": float(np.mean(sigma_hist)) if sigma_hist else None,
        "std_sigma_tor": float(np.std(sigma_hist)) if sigma_hist else None,
        "done": bool(done),
        "truncated": bool(truncated),
        "success": bool(done or truncated),
    }

    print(f"\nComplete: {timesteps} steps, Reward: {episode_reward:.2f}")
    print(f"Final SOC: {final_soc:.4f}, True SOH: {final_true_soh:.6f}, EMS SOH: {final_ems_soh:.6f}")
    print(f"SOH Error: {final_ems_soh - final_true_soh:+.6f}")
    if results["mean_sigma_tor"]:
        print(f"Mean Sigma: {results['mean_sigma_tor']:.4f}")

    return results


def main():
    """Execute Task 3 sensitivity analysis."""

    print("="*70)
    print("TASK 3: SOH ESTIMATION ERROR SENSITIVITY ANALYSIS")
    print("="*70)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Load cycle
    cycle = load_udds()
    print(f"UDDS: {len(cycle)} timesteps, {cycle[-1,0]:.1f} seconds\n")

    # Load BMS trace
    trace_path = project_root / "data" / "bms_soh_trace.npz"
    base_adapter = SOHTraceAdapter(trace_file=str(trace_path))
    print(f"BMS Trace: {len(base_adapter.time_seconds)} samples")
    print(f"Initial BMS SOH: {base_adapter.get_soh_at_time(0.0):.6f}\n")

    # Policy
    policy = HealthAwareDeterministicPolicy(sigma_base=0.5, soh_sensitivity=0.1)
    print(f"Policy: {policy}\n")

    print("="*70)
    print("RUNNING EXPERIMENTS")
    print("="*70)

    all_results = []

    # Scenario 1: TRUE_SOH
    try:
        result = run_scenario(cycle, policy, "TRUE_SOH", SOHSource.TRUE_PHYSICAL, None)
        all_results.append(result)
    except Exception as e:
        print(f"[ERROR] TRUE_SOH failed: {e}")
        import traceback
        traceback.print_exc()

    # Scenario 2: LSTM_SOH
    try:
        result = run_scenario(cycle, policy, "LSTM_SOH", SOHSource.BMS_ESTIMATED, base_adapter)
        all_results.append(result)
    except Exception as e:
        print(f"[ERROR] LSTM_SOH failed: {e}")
        import traceback
        traceback.print_exc()

    # Scenario 3: NEGATIVE_BIAS_1PP
    try:
        biased_adapter = BiasedSOHTraceAdapter(base_adapter, -0.01)
        result = run_scenario(cycle, policy, "NEGATIVE_BIAS_1PP", SOHSource.BMS_ESTIMATED, biased_adapter)
        all_results.append(result)
    except Exception as e:
        print(f"[ERROR] NEGATIVE_BIAS_1PP failed: {e}")
        import traceback
        traceback.print_exc()

    # Scenario 4: NEGATIVE_BIAS_3PP
    try:
        biased_adapter = BiasedSOHTraceAdapter(base_adapter, -0.03)
        result = run_scenario(cycle, policy, "NEGATIVE_BIAS_3PP", SOHSource.BMS_ESTIMATED, biased_adapter)
        all_results.append(result)
    except Exception as e:
        print(f"[ERROR] NEGATIVE_BIAS_3PP failed: {e}")
        import traceback
        traceback.print_exc()

    # Scenario 5: NEGATIVE_BIAS_5PP
    try:
        biased_adapter = BiasedSOHTraceAdapter(base_adapter, -0.05)
        result = run_scenario(cycle, policy, "NEGATIVE_BIAS_5PP", SOHSource.BMS_ESTIMATED, biased_adapter)
        all_results.append(result)
    except Exception as e:
        print(f"[ERROR] NEGATIVE_BIAS_5PP failed: {e}")
        import traceback
        traceback.print_exc()

    # Save results
    if all_results:
        df = pd.DataFrame(all_results)
        csv_path = OUTPUT_DIR / "TASK3_EXPERIMENT_RESULTS.csv"
        df.to_csv(csv_path, index=False)
        print(f"\nSaved: {csv_path}")

        # Sensitivity analysis
        baseline = next((r for r in all_results if r['scenario'] == 'TRUE_SOH'), None)

        if baseline:
            comparisons = []
            for r in all_results:
                if r['scenario'] == 'TRUE_SOH':
                    continue

                comp = {
                    "scenario": r['scenario'],
                    "soh_error": r['mean_soh_error'],
                    "reward_diff": r['episode_reward'] - baseline['episode_reward'],
                    "reward_pct": 100.0 * (r['episode_reward'] - baseline['episode_reward']) / abs(baseline['episode_reward']) if baseline['episode_reward'] != 0 else None,
                    "sigma_diff": r['mean_sigma_tor'] - baseline['mean_sigma_tor'] if r['mean_sigma_tor'] and baseline['mean_sigma_tor'] else None,
                }
                comparisons.append(comp)

            summary = {
                "date": datetime.now().isoformat(),
                "institution": "NSUT",
                "task": "Task 3: SOH Sensitivity",
                "cycle": "UDDS",
                "scenarios": [r['scenario'] for r in all_results],
                "results": all_results,
                "sensitivity": {"baseline": "TRUE_SOH", "comparisons": comparisons}
            }

            json_path = OUTPUT_DIR / "TASK3_SUMMARY.json"
            with open(json_path, 'w') as f:
                json.dump(summary, f, indent=2)
            print(f"Saved: {json_path}")

    print("\n" + "="*70)
    print("TASK 3 COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
