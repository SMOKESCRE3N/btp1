# Note on the Files in This Folder (9 Dec 2026)

`experiment_output.txt`, `matched_experiment_results.csv`, `integration_summary.json` and `validation_output.txt` were produced **before** the fix commit `ba9cd34`. In those runs the estimated SOH also entered the reward and the constraint checks.

| Item | Status |
|---|---|
| Interface checks in those files (separation of sources, trace lookup) | still valid |
| Reward and energy numbers in those files | superseded |

The post-fix equivalent of the matched experiment is the UDDS `TRUE_SOH` vs `BMS_EST_SOH` pair in `../task3_soh_error_sensitivity/TASK3_ALL_CYCLES_RESULTS.csv`:

| Scenario | Energy | Reward |
|---|---|---|
| TRUE_SOH | 1.4221 kWh | 1,272,724 |
| BMS_EST_SOH | −0.49 Wh vs TRUE_SOH | +0.004 % vs TRUE_SOH |
