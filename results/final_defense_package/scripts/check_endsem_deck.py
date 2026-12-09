"""Consistency check for the end-term deck.

Usage (from the repo root):
    python results/final_defense_package/scripts/check_endsem_deck.py [deck.pptx]

Checks structure (slide, figure and table numbering, contents links, citations, notes),
wording (no mid-term references, typographic minus, number formats) and that the headline
numbers printed on the slides agree with data/verified_numbers.json.
Exit code 1 if any check fails.
"""
import json
import math
import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu

PKG = Path(__file__).resolve().parents[1]
DECK = Path(sys.argv[1]) if len(sys.argv) > 1 else PKG / "presentation" / "Group19_EndTerm_Final_Report.pptx"
V = json.loads((PKG / "data" / "verified_numbers.json").read_text(encoding="utf-8"))
prs = Presentation(DECK)
SW, SH = prs.slide_width, prs.slide_height
FAIL, WARN = [], []


def shape_texts(sh):
    if sh.has_text_frame:
        yield sh.text_frame.text
    if sh.has_table:
        for row in sh.table.rows:
            for c in row.cells:
                yield c.text
    if sh.shape_type == 6:  # group
        for s in sh.shapes:
            yield from shape_texts(s)


slides = []
for i, sl in enumerate(prs.slides, 1):
    texts = [t for sh in sl.shapes for t in shape_texts(sh)]
    title = sl.shapes.title.text_frame.text if sl.shapes.title is not None else ""
    nt = sl.notes_slide.notes_text_frame.text if sl.has_notes_slide else ""
    slides.append(dict(i=i, title=title, text="\n".join(texts), notes=nt, slide=sl))
ALL = "\n".join(s["text"] for s in slides)
N = len(slides)


def check(cond, msg):
    (None if cond else FAIL.append(msg))


# 1. page numbers, titles, notes, shapes inside the slide
for s in slides:
    if s["i"] not in (1, N):
        check(f"{s['i']:02d} / {N}" in s["text"], f"slide {s['i']}: page number '{s['i']:02d} / {N}' missing")
    check(bool(s["title"].strip()), f"slide {s['i']}: empty title")
    check(bool(s["notes"].strip()), f"slide {s['i']}: no speaker notes")
    for sh in s["slide"].shapes:
        if sh == s["slide"].shapes.title and s["i"] in (1, N):
            pass
        if sh.left is None:
            continue
        if sh.left < 0 or sh.top < 0 or sh.left + sh.width > SW + Emu(9144) or sh.top + sh.height > SH + Emu(9144):
            FAIL.append(f"slide {s['i']}: shape '{sh.name}' extends past the slide edge")

# 2. figure and table numbering is sequential in slide order
for kind in ("Fig.", "Table"):
    nums = [int(n) for n in re.findall(rf"{re.escape(kind)} (\d+):", ALL)]
    check(nums == list(range(1, len(nums) + 1)), f"{kind} numbering not sequential: {nums}")
    print(f"{kind:6s} 1..{len(nums)} in order: {nums == list(range(1, len(nums) + 1))}")

# 3. contents links: each 'slide NN' points at a slide whose section label matches the item
cont = next(s for s in slides if s["title"] == "Contents")
links = re.findall(r"^(.+)\nslide (\d+)$", cont["text"], flags=re.M)
KEY = {"Introduction": "INTRODUCTION", "Literature": "LITERATURE", "Research": "RESEARCH", "Problem": "PROBLEM",
       "Task 1 — data": "TASK 1 / DATA", "Task 1 — SOH": "TASK 1 / RESULTS", "Task 1 — statistics": "TASK 1 / STATISTICAL",
       "Improvements": "TASK 1 / IMPROVEMENTS", "Task 2": "TASK 2", "Task 3 — drive": "TASK 3 / SETUP",
       "Task 3 — results": "TASK 3 / RESULTS", "Verification": "VERIFICATION", "Conclusions": "CONCLUSION",
       "References": "REFERENCES"}
check(len(links) == len(KEY), f"contents: found {len(links)} links, expected {len(KEY)}")
for label, n in links:
    want = next(v for k, v in KEY.items() if label.startswith(k))
    tgt = slides[int(n) - 1]["text"]
    prev = slides[int(n) - 2]["text"] if int(n) > 1 else ""
    check(want in tgt and want not in prev, f"contents: '{label}' -> slide {n} is not the first '{want}' slide")
print(f"contents links checked: {len(links)}")

# 4. citations: every [n] cited exists in the reference list, every reference is cited
refs = next(s for s in slides if s["title"] == "References")
listed = set(int(n) for n in re.findall(r"^\[(\d)\]", refs["text"], flags=re.M))
cited = set(int(n) for s in slides if s is not refs for n in re.findall(r"\[(\d)\]", s["text"]))
check(cited <= listed, f"cited but not listed: {sorted(cited - listed)}")
check(listed <= cited, f"listed but never cited: {sorted(listed - cited)}")
print(f"references listed {sorted(listed)}, cited {sorted(cited)}")

# 5. wording
for s in slides:
    for pat, why in ((r"(?i)mid[- ]?(term|sem)", "mid-term reference"),
                     (r"(?<![\w.\-/])-\d", "hyphen used as minus sign"),
                     (r"\b\d{2},\d{3}\b|\b\d{5,6}\b(?! s)", "number not in '46 401' format"),
                     (r"\b72000\b", "72000 not '72 000'")):
        for m in re.finditer(pat, s["text"] + "\n" + s["notes"]):
            ctx = (s["text"] + "\n" + s["notes"])[max(0, m.start() - 25): m.end() + 15].replace("\n", " ")
            if why.startswith("number") and re.search(r"doi|Art\. no|vol\.|20\d\d|UEE|235463|124306|9871|1635|"
                                                       r"github|B00\d\d|1735|1627|ba9cd34", ctx):
                continue
            FAIL.append(f"slide {s['i']}: {why}: …{ctx}…")

# 6. chart data finite, every chart titled
nch = 0
for s in slides:
    for sh in s["slide"].shapes:
        if sh.has_chart:
            nch += 1
            ch = sh.chart
            check(ch.has_title and ch.chart_title.text_frame.text.strip(), f"slide {s['i']}: untitled chart")
            for pl in ch.plots:
                for ser in pl.series:
                    vals = list(ser.values)
                    check(vals and all(v is not None and math.isfinite(v) for v in vals),
                          f"slide {s['i']}: chart series '{ser.name}' has empty or non-finite values")
print(f"charts checked: {nch}")

# 7. headline numbers vs verified_numbers.json
t1, tr, t3 = V["task1"], V["trace"], V["task3"]
ov, pc, hyb = t1["overall"], t1["per_cell"], t1["b3_hybrid_lobo"]
vs = {(r["cycle"], r["scenario"]): r for r in t3["vs_true"]}
hyb3 = sum(hyb[c]["mae"] for c in ("B0005", "B0007", "B0018")) / 3
M = "−"
facts = {
    "CNN-LSTM MAE, 3 cells": f"{ov['cnn_lstm']['mae_excl_b0006']:.3f}",
    "LSTM MAE, 3 cells": f"{ov['lstm']['mae_excl_b0006']:.3f}",
    "hybrid MAE, 3 cells": f"{hyb3:.3f}",
    "MAE reduction": f"{M}{100 * (1 - ov['cnn_lstm']['mae_excl_b0006'] / hyb3):.0f} %",
    "parameter reduction": f"{M}{100 * (1 - 46401 / 150465):.0f} %",
    "B0006 bias CNN-LSTM": f"+{100 * pc['B0006']['cnn_lstm']['bias']:.1f} pp",
    "B0006 bias LSTM": f"+{100 * pc['B0006']['lstm']['bias']:.1f} pp",
    "trace first value": f"{tr['first_predicted']:.4f}",
    "trace MAE/RMSE/max": f"{tr['mae']:.3f} / {tr['rmse']:.3f} / {tr['max_abs_err']:.3f}",
    "estimate error": f"{M}{abs(vs[('UDDS', 'BMS_EST_SOH')]['soh_error_pp']):.2f} pp",
    "largest bias error": f"{M}{abs(vs[('UDDS', 'NEGATIVE_BIAS_20PP')]['soh_error_pp']):.2f} pp",
    "leak after": f"+{vs[('UDDS', 'BMS_EST_SOH')]['reward_pct']:.3f} %",
    "max energy Wh": f"{t3['max_abs_energy_wh']:.2f} Wh",
    "max energy %": f"{t3['max_abs_energy_pct']:.2f} %",
    "max reward %": f"+{t3['max_abs_reward_pct']:.3f} %",
    "sigma slope": f"{t3['sigma_slope']:.3f}",
    "UDDS baseline energy": f"{V['task3']['baseline']['UDDS']['energy_kwh']:.3f}",
    "episodes": f"{t3['episodes_completed']} / {t3['episodes']}",
}
for name, val in facts.items():
    n = ALL.count(val)
    check(n > 0, f"fact '{name}' = '{val}' not found on any slide")
    print(f"  {name:24s} {val:22s} on slides {[s['i'] for s in slides if val in s['text']]}")
# values that must never appear in a conflicting form
for bad, why in ((f"{M}4.67 pp vs", "trace gap stated without 'starting SOH'"), ("0.188 %", "use 0.19 % in prose"),
                 ("46,401", "thousands separator"), ("every model over-estimates", "only LSTM/CNN-LSTM bias is known")):
    check(bad not in ALL, f"conflicting form present: '{bad}' ({why})")

print(f"\nslides: {N}")
if FAIL:
    print(f"\nFAILED ({len(FAIL)}):")
    for m in FAIL:
        print("  -", m)
    sys.exit(1)
print("ALL CHECKS PASSED")
