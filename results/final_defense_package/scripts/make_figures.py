"""Regenerate every figure in results/final_defense_package/figures from raw data.

Run from the repository root (after build_verified_numbers.py):
    python results/final_defense_package/scripts/make_figures.py

Sources: Task 1 raw LOBO JSONs, the hybrid LOBO summary, the BMS SOH trace the
EMS loads, and the post-fix Task 3 CSVs. No figure is drawn from a summary
document.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
FIG = ROOT / "results" / "final_defense_package" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
V = json.loads((ROOT / "results/final_defense_package/data/verified_numbers.json").read_text())
RAW = ROOT / "bms_gtr/results/task1_bms_validation/raw_results"
T3 = ROOT / "results/task3_soh_error_sensitivity"

# Reference categorical palette (fixed order) + text inks
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, CRIT = "#191919", "#666666", "#e6e6e6", "#dc3c3d"
MODELS = [("ridge", "Ridge+PCA", BLUE), ("lstm", "LSTM", ORANGE), ("cnn_lstm", "CNN-LSTM", AQUA)]
CYCLES = [("UDDS", BLUE), ("HWFET", ORANGE), ("WLTC_Class3b", AQUA)]
CELLS = ["B0005", "B0006", "B0007", "B0018"]

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 11,
    "axes.titlecolor": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "legend.frameon": False, "savefig.dpi": 200, "savefig.bbox": "tight",
    "lines.linewidth": 2,
})


def raw(seed, cell, model):
    r = json.loads((RAW / f"seed_{seed}_{cell}_{model}.json").read_text())
    return np.asarray(r["targets"]), np.asarray(r["predictions"])


def save(fig, name):
    fig.savefig(FIG / name, facecolor="white")
    plt.close(fig)
    print("wrote", name)


# ------------------------------------------------------------ fig01 per-cell LOBO
pc = V["task1"]["per_cell"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
x = np.arange(len(CELLS))
w = 0.26
for ax, key, lab, clip in ((axes[0], "mae", "MAE (SOH fraction)", 0.16),
                           (axes[1], "r2", "R²", -3.2)):
    for i, (mk, nm, col) in enumerate(MODELS):
        vals = [pc[c][mk][key] if mk in pc[c] else np.nan for c in CELLS]
        shown = [min(v, clip) if key == "mae" else max(v, clip) for v in vals]
        ax.bar(x + (i - 1) * w, shown, w - 0.03, color=col, label=nm, zorder=3)
        for j, (v, s) in enumerate(zip(vals, shown)):
            if v != s:  # off-scale bar: say so in text
                ax.annotate(f"{v:.2f}\n(off scale)" if key == "mae" else f"{v:.0f}\n(off scale)",
                            (x[j] + (i - 1) * w, s), ha="center",
                            va="bottom" if key == "mae" else "top",
                            xytext=(0, 3 if key == "mae" else -3), textcoords="offset points",
                            fontsize=8, color=INK)
    ax.set_xticks(x, CELLS)
    ax.set_xlabel("Held-out test cell")
    ax.set_ylabel(lab)
    if key == "r2":
        ax.axhline(0, color=INK2, lw=1)
        ax.set_ylim(-3.6, 1.1)
    else:
        ax.set_ylim(0, 0.18)
axes[0].set_title("Error on the unseen cell (lower is better)", loc="left")
axes[1].set_title("R² on the unseen cell (below 0 = worse than the cell's mean)", loc="left")
axes[0].legend(loc="upper right")
fig.suptitle("Task 1 — leave-one-battery-out SOH estimation (mean of seeds 42 and 123)",
             x=0.01, ha="left", color=INK, fontsize=12)
save(fig, "fig01_task1_lobo_per_cell.png")

# ------------------------------------------------------------ fig02 predictions per cell
fig, axes = plt.subplots(2, 2, figsize=(11, 7), sharey=True)
for ax, cell in zip(axes.flat, CELLS):
    t, _ = raw(42, cell, "lstm")
    k = np.arange(len(t))
    ax.plot(k, t, color=INK, lw=2, label="Measured SOH")
    for mk, nm, col in MODELS[1:]:
        _, p = raw(42, cell, mk)
        ax.plot(k, p, color=col, lw=1.6, label=nm)
    m = pc[cell]
    ax.set_title(f"{cell} held out — LSTM MAE {m['lstm']['mae']:.3f}, "
                 f"CNN-LSTM MAE {m['cnn_lstm']['mae']:.3f}", loc="left", fontsize=10)
    ax.set_xlabel("20-cycle window index")
    ax.set_ylabel("SOH")
axes[0, 0].legend(loc="lower left")
axes[0, 1].annotate("Both models over-estimate\nSOH by ~12 pp on B0006",
                    xy=(118, 0.925), xytext=(55, 0.62), fontsize=9, color=INK,
                    arrowprops=dict(arrowstyle="->", color=INK2))
fig.suptitle("Task 1 — measured vs predicted SOH on each unseen cell (seed 42)",
             x=0.01, ha="left", color=INK, fontsize=12)
fig.tight_layout()
save(fig, "fig02_task1_lobo_predictions.png")

# ------------------------------------------------------------ fig03 b3 hybrid under LOBO
hy = V["task1"]["b3_hybrid_lobo"]
fig, ax = plt.subplots(figsize=(8, 4.2))
r2 = [hy[c]["r2"] for c in CELLS]
ax.bar(x, r2, 0.5, color=BLUE, zorder=3, label="b3 hybrid, our LOBO test")
for j, v in enumerate(r2):
    ax.annotate(f"{v:.2f}", (x[j], v), ha="center", va="top", xytext=(0, -3),
                textcoords="offset points", fontsize=9, color=INK)
ax.axhline(0.983, color=ORANGE, lw=2, ls="--", label="b3 paper (within-cell split): 0.983")
ax.axhline(0, color=INK2, lw=1)
ax.set_xticks(x, CELLS)
ax.set_xlabel("Held-out test cell")
ax.set_ylabel("R²")
ax.set_ylim(-1.6, 1.2)
ax.legend(loc="lower left")
ax.set_title("CNN-TCN-LSTM-Attention (b3) does not transfer to an unseen cell",
             loc="left", color=INK)
save(fig, "fig03_b3_hybrid_lobo_vs_paper.png")

# ------------------------------------------------------------ fig04 BMS trace
tr = np.load(ROOT / "ems_yash/hev-rl-project/data/bms_soh_trace.npz", allow_pickle=True)
tp, tt, tb = tr["soh_predicted"], tr["soh_true"], tr["batteries"]
fig, ax = plt.subplots(figsize=(11, 4.2))
k = np.arange(len(tt))
start = 0
for i, cell in enumerate(CELLS):
    n = int((tb == cell).sum())
    if i % 2 == 0:
        ax.axvspan(start, start + n, color="#f4f4f4", zorder=0)
    ax.text(start + n / 2, 1.005, cell, ha="center", va="bottom", color=INK2, fontsize=9)
    start += n
ax.plot(k, tt, color=INK, lw=1.8, label="Measured SOH")
ax.plot(k, tp, color=BLUE, lw=1.6, label="Hybrid model estimate (trace)")
ax.scatter([0], [tp[0]], s=60, color=ORANGE, zorder=5, edgecolor="white", linewidth=2)
ax.annotate(f"Only value the EMS ever reads: {tp[0]:.4f}\n(samples are 72 000 s apart;\n"
            "every drive cycle is ≤ 1 800 s)", (0, tp[0]), xytext=(40, 0.62),
            fontsize=9, color=INK, arrowprops=dict(arrowstyle="->", color=INK2))
ax.set_ylim(0.52, 1.03)
ax.set_xlabel("Trace sample (one 20-cycle window; four cells concatenated)")
ax.set_ylabel("SOH")
ax.legend(loc="lower right")
ax.set_title(f"BMS SOH trace given to the EMS — MAE {V['trace']['mae']:.3f}, "
             f"{100*V['trace']['fraction_in_training_split']:.0f} % of samples were training windows",
             loc="left", color=INK)
save(fig, "fig04_bms_soh_trace.png")

# ------------------------------------------------------------ Task 3
c = pd.read_csv(T3 / "TASK3_COMPARISON_VS_TRUE.csv")
c["err_pp"] = -100 * c["soh_error_mean"]

# fig05 energy
fig, ax = plt.subplots(figsize=(8, 4.4))
for cyc, col in CYCLES:
    g = c[c.cycle == cyc]
    ax.plot(g.err_pp, g.energy_diff_wh, color=col, marker="o", ms=7,
            mec="white", mew=2, label=cyc.replace("_", " "))
    ax.annotate(cyc.replace("_Class3b", " 3b"), (g.err_pp.iloc[-1], g.energy_diff_wh.iloc[-1]),
                xytext=(6, 0), textcoords="offset points", va="center", fontsize=9, color=INK)
ax.axhline(0, color=INK2, lw=1)
ax.set_xlim(0, 30)
ax.set_xlabel("SOH under-estimate seen by the policy (percentage points)")
ax.set_ylabel("Energy change vs TRUE_SOH (Wh)")
ax.legend(loc="lower left")
ax.set_title("Task 3 — energy effect of SOH error: at most 2.7 Wh (0.19 %) per cycle",
             loc="left", color=INK)
save(fig, "fig05_task3_energy_vs_soh_error.png")

# fig06 torque split
fig, ax = plt.subplots(figsize=(8, 4.4))
for cyc, col in CYCLES:
    g = c[c.cycle == cyc]
    ax.plot(g.err_pp, g.sigma_diff, color=col, marker="o", ms=7, mec="white", mew=2,
            label=cyc.replace("_", " "))
xx = np.array([0, 26])
ax.plot(xx, 0.001 * xx, color=INK2, lw=1, ls="--", label="Δσ = 0.1 × ΔSOH (policy rule)")
ax.set_xlim(0, 27)
ax.set_xlabel("SOH under-estimate seen by the policy (percentage points)")
ax.set_ylabel("Mean torque-split change Δσ")
ax.legend(loc="upper left")
ax.set_title("Task 3 — Δσ = 0.1 × SOH error on all three cycles (the lines overlap)",
             loc="left", color=INK)
save(fig, "fig06_task3_sigma_vs_soh_error.png")

# fig07 reward
fig, ax = plt.subplots(figsize=(8, 4.4))
for cyc, col in CYCLES:
    g = c[c.cycle == cyc]
    ax.plot(g.err_pp, g.reward_pct, color=col, marker="o", ms=7, mec="white", mew=2,
            label=cyc.replace("_", " "))
ax.axhline(0, color=INK2, lw=1)
ax.set_xlim(0, 27)
ax.set_xlabel("SOH under-estimate seen by the policy (percentage points)")
ax.set_ylabel("Reward change vs TRUE_SOH (%)")
ax.legend(loc="upper left")
ax.set_title("Task 3 — reward (computed on true SOH) moves by at most 0.021 %",
             loc="left", color=INK)
save(fig, "fig07_task3_reward_vs_soh_error.png")
