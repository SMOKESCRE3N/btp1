"""
Task 3: SOH Error Sensitivity Analysis - Fixed Implementation

Uses existing baseline_compare_soh.py as template, extending to 5 scenarios.

Scenarios:
  A. TRUE_SOH: Physical SOH (baseline)
  B. BMS_EST_SOH: BMS (hybrid CNN-TCN-LSTM-Attention) SOH trace
  C. BIAS_1PP: BMS - 1 pp
  D. BIAS_3PP: BMS - 3 pp
  E. BIAS_5PP: BMS - 5 pp
  F. BIAS_20PP: BMS - 20 pp (stress test)

Cycles: UDDS, HWFET, WLTC Class 3b.

Correction (2026-12-08): the estimated SOH now only reaches the EMS
policy's observation. The plant, the Wu et al. reward and the safety
constraints use the TRUE physical SOH (see rl_environment.py). Before
this fix the estimate leaked into the reward, which produced an
artificial "+1.87 % reward" for the estimated-SOH runs.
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


# Battery pack used to convert SOC change to energy (IntegratedPowertrainParameters defaults)
PACK_CAPACITY_AH = 72.0
PACK_OCV_V = 255.5

CYCLES = ["UDDS", "HWFET", "WLTC_Class3b"]


def load_cycle(name="UDDS"):
    """Load a driving cycle (time_s, velocity_kmh, slope_rad)."""
    cycle_path = project_root / "data" / "raw" / f"{name}_raw.csv"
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


def run_scenario(cycle, policy, scenario_name, soh_source, soh_adapter=None, cycle_name="UDDS"):
    """Run one scenario episode."""

    print(f"\n{'='*70}")
    print(f"SCENARIO: {scenario_name} | CYCLE: {cycle_name}")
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
    soc_start = float(env.powertrain.battery.state.soc)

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

    # Final state (after the last step)
    soc_end = float(env.powertrain.battery.state.soc)
    final_true_battery_soh = env.powertrain.health_interface.get_true_battery_soh()
    energy_kwh = (soc_start - soc_end) * PACK_CAPACITY_AH * PACK_OCV_V / 1000.0
    distance_km = float(np.trapz(cycle[:, 1] / 3.6, cycle[:, 0]) / 1000.0)
    completed = timesteps >= len(cycle) - 1

    final_soc = soc_hist[-1]
    final_true_soh = true_soh[-1]
    final_ems_soh = ems_soh[-1]

    # Compute metrics
    results = {
        "cycle": cycle_name,
        "scenario": scenario_name,
        "timesteps": timesteps,
        "cycle_completed": bool(completed),
        "distance_km": distance_km,
        "energy_kwh": float(energy_kwh),
        "energy_wh_per_km": float(1000.0 * energy_kwh / distance_km) if completed else None,
        "soc_end": soc_end,
        "final_true_soh_after_cycle": float(final_true_battery_soh),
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


SCENARIOS = [
    ("TRUE_SOH", None),
    ("BMS_EST_SOH", 0.0),
    ("NEGATIVE_BIAS_1PP", -0.01),
    ("NEGATIVE_BIAS_3PP", -0.03),
    ("NEGATIVE_BIAS_5PP", -0.05),
    ("NEGATIVE_BIAS_20PP", -0.20),
]


def compare(results):
    """Compare every scenario with TRUE_SOH on the same cycle."""
    baseline = next((r for r in results if r["scenario"] == "TRUE_SOH"), None)
    comps = []
    if baseline is None:
        return comps
    for r in results:
        if r["scenario"] == "TRUE_SOH":
            continue
        comps.append({
            "cycle": r["cycle"],
            "scenario": r["scenario"],
            "soh_error_mean": r["mean_soh_error"],
            "reward_diff": r["episode_reward"] - baseline["episode_reward"],
            "reward_pct": 100.0 * (r["episode_reward"] - baseline["episode_reward"]) / abs(baseline["episode_reward"]),
            "energy_diff_wh": 1000.0 * (r["energy_kwh"] - baseline["energy_kwh"]),
            "energy_pct": 100.0 * (r["energy_kwh"] - baseline["energy_kwh"]) / baseline["energy_kwh"],
            "sigma_diff": (r["mean_sigma_tor"] - baseline["mean_sigma_tor"]) if r["mean_sigma_tor"] is not None else None,
            "final_true_soh_diff": r["final_true_soh_after_cycle"] - baseline["final_true_soh_after_cycle"],
            "cycle_completed": r["cycle_completed"],
        })
    return comps


def main():
    """Execute Task 3 sensitivity analysis on all cycles."""

    print("=" * 70)
    print("TASK 3: SOH ESTIMATION ERROR SENSITIVITY ANALYSIS")
    print("Reward and constraints evaluated on TRUE physical SOH")
    print("=" * 70)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    trace_path = project_root / "data" / "bms_soh_trace.npz"
    base_adapter = SOHTraceAdapter(trace_file=str(trace_path))
    print(f"BMS Trace: {len(base_adapter.time_seconds)} samples")
    print(f"Initial BMS SOH: {base_adapter.get_soh_at_time(0.0):.6f}\n")

    policy = HealthAwareDeterministicPolicy(sigma_base=0.5, soh_sensitivity=0.1)
    print(f"Policy: {policy}\n")

    all_results = []
    all_comparisons = []

    for cycle_name in CYCLES:
        cycle = load_cycle(cycle_name)
        print(f"\n#### {cycle_name}: {len(cycle)} timesteps, {cycle[-1, 0]:.1f} s")
        cycle_results = []
        for scenario, bias in SCENARIOS:
            try:
                if hasattr(base_adapter, "reset"):
                    base_adapter.reset()
                if bias is None:
                    r = run_scenario(cycle, policy, scenario, SOHSource.TRUE_PHYSICAL, None, cycle_name)
                else:
                    adapter = base_adapter if bias == 0.0 else BiasedSOHTraceAdapter(base_adapter, bias)
                    r = run_scenario(cycle, policy, scenario, SOHSource.BMS_ESTIMATED, adapter, cycle_name)
                cycle_results.append(r)
            except Exception as e:
                print(f"[ERROR] {cycle_name}/{scenario} failed: {e}")
                import traceback
                traceback.print_exc()
        all_results.extend(cycle_results)
        all_comparisons.extend(compare(cycle_results))

    if not all_results:
        return

    df = pd.DataFrame(all_results)
    df.to_csv(OUTPUT_DIR / "TASK3_ALL_CYCLES_RESULTS.csv", index=False)
    # UDDS-only file kept under the original name for the existing reports
    df[df["cycle"] == "UDDS"].to_csv(OUTPUT_DIR / "TASK3_EXPERIMENT_RESULTS.csv", index=False)
    pd.DataFrame(all_comparisons).to_csv(OUTPUT_DIR / "TASK3_COMPARISON_VS_TRUE.csv", index=False)

    summary = {
        "date": datetime.now().isoformat(),
        "task": "Task 3: SOH Sensitivity",
        "correction": "Reward and constraints use TRUE physical SOH; estimate only enters the policy observation.",
        "cycles": CYCLES,
        "scenarios": [s for s, _ in SCENARIOS],
        "results": all_results,
        "sensitivity": {"baseline": "TRUE_SOH", "comparisons": all_comparisons},
    }
    with open(OUTPUT_DIR / "TASK3_SUMMARY.json", "w") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 70)
    print("SUMMARY vs TRUE_SOH")
    print("=" * 70)
    for c in all_comparisons:
        print(f"{c['cycle']:13} {c['scenario']:19} reward {c['reward_pct']:+.5f}%  "
              f"energy {c['energy_diff_wh']:+8.3f} Wh ({c['energy_pct']:+.4f}%)  "
              f"sigma {c['sigma_diff']:+.4f}  completed={c['cycle_completed']}")
    print(f"\nSaved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
