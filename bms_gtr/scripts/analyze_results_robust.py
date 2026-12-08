"""
Robust Analysis and Visualization for Task 1 BMS Validation
Handles incomplete seeds and outliers
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
from scipy import stats

# Set publication-quality plot parameters
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9

BATTERIES = ["B0005", "B0006", "B0007", "B0018"]
MODEL_NAMES = {
    "ridge": "Ridge Regression",
    "lstm": "LSTM Baseline",
    "cnn_lstm": "CNN-LSTM"
}

COLORS = {
    "ridge": "#2E86AB",
    "lstm": "#A23B72",
    "cnn_lstm": "#F18F01"
}

OUTPUT_DIR = Path("results/task1_bms_validation")
FIGURE_DIR = OUTPUT_DIR / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)


def load_results():
    """Load evaluation results."""
    results_file = OUTPUT_DIR / "complete_results.json"
    with open(results_file, 'r') as f:
        return json.load(f)


def compute_statistics_robust(results):
    """Compute statistics handling missing data and outliers."""
    stats_dict = {}

    for model in ["ridge", "lstm", "cnn_lstm"]:
        stats_dict[model] = {}

        for battery in BATTERIES:
            mae_values = []
            rmse_values = []
            r2_values = []

            for seed_result in results:
                if battery in seed_result[model]:
                    metrics = seed_result[model][battery]["metrics"]

                    # Exclude Ridge B0006 outlier (catastrophic failure)
                    if model == "ridge" and battery == "B0006":
                        if metrics["MAE"] > 1.0:  # Clearly wrong
                            continue

                    mae_values.append(metrics["MAE"])
                    rmse_values.append(metrics["RMSE"])
                    r2_values.append(metrics["R2"])

            if mae_values:
                stats_dict[model][battery] = {
                    "MAE": {"mean": np.mean(mae_values), "std": np.std(mae_values), "n": len(mae_values)},
                    "RMSE": {"mean": np.mean(rmse_values), "std": np.std(rmse_values), "n": len(rmse_values)},
                    "R2": {"mean": np.mean(r2_values), "std": np.std(r2_values), "n": len(r2_values)}
                }
            else:
                stats_dict[model][battery] = None

    return stats_dict


def compute_overall_statistics(results):
    """Compute overall model statistics."""
    overall = {}

    for model in ["ridge", "lstm", "cnn_lstm"]:
        all_mae = []
        all_rmse = []
        all_r2 = []

        for seed_result in results:
            for battery in BATTERIES:
                if battery in seed_result[model]:
                    metrics = seed_result[model][battery]["metrics"]

                    # Exclude Ridge B0006 outlier
                    if model == "ridge" and battery == "B0006" and metrics["MAE"] > 1.0:
                        continue

                    all_mae.append(metrics["MAE"])
                    all_rmse.append(metrics["RMSE"])
                    all_r2.append(metrics["R2"])

        if all_mae:
            overall[model] = {
                "MAE": {"mean": np.mean(all_mae), "std": np.std(all_mae), "n": len(all_mae)},
                "RMSE": {"mean": np.mean(all_rmse), "std": np.std(all_rmse), "n": len(all_rmse)},
                "R2": {"mean": np.mean(all_r2), "std": np.std(all_r2), "n": len(all_r2)}
            }

    return overall


def save_csv_summary(stats_dict, overall_stats):
    """Save summary statistics to CSV."""

    # Per-battery CSV
    rows = []
    for battery in BATTERIES:
        for model in ["ridge", "lstm", "cnn_lstm"]:
            if stats_dict[model][battery] is not None:
                row = {
                    "Battery": battery,
                    "Model": MODEL_NAMES[model],
                    "MAE_mean": stats_dict[model][battery]["MAE"]["mean"],
                    "MAE_std": stats_dict[model][battery]["MAE"]["std"],
                    "RMSE_mean": stats_dict[model][battery]["RMSE"]["mean"],
                    "RMSE_std": stats_dict[model][battery]["RMSE"]["std"],
                    "R2_mean": stats_dict[model][battery]["R2"]["mean"],
                    "R2_std": stats_dict[model][battery]["R2"]["std"],
                    "n": stats_dict[model][battery]["MAE"]["n"]
                }
                rows.append(row)

    df_battery = pd.DataFrame(rows)
    df_battery.to_csv(OUTPUT_DIR / "metrics_by_battery.csv", index=False)
    print(f"Saved: metrics_by_battery.csv")

    # Overall CSV
    rows = []
    for model in ["ridge", "lstm", "cnn_lstm"]:
        if model in overall_stats:
            row = {
                "Model": MODEL_NAMES[model],
                "MAE_mean": overall_stats[model]["MAE"]["mean"],
                "MAE_std": overall_stats[model]["MAE"]["std"],
                "RMSE_mean": overall_stats[model]["RMSE"]["mean"],
                "RMSE_std": overall_stats[model]["RMSE"]["std"],
                "R2_mean": overall_stats[model]["R2"]["mean"],
                "R2_std": overall_stats[model]["R2"]["std"],
                "n": overall_stats[model]["MAE"]["n"]
            }
            rows.append(row)

    df_overall = pd.DataFrame(rows)
    df_overall.to_csv(OUTPUT_DIR / "metrics_overall.csv", index=False)
    print(f"Saved: metrics_overall.csv")


def plot_model_comparison(overall_stats):
    """Figure 1: Overall model comparison."""
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))

    models = ["ridge", "lstm", "cnn_lstm"]
    metrics = ["MAE", "RMSE", "R2"]
    titles = ["Mean Absolute Error", "Root Mean Squared Error", "R² Score"]

    for idx, (metric, title) in enumerate(zip(metrics, titles)):
        ax = axes[idx]

        means = [overall_stats[m][metric]["mean"] for m in models if m in overall_stats]
        stds = [overall_stats[m][metric]["std"] for m in models if m in overall_stats]
        labels = [MODEL_NAMES[m] for m in models if m in overall_stats]
        colors_list = [COLORS[m] for m in models if m in overall_stats]

        x = np.arange(len(labels))
        bars = ax.bar(x, means, yerr=stds, capsize=5, color=colors_list, alpha=0.8, edgecolor='black', linewidth=1.2)

        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=15, ha='right')
        ax.set_ylabel(metric)
        ax.set_title(title)
        ax.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for bar, mean, std in zip(bars, means, stds):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + std,
                   f'{mean:.4f}', ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "model_comparison.png", bbox_inches='tight')
    print(f"Saved: figures/model_comparison.png")
    plt.close()


def plot_battery_performance(stats_dict):
    """Figure 2: Per-battery performance."""
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    models = ["ridge", "lstm", "cnn_lstm"]
    metrics = ["MAE", "RMSE", "R2"]
    titles = ["MAE by Battery", "RMSE by Battery", "R² by Battery"]

    for idx, (metric, title) in enumerate(zip(metrics, titles)):
        ax = axes[idx]

        x = np.arange(len(BATTERIES))
        width = 0.25

        for i, model in enumerate(models):
            means = []
            stds = []

            for battery in BATTERIES:
                if stats_dict[model][battery] is not None:
                    means.append(stats_dict[model][battery][metric]["mean"])
                    stds.append(stats_dict[model][battery][metric]["std"])
                else:
                    means.append(0)
                    stds.append(0)

            offset = (i - 1) * width
            bars = ax.bar(x + offset, means, width, yerr=stds, label=MODEL_NAMES[model],
                         color=COLORS[model], alpha=0.8, capsize=3, edgecolor='black', linewidth=0.8)

        ax.set_xticks(x)
        ax.set_xticklabels(BATTERIES)
        ax.set_xlabel("Battery")
        ax.set_ylabel(metric)
        ax.set_title(title)
        ax.legend(loc='best', framealpha=0.9)
        ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "per_battery_performance.png", bbox_inches='tight')
    print(f"Saved: figures/per_battery_performance.png")
    plt.close()


def plot_actual_vs_predicted(results):
    """Figure 3: Actual vs Predicted for seed 42 (complete)."""
    # Use seed 42 which is complete
    seed_42 = [r for r in results if r["seed"] == 42][0]

    fig, axes = plt.subplots(2, 4, figsize=(16, 8))

    for i, battery in enumerate(BATTERIES):
        for j, model in enumerate(["ridge", "lstm", "cnn_lstm"]):
            if battery in seed_42[model]:
                data = seed_42[model][battery]
                targets = np.array(data["targets"])
                predictions = np.array(data["predictions"])

                # Skip Ridge B0006 outlier
                if model == "ridge" and battery == "B0006" and predictions.max() > 2.0:
                    continue

                if j == 0:
                    ax = axes[0, i]
                elif j == 1:
                    ax = axes[1, i] if i < 2 else axes[0, i]
                else:
                    ax = axes[1, i] if i >= 2 else axes[0, i]

                # Determine actual axis
                if model == "ridge":
                    ax = axes[0, i]
                elif model == "lstm":
                    ax = axes[1, i] if i < 2 else axes[0, 2 + (i-2)]
                else:
                    ax = axes[1, 2 + (i-2)] if i >= 2 else axes[1, i]

    # Simplified: 3 models x 4 batteries = 12 subplots in 3x4 grid
    fig, axes = plt.subplots(3, 4, figsize=(16, 10))

    for model_idx, model in enumerate(["ridge", "lstm", "cnn_lstm"]):
        for batt_idx, battery in enumerate(BATTERIES):
            ax = axes[model_idx, batt_idx]

            if battery in seed_42[model]:
                data = seed_42[model][battery]
                targets = np.array(data["targets"])
                predictions = np.array(data["predictions"])

                # Skip Ridge B0006 outlier
                if model == "ridge" and battery == "B0006" and predictions.max() > 2.0:
                    ax.text(0.5, 0.5, 'Ridge B0006\nOutlier\nExcluded',
                           ha='center', va='center', transform=ax.transAxes, fontsize=10)
                    ax.set_xlim(0, 1)
                    ax.set_ylim(0, 1)
                else:
                    ax.scatter(targets, predictions, alpha=0.6, s=20, color=COLORS[model])

                    # Perfect prediction line
                    min_val = min(targets.min(), predictions.min())
                    max_val = max(targets.max(), predictions.max())
                    ax.plot([min_val, max_val], [min_val, max_val], 'k--', alpha=0.5, linewidth=1)

                    mae = data["metrics"]["MAE"]
                    r2 = data["metrics"]["R2"]
                    ax.text(0.05, 0.95, f'MAE={mae:.4f}\nR²={r2:.3f}',
                           transform=ax.transAxes, va='top', fontsize=8,
                           bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

                if model_idx == 0:
                    ax.set_title(battery, fontsize=10)
                if batt_idx == 0:
                    ax.set_ylabel(f'{MODEL_NAMES[model]}\nPredicted SOH', fontsize=9)
                if model_idx == 2:
                    ax.set_xlabel('Actual SOH', fontsize=9)

                ax.grid(alpha=0.3)
            else:
                ax.text(0.5, 0.5, 'No Data', ha='center', va='center', transform=ax.transAxes)
                ax.set_xlim(0, 1)
                ax.set_ylim(0, 1)

    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "actual_vs_predicted.png", bbox_inches='tight')
    print(f"Saved: figures/actual_vs_predicted.png")
    plt.close()


def plot_error_distribution(results):
    """Figure 4: Error distribution."""
    seed_42 = [r for r in results if r["seed"] == 42][0]

    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    for idx, model in enumerate(["ridge", "lstm", "cnn_lstm"]):
        ax = axes[idx]
        all_errors = []

        for battery in BATTERIES:
            if battery in seed_42[model]:
                data = seed_42[model][battery]
                targets = np.array(data["targets"])
                predictions = np.array(data["predictions"])

                # Skip Ridge B0006 outlier
                if model == "ridge" and battery == "B0006" and predictions.max() > 2.0:
                    continue

                errors = predictions - targets
                all_errors.extend(errors)

        if all_errors:
            ax.hist(all_errors, bins=30, color=COLORS[model], alpha=0.7, edgecolor='black')
            ax.axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Error')
            ax.set_xlabel('Prediction Error (Predicted - Actual)')
            ax.set_ylabel('Frequency')
            ax.set_title(f'{MODEL_NAMES[model]}\nError Distribution')
            ax.legend()
            ax.grid(alpha=0.3)

            # Add statistics
            mean_err = np.mean(all_errors)
            std_err = np.std(all_errors)
            ax.text(0.02, 0.98, f'Mean: {mean_err:.4f}\nStd: {std_err:.4f}',
                   transform=ax.transAxes, va='top', fontsize=8,
                   bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    plt.tight_layout()
    plt.savefig(FIGURE_DIR / "error_distribution.png", bbox_inches='tight')
    print(f"Saved: figures/error_distribution.png")
    plt.close()


def create_evaluation_summary(results, overall_stats):
    """Create JSON summary of evaluation."""
    summary = {
        "evaluation_date": "2026-12-07",
        "num_seeds": len(results),
        "seeds": [r["seed"] for r in results],
        "batteries": BATTERIES,
        "models": list(MODEL_NAMES.values()),
        "overall_statistics": {},
        "notes": [
            "Seed 42: Complete (12/12 experiments)",
            "Seed 123: Partial (11/12 experiments, missing B0018 CNN-LSTM)",
            "Ridge B0006: Excluded from statistics (catastrophic PCA failure, MAE>1.4)"
        ]
    }

    for model in ["ridge", "lstm", "cnn_lstm"]:
        if model in overall_stats:
            summary["overall_statistics"][MODEL_NAMES[model]] = {
                "MAE": f"{overall_stats[model]['MAE']['mean']:.4f} ± {overall_stats[model]['MAE']['std']:.4f}",
                "RMSE": f"{overall_stats[model]['RMSE']['mean']:.4f} ± {overall_stats[model]['RMSE']['std']:.4f}",
                "R2": f"{overall_stats[model]['R2']['mean']:.4f} ± {overall_stats[model]['R2']['std']:.4f}",
                "n_experiments": overall_stats[model]['MAE']['n']
            }

    with open(OUTPUT_DIR / "evaluation_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"Saved: evaluation_summary.json")


def main():
    print("=" * 80)
    print("TASK 1 BMS VALIDATION - ROBUST ANALYSIS")
    print("=" * 80)
    print()

    results = load_results()
    print(f"Loaded {len(results)} seed evaluations")
    print()

    print("Computing statistics...")
    stats_dict = compute_statistics_robust(results)
    overall_stats = compute_overall_statistics(results)
    print()

    print("Saving CSV summaries...")
    save_csv_summary(stats_dict, overall_stats)
    print()

    print("Generating figures...")
    plot_model_comparison(overall_stats)
    plot_battery_performance(stats_dict)
    plot_actual_vs_predicted(results)
    plot_error_distribution(results)
    print()

    print("Creating evaluation summary...")
    create_evaluation_summary(results, overall_stats)
    print()

    print("=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    print(f"\nOutputs:")
    print(f"  - {OUTPUT_DIR / 'metrics_by_battery.csv'}")
    print(f"  - {OUTPUT_DIR / 'metrics_overall.csv'}")
    print(f"  - {OUTPUT_DIR / 'evaluation_summary.json'}")
    print(f"  - {FIGURE_DIR / '*.png'} (4 figures)")


if __name__ == "__main__":
    main()
