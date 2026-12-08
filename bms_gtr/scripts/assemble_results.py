"""
Assemble Results from Raw Individual Experiment Files
Combines incremental saves into complete_results.json
"""

import json
from pathlib import Path
import numpy as np

RAW_RESULT_DIR = Path("results/task1_bms_validation/raw_results")
OUTPUT_FILE = Path("results/task1_bms_validation/complete_results.json")

BATTERIES = ["B0005", "B0006", "B0007", "B0018"]
MODELS = ["ridge", "lstm", "cnn_lstm"]


def load_all_raw_results():
    """Load all individual experiment results."""
    if not RAW_RESULT_DIR.exists():
        print(f"Error: {RAW_RESULT_DIR} does not exist")
        return None

    results_by_seed = {}

    for filepath in sorted(RAW_RESULT_DIR.glob("seed_*.json")):
        try:
            with open(filepath) as f:
                data = json.load(f)

            seed = data["seed"]
            battery = data["battery"]
            model = data["model"]

            if seed not in results_by_seed:
                results_by_seed[seed] = {
                    "seed": seed,
                    "ridge": {},
                    "lstm": {},
                    "cnn_lstm": {}
                }

            results_by_seed[seed][model][battery] = {
                "metrics": data["metrics"],
                "predictions": data["predictions"],
                "targets": data["targets"]
            }

            print(f"OK Loaded: seed={seed}, battery={battery}, model={model}")

        except Exception as e:
            print(f"X Error loading {filepath.name}: {e}")

    return results_by_seed


def validate_results(results_by_seed):
    """Check completeness of results."""
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)

    seeds = sorted(results_by_seed.keys())

    for seed in seeds:
        print(f"\nSeed {seed}:")
        seed_data = results_by_seed[seed]

        for model in MODELS:
            batteries_complete = list(seed_data[model].keys())
            completeness = len(batteries_complete)
            status = "✓ COMPLETE" if completeness == 4 else f"⚠ PARTIAL ({completeness}/4)"
            print(f"  {model:12s}: {status} - {batteries_complete}")

    # Overall statistics
    total_expected = len(seeds) * len(MODELS) * len(BATTERIES)
    total_found = sum(
        len(seed_data[model])
        for seed_data in results_by_seed.values()
        for model in MODELS
    )

    print(f"\nOverall: {total_found}/{total_expected} experiments found")

    return seeds, total_found, total_expected


def main():
    print("Assembling results from raw experiment files...")
    print(f"Source: {RAW_RESULT_DIR}")
    print(f"Output: {OUTPUT_FILE}\n")

    # Load all results
    results_by_seed = load_all_raw_results()

    if not results_by_seed:
        print("No results found. Run validated_evaluation_v2.py first.")
        return

    # Validate
    seeds, total_found, total_expected = validate_results(results_by_seed)

    if total_found == 0:
        print("\nError: No complete experiments found")
        return

    # Convert to list format (expected by analyze_results.py)
    complete_results = [results_by_seed[seed] for seed in sorted(seeds)]

    # Save
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(complete_results, f, indent=2)

    print(f"\n✓ Assembled results saved to: {OUTPUT_FILE}")
    print(f"  Seeds: {seeds}")
    print(f"  Experiments: {total_found}/{total_expected}")

    if total_found < total_expected:
        print(f"\n⚠ Warning: Only {total_found}/{total_expected} experiments completed")
        print("  Some seeds or batteries may be incomplete")


if __name__ == "__main__":
    main()
