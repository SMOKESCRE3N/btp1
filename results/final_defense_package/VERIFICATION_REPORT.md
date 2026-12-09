# VERIFICATION REPORT — Final Defense Package

**Date:** 9 Dec 2026
**Scope:** everything in `results/final_defense_package/`, plus the task-level documents it relies on (Task 1, 2 and 3 folders and `results/final_project_content_report/`).
**Baseline:** repository `main` at `1da8781`, which includes the fix commit `ba9cd34` ("Fix SOH estimate leaking into EMS reward and constraints; re-run Task 3").

**Verdict:** the package is consistent with the post-fix code and data, and with the research as scoped. Every number in it traces to a raw result file through `scripts/build_verified_numbers.py`. The withdrawn claims appear only where they are marked as withdrawn. The open limitations are stated in the documents, not hidden. They are listed again in §6.

---

## 1. How to Re-run the Checks

From the repository root:

```
python results/final_defense_package/scripts/build_verified_numbers.py   # raw files → data/verified_numbers.json, data/VERIFIED_NUMBERS.md
python results/final_defense_package/scripts/make_figures.py             # data → figures/fig01–fig07
python results/final_defense_package/scripts/check_documents.py          # documents ↔ verified numbers
```

On Windows, set `PYTHONIOENCODING=utf-8` first.

## 2. Results Re-derived from Raw Files

| Check | Result |
|---|---|
| `build_verified_numbers.py` run twice | identical JSON (deterministic) |
| Task 1 metrics recomputed from the 23 prediction files | match `metrics_by_battery.csv` and `metrics_overall.csv` |
| Old Task 1 B0006 table (LSTM 0.056 / R² 0.085, CNN-LSTM 0.045 / R² 0.577) | not found in any raw file; replaced |
| `run_task3_fixed.py` re-run (numpy 2.5, `np.trapz` aliased) | all 18 rows reproduce the committed CSVs (energy within 0.2 Wh, reward within 16 of about 10⁶); the committed CSVs were kept |
| `validate_task3.py` | 5/5 PASS; output now in `task3_soh_error_sensitivity/validation_results.txt` (it was a console-encoding crash before) |
| Interface separation (true vs estimated SOH in plant, reward and constraints) | holds after the fix; the true SOH depends on the scenario only through the physical torque split (≤ 1.3 × 10⁻⁷) |
| Test suite (run directly, since pytest is not installed) | 25 pass, 4 import errors (mixed import styles, pre-existing), 2 out of date (expect pre-fix behaviour) |

## 3. Document Checks (`scripts/check_documents.py`)

The checker covers 14 documents: the package report, handbook, slides, viva guide, figure index and README; the comprehensive project report and inventory; and the Task 1 and Task 3 reports.

| Check | Result |
|---|---|
| Withdrawn phrases (+1.87 %, 1,296,525, LSTM_SOH, September 2024, 13/13, 1800 kg, 50 kWh, R² 0.577 / 0.085, "robust across all", "no systematic bias", "first quantitative") | 51 mentions, all inside a withdrawal, leak or before/after context |
| 17 key facts present in every document that reports them (B0006 MAE and R², MAE without B0006, b3 LOBO R², trace values, Task 3 maxima and baselines, 18/18, vehicle mass) | PASS |
| Task 3 table (15 rows) vs `verified_numbers.json` | PASS |
| Negative test: a planted "robust across all batteries … +1.87 %" line | caught (2 failures), then removed |

**Also checked by hand:**

- all 7 figures referenced by the documents exist in `figures/`;
- the Task 1 PowerPoint (`bms_gtr/results/task1_bms_validation/TASK1_BMS_VALIDATION_PRESENTATION.pptx`), slides 5–8: the B0006 numbers, "robust", "no systematic bias" and the recommendation were corrected in place. The deck passes the OOXML validator against the original.

**Not covered by the checker:**

- The Task 2 report bodies. They are kept as a historical record under a correction banner.
- `review/REVIEWER_REPORT.md`, a review record that arrived with the fix commit.

## 4. Alignment with Base Paper b1 (Wu et al., J. Power Sources 623, 2024)

| Element | b1 | This project | Status |
|---|---|---|---|
| Vehicle | 1 635 kg, Cd 0.25, A 2.16 m², f 0.016 | same (`vehicle_dynamics.py`) | aligned |
| Battery model | 2-RC; Ebat quoted as 128 kWh | 2-RC, 72 Ah × 255.5 V (≈ 18.4 kWh), taken from Wu et al., *Applied Energy* 376 (2024) | **caveat:** b1's 128 kWh cannot be reconciled with its own model parameters. Now stated in the core report §5.2, the handbook, the Task 3 report and viva Q4b. |
| Ageing | Arrhenius battery ageing; motor CLR | same | aligned |
| Reward | K = (1, 100, 1000, 1000, 0.001) | same (`reward.py`) | aligned |
| Constraints | SOC 0.2–0.9; SOH ≥ 0.8 | same; after the fix they are checked on true SOH | aligned |
| State / action | [v, T, SOC, SOH_bat, SOH_M1, SOH_M2] / σ_tor | same | aligned |
| Agent | DDPG-GRU-SA (trained) | deterministic rule, σ = 0.5 + 0.1·(1 − SOH) | **not reproduced**; stated as a limitation and as future work |
| SOH knowledge | perfect | estimated (the research question) | intended extension |
| Cycles | own driving data + standard cycles | UDDS, HWFET, WLTC 3b | aligned in kind |

## 5. Alignment with Base Paper b3 (Rahman et al., Sci. Rep. 16:9871, 2026)

| Element | b3 | This project | Status |
|---|---|---|---|
| Data | NASA B0005, B0006, B0007, B0018 | same | aligned |
| Features | dQ/dV, dV/dQ, dI/dV, Savitzky–Golay smoothing | same; SG(15, 3), 300-point grid from 2.5 to 4.2 V (`electrochemical.py`) | aligned |
| Model | CNN-TCN-LSTM-Attention | same architecture (150 465 parameters) | aligned |
| Protocol | split within each cell (R² 0.983) | leave-one-battery-out | **intentional difference**: the project's main BMS finding is that b3's accuracy does not transfer (LOBO R² mean −0.55) |
| Ablation | each block adds accuracy | under LOBO, adding TCN and attention lowers R² (+0.26 → −0.52) | reported as a finding |

## 6. Open Limitations (stated in the documents)

1. The EMS trace comes from the b3 hybrid, trained on a random split of all cells, so it is in-sample (80 % of its samples are training windows). It is constant within every episode (0.9533).
2. Task 3 tests only under-estimates. The realistic Task 1 failure, a +12 pp over-estimate on B0006, is not yet fed to the EMS.
3. The policy is a rule with gain 0.1, so the response of σ is set by design.
4. Task 1 has 2 seeds, one run missing (seed 123 / B0018 / CNN-LSTM), an inner validation split that is not grouped by cell, and grid points below the cut-off that are extrapolated.
5. The pack-size mismatch with b1 (18.4 vs 128 kWh) is described in §4.
6. The test suite has 4 import errors and 2 tests that still expect pre-fix behaviour.

## 7. Items for the Team

- **Authors line.** The documents still read "Gitank Rana (BMS), Yash (EMS)". If the group has more members, this line needs to be updated by the team.
- **Pre-fix artefacts kept on purpose:**
  - Task 2: `experiment_output.txt`, `matched_experiment_results.csv`, `integration_summary.json` (see `task2_bms_ems_integration/README_PRE_FIX_ARTEFACTS.md`);
  - Task 3: `experiment_complete.txt` and `experiment_log.txt`.
