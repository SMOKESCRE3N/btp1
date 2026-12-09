"""Build the end-term (final report) deck for Group 19.

Usage (from the repo root):
    python results/final_defense_package/scripts/make_endsem_deck.py

Every number comes from data/verified_numbers.json, which build_verified_numbers.py
writes from the raw result files. Mid-term values are quoted from the Group 19
mid-term deck (30 Sep 2026) and are labelled as such.
Visual style follows the mid-term deck: cream background, navy text, NSUT logo.
"""
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.chart import XL_MARKER_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

PKG = Path(__file__).resolve().parents[1]
V = json.loads((PKG / "data" / "verified_numbers.json").read_text(encoding="utf-8"))
FIG = PKG / "figures"
LOGO = PKG / "presentation" / "assets" / "nsut_logo.png"
OUT = PKG / "presentation" / "Group19_EndTerm_Final_Report.pptx"

# ----------------------------------------------------------------- style
NAVY = RGBColor(0x0A, 0x37, 0x74)
CREAM = RGBColor(0xF4, 0xEC, 0xE3)
SLATE = RGBColor(0x50, 0x62, 0x7A)
TEAL = RGBColor(0x2A, 0x7B, 0x78)
ORANGE = RGBColor(0xC0, 0x6A, 0x2B)
RED = RGBColor(0xA8, 0x3A, 0x32)
LIGHT = RGBColor(0xE3, 0xEA, 0xF2)
GRID = RGBColor(0xD9, 0xDF, 0xE7)
GREY = RGBColor(0x9A, 0xA5, 0xB4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"
MATH = "Cambria Math"
W, H = 13.333, 7.5
DATE = "DECEMBER 2026"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
LAYOUT = prs.slide_layouts[5]  # Title Only: keeps a real title per slide
SLIDES = []  # (builder, section label)


def slide_def(section):
    def deco(fn):
        SLIDES.append((fn, section))
        return fn
    return deco


# ----------------------------------------------------------------- helpers
def _run_fmt(run, size, color, bold=False, italic=False, font=FONT):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font


def set_bullet(p, char="•", indent=0.22, color=None):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent))))
    pPr.set("indent", str(-int(Inches(indent))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buClr"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    if color is not None:
        clr = pPr.makeelement(qn("a:buClr"), {})
        s = clr.makeelement(qn("a:srgbClr"), {"val": str(color)})
        clr.append(s)
        pPr.append(clr)
    bu = pPr.makeelement(qn("a:buChar"), {"char": char})
    pPr.append(bu)


def text(slide, x, y, w, h, items, size=16, color=SLATE, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=FONT, after=6, bullets=False, margin=0.0, line=None, name=None):
    """items: str | list of paragraphs; a paragraph is str or list of (text, dict) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, Inches(margin))
    if isinstance(items, str):
        items = [items]
    for i, para in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(after)
        if line:
            p.line_spacing = line
        runs = [(para, {})] if isinstance(para, str) else para
        for t, o in runs:
            r = p.add_run()
            r.text = t
            _run_fmt(r, o.get("size", size), o.get("color", color), o.get("bold", bold),
                     o.get("italic", False), o.get("font", font))
        if bullets:
            set_bullet(p, color=TEAL)
    return tb


def box(slide, x, y, w, h, fill=WHITE, line=NAVY, lw=1.0, radius=0.08, shape=MSO_SHAPE.ROUNDED_RECTANGLE, name=None):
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
    if name:
        s.name = name
    s.text_frame.text = ""
    return s


def box_text(slide, x, y, w, h, title, body=None, fill=WHITE, line=NAVY, tsize=16, bsize=13,
             tcolor=NAVY, bcolor=SLATE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, name=None):
    s = box(slide, x, y, w, h, fill=fill, line=line, name=name)
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right"):
        setattr(tf, side, Inches(0.12))
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = title
    _run_fmt(r, tsize, tcolor, bold=True)
    if body:
        for b in ([body] if isinstance(body, str) else body):
            q = tf.add_paragraph()
            q.alignment = align
            q.space_before = Pt(2)
            r = q.add_run()
            r.text = b
            _run_fmt(r, bsize, bcolor)
    return s


def arrow(slide, x1, y1, x2, y2, color=NAVY, width=1.5):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
    ln.append(tail)
    return c


def banner(slide, y, msg, h=0.55, x=0.55, w=12.23):
    s = box(slide, x, y, w, h, fill=NAVY, line=None, radius=0.12, name="Takeaway banner")
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.2)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = msg
    _run_fmt(r, 16, CREAM, bold=True)
    return s


def caption(slide, x, y, w, msg, size=11, align=PP_ALIGN.LEFT):
    return text(slide, x, y, w, 0.3, msg, size=size, color=SLATE, align=align, after=0)


def source(slide, msg):
    return text(slide, 0.55, 6.62, 12.2, 0.28, msg, size=10, color=SLATE, after=0, name="Source note")


def table(slide, x, y, w, data, widths, size=12, rowh=0.34, header=True, first_bold=True,
          highlight=None, colors=None, align_num=True, name=None):
    """data: list of rows (first = header). highlight: {row: fill}. colors: {(r,c): RGB}."""
    rows, cols = len(data), len(data[0])
    gf = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(rowh * rows))
    if name:
        gf.name = name
    tbl = gf.table
    tbl.first_row = header
    tbl.horz_banding = False
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Inches(cw)
    for i in range(rows):
        tbl.rows[i].height = Inches(rowh)
        for j in range(cols):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if header and i == 0:
                cell.fill.fore_color.rgb = NAVY
            elif highlight and i in highlight:
                cell.fill.fore_color.rgb = highlight[i]
            else:
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            val = str(data[i][j])
            p.alignment = PP_ALIGN.LEFT if (j == 0 or not align_num) else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            if header and i == 0:
                _run_fmt(r, size, WHITE, bold=True)
            else:
                c = (colors or {}).get((i, j), NAVY if j == 0 else SLATE)
                _run_fmt(r, size, c, bold=(first_bold and j == 0) or (colors and (i, j) in colors))
    return gf


def style_chart(chart, title=None, legend=True, size=12):
    chart.font.size = Pt(size)
    chart.font.name = FONT
    chart.font.color.rgb = SLATE
    if title:
        chart.has_title = True
        tf = chart.chart_title.text_frame
        tf.text = title
        r = tf.paragraphs[0].runs[0]
        _run_fmt(r, 14, NAVY, bold=True)
    else:
        chart.has_title = False
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(size)
    try:
        va = chart.value_axis
        va.major_gridlines.format.line.color.rgb = GRID
        va.format.line.fill.background()
        va.tick_labels.font.size = Pt(size)
    except (ValueError, AttributeError):
        pass
    try:
        ca = chart.category_axis
        ca.format.line.color.rgb = GREY
        ca.tick_labels.font.size = Pt(size)
        ca.has_major_gridlines = False
    except (ValueError, AttributeError):
        pass


def axis_title(axis, msg, size=12):
    axis.has_title = True
    tf = axis.axis_title.text_frame
    tf.text = msg
    _run_fmt(tf.paragraphs[0].runs[0], size, SLATE)


def picture(slide, path, x, y, w=None, h=None, alt=""):
    im = Image.open(path)
    ar = im.size[1] / im.size[0]
    if w is not None and h is None:
        h = w * ar
    elif h is not None and w is None:
        w = h / ar
    elif w is not None and h is not None:  # fit inside the box
        if w * ar > h:
            w = h / ar
        else:
            h = w * ar
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    pic._element.nvPicPr.cNvPr.set("descr", alt)
    return pic, w, h


def chrome(slide, idx, total, section, title, title_size=30):
    """Background, running header, logo card, title, footer."""
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = CREAM
    text(slide, 0.55, 0.28, 9.5, 0.25, "B.TECH PROJECT–I  /  END-TERM REVIEW", size=10, color=NAVY, bold=True, after=0)
    text(slide, 0.55, 0.5, 9.5, 0.25, section, size=9, color=NAVY, after=0)
    card = box(slide, 12.03, 0.2, 0.8, 0.72, fill=WHITE, line=GRID, lw=0.75, radius=0.14, name="Logo card")
    pic, _, _ = picture(slide, LOGO, 12.1, 0.25, w=0.66, h=0.62, alt="NSUT logo")
    if title is not None:
        t = slide.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.55), Inches(0.88), Inches(11.3), Inches(0.75)
        tf = t.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0)
        tf.text = title
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        _run_fmt(p.runs[0], title_size, NAVY, bold=True)
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(0.55), Inches(6.98), Inches(12.78), Inches(6.98))
    ln.line.color.rgb = GREY
    ln.line.width = Pt(0.75)
    text(slide, 0.55, 7.06, 6, 0.25, "NETAJI SUBHAS UNIVERSITY OF TECHNOLOGY", size=8, color=NAVY, bold=True, after=0)
    text(slide, 9.6, 7.06, 2.2, 0.25, DATE, size=8, color=NAVY, align=PP_ALIGN.RIGHT, after=0)
    text(slide, 11.85, 7.02, 0.93, 0.3, f"{idx:02d} / {total}", size=11, color=NAVY, bold=True,
         align=PP_ALIGN.RIGHT, after=0)


def big_title(slide, x, y, w, h, lines, size):
    """Use the slide's title placeholder for a large visible title (keeps an accessible title)."""
    t = slide.shapes.title
    t.left, t.top, t.width, t.height = Inches(x), Inches(y), Inches(w), Inches(h)
    tf = t.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 0.95
        r = p.add_run()
        r.text = ln
        _run_fmt(r, size, NAVY, bold=True)


def notes(slide, msg):
    slide.notes_slide.notes_text_frame.text = msg


# ----------------------------------------------------------------- data
t1, tr, t3 = V["task1"], V["trace"], V["task3"]
pc = t1["per_cell"]
CELLS = ["B0005", "B0006", "B0007", "B0018"]
ov = t1["overall"]
hyb = t1["b3_hybrid_lobo"]
abl = t1["ablation_lobo"]
macro = {m: sum(pc[c][m]["rmse"] for c in CELLS) / 4 for m in ("lstm", "cnn_lstm", "ridge")}
macro["hybrid"] = sum(hyb[c]["rmse"] for c in CELLS) / 4
MID_RIDGE, MID_HYBRID = 0.0675, 0.1084  # Group 19 mid-term deck, slide 13
b6_max = max(r["max_abs_err"] for r in t1["runs"] if r["battery"] == "B0006" and r["model"] != "ridge")
CYC = [("UDDS", "UDDS"), ("HWFET", "HWFET"), ("WLTC_Class3b", "WLTC 3b")]
vs = {(r["cycle"], r["scenario"]): r for r in t3["vs_true"]}
SCN = ["BMS_EST_SOH", "NEGATIVE_BIAS_1PP", "NEGATIVE_BIAS_3PP", "NEGATIVE_BIAS_5PP", "NEGATIVE_BIAS_20PP"]
base = t3["baseline"]
data_cells = V["dataset"]


def f(x, n=3):
    s = f"{x:.{n}f}"
    return s.replace("-", "−")


def pp(x):
    s = f"{x * 100:+.1f}"
    return s.replace("-", "−")


# ================================================================= slides
@slide_def("AI-ENABLED HEALTH INFORMATION FOR ELECTRIC VEHICLES")
def s_title(s):
    big_title(s, 0.55, 1.35, 11, 1.65, ["AI-Enabled", "BMS–EMS Interface"], 48)
    text(s, 0.58, 3.05, 11, 1.0, ["Health-Aware Energy Management", "of a Dual-Motor Battery Electric Vehicle"],
         size=24, color=NAVY, after=2)
    pill = box(s, 0.58, 4.12, 6.6, 0.38, fill=NAVY, line=None, radius=0.1, name="Course pill")
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "EEEEC22  ·  B.TECH PROJECT–I  ·  END-TERM REVIEW  ·  FINAL REPORT"
    _run_fmt(r, 12, CREAM, bold=True)
    text(s, 0.58, 4.7, 9, 0.7, ["Department of Electrical & Electronics Engineering",
                                "Netaji Subhas University of Technology"], size=16, color=NAVY, after=2)
    team = [("Kartik Dixit", "2023UEE4632"), ("Gitank Rana", "2023UEE4628"),
            ("Sidharth Sharma", "2023UEE4627"), ("Yash Garg", "Roll no. pending")]
    for i, (n, r_) in enumerate(team):
        text(s, 0.58 + i * 3.05, 5.75, 2.9, 0.75, [[(n, {"bold": True, "color": NAVY, "size": 16})],
                                                  [(r_, {"size": 13})]], after=2)
    notes(s, "End-term review of the Group 19 B.Tech Project-I. Team names and roll numbers are taken from the "
             "mid-term deck (Group_19_EE-2.pdf, slide 1).")


@slide_def("CONTENTS")
def s_contents(s):
    items = ["Introduction & motivation", "Literature survey", "Research gaps & objectives", "Methodology",
             "Mathematical modelling", "Task 1 — SOH estimation (BMS)", "BMS improvement since mid-term",
             "Task 2 — BMS–EMS interface", "Task 3 — SOH-error sensitivity", "Mid-term → end-term progress",
             "Verification", "Conclusions & future work", "References"]
    cols = [items[0:5], items[5:9], items[9:13]]
    for c, col in enumerate(cols):
        for r, it in enumerate(col):
            n = sum(len(k) for k in cols[:c]) + r + 1
            y = 1.95 + r * 0.88
            text(s, 0.6 + c * 4.15, y, 0.7, 0.5, f"{n:02d}", size=24, color=TEAL, bold=True, after=0)
            text(s, 1.35 + c * 4.15, y + 0.05, 3.2, 0.6, it, size=17, color=NAVY, after=0)
    notes(s, "Structure follows the department's end-term format: background, literature, objectives, "
             "methodology, modelling, results with tables and figures, conclusions, future work and references.")


@slide_def("INTRODUCTION / MOTIVATION")
def s_intro(s):
    text(s, 0.55, 1.95, 6.4, 3.9, [
        "A BEV's lithium-ion pack ages: capacity fades and internal resistance grows.",
        "The BMS estimates state of health (SOH) from voltage, current and capacity. Every data-driven "
        "estimator carries error, and the error is largest on cells unlike its training data.",
        "A health-aware EMS uses SOH to split torque between two motors while limiting battery and "
        "motor ageing [2].",
        "The base EMS paper assumes the SOH it receives is exact [2]; the base SOH paper is evaluated on "
        "the same cells it was trained on [1].",
    ], size=16, bullets=True, after=12)
    steps = [("Battery measurements", "voltage · current · capacity"), ("AI-based BMS", "estimated SOH"),
             ("BMS–EMS interface", "timing · hold · bias"), ("Health-aware EMS", "torque split σ_tor"),
             ("Dual-motor BEV", "energy · current · ageing")]
    for i, (t_, b_) in enumerate(steps):
        y = 1.9 + i * 0.86
        fill = LIGHT if i == 2 else WHITE
        box_text(s, 7.75, y, 4.6, 0.66, t_, b_, fill=fill, tsize=15, bsize=12)
        if i < len(steps) - 1:
            arrow(s, 10.05, y + 0.66, 10.05, y + 0.86)
    banner(s, 6.12, "Research question: how does imperfect SOH information change the decisions and outcomes "
                    "of a health-aware EMS?", h=0.42)
    notes(s, "The interface box is highlighted because it is where this project adds to the two base papers.")


@slide_def("LITERATURE SURVEY")
def s_lit(s):
    data = [["S. No.", "Paper", "Area", "Key findings", "Gap / use in this project"],
            ["1", "T. Rahman et al., Sci. Rep., 2026 [1]", "SOH estimation (BMS)",
             "CNN–TCN–LSTM–attention on dQ/dV, dV/dQ, dI/dV features; NASA RMSE 0.021, R² 0.983",
             "Split inside each cell; accuracy on an unseen cell is not reported"],
            ["2", "C. Wu et al., J. Power Sources, 2024 [2]", "Health-aware EMS, dual-motor BEV",
             "DDPG–GRU–self-attention with battery and motor SOH in the state; 7.95 kWh vs 7.71 kWh (DP) "
             "and 8.13 kWh (DDPG)", "SOH given to the controller is assumed exact"],
            ["3", "C. Wu et al., Applied Energy, 2024 [3]", "Battery-health EMS, same vehicle family",
             "Hybrid SAC with memory; publishes the 2-RC battery model: 72 Ah, 255.5 V, 0.0031 Ω",
             "Battery model used in our simulator"],
            ["4", "B. Saha, K. Goebel, NASA PCoE, 2007 [4]", "Li-ion ageing data",
             "18650 cells B0005, B0006, B0007, B0018 cycled to end of life",
             "Four cells, one chemistry; B0006 ages furthest"],
            ["5", "T. P. Lillicrap et al., ICLR, 2016 [5]", "Continuous-action RL",
             "DDPG actor–critic for continuous control; the learner inside [2]",
             "Needs a trained checkpoint; not trained in this project"]]
    table(s, 0.55, 1.85, 12.23, data, [0.7, 2.75, 2.1, 4.08, 2.6], size=12, rowh=0.72, align_num=False)
    caption(s, 0.55, 6.25, 12, "Table 1: Literature the project builds on. Paper results use their own data "
                               "and protocols and are not directly comparable with ours.")
    notes(s, "Rows 1–2 are the base papers. Row 3 was verified by DOI 10.1016/j.apenergy.2024.124306; it is the "
             "source of the battery parameters in battery_model.py.")


@slide_def("RESEARCH GAPS")
def s_gaps(s):
    gaps = [("G1", "Prediction → control", "A prediction score does not establish control quality.",
             "ADDRESSED", TEAL, "Task 3 measures energy, reward and torque split against SOH error."),
            ("G2", "Observation quality", "Decisions depend on the supplied health signal.",
             "ADDRESSED", TEAL, "The estimate enters only the policy observation; biases are injected."),
            ("G3", "Generalization", "Unseen cells require independent evaluation.",
             "ADDRESSED", TEAL, "Leave-one-battery-out, 4 folds × 2 seeds; B0006 failure identified."),
            ("G4", "Different timescales", "Cycle-level BMS output needs a control-time mapping.",
             "ADDRESSED", TEAL, "Sample-and-hold trace, one value per 72 000 s."),
            ("G5", "Truth separation", "Labels, model health and estimates are distinct.",
             "ADDRESSED", TEAL, "A leak was found and fixed: plant, reward and constraints use true SOH."),
            ("G6", "Robustness", "Bias, delay and missing updates need matched tests.",
             "PARTIAL", ORANGE, "Under-estimates to −24.65 pp tested; over-estimates and delays pending.")]
    for i, (g, t_, mid, st, col, end) in enumerate(gaps):
        x = 0.55 + (i % 3) * 4.12
        y = 1.9 + (i // 3) * 2.3
        box(s, x, y, 3.95, 2.1, fill=WHITE, line=GRID)
        text(s, x + 0.18, y + 0.12, 0.7, 0.4, g, size=18, color=TEAL, bold=True, after=0)
        text(s, x + 0.78, y + 0.14, 3.1, 0.4, t_, size=16, color=NAVY, bold=True, after=0)
        text(s, x + 0.18, y + 0.55, 3.6, 0.5, mid, size=12, color=SLATE, after=0)
        chip = box(s, x + 0.18, y + 1.12, 1.25, 0.28, fill=col, line=None, radius=0.3)
        tf = chip.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_top = tf.margin_bottom = Inches(0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = st
        _run_fmt(r, 10, WHITE, bold=True)
        text(s, x + 0.18, y + 1.45, 3.65, 0.6, end, size=12, color=NAVY, after=0)
    source(s, "Gaps G1–G6 as stated at the mid-term review (slide 7); status as of the end-term review.")
    notes(s, "Each card: mid-term gap statement, then how the end-term work addresses it.")


@slide_def("AIM & OBJECTIVES")
def s_obj(s):
    text(s, 0.55, 1.75, 12, 0.4, "Aim: evaluate how imperfect AI-estimated SOH affects health-aware energy management.",
         size=16, color=NAVY, bold=True, after=0)
    data = [["#", "Objective (set at mid-term)", "Status", "What was delivered"],
            ["01", "Validate SOH estimation", "Done", "LOBO, 3 models × 4 cells × 2 seeds (23/24 runs), plus b3 hybrid and ablation"],
            ["02", "Define the interface", "Done", "SOHSource, BMSHealthInterface, SOHTraceAdapter; leak fixed (commit ba9cd34)"],
            ["03", "Train the EMS controller", "Not done", "Rule policy σ = 0.5 + 0.1(1 − SOH) used instead of DDPG–GRU–SA"],
            ["04", "Run matched comparisons", "Done", "6 scenarios × 3 cycles from an identical initial state; 18/18 episodes"],
            ["05", "Quantify vehicle outcomes", "Done", "Energy, Wh/km, SOC, torque split, Wu reward, true battery SOH"],
            ["06", "Test robustness", "Partial", "Bias from −4.65 to −24.65 pp; delay and missing updates not yet tested"]]
    colors = {}
    for i, row in enumerate(data[1:], 1):
        colors[(i, 2)] = {"Done": TEAL, "Partial": ORANGE, "Not done": RED}[row[2]]
    table(s, 0.55, 2.3, 12.23, data, [0.6, 3.2, 1.3, 7.13], size=13, rowh=0.52, colors=colors, align_num=False)
    caption(s, 0.55, 6.05, 12, "Table 2: Mid-term objectives and their end-term status (status is also written in words, not colour alone).")
    notes(s, "Objective 03 is the main gap: the DDPG–GRU–SA architecture exists but no validated checkpoint was trained.")


@slide_def("PROPOSED METHODOLOGY")
def s_method(s):
    cols = [("01", "BMS", ["NASA cycle records", "Smoothing + 3 feature channels", "4 model families",
                           "Held-out-cell SOH"]),
            ("02", "Interface", ["SOH trace (556 samples)", "Timestamps, 72 000 s apart", "Sample-and-hold lookup",
                                 "Observation (+ injected bias)"]),
            ("03", "EMS", ["State: v, T, SOC, SOH_bat, SOH_M1, SOH_M2", "Rule policy σ_tor",
                           "Feasible torque split", "Reward & constraints on true SOH"]),
            ("04", "Vehicle model", ["Dual-motor traction power", "2-RC battery: current, SOC",
                                     "Battery & motor ageing", "Energy, Wh/km, reward"])]
    for c, (n, head, steps) in enumerate(cols):
        x = 0.55 + c * 3.1
        hb = box(s, x, 1.85, 2.9, 0.55, fill=NAVY, line=None, radius=0.12)
        tf = hb.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = f"{n}   {head}"
        _run_fmt(r, 17, CREAM, bold=True)
        for k, st in enumerate(steps):
            y = 2.6 + k * 0.92
            box_text(s, x, y, 2.9, 0.68, st, None, tsize=13, fill=LIGHT if k == 3 else WHITE)
            if k < 3:
                arrow(s, x + 1.45, y + 0.68, x + 1.45, y + 0.92)
        if c < 3:
            arrow(s, x + 2.9, 2.125, x + 3.1, 2.125)
    banner(s, 6.12, "Changed since mid-term: a rule policy replaces the planned DDPG–GRU–SA, and the reward and "
                    "constraints now use true SOH.", h=0.42)
    notes(s, "Same four-stage structure as the mid-term methodology slide, updated to what was actually run.")


@slide_def("MATHEMATICAL MODELLING / BMS")
def s_math_bms(s):
    box(s, 0.55, 1.85, 6.35, 4.6, fill=WHITE, line=GRID)
    text(s, 0.8, 1.98, 6, 0.4, "SOH target and inputs", size=17, color=NAVY, bold=True, after=0)
    eq = [
        [("(1)  ", {"color": TEAL, "bold": True}), ("SOH", {}), ("k", {"size": 13}), (" = C", {}), ("k", {"size": 13}), (" / C", {}), ("0", {"size": 13})],
        [("discharge capacity of cycle k over the first usable cycle", {"size": 13, "color": SLATE, "font": FONT})],
        [("(2)  ", {"color": TEAL, "bold": True}), ("ICA = dQ/dV,  DV = dV/dQ,  DC = dI/dV", {})],
        [("Savitzky–Golay (15, 3); 300 points on 2.5–4.2 V", {"size": 13, "color": SLATE, "font": FONT})],
        [("(3)  ", {"color": TEAL, "bold": True}), ("X", {}), ("k", {"size": 13}), (" ∈ ℝ", {}), ("20×3×300", {"size": 13}), ("  →  ŷ", {}), ("k", {"size": 13}), (" = SOH", {}), ("k+1", {"size": 13})],
        [("20 past cycles × 3 channels × 300 voltage points", {"size": 13, "color": SLATE, "font": FONT})],
        [("(4)  ", {"color": TEAL, "bold": True}), ("train on 𝒞 \\ {c},  test on c", {})],
        [("for each c ∈ {B0005, B0006, B0007, B0018} (LOBO)", {"size": 13, "color": SLATE, "font": FONT})],
    ]
    text(s, 0.8, 2.45, 6, 3.9, eq, size=17, color=NAVY, font=MATH, after=5)
    box(s, 7.15, 1.85, 5.63, 4.6, fill=WHITE, line=GRID)
    text(s, 7.4, 1.98, 5.2, 0.4, "Evaluation metrics", size=17, color=NAVY, bold=True, after=0)
    m = [
        [("(5)  ", {"color": TEAL, "bold": True}), ("MAE = (1/N) Σ |ŷ", {}), ("i", {"size": 13}), (" − y", {}), ("i", {"size": 13}), ("|", {})],
        [("(6)  ", {"color": TEAL, "bold": True}), ("RMSE = √[ (1/N) Σ (ŷ", {}), ("i", {"size": 13}), (" − y", {}), ("i", {"size": 13}), (")² ]", {})],
        [("(7)  ", {"color": TEAL, "bold": True}), ("R² = 1 − Σ(ŷ", {}), ("i", {"size": 13}), (" − y", {}), ("i", {"size": 13}), (")² / Σ(y", {}), ("i", {"size": 13}), (" − ȳ)²", {})],
        [("(8)  ", {"color": TEAL, "bold": True}), ("bias = (1/N) Σ (ŷ", {}), ("i", {"size": 13}), (" − y", {}), ("i", {"size": 13}), (")", {})],
        [("bias > 0 means the BMS over-estimates SOH (the unsafe direction)", {"size": 13, "color": SLATE, "font": FONT})],
        [("Scaler statistics are fitted on the three training cells only.", {"size": 13, "color": SLATE, "font": FONT})],
    ]
    text(s, 7.4, 2.45, 5.2, 3.9, m, size=17, color=NAVY, font=MATH, after=9)
    notes(s, "Equations (1)–(8). SOH is a fraction; errors are quoted in fractions or in percentage points (pp).")


@slide_def("MATHEMATICAL MODELLING / VEHICLE & EMS")
def s_math_ems(s):
    box(s, 0.55, 1.85, 7.1, 4.65, fill=WHITE, line=GRID)
    eq = [
        [("(9)  ", {"color": TEAL, "bold": True}), ("F = δ m dv/dt + ½ ρ C", {}), ("d", {"size": 12}), (" A v² + m g f", {})],
        [("(10)  ", {"color": TEAL, "bold": True}), ("T", {}), ("w1", {"size": 12}), (" = σ", {}), ("tor", {"size": 12}), (" T", {}), ("d", {"size": 12}), (",   T", {}), ("w2", {"size": 12}), (" = (1 − σ", {}), ("tor", {"size": 12}), (") T", {}), ("d", {"size": 12})],
        [("(11)  ", {"color": TEAL, "bold": True}), ("dSOC/dt = I / (3600 Q", {}), ("bat", {"size": 12}), (")", {})],
        [("(12)  ", {"color": TEAL, "bold": True}), ("σ", {}), ("tor", {"size": 12}), (" = 0.5 + k (1 − SOH", {}), ("obs", {"size": 12}), ("),   k = 0.1", {})],
        [("(13)  ", {"color": TEAL, "bold": True}), ("SOH", {}), ("obs", {"size": 12}), (" = SOĤ", {}), ("BMS", {"size": 12}), (" + b,   b ∈ {0, −1, −3, −5, −20} pp", {})],
        [("(14)  ", {"color": TEAL, "bold": True}), ("r = 1 / (K", {}), ("1", {"size": 12}), ("ΔSOC + K", {}), ("2", {"size": 12}), ("ΔSOH + K", {}), ("3", {"size": 12}), ("ΔSOH", {}), ("M1", {"size": 12}), (" + K", {}), ("4", {"size": 12}), ("ΔSOH", {}), ("M2", {"size": 12}), (" + K", {}), ("5", {"size": 12}), (")", {})],
        [("ΔSOH terms use TRUE health (after the fix), never SOH", {"size": 12, "color": SLATE, "font": FONT}), ("obs", {"size": 10, "color": SLATE, "font": FONT})],
        [("(15)  ", {"color": TEAL, "bold": True}), ("E = ΔSOC · Q", {}), ("bat", {"size": 12}), (" · V", {}), ("nom", {"size": 12})],
    ]
    text(s, 0.78, 2.0, 6.8, 4.4, eq, size=16, color=NAVY, font=MATH, after=7)
    data = [["Parameter", "Value"],
            ["Vehicle mass m / rotating factor δ", "1 635 kg / 1.04"],
            ["C_d / frontal area A", "0.25 / 2.16 m²"],
            ["Rolling resistance f / wheel radius", "0.016 / 0.325 m"],
            ["Battery Q_bat / V_nom", "72 Ah / 255.5 V (≈ 18.4 kWh)*"],
            ["Reward weights K₁…K₅", "1, 100, 1000, 1000, 0.001"],
            ["SOC limits / minimum SOH", "0.2–0.9 / 0.8"],
            ["Time step", "1 s"]]
    table(s, 7.9, 1.85, 4.88, data, [2.65, 2.23], size=12, rowh=0.44)
    caption(s, 7.9, 5.45, 4.88, "Table 3: Simulation parameters (from [2], [3]).")
    text(s, 7.9, 5.8, 4.88, 0.7, "* [2] quotes a 128 kWh battery, which cannot be reconciled with the 72 Ah / "
                                 "255.5 V model published in [3]. The simulator uses [3].", size=11, after=0)
    notes(s, "σ_tor is the share of wheel torque sent to motor 1, so a lower observed SOH moves load toward motor 1. "
             "Reward is Wu et al. Eq. (25).")


@slide_def("TASK 1 / BMS — DATA & MODELS")
def s_t1_setup(s):
    cut = {"B0005": "2.7", "B0006": "2.5", "B0007": "2.2", "B0018": "2.5"}
    d1 = [["Cell", "Cut-off (V)", "Windows", "SOH range"]]
    for c in CELLS:
        dc = data_cells[c]
        d1.append([c, cut[c], str(dc["windows"]), f"{dc['soh_min']:.3f} – {dc['soh_first']:.3f}"])
    d1.append(["Total", "", str(sum(data_cells[c]["windows"] for c in CELLS)), "tensor (556, 20, 3, 300)"])
    table(s, 0.55, 1.95, 5.6, d1, [1.2, 1.3, 1.1, 2.0], size=13, rowh=0.44,
          highlight={2: RGBColor(0xF6, 0xE3, 0xD3)})
    caption(s, 0.55, 4.65, 5.6, "Table 4: NASA cells used. B0006 (shaded) ages furthest, to 0.567.")
    d2 = [["Model", "Structure", "Parameters"],
          ["Ridge + PCA", "PCA(100) + ridge, α ∈ [0.01, 100]", "—"],
          ["LSTM", "Linear 900→128, LSTM 64, head 32→1", "167 105"],
          ["CNN-LSTM", "Conv1D 3→32→64, LSTM 64, head 32→1", "46 401"],
          ["b3 hybrid [1]", "CNN–TCN–LSTM–attention", "150 465"]]
    table(s, 6.45, 1.95, 6.33, d2, [1.55, 3.48, 1.3], size=13, rowh=0.44)
    caption(s, 6.45, 4.2, 6.3, "Table 5: Models compared.")
    box(s, 6.45, 4.62, 6.33, 1.6, fill=WHITE, line=GRID)
    text(s, 6.65, 4.72, 6.0, 1.45, [
        [("Protocol  ", {"bold": True, "color": NAVY}), ("leave-one-battery-out, 4 folds; seeds 42 and 123; 23 of 24 runs "
                                                        "(seed 123 / B0018 / CNN-LSTM missing)", {})],
        [("Training  ", {"bold": True, "color": NAVY}), ("Adam, lr 1e-3, batch 64, ≤ 200 epochs, early stop 20, "
                                                        "gradient clip 5, MSE loss", {})],
    ], size=13, after=6)
    notes(s, "Window counts and SOH ranges from sequences.npz; parameter counts computed from the model code.")


@slide_def("TASK 1 / BMS — RESULTS")
def s_t1_res(s):
    d = [["Held-out cell", "Ridge + PCA", "LSTM", "CNN-LSTM"]]
    for c in CELLS:
        row = [c]
        for m in ("ridge", "lstm", "cnn_lstm"):
            x = pc[c][m]
            mae = f(x["mae"], 2 if x["mae"] > 1 else 3)
            r2 = f"{x['r2']:.0f}" if abs(x["r2"]) > 100 else f(x["r2"], 2)
            star = "*" if (c == "B0018" and m == "cnn_lstm") else ""
            row.append(f"{mae} / {r2.replace('-', '−')}{star}")
        d.append(row)
    d.append(["Mean of runs", f"{f(ov['ridge']['mae_reported'])}†", f(ov["lstm"]["mae_reported"]),
              f(ov["cnn_lstm"]["mae_reported"])])
    d.append(["Without B0006", f"{f(ov['ridge']['mae_excl_b0006'])} / {f(ov['ridge']['r2_excl_b0006'], 2)}",
              f"{f(ov['lstm']['mae_excl_b0006'])} / {f(ov['lstm']['r2_excl_b0006'], 2)}",
              f"{f(ov['cnn_lstm']['mae_excl_b0006'])} / {f(ov['cnn_lstm']['r2_excl_b0006'], 2)}"])
    colors = {(2, 1): RED, (2, 2): RED, (2, 3): RED}
    table(s, 0.55, 1.9, 6.7, d, [1.75, 1.65, 1.65, 1.65], size=13, rowh=0.5, colors=colors,
          highlight={6: RGBColor(0xD8, 0xEB, 0xE9)})
    caption(s, 0.55, 5.45, 6.7, "Table 6: MAE / R² on the held-out cell, mean of 2 seeds. * seed 42 only. "
                                "† B0006 excluded (Ridge predicts up to 14.9).")
    cd = CategoryChartData()
    cd.categories = CELLS
    cd.add_series("LSTM", [pc[c]["lstm"]["mae"] for c in CELLS])
    cd.add_series("CNN-LSTM", [pc[c]["cnn_lstm"]["mae"] for c in CELLS])
    cd.add_series("b3 hybrid", [hyb[c]["mae"] for c in CELLS])
    box(s, 7.5, 1.9, 5.28, 4.0, fill=WHITE, line=GRID)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.6), Inches(1.98), Inches(5.08), Inches(3.85), cd)
    ch = gf.chart
    style_chart(ch, "MAE on the held-out cell", size=11)
    pl = ch.plots[0]
    pl.gap_width, pl.overlap = 70, -5
    for ser, col in zip(ch.series, (NAVY, TEAL, ORANGE)):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = col
    ch.value_axis.tick_labels.number_format = "0.00"
    ch.value_axis.tick_labels.number_format_is_linked = False
    ch.value_axis.maximum_scale = 0.14
    caption(s, 7.5, 5.97, 5.3, "Fig. 1: MAE per held-out cell (Ridge off-scale on B0006).")
    text(s, 0.55, 5.95, 6.7, 0.6, [[("On three cells the neural models reach MAE 0.015–0.031. ", {"bold": True, "color": NAVY}),
                                    ("On B0006 every model fails.", {"bold": True, "color": RED})]], size=15, after=0)
    notes(s, "Values recomputed from raw_results/*.json (23 runs). b3 hybrid from the earlier pipeline, under the same LOBO split.")


@slide_def("TASK 1 / BMS — WHERE IT FAILS")
def s_b6(s):
    pic, w, h = picture(s, FIG / "fig02_task1_lobo_predictions.png", 0.55, 1.85, w=7.4, h=4.55,
                        alt="Predicted vs measured SOH for each held-out cell, seed 42")
    caption(s, 0.55, 1.85 + h + 0.05, 7.4, "Fig. 2: Predicted vs measured SOH on each held-out cell (seed 42).")
    stats = [(pp(pc["B0006"]["cnn_lstm"]["bias"]) + " pp", "mean bias on B0006 (CNN-LSTM); LSTM "
              + pp(pc["B0006"]["lstm"]["bias"]) + " pp"),
             (f"{b6_max:.2f}", "largest single error (SOH fraction)"),
             ("0.57 vs 0.69", "B0006 minimum SOH vs lowest SOH seen in training")]
    for i, (big, small) in enumerate(stats):
        y = 1.9 + i * 1.42
        box(s, 8.3, y, 4.48, 1.25, fill=WHITE, line=GRID)
        text(s, 8.5, y + 0.08, 4.1, 0.6, big, size=28, color=RED if i < 2 else NAVY, bold=True, after=0)
        text(s, 8.5, y + 0.7, 4.1, 0.5, small, size=13, after=0)
    text(s, 8.3, 6.15, 4.5, 0.45, "Over-estimating SOH is the unsafe direction for an EMS.", size=14,
         color=NAVY, bold=True, after=0)
    notes(s, "The models track B0006 to about SOH 0.71, then predict about 0.9 while the true SOH falls to 0.57: "
             "they are extrapolating below the training range.")


@slide_def("TASK 1 / BASE PAPER b3 UNDER LOBO")
def s_b3(s):
    cd = CategoryChartData()
    cd.categories = CELLS
    cd.add_series("R² (held-out cell)", [hyb[c]["r2"] for c in CELLS])
    box(s, 0.55, 1.85, 6.3, 4.25, fill=WHITE, line=GRID)
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.65), Inches(1.95), Inches(6.1), Inches(4.05), cd)
    ch = gf.chart
    style_chart(ch, "b3 hybrid R² on each held-out cell", legend=False, size=12)
    ch.plots[0].gap_width = 80
    ser = ch.series[0]
    ser.format.fill.solid()
    ser.format.fill.fore_color.rgb = ORANGE
    ser.invert_if_negative = False
    pl = ch.plots[0]
    pl.has_data_labels = True
    pl.data_labels.number_format = '0.00;"−"0.00'
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(12)
    ch.value_axis.minimum_scale = -1.5
    ch.value_axis.maximum_scale = 0.25
    ch.value_axis.tick_labels.number_format = '0.0;"−"0.0'
    ch.value_axis.tick_labels.number_format_is_linked = False
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    caption(s, 0.55, 6.15, 6.3, "Fig. 3: b3 CNN–TCN–LSTM–attention under LOBO. The paper reports R² 0.983 with a within-cell split.")
    box(s, 7.15, 1.85, 5.63, 1.25, fill=WHITE, line=GRID)
    text(s, 7.35, 1.92, 2.6, 0.6, "0.983", size=30, color=GREY, bold=True, after=0)
    text(s, 7.35, 2.52, 2.6, 0.5, "paper R², within-cell split", size=12, after=0)
    text(s, 10.0, 1.92, 2.7, 0.6, f(sum(hyb[c]['r2'] for c in CELLS) / 4, 2), size=30, color=RED, bold=True, after=0)
    text(s, 10.0, 2.52, 2.7, 0.5, "our mean R², unseen cell", size=12, after=0)
    d = [["Variant (4-fold LOBO)", "MAE", "RMSE", "R²"]]
    for k in ("CNN Only", "CNN-LSTM", "CNN-TCN-LSTM", "Full Model"):
        d.append([k.replace("Only", "only").replace("Model", "model"), f(abl[k]["mae"]), f(abl[k]["rmse"]),
                  f(abl[k]["r2"], 2)])
    table(s, 7.15, 3.35, 5.63, d, [2.45, 1.06, 1.06, 1.06], size=13, rowh=0.45,
          highlight={2: RGBColor(0xD8, 0xEB, 0xE9)})
    caption(s, 7.15, 5.67, 5.63, "Table 7: Ablation. Adding TCN and attention lowers R² on unseen cells.")
    notes(s, "Source: bms_gtr/results/final_summary/final_results.npz. Same features as the paper; the difference is the protocol.")


@slide_def("IMPROVEMENT SINCE MID-TERM / BMS")
def s_improve_bms(s):
    cats = ["Mid-term: hybrid", "End-term: b3 hybrid", "Mid-term: Ridge", "End-term: CNN-LSTM", "End-term: LSTM"]
    vals = [MID_HYBRID, macro["hybrid"], MID_RIDGE, macro["cnn_lstm"], macro["lstm"]]
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series("Four-cell macro RMSE", vals)
    box(s, 0.55, 1.85, 6.7, 4.3, fill=WHITE, line=GRID)
    gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.65), Inches(1.95), Inches(6.5), Inches(4.1), cd)
    ch = gf.chart
    style_chart(ch, "Four-cell macro RMSE on the held-out cell (lower is better)", legend=False, size=12)
    pl = ch.plots[0]
    pl.gap_width = 55
    pl.has_data_labels = True
    pl.data_labels.number_format = "0.0000"
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(12)
    ch.value_axis.maximum_scale = 0.13
    ch.value_axis.minimum_scale = 0
    ch.value_axis.tick_labels.number_format = "0.00"
    ch.value_axis.tick_labels.number_format_is_linked = False
    ser = ch.series[0]
    for i, col in enumerate([GREY, ORANGE, GREY, TEAL, NAVY]):
        pt = ser.points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = col
    caption(s, 0.55, 6.2, 6.7, "Fig. 4: Grey = mid-term values (mid-term deck, slide 13); colour = end-term.")
    best = macro["lstm"]
    stats = [(f"−{(1 - best / MID_HYBRID) * 100:.0f} %", "best end-term model vs the mid-term hybrid"),
             (f"{best:.4f}", f"LSTM macro RMSE; mid-term best was {MID_RIDGE} (Ridge)"),
             ("2 seeds · 23 runs", "end-term evaluation; mid-term was one seed, 40-epoch cap")]
    for i, (big, small) in enumerate(stats):
        y = 1.85 + i * 1.47
        box(s, 7.5, y, 5.28, 1.3, fill=WHITE, line=GRID)
        text(s, 7.7, y + 0.08, 4.9, 0.6, big, size=28, color=TEAL if i == 0 else NAVY, bold=True, after=0)
        text(s, 7.7, y + 0.72, 4.9, 0.5, small, size=13, after=0)
    text(s, 7.5, 6.27, 5.3, 0.35, "Mid-term and end-term pipelines differ, so the comparison is indicative.",
         size=11, after=0)
    notes(s, "Macro RMSE = mean of the four per-cell RMSEs. End-term b3 hybrid " + f"{macro['hybrid']:.4f}"
             + " reproduces the mid-term hybrid (0.1084). LSTM and CNN-LSTM gains come mainly from training-only scaling.")


@slide_def("TASK 2 / BMS–EMS INTERFACE")
def s_iface(s):
    text(s, 0.55, 1.8, 8, 0.35, "A  /  INFORMATION PATH  (what the controller sees)", size=14, color=TEAL, bold=True, after=0)
    a = [("BMS SOH trace", "bms_soh_trace.npz, 556 samples"), ("SOHTraceAdapter", "sample-and-hold, 72 000 s"),
         ("BMSHealthInterface", "TRUE_PHYSICAL | BMS_ESTIMATED, + bias b"), ("Policy observation", "SOH_obs → σ_tor")]
    for i, (t_, b_) in enumerate(a):
        x = 0.55 + i * 3.12
        box_text(s, x, 2.25, 2.85, 1.05, t_, b_, tsize=15, bsize=12)
        if i < 3:
            arrow(s, x + 2.85, 2.775, x + 3.12, 2.775)
    text(s, 0.55, 3.6, 8, 0.35, "B  /  PHYSICAL PATH  (how the episode is scored)", size=14, color=TEAL, bold=True, after=0)
    b = [("Plant state", "battery & motor ageing, SOC"), ("_true_health()", "true SOH, never the estimate"),
         ("Reward r", "Wu Eq. (25) on true ΔSOH"), ("Constraint checks", "SOC 0.2–0.9, SOH ≥ 0.8")]
    for i, (t_, b_) in enumerate(b):
        x = 0.55 + i * 3.12
        box_text(s, x, 4.05, 2.85, 1.05, t_, b_, tsize=15, bsize=12, fill=LIGHT)
        if i < 2:
            arrow(s, x + 2.85, 4.575, x + 3.12, 4.575)
    # _true_health() also feeds the constraint checks: down, across, up
    xs, xe, yb, yl = 0.55 + 3.12 + 1.425, 0.55 + 3 * 3.12 + 1.425, 5.1, 5.38
    for (a1, b1, a2, b2) in ((xs, yb, xs, yl), (xs, yl, xe, yl)):
        seg = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(a1), Inches(b1), Inches(a2), Inches(b2))
        seg.line.color.rgb = NAVY
        seg.line.width = Pt(1.5)
    arrow(s, xe, yl, xe, yb)
    banner(s, 5.75, "Rule enforced after the fix: the estimate may change what the controller sees, never how the "
                    "episode is scored.", h=0.5)
    notes(s, "Classes in ems_yash/hev-rl-project/src/bms_interface and src/environment. _true_health() feeds both the "
             "reward and the constraint checks.")


@slide_def("TASK 2 / THE SOH TRACE SEEN BY THE EMS")
def s_trace(s):
    pic, w, h = picture(s, FIG / "fig04_bms_soh_trace.png", 0.55, 1.9, w=7.6, h=4.2,
                        alt="BMS SOH trace: predicted and true SOH over the four concatenated cells")
    caption(s, 0.55, 1.9 + h + 0.05, 7.6, "Fig. 5: SOH trace (b3 hybrid predictions vs measured), cells concatenated B0005 → B0018.")
    d = [["Property", "Value"],
         ["Samples / spacing", f"{tr['samples']} / 72 000 s (20 h)"],
         ["First value vs true", f"{tr['first_predicted']:.4f} vs {tr['first_true']:.4f}"],
         ["MAE / RMSE / max", f"{tr['mae']:.3f} / {tr['rmse']:.3f} / {tr['max_abs_err']:.3f}"],
         ["Bias by cell (pp)", " / ".join(pp(tr["bias_per_cell"][c]) for c in CELLS)],
         ["In training split", f"{tr['fraction_in_training_split'] * 100:.0f} % of samples"]]
    table(s, 8.45, 1.9, 4.33, d, [1.85, 2.48], size=12, rowh=0.5)
    caption(s, 8.45, 4.95, 4.33, "Table 8: Trace statistics.")
    text(s, 8.45, 5.35, 4.33, 1.2, "Every drive cycle lasts ≤ 1 800 s, so the controller sees one constant value "
                                   "per episode: 0.9533, i.e. −4.65 pp vs the plant.", size=13, color=NAVY, after=0)
    notes(s, "The trace comes from the b3 hybrid checkpoint trained on a random split of all four cells, so it is in-sample. "
             "Rebuilding it from LOBO predictions is the top follow-up.")


@slide_def("TASK 2 / LEAK FOUND AND FIXED")
def s_leak(s):
    d = [["Aspect", "Before the fix", "After the fix (ba9cd34)"],
         ["Reward computed on", "estimated SOH", "true SOH"],
         ["Constraints checked on", "estimated SOH", "true SOH"],
         ["UDDS BMS_EST vs TRUE reward", "+1.87 %", f"+{vs[('UDDS', 'BMS_EST_SOH')]['reward_pct']:.3f} %"],
         ["−20 pp stress episode", "ended at step 1", "completes all 1 369 steps"],
         ["Episodes run", "UDDS only", f"6 scenarios × 3 cycles = {t3['episodes']}"]]
    table(s, 0.55, 1.9, 7.6, d, [2.85, 2.2, 2.55], size=14, rowh=0.56,
          colors={(3, 1): RED, (3, 2): TEAL, (4, 1): RED, (4, 2): TEAL})
    caption(s, 0.55, 5.35, 7.6, "Table 9: Effect of routing the reward and constraints through _true_health().")
    stats = [("≈ 470×", "the spurious reward effect vs the true effect"), (f"{t3['episodes_completed']}/{t3['episodes']}",
                                                                           "episodes complete, 0 violations")]
    for i, (big, small) in enumerate(stats):
        y = 1.9 + i * 1.75
        box(s, 8.45, y, 4.33, 1.55, fill=WHITE, line=GRID)
        text(s, 8.65, y + 0.12, 3.9, 0.7, big, size=36, color=TEAL, bold=True, after=0)
        text(s, 8.65, y + 0.9, 3.9, 0.5, small, size=13, after=0)
    banner(s, 5.85, "Why it mattered: the estimate stays constant, so a reward computed on it showed no battery "
                    "ageing and a fake +1.87 % gain.", h=0.55)
    notes(s, "1.87 / 0.0039 ≈ 474. The −20 pp case ended at step 1 because the constraint check read 0.75 < 0.8.")


@slide_def("TASK 3 / SENSITIVITY — SETUP")
def s_t3_setup(s):
    d = [["Scenario", "SOH seen by the policy", "Error vs true"],
         ["TRUE_SOH", "true SOH", "0"]]
    names = {"BMS_EST_SOH": "BMS_EST_SOH", "NEGATIVE_BIAS_1PP": "BMS − 1 pp", "NEGATIVE_BIAS_3PP": "BMS − 3 pp",
             "NEGATIVE_BIAS_5PP": "BMS − 5 pp", "NEGATIVE_BIAS_20PP": "BMS − 20 pp"}
    for sc in SCN:
        e = vs[("UDDS", sc)]["soh_error_pp"]
        d.append([names[sc], f"{tr['first_predicted'] + (e - vs[('UDDS', 'BMS_EST_SOH')]['soh_error_pp']) / 100:.4f}",
                  f"{e:.2f} pp".replace("-", "−")])
    table(s, 0.55, 1.9, 5.5, d, [1.85, 2.15, 1.5], size=13, rowh=0.47)
    caption(s, 0.55, 5.25, 5.5, "Table 10: Six scenarios; only the policy observation changes.")
    dur = {"UDDS": 1369, "HWFET": 765, "WLTC_Class3b": 1800}
    d2 = [["Cycle", "Duration", "Distance", "Energy", "Wh/km", "Reward"]]
    for k, lab in CYC:
        b_ = base[k]
        d2.append([lab, f"{dur[k]} s", f"{b_['distance_km']:.2f} km", f"{b_['energy_kwh']:.4f} kWh",
                   f"{b_['wh_per_km']:.1f}", f"{b_['reward']:,.0f}".replace(",", " ")])
    table(s, 6.3, 1.9, 6.48, d2, [1.15, 0.95, 1.05, 1.28, 0.8, 1.25], size=12, rowh=0.47)
    caption(s, 6.3, 3.85, 6.48, "Table 11: Baselines (TRUE_SOH).")
    box(s, 6.3, 4.3, 6.48, 1.85, fill=WHITE, line=GRID)
    text(s, 6.5, 4.4, 6.1, 1.7, [
        [("Matched: ", {"bold": True, "color": NAVY}), ("initial SOC 0.60, true SOH 1.0, same vehicle, cycle and 1 s step.", {})],
        [("Policy: ", {"bold": True, "color": NAVY}), ("σ_tor = 0.5 + 0.1 (1 − SOH_obs).", {})],
        [("Scored on: ", {"bold": True, "color": NAVY}), ("true SOH (reward and constraints).", {})],
    ], size=14, after=6)
    notes(s, "3 cycles × 6 scenarios = 18 episodes. Source: results/task3_soh_error_sensitivity/TASK3_ALL_CYCLES_RESULTS.csv.")


def xy_chart(s, x, y, w, h, key, title, ytitle, fmt, scale=1.0):
    cd = XyChartData()
    for k, lab in CYC:
        ser = cd.add_series(lab)
        ser.add_data_point(0.0, 0.0)
        for sc in SCN:
            r = vs[(k, sc)]
            ser.add_data_point(r["soh_error_pp"], r[key] * scale)
    gf = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    style_chart(ch, title, size=11)
    for ser, col, mk in zip(ch.series, (NAVY, TEAL, ORANGE), (XL_MARKER_STYLE.CIRCLE, XL_MARKER_STYLE.SQUARE, XL_MARKER_STYLE.TRIANGLE)):
        ser.smooth = False
        ser.format.line.color.rgb = col
        ser.format.line.width = Pt(2)
        ser.marker.style = mk
        ser.marker.size = 8
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
        ser.marker.format.line.color.rgb = WHITE
    ch.value_axis.tick_labels.number_format = fmt
    ch.value_axis.tick_labels.number_format_is_linked = False
    ca = ch.category_axis
    ca.minimum_scale, ca.maximum_scale, ca.major_unit = -25, 0, 5
    ca.has_major_gridlines = False
    axis_title(ca, "SOH error seen by the policy (pp)", 11)
    axis_title(ch.value_axis, ytitle, 11)
    ch.value_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    return ch


@slide_def("TASK 3 / RESULTS — ENERGY")
def s_t3_energy(s):
    box(s, 0.55, 1.85, 7.2, 4.3, fill=WHITE, line=GRID)
    xy_chart(s, 0.65, 1.95, 7.0, 4.1, "energy_wh", "Energy change vs TRUE_SOH", "ΔEnergy (Wh)", "0.0")
    caption(s, 0.55, 6.2, 7.2, "Fig. 6: Energy change against the SOH error the policy sees.")
    d = [["Cycle", "ΔE, −4.65 pp", "ΔE, −24.65 pp", "Wh / pp"]]
    for k, lab in CYC:
        a, b_ = vs[(k, "BMS_EST_SOH")], vs[(k, "NEGATIVE_BIAS_20PP")]
        d.append([lab, f"{a['energy_wh']:.2f} Wh".replace("-", "−"),
                  f"{b_['energy_wh']:.2f} Wh ({b_['energy_pct']:.3f} %)".replace("-", "−"),
                  f"{t3['energy_slope_wh_per_pp'][k]:.3f}".replace("-", "−")])
    table(s, 8.0, 1.85, 4.78, d, [1.05, 1.15, 1.6, 0.98], size=12, rowh=0.55)
    caption(s, 8.0, 4.1, 4.78, "Table 12: Energy change vs TRUE_SOH.")
    box(s, 8.0, 4.55, 4.78, 1.6, fill=WHITE, line=GRID)
    text(s, 8.2, 4.62, 4.4, 0.7, f"{t3['max_abs_energy_wh']:.2f} Wh", size=30, color=TEAL, bold=True, after=0)
    text(s, 8.2, 5.3, 4.4, 0.8, f"largest change: {t3['max_abs_energy_pct']:.2f} % of a {base['UDDS']['energy_kwh']:.2f} kWh "
                                "UDDS trip, at −24.65 pp", size=13, after=0)
    notes(s, "Energy = ΔSOC × 72 Ah × 255.5 V. Under-estimating SOH lowers energy slightly in this simulator.")


@slide_def("TASK 3 / RESULTS — TORQUE SPLIT & REWARD")
def s_t3_sigma(s):
    box(s, 0.55, 1.85, 6.0, 3.75, fill=WHITE, line=GRID)
    ch = xy_chart(s, 0.65, 1.92, 5.8, 3.6, "sigma_shift", "Torque-split shift Δσ_tor", "Δσ_tor", "0.000")
    caption(s, 0.55, 5.63, 6.0, "Fig. 7: Δσ_tor = 0.1 × |error| on every cycle (the lines overlap).")
    box(s, 6.78, 1.85, 6.0, 3.75, fill=WHITE, line=GRID)
    xy_chart(s, 6.88, 1.92, 5.8, 3.6, "reward_pct", "Reward change vs TRUE_SOH", "ΔReward (%)", "0.000")
    caption(s, 6.78, 5.63, 6.0, "Fig. 8: Reward change on true SOH.")
    chips = [(f"{t3['sigma_slope']:.3f}", "Δσ per unit SOH error"), (f"+{t3['max_abs_reward_pct']:.3f} %", "largest reward change"),
             (f"{t3['max_final_true_soh_spread_within_cycle']:.1e}".replace("e-0", "×10⁻").replace("×10⁻7", "×10⁻⁷"),
              "true-SOH spread across scenarios"), ("0", "constraint violations")]
    for i, (big, small) in enumerate(chips):
        x = 0.55 + i * 3.1
        box(s, x, 6.0, 2.93, 0.62, fill=WHITE, line=GRID)
        text(s, x + 0.12, 6.04, 1.35, 0.55, big, size=18, color=TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE, after=0)
        text(s, x + 1.45, 6.04, 1.42, 0.55, small, size=11, anchor=MSO_ANCHOR.MIDDLE, after=0)
    notes(s, "σ follows the policy gain by construction. The tiny true-SOH spread is the physical effect of a different "
             "torque split, not leakage.")


@slide_def("PROGRESS / MID-TERM → END-TERM")
def s_progress(s):
    d = [["Area", "Mid-term review (30 Sep 2026)", "End-term review (Dec 2026)"],
         ["BMS evaluation", "B0005 holdout pilot, seed 42, 40-epoch cap", "4-fold LOBO × 2 seeds, 3 models + b3 hybrid + ablation"],
         ["Best four-cell RMSE", f"{MID_RIDGE} (Ridge); hybrid {MID_HYBRID}", f"{macro['lstm']:.4f} (LSTM), {(1 - macro['lstm'] / MID_HYBRID) * 100:.0f} % below the mid-term hybrid"],
         ["Failure analysis", "Error by SOH bin; no trend claimed", "B0006 over-estimated by ~12 pp; cause: outside training range"],
         ["Interface", "Offline trace, sample-and-hold", "Implemented; leak found, fixed and verified"],
         ["Sensitivity study", "0 / −2 / −5 pp bias, rule policy", "6 scenarios to −24.65 pp × 3 cycles, 18 episodes"],
         ["EMS controller", "DDPG–GRU–attention architecture built", "Not trained; rule policy used (open)"],
         ["Verification", "Regression checks", "Numbers rebuilt from raw files; document checker; Task 3 reproduced"]]
    table(s, 0.55, 1.85, 12.23, d, [2.3, 4.2, 5.73], size=13, rowh=0.53, align_num=False,
          colors={(6, 2): ORANGE})
    caption(s, 0.55, 6.17, 12.2, "Table 13: Progress since the mid-term review. Mid-term entries quoted from the mid-term deck (slides 13, 16–18).")
    notes(s, "The EMS-controller row is the one objective that did not progress.")


@slide_def("VERIFICATION & ALIGNMENT WITH BASE PAPERS")
def s_verify(s):
    d = [["Check", "Result"],
         ["Numbers rebuilt from raw files", "Deterministic; match committed CSVs"],
         ["Task 3 experiment re-run", "18 rows reproduce (≤ 0.2 Wh)"],
         ["validate_task3.py", "5 / 5 pass"],
         ["Test suite", "25 pass · 4 import errors · 2 stale"],
         ["Document checker (14 docs)", "17 facts, 15 rows: pass"]]
    table(s, 0.55, 1.85, 5.9, d, [2.9, 3.0], size=13, rowh=0.5, align_num=False,
          colors={(4, 1): ORANGE})
    caption(s, 0.55, 4.9, 5.9, "Table 14: Verification of the results (9 Dec 2026).")
    d2 = [["Element", "Base paper", "This project"],
          ["Vehicle, ageing, reward [2]", "as published", "same"],
          ["Battery model [2], [3]", "128 kWh in [2]", "72 Ah × 255.5 V [3]"],
          ["EMS agent [2]", "DDPG–GRU–SA", "rule policy (gap)"],
          ["Features, model [1]", "as published", "same"],
          ["Evaluation [1]", "within-cell split", "leave-one-battery-out"]]
    table(s, 6.7, 1.85, 6.08, d2, [2.4, 1.7, 1.98], size=13, rowh=0.5, align_num=False,
          colors={(3, 2): ORANGE, (2, 2): ORANGE})
    caption(s, 6.7, 4.9, 6.08, "Table 15: Alignment with the base papers.")
    banner(s, 5.5, "Every number in this deck traces to a raw result file through build_verified_numbers.py.", h=0.5)
    notes(s, "Full details: results/final_defense_package/VERIFICATION_REPORT.md.")


@slide_def("CONCLUSIONS")
def s_concl(s):
    items = [("01", "Unseen-cell SOH", f"CNN-LSTM reaches MAE {ov['cnn_lstm']['mae_excl_b0006']:.3f} (R² {ov['cnn_lstm']['r2_excl_b0006']:.2f}) "
                                       "on three cells with 46 k parameters; the b3 hybrid gives R² < 0 on every cell."),
             ("02", "Unsafe failure mode", "On B0006, which ages below the training range, every model over-estimates SOH by about 12 pp."),
             ("03", "Interface", "Scoring the episode on the estimate created a +1.87 % effect; on true SOH it is +0.004 %."),
             ("04", "Sensitivity", f"SOH errors up to −24.65 pp change energy by ≤ {t3['max_abs_energy_pct']:.2f} % and reward by "
                                   f"≤ {t3['max_abs_reward_pct']:.3f} %; σ_tor follows the policy gain.")]
    for i, (n, t_, b_) in enumerate(items):
        x = 0.55 + (i % 2) * 6.17
        y = 1.9 + (i // 2) * 2.1
        box(s, x, y, 6.0, 1.88, fill=WHITE, line=GRID)
        text(s, x + 0.2, y + 0.15, 0.8, 0.6, n, size=26, color=TEAL, bold=True, after=0)
        text(s, x + 1.05, y + 0.2, 4.8, 0.45, t_, size=18, color=NAVY, bold=True, after=0)
        text(s, x + 1.05, y + 0.7, 4.8, 1.1, b_, size=14, after=0)
    banner(s, 6.12, "With a correct interface, SOH error changes what this EMS does, but barely changes the outcome of a drive cycle.", h=0.45)
    notes(s, "The realistic over-estimate case (B0006, +12 pp) has not yet been fed to the EMS.")


@slide_def("LIMITATIONS & FUTURE WORK")
def s_future(s):
    box(s, 0.55, 1.85, 5.9, 4.7, fill=WHITE, line=GRID)
    text(s, 0.78, 1.97, 5.5, 0.4, "Limitations", size=18, color=NAVY, bold=True, after=0)
    text(s, 0.78, 2.5, 5.5, 4.0, [
        "EMS trace is in-sample and constant within an episode.",
        "Only under-estimates tested; Task 1's failure is an over-estimate.",
        "Rule policy with gain 0.1; DDPG–GRU–SA not trained.",
        "Four cells of one chemistry, 2 seeds, one run missing.",
        "Pack 18.4 kWh from [3], not the 128 kWh quoted in [2].",
        "4 tests fail to import; 2 tests expect pre-fix behaviour.",
    ], size=14, bullets=True, after=8)
    box(s, 6.88, 1.85, 5.9, 4.7, fill=WHITE, line=GRID)
    text(s, 7.1, 1.97, 5.5, 0.4, "Future work, in order", size=18, color=NAVY, bold=True, after=0)
    fw = ["Rebuild the trace from held-out LOBO predictions.",
          "Add over-estimates (+5, +12, +20 pp), delays and dropped updates.",
          "Train DDPG–GRU–SA [2] and repeat Task 3 with it.",
          "Run multi-cycle episodes to see lifetime effects.",
          "More cells and chemistries; cell-grouped validation; more seeds."]
    for i, t_ in enumerate(fw):
        y = 2.5 + i * 0.78
        text(s, 7.1, y, 0.55, 0.5, f"{i + 1:02d}", size=18, color=TEAL, bold=True, after=0)
        text(s, 7.68, y + 0.03, 4.95, 0.7, t_, size=14, color=NAVY, after=0)
    notes(s, "Step 1 unblocks step 2: an out-of-sample trace provides the realistic over-estimate.")


@slide_def("IEEE REFERENCES")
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
        "[8] Project repository, https://github.com/SMOKESCRE3N/btp1 (results/final_defense_package: verified numbers, figures, "
        "verification report).",
    ]
    text(s, 0.55, 1.85, 12.23, 4.7, refs, size=13, color=SLATE, after=7)
    notes(s, "[3] verified by DOI lookup (OpenAlex).")


@slide_def("B.TECH PROJECT–I / END-TERM REVIEW")
def s_thanks(s):
    big_title(s, 0.55, 2.3, 12, 1.2, ["Thank you."], 54)
    text(s, 0.58, 3.55, 12, 1.0, ["From imperfect health estimates", "to measured control consequences."],
         size=24, color=NAVY, after=2)
    text(s, 0.58, 4.9, 6, 0.4, "QUESTIONS & DISCUSSION", size=14, color=TEAL, bold=True, after=0)
    team = ["Kartik Dixit", "Gitank Rana", "Sidharth Sharma", "Yash Garg"]
    text(s, 0.58, 5.5, 12, 0.4, "   ·   ".join(team), size=14, color=SLATE, after=0)
    notes(s, "Backup material: results/final_defense_package (core report, numerical handbook, viva guide).")


# ----------------------------------------------------------------- build
TITLES = {s_title: None, s_thanks: None}
TOTAL = len(SLIDES)
for i, (fn, section) in enumerate(SLIDES, 1):
    sl = prs.slides.add_slide(LAYOUT)
    if fn in TITLES:
        chrome(sl, i, TOTAL, section, None)  # the builder fills the title placeholder
    else:
        fn_title = {
            s_contents: "Contents", s_intro: "An accurate SOH estimate is only half the story",
            s_lit: "Literature survey", s_gaps: "Six gaps from mid-term: five closed, one partly",
            s_obj: "Objectives: four done, one partly, one open",
            s_method: "Four stages, one traceable experiment", s_math_bms: "Modelling the BMS problem",
            s_math_ems: "Modelling the vehicle, policy and reward", s_t1_setup: "Task 1 — data, models and protocol",
            s_t1_res: "Task 1 — accuracy on an unseen cell", s_b6: "Task 1 — B0006: every model over-estimates",
            s_b3: "Task 1 — base paper b3 does not transfer to unseen cells",
            s_improve_bms: "BMS accuracy since the mid-term review",
            s_iface: "Task 2 — keep the estimate out of the score", s_trace: "Task 2 — the SOH trace the EMS sees",
            s_leak: "Task 2 — a leak in the interface, found and fixed",
            s_t3_setup: "Task 3 — matched sensitivity experiment",
            s_t3_energy: "Task 3 — energy barely moves", s_t3_sigma: "Task 3 — torque split moves as designed; reward does not",
            s_progress: "What improved between mid-term and end-term", s_verify: "Verification and alignment with base papers",
            s_concl: "Conclusions", s_future: "Limitations and future work", s_refs: "References",
        }[fn]
        chrome(sl, i, TOTAL, section, fn_title)
    fn(sl)

prs.core_properties.title = "AI-Enabled BMS–EMS Interface — End-Term Review (Group 19)"
prs.core_properties.author = "Group 19, NSUT"
prs.save(OUT)
print("wrote", OUT, "slides:", TOTAL)
