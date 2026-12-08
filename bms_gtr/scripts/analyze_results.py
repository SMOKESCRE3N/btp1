"""
Analysis and Visualization Script for Task 1 BMS Validation

Generates:
1. Publication-quality figures
2. Statistical analysis across seeds
3. Cross-battery generalization analysis
4. Per-SOH-range performance analysis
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


def load_results(results_file):
    """Load evaluation results from JSON."""
    with open(results_file, 'r') as f:
        return json.load(f)


def compute_statistics(results):
    """
    Compute mean and std across seeds for each model and battery.

    Returns:
        dict: Statistics organized by model and metric
    """
    stats_dict = {}

    for model in ["ridge", "lstm", "cnn_lstm"]:
        stats_dict[model] = {}

        for battery in BATTERIES:
            mae_values = [r[model][battery]["metrics"]["MAE"] for r in results]
            rmse_values = [r[model][battery]["metrics"]["RMSE"] for r in results]
            r2_values = [r[model][battery]["metrics"]["R2"] for r in results]

            stats_dict[model][battery] = {
                "MAE_mean": np.mean(mae_values),
                "MAE_std": np.std(mae_values),
                "RMSE_mean": np.mean(rmse_values),
                "RMSE_std": np.std(rmse_values),
                "R2_mean": np.mean(r2_values),
                "R2_std": np.std(r2_values)
            }

        # Overall statistics
        all_mae = []
        all_rmse = []
        all_r2 = []

        for battery in BATTERIES:
            all_mae.extend([r[model][battery]["metrics"]["MAE"] for r in results])
            all_rmse.extend([r[model][battery]["metrics"]["RMSE"] for r in results])
            all_r2.extend([r[model][battery]["metrics"]["R2"] for r in results])

        stats_dict[model]["overall"] = {
            "MAE_mean": np.mean(all_mae),
            "MAE_std": np.std(all_mae),
            "RMSE_mean": np.mean(all_rmse),
            "RMSE_std": np.std(all_rmse),
            "R2_mean": np.mean(all_r2),
            "R2_std": np.std(all_r2)
        }

    return stats_dict


def save_metrics_csv(stats_dict, output_dir):
    """Save metrics to CSV files."""

    # Per-battery metrics
    rows = []
    for model in ["ridge", "lstm", "cnn_lstm"]:
        for battery in BATTERIES:
            s = stats_dict[model][battery]
            rows.append({
                "Model": MODEL_NAMES[model],
                "Battery": battery,
                "MAE_mean": s["MAE_mean"],
                "MAE_std": s["MAE_std"],
                "RMSE_mean": s["RMSE_mean"],
                "RMSE_std": s["RMSE_std"],
                "R2_mean": s["R2_mean"],
                "R2_std": s["R2_std"]
            })

    df_battery = pd.DataFrame(rows)
    df_battery.to_csv(output_dir / "metrics_by_battery.csv", index=False)

    # Overall metrics
    rows_overall = []
    for model in ["ridge", "lstm", "cnn_lstm"]:
        s = stats_dict[model]["overall"]
        rows_overall.append({
            "Model": MODEL_NAMES[model],
            "MAE_mean": s["MAE_mean"],
            "MAE_std": s["MAE_std"],
            "RMSE_mean": s["RMSE_mean"],
            "RMSE_std": s["RMSE_std"],
            "R2_mean": s["R2_mean"],
            "R2_std": s["R2_std"]
        })

    df_overall = pd.DataFrame(rows_overall)
    df_overall.to_csv(output_dir / "metrics_overall.csv", index=False)

    print(f"✓ Saved: metrics_by_battery.csv")
    print(f"✓ Saved: metrics_overall.csv")


def plot_model_comparison(stats_dict, output_dir):
    """
    Create bar plots comparing models across metrics.
    """
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    models = ["ridge", "lstm", "cnn_lstm"]
    model_labels = [MODEL_NAMES[m] for m in models]
    x = np.arange(len(model_labels))
    width = 0.6

    # MAE
    mae_means = [stats_dict[m]["overall"]["MAE_mean"] for m in models]
    mae_stds = [stats_dict[m]["overall"]["MAE_std"] for m in models]

    axes[0].bar(x, mae_means, width, yerr=mae_stds, capsize=5,
                color=[COLORS[m] for m in models], alpha=0.8, edgecolor='black', linewidth=1)
    axes[0].set_ylabel('MAE')
    axes[0].set_title('Mean Absolute Error')
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(model_labels, rotation=15, ha='right')
    axes[0].grid(axis='y', alpha=0.3)

    # RMSE
    rmse_means = [stats_dict[m]["overall"]["RMSE_mean"] for m in models]
    rmse_stds = [stats_dict[m]["overall"]["RMSE_std"] for m in models]

    axes[1].bar(x, rmse_means, width, yerr=rmse_stds, capsize=5,
                color=[COLORS[m] for m in models], alpha=0.8, edgecolor='black', linewidth=1)
    axes[1].set_ylabel('RMSE')
    axes[1].set_title('Root Mean Squared Error')
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(model_labels, rotation=15, ha='right')
    axes[1].grid(axis='y', alpha=0.3)

    # R²
    r2_means = [stats_dict[m]["overall"]["R2_mean"] for m in models]
    r2_stds = [stats_dict[m]["overall"]["R2_std"] for m in models]

    axes[2].bar(x, r2_means, width, yerr=r2_stds, capsize=5,
                color=[COLORS[m] for m in models], alpha=0.8, edgecolor='black', linewidth=1)
    axes[2].set_ylabel('R²')
    axes[2].set_title('Coefficient of Determination')
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(model_labels, rotation=15, ha='right')
    axes[2].axhline(0, color='red', linestyle='--', linewidth=1, alpha=0.5)
    axes[2].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "model_comparison.png", bbox_inches='tight')
    plt.close()

    print(f"✓ Saved: model_comparison.png")


def plot_per_battery_performance(stats_dict, output_dir):
    """
    Create grouped bar plots showing performance per battery.
    """
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))

    models = ["ridge", "lstm", "cnn_lstm"]
    x = np.arange(len(BATTERIES))
    width = 0.25

    # MAE
    for i, model in enumerate(models):
        means = [stats_dict[model][b]["MAE_mean"] for b in BATTERIES]
        stds = [stats_dict[model][b]["MAE_std"] for b in BATTERIES]
        axes[0].bar(x + i*width, means, width, yerr=stds, capsize=3,
                   label=MODEL_NAMES[model], color=COLORS[model], alpha=0.8, edgecolor='black', linewidth=0.5)

    axes[0].set_ylabel('MAE')
    axes[0].set_title('MAE by Test Battery')
    axes[0].set_xticks(x + width)
    axes[0].set_xticklabels(BATTERIES)
    axes[0].legend()
    axes[0].grid(axis='y', alpha=0.3)

    # RMSE
    for i, model in enumerate(models):
        means = [stats_dict[model][b]["RMSE_mean"] for b in BATTERIES]
        stds = [stats_dict[model][b]["RMSE_std"] for b in BATTERIES]
        axes[1].bar(x + i*width, means, width, yerr=stds, capsize=3,
                   label=MODEL_NAMES[model], color=COLORS[model], alpha=0.8, edgecolor='black', linewidth=0.5)

    axes[1].set_ylabel('RMSE')
    axes[1].set_title('RMSE by Test Battery')
    axes[1].set_xticks(x + width)
    axes[1].set_xticklabels(BATTERIES)
    axes[1].legend()
    axes[1].grid(axis='y', alpha=0.3)

    # R²
    for i, model in enumerate(models):
        means = [stats_dict[model][b]["R2_mean"] for b in BATTERIES]
        stds = [stats_dict[model][b]["R2_std"] for b in BATTERIES]
        axes[2].bar(x + i*width, means, width, yerr=stds, capsize=3,
                   label=MODEL_NAMES[model], color=COLORS[model], alpha=0.8, edgecolor='black', linewidth=0.5)

    axes[2].set_ylabel('R²')
    axes[2].set_title('R² by Test Battery')
    axes[2].set_xticks(x + width)
    axes[2].set_xticklabels(BATTERIES)
    axes[2].axhline(0, color='red', linestyle='--', linewidth=1, alpha=0.5)
    axes[2].legend()
    axes[2].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "per_battery_performance.png", bbox_inches='tight')
    plt.close()

    print(f"✓ Saved: per_battery_performance.png")


def plot_actual_vs_predicted(results, stats_dict, output_dir):
    """
    Create actual vs predicted plots for best performing model.
    """
    # Use first seed's results for visualization
    seed_results = results[0]

    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    axes = axes.flatten()

    best_model = "cnn_lstm"  # Based on ablation study

    for idx, battery in enumerate(BATTERIES):
        actual = np.array(seed_results[best_model][battery]["targets"])
        predicted = np.array(seed_results[best_model][battery]["predictions"])

        axes[idx].scatter(actual, predicted, alpha=0.6, s=30, color=COLORS[best_model])

        # Perfect prediction line
        min_val = min(actual.min(), predicted.min())
        max_val = max(actual.max(), predicted.max())
        axes[idx].plot([min_val, max_val], [min_val, max_val], 'r--', linewidth=2, alpha=0.7, label='Perfect')

        # Metrics
        mae = stats_dict[best_model][battery]["MAE_mean"]
        r2 = stats_dict[best_model][battery]["R2_mean"]

        axes[idx].set_xlabel('Actual SOH')
        axes[idx].set_ylabel('Predicted SOH')
        axes[idx].set_title(f'{battery}\nMAE={mae:.4f}, R²={r2:.4f}')
        axes[idx].legend()
        axes[idx].grid(alpha=0.3)
        axes[idx].set_aspect('equal', adjustable='box')

    plt.suptitle(f'Actual vs Predicted SOH - {MODEL_NAMES[best_model]}', fontsize=14, y=1.00)
    plt.tight_layout()
    plt.savefig(output_dir / "actual_vs_predicted.png", bbox_inches='tight')
    plt.close()

    print(f"✓ Saved: actual_vs_predicted.png")


def plot_error_distribution(results, output_dir):
    """
    Plot error distribution across all test samples.
    """
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))

    for idx, model in enumerate(["ridge", "lstm", "cnn_lstm"]):
        all_errors = []

        for seed_results in results:
            for battery in BATTERIES:
                actual = np.array(seed_results[model][battery]["targets"])
                predicted = np.array(seed_results[model][battery]["predictions"])
                errors = predicted - actual
                all_errors.extend(errors)

        all_errors = np.array(all_errors)

        axes[idx].hist(all_errors, bins=30, color=COLORS[model], alpha=0.7, edgecolor='black')
        axes[idx].axvline(0, color='red', linestyle='--', linewidth=2, label='Zero Error')
        axes[idx].set_xlabel('Prediction Error (Predicted - Actual)')
        axes[idx].set_ylabel('Frequency')
        axes[idx].set_title(f'{MODEL_NAMES[model]}\nMean Error: {all_errors.mean():.4f}')
        axes[idx].legend()
        axes[idx].grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "error_distribution.png", bbox_inches='tight')
    plt.close()

    print(f"✓ Saved: error_distribution.png")


def analyze_soh_range_performance(results, output_dir):
    """
    Analyze performance across different SOH ranges.
    """
    soh_bins = [(0.5, 0.7), (0.7, 0.85), (0.85, 1.0)]
    bin_labels = ["50-70%", "70-85%", "85-100%"]

    model_results = {model: {label: [] for label in bin_labels} for model in ["ridge", "lstm", "cnn_lstm"]}

    for seed_results in results:
        for model in ["ridge", "lstm", "cnn_lstm"]:
            for battery in BATTERIES:
                actual = np.array(seed_results[model][battery]["targets"])
                predicted = np.array(seed_results[model][battery]["predictions"])
                errors = np.abs(predicted - actual)

                for (low, high), label in zip(soh_bins, bin_labels):
                    mask = (actual >= low) & (actual < high)
                    if mask.sum() > 0:
                        model_results[model][label].extend(errors[mask])

    # Plot
    fig, ax = plt.subplots(figsize=(10, 6))

    x = np.arange(len(bin_labels))
    width = 0.25

    for idx, model in enumerate(["ridge", "lstm", "cnn_lstm"]):
        means = [np.mean(model_results[model][label]) if len(model_results[model][label]) > 0 else 0
                 for label in bin_labels]
        stds = [np.std(model_results[model][label]) if len(model_results[model][label]) > 0 else 0
                for label in bin_labels]

        ax.bar(x + idx*width, means, width, yerr=stds, capsize=3,
               label=MODEL_NAMES[model], color=COLORS[model], alpha=0.8, edgecolor='black', linewidth=0.5)

    ax.set_ylabel('Mean Absolute Error')
    ax.set_title('Performance Across SOH Ranges')
    ax.set_xticks(x + width)
    ax.set_xticklabels(bin_labels)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "soh_range_performance.png", bbox_inches='tight')
    plt.close()

    print(f"✓ Saved: soh_range_performance.png")


def generate_summary_statistics(results, stats_dict, output_dir):
    """
    Generate comprehensive summary statistics.
    """
    summary = {
        "evaluation_date": "2026-12-06",
        "num_seeds": len(results),
        "seeds": [r["seed"] for r in results],
        "batteries": BATTERIES,
        "models": list(MODEL_NAMES.values()),
        "statistics": {}
    }

    for model in ["ridge", "lstm", "cnn_lstm"]:
        summary["statistics"][MODEL_NAMES[model]] = {
            "overall": stats_dict[model]["overall"],
            "per_battery": {b: stats_dict[model][b] for b in BATTERIES}
        }

    # Save as JSON
    with open(output_dir / "evaluation_summary.json", 'w') as f:
        json.dump(summary, f, indent=2)

    print(f"✓ Saved: evaluation_summary.json")


def main():
    """Main analysis and visualization pipeline."""

    print("\n" + "="*80)
    print("BMS VALIDATION - ANALYSIS & VISUALIZATION")
    print("="*80 + "\n")

    input_dir = Path("results/task1_bms_validation")
    output_dir = input_dir

    results_file = input_dir / "complete_results.json"

    if not results_file.exists():
        print(f"ERROR: Results file not found: {results_file}")
        print("Please run validated_evaluation.py first.")
        return

    print(f"Loading results from: {results_file}\n")
    results = load_results(results_file)

    print(f"Loaded {len(results)} seed evaluations\n")

    # Compute statistics
    print("Computing statistics across seeds...")
    stats_dict = compute_statistics(results)
    print("✓ Statistics computed\n")

    # Save CSV files
    print("Saving metrics to CSV...")
    save_metrics_csv(stats_dict, output_dir)
    print()

    # Generate summary
    print("Generating summary statistics...")
    generate_summary_statistics(results, stats_dict, output_dir)
    print()

    # Create visualizations
    print("Creating visualizations...")
    plot_model_comparison(stats_dict, output_dir)
    plot_per_battery_performance(stats_dict, output_dir)
    plot_actual_vs_predicted(results, stats_dict, output_dir)
    plot_error_distribution(results, output_dir)
    analyze_soh_range_performance(results, output_dir)
    print()

    # Print summary to console
    print("="*80)
    print("FINAL RESULTS SUMMARY")
    print("="*80 + "\n")

    for model in ["ridge", "lstm", "cnn_lstm"]:
        print(f"\n{MODEL_NAMES[model]}:")
        print("-" * 60)

        for battery in BATTERIES:
            s = stats_dict[model][battery]
            print(f"  {battery}: MAE={s['MAE_mean']:.4f}±{s['MAE_std']:.4f}, "
                  f"R²={s['R2_mean']:.4f}±{s['R2_std']:.4f}")

        s = stats_dict[model]["overall"]
        print(f"  Overall: MAE={s['MAE_mean']:.4f}±{s['MAE_std']:.4f}, "
              f"R²={s['R2_mean']:.4f}±{s['R2_std']:.4f}")

    print("\n" + "="*80)
    print("Analysis complete. All outputs saved to:")
    print(f"  {output_dir.absolute()}")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
