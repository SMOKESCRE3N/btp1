"""Check the defense documents against data/verified_numbers.json.

Usage (from the repo root):  python results/final_defense_package/scripts/check_documents.py

Three kinds of checks:
  1. Withdrawn claims. A withdrawn phrase may appear only on a line that also
     marks it as withdrawn, superseded, pre-fix or leak-related.
  2. Required facts. Each key verified number must appear, rounded as the
     documents print it, in every document that reports that quantity.
  3. Task 3 table. Every row of the table in TASK3_FINAL_REPORT.md must match
     the corresponding vs_true row of the JSON.

The script exits with code 1 if any check fails.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / "results" / "final_defense_package"
V = json.loads((PKG / "data" / "verified_numbers.json").read_text(encoding="utf-8"))

DOCS = {
    "core": PKG / "report" / "CORE_TECHNICAL_REPORT.md",
    "handbook": PKG / "numerical_handbook" / "NUMERICAL_RESULTS_HANDBOOK.md",
    "slides": PKG / "presentation" / "DEFENSE_PRESENTATION.md",
    "viva": PKG / "viva" / "VIVA_QA_PREPARATION.md",
    "figidx": PKG / "figures" / "FIGURE_INDEX.md",
    "pkg_readme": PKG / "README.md",
    "project": ROOT / "results" / "final_project_content_report" / "FINAL_COMPREHENSIVE_PROJECT_REPORT.md",
    "inventory": ROOT / "results" / "final_project_content_report" / "PROJECT_FILE_INVENTORY.md",
    "t1_report": ROOT / "bms_gtr" / "results" / "task1_bms_validation" / "TASK1_BMS_VALIDATION_REPORT.md",
    "t1_status": ROOT / "bms_gtr" / "results" / "task1_bms_validation" / "TASK1_FINAL_COMPLETION_STATUS.md",
    "t1_slides": ROOT / "bms_gtr" / "results" / "task1_bms_validation" / "TASK1_PRESENTATION_CONTENT.md",
    "t3_report": ROOT / "results" / "task3_soh_error_sensitivity" / "TASK3_FINAL_REPORT.md",
    "t3_summary": ROOT / "results" / "task3_soh_error_sensitivity" / "TASK3_SENSITIVITY_REPORT.md",
    "t3_status": ROOT / "results" / "task3_soh_error_sensitivity" / "TASK3_COMPLETION_SUMMARY.md",
}
TEXT = {k: p.read_text(encoding="utf-8") for k, p in DOCS.items()}

failures = []


def fail(msg):
    failures.append(msg)
    print("  FAIL:", msg)


# ---------------------------------------------------------------- 1. withdrawn
WITHDRAWN = [
    r"1\.87 ?%", r"1,296,525", r"LSTM_SOH", r"September 2024", r"13/13",
    r"1 ?,?800 kg", r"50 kWh", r"R² 0\.577", r"R² 0\.085", r"first quantitative",
    r"robust (performance )?across all", r"no systematic bias",
]
CONTEXT = re.compile(
    r"withdraw|supersed|pre-fix|before the fix|leak|artefact|artifact|not in any raw|"
    r"could not|no longer|wrong|earlier|first reported|fake|spurious|→|became|"
    r"scored on the estimate|was not|were wrong|is not|instead of|old |manufactur|"
    r"produced|before the fix", re.I)
WINDOW = 8  # a marker on any of the 8 preceding lines (list heading, table header) also counts
print("1. Withdrawn claims outside a withdrawal context")
n_hits = 0
for key, text in TEXT.items():
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        for pat in WITHDRAWN:
            if re.search(pat, line, re.I):
                n_hits += 1
                window = " ".join(lines[max(0, i - 1 - WINDOW):i])
                if not CONTEXT.search(window):
                    fail(f"{DOCS[key].name}:{i}: '{pat}' -> {line.strip()[:120]}")
print(f"  {n_hits} mentions checked")

# ---------------------------------------------------------------- 2. facts
t1 = V["task1"]
pc = t1["per_cell"]
tr = V["trace"]
t3 = V["task3"]


def f3(x):
    return f"{x:.3f}"


def f2(x):
    return f"{x:.2f}"


FACTS = [
    # (label, accepted renderings, docs that must contain one of them)
    ("B0006 LSTM MAE", [f3(pc["B0006"]["lstm"]["mae"])], ["core", "handbook", "slides", "viva", "project", "t1_report", "t1_status"]),
    ("B0006 CNN-LSTM MAE", [f3(pc["B0006"]["cnn_lstm"]["mae"])], ["core", "handbook", "project", "t1_report", "t1_status"]),
    ("B0006 LSTM R2", [f2(pc["B0006"]["lstm"]["r2"]).replace("-", "−"), f2(pc["B0006"]["lstm"]["r2"]), f3(pc["B0006"]["lstm"]["r2"]).replace("-", "−")], ["core", "handbook", "project", "t1_report", "t1_status"]),
    ("CNN-LSTM MAE w/o B0006", [f3(t1["overall"]["cnn_lstm"]["mae_excl_b0006"])], ["core", "handbook", "project", "t1_report", "t1_status"]),
    ("LSTM MAE w/o B0006", [f3(t1["overall"]["lstm"]["mae_excl_b0006"])], ["core", "handbook", "project", "t1_report", "t1_status"]),
    ("Overall LSTM MAE", [f3(t1["overall"]["lstm"]["mae_reported"])], ["core", "handbook", "project", "t1_report", "t1_status"]),
    ("b3 hybrid mean LOBO R2", ["−0.55", "-0.55"], ["core", "handbook", "slides", "project", "t1_report", "t1_status"]),
    ("Trace first value", [f"{tr['first_predicted']:.4f}"], ["core", "handbook", "project", "t3_report", "t3_summary"]),
    ("Trace MAE", [f3(tr["mae"])], ["core", "handbook", "project"]),
    ("Trace max err", [f3(tr["max_abs_err"])], ["core", "handbook", "project"]),
    ("Task 3 max energy Wh", [f"{t3['max_abs_energy_wh']:.2f} Wh"], ["core", "handbook", "slides", "project", "t3_report", "t3_summary", "t3_status"]),
    ("Task 3 max reward %", [f"{t3['max_abs_reward_pct']:.3f} %", f"{t3['max_abs_reward_pct']:.3f}%"], ["core", "handbook", "project", "t3_report", "t3_summary", "t3_status"]),
    ("UDDS baseline energy", [f"{t3['baseline']['UDDS']['energy_kwh']:.4f}"], ["core", "handbook", "project", "t3_report", "t3_summary"]),
    ("HWFET baseline energy", [f"{t3['baseline']['HWFET']['energy_kwh']:.4f}"], ["core", "handbook", "project", "t3_report", "t3_summary"]),
    ("WLTC baseline energy", [f"{t3['baseline']['WLTC_Class3b']['energy_kwh']:.4f}"], ["core", "handbook", "project", "t3_report", "t3_summary"]),
    ("Episodes 18/18", ["18/18", "18 of 18", "All 18 episodes", "all 18 episodes", "(18 episodes"], ["core", "handbook", "project", "t3_report", "t3_status"]),
    ("Vehicle mass", ["1 635 kg", "1635 kg", "1,635 kg"], ["core", "project", "t3_report", "t3_summary"]),
]
print("2. Required facts")
for label, renders, keys in FACTS:
    for k in keys:
        if not any(r in TEXT[k] for r in renders):
            fail(f"{label}: none of {renders} in {DOCS[k].name}")
print(f"  {len(FACTS)} facts checked")

# ---------------------------------------------------------------- 3. Task 3 table
print("3. Task 3 table vs JSON")
cyc_name = {"UDDS": "UDDS", "HWFET": "HWFET", "WLTC_Class3b": "WLTC 3b"}
scn_name = {"BMS_EST_SOH": "BMS_EST", "NEGATIVE_BIAS_1PP": "−1 pp", "NEGATIVE_BIAS_3PP": "−3 pp",
            "NEGATIVE_BIAS_5PP": "−5 pp", "NEGATIVE_BIAS_20PP": "−20 pp"}
rows = 0
for r in t3["vs_true"]:
    want = (f"| {cyc_name[r['cycle']]} | {scn_name[r['scenario']]} | +{r['sigma_shift']:.4f} | "
            f"{r['energy_wh']:.2f} | {r['energy_pct']:.3f} | +{r['reward_pct']:.3f} |").replace("| -", "| −")
    rows += 1
    if want not in TEXT["t3_report"]:
        fail(f"Task 3 row missing or different: {want}")
print(f"  {rows} rows checked")

print()
print("RESULT:", "PASS" if not failures else f"FAIL ({len(failures)} problems)")
sys.exit(1 if failures else 0)
