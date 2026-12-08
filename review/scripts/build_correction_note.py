"""Build the shareable correction note (HTML -> PDF via headless Edge/Chrome).

Usage (from the repo root):
    python review/scripts/build_correction_note.py
"""
import csv
import html
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "task3_soh_error_sensitivity"
OUT_HTML = ROOT / "review" / "correction_note.html"
OUT_PDF = ROOT / "review" / "BTP_Task3_Correction_Note.pdf"

rows = list(csv.DictReader(open(RES / "TASK3_ALL_CYCLES_RESULTS.csv", encoding="utf-8")))
CYCLE_LABEL = {"UDDS": "UDDS (urban)", "HWFET": "HWFET (highway)", "WLTC_Class3b": "WLTC Class 3b (mixed)"}
SCEN_LABEL = {
    "TRUE_SOH": "True SOH (baseline)",
    "BMS_EST_SOH": "BMS estimate",
    "NEGATIVE_BIAS_1PP": "Estimate − 1 pp",
    "NEGATIVE_BIAS_3PP": "Estimate − 3 pp",
    "NEGATIVE_BIAS_5PP": "Estimate − 5 pp",
    "NEGATIVE_BIAS_20PP": "Estimate − 20 pp (stress)",
}
# Reward change produced by the ORIGINAL (buggy) environment, estimated-SOH run vs true-SOH run.
# UDDS is the figure in the defense package; HWFET and WLTC come from re-running the unfixed code
# (review/scripts/replicate_task3.py, before the fix).
BUGGY = {"UDDS": 1.869, "HWFET": 3.203, "WLTC_Class3b": 2.362}


def f(x, nd):
    return f"{float(x):,.{nd}f}"


def results_table():
    out = []
    for cyc in ["UDDS", "HWFET", "WLTC_Class3b"]:
        rs = [r for r in rows if r["cycle"] == cyc]
        base = next(r for r in rs if r["scenario"] == "TRUE_SOH")
        b_rew, b_kwh = float(base["episode_reward"]), float(base["energy_kwh"])
        out.append('<table class="res avoid"><tr><th>Scenario</th><th>SOH seen</th><th>Mean σ</th><th>Reward</th><th>Δ reward</th><th>Δ energy</th><th>Completed</th></tr>')
        out.append(
            f'<tr class="grp"><td colspan="7">{CYCLE_LABEL[cyc]} · {float(base["distance_km"]):.2f} km · '
            f'{int(base["timesteps"]):,} s · true-SOH energy {b_kwh:.4f} kWh ({float(base["energy_wh_per_km"]):.1f} Wh/km)</td></tr>'
        )
        for r in rs:
            rew, kwh = float(r["episode_reward"]), float(r["energy_kwh"])
            is_base = r["scenario"] == "TRUE_SOH"
            d_rew = "—" if is_base else f"{100 * (rew - b_rew) / b_rew:+.4f} %"
            d_wh = "—" if is_base else f"{1000 * (kwh - b_kwh):+.2f} Wh"
            done = "yes" if r["cycle_completed"] == "True" else "no"
            out.append(
                f"<tr><td>{SCEN_LABEL[r['scenario']]}</td><td>{float(r['initial_ems_soh']):.4f}</td>"
                f"<td>{float(r['mean_sigma_tor']):.4f}</td><td>{f(rew, 0)}</td><td>{d_rew}</td>"
                f"<td>{d_wh}</td><td>{done}</td></tr>"
            )
        out.append("</table>")
    return "\n".join(out)


def compare_bars():
    """Buggy vs fixed reward change for the plain estimated-SOH run, per cycle."""
    axis = 3.5
    out = []
    for cyc in ["UDDS", "HWFET", "WLTC_Class3b"]:
        rs = {r["scenario"]: r for r in rows if r["cycle"] == cyc}
        b, e = rs["TRUE_SOH"], rs["BMS_EST_SOH"]
        fixed = 100 * (float(e["episode_reward"]) - float(b["episode_reward"])) / float(b["episode_reward"])
        out.append(f'<div class="bg"><div class="bl">{CYCLE_LABEL[cyc]}</div>')
        for lab, val, cls in [("Before fix", BUGGY[cyc], "old"), ("After fix", fixed, "new")]:
            w = max(val / axis * 100, 0.5)
            out.append(
                f'<div class="br"><span class="bn">{lab}</span><span class="bt"><span class="bb {cls}" '
                f'style="width:{w:.2f}%"></span></span><span class="bv">+{val:.3f} %</span></div>'
            )
        out.append("</div>")
    return "\n".join(out)


u = {r["scenario"]: r for r in rows if r["cycle"] == "UDDS"}
u_rew = 100 * (float(u["BMS_EST_SOH"]["episode_reward"]) - float(u["TRUE_SOH"]["episode_reward"])) / float(u["TRUE_SOH"]["episode_reward"])
u_wh = 1000 * (float(u["BMS_EST_SOH"]["energy_kwh"]) - float(u["TRUE_SOH"]["energy_kwh"]))

CODE = html.escape('''# rl_environment.py, step(): after the powertrain step
true_health_after = self._true_health()            # physical SOH
observed_health_after = self.powertrain.health_interface.get_health_state(
    self.simulation_time_s)                       # what the policy sees

post_step_constraint_result = self.constraint_checker.check(
    battery_soh=float(true_health_after["battery_soh"]), ...)   # was result.battery_soh

reward_state_after = self._build_reward_state(
    battery_soh=float(true_health_after["battery_soh"]), ...)   # was result.battery_soh

next_state = self._build_state(
    battery_soh=float(observed_health_after["battery_soh"]), ...)  # estimate only here''')

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Task 3 correction note: SOH estimate leaked into the EMS reward</title>
<style>
@page {{ size: A4; margin: 15mm 16mm 16mm 16mm; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: "Segoe UI", Arial, sans-serif; color: #14201b; font-size: 10.2pt; line-height: 1.45; margin: 0; }}
h1 {{ font-size: 21pt; line-height: 1.15; margin: 0 0 6px; letter-spacing: -0.01em; }}
h2 {{ font-size: 13pt; margin: 20px 0 6px; padding-top: 8px; border-top: 2px solid #14201b; break-after: avoid; page-break-after: avoid; }}
h3 {{ break-after: avoid; }}
h3 {{ font-size: 10.5pt; margin: 12px 0 4px; }}
p {{ margin: 0 0 7px; }}
ul, ol {{ margin: 0 0 8px; padding-left: 18px; }} li {{ margin-bottom: 3px; }}
code, pre {{ font-family: Consolas, "Courier New", monospace; font-size: 8.6pt; }}
code {{ background: #eef3f0; padding: 0 3px; border-radius: 2px; }}
pre {{ background: #f4f7f5; border-left: 3px solid #00875a; padding: 8px 10px; margin: 6px 0 10px; white-space: pre-wrap; line-height: 1.35; }}
.kicker {{ font-size: 8.5pt; letter-spacing: .08em; text-transform: uppercase; color: #00875a; font-weight: 700; margin-bottom: 6px; }}
.meta {{ color: #4b5a53; font-size: 9pt; margin-bottom: 14px; }}
.summary {{ background: #eaf6f0; border: 1px solid #b9dfcc; padding: 10px 12px; margin: 0 0 12px; }}
.stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: #c9d4cf; border: 1px solid #c9d4cf; margin: 10px 0 4px; }}
.stats div {{ background: #fff; padding: 8px 10px; }}
.stats b {{ display: block; font-size: 15pt; line-height: 1.1; }}
.stats span {{ font-size: 8.4pt; color: #4b5a53; }}
.strike {{ color: #b3123f; text-decoration: line-through; font-weight: 600; }}
table {{ width: 100%; border-collapse: collapse; margin: 6px 0 10px; font-size: 8.9pt; }}
th {{ text-align: left; font-weight: 700; border-bottom: 1.5px solid #14201b; padding: 4px 6px; }}
td {{ border-bottom: 1px solid #dde4e0; padding: 3.5px 6px; vertical-align: top; }}
td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
.res td:nth-child(n+2), .res th:nth-child(n+2) {{ text-align: right; font-variant-numeric: tabular-nums; }}
.res {{ margin: 4px 0 8px; }} .res td:first-child {{ width: 30%; }}
tr.grp td {{ background: #eef3f0; font-weight: 700; border-bottom: 1px solid #c9d4cf; padding-top: 5px; }}
.bad {{ color: #b3123f; font-weight: 600; }} .good {{ color: #00704a; font-weight: 600; }}
.bars {{ margin: 6px 0 4px; }}
.bg {{ margin-bottom: 6px; }} .bl {{ font-weight: 700; font-size: 9pt; margin-bottom: 2px; }}
.br {{ display: grid; grid-template-columns: 72px 1fr 64px; align-items: center; gap: 8px; font-size: 8.8pt; margin: 1px 0; }}
.bt {{ background: #eef1ef; height: 10px; position: relative; }}
.bb {{ display: block; height: 10px; }} .bb.old {{ background: #b3123f; }} .bb.new {{ background: #00875a; }}
.bv {{ text-align: right; font-variant-numeric: tabular-nums; }}
.note {{ font-size: 8.6pt; color: #4b5a53; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
.say {{ border-left: 3px solid #00875a; padding: 4px 10px; margin: 6px 0 10px; font-style: italic; }}
.avoid {{ break-inside: avoid; }}
.pb {{ break-before: page; }}
</style></head>
<body>

<div class="kicker">Correction note · B.Tech Project-I · NSUT · 8 December 2026</div>
<h1>The "+1.87 % reward" was a bug. Fixed and re-run, the SOH error's effect on energy is negligible.</h1>
<div class="meta">AI-Enabled BMS–EMS Interface: Health-Aware Energy Management of a Dual-Motor BEV · Repository <code>SMOKESCRE3N/btp1</code>, branch <code>fix/true-soh-reward-constraints</code> (base commit <code>8dcb484</code>) · Affects Task 2 and Task 3</div>

<div class="summary">
<p><b>Summary.</b> The final defense package reports that an energy manager using the AI-estimated battery SOH earns <b>+1.87 %</b> more reward than one using the true SOH. That number is an artifact. In estimated-SOH mode the simulator fed the estimate into the Wu et al. reward and into the safety-constraint checks, not only into the policy. Because the estimate is held constant during a drive cycle, the battery-ageing term of the reward fell to zero and the reward rose.</p>
<p style="margin:0">With the reward and constraints computed on the true physical SOH, Task 3 was re-run on three drive cycles. The torque split still responds to the estimate as designed (Δσ ≈ 0.1 × ΔSOH). Its effect on energy, however, is <b>negligible</b>: reward changes by under 0.01 % and energy by about 1 Wh for a 5–10 point SOH error. All 18 episodes complete without a constraint violation.</p>
</div>

<div class="stats">
<div><b>+{u_rew:.3f} %</b><span>UDDS reward change, estimated vs true SOH (reported: <span class="strike">+1.87 %</span>)</span></div>
<div><b>{u_wh:+.2f} Wh</b><span>UDDS energy change (of 1.422 kWh, −0.03 %)</span></div>
<div><b>18 / 18</b><span>episodes completed, 0 constraint violations</span></div>
<div><b>3 cycles</b><span>UDDS, HWFET, WLTC Class 3b (previously UDDS only)</span></div>
</div>

<h2>1. What was wrong</h2>
<p>The BMS health interface returns either the true SOH or the AI estimate, depending on the mode. In estimated mode, the environment used that one value everywhere it needed a battery SOH:</p>
<table class="avoid">
<tr><th>Where the SOH is used</th><th>Before the fix</th><th>After the fix</th><th>Why it matters</th></tr>
<tr><td>Policy observation (what the EMS sees)</td><td>Estimate, always read at t = 0</td><td class="good">Estimate, at the current time</td><td>This is the experiment: the policy should see the estimate</td></tr>
<tr><td>Wu et al. reward state</td><td class="bad">Estimate</td><td class="good">True SOH</td><td>The constant estimate gave ΔSOH = 0, removing the K<sub>2</sub>·ΔSOH ageing term (K<sub>2</sub> = 100)</td></tr>
<tr><td>Constraint check before each step</td><td class="bad">Estimate</td><td class="good">True SOH</td><td>A biased estimate could trip the SOH limit of a healthy battery</td></tr>
<tr><td>Constraint check after each step</td><td class="bad">Estimate</td><td class="good">True SOH</td><td>Same as above</td></tr>
<tr><td>Plant physics (battery, motors, ageing)</td><td>True SOH</td><td>True SOH</td><td>Unchanged; the physical-independence result still holds</td></tr>
</table>
<p><b>Two visible symptoms.</b> (1) Every bias level, from 4.7 to 9.7 points, gave the <i>same</i> +1.87 %. A real effect of SOH error would grow with the error, but the bug only depended on whether the estimate was constant. (2) A 20-point underestimate put the estimate at 0.753, below the 0.8 SOH limit, so the episode ended at step 1 even though the real battery was at 100 %.</p>

<div class="avoid"><h2>2. What changed in the code</h2>
<table class="avoid">
<tr><th style="width:38%">File</th><th>Change</th></tr>
<tr><td><code>ems_yash/hev-rl-project/src/environment/rl_environment.py</code></td><td>New <code>_true_health()</code> helper reads the physical health model. The reward state (at reset and after every step) and both constraint checks use it. The observation uses the interface value at the current simulation time. <code>info</code> now reports both <code>battery_soh</code> (seen by the policy) and <code>true_battery_soh</code>. In true-SOH mode the results are identical to before.</td></tr>
<tr><td><code>ems_yash/hev-rl-project/run_task3_fixed.py</code></td><td>Runs UDDS, HWFET and WLTC Class 3b. Adds a −20 pp stress scenario and records energy (kWh, Wh/km) and distance. Writes <code>TASK3_ALL_CYCLES_RESULTS.csv</code> and <code>TASK3_COMPARISON_VS_TRUE.csv</code>; <code>TASK3_EXPERIMENT_RESULTS.csv</code> keeps the UDDS rows. The scenario <code>LSTM_SOH</code> is renamed <code>BMS_EST_SOH</code>, because the trace comes from the hybrid CNN-TCN-LSTM-Attention model.</td></tr>
</table>
<pre>{CODE}</pre></div>

<h2>3. Re-run results</h2>
<p>All runs use the deterministic health-aware policy σ = 0.5 + 0.1·(1 − SOH<sub>seen</sub>), an initial SOC of 0.60, and an initial physical SOH of 1.00. Energy = ΔSOC × 72 Ah × 255.5 V. Changes are relative to the true-SOH baseline on the same cycle.</p>
{results_table()}

<div class="two avoid">
<div>
<h3>Reward change with the plain BMS estimate</h3>
<div class="bars">{compare_bars()}</div>
<p class="note">Axis 0–3.5 %. "Before fix" for UDDS is the figure in the defense package. For HWFET and WLTC it comes from running the unfixed code on those cycles.</p>
</div>
<div>
<h3>How to read this</h3>
<ul>
<li>The policy reacts to the estimate exactly as designed: σ rises by 0.1 × the SOH error (0.0047 for the 4.7-point BMS error, 0.0247 at −24.7 points).</li>
<li>That extra load on motor 1 saves a fraction of a watt-hour per cycle. Even the 24.7-point stress case changes energy by under 3 Wh (≤ 0.19 %).</li>
<li>The reward now grows smoothly with the error, as a real effect should, instead of sitting at a constant +1.87 %.</li>
<li>The final physical SOH is the same in every scenario of a cycle (difference &lt; 2 × 10<sup>−7</sup>), so physical independence still holds.</li>
</ul>
</div>
</div>

<h2>4. What changed in the defense package</h2>
<ul>
<li><b>Each of the four documents opens with a correction box</b> holding the three-cycle table: <code>report/CORE_TECHNICAL_REPORT.md</code>, <code>numerical_handbook/NUMERICAL_RESULTS_HANDBOOK.md</code>, <code>presentation/DEFENSE_PRESENTATION.md</code> and <code>viva/VIVA_QA_PREPARATION.md</code>.</li>
<li>Every Task 2/3 reward figure and "+1.87 %" passage is rewritten. This covers report §5.8, §6.5–6.8 and the conclusions, the handbook's quick reference and its Task 2 and Task 3 sections, the Task 2 results slide and Slides 11 and 12 with their speaker notes, backup slide 5, and viva Q35. Q35 now answers "it was a bug and we fixed it".</li>
<li>Vehicle facts are corrected to 1,635 kg, C<sub>d</sub> 0.25, A 2.16 m² and a 72 Ah × 255.5 V ≈ 18.4 kWh pack (Wu et al., Table 1). The old text said 1,800 kg / 50 kWh, which existed only as metadata in a script that crashed.</li>
<li>Older reports in <code>results/task2_bms_ems_integration/</code> and <code>results/task3_soh_error_sensitivity/</code> carry a "superseded" note at the top.</li>
<li><b>Not changed:</b> any PowerPoint or PDF version of the slides outside the repo. Those need the same edits by hand.</li>
</ul>

<div class="avoid">
<h2>5. How to present it</h2>
<div class="say">"In our first run, the estimated SOH appeared to raise reward by 1.87 %. When we checked, we found the estimate was also being used inside the reward and the safety checks. We fixed the environment so the estimate only reaches the controller, and re-ran on three cycles. The controller still responds to SOH as designed, but at this sensitivity the energy effect of a 5–10 point SOH error is negligible, about 1 Wh per cycle. Physical independence holds throughout."</div>
<p>Examiners generally credit a bug that the team found, fixed and re-ran. Treat it as a strength of the validation, not as something to hide.</p>
</div>

<div class="avoid">
<h2>6. Still open (not changed by this fix)</h2>
<ul>
<li><b>Task 1 per-battery table (B0006):</b> the report says LSTM is "robust" on B0006 (MAE 0.056). The raw predictions give MAE 0.116 and R² −1.36, with every model overestimating SOH by about 11–12 points.</li>
<li><b>The BMS trace:</b> it is generated by the hybrid model on the data it was trained on, from all four cells combined, and is effectively constant at 0.953 during a cycle.</li>
<li><b>Methodology items:</b> artifacts in the dV/dQ features, the B0006 capacity reference, the unpurged validation split, few seeds, and short episodes.</li>
</ul>
</div>

<div class="avoid">
<h2>7. Reproduce</h2>
<pre>git checkout fix/true-soh-reward-constraints
cd ems_yash/hev-rl-project
python run_task3_fixed.py            # writes results/task3_soh_error_sensitivity/*.csv, *.json
# independent check that recomputes the Wu reward from true states:
python ../../review/scripts/replicate_task3.py "$(pwd)" UDDS,HWFET,WLTC_Class3b</pre>
<p class="note">On a machine without <code>gymnasium</code>, prefix the commands with <code>PYTHONPATH=../../review/scripts/shim</code>. This note is generated by <code>review/scripts/build_correction_note.py</code> from the CSV results.</p>
</div>

</body></html>
"""

OUT_HTML.write_text(page, encoding="utf-8")
print("wrote", OUT_HTML)

browsers = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]
exe = next(b for b in browsers if b.exists())
subprocess.run([
    str(exe), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
    f"--print-to-pdf={OUT_PDF}", OUT_HTML.as_uri(),
], check=True, timeout=120)
print("wrote", OUT_PDF)
