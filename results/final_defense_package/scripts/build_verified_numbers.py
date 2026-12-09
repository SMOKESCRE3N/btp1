"""Recompute every number quoted in the final defense package from raw files.

Run from the repository root:
    python results/final_defense_package/scripts/build_verified_numbers.py

Writes results/final_defense_package/data/verified_numbers.json and
results/final_defense_package/data/VERIFIED_NUMBERS.md.

Nothing here trusts a summary file: Task 1 metrics are recomputed from the
saved predictions/targets in each raw JSON, Task 3 numbers are read from the
post-fix CSVs written by run_task3_fixed.py, and trace statistics come from
the .npz the EMS actually loads.
"""
import glob
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results" / "final_defense_package" / "data"
OUT.mkdir(parents=True, exist_ok=True)

RAW = ROOT / "bms_gtr" / "results" / "task1_bms_validation" / "raw_results"
SEQ = ROOT / "bms_gtr" / "data" / "processed" / "sequences.npz"
HYB = ROOT / "bms_gtr" / "results" / "final_summary" / "final_results.npz"
TRACE = ROOT / "ems_yash" / "hev-rl-project" / "data" / "bms_soh_trace.npz"
T3 = ROOT / "results" / "task3_soh_error_sensitivity"

MODEL_NAMES = {"ridge": "Ridge+PCA", "lstm": "LSTM", "cnn_lstm": "CNN-LSTM"}
BATTERIES = ["B0005", "B0006", "B0007", "B0018"]


def metrics(p, t):
    e = p - t
    return dict(
        n=int(len(t)),
        mae=float(np.abs(e).mean()),
        rmse=float(np.sqrt((e ** 2).mean())),
        r2=float(1 - (e ** 2).sum() / ((t - t.mean()) ** 2).sum()),
        bias=float(e.mean()),
        max_abs_err=float(np.abs(e).max()),
        pred_min=float(p.min()),
        pred_max=float(p.max()),
    )


# ---------------------------------------------------------------- dataset
seq = np.load(SEQ, allow_pickle=True)
y_all, b_all = seq["y"], seq["batteries"]
dataset = {}
for b in BATTERIES:
    yb = y_all[b_all == b]
    dataset[b] = dict(windows=int(len(yb)), soh_first=float(yb[0]),
                      soh_last=float(yb[-1]), soh_min=float(yb.min()))

# ---------------------------------------------------------------- Task 1 LOBO
runs = []
for f in sorted(glob.glob(str(RAW / "*.json"))):
    r = json.load(open(f))
    p, t = np.asarray(r["predictions"], float), np.asarray(r["targets"], float)
    m = metrics(p, t)
    m.update(seed=r["seed"], battery=r["battery"], model=r["model"],
             stored_mae=r["metrics"].get("MAE"), stored_r2=r["metrics"].get("R2"))
    runs.append(m)

# per battery x model, mean over available seeds
per_cell = defaultdict(dict)
for b in BATTERIES:
    for mk in MODEL_NAMES:
        rs = [r for r in runs if r["battery"] == b and r["model"] == mk]
        if not rs:
            continue
        per_cell[b][mk] = {k: float(np.mean([r[k] for r in rs]))
                           for k in ("mae", "rmse", "r2", "bias", "max_abs_err", "pred_max")}
        per_cell[b][mk]["seeds"] = sorted(r["seed"] for r in rs)

# overall: mean over runs (same convention as metrics_overall.csv)
overall = {}
for mk in MODEL_NAMES:
    rs = [r for r in runs if r["model"] == mk]
    rs_ok = [r for r in rs if not (mk == "ridge" and r["battery"] == "B0006")]
    overall[mk] = dict(
        runs=len(rs),
        mae_all_runs=float(np.mean([r["mae"] for r in rs])),
        mae_reported=float(np.mean([r["mae"] for r in rs_ok])),
        rmse_reported=float(np.mean([r["rmse"] for r in rs_ok])),
        r2_reported=float(np.mean([r["r2"] for r in rs_ok])),
        runs_reported=len(rs_ok),
        mae_excl_b0006=float(np.mean([r["mae"] for r in rs if r["battery"] != "B0006"])),
        r2_excl_b0006=float(np.mean([r["r2"] for r in rs if r["battery"] != "B0006"])),
        cells_with_negative_r2=sorted({r["battery"] for r in rs if r["r2"] < 0}),
    )
missing = [f"seed {s} {b} {m}" for s in (42, 123) for b in BATTERIES for m in MODEL_NAMES
           if not any(r["seed"] == s and r["battery"] == b and r["model"] == m for r in runs)]

# b3 hybrid (CNN-TCN-LSTM-Attention) under LOBO, from the earlier pipeline
h = np.load(HYB, allow_pickle=True)
hybrid = {str(b): dict(mae=float(h["hybrid_mae"][i]), rmse=float(h["hybrid_rmse"][i]),
                       r2=float(h["hybrid_r2"][i]))
          for i, b in enumerate(h["batteries"])}
ablation = {str(m): dict(mae=float(h["ablation_mae"][i]), rmse=float(h["ablation_rmse"][i]),
                         r2=float(h["ablation_r2"][i]))
            for i, m in enumerate(h["ablation_models"])}

# ---------------------------------------------------------------- BMS trace
tr = np.load(TRACE, allow_pickle=True)
tp, tt, tb, ts = tr["soh_predicted"], tr["soh_true"], tr["batteries"], tr["time_seconds"]
idx_train, idx_val = train_test_split(np.arange(len(tt)), test_size=0.2, random_state=42)
in_train = np.zeros(len(tt), bool)
in_train[idx_train] = True
trace = dict(
    samples=int(len(tt)),
    dt_seconds=float(ts[1] - ts[0]),
    duration_hours=float(ts[-1] / 3600),
    cells_concatenated=[str(c) for c in dict.fromkeys(tb.tolist())],
    first_predicted=float(tp[0]),
    first_true=float(tt[0]),
    mae=float(np.abs(tp - tt).mean()),
    rmse=float(np.sqrt(((tp - tt) ** 2).mean())),
    max_abs_err=float(np.abs(tp - tt).max()),
    fraction_in_training_split=float(in_train.mean()),
    mae_training_windows=float(np.abs(tp - tt)[in_train].mean()),
    mae_validation_windows=float(np.abs(tp - tt)[~in_train].mean()),
    bias_per_cell={str(c): float((tp - tt)[tb == c].mean()) for c in BATTERIES},
    mae_per_cell={str(c): float(np.abs(tp - tt)[tb == c].mean()) for c in BATTERIES},
)

# ---------------------------------------------------------------- Task 3
a = pd.read_csv(T3 / "TASK3_ALL_CYCLES_RESULTS.csv")
c = pd.read_csv(T3 / "TASK3_COMPARISON_VS_TRUE.csv")
task3 = dict(
    episodes=int(len(a)),
    episodes_completed=int(a["cycle_completed"].sum()),
    max_final_true_soh_spread_within_cycle=float(
        a.groupby("cycle")["final_true_soh"].agg(lambda s: s.max() - s.min()).max()),
    # estimated-SOH scenarios only: TRUE_SOH legitimately tracks the degrading plant
    ems_soh_constant_within_estimated_episodes=bool(
        ((a.loc[a.scenario != "TRUE_SOH", "initial_ems_soh"]
          - a.loc[a.scenario != "TRUE_SOH", "final_ems_soh"]).abs() < 1e-6).all()),
    baseline={r.cycle: dict(distance_km=r.distance_km, energy_kwh=r.energy_kwh,
                            wh_per_km=r.energy_wh_per_km, reward=r.episode_reward,
                            steps=int(r.timesteps), soc_end=r.soc_end)
              for r in a[a.scenario == "TRUE_SOH"].itertuples()},
    vs_true=[dict(cycle=r.cycle, scenario=r.scenario, soh_error_pp=100 * r.soh_error_mean,
                  sigma_shift=r.sigma_diff, energy_wh=r.energy_diff_wh,
                  energy_pct=r.energy_pct, reward_pct=r.reward_pct)
             for r in c.itertuples()],
    max_abs_energy_wh=float(c["energy_diff_wh"].abs().max()),
    max_abs_energy_pct=float(c["energy_pct"].abs().max()),
    max_abs_reward_pct=float(c["reward_pct"].abs().max()),
    sigma_slope=float(np.polyfit(-c["soh_error_mean"], c["sigma_diff"], 1)[0]),
)
# energy sensitivity per cycle: Wh per pp of SOH under-estimate
task3["energy_slope_wh_per_pp"] = {
    cyc: float(np.polyfit(-100 * g["soh_error_mean"], g["energy_diff_wh"], 1)[0])
    for cyc, g in c.groupby("cycle")}

out = dict(dataset=dataset, task1=dict(runs=runs, per_cell=per_cell, overall=overall,
                                       missing_runs=missing, b3_hybrid_lobo=hybrid,
                                       ablation_lobo=ablation),
           trace=trace, task3=task3)
(OUT / "verified_numbers.json").write_text(json.dumps(out, indent=2, default=float))

# ---------------------------------------------------------------- markdown
L = ["# Verified numbers (generated — do not edit by hand)", "",
     "Generated by `results/final_defense_package/scripts/build_verified_numbers.py` "
     "from the raw files listed in that script. Every number in the defense package "
     "should trace to a line here.", "",
     "## Dataset (NASA PCoE, 20-cycle windows)", "",
     "| Cell | Windows | SOH first | SOH last | SOH min |", "|---|---|---|---|---|"]
for b, d in dataset.items():
    L.append(f"| {b} | {d['windows']} | {d['soh_first']:.3f} | {d['soh_last']:.3f} | {d['soh_min']:.3f} |")
L += ["", "## Task 1 — leave-one-battery-out, mean over seeds", "",
      "| Test cell | Model | MAE | RMSE | R² | Bias (pred − true) | Seeds |", "|---|---|---|---|---|---|---|"]
for b in BATTERIES:
    for mk, nm in MODEL_NAMES.items():
        if mk in per_cell[b]:
            m = per_cell[b][mk]
            L.append(f"| {b} | {nm} | {m['mae']:.4f} | {m['rmse']:.4f} | {m['r2']:.3f} | "
                     f"{m['bias']:+.4f} | {','.join(map(str, m['seeds']))} |")
L += ["", "### Overall (mean over runs)", "",
      "| Model | Runs | MAE (as reported) | RMSE | R² | MAE without B0006 | R² without B0006 | Cells with R² < 0 |",
      "|---|---|---|---|---|---|---|---|"]
for mk, nm in MODEL_NAMES.items():
    o = overall[mk]
    L.append(f"| {nm} | {o['runs_reported']} | {o['mae_reported']:.4f} | {o['rmse_reported']:.4f} | "
             f"{o['r2_reported']:.3f} | {o['mae_excl_b0006']:.4f} | {o['r2_excl_b0006']:.3f} | "
             f"{', '.join(o['cells_with_negative_r2']) or '—'} |")
L += ["", "Ridge on B0006 is excluded from the Ridge row (predictions up to "
      f"{max(r['pred_max'] for r in runs if r['model']=='ridge' and r['battery']=='B0006'):.1f}, MAE "
      f"{np.mean([r['mae'] for r in runs if r['model']=='ridge' and r['battery']=='B0006']):.2f}).",
      f"Missing runs: {', '.join(missing) or 'none'}.", "",
      "### b3 hybrid CNN-TCN-LSTM-Attention under LOBO (earlier pipeline, no feature scaling)", "",
      "| Test cell | MAE | RMSE | R² |", "|---|---|---|---|"]
for b, m in hybrid.items():
    L.append(f"| {b} | {m['mae']:.4f} | {m['rmse']:.4f} | {m['r2']:.3f} |")
L.append(f"| mean | {np.mean([m['mae'] for m in hybrid.values()]):.4f} | "
         f"{np.mean([m['rmse'] for m in hybrid.values()]):.4f} | "
         f"{np.mean([m['r2'] for m in hybrid.values()]):.3f} |")
L += ["", "## BMS SOH trace fed to the EMS (`data/bms_soh_trace.npz`)", ""]
for k, v in trace.items():
    L.append(f"- **{k}**: {v}")
L += ["", "## Task 3 — post-fix sensitivity (vs TRUE_SOH)", "",
      "| Cycle | Scenario | SOH error (pp) | Δσ | ΔEnergy (Wh) | ΔEnergy (%) | ΔReward (%) |",
      "|---|---|---|---|---|---|---|"]
for r in task3["vs_true"]:
    L.append(f"| {r['cycle']} | {r['scenario']} | {r['soh_error_pp']:+.2f} | {r['sigma_shift']:+.4f} | "
             f"{r['energy_wh']:+.2f} | {r['energy_pct']:+.3f} | {r['reward_pct']:+.4f} |")
L += ["", "Baselines (TRUE_SOH):", ""]
for cyc, d in task3["baseline"].items():
    L.append(f"- {cyc}: {d['distance_km']:.2f} km, {d['energy_kwh']:.4f} kWh, "
             f"{d['wh_per_km']:.1f} Wh/km, reward {d['reward']:,.0f}, {d['steps']} steps")
for k in ("episodes", "episodes_completed", "max_final_true_soh_spread_within_cycle",
          "ems_soh_constant_within_estimated_episodes", "max_abs_energy_wh", "max_abs_energy_pct",
          "max_abs_reward_pct", "sigma_slope", "energy_slope_wh_per_pp"):
    L.append(f"- **{k}**: {task3[k]}")
(OUT / "VERIFIED_NUMBERS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("wrote", OUT / "verified_numbers.json")
print("wrote", OUT / "VERIFIED_NUMBERS.md")
