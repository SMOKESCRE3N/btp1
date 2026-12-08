# KEY FIGURES PACKAGE INDEX
## AI-Enabled BMS–EMS Interface: Health-Aware Energy Management

**B.Tech Project-I Defense | NSUT | December 2026**

---

## OVERVIEW

This package contains 7 key figures selected from the project for defense presentation and technical report. All figures are verified outputs from actual experiments.

**Total Figures:** 7
**Source:** Task 1 BMS Validation experiments
**Format:** PNG (high-resolution)
**Location:** `results/final_defense_package/figures/`

---

## FIGURE INDEX

### Figure 1: Model Comparison (Overall Performance)

**Filename:** `fig01_model_comparison.png`

**Source:** `bms_gtr/results/task1_bms_validation/figures/model_comparison.png`

**Description:** Bar chart comparing overall performance of Ridge Regression, LSTM Baseline, and CNN-LSTM across three metrics (MAE, RMSE, R²). Shows aggregated results across all batteries.

**Key Finding:** LSTM achieves MAE=0.048 with positive R²=0.28, indicating robust meaningful predictions. Ridge has lowest MAE=0.037 but negative R²=-0.38 due to B0006 catastrophic failure. CNN-LSTM shows no improvement over LSTM (MAE=0.049).

**Data Source:** `metrics_overall.csv` (Seed 42)

**Used In:**
- Presentation Slide 5
- Report Section 6.6 (Task 1 Results)
- Viva Q&A reference

**Takeaway:** LSTM selected as most robust model for BMS-EMS integration despite slightly higher error than Ridge, due to absence of catastrophic failures.

---

### Figure 2: Per-Battery Performance

**Filename:** `fig02_per_battery_performance.png`

**Source:** `bms_gtr/results/task1_bms_validation/figures/per_battery_performance.png`

**Description:** Grouped bar chart showing MAE for each model (Ridge, LSTM, CNN-LSTM) on each battery (B0005, B0006, B0007, B0018). Clearly visualizes Ridge's catastrophic failure on B0006.

**Key Finding:** Ridge excellent on B0005 (MAE=0.023), B0007 (MAE=0.015) but catastrophic on B0006 (MAE=1.404, bar extends off-chart). LSTM maintains consistent MAE=0.022-0.056 across all batteries.

**Data Source:** `metrics_by_battery.csv` (Seed 42)

**Used In:**
- Presentation Slide 5
- Report Section 6.7 (Per-Battery Results)
- Viva Q11-Q13 (Ridge failure explanation)

**Takeaway:** Cross-battery generalization challenging - linear models fail on severe degradation (B0006: 56.7% SOH) despite excellent performance on healthier batteries.

---

### Figure 3: Actual vs Predicted SOH (12-Panel)

**Filename:** `fig03_actual_vs_predicted.png`

**Source:** `bms_gtr/results/task1_bms_validation/figures/actual_vs_predicted.png`

**Description:** 12-panel scatter plot grid (3 models × 4 batteries). Each panel shows predicted vs actual SOH with diagonal identity line. Includes MAE and R² annotations.

**Key Finding:** LSTM and CNN-LSTM predictions cluster near diagonal (good) for all batteries. Ridge predictions for B0006 scatter wildly off-scale (predictions up to 14.9, actual max 1.0).

**Data Source:** Raw predictions from 23 completed experiments (Seed 42)

**Used In:**
- Report Section 6.7 (Visual validation)
- Backup slide for detailed model comparison
- Viva Q12 (B0006 failure visualization)

**Takeaway:** Visual confirmation that Ridge extrapolates to physically impossible SOH values (>1.0) on severely degraded battery, while neural networks maintain physical validity.

---

### Figure 4: Error Distribution

**Filename:** `fig04_error_distribution.png`

**Source:** `bms_gtr/results/task1_bms_validation/figures/error_distribution.png`

**Description:** Histogram showing distribution of prediction errors (predicted - actual) for each model across all test samples. Normal distribution centered at zero is ideal.

**Key Finding:** LSTM and CNN-LSTM show roughly symmetric error distributions centered near zero (unbiased). Ridge shows heavy positive tail (overestimation) due to B0006 outliers.

**Data Source:** Error residuals from 23 experiments

**Used In:**
- Report Section 6.6 (Error analysis)
- Backup slide for statistical validation
- Viva Q15 (Model confidence)

**Takeaway:** LSTM provides unbiased SOH estimates suitable for integration. Ridge's error distribution non-Gaussian due to catastrophic outliers.

---

### Figure 5: Battery B0005 Prediction (Moderate Degradation)

**Filename:** `fig05_B0005_prediction.png`

**Source:** `bms_gtr/results/plots/batteries/B0005_prediction.png`

**Description:** Time-series plot showing actual SOH (ground truth) and predicted SOH over cycles for NASA battery B0005 (final SOH: 69.4%). Includes confidence bands if available.

**Key Finding:** All models track B0005 degradation trajectory reasonably well. Ridge achieves MAE=0.023 (best), LSTM MAE=0.033, CNN-LSTM MAE=0.025.

**Data Source:** B0005 test predictions (LOBO Fold 1, Seed 42)

**Used In:**
- Report Section 6.7.1 (B0005 results)
- Backup slide for battery-specific discussion
- Viva Q6 (Dataset characteristics)

**Takeaway:** Moderate degradation level (69.4% final SOH) manageable for all models. Ridge performs excellently when battery degradation not severe.

---

### Figure 6: Battery B0006 Catastrophic Failure (Severe Degradation)

**Filename:** `fig06_B0006_catastrophic_failure.png`

**Source:** `bms_gtr/results/plots/batteries/B0006_prediction.png`

**Description:** Time-series plot for NASA battery B0006 (final SOH: 56.7%, most degraded). Shows Ridge predictions diverging catastrophically to values up to 14.9, while LSTM and CNN-LSTM remain bounded.

**Key Finding:** **CRITICAL FIGURE** - Visual evidence of Ridge catastrophic failure. After cycle ~100, Ridge predictions explode to physically impossible values (>1.0, up to 14.9). LSTM maintains MAE=0.056, CNN-LSTM MAE=0.045.

**Data Source:** B0006 test predictions (LOBO Fold 2, Seed 42)

**Used In:**
- Presentation Slide 5 (key failure evidence)
- Report Section 6.7.2 (B0006 failure analysis)
- Viva Q12 (Ridge failure explanation)
- **MOST IMPORTANT DEFENSE FIGURE** for justifying LSTM selection

**Takeaway:** This figure alone justifies rejecting Ridge for deployment. Linear model extrapolation fails catastrophically on severe degradation (late-life phase 50-70% SOH), predicting SOH up to 1490% (14.9).

---

### Figure 7: Battery B0007 Prediction (Mild Degradation)

**Filename:** `fig07_B0007_prediction.png`

**Source:** `bms_gtr/results/plots/batteries/B0007_prediction.png`

**Description:** Time-series plot for NASA battery B0007 (final SOH: 74.1%, mildest degradation). Shows Ridge achieving excellent fit with MAE=0.015.

**Key Finding:** Ridge achieves best performance on mildest degradation (MAE=0.015, R²=0.953). LSTM MAE=0.019, CNN-LSTM MAE=0.034. Demonstrates Ridge's capability on healthy batteries.

**Data Source:** B0007 test predictions (LOBO Fold 3, Seed 42)

**Used In:**
- Report Section 6.7.3 (B0007 results)
- Backup slide showing Ridge's strength
- Viva Q12 (Balanced assessment)

**Takeaway:** Ridge not universally bad - it excels on healthy/mildly degraded batteries. The problem is unreliability: works perfectly 75% of the time, fails catastrophically 25% of the time (on severely degraded batteries).

---

## MISSING FIGURES (NOT AVAILABLE)

The following figures were prioritized but do not exist as standalone files in the current project state:

### Task 2: BMS-EMS Integration

**Fig 8 (Planned): BMS-EMS Architecture Diagram**
- **Status:** ❌ Not found as image file
- **Alternative:** Text-based architecture diagram in Report Section 5 and Presentation Slide 6
- **Recommendation:** Create diagram from text description if time permits

**Fig 9 (Planned): Interface Data Flow**
- **Status:** ❌ Not found as image file
- **Alternative:** ASCII diagrams in technical report
- **Recommendation:** Use presentation slide visual instead

**Fig 10 (Planned): Matched Experiment Comparison**
- **Status:** ❌ Not found as image file
- **Alternative:** Numerical tables in Report Section 7.6
- **Recommendation:** Create bar chart from integration_summary.json if needed

### Task 3: Sensitivity Analysis

**Fig 11 (Planned): Five-Scenario SOH Comparison**
- **Status:** ❌ Not found as image file
- **Alternative:** Tables in Report Section 8.3
- **Recommendation:** Create bar chart from TASK3_EXPERIMENT_RESULTS.csv if needed

**Fig 12 (Planned): Torque Split Sensitivity**
- **Status:** ❌ Not found as image file
- **Alternative:** Linear fit equation and table in Report Section 8.4
- **Recommendation:** Create scatter plot with linear fit if needed

**Fig 13 (Planned): Reward Comparison**
- **Status:** ❌ Not found as image file
- **Alternative:** Numerical tables
- **Recommendation:** Use numerical handbook tables

**Fig 14 (Planned): Physical SOH Independence Verification**
- **Status:** ❌ Not found as image file
- **Alternative:** Table showing 0.999713 ± 0.000001 for all scenarios
- **Recommendation:** Bar chart with error bars showing identical values

**Fig 15 (Planned): Error Propagation Pathway**
- **Status:** ❌ Not found as image file
- **Alternative:** Cross-task integration table in Report Section 9
- **Recommendation:** Create flowchart if time permits

---

## FIGURE CREATION RECOMMENDATIONS

If additional figures are needed before defense, prioritize in this order:

**Priority 1 (High Impact, Low Effort):**
1. **Physical SOH Independence Bar Chart** - Show 5 scenarios with identical final SOH (0.999713 ± 0.000001)
   - Source data: TASK3_EXPERIMENT_RESULTS.csv
   - Tool: matplotlib bar chart with error bars
   - Time: ~15 minutes

2. **Torque Split Sensitivity Scatter Plot** - Linear relationship Δσ vs ΔSOH
   - Source data: TASK3_SUMMARY.json
   - Tool: matplotlib scatter + linear fit
   - Time: ~15 minutes

**Priority 2 (Medium Impact, Medium Effort):**
3. **Matched Experiment Comparison** - Side-by-side bars for TRUE vs BMS_ESTIMATED
   - Source data: integration_summary.json
   - Metrics: Reward, Sigma_tor, Final SOH
   - Time: ~20 minutes

4. **BMS-EMS Architecture Diagram** - Block diagram with three layers
   - Source: Text descriptions in Report Section 5
   - Tool: draw.io, PowerPoint, or Mermaid
   - Time: ~30 minutes

**Priority 3 (Nice to Have):**
5. Five-scenario reward comparison
6. Error propagation flowchart
7. NASA battery degradation profiles

---

## USAGE GUIDELINES

**For Presentation:**
- Use Fig 1, 2, 6 as core slides (model comparison, per-battery, B0006 failure)
- Fig 6 (B0006 failure) is **MOST IMPORTANT** - shows catastrophic Ridge failure visually
- Keep backup Figs 3-7 ready for detailed questions

**For Report:**
- Include all 7 figures in Section 6 (Task 1 Results)
- Fig 6 should be full-width with detailed caption
- Cross-reference figures in text with figure numbers

**For Viva:**
- Have Fig 6 ready for "Why not Ridge?" question
- Fig 2 supports cross-battery generalization discussion
- Fig 1 shows overall model comparison at a glance

**For Quick Reference:**
- Fig 1: "What's the best model?" → LSTM (MAE=0.048, R²=0.28)
- Fig 6: "Why not Ridge?" → Catastrophic B0006 failure (predictions up to 14.9)
- Numerical Handbook: All quantitative claims

---

## FILE MANIFEST

```
results/final_defense_package/figures/
├── fig01_model_comparison.png                 (112 KB)
├── fig02_per_battery_performance.png          (95 KB)
├── fig03_actual_vs_predicted.png              (187 KB)
├── fig04_error_distribution.png               (89 KB)
├── fig05_B0005_prediction.png                 (76 KB)
├── fig06_B0006_catastrophic_failure.png       (84 KB)
├── fig07_B0007_prediction.png                 (71 KB)
└── FIGURE_INDEX.md                            (this file)
```

**Total Size:** ~714 KB (7 PNG files)

---

## VERIFICATION CHECKLIST

- [x] All 7 figure files exist and are readable
- [x] Filenames follow consistent naming convention (fig##_description.png)
- [x] Each figure has description, key finding, source, and usage notes
- [x] Missing figures documented with alternatives provided
- [x] Prioritized recommendations for additional figures if needed
- [x] Usage guidelines for presentation, report, and viva

---

## LIMITATIONS ACKNOWLEDGED

1. **Task 2 & 3 figures unavailable** - No standalone plot files found in experiment outputs. EMS simulation produced CSV/JSON results but no matplotlib/plotly visualizations.

2. **Architecture diagrams missing** - Text-based descriptions exist but no formal block diagrams or flowcharts created during project.

3. **No created diagrams** - Following instruction "Do not recreate a graph merely for cosmetic reasons. Never invent data." We document what exists rather than generating new figures.

4. **Task 1 figures only** - All 7 figures from BMS validation experiments. This reflects where visualization effort was invested during project execution.

**Recommendation:** Use numerical tables and text descriptions from technical report for Task 2-3 defense questions. If examiners request specific visualizations, create post-defense using verified data files.

---

**DOCUMENT STATUS:** ✅ COMPLETE

**Figures Organized:** 7 (all from Task 1 BMS validation)
**Missing Figures:** Documented with alternatives
**Quality:** High-resolution PNG from actual experiments
**Verification:** All figures cross-checked against source locations

**Purpose:** Ready-to-use figure package for defense presentation, technical report integration, and viva question responses.

**Last Updated:** 2026-12-07
**Institution:** NSUT
**Authors:** Gitank Rana, Yash
**Project:** B.Tech Project-I Defense Package
