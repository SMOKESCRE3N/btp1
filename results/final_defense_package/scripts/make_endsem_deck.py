"""Build the Group 19 end-term (final report) deck.

Usage (from the repo root):
    python results/final_defense_package/scripts/make_endsem_deck.py

Sources (all inside the repository):
  data/verified_numbers.json              headline numbers (build_verified_numbers.py)
  data/task3_timeseries.csv               1 s Task 3 logs (log_task3_timeseries.py)
  bms_gtr/results/task1_bms_validation/raw_results/*.json   per-run SOH predictions
  bms_gtr/data/processed/B00xx.npz        SOH per discharge cycle and ICA features
  ems_yash/hev-rl-project/data/raw/*_raw.csv   drive-cycle speed profiles
  ems_yash/hev-rl-project/data/bms_soh_trace.npz
  results/task3_soh_error_sensitivity/TASK3_ALL_CYCLES_RESULTS.csv
Every chart is a native PowerPoint chart, so the data can be inspected in PowerPoint.
"""
import glob
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE,
                             XL_TICK_LABEL_POSITION)
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PKG = Path(__file__).resolve().parents[1]
REPO = PKG.parents[1]
V = json.loads((PKG / "data" / "verified_numbers.json").read_text(encoding="utf-8"))
LOGO = PKG / "presentation" / "assets" / "nsut_logo.png"
OUT = Path(os.environ.get("DECK_OUT", PKG / "presentation" / "Group19_EndTerm_Final_Report.pptx"))
RAW = REPO / "bms_gtr" / "results" / "task1_bms_validation" / "raw_results"
PROC = REPO / "bms_gtr" / "data" / "processed"
EMS = REPO / "ems_yash" / "hev-rl-project"

# ----------------------------------------------------------------- style
NAVY = RGBColor(0x0A, 0x37, 0x74)
SLATE = RGBColor(0x4A, 0x5A, 0x70)
TEAL = RGBColor(0x1F, 0x7A, 0x74)
ORANGE = RGBColor(0xC0, 0x6A, 0x2B)
RED = RGBColor(0xA8, 0x3A, 0x32)
SKY = RGBColor(0x5B, 0x8F, 0xC9)
LIGHT = RGBColor(0xE8, 0xEE, 0xF5)
PALE = RGBColor(0xF5, 0xF7, 0xFA)
MINT = RGBColor(0xDC, 0xEE, 0xEC)
PEACH = RGBColor(0xF8, 0xE6, 0xD8)
GRID = RGBColor(0xDA, 0xE0, 0xE8)
GREY = RGBColor(0x9A, 0xA5, 0xB4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT, MATH = "Calibri", "Cambria Math"
W, H = 13.333, 7.5
DATE = "DECEMBER 2026"
MINUS = "−"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
LAYOUT = prs.slide_layouts[5]  # Title Only: every slide keeps a real title
SLIDES = []
COUNT = {"fig": 0, "tab": 0}


def slide_def(section, title):
    def deco(fn):
        SLIDES.append((fn, section, title))
        return fn
    return deco


def neg(s):
    return s.replace("-", MINUS)


def f(x, n=3):
    return neg(f"{x:.{n}f}")


def sci(x):
    m, e = f"{x:.1e}".split("e")
    sup = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
    return f"{m}×10{str(int(e)).translate(sup)}"


def pp(x):
    return neg(f"{x * 100:+.1f}")


# ----------------------------------------------------------------- text and shapes
def _fmt(run, size, color, bold=False, italic=False, font=FONT):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font


def set_bullet(p, indent=0.22):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    clr = pPr.makeelement(qn("a:buClr"), {})
    clr.append(clr.makeelement(qn("a:srgbClr"), {"val": str(TEAL)}))
    pPr.append(clr)
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "•"}))


def text(slide, x, y, w, h, items, size=16, color=SLATE, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, after=6, bullets=False, line=None):
    """items: str | list of paragraphs; a paragraph is a str or a list of (text, options) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for i, para in enumerate([items] if isinstance(items, str) else items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(after)
        if line:
            p.line_spacing = line
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            r = p.add_run()
            r.text = t
            _fmt(r, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("italic", False),
                 o.get("font", font))
        if bullets:
            set_bullet(p)
    return tb


def box(slide, x, y, w, h, fill=WHITE, line=GRID, lw=0.75, radius=0.06, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def label_box(slide, x, y, w, h, title, body=None, fill=WHITE, line=NAVY, tsize=15, bsize=12,
              tcolor=NAVY, bcolor=SLATE, lw=1.0):
    s = box(slide, x, y, w, h, fill=fill, line=line, lw=lw)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.1)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = title
    _fmt(r, tsize, tcolor, bold=True)
    for b in ([] if body is None else [body] if isinstance(body, str) else body):
        q = tf.add_paragraph()
        q.alignment = PP_ALIGN.CENTER
        r = q.add_run()
        r.text = b
        _fmt(r, bsize, bcolor)
    return s


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=1.5, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if head:
        ln = c.line._get_or_add_ln()
        ln.append(ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def banner(slide, y, msg, h=0.5, fill=NAVY, color=WHITE, size=16):
    s = box(slide, 0.55, y, 12.23, h, fill=fill, line=None, radius=0.12)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.2)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = msg
    _fmt(r, size, color, bold=True)
    return s


def chip(slide, x, y, w, msg, fill, size=10):
    s = box(slide, x, y, w, 0.28, fill=fill, line=None, radius=0.3)
    tf = s.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = msg
    _fmt(r, size, WHITE, bold=True)


def stat(slide, x, y, w, h, big, small, color=NAVY, bsize=28, ssize=12):
    box(slide, x, y, w, h)
    text(slide, x + 0.18, y + 0.1, w - 0.3, 0.6, big, size=bsize, color=color, bold=True, after=0)
    text(slide, x + 0.18, y + 0.1 + bsize / 72 * 1.35, w - 0.3, h - 0.7, small, size=ssize, after=0)


def fig_cap(slide, x, y, w, msg, align=PP_ALIGN.LEFT):
    COUNT["fig"] += 1
    text(slide, x, y, w, 0.3, [[(f"Fig. {COUNT['fig']}: ", {"bold": True, "color": NAVY}), (msg, {})]],
         size=11, align=align, after=0)


def tab_cap(slide, x, y, w, msg):
    COUNT["tab"] += 1
    text(slide, x, y, w, 0.3, [[(f"Table {COUNT['tab']}: ", {"bold": True, "color": NAVY}), (msg, {})]],
         size=11, after=0)


def note(slide, y, msg, x=0.55, w=12.23, size=11):
    text(slide, x, y, w, 0.3, msg, size=size, color=SLATE, after=0)


def table(slide, x, y, w, data, widths, size=12, rowh=0.34, highlight=None, colors=None, center=True, bold_first=True):
    rows, cols = len(data), len(data[0])
    gf = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(rowh * rows))
    tbl = gf.table
    tbl.first_row = True
    tbl.horz_banding = False
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Inches(cw)
    for i in range(rows):
        tbl.rows[i].height = Inches(rowh)
        for j in range(cols):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY
            elif highlight and i in highlight:
                cell.fill.fore_color.rgb = highlight[i]
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else PALE
            p = cell.text_frame.paragraphs[0]
            cell.text_frame.word_wrap = True
            p.alignment = PP_ALIGN.LEFT if (j == 0 or not center) else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(data[i][j])
            if i == 0:
                _fmt(r, size, WHITE, bold=True)
            else:
                c = (colors or {}).get((i, j))
                _fmt(r, size, c or (NAVY if j == 0 else SLATE), bold=(bold_first and j == 0) or c is not None)
    return gf


# ----------------------------------------------------------------- charts
def _style(ch, title, legend, size):
    ch.font.size = Pt(size)
    ch.font.name = FONT
    ch.font.color.rgb = SLATE
    ch.has_title = bool(title)
    if title:
        tf = ch.chart_title.text_frame
        tf.text = title
        _fmt(tf.paragraphs[0].runs[0], size + 2, NAVY, bold=True)
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(size)


def _axis(ax, fmt=None, lo=None, hi=None, unit=None, title=None, grid=True, size=11):
    ax.has_major_gridlines = grid
    if grid:
        ax.major_gridlines.format.line.color.rgb = GRID
    ax.format.line.color.rgb = GREY
    ax.tick_labels.font.size = Pt(size)
    if fmt:
        ax.tick_labels.number_format = fmt
        ax.tick_labels.number_format_is_linked = False
    if lo is not None:
        ax.minimum_scale = lo
    if hi is not None:
        ax.maximum_scale = hi
    if unit is not None:
        ax.major_unit = unit
    if title:
        ax.has_title = True
        tf = ax.axis_title.text_frame
        tf.text = title
        _fmt(tf.paragraphs[0].runs[0], size, SLATE)
    ax.tick_label_position = XL_TICK_LABEL_POSITION.LOW


def card(slide, x, y, w, h):
    box(slide, x, y, w, h)
    return x + 0.08, y + 0.08, w - 0.16, h - 0.16


def bars(slide, x, y, w, h, cats, series, title=None, fmt="0.00", lab=None, lo=None, hi=None, unit=None,
         horizontal=False, stacked=False, legend=None, gap=60, overlap=0, point_colors=None, ytitle=None,
         xtitle=None, size=11, frame=True):
    if frame:
        x, y, w, h = card(slide, x, y, w, h)
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals, _ in series:
        cd.add_series(name, vals)
    kind = {(False, False): XL_CHART_TYPE.COLUMN_CLUSTERED, (True, False): XL_CHART_TYPE.BAR_CLUSTERED,
            (False, True): XL_CHART_TYPE.COLUMN_STACKED, (True, True): XL_CHART_TYPE.BAR_STACKED}[(horizontal, stacked)]
    ch = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    _style(ch, title, len(series) > 1 if legend is None else legend, size)
    pl = ch.plots[0]
    pl.gap_width = gap
    pl.overlap = 100 if stacked else overlap
    for ser, (_, _, col) in zip(ch.series, series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
        ser.invert_if_negative = False
    if point_colors:
        for i, col in enumerate(point_colors):
            pt = ch.series[0].points[i]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = col
    if lab:
        pl.has_data_labels = True
        dl = pl.data_labels
        dl.number_format = lab
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.CENTER if stacked else XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size = Pt(size)
        if stacked:
            dl.font.color.rgb = WHITE
            dl.font.bold = True
    _axis(ch.value_axis, fmt, lo, hi, unit, ytitle, size=size)
    _axis(ch.category_axis, None, title=xtitle, grid=False, size=size)
    return ch


def xy(slide, x, y, w, h, series, title=None, xt=None, yt=None, xfmt="0", yfmt="0.00", xlo=None, xhi=None,
       xunit=None, ylo=None, yhi=None, yunit=None, legend=None, size=11, frame=True):
    """series: dicts with name, xs, ys, color and optional width, dash, marker, line (bool), msize."""
    if frame:
        x, y, w, h = card(slide, x, y, w, h)
    cd = XyChartData()
    for s in series:
        ser = cd.add_series(s["name"])
        for a, b in zip(s["xs"], s["ys"]):
            ser.add_data_point(float(a), float(b))
    ch = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, Inches(x), Inches(y), Inches(w),
                                Inches(h), cd).chart
    _style(ch, title, len(series) > 1 if legend is None else legend, size)
    for ser, s in zip(ch.series, series):
        ser.smooth = False
        if s.get("line", True):
            ser.format.line.color.rgb = s["color"]
            ser.format.line.width = Pt(s.get("width", 1.75))
            if s.get("dash"):
                ser.format.line.dash_style = s["dash"]
        else:
            ser.format.line.fill.background()
        if s.get("marker"):
            ser.marker.style = s["marker"]
            ser.marker.size = s.get("msize", 7)
            ser.marker.format.fill.solid()
            ser.marker.format.fill.fore_color.rgb = s["color"]
            ser.marker.format.line.color.rgb = s.get("mline", WHITE)
        else:
            ser.marker.style = XL_MARKER_STYLE.NONE
    _axis(ch.value_axis, yfmt, ylo, yhi, yunit, yt, size=size)
    _axis(ch.category_axis, xfmt, xlo, xhi, xunit, xt, grid=False, size=size)
    return ch


# ----------------------------------------------------------------- chrome
def chrome(slide, idx, total, section, title):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    text(slide, 0.55, 0.28, 9.5, 0.25, "B.TECH PROJECT–I  /  END-TERM REVIEW", size=10, color=NAVY, bold=True, after=0)
    text(slide, 0.55, 0.5, 9.5, 0.25, section, size=9, color=TEAL, bold=True, after=0)
    pic = slide.shapes.add_picture(str(LOGO), Inches(12.08), Inches(0.22), Inches(0.72), Inches(0.63))
    pic._element.nvPicPr.cNvPr.set("descr", "NSUT logo")
    t = slide.shapes.title
    if title is None:
        return
    t.left, t.top, t.width, t.height = Inches(0.55), Inches(0.86), Inches(11.3), Inches(0.72)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0)
    tf.text = title
    tf.paragraphs[0].alignment = PP_ALIGN.LEFT
    _fmt(tf.paragraphs[0].runs[0], 28, NAVY, bold=True)
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.55), Inches(6.98), Inches(12.78), Inches(6.98))
    ln.line.color.rgb = GRID
    ln.line.width = Pt(0.75)
    text(slide, 0.55, 7.06, 6, 0.25, "NETAJI SUBHAS UNIVERSITY OF TECHNOLOGY", size=8, color=NAVY, bold=True, after=0)
    text(slide, 9.6, 7.06, 2.2, 0.25, DATE, size=8, color=NAVY, align=PP_ALIGN.RIGHT, after=0)
    text(slide, 11.85, 7.02, 0.93, 0.3, f"{idx:02d} / {total}", size=11, color=NAVY, bold=True,
         align=PP_ALIGN.RIGHT, after=0)


def big_title(slide, x, y, w, h, lines, size):
    t = slide.shapes.title
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 0.95
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = ln
        _fmt(r, size, NAVY, bold=True)


def notes(slide, msg):
    slide.notes_slide.notes_text_frame.text = msg


# ----------------------------------------------------------------- data
t1, tr, t3 = V["task1"], V["trace"], V["task3"]
pc, ov, hyb, abl = t1["per_cell"], t1["overall"], t1["b3_hybrid_lobo"], t1["ablation_lobo"]
CELLS = ["B0005", "B0006", "B0007", "B0018"]
CELL_COL = {"B0005": NAVY, "B0006": RED, "B0007": TEAL, "B0018": ORANGE}
CYC = [("UDDS", "UDDS"), ("HWFET", "HWFET"), ("WLTC_Class3b", "WLTC 3b")]
CYC_COL = {"UDDS": NAVY, "HWFET": TEAL, "WLTC_Class3b": ORANGE}
SCN = ["BMS_EST_SOH", "NEGATIVE_BIAS_1PP", "NEGATIVE_BIAS_3PP", "NEGATIVE_BIAS_5PP", "NEGATIVE_BIAS_20PP"]
SCN_LAB = {"TRUE_SOH": "True SOH", "BMS_EST_SOH": "BMS estimate", "NEGATIVE_BIAS_1PP": "BMS − 1 pp",
           "NEGATIVE_BIAS_3PP": "BMS − 3 pp", "NEGATIVE_BIAS_5PP": "BMS − 5 pp", "NEGATIVE_BIAS_20PP": "BMS − 20 pp"}
vs = {(r["cycle"], r["scenario"]): r for r in t3["vs_true"]}
base = t3["baseline"]
ALLC = pd.read_csv(REPO / "results" / "task3_soh_error_sensitivity" / "TASK3_ALL_CYCLES_RESULTS.csv")
TS = pd.read_csv(PKG / "data" / "task3_timeseries.csv")
QV = 72.0 * 255.5  # Wh per unit SOC

# Task 1 per-run predictions
RUNS = {}
for p_ in sorted(RAW.glob("seed_*.json")):
    d = json.loads(p_.read_text())
    RUNS[(d["seed"], d["battery"], d["model"])] = (np.array(d["predictions"]), np.array(d["targets"]))


def errs(model, cells=CELLS):
    out = [RUNS[k][0] - RUNS[k][1] for k in RUNS if k[2] == model and k[1] in cells]
    return np.concatenate(out)


def pooled(model):
    ps, ts = [], []
    for k, (p_, t_) in RUNS.items():
        if k[2] == model:
            ps.append(p_)
            ts.append(t_)
    return np.concatenate(ps), np.concatenate(ts)


# NASA capacity fade
FADE = {c: np.load(PROC / f"{c}.npz")["soh"] for c in CELLS}
ICA = np.load(PROC / "B0005.npz")["features"][:, 0, :]
VGRID = np.linspace(2.5, 4.2, 300)

# drive cycles
DRIVE = {k: pd.read_csv(EMS / "data" / "raw" / f"{k}_raw.csv") for k, _ in CYC}


def cycle_stats(df):
    t, v = df["time_s"].to_numpy(float), df["velocity_kmh"].to_numpy(float)
    dist = np.trapezoid(v / 3.6, t) / 1000
    return t[-1], dist, v.max(), dist / (t[-1] / 3600), 100 * np.mean(v < 0.5)


macro = {m: np.mean([pc[c][m]["rmse"] for c in CELLS]) for m in ("lstm", "cnn_lstm")}
macro["hybrid"] = np.mean([hyb[c]["rmse"] for c in CELLS])
hyb_mae_x6 = np.mean([hyb[c]["mae"] for c in CELLS if c != "B0006"])
hyb_r2_mean = np.mean([hyb[c]["r2"] for c in CELLS])
b6_max = max(r["max_abs_err"] for r in t1["runs"] if r["battery"] == "B0006" and r["model"] != "ridge")
train_min_b6 = min(FADE[c].min() for c in CELLS if c != "B0006")


# ================================================================= slides
TEAM = [("Kartik Dixit", "2023UEE4632"), ("Gitank Rana", "2023UEE4628"),
        ("Sidharth Sharma", "2023UEE4627"), ("Yash Garg", "Roll no. pending")]
BLACK = RGBColor(0x22, 0x22, 0x22)
MARKS = (XL_MARKER_STYLE.CIRCLE, XL_MARKER_STYLE.SQUARE, XL_MARKER_STYLE.TRIANGLE)
SOH_OBS = {sc: tr["first_predicted"] + (vs[("UDDS", sc)]["soh_error_pp"] - vs[("UDDS", "BMS_EST_SOH")]["soh_error_pp"]) / 100
           for sc in SCN}
LEAK_PRE = 1.87  # % UDDS reward change, BMS estimate vs true SOH, before ba9cd34 (pre-fix run)
LEAK_POST = vs[("UDDS", "BMS_EST_SOH")]["reward_pct"]
RED_MAE = 100 * (1 - ov["cnn_lstm"]["mae_excl_b0006"] / hyb_mae_x6)
RED_PAR = 100 * (1 - 46401 / 150465)
B6_BIAS = (pp(pc["B0006"]["lstm"]["bias"]), pp(pc["B0006"]["cnn_lstm"]["bias"]))


def first_slide(prefix):
    return next(i for i, (_, sec, _) in enumerate(SLIDES, 1) if sec.startswith(prefix))


def footer_free(s):
    text(s, 0.55, 7.06, 6, 0.25, "NETAJI SUBHAS UNIVERSITY OF TECHNOLOGY", size=8, color=NAVY, bold=True, after=0)
    text(s, 9.6, 7.06, 3.2, 0.25, DATE, size=8, color=NAVY, align=PP_ALIGN.RIGHT, after=0)


@slide_def("AI-ENABLED HEALTH INFORMATION FOR ELECTRIC VEHICLES", None)
def s_title(s):
    big_title(s, 0.55, 1.3, 8.8, 1.65, ["AI-Enabled", "BMS–EMS Interface"], 48)
    text(s, 0.58, 3.0, 11, 1.0, ["Health-Aware Energy Management", "of a Dual-Motor Battery Electric Vehicle"],
         size=24, color=NAVY, after=2)
    pill = box(s, 0.58, 4.08, 6.0, 0.38, fill=NAVY, line=None, radius=0.1)
    pill.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = pill.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "EEEEC22  ·  B.TECH PROJECT–I  ·  END-TERM REVIEW"
    _fmt(r, 12, WHITE, bold=True)
    text(s, 0.58, 4.68, 9, 0.7, ["Department of Electrical & Electronics Engineering",
                                 "Netaji Subhas University of Technology, Dwarka, New Delhi"], size=16, color=NAVY, after=2)
    for i, (n, r_) in enumerate(TEAM):
        x = 0.58 + i * 3.05
        box(s, x, 5.65, 2.85, 0.85, fill=PALE, line=None)
        text(s, x + 0.18, 5.75, 2.6, 0.7, [[(n, {"bold": True, "color": NAVY, "size": 16})], [(r_, {"size": 13})]], after=2)
    s.shapes.add_picture(str(LOGO), Inches(9.6), Inches(1.35), Inches(2.9), Inches(2.53))
    footer_free(s)
    notes(s, "Group 19 end-term review: AI-based SOH estimation (BMS), the BMS–EMS interface, and the effect of SOH "
             "error on a health-aware energy management strategy for a dual-motor BEV.")


CONTENTS = [("Introduction & system overview", "INTRODUCTION"), ("Literature survey", "LITERATURE"),
            ("Research gaps & objectives", "RESEARCH"), ("Problem formulation & methodology", "PROBLEM"),
            ("Task 1 — data, models & protocol", "TASK 1 / DATA"), ("Task 1 — SOH estimation results", "TASK 1 / RESULTS"),
            ("Task 1 — statistics & failure analysis", "TASK 1 / STATISTICAL"),
            ("Improvements over the base paper", "TASK 1 / IMPROVEMENTS"), ("Task 2 — BMS–EMS interface", "TASK 2"),
            ("Task 3 — drive cycles & setup", "TASK 3 / SETUP"), ("Task 3 — results", "TASK 3 / RESULTS"),
            ("Verification", "VERIFICATION"), ("Conclusions & future work", "CONCLUSION"), ("References", "REFERENCES")]


@slide_def("CONTENTS", "Contents")
def s_contents(s):
    cols = [CONTENTS[0:5], CONTENTS[5:10], CONTENTS[10:14]]
    n = 0
    for c, col in enumerate(cols):
        for r, (lab_, pre) in enumerate(col):
            n += 1
            y = 1.9 + r * 0.92
            text(s, 0.6 + c * 4.15, y, 0.7, 0.5, f"{n:02d}", size=24, color=TEAL, bold=True, after=0)
            text(s, 1.35 + c * 4.15, y + 0.04, 3.2, 0.8,
                 [[(lab_, {"color": NAVY, "size": 17})], [(f"slide {first_slide(pre)}", {"size": 11, "color": GREY})]],
                 after=0)
    notes(s, "Slide numbers are computed when the deck is built.")


@slide_def("INTRODUCTION", "Introduction and system overview")
def s_intro(s):
    cards = [("Problem", "Li-ion packs age. The BMS estimates SOH from voltage, current and capacity data; the error is "
                         "largest on cells unlike its training data."),
             ("Gap in the base papers", "The health-aware EMS of [2] assumes the SOH it receives is exact; the SOH model "
                                        "of [1] is tested on the cells it was trained on."),
             ("This project", "Connect the two and measure how an imperfect SOH estimate changes the decisions and "
                              "outcomes of a health-aware EMS.")]
    for i, (t_, b_) in enumerate(cards):
        x = 0.55 + i * 4.14
        box(s, x, 1.78, 3.95, 1.2, fill=MINT if i == 2 else PALE, line=None)
        text(s, x + 0.18, 1.86, 3.6, 0.3, t_, size=14, color=TEAL, bold=True, after=0)
        text(s, x + 0.18, 2.17, 3.65, 0.8, b_, size=12, after=0)
    cols = [(0.55, 3.7, "BMS  (Task 1)", PALE, [("NASA cycle data [4]", "V, I, T, capacity"),
                                                ("Feature extraction", "dQ/dV, dV/dQ, dI/dV"),
                                                ("SOH estimator", "LSTM · CNN-LSTM · hybrid [1]")]),
            (4.75, 3.7, "Interface  (Task 2)", MINT, [("SOH trace", "556 samples, 72 000 s apart"),
                                                      ("Sample-and-hold", "value at time t"),
                                                      ("Observation", "SOH_obs = SOĤ + b")]),
            (8.95, 3.83, "EMS + vehicle  (Task 3)", PALE, [("Health-aware policy", "σ_tor = 0.5 + 0.1(1 − SOH_obs)"),
                                                           ("Dual-motor powertrain", "T_w1 = σT_d,  T_w2 = (1 − σ)T_d"),
                                                           ("Battery & ageing model", "SOC, true SOH, reward")])]
    for x, w, head, fill, blocks in cols:
        box(s, x, 3.12, w, 3.13, fill=fill, line=GRID)
        text(s, x + 0.2, 3.18, w - 0.3, 0.3, head, size=13, color=TEAL, bold=True, after=0)
        for i, (t_, b_) in enumerate(blocks):
            y = 3.52 + i * 0.9
            label_box(s, x + 0.25, y, w - 0.5, 0.68, t_, b_, tsize=13, bsize=10)
            if i < 2:
                arrow(s, x + w / 2, y + 0.68, x + w / 2, y + 0.9)
    arrow(s, 4.0, 5.66, 5.0, 5.66, width=2)
    arrow(s, 8.2, 5.66, 8.7, 5.66, width=2, head=False)
    arrow(s, 8.7, 5.66, 8.7, 3.86, width=2, head=False)
    arrow(s, 8.7, 3.86, 9.2, 3.86, width=2)
    fig_cap(s, 0.55, 6.32, 12.2, "Proposed BMS–EMS chain. The estimate reaches only the policy observation; the plant, "
                                 "reward and constraints use true SOH.")
    notes(s, "Research question: how does imperfect SOH information change the decisions and outcomes of a "
             "health-aware EMS? The three tasks map onto the three blocks.")


@slide_def("LITERATURE SURVEY", "Literature survey")
def s_lit(s):
    data = [["S. No.", "Author / venue", "Area", "Main contribution and reported result", "Limitation relevant to this project"],
            ["1", "T. Rahman et al., Sci. Rep., 2026 [1]", "SOH estimation",
             "CNN–TCN–LSTM–attention on dQ/dV, dV/dQ, dI/dV, 20-cycle windows; NASA RMSE 0.021, R² 0.983",
             "Train/test split inside each cell; unseen-cell accuracy not reported"],
            ["2", "C. Wu et al., J. Power Sources, 2024 [2]", "Health-aware EMS",
             "DDPG–GRU–self-attention, battery and motor SOH in the state; 7.95 kWh vs 7.71 kWh (DP), 8.13 kWh (DDPG)",
             "SOH given to the controller is assumed exact"],
            ["3", "C. Wu et al., Applied Energy, 2024 [3]", "Battery-health EMS",
             "Hybrid SAC with memory; 2-RC battery model: 72 Ah, 255.5 V, 0.0031 Ω",
             "Single vehicle family; supplies our battery model"],
            ["4", "B. Saha, K. Goebel, NASA PCoE, 2007 [4]", "Li-ion ageing data",
             "18650 cells B0005, B0006, B0007, B0018 cycled to end of life", "Four cells of one chemistry"],
            ["5", "T. P. Lillicrap et al., ICLR, 2016 [5]", "Continuous-action RL",
             "DDPG actor–critic, the learner used in [2]", "Needs a trained checkpoint and many episodes"],
            ["6", "S. Hochreiter, J. Schmidhuber, 1997 [6]", "Sequence models",
             "LSTM memory cell for long sequences", "Basis of our LSTM and CNN-LSTM estimators"]]
    table(s, 0.55, 1.8, 12.23, data, [0.65, 2.85, 1.65, 4.28, 2.8], size=11.5, rowh=0.64, center=False,
          highlight={1: PEACH, 2: PEACH})
    tab_cap(s, 0.55, 6.35, 12.2, "Literature survey. Shaded rows are the two base papers; their results use their own "
                                 "data and protocols, so they are not directly comparable with ours.")
    notes(s, "Reference [3] was verified by DOI 10.1016/j.apenergy.2024.124306.")


GAPS = [("G1", "Prediction → control", "Task 3 measures energy, reward and torque split against SOH error.", "ADDRESSED"),
        ("G2", "Observation quality", "Estimate enters only the policy observation; biases injected.", "ADDRESSED"),
        ("G3", "Generalisation", "Leave-one-battery-out (LOBO), 4 folds × 2 seeds.", "ADDRESSED"),
        ("G4", "Different timescales", "Per-cycle BMS output held over the 1 s EMS loop.", "ADDRESSED"),
        ("G5", "Truth separation", "Leak found and fixed: reward and constraints use true SOH.", "ADDRESSED"),
        ("G6", "Robustness", "Under-estimates to −24.65 pp tested; over-estimates and delays pending.", "PARTIAL")]


@slide_def("RESEARCH GAPS & OBJECTIVES", "Research gaps and objectives")
def s_gaps(s):
    text(s, 0.55, 1.75, 5.9, 0.3, "Research gaps and how they were addressed", size=13, color=NAVY, bold=True, after=0)
    for i, (g, t_, how, st) in enumerate(GAPS):
        y = 2.1 + i * 0.64
        box(s, 0.55, y, 5.95, 0.58)
        text(s, 0.68, y + 0.13, 0.5, 0.35, g, size=14, color=TEAL, bold=True, after=0)
        text(s, 1.2, y + 0.03, 3.6, 0.28, t_, size=12.5, color=NAVY, bold=True, after=0)
        text(s, 1.2, y + 0.29, 3.95, 0.28, how, size=10, after=0)
        chip(s, 5.2, y + 0.15, 1.18, st, TEAL if st == "ADDRESSED" else ORANGE, size=9)
    data = [["#", "Objective", "Status", "Work done"],
            ["01", "Validate SOH estimation on unseen cells", "Done", "LOBO, 3 models × 4 cells × 2 seeds; base-paper model and ablation"],
            ["02", "Define the BMS–EMS interface", "Done", "Trace adapter and health interface; leak fixed"],
            ["03", "Train the learned EMS controller", "Not done", "Rule policy used instead of DDPG–GRU–SA"],
            ["04", "Run matched comparisons", "Done", "6 scenarios × 3 drive cycles; 18 / 18 episodes"],
            ["05", "Quantify vehicle outcomes", "Done", "Energy, SOC, battery power, torque split, reward"],
            ["06", "Test robustness", "Partial", "−4.65 to −24.65 pp; delays and dropped updates not tested"]]
    colors = {(i, 2): {"Done": TEAL, "Partial": ORANGE, "Not done": RED}[r[2]] for i, r in enumerate(data[1:], 1)}
    text(s, 6.75, 1.75, 6, 0.3, "Objectives and status", size=13, color=NAVY, bold=True, after=0)
    table(s, 6.75, 2.1, 6.03, data, [0.45, 2.15, 0.88, 2.55], size=10.5, rowh=0.535, colors=colors, center=False)
    tab_cap(s, 6.75, 5.9, 6.03, "Objectives and their status.")
    banner(s, 6.3, "Main gap: no study measures how SOH estimation error propagates into a health-aware EMS.", h=0.5,
           size=14)
    notes(s, "Status is written in words as well as colour. Objective 03 is the main open item.")


@slide_def("PROBLEM FORMULATION", "Problem formulation")
def s_form(s):
    sub = {"size": 11}
    lab = {"color": TEAL, "bold": True}
    g = {"size": 10.5, "color": SLATE, "font": FONT}
    box(s, 0.55, 1.78, 6.0, 3.5)
    text(s, 0.75, 1.86, 5.6, 0.3, "BMS — SOH estimation (Task 1)", size=14, color=NAVY, bold=True, after=0)
    eq = [[("(1)  ", lab), ("SOH", {}), ("k", sub), (" = C", {}), ("k", sub), (" / C", {}), ("0", sub),
           ("   capacity over first-cycle capacity", g)],
          [("(2)  ", lab), ("dQ/dV,  dV/dQ,  dI/dV", {}), ("   Savitzky–Golay (15, 3) [7]; 300 pts, 2.5–4.2 V", g)],
          [("(3)  ", lab), ("X", {}), ("k", sub), (" ∈ ℝ", {}), ("20×3×300", sub), ("  →  ŷ", {}), ("k", sub),
           (" = SOH", {}), ("k+1", sub)],
          [("(4)  ", lab), ("train on 𝒞 \\ {c},  test on c", {}), ("   leave-one-battery-out", g)],
          [("(5)  ", lab), ("MAE = (1/N) Σ |ŷ", {}), ("i", sub), (" − y", {}), ("i", sub), ("|", {})],
          [("(6)  ", lab), ("RMSE = √[(1/N) Σ (ŷ", {}), ("i", sub), (" − y", {}), ("i", sub), (")²]", {})],
          [("(7)  ", lab), ("R² = 1 − Σ(ŷ", {}), ("i", sub), (" − y", {}), ("i", sub), (")² / Σ(y", {}), ("i", sub),
           (" − ȳ)²", {})],
          [("(8)  ", lab), ("bias = (1/N) Σ (ŷ", {}), ("i", sub), (" − y", {}), ("i", sub), (")", {}),
           ("   > 0: over-estimate (unsafe)", g)]]
    text(s, 0.75, 2.25, 5.7, 3.0, eq, size=14, color=NAVY, font=MATH, after=3)
    box(s, 6.78, 1.78, 6.0, 3.5)
    text(s, 6.98, 1.86, 5.6, 0.3, "Vehicle and EMS (Task 3)", size=14, color=NAVY, bold=True, after=0)
    eq2 = [[("(9)  ", lab), ("F = δ m dv/dt + ½ ρ C", {}), ("d", sub), (" A v² + m g f", {})],
           [("(10)  ", lab), ("T", {}), ("w1", sub), (" = σ", {}), ("tor", sub), (" T", {}), ("d", sub), (",   T", {}),
            ("w2", sub), (" = (1 − σ", {}), ("tor", sub), (") T", {}), ("d", sub)],
           [("(11)  ", lab), ("dSOC/dt = I / (3600 Q", {}), ("bat", sub), (")", {})],
           [("(12)  ", lab), ("σ", {}), ("tor", sub), (" = 0.5 + k (1 − SOH", {}), ("obs", sub), ("),   k = 0.1", {})],
           [("(13)  ", lab), ("SOH", {}), ("obs", sub), (" = SOĤ", {}), ("BMS", sub), (" + b,  b ∈ {0, −1, −3, −5, −20} pp", {})],
           [("(14)  ", lab), ("r = 1 / (K", {}), ("1", sub), ("ΔSOC + K", {}), ("2", sub), ("ΔSOH + K", {}), ("3", sub),
            ("ΔSOH", {}), ("M1", sub), (" + K", {}), ("4", sub), ("ΔSOH", {}), ("M2", sub), (" + K", {}), ("5", sub), (")", {})],
           [("       every ΔSOH term uses the true health, never SOH_obs", g)],
           [("(15)  ", lab), ("E = ΔSOC · Q", {}), ("bat", sub), (" · V", {}), ("nom", sub)]]
    text(s, 6.98, 2.25, 5.7, 3.0, eq2, size=14, color=NAVY, font=MATH, after=3)
    d = [["Mass m / factor δ", "C_d / area A", "Rolling f / wheel r", "Battery Q / V*", "Reward K₁…K₅",
          "SOC limits / min SOH", "Time step"],
         ["1 635 kg / 1.04", "0.25 / 2.16 m²", "0.016 / 0.325 m", "72 Ah / 255.5 V", "1, 100, 1000, 1000, 0.001",
          "0.2–0.9 / 0.8", "1 s"]]
    table(s, 0.55, 5.45, 12.23, d, [1.65, 1.55, 1.75, 1.7, 2.33, 1.9, 1.35], size=11.5, rowh=0.36, bold_first=False)
    tab_cap(s, 0.55, 6.25, 12.2, "Simulation parameters from [2] and [3]. * 72 Ah × 255.5 V ≈ 18.4 kWh, the battery "
                                 "model published in [3]; [2] quotes a 128 kWh pack.")
    notes(s, "σ_tor is motor 1's share of wheel torque, so a lower observed SOH moves load toward motor 1.")


@slide_def("PROBLEM FORMULATION / METHODOLOGY", "Methodology")
def s_method(s):
    cols = [("01", "BMS", ["NASA cycle records", "Smoothing + 3 feature channels", "4 model families", "Held-out-cell SOH"]),
            ("02", "Interface", ["SOH trace (556 samples)", "Timestamps 72 000 s apart", "Sample-and-hold lookup",
                                 "Observation + injected bias"]),
            ("03", "EMS", ["State: v, T, SOC, SOH_bat, SOH_M1, SOH_M2", "Rule policy σ_tor", "Feasible torque split",
                           "Reward & constraints on true SOH"]),
            ("04", "Vehicle", ["Dual-motor traction power", "2-RC battery: current, SOC", "Battery & motor ageing",
                               "Energy, Wh/km, reward"])]
    for c, (n, head, steps) in enumerate(cols):
        x = 0.55 + c * 3.1
        hb = box(s, x, 1.85, 2.9, 0.55, fill=NAVY, line=None, radius=0.12)
        hb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = hb.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = f"{n}   {head}"
        _fmt(r, 17, WHITE, bold=True)
        for k, st in enumerate(steps):
            y = 2.6 + k * 0.92
            label_box(s, x, y, 2.9, 0.68, st, None, tsize=13, fill=MINT if k == 3 else WHITE)
            if k < 3:
                arrow(s, x + 1.45, y + 0.68, x + 1.45, y + 0.92)
        if c < 3:
            arrow(s, x + 2.9, 2.125, x + 3.1, 2.125)
    fig_cap(s, 0.55, 6.35, 12.2, "Four-stage methodology. Every stage writes files the next stage reads, so each result "
                                 "can be traced back.")
    notes(s, "Each column is one stage of the pipeline.")


@slide_def("TASK 1 / DATA & FEATURES", "Task 1 — NASA ageing data and features")
def s_data(s):
    series = [{"name": c, "xs": np.arange(1, len(FADE[c]) + 1), "ys": FADE[c], "color": CELL_COL[c], "width": 2}
              for c in CELLS]
    series.append({"name": "lowest SOH of the other cells", "xs": [0, 170], "ys": [train_min_b6] * 2,
                   "color": GREY, "dash": MSO_LINE.DASH, "width": 1.25})
    xy(s, 0.55, 1.78, 6.0, 2.7, series, "Capacity fade: SOH per discharge cycle", "Discharge cycle", "SOH",
       "0", "0.0", 0, 170, 20, 0.5, 1.05, 0.1, size=9)
    fig_cap(s, 0.55, 4.52, 6.0, f"SOH of the four cells. B0006 falls to {FADE['B0006'].min():.3f}, below the lowest SOH "
                                f"of the others ({train_min_b6:.3f}, dashed).")

    def smooth(v, k=11):
        return np.convolve(v, np.ones(k) / k, mode="same")
    sel = [(0, "Cycle 1", NAVY), (len(ICA) // 2, f"Cycle {len(ICA) // 2 + 1}", TEAL), (len(ICA) - 1, f"Cycle {len(ICA)}", ORANGE)]
    m = (VGRID >= 2.7) & (VGRID <= 4.2)
    xy(s, 6.78, 1.78, 6.0, 2.7, [{"name": lab_, "xs": VGRID[m], "ys": np.clip(smooth(ICA[k])[m], -15, 40), "color": col,
                                  "width": 2} for k, lab_, col in sel],
       "B0005: dQ/dV curve (smoothed)", "Voltage (V)", "dQ/dV (Ah/V)", "0.0", "0", 2.7, 4.2, 0.25, size=9)
    fig_cap(s, 6.78, 4.52, 6.0, "dQ/dV of B0005 early, mid-life and at end of test. Each cycle gives dQ/dV, dV/dQ and "
                                "dI/dV on 300 points, as in [1].")
    cut = {"B0005": "2.7", "B0006": "2.5", "B0007": "2.2", "B0018": "2.5"}
    d = [["", "B0005", "B0006", "B0007", "B0018", "Total"],
         ["Discharge cut-off (V)"] + [cut[c] for c in CELLS] + [""],
         ["Discharge cycles"] + [str(len(FADE[c])) for c in CELLS] + [str(sum(len(FADE[c]) for c in CELLS))],
         ["20-cycle windows"] + [str(V["dataset"][c]["windows"]) for c in CELLS] +
         [str(sum(V["dataset"][c]["windows"] for c in CELLS))],
         ["SOH range"] + [f"{V['dataset'][c]['soh_min']:.3f}–{V['dataset'][c]['soh_first']:.3f}" for c in CELLS] + [""]]
    table(s, 0.55, 5.0, 12.23, d, [2.43, 2.0, 2.0, 2.0, 2.0, 1.8], size=11, rowh=0.29,
          colors={(i, 2): RED for i in range(1, 5)})
    tab_cap(s, 0.55, 6.55, 12.2, "Cells used. Each window of 20 consecutive cycles predicts the SOH of the next cycle; "
                                "input tensor (556, 20, 3, 300).")
    notes(s, "SOH from bms_gtr/data/processed/B00xx.npz (capacity / first capacity). ICA curve: channel 0, "
             "11-point moving average, clipped to [−15, 40] for display.")


@slide_def("TASK 1 / DATA & PROTOCOL", "Task 1 — models and leave-one-battery-out protocol")
def s_lobo(s):
    text(s, 0.55, 1.8, 6, 0.35, "Leave-one-battery-out (LOBO): 4 folds", size=15, color=NAVY, bold=True, after=0)
    for i, held in enumerate(CELLS):
        y = 2.3 + i * 0.72
        text(s, 0.55, y + 0.12, 0.9, 0.4, f"Fold {i + 1}", size=13, color=NAVY, bold=True, after=0)
        for j, c in enumerate(CELLS):
            test = c == held
            label_box(s, 1.45 + j * 1.3, y, 1.18, 0.55, c, "test" if test else "train",
                      fill=ORANGE if test else LIGHT, line=None, tsize=12, bsize=10,
                      tcolor=WHITE if test else NAVY, bcolor=WHITE if test else SLATE)
    fig_cap(s, 0.55, 5.22, 6.3, "Each cell is held out once; feature scaling is fitted on the three training cells.")
    box(s, 0.55, 5.62, 6.2, 0.85, fill=PALE, line=None)
    text(s, 0.72, 5.68, 5.9, 0.8, [[("Training  ", {"bold": True, "color": NAVY}),
                                    ("Adam, lr 1e-3, batch 64, ≤ 200 epochs, early stop 20, gradient clip 5, MSE loss; "
                                     "seeds 42 and 123.", {})]], size=12, after=0)
    data = [["Model", "Structure", "Parameters"],
            ["Ridge + PCA", "PCA(100) + ridge, α ∈ [0.01, 100]", "—"],
            ["LSTM", "Linear 900→128, LSTM 64, head 32→1", "167 105"],
            ["CNN-LSTM", "Conv1D 3→32→64, LSTM 64, head 32→1", "46 401"],
            ["b3 hybrid [1]", "CNN–TCN–LSTM–attention", "150 465"]]
    table(s, 7.0, 1.8, 5.78, data, [1.45, 3.13, 1.2], size=12, rowh=0.42)
    tab_cap(s, 7.0, 3.95, 5.78, "Models compared (b3 hybrid = base-paper model [1]).")
    d = [["Run (MAE)", "B0005", "B0006", "B0007", "B0018"]]
    for m, lab_ in (("lstm", "LSTM"), ("cnn_lstm", "CNN-LSTM")):
        for sd in (42, 123):
            row = [f"{lab_}, seed {sd}"]
            for c in CELLS:
                k = (sd, c, m)
                row.append(f"{np.mean(np.abs(RUNS[k][0] - RUNS[k][1])):.3f}" if k in RUNS else "missing")
            d.append(row)
    table(s, 7.0, 4.4, 5.78, d, [1.78, 1.0, 1.0, 1.0, 1.0], size=11, rowh=0.3,
          colors={(i, 2): RED for i in range(1, 5)})
    tab_cap(s, 7.0, 5.95, 5.78, "MAE per run: 23 of 24 runs; seeds agree within 0.012 on every cell.")
    spread = max(abs(np.mean(np.abs(RUNS[(42, c, m)][0] - RUNS[(42, c, m)][1])) -
                     np.mean(np.abs(RUNS[(123, c, m)][0] - RUNS[(123, c, m)][1])))
                 for c in CELLS for m in ("lstm", "cnn_lstm") if (123, c, m) in RUNS)
    assert abs(spread - 0.012) < 0.0006, spread
    notes(s, f"Parameter counts computed from the model code. Largest seed-to-seed MAE difference: {spread:.4f} "
             "(B0006, CNN-LSTM). Ridge runs are deterministic and omitted here.")


@slide_def("TASK 1 / RESULTS", "Task 1 — accuracy on the held-out cell")
def s_t1_res(s):
    d = [["Held-out cell", "Ridge + PCA", "LSTM", "CNN-LSTM", "b3 hybrid [1]"]]
    for c in CELLS:
        row = [c]
        for m in ("ridge", "lstm", "cnn_lstm"):
            x = pc[c][m]
            mae = f(x["mae"], 2 if x["mae"] > 1 else 3)
            r2 = neg(f"{x['r2']:.0f}") if abs(x["r2"]) > 100 else f(x["r2"], 2)
            row.append(f"{mae} / {r2}{'*' if (c == 'B0018' and m == 'cnn_lstm') else ''}")
        row.append(f"{f(hyb[c]['mae'])} / {f(hyb[c]['r2'], 2)}")
        d.append(row)
    d.append(["Mean of runs", f"{f(ov['ridge']['mae_reported'])}†", f(ov["lstm"]["mae_reported"]),
              f(ov["cnn_lstm"]["mae_reported"]), f(np.mean([hyb[c]["mae"] for c in CELLS]))])
    d.append(["Without B0006"] + [f"{f(ov[m]['mae_excl_b0006'])} / {f(ov[m]['r2_excl_b0006'], 2)}"
                                  for m in ("ridge", "lstm", "cnn_lstm")] +
             [f"{f(hyb_mae_x6)} / {f(np.mean([hyb[c]['r2'] for c in CELLS if c != 'B0006']), 2)}"])
    table(s, 0.55, 1.8, 6.55, d, [1.4, 1.3, 1.25, 1.3, 1.3], size=12, rowh=0.46,
          colors={(2, 1): RED, (2, 2): RED, (2, 3): RED, (2, 4): RED, (6, 3): TEAL}, highlight={6: MINT})
    tab_cap(s, 0.55, 5.08, 6.55, "MAE / R² on the held-out cell, mean of 2 seeds. * seed 42 only. † B0006 excluded "
                                 "(Ridge predicts up to 14.9).")
    text(s, 0.55, 5.75, 6.55, 0.8, [[("Neural models reach MAE 0.015–0.031 on three cells. ", {"bold": True, "color": NAVY}),
                                     ("On B0006 every model fails (R² < 0).", {"bold": True, "color": RED})]], size=15, after=0)
    ser = [("LSTM", [pc[c]["lstm"]["rmse"] for c in CELLS], NAVY), ("CNN-LSTM", [pc[c]["cnn_lstm"]["rmse"] for c in CELLS], TEAL),
           ("b3 hybrid", [hyb[c]["rmse"] for c in CELLS], ORANGE)]
    bars(s, 7.3, 1.78, 5.48, 2.3, CELLS, ser, "RMSE (lower is better)", "0.00", lab="0.000", lo=0, hi=0.22, unit=0.05,
         gap=55, size=8)
    fig_cap(s, 7.3, 4.1, 5.48, "RMSE per held-out cell.")
    ser2 = [("LSTM", [pc[c]["lstm"]["r2"] for c in CELLS], NAVY), ("CNN-LSTM", [pc[c]["cnn_lstm"]["r2"] for c in CELLS], TEAL),
            ("b3 hybrid", [hyb[c]["r2"] for c in CELLS], ORANGE)]
    bars(s, 7.3, 4.45, 5.48, 2.2, CELLS, ser2, "R² (higher is better)", '0.0;"−"0.0', lo=-2.5, hi=1.2, unit=0.5, gap=55,
         size=8)
    fig_cap(s, 7.3, 6.67, 5.48, "R² per held-out cell; below 0 is worse than predicting the mean.")
    notes(s, "From raw_results/*.json (23 runs). The b3 hybrid (CNN–TCN–LSTM–attention [1]) is evaluated under the "
             "same LOBO split; the paper reports R² 0.983 with a within-cell split.")


@slide_def("TASK 1 / RESULTS", "Task 1 — predicted vs measured SOH on each unseen cell")
def s_t1_traces(s):
    for i, c in enumerate(CELLS):
        x = 0.55 + (i % 2) * 6.17
        y = 1.8 + (i // 2) * 2.38
        p_l, t_ = RUNS[(42, c, "lstm")]
        p_c, _ = RUNS[(42, c, "cnn_lstm")]
        n = np.arange(1, len(t_) + 1)
        xy(s, x, y, 6.0, 2.28, [
            {"name": "Measured", "xs": n, "ys": t_, "color": BLACK, "width": 2.25},
            {"name": "LSTM", "xs": n, "ys": p_l, "color": ORANGE, "width": 1.25},
            {"name": "CNN-LSTM", "xs": n, "ys": p_c, "color": TEAL, "width": 1.25}],
            f"{c} held out — MAE LSTM {pc[c]['lstm']['mae']:.3f}, CNN-LSTM {pc[c]['cnn_lstm']['mae']:.3f}",
            None, "SOH", "0", "0.0", 0, 150, 25, 0.5, 1.05, 0.1, size=9)
    fig_cap(s, 0.55, 6.6, 12.2, "Measured (black) and predicted SOH per 20-cycle window, seed 42. MAE in the titles is "
                                "the mean of both seeds.")
    notes(s, "B0006: predictions follow the measurement down to about 0.7, then return to about 0.9.")


@slide_def("TASK 1 / STATISTICAL ANALYSIS", "Task 1 — statistical analysis of the errors")
def s_stats(s):
    w = 3.98
    series = []
    for c in CELLS:
        ps, ts_ = [], []
        for sd in (42, 123):
            if (sd, c, "cnn_lstm") in RUNS:
                ps.append(RUNS[(sd, c, "cnn_lstm")][0])
                ts_.append(RUNS[(sd, c, "cnn_lstm")][1])
        series.append({"name": c, "xs": np.concatenate(ts_), "ys": np.concatenate(ps), "color": CELL_COL[c],
                       "line": False, "marker": XL_MARKER_STYLE.CIRCLE, "msize": 3, "mline": CELL_COL[c]})
    series.append({"name": "ideal", "xs": [0.5, 1.0], "ys": [0.5, 1.0], "color": GREY, "dash": MSO_LINE.DASH, "width": 1.25})
    xy(s, 0.55, 1.8, w, 4.3, series, "CNN-LSTM: predicted vs measured", "Measured SOH", "Predicted SOH",
       "0.0", "0.0", 0.5, 1.0, 0.1, 0.5, 1.05, 0.1, size=9)
    fig_cap(s, 0.55, 6.15, w, "Parity plot, both seeds. B0006 points (red) sit above the line.")
    edges = np.arange(-0.175, 0.476, 0.05)
    cats = [neg(f"{a:+.2f}").replace("+0.00", "0.00") for a in np.round(edges[:-1] + 0.025, 3)]
    ser = []
    for m, lab_, col in (("lstm", "LSTM", NAVY), ("cnn_lstm", "CNN-LSTM", TEAL)):
        e = errs(m)
        h, _ = np.histogram(np.clip(e, edges[0], edges[-1] - 1e-9), bins=edges)
        ser.append((lab_, 100 * h / len(e), col))
    bars(s, 0.55 + w + 0.145, 1.8, w, 4.3, cats, ser, "Error distribution", "0", lo=0, gap=40, ytitle="% of windows",
         xtitle="Predicted − measured (bin centre)", size=9)
    e_c = errs("cnn_lstm")
    fig_cap(s, 0.55 + w + 0.145, 6.15, w, f"All cells and seeds: {100 * np.mean(np.abs(e_c) < 0.05):.0f} % of CNN-LSTM "
                                          "windows within ±0.05; the right tail is B0006.")
    bedges = [0.55, 0.7, 0.8, 0.9, 1.01]
    bcats = ["< 0.70", "0.70–0.80", "0.80–0.90", "≥ 0.90"]
    ser, counts = [], None
    for m, lab_, col in (("lstm", "LSTM", NAVY), ("cnn_lstm", "CNN-LSTM", TEAL)):
        p_, t_ = pooled(m)
        idx = np.digitize(t_, bedges) - 1
        ser.append((lab_, [float(np.mean(np.abs(p_ - t_)[idx == i])) for i in range(4)], col))
        counts = [int(np.sum(idx == i)) for i in range(4)]
    bars(s, 0.55 + 2 * (w + 0.145), 1.8, w, 4.3, bcats, ser, "MAE by measured-SOH range", "0.00", lab="0.000", lo=0,
         gap=50, xtitle="Measured SOH", size=9)
    fig_cap(s, 0.55 + 2 * (w + 0.145), 6.15, w, "Error grows as SOH falls; windows per range: " +
            ", ".join(map(str, counts)) + ".")
    notes(s, "Histogram bins are 0.05 wide, centred on the labels; values beyond the end bins are counted in them. All 23 runs pooled.")


@slide_def("TASK 1 / STATISTICAL ANALYSIS", "Task 1 — B0006: the models over-estimate SOH")
def s_b6(s):
    p_l, t_ = RUNS[(42, "B0006", "lstm")]
    p_c, _ = RUNS[(42, "B0006", "cnn_lstm")]
    n = np.arange(1, len(t_) + 1)
    xy(s, 0.55, 1.8, 7.6, 4.4, [
        {"name": "Measured", "xs": n, "ys": t_, "color": BLACK, "width": 2.5},
        {"name": "LSTM", "xs": n, "ys": p_l, "color": ORANGE, "width": 1.5},
        {"name": "CNN-LSTM", "xs": n, "ys": p_c, "color": TEAL, "width": 1.5},
        {"name": "lowest SOH in training", "xs": [0, 150], "ys": [train_min_b6] * 2, "color": RED,
         "dash": MSO_LINE.DASH, "width": 1.25}],
        "B0006 held out (seed 42)", "20-cycle window", "SOH", "0", "0.0", 0, 150, 25, 0.5, 1.05, 0.1)
    fig_cap(s, 0.55, 6.25, 7.6, "Below the dashed line the models have never seen such a low SOH, and they predict ≈ 0.9.")
    stats = [(B6_BIAS[1] + " pp", f"mean bias, CNN-LSTM (LSTM {B6_BIAS[0]} pp)", RED),
             (f"{b6_max:.2f}", "largest single error (SOH fraction)", RED),
             (f"{FADE['B0006'].min():.2f} vs {train_min_b6:.2f}", "B0006 minimum vs lowest training SOH", NAVY)]
    for i, (big, small, col) in enumerate(stats):
        stat(s, 8.4, 1.8 + i * 1.42, 4.38, 1.27, big, small, col)
    text(s, 8.4, 6.1, 4.4, 0.5, "Over-estimating SOH is the unsafe direction for an EMS.", size=14, color=NAVY,
         bold=True, after=0)
    notes(s, "Extrapolation below the training range, not noise: both seeds and both neural models fail the same way.")


@slide_def("TASK 1 / IMPROVEMENTS", "Improvements over the base-paper model [1]")
def s_improve(s):
    bars(s, 0.55, 1.8, 4.55, 4.3, CELLS, [("b3 hybrid [1]", [hyb[c]["mae"] for c in CELLS], ORANGE),
                                          ("CNN-LSTM (ours)", [pc[c]["cnn_lstm"]["mae"] for c in CELLS], TEAL)],
         "MAE on the held-out cell, same LOBO split", "0.00", lab="0.000", lo=0, hi=0.15, gap=55, size=9)
    fig_cap(s, 0.55, 6.15, 4.55, "Lower is better. CNN-LSTM wins on three cells; both fail on B0006.")
    names = ["CNN Only", "CNN-LSTM", "CNN-TCN-LSTM", "Full Model"]
    short = ["CNN", "CNN-LSTM", "CNN-TCN-LSTM", "Full model [1]"]
    d = [["Variant", "MAE", "RMSE", "R²"]] + [[sh, f(abl[k]["mae"]), f(abl[k]["rmse"]), f(abl[k]["r2"], 2)]
                                              for k, sh in zip(names, short)]
    table(s, 5.3, 1.8, 3.85, d, [1.6, 0.75, 0.75, 0.75], size=11, rowh=0.4, highlight={2: MINT})
    tab_cap(s, 5.3, 3.85, 3.85, "Ablation of the base-paper model, 4-fold LOBO.")
    text(s, 5.3, 4.45, 3.85, 1.9, [f"Under LOBO the full model gives R² {f(abl['Full Model']['r2'], 2)}; the paper "
                                   "reports 0.983 with a within-cell split.",
                                   "Adding TCN and attention to CNN-LSTM lowers accuracy on unseen cells."],
         size=12, bullets=True, after=6)
    pts = [("LSTM", 167105, ov["lstm"]["mae_excl_b0006"], NAVY), ("CNN-LSTM", 46401, ov["cnn_lstm"]["mae_excl_b0006"], TEAL),
           ("b3 hybrid", 150465, hyb_mae_x6, ORANGE)]
    xy(s, 9.35, 1.8, 3.43, 2.75, [{"name": n_, "xs": [p_ / 1000], "ys": [m_], "color": c_, "line": False,
                                   "marker": XL_MARKER_STYLE.CIRCLE, "msize": 11, "mline": c_} for n_, p_, m_, c_ in pts],
       "Size vs MAE (3 cells)", "Parameters (k)", "MAE", "0", "0.00", 0, 200, 50, 0, 0.1, 0.02, size=8)
    fig_cap(s, 9.35, 4.58, 3.43, "B0006 excluded.")
    stat(s, 9.35, 5.0, 1.65, 1.15, f"−{RED_MAE:.0f} %", "MAE vs b3, 3 cells", TEAL, bsize=22, ssize=10)
    stat(s, 11.13, 5.0, 1.65, 1.15, f"−{RED_PAR:.0f} %", "parameters", TEAL, bsize=22, ssize=10)
    text(s, 9.35, 6.25, 3.43, 0.4, "Smaller model, lower error.", size=12, color=NAVY, bold=True, after=0)
    notes(s, f"MAE without B0006: CNN-LSTM {ov['cnn_lstm']['mae_excl_b0006']:.4f}, b3 hybrid {hyb_mae_x6:.4f}. "
             f"Four-cell macro RMSE: LSTM {macro['lstm']:.4f}, CNN-LSTM {macro['cnn_lstm']:.4f}, b3 {macro['hybrid']:.4f}. "
             "Ablation source: bms_gtr/results/final_summary/final_results.npz.")


@slide_def("TASK 2 / BMS–EMS INTERFACE", "Task 2 — the interface, and a leak found and fixed")
def s_iface(s):
    text(s, 0.55, 1.75, 8, 0.3, "A  /  INFORMATION PATH  (what the controller sees)", size=12, color=TEAL, bold=True, after=0)
    a = [("BMS SOH trace", "bms_soh_trace.npz, 556 samples"), ("SOHTraceAdapter", "sample-and-hold, 72 000 s"),
         ("BMSHealthInterface", "true or estimated, + bias b"), ("Policy observation", "SOH_obs → σ_tor")]
    for i, (t_, b_) in enumerate(a):
        x = 0.55 + i * 3.12
        label_box(s, x, 2.05, 2.85, 0.72, t_, b_, tsize=13, bsize=10)
        if i < 3:
            arrow(s, x + 2.85, 2.41, x + 3.12, 2.41)
    text(s, 0.55, 2.88, 8, 0.3, "B  /  PHYSICAL PATH  (how the episode is scored)", size=12, color=TEAL, bold=True, after=0)
    b = [("Plant state", "battery & motor ageing, SOC"), ("_true_health()", "true SOH, never the estimate"),
         ("Reward r", "Eq. (14) on true ΔSOH"), ("Constraint checks", "SOC 0.2–0.9, SOH ≥ 0.8")]
    for i, (t_, b_) in enumerate(b):
        x = 0.55 + i * 3.12
        label_box(s, x, 3.18, 2.85, 0.72, t_, b_, fill=LIGHT, tsize=13, bsize=10)
        if i < 2:
            arrow(s, x + 2.85, 3.54, x + 3.12, 3.54)
    xs, xe = 3.67 + 1.425, 9.91 + 1.425
    arrow(s, xs, 3.9, xs, 4.08, head=False)
    arrow(s, xs, 4.08, xe, 4.08, head=False)
    arrow(s, xe, 4.08, xe, 3.9)
    fig_cap(s, 0.55, 4.14, 12.2, "Interface architecture. Rule: the estimate may change what the controller sees, never "
                                 "how the episode is scored.")
    d = [["Aspect", "Before the fix", "After the fix"],
         ["Reward and constraints use", "estimated SOH", "true SOH"],
         ["UDDS reward, BMS estimate vs true", f"+{LEAK_PRE:.2f} %", f"+{LEAK_POST:.3f} %"],
         ["−20 pp stress episode", "ended at step 1", "all 1 369 steps"],
         ["Episodes run", "UDDS only", f"6 scenarios × 3 cycles = {t3['episodes']}"]]
    table(s, 0.55, 4.55, 7.0, d, [2.9, 1.8, 2.3], size=11.5, rowh=0.33,
          colors={(i, 1): RED for i in range(1, 5)} | {(i, 2): TEAL for i in range(1, 5)})
    tab_cap(s, 0.55, 6.25, 7.0, "Effect of routing reward and constraints through _true_health().")
    bars(s, 7.8, 4.5, 4.98, 1.75, ["After fix", "Before fix"], [("Reward change (%)", [LEAK_POST, LEAK_PRE], NAVY)],
         "UDDS reward change (%)", "0.0", lab="0.000", lo=0, hi=2.4, unit=1, horizontal=True, legend=False, gap=60,
         point_colors=[TEAL, RED], size=9)
    fig_cap(s, 7.8, 6.28, 4.98, f"The estimate is constant, so scoring on it hid battery ageing: a spurious effect "
                                f"≈ {LEAK_PRE / LEAK_POST:.0f}× the real one.")
    notes(s, "Classes in ems_yash/hev-rl-project/src/bms_interface and src/environment. The −20 pp case ended at step 1 "
             "because the constraint check read 0.75 < 0.8. Pre-fix values are from the run before commit ba9cd34.")


@slide_def("TASK 2 / SOH TRACE", "Task 2 — the SOH trace the EMS reads")
def s_trace(s):
    TRACE_GAP = (tr["first_predicted"] - 1) * 100
    EST_ERR = vs[("UDDS", "BMS_EST_SOH")]["soh_error_pp"]
    d = np.load(EMS / "data" / "bms_soh_trace.npz", allow_pickle=True)
    n = np.arange(len(d["soh_true"]))
    xy(s, 0.55, 1.8, 7.7, 4.4, [
        {"name": "Measured SOH", "xs": n, "ys": d["soh_true"], "color": BLACK, "width": 1.75},
        {"name": "Hybrid estimate (trace)", "xs": n, "ys": d["soh_predicted"], "color": SKY, "width": 1.75},
        {"name": "value read by every episode", "xs": [0], "ys": [float(d["soh_predicted"][0])], "color": RED,
         "line": False, "marker": XL_MARKER_STYLE.CIRCLE, "msize": 9}],
        "SOH trace, cells concatenated B0005 → B0006 → B0007 → B0018", "Trace sample (one per 20-cycle window)",
        "SOH", "0", "0.0", 0, 560, 100, 0.5, 1.05, 0.1, size=10)
    fig_cap(s, 0.55, 6.25, 7.7, "Trace given to the EMS. Samples are 72 000 s apart; a drive cycle lasts ≤ 1 800 s.")
    data = [["Property", "Value"], ["Samples / spacing", f"{tr['samples']} / 72 000 s (20 h)"],
            ["First value vs true", f"{tr['first_predicted']:.4f} vs {tr['first_true']:.4f}"],
            ["MAE / RMSE / max", f"{tr['mae']:.3f} / {tr['rmse']:.3f} / {tr['max_abs_err']:.3f}"],
            ["Bias by cell (pp)", " / ".join(pp(tr["bias_per_cell"][c]) for c in CELLS)],
            ["In training split", f"{tr['fraction_in_training_split'] * 100:.0f} % of samples"]]
    table(s, 8.5, 1.8, 4.28, data, [1.8, 2.48], size=12, rowh=0.5)
    tab_cap(s, 8.5, 4.85, 4.28, "Trace statistics.")
    text(s, 8.5, 5.3, 4.28, 1.2, f"Each episode therefore sees one constant value, {tr['first_predicted']:.4f}: "
                                 f"{neg(f'{TRACE_GAP:.2f}')} pp below the plant's starting SOH of 1.0, "
                                 f"{neg(f'{EST_ERR:.2f}')} pp averaged over an episode.",
         size=13, color=NAVY, after=0)
    notes(s, "The trace comes from a hybrid checkpoint trained on a random split of all four cells, so it is in-sample.")


@slide_def("TASK 3 / SETUP", "Task 3 — drive cycles and simulation setup")
def s_cycles(s):
    for i, (k, lab_) in enumerate(CYC):
        df = DRIVE[k]
        x = 0.55 + i * 4.14
        xy(s, x, 1.78, 3.95, 2.05, [{"name": lab_, "xs": df["time_s"], "ys": df["velocity_kmh"], "color": CYC_COL[k],
                                     "width": 1.25}], lab_, "Time (s)", "km/h", "0", "0", 0, None, None, 0, 140, 35,
           legend=False, size=8)
    fig_cap(s, 0.55, 3.86, 12.2, "Speed profiles at 1 Hz: urban (UDDS), highway (HWFET) and WLTC class 3b.")
    d = [["Cycle", "Duration (s)", "Distance (km)", "Max (km/h)", "Mean (km/h)", "Stopped (%)", "Energy (kWh)", "Wh/km"]]
    for k, lab_ in CYC:
        dur, dist, vmax, vmean, idle = cycle_stats(DRIVE[k])
        assert abs(dist - base[k]["distance_km"]) < 0.02, (k, dist)
        d.append([lab_, f"{dur:.0f}", f"{dist:.2f}", f"{vmax:.1f}", f"{vmean:.1f}", f"{idle:.1f}",
                  f"{base[k]['energy_kwh']:.3f}", f"{base[k]['wh_per_km']:.1f}"])
    table(s, 0.55, 4.25, 7.35, d, [0.95, 0.95, 0.95, 0.85, 0.9, 0.9, 0.95, 0.9], size=11, rowh=0.36)
    tab_cap(s, 0.55, 5.72, 7.35, "Cycle statistics and the true-SOH baseline energy use.")
    obs = ", ".join(f"{SOH_OBS[sc]:.4f}" for sc in SCN)
    text(s, 0.55, 6.1, 7.35, 0.6, [[("SOH seen by the policy: ", {"bold": True, "color": NAVY}),
                                    (f"{obs} (BMS estimate, then −1, −3, −5, −20 pp); the true SOH starts at 1.0. SOH error = episode mean of "
                                     "SOH_obs − true SOH.", {})]],
         size=11, after=0)
    d2 = [["Condition", "Value"], ["Initial SOC", "0.60"], ["Initial true SOH", "1.0 (battery and motors)"],
          ["Policy", "σ_tor = 0.5 + 0.1 (1 − SOH_obs)"], ["Scenarios", "true SOH + 5 estimate scenarios"],
          ["Scored on", "true SOH (reward, constraints)"], ["Episodes", f"6 × 3 = {t3['episodes']}"]]
    table(s, 8.15, 4.25, 4.63, d2, [1.55, 3.08], size=11, rowh=0.3)
    tab_cap(s, 8.15, 6.4, 4.63, "Simulation conditions, identical for every scenario.")
    notes(s, "Cycle statistics computed from ems_yash/hev-rl-project/data/raw/*_raw.csv; distances match the "
             "simulator's. Source of the experiment: run_task3_fixed.py.")


def ts(cycle, scen):
    return TS[(TS["cycle"] == cycle) & (TS["scenario"] == scen)].reset_index(drop=True)


@slide_def("TASK 3 / RESULTS", "Task 3 — battery power, SOC and the energy gap over time")
def s_timeseries(s):
    a = ts("UDDS", "TRUE_SOH")
    xy(s, 0.55, 1.78, 6.0, 2.15, [{"name": "battery power", "xs": a["t_s"], "ys": a["battery_power_kw"], "color": NAVY,
                                   "width": 1.0}], "UDDS battery power, true SOH (discharge < 0)", None, "kW", "0", "0",
       0, 1400, 200, -40, 30, 20, legend=False, size=8)
    fig_cap(s, 0.55, 3.95, 6.0, "Battery power over the UDDS cycle.")
    edges = [-60, -30, -20, -10, -0.5, 0.5, 10, 20, 60]
    cats = ["< −30", "−30…−20", "−20…−10", "−10…0", "≈ 0", "0…10", "10…20", "> 20"]
    ser = []
    for k, lab_ in CYC:
        p_ = ts(k, "TRUE_SOH")["battery_power_kw"].to_numpy()
        h, _ = np.histogram(np.clip(p_, -59, 59), bins=edges)
        ser.append((lab_, 100 * h / len(p_), CYC_COL[k]))
    bars(s, 6.78, 1.78, 6.0, 2.15, cats, ser, "Time share by battery power (kW)", "0", lo=0, gap=40,
         ytitle="% of time", size=8)
    fig_cap(s, 6.78, 3.95, 6.0, "Battery-power distribution per cycle, true-SOH runs.")
    ser = [{"name": lab_, "xs": ts(k, "TRUE_SOH")["t_s"], "ys": ts(k, "TRUE_SOH")["soc"], "color": CYC_COL[k],
            "width": 1.75} for k, lab_ in CYC]
    xy(s, 0.55, 4.32, 6.0, 2.2, ser, "SOC, true-SOH runs", "Time (s)", "SOC", "0", "0.00", 0, 1800, 300, 0.4, 0.62,
       0.05, size=8)
    fig_cap(s, 0.55, 6.55, 6.0, "SOC from 0.60; scenario curves overlap at this scale.")
    ser2 = []
    for k, lab_ in CYC:
        a = ts(k, "TRUE_SOH")
        for scen, dash in (("NEGATIVE_BIAS_20PP", None), ("BMS_EST_SOH", MSO_LINE.DASH)):
            b = ts(k, scen)
            ser2.append({"name": f"{lab_}, {SCN_LAB[scen]}", "xs": a["t_s"][::2], "ys": ((a["soc"] - b["soc"]) * QV)[::2],
                         "color": CYC_COL[k], "width": 1.5, "dash": dash})
    xy(s, 6.78, 4.32, 6.0, 2.2, ser2, "Cumulative energy difference vs true SOH", "Time (s)", "ΔE (Wh)", "0",
       '0.0;"−"0.0', 0, 1800, 300, size=7)
    fig_cap(s, 6.78, 6.55, 6.0, "ΔE(t) = (SOC_true − SOC_scenario) · Q · V; solid −20 pp, dashed BMS estimate.")
    dp = (ts("UDDS", "NEGATIVE_BIAS_20PP")["battery_power_kw"] - ts("UDDS", "TRUE_SOH")["battery_power_kw"]).abs().max()
    notes(s, f"Logs from log_task3_timeseries.py (9 re-run episodes). Largest instantaneous power difference between "
             f"−20 pp and true SOH on UDDS: {dp:.3f} kW. Negative ΔE: the scenario has used less energy so far.")


@slide_def("TASK 3 / RESULTS", "Task 3 — energy barely moves")
def s_t3_energy(s):
    ser = []
    for (k, lab_), mk in zip(CYC, MARKS):
        ser.append({"name": lab_, "xs": [0.0] + [vs[(k, sc)]["soh_error_pp"] for sc in SCN],
                    "ys": [0.0] + [vs[(k, sc)]["energy_wh"] for sc in SCN], "color": CYC_COL[k], "marker": mk, "width": 2})
    xy(s, 0.55, 1.8, 4.2, 4.3, ser, "Energy change vs true SOH (Wh)", "SOH error seen by the policy (pp)",
       "ΔEnergy (Wh)", '0;"−"0', '0.0;"−"0.0', -25, 0, 5, size=9)
    fig_cap(s, 0.55, 6.15, 4.2, "Energy change against the SOH error the policy sees.")
    cats = [SCN_LAB[sc] for sc in SCN]
    bars(s, 4.92, 1.8, 4.2, 4.3, cats, [(lab_, [vs[(k, sc)]["energy_pct"] for sc in SCN], CYC_COL[k]) for k, lab_ in CYC],
         "Energy change vs true SOH (%)", '0.00;"−"0.00', lo=-0.2, hi=0, unit=0.05, gap=50, size=9)
    fig_cap(s, 4.92, 6.15, 4.2, "Per scenario and cycle; the urban cycles respond most.")
    d = [["Cycle", "ΔE −4.65 pp", "ΔE −24.65 pp", "Wh / pp"]]
    for k, lab_ in CYC:
        a, b = vs[(k, "BMS_EST_SOH")], vs[(k, "NEGATIVE_BIAS_20PP")]
        d.append([lab_, neg(f"{a['energy_wh']:.2f} Wh"), neg(f"{b['energy_wh']:.2f} Wh"), f(t3["energy_slope_wh_per_pp"][k])])
    table(s, 9.29, 1.8, 3.49, d, [0.85, 0.9, 0.94, 0.8], size=10.5, rowh=0.5)
    tab_cap(s, 9.29, 3.85, 3.49, "Energy change vs the true-SOH run.")
    stat(s, 9.29, 4.35, 3.49, 1.75, f"{t3['max_abs_energy_wh']:.2f} Wh",
         f"largest change: {t3['max_abs_energy_pct']:.2f} % of a {base['UDDS']['energy_kwh']:.2f} kWh UDDS trip", TEAL,
         26)
    notes(s, "Energy = ΔSOC × 72 Ah × 255.5 V. Under-estimating SOH lowers energy slightly in this simulator.")


@slide_def("TASK 3 / RESULTS", "Task 3 — torque split moves as designed; reward does not")
def s_t3_sigma(s):
    def ser_for(key):
        return [{"name": lab_, "xs": [0.0] + [vs[(k, sc)]["soh_error_pp"] for sc in SCN],
                 "ys": [0.0] + [vs[(k, sc)][key] for sc in SCN], "color": CYC_COL[k], "marker": mk, "width": 2}
                for (k, lab_), mk in zip(CYC, MARKS)]
    w = 3.98
    xy(s, 0.55, 1.8, w, 3.75, ser_for("sigma_shift"), "Torque-split shift Δσ_tor", "SOH error (pp)", "Δσ_tor",
       '0;"−"0', "0.000", -25, 0, 5, size=9)
    fig_cap(s, 0.55, 5.6, w, "Δσ_tor = 0.1 × |error| on every cycle (lines overlap).")
    sc_all = ["TRUE_SOH"] + SCN
    sig = {sc: float(ALLC[(ALLC.cycle == "UDDS") & (ALLC.scenario == sc)]["mean_sigma_tor"].iloc[0]) for sc in sc_all}
    bars(s, 0.55 + w + 0.145, 1.8, w, 3.75, [SCN_LAB[sc] for sc in sc_all],
         [("Motor 1", [100 * sig[sc] for sc in sc_all], NAVY), ("Motor 2", [100 * (1 - sig[sc]) for sc in sc_all], SKY)],
         "Share of wheel torque, UDDS (%)", "0", lab="0.0", lo=0, hi=100, unit=25, horizontal=True, stacked=True,
         gap=45, size=9)
    fig_cap(s, 0.55 + w + 0.145, 5.6, w, f"Mean split: motor 1 rises from {100 * sig['TRUE_SOH']:.1f} % to "
                                         f"{100 * sig['NEGATIVE_BIAS_20PP']:.1f} % at −24.65 pp.")
    xy(s, 0.55 + 2 * (w + 0.145), 1.8, w, 3.75, ser_for("reward_pct"), "Reward change vs true SOH", "SOH error (pp)",
       "ΔReward (%)", '0;"−"0', "0.000", -25, 0, 5, size=9)
    fig_cap(s, 0.55 + 2 * (w + 0.145), 5.6, w, "Reward change, computed on true SOH.")
    chips = [(f"{t3['sigma_slope']:.3f}", "Δσ per unit SOH error"), (f"+{t3['max_abs_reward_pct']:.3f} %", "largest reward change"),
             (sci(t3["max_final_true_soh_spread_within_cycle"]), "true-SOH spread across scenarios"),
             ("0", "constraint violations")]
    for i, (big, small) in enumerate(chips):
        x = 0.55 + i * 3.1
        box(s, x, 6.1, 2.93, 0.62)
        text(s, x + 0.12, 6.14, 1.35, 0.55, big, size=18, color=TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE, after=0)
        text(s, x + 1.45, 6.14, 1.42, 0.55, small, size=11, anchor=MSO_ANCHOR.MIDDLE, after=0)
    notes(s, "σ follows the policy gain by construction. The tiny true-SOH spread is the physical effect of a "
             "different torque split, not leakage. Torque shares from mean_sigma_tor in TASK3_ALL_CYCLES_RESULTS.csv.")


@slide_def("TASK 3 / RESULTS", "Task 3 — results summary")
def s_t3_table(s):
    d = [["Scenario", "SOH seen", "SOH error", "Δσ_tor", "UDDS ΔE (Wh)", "HWFET ΔE (Wh)", "WLTC ΔE (Wh)", "UDDS Wh/km",
          "Max Δreward (%)"]]
    d.append(["True SOH", "1.0000", "0", "0", "0", "0", "0", f"{base['UDDS']['wh_per_km']:.2f}", "0"])
    for sc in SCN:
        r = vs[("UDDS", sc)]
        whkm = float(ALLC[(ALLC.cycle == "UDDS") & (ALLC.scenario == sc)]["energy_wh_per_km"].iloc[0])
        d.append([SCN_LAB[sc], f"{SOH_OBS[sc]:.4f}", neg(f"{r['soh_error_pp']:.2f} pp"), f"{r['sigma_shift']:.4f}",
                  neg(f"{vs[('UDDS', sc)]['energy_wh']:.2f}"), neg(f"{vs[('HWFET', sc)]['energy_wh']:.2f}"),
                  neg(f"{vs[('WLTC_Class3b', sc)]['energy_wh']:.2f}"), f"{whkm:.2f}",
                  f"+{max(vs[(k, sc)]['reward_pct'] for k, _ in CYC):.3f}"])
    table(s, 0.55, 1.8, 12.23, d, [1.55, 1.15, 1.25, 1.1, 1.35, 1.4, 1.35, 1.4, 1.68], size=12.5, rowh=0.5,
          highlight={7: MINT})
    tab_cap(s, 0.55, 5.4, 12.2, f"All {t3['episodes']} episodes against the true-SOH run on the same cycle "
                                f"({t3['episodes_completed']} / {t3['episodes']} completed). SOH error is the episode mean of SOH_obs − true SOH.")
    shift = 100 * vs[("UDDS", "NEGATIVE_BIAS_20PP")]["sigma_shift"]
    banner(s, 5.95, f"A −24.65 pp error moves motor 1's torque share by {shift:.1f} points but changes energy by at most "
                    f"{t3['max_abs_energy_pct']:.2f} % and reward by {t3['max_abs_reward_pct']:.3f} %.", h=0.5, size=15)
    notes(s, "Source: TASK3_COMPARISON_VS_TRUE.csv via verified_numbers.json.")


@slide_def("VERIFICATION", "Verification and alignment with the base papers")
def s_verify(s):
    d = [["Check", "Result"], ["Numbers rebuilt from raw files", "Deterministic; match the committed CSVs"],
         ["Task 3 experiment re-run", "18 rows reproduce (≤ 0.2 Wh)"],
         ["Time-series re-run (this deck)", f"9 episodes match (≤ {TS_MAX_DIFF_WH:.1f} Wh)"],
         ["validate_task3.py", "5 / 5 pass"], ["Test suite", "25 pass · 4 import errors · 2 stale"],
         ["Document checker (14 docs)", "17 facts, 15 rows: pass"]]
    table(s, 0.55, 1.8, 6.0, d, [2.8, 3.2], size=12, rowh=0.5, colors={(5, 1): ORANGE}, center=False)
    tab_cap(s, 0.55, 5.4, 6.0, "Verification of the results (9 Dec 2026).")
    d2 = [["Element", "Base paper", "This project"], ["Vehicle, ageing, reward [2]", "as published", "same"],
          ["Battery model [2], [3]", "128 kWh in [2]", "72 Ah × 255.5 V [3]"], ["EMS agent [2]", "DDPG–GRU–SA", "rule policy (gap)"],
          ["Features, model [1]", "as published", "same"], ["Evaluation [1]", "within-cell split", "leave-one-battery-out"]]
    table(s, 6.78, 1.8, 6.0, d2, [2.35, 1.7, 1.95], size=12, rowh=0.5, colors={(2, 2): ORANGE, (3, 2): ORANGE}, center=False)
    tab_cap(s, 6.78, 4.9, 6.0, "Alignment with the base papers.")
    banner(s, 6.0, "Every number in this deck traces to a raw result file in the project repository [8].", h=0.5)
    notes(s, "Details: results/final_defense_package/VERIFICATION_REPORT.md.")


@slide_def("CONCLUSION", "Conclusion")
def s_concl(s):
    d = [["Model (LOBO)", "MAE, 3 cells", "R², 3 cells", "MAE, B0006", "Parameters"],
         ["Ridge + PCA", f(ov["ridge"]["mae_excl_b0006"]), f(ov["ridge"]["r2_excl_b0006"], 2), f(pc["B0006"]["ridge"]["mae"], 2), "—"],
         ["LSTM", f(ov["lstm"]["mae_excl_b0006"]), f(ov["lstm"]["r2_excl_b0006"], 2), f(pc["B0006"]["lstm"]["mae"]), "167 105"],
         ["CNN-LSTM", f(ov["cnn_lstm"]["mae_excl_b0006"]), f(ov["cnn_lstm"]["r2_excl_b0006"], 2), f(pc["B0006"]["cnn_lstm"]["mae"]), "46 401"],
         ["b3 hybrid [1]", f(hyb_mae_x6), f(np.mean([hyb[c]["r2"] for c in CELLS if c != "B0006"]), 2), f(hyb["B0006"]["mae"]), "150 465"]]
    table(s, 0.55, 1.8, 6.6, d, [1.7, 1.25, 1.15, 1.2, 1.3], size=12, rowh=0.46, highlight={3: MINT})
    tab_cap(s, 0.55, 4.15, 6.6, "SOH estimation summary (best row shaded).")
    items = [("Unseen-cell SOH", f"CNN-LSTM: MAE {ov['cnn_lstm']['mae_excl_b0006']:.3f} on three cells with 46 k parameters, "
                                 f"{RED_MAE:.0f} % below the b3 hybrid, which gives R² < 0 on every cell."),
             ("Unsafe failure", f"On B0006, below the training range, LSTM and CNN-LSTM over-estimate SOH by "
                                f"{B6_BIAS[0].lstrip('+')}–{B6_BIAS[1].lstrip('+')} pp on average."),
             ("Interface", f"Scoring on the estimate created a +{LEAK_PRE:.2f} % effect; on true SOH it is "
                           f"+{LEAK_POST:.3f} %."),
             ("Sensitivity", f"Up to −24.65 pp: energy ≤ {t3['max_abs_energy_pct']:.2f} %, reward ≤ "
                             f"{t3['max_abs_reward_pct']:.3f} %; σ_tor follows the policy gain.")]
    for i, (t_, b_) in enumerate(items):
        y = 1.8 + i * 1.08
        box(s, 7.4, y, 5.38, 0.98)
        text(s, 7.55, y + 0.08, 0.5, 0.5, f"{i + 1:02d}", size=20, color=TEAL, bold=True, after=0)
        text(s, 8.15, y + 0.08, 4.5, 0.3, t_, size=14, color=NAVY, bold=True, after=0)
        text(s, 8.15, y + 0.4, 4.55, 0.6, b_, size=11, after=0)
    box(s, 0.55, 4.6, 6.6, 1.2, fill=PALE, line=None)
    text(s, 0.75, 4.7, 6.2, 1.05, ["A smaller CNN-LSTM beats the base-paper model on unseen cells.",
                                   "The interface fix removed a spurious result; the corrected EMS is robust to "
                                   "under-estimated SOH."], size=13, bullets=True, after=4)
    banner(s, 6.2, "With a correct interface, SOH error changes what this EMS does, but barely changes the outcome of a "
                   "drive cycle.", h=0.5, size=15)
    notes(s, "The realistic over-estimate case (B0006, +12 pp) has not yet been fed to the EMS.")


@slide_def("CONCLUSION / FUTURE WORK", "Limitations and future work")
def s_future(s):
    box(s, 0.55, 1.8, 5.9, 4.75)
    text(s, 0.78, 1.92, 5.5, 0.4, "Limitations", size=18, color=NAVY, bold=True, after=0)
    text(s, 0.78, 2.45, 5.5, 4.0, ["EMS trace is in-sample and constant within an episode.",
                                   "Only under-estimates tested; the Task 1 failure is an over-estimate.",
                                   "Rule policy with gain 0.1; DDPG–GRU–SA not trained.",
                                   "Four cells of one chemistry, 2 seeds, one run missing.",
                                   "Pack 18.4 kWh from [3], not the 128 kWh quoted in [2].",
                                   "4 tests fail to import; 2 tests expect pre-fix behaviour."],
         size=14, bullets=True, after=8)
    box(s, 6.88, 1.8, 5.9, 4.75)
    text(s, 7.1, 1.92, 5.5, 0.4, "Future work, in order", size=18, color=NAVY, bold=True, after=0)
    fw = ["Rebuild the trace from held-out LOBO predictions.", "Add over-estimates (+5, +12, +20 pp), delays and dropped updates.",
          "Train DDPG–GRU–SA [2] and repeat Task 3 with it.", "Run multi-cycle episodes to see lifetime effects.",
          "More cells and chemistries; cell-grouped validation; more seeds."]
    for i, t_ in enumerate(fw):
        y = 2.45 + i * 0.78
        text(s, 7.1, y, 0.55, 0.5, f"{i + 1:02d}", size=18, color=TEAL, bold=True, after=0)
        text(s, 7.68, y + 0.03, 4.95, 0.7, t_, size=14, color=NAVY, after=0)
    notes(s, "Step 1 unblocks step 2: an out-of-sample trace provides the realistic over-estimate.")


@slide_def("REFERENCES", "References")
def s_refs(s):
    refs = [
        "[1] T. Rahman, N. Deb, M. Moniruzzaman, H. A. Mengash, N. Md Jizat, A. A. M. Rahman and S. S. Al-Bawri, “Deep learning-based "
        "battery health prediction for enhancing electric vehicle performance,” Scientific Reports, vol. 16, Art. no. 9871, 2026, "
        "doi: 10.1038/s41598-026-39911-8.",
        "[2] C. Wu, J. Peng, H. He, J. Ruan, J. Chen and C. Ma, “Health-awareness energy management strategy for battery electric "
        "vehicles based on self-attention deep reinforcement learning,” J. Power Sources, vol. 623, Art. no. 235463, 2024, "
        "doi: 10.1016/j.jpowsour.2024.235463.",
        "[3] C. Wu, J. Peng, J. Chen, H. He, D. Pi, Z. Wang and C. Ma, “Battery health-considered energy management strategy for a "
        "dual-motor two-speed battery electric vehicle based on a hybrid soft actor-critic algorithm with memory function,” "
        "Applied Energy, vol. 376, Art. no. 124306, 2024, doi: 10.1016/j.apenergy.2024.124306.",
        "[4] B. Saha and K. Goebel, “Battery data set,” NASA Ames Prognostics Data Repository, NASA Ames Research Center, 2007.",
        "[5] T. P. Lillicrap et al., “Continuous control with deep reinforcement learning,” in Proc. ICLR, 2016.",
        "[6] S. Hochreiter and J. Schmidhuber, “Long short-term memory,” Neural Computation, vol. 9, no. 8, pp. 1735–1780, 1997.",
        "[7] A. Savitzky and M. J. E. Golay, “Smoothing and differentiation of data by simplified least squares procedures,” "
        "Analytical Chemistry, vol. 36, no. 8, pp. 1627–1639, 1964.",
        "[8] Project repository, https://github.com/SMOKESCRE3N/btp1.",
    ]
    text(s, 0.55, 1.85, 12.23, 4.7, refs, size=13, after=7)
    notes(s, "[3] verified by DOI lookup.")


@slide_def("THANK YOU", None)
def s_thanks(s):
    big_title(s, 0.55, 2.2, 8, 1.2, ["Thank you."], 54)
    text(s, 0.58, 3.45, 8, 1.0, ["From imperfect health estimates", "to measured control consequences."], size=24,
         color=NAVY, after=2)
    text(s, 0.58, 4.8, 6, 0.4, "QUESTIONS & DISCUSSION", size=14, color=TEAL, bold=True, after=0)
    for i, (n, r_) in enumerate(TEAM):
        text(s, 0.58 + i * 3.05, 5.4, 2.9, 0.7, [[(n, {"bold": True, "color": NAVY})], [(r_, {"size": 12})]], size=14,
             after=2)
    s.shapes.add_picture(str(LOGO), Inches(9.6), Inches(2.0), Inches(2.9), Inches(2.53))
    footer_free(s)
    notes(s, "Backup material: results/final_defense_package.")


# ----------------------------------------------------------------- consistency checks on the source data
_e_ts = {(c, sc): (0.6 - g["soc"].iloc[-1]) * QV for (c, sc), g in TS.groupby(["cycle", "scenario"])}
TS_MAX_DIFF_WH = max(abs(e - 1000 * float(ALLC[(ALLC.cycle == c) & (ALLC.scenario == sc)]["energy_kwh"].iloc[0]))
                     for (c, sc), e in _e_ts.items())
assert len(_e_ts) == 9 and TS_MAX_DIFF_WH <= 0.2, TS_MAX_DIFF_WH
assert abs(RED_MAE - 77) < 1 and abs(RED_PAR - 69) < 1

# ----------------------------------------------------------------- build
TOTAL = len(SLIDES)
for i, (fn, section, title) in enumerate(SLIDES, 1):
    sl = prs.slides.add_slide(LAYOUT)
    if title is None:
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = WHITE
    else:
        chrome(sl, i, TOTAL, section, title)
    fn(sl)

prs.core_properties.title = "AI-Enabled BMS–EMS Interface — End-Term Review (Group 19)"
prs.core_properties.author = "Group 19, NSUT"
prs.save(OUT)
print("wrote", OUT, "slides:", TOTAL, "figures:", COUNT["fig"], "tables:", COUNT["tab"])
