# Final Defense Package

Revised on 9 Dec 2026 to match the code and data after commit `ba9cd34`, "Fix SOH estimate leaking into EMS reward and constraints".

| Folder | Contents |
|---|---|
| `report/CORE_TECHNICAL_REPORT.md` | Full technical report (Tasks 1–3, limitations, future work, references) |
| `presentation/DEFENSE_PRESENTATION.md` | 18 slides and 5 backup slides, with speaker notes |
| `viva/VIVA_QA_PREPARATION.md` | 50 questions with corrected answers |
| `numerical_handbook/NUMERICAL_RESULTS_HANDBOOK.md` | Every number, and the list of withdrawn numbers |
| `figures/` | 7 figures and `FIGURE_INDEX.md` |
| `data/VERIFIED_NUMBERS.md`, `data/verified_numbers.json` | Generated; the single source for all numbers |
| `scripts/build_verified_numbers.py`, `scripts/make_figures.py` | Regenerate `data/` and `figures/` from raw files |
| `VERIFICATION_REPORT.md` | Check of this package against the raw data, the code and the two base papers |

To regenerate, run these from the repository root:

```
python results/final_defense_package/scripts/build_verified_numbers.py
python results/final_defense_package/scripts/make_figures.py
```
