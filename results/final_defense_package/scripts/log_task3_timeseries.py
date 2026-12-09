"""Re-run selected Task 3 episodes and log every 1 s step, for time-series figures.

Usage (from the repo root, with the EMS venv):
    ems_yash/hev-rl-project/venv/Scripts/python.exe results/final_defense_package/scripts/log_task3_timeseries.py

Same setup as ems_yash/hev-rl-project/run_task3_fixed.py (policy sigma = 0.5 + 0.1(1 - SOH_obs),
initial SOC 0.6, reward and constraints on true SOH). Runs TRUE_SOH, BMS_EST_SOH and the
-20 pp stress case on each cycle and writes data/task3_timeseries.csv. The episode energy is
printed so it can be checked against TASK3_ALL_CYCLES_RESULTS.csv.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[3]
EMS = REPO / "ems_yash" / "hev-rl-project"
OUT = REPO / "results" / "final_defense_package" / "data" / "task3_timeseries.csv"
sys.path.insert(0, str(EMS))
sys.path.insert(0, str(EMS / "src"))
os.chdir(EMS)
if not hasattr(np, "trapz"):
    np.trapz = np.trapezoid

import run_task3_fixed as t3  # noqa: E402

RUNS = [("TRUE_SOH", None), ("BMS_EST_SOH", 0.0), ("NEGATIVE_BIAS_20PP", -0.20)]


def run(cycle_name, scenario, bias, base_adapter, policy):
    cycle = t3.load_cycle(cycle_name)
    if bias is None:
        src, adapter = t3.SOHSource.TRUE_PHYSICAL, None
    else:
        src = t3.SOHSource.BMS_ESTIMATED
        adapter = base_adapter if bias == 0.0 else t3.BiasedSOHTraceAdapter(base_adapter, bias)
    base_adapter.reset()
    params = t3.IntegratedPowertrainParameters(initial_soc=0.6, soh_source=src, soh_trace_adapter=adapter)
    env = t3.EnergyManagementEnv(cycle=cycle, project_root=EMS, powertrain_parameters=params)
    obs, _ = env.reset()
    soc0 = float(env.powertrain.battery.state.soc)
    rows, done, trunc, k = [], False, False, 0
    while not (done or trunc):
        observed = float(obs[3])
        action = policy.select_action(obs)
        obs, reward, done, trunc, info = env.step(action)
        rows.append({
            "cycle": cycle_name, "scenario": scenario, "t_s": info.get("time_s", k),
            "velocity_kmh": float(cycle[min(k, len(cycle) - 1), 1]),
            "observed_soh": observed, "sigma_tor": float(action[0]),
            "wheel_torque_nm": float(info.get("wheel_torque_nm", np.nan)),
            "battery_power_kw": float(info.get("battery_power_kw", np.nan)),
            "battery_current_a": float(info.get("battery_current_a", np.nan)),
            "soc": float(info.get("soc", np.nan)),
            "true_battery_soh": float(info.get("true_battery_soh", np.nan)),
            "motor1_soh": float(info.get("motor1_soh", np.nan)),
            "motor2_soh": float(info.get("motor2_soh", np.nan)),
            "reward": float(reward),
        })
        k += 1
    e_kwh = (soc0 - float(env.powertrain.battery.state.soc)) * t3.PACK_CAPACITY_AH * t3.PACK_OCV_V / 1000
    print(f"{cycle_name:13} {scenario:19} steps {k:5d}  energy {e_kwh:.6f} kWh")
    return rows


def main():
    base = t3.SOHTraceAdapter(trace_file=str(EMS / "data" / "bms_soh_trace.npz"))
    policy = t3.HealthAwareDeterministicPolicy(sigma_base=0.5, soh_sensitivity=0.1)
    rows = []
    for c in t3.CYCLES:
        for sc, b in RUNS:
            rows += run(c, sc, b, base, policy)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("wrote", OUT, len(rows), "rows")


if __name__ == "__main__":
    main()
