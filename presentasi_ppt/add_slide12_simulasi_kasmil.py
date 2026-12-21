# -*- coding: utf-8 -*-
"""Add Slide 12 (Studi Kasus Simulasi: Starlink A Terdegradasi — dari Bukti hingga
Perubahan Rasio PCC) to presentasi_ppt/kasmil_papalia_proposal.pptx, reproducing
every component of the user's reference visual in 100% native editable shapes +
a crisp 300-DPI CUSUM mini-chart styled identically to Slides 1-11 (UNHAS Royal Blue
#004AAD + Warm Orange #FBA319 + Garet Bold / Arimo + UNHAS emblem).

Slides 1-11 are left completely untouched. Idempotent if re-run.
"""
import pathlib
import shutil
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from restyle_slides_9_12_kasmil import (  # noqa: E402
    ASSET_DIR,
    C_BLUE,
    C_BLUE_LINE,
    C_BLUE_SOFT,
    C_BORDER,
    C_GOLD_TXT,
    C_NAVY,
    C_ORANGE,
    C_ORANGE_DARK,
    C_RED,
    C_RED_LINE,
    C_RED_SOFT,
    C_SLATE,
    C_SUB_LIGHT,
    C_TEAL,
    C_TEAL_LINE,
    C_TEAL_SOFT,
    C_WHITE,
    FONT_BODY,
    FONT_HEAD,
    LOGO_PATH,
    add_arrow_tri,
    add_circle,
    add_line_seg,
    add_panel,
    add_rect,
    add_rich,
    add_text,
    clear_slide,
)

PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_slide12.pptx"
CHART_PATH = ASSET_DIR / "chart_simulasi_cusum_24s.png"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_s12_sim.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_slide12_sim_backup.pptx"


def render_cusum_mini_chart():
    """Render crisp 300-DPI CUSUM S_down trajectory chart (0s..24s) matching UNHAS palette."""
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Arimo", "Arial", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    ts = [0, 6, 12, 18, 24]
    vals = [0.0, 3.63, 7.27, 6.98, 10.61]
    pats = ["\u2014", "11", "11", "00", "11"]

    fig, ax = plt.subplots(figsize=(9.8, 2.22), dpi=300, facecolor="#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Gridlines at 0, 4, 8, 12
    ax.set_yticks([0, 4, 8, 12])
    ax.grid(axis="y", color="#E2E8F0", linewidth=0.9, zorder=0)

    # Dashed red threshold line h_down = 8.69
    ax.axhline(8.69, color="#C62828", linestyle="--", linewidth=1.7, zorder=2)
    ax.text(0.4, 9.15, "h\u2193 = 8,69", color="#C62828", fontsize=9.8,
            fontweight="bold", ha="left", va="bottom", zorder=4)

    # Curve
    ax.plot(ts, vals, color="#004AAD", linewidth=2.8, zorder=3)
    ax.scatter(ts[:-1], vals[:-1], color="#004AAD", s=55, zorder=4)
    ax.scatter([ts[-1]], [vals[-1]], color="#C62828", s=75, zorder=5, edgecolor="#FFFFFF", linewidth=1.2)

    # Value labels cleanly placed
    lbl_cfg = [
        (6, 3.63, "3,63", 0.95, "#004AAD"),
        (12, 7.27, "7,27", -1.45, "#004AAD"),
        (18, 6.98, "6,98", -1.45, "#004AAD"),
        (24, 10.61, "10,61", 0.95, "#C62828"),
    ]
    for x, y, txt, dy, col in lbl_cfg:
        ax.text(x, y + dy, txt, ha="center", va="center", fontsize=9.8, fontweight="bold", color=col, zorder=6)

    ax.set_xlim(-0.8, 25.4)
    ax.set_ylim(-0.4, 12.6)
    ax.set_xticks(ts)
    ax.set_xticklabels([f"{t} s" for t in ts], fontsize=9.2, color="#475569")
    ax.tick_params(axis="x", length=0, pad=4)
    ax.tick_params(axis="y", colors="#475569", labelsize=9.0)

    # Second row under x-axis: colored pattern labels (—, 11, 11, 00, 11)
    for x, p in zip(ts, pats):
        pcol = "#C62828" if p == "11" else "#475569"
        ax.text(x, -2.55, p, ha="center", va="top", fontsize=9.2, fontweight="bold", color=pcol, clip_on=False)

    ax.text(-0.8, 12.85, "CUSUM degradasi S\u2193", ha="left", va="bottom",
            fontsize=10.2, fontweight="bold", color="#10283C")

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")

    plt.subplots_adjust(left=0.055, right=0.98, top=0.84, bottom=0.24)
    fig.savefig(CHART_PATH, dpi=300, facecolor="#FFFFFF")
    plt.close(fig)
    print(f"Saved chart: {CHART_PATH} ({CHART_PATH.stat().st_size:,} bytes)")


def add_dashed_box(slide, l, t, w, h, *, line_color=C_BLUE, pt=2.0, adj=0.06):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = adj
    sh.fill.background()
    sh.line.color.rgb = line_color
    sh.line.width = Pt(pt)
    sh.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    sh.shadow.inherit = False
    return sh


def add_bar_segment(slide, l, t, w, h, fill, label, size=13.5):
    sh = add_rect(slide, l, t, w, h, fill=fill, rounded=False)
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = C_WHITE
    return sh


def build_slide_12_simulasi(slide):
    clear_slide(slide)

    # UNHAS Slide 1-11 Chrome (compact single-line uppercase title)
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_WHITE

    add_circle(slide, 0.34, 0.28, 0.78, fill=C_ORANGE)
    add_circle(slide, 1.26, 0.28, 0.78, fill=C_BLUE)

    add_text(
        slide, 2.30, 0.20, 15.4, 0.28,
        "STUDI KASUS  /  HISTERESIS ASIMETRIS SEKUENSIAL",
        font=FONT_BODY, size=12.2, bold=True, color=C_ORANGE_DARK
    )
    add_text(
        slide, 2.30, 0.48, 15.6, 0.56,
        "STARLINK A TERDEGRADASI: DARI BUKTI HINGGA PERUBAHAN RASIO PCC",
        font=FONT_HEAD, size=24.5, bold=True, color=C_NAVY
    )
    add_text(
        slide, 2.30, 1.08, 15.5, 0.40,
        "Dua loop paralel \u00b7 FO dan Starlink B tetap sehat \u00b7 Contoh simulasi, bukan hasil pengujian lapangan",
        font=FONT_BODY, size=15.5, color=C_SLATE
    )

    if LOGO_PATH.exists():
        slide.shapes.add_picture(
            str(LOGO_PATH), Inches(18.18), Inches(0.18), width=Inches(1.24), height=Inches(1.48)
        )

    # Subtle bottom-right UNHAS corner flourish (clear of all content ending at R=19.05, B=10.58)
    add_circle(slide, 19.18, 10.30, 2.08, fill=C_BLUE)
    add_circle(slide, 19.54, 10.66, 1.36, fill=C_ORANGE)

    # ==================================================================
    # TOP LEFT PANEL: LOOP CEPAT (±6 detik: mengumpulkan bukti)
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.78, 10.85, 4.18
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "LOOP CEPAT  |  \u00b16 detik: mengumpulkan bukti")

    in1_l = p1_l + 0.24
    in1_w = p1_w - 0.48  # 10.37

    # 3 Horizontal Pipeline Mini-Boxes inside Loop Cepat
    b_t, b_h = 2.54, 0.84
    b1_w, b2_w, b3_w = 2.94, 2.38, 4.35
    agap = 0.35
    b1_l = in1_l
    b2_l = b1_l + b1_w + agap
    b3_l = b2_l + b2_w + agap

    # Box 1: Ping Starlink A
    add_rect(slide, b1_l, b_t, b1_w, b_h, fill=C_BLUE_SOFT, line_color=C_BLUE_LINE, line_pt=1.25, adj=0.14)
    add_rich(
        slide, b1_l + 0.16, b_t + 0.08, b1_w - 0.32, b_h - 0.16,
        [
            [("Ping Starlink A", FONT_BODY, 13.8, True, False, C_NAVY)],
            [("95 ms / 110 ms", FONT_BODY, 15.0, True, False, C_RED)],
        ],
        valign=MSO_ANCHOR.MIDDLE, space_after=2
    )
    add_arrow_tri(slide, b1_l + b1_w + agap / 2.0, b_t + b_h / 2.0, w=0.20, h=0.15, direction="right", color=C_BLUE)

    # Box 2: Batas 75 ms -> Pola 11
    add_rect(slide, b2_l, b_t, b2_w, b_h, fill=C_RED_SOFT, line_color=C_RED_LINE, line_pt=1.25, adj=0.14)
    add_rich(
        slide, b2_l + 0.16, b_t + 0.08, b2_w - 0.32, b_h - 0.16,
        [
            [("Batas: 75 ms", FONT_BODY, 13.6, False, False, C_SLATE)],
            [("Pola 11", FONT_BODY, 15.5, True, False, C_RED)],
        ],
        valign=MSO_ANCHOR.MIDDLE, space_after=2
    )
    add_arrow_tri(slide, b2_l + b2_w + agap / 2.0, b_t + b_h / 2.0, w=0.20, h=0.15, direction="right", color=C_BLUE)

    # Box 3: LLR = ln(q1/q0)
    add_rect(slide, b3_l, b_t, b3_w, b_h, fill=C_TEAL_SOFT, line_color=C_TEAL_LINE, line_pt=1.25, adj=0.14)
    add_rich(
        slide, b3_l + 0.16, b_t + 0.08, b3_w - 0.32, b_h - 0.16,
        [
            [("LLR = ln(q\u2081/q\u2080)", FONT_BODY, 13.8, True, False, C_NAVY)],
            [("+3,6334 (11) / \u22120,2877 (lain)", FONT_BODY, 14.5, True, False, C_TEAL)],
        ],
        valign=MSO_ANCHOR.MIDDLE, space_after=2
    )

    # Embedded crisp CUSUM mini-chart
    ch_t, ch_h = 3.50, 2.34
    add_rect(slide, in1_l, ch_t, in1_w, ch_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, adj=0.04)
    pw = 10.05
    ph = pw * (2.22 / 9.8)  # 2.277 -> clamp smoothly inside 2.34
    if ph > ch_h - 0.12:
        ph = ch_h - 0.12
        pw = ph * (9.8 / 2.22)
    slide.shapes.add_picture(
        str(CHART_PATH),
        Inches(in1_l + (in1_w - pw) / 2.0),
        Inches(ch_t + (ch_h - ph) / 2.0),
        width=Inches(pw), height=Inches(ph)
    )

    # ==================================================================
    # TOP RIGHT PANEL: LOOP LAMBAT (120 detik: hitung ambang)
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 11.75, 1.78, 7.30, 4.18
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "LOOP LAMBAT  |  120 detik: hitung ambang")

    in2_l = p2_l + 0.24
    in2_w = p2_w - 0.48  # 6.82
    add_rect(slide, in2_l, 2.54, in2_w, 3.30, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, adj=0.04)

    # 2x2 Parameter Table
    m_l = in2_l + 0.22
    m_w = in2_w - 0.44  # 6.38
    half_w = m_w / 2.0  # 3.19

    kv_rows = [
        (2.64, "Kapasitas sehat", "300 Mbps", "Beban trafik", "90 Mbps"),
        (3.04, "Koneksi aktif", "3.600", "Laju baru", "30/s"),
    ]
    for ry, k1, v1, k2, v2 in kv_rows:
        add_text(slide, m_l, ry, 1.95, 0.34, k1, font=FONT_BODY, size=13.5, color=C_SLATE)
        add_text(slide, m_l + 1.85, ry, 1.18, 0.34, v1, font=FONT_BODY, size=14.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)
        add_text(slide, m_l + half_w + 0.14, ry, 1.85, 0.34, k2, font=FONT_BODY, size=13.5, color=C_SLATE)
        add_text(slide, m_l + half_w + 1.85, ry, 1.32, 0.34, v2, font=FONT_BODY, size=14.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT)

    # Crisp separator
    add_line_seg(slide, m_l, 3.46, m_l + m_w, 3.46, color=C_BORDER, pt=1.1)

    # L, Exposure, Headroom equations
    add_rich(
        slide, m_l, 3.54, m_w, 0.68,
        [
            [("L = 3.600/30 = 120 s   |   Estimasi paparan = 72 s", FONT_BODY, 13.6, True, False, C_NAVY)],
            [("Headroom = (300 \u2212 90)/300 = ", FONT_BODY, 14.0, True, False, C_NAVY),
             ("70%", FONT_BODY, 14.5, True, False, C_BLUE)],
        ],
        line_spacing=1.18, space_after=3
    )

    # Proportional Headroom Bar (30% beban | 70% cadangan)
    bar_t, bar_h = 4.26, 0.38
    add_bar_segment(slide, m_l, bar_t, m_w * 0.30, bar_h, C_BLUE, "30% beban", size=12.0)
    add_bar_segment(slide, m_l + m_w * 0.30, bar_t, m_w * 0.70, bar_h, C_TEAL, "70% cadangan", size=12.5)

    # Objective label + 2 threshold boxes
    add_text(
        slide, m_l, 4.72, m_w, 0.28,
        "Fungsi objektif \u2192 ambang aktif (Pers. 8\u20139)",
        font=FONT_BODY, size=12.6, color=C_SLATE
    )

    th_t, th_h = 5.04, 0.64
    th_gap = 0.20
    th_w = (m_w - th_gap) / 2.0  # 3.09

    sh_hd = add_rect(slide, m_l, th_t, th_w, th_h, fill=C_RED_SOFT, line_color=C_RED_LINE, line_pt=1.35, adj=0.16)
    tf = sh_hd.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "h\u2193 = 8,69"
    r.font.name = FONT_BODY
    r.font.size = Pt(17.5)
    r.font.bold = True
    r.font.color.rgb = C_RED

    sh_hu = add_rect(slide, m_l + th_w + th_gap, th_t, th_w, th_h, fill=C_BLUE_SOFT, line_color=C_BLUE_LINE, line_pt=1.35, adj=0.16)
    tf = sh_hu.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "h\u2191 = 10,57"
    r.font.name = FONT_BODY
    r.font.size = Pt(17.5)
    r.font.bold = True
    r.font.color.rgb = C_BLUE

    # ==================================================================
    # COUPLING ARROWS (Loop Cepat & Loop Lambat -> KEPUTUSAN)
    # ==================================================================
    for ax_x in (p1_l + p1_w / 2.0, p2_l + p2_w / 2.0):
        add_line_seg(slide, ax_x, p1_t + p1_h, ax_x, 6.24, color=C_BLUE, pt=2.0)
        add_arrow_tri(slide, ax_x, 6.24, w=0.22, h=0.14, direction="down", color=C_BLUE)

    # ==================================================================
    # MIDDLE BAND: KEPUTUSAN (Dashed Novelty Frame + Royal Blue Banner)
    # ==================================================================
    dec_l, dec_t, dec_w, dec_h = 0.60, 6.28, 18.45, 1.16
    add_dashed_box(slide, dec_l, dec_t, dec_w, dec_h, line_color=C_BLUE, pt=2.0, adj=0.12)

    bn_l, bn_t, bn_w, bn_h = dec_l + 0.12, dec_t + 0.10, dec_w - 0.24, dec_h - 0.20
    add_rect(slide, bn_l, bn_t, bn_w, bn_h, fill=C_BLUE, adj=0.14)
    add_rect(slide, bn_l + 0.08, bn_t + 0.14, 0.12, bn_h - 0.28, fill=C_ORANGE, rounded=False)

    add_text(
        slide, bn_l + 0.36, bn_t + 0.14, 4.40, bn_h - 0.28,
        "KEPUTUSAN  |  t = 24 s",
        font=FONT_BODY, size=17.5, bold=True, color=C_GOLD_TXT, valign=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, bn_l + 4.90, bn_t + 0.12, 6.20, bn_h - 0.24,
        "S\u2193 10,61  \u2265  h\u2193 8,69",
        font=FONT_BODY, size=24.0, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )
    add_line_seg(slide, bn_l + 11.40, bn_t + 0.20, bn_l + 11.40, bn_t + bn_h - 0.20, color=C_SUB_LIGHT, pt=1.4)
    add_text(
        slide, bn_l + 11.65, bn_t + 0.12, 6.20, bn_h - 0.24,
        "SEHAT  \u2192  DIEVAKUASI",
        font=FONT_BODY, size=23.0, bold=True, color=C_GOLD_TXT, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # ==================================================================
    # LOWER ROW: 3 CHRONOLOGICAL PCC RATIO CARDS (0 s -> 24 s -> 342 s)
    # ==================================================================
    row_t, row_h = 7.66, 2.14
    card_gap = 0.48
    card_w = (18.45 - 2 * card_gap) / 3.0  # 5.83

    states = [
        (
            "0 s  |  NOMINAL", C_BLUE, C_BORDER, 1.3,
            "1 : 1 : 1", C_NAVY,
            [(1 / 3, C_BLUE, "FO"), (1 / 3, C_TEAL, "SL-A"), (1 / 3, C_ORANGE, "SL-B")],
            "Semua WAN menerima koneksi baru."
        ),
        (
            "24 s  |  EVAKUASI", C_RED, C_RED_LINE, 1.8,
            "2 : 0 : 1", C_RED,
            [(2 / 3, C_BLUE, "FO \u00d72"), (1 / 3, C_ORANGE, "SL-B")],
            "SRLG: bucket 1 \u2192 FO; 2 bucket tetap."
        ),
        (
            "342 s  |  PULIH", C_TEAL, C_TEAL_LINE, 1.6,
            "1 : 1 : 1", C_TEAL,
            [(1 / 3, C_BLUE, "FO"), (1 / 3, C_TEAL, "SL-A"), (1 / 3, C_ORANGE, "SL-B")],
            "H 70% \u2192 55%; h\u2191 diperbarui 10,59.\n37 pola 00: S\u2191 10,64 \u2265 10,59."
        ),
    ]

    for i, (tag, tag_c, brd_c, brd_pt, ratio_txt, ratio_c, segs, cap) in enumerate(states):
        cl = 0.60 + i * (card_w + card_gap)
        add_rect(slide, cl, row_t, card_w, row_h, fill=C_WHITE, line_color=brd_c, line_pt=brd_pt, adj=0.07)
        add_text(slide, cl + 0.24, row_t + 0.12, card_w - 0.48, 0.32, tag, font=FONT_BODY, size=13.5, bold=True, color=tag_c)
        add_text(slide, cl + 0.24, row_t + 0.42, card_w - 0.48, 0.48, ratio_txt, font=FONT_HEAD, size=21.0, bold=True, color=ratio_c)

        # Stacked PCC Ratio Bar
        sb_l = cl + 0.24
        sb_w = card_w - 0.48  # 5.35
        sb_t = row_t + 1.00
        sb_h = 0.44
        cur_x = sb_l
        for frac, scol, slbl in segs:
            sw = sb_w * frac
            add_bar_segment(slide, cur_x, sb_t, sw, sb_h, scol, slbl, size=13.0)
            cur_x += sw

        add_text(
            slide, cl + 0.24, row_t + 1.50, card_w - 0.48, 0.56, cap,
            font=FONT_BODY, size=12.6, color=C_SLATE, line_spacing=1.18, valign=MSO_ANCHOR.MIDDLE
        )

        # Connecting arrow between cards
        if i < 2:
            ax_mid = cl + card_w + card_gap / 2.0
            ay_mid = row_t + row_h / 2.0
            add_line_seg(slide, cl + card_w + 0.08, ay_mid, cl + card_w + card_gap - 0.14, ay_mid, color=C_BLUE, pt=2.0)
            add_arrow_tri(slide, cl + card_w + card_gap - 0.10, ay_mid, w=0.18, h=0.16, direction="right", color=C_BLUE)

    # ==================================================================
    # BOTTOM STRIP: PCC/API-SSL & NAT SESSION COMMITMENT NOTE
    # ==================================================================
    add_rect(slide, 0.60, 9.98, 18.45, 0.58, fill=C_BLUE_SOFT, line_color=C_BLUE_LINE, line_pt=1.3, adj=0.26)
    add_rich(
        slide, 0.80, 10.02, 18.05, 0.50,
        [[
            ("PCC/API-SSL: ", FONT_BODY, 14.2, True, False, C_BLUE),
            ("ubah pemetaan hanya jika berbeda \u2192 log keputusan. ", FONT_BODY, 14.2, True, False, C_NAVY),
            ("Koneksi lama tetap pada gateway awal; rasio berlaku untuk koneksi baru.", FONT_BODY, 14.2, False, False, C_NAVY),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # Speaker Notes
    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menampilkan contoh simulasi langkah demi langkah bagaimana kedua loop bekerja paralel "
        "ketika Starlink A terdegradasi sementara FO dan Starlink B tetap sehat.\n\n"
        "Pada Loop Cepat (kiri, siklus ±6 detik), ping Starlink A melonjak 95 ms dan 110 ms melampaui batas 75 ms "
        "sehingga diklasifikasikan sebagai Pola 11 dengan LLR +3,6334 (sedangkan pola lain −0,2877). "
        "Statistik degradasi S↓ terakumulasi dari 0 → 3,63 (6 s) → 7,27 (12 s) → sedikit turun 6,98 (18 s, pola 00) "
        "→ lalu melonjak ke 10,61 pada detik ke-24.\n\n"
        "Secara paralel pada Loop Lambat (kanan, tiap 120 detik), dari kapasitas sehat 300 Mbps, beban 90 Mbps (headroom 70%), "
        "3.600 koneksi aktif, dan laju koneksi baru 30/detik (umur L = 120 s, estimasi paparan 72 s), "
        "fungsi objektif menurunkan ambang aktif h↓ = 8,69 dan h↑ = 10,57.\n\n"
        "Pada t = 24 detik, S↓ (10,61) melampaui h↓ (8,69) sehingga status Starlink A berubah dari SEHAT menjadi DIEVAKUASI. "
        "Karena peta aksi sadar SRLG menghindari Starlink B, bucket 1 milik SL-A dialihkan ke FO sehingga rasio PCC berubah dari "
        "1:1:1 menjadi 2:0:1 (hanya untuk koneksi baru; koneksi lama tetap di gateway awal). Setelah kondisi membaik dan tercatat "
        "37 pola 00 berturut-turut (S↑ = 10,64 ≥ h↑ = 10,59 pada headroom 55%), pada t = 342 detik jalur pulih kembali ke rasio 1:1:1."
    )


def main():
    render_cusum_mini_chart()

    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    # Idempotent: reuse Slide 12 if already added by this script, else append new Blank slide
    if len(prs.slides) >= 12:
        target_slide = prs.slides[11]
    else:
        target_slide = prs.slides.add_slide(prs.slide_layouts[6])

    build_slide_12_simulasi(target_slide)

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Added/updated Slide 12 in {PPT_PATH} (total={len(prs.slides)} slides)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
