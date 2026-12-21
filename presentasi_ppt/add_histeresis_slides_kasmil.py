# -*- coding: utf-8 -*-
"""Populate the two empty slides (Slide 11 & Slide 12) in
presentasi_ppt/kasmil_papalia_proposal.pptx with technical explanation slides
on Histeresis Asimetris Sekuensial (matching Slide 9-10 visual design language).

Canvas size: 20.000 x 11.250 in (16:9 widescreen).
Slides 1-10 are left completely untouched.
"""
import pathlib
import shutil
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = pathlib.Path(__file__).resolve().parent
PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_updated.pptx"
ASSET_DIR = BASE_DIR / "assets_kasmil"
BACKUP_PATH = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch\kasmil_pre_edit_backup.pptx"
)

# Exact Slide 9-10 visual palette
C_NAVY = RGBColor(0x10, 0x2A, 0x43)
C_NAVY_HDR = RGBColor(0x16, 0x42, 0x66)
C_TEAL = RGBColor(0x00, 0x7F, 0x83)
C_TEAL_DARK = RGBColor(0x14, 0x7D, 0x68)
C_TEAL_BG = RGBColor(0xE6, 0xF4, 0xF4)
C_TEAL_LIGHT = RGBColor(0x7F, 0xDB, 0xDA)
C_BLUE = RGBColor(0x24, 0x73, 0xB7)
C_BLUE_BG = RGBColor(0xEE, 0xF6, 0xFC)
C_RED = RGBColor(0xB8, 0x4A, 0x40)
C_RED_BG = RGBColor(0xFD, 0xF2, 0xF2)
C_AMBER = RGBColor(0xC1, 0x83, 0x24)
C_AMBER_DARK = RGBColor(0x9A, 0x5B, 0x13)
C_AMBER_BG = RGBColor(0xFE, 0xF7, 0xEC)
C_SLATE = RGBColor(0x52, 0x67, 0x79)
C_PANEL_BG = RGBColor(0xF7, 0xFA, 0xFC)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_MAIN = "Aptos"


def clear_slide(slide):
    """Remove existing shapes on a target blank slide so re-running is idempotent."""
    for sp in list(slide.shapes):
        el = sp._element
        el.getparent().remove(el)


def add_rect(
    slide, l, t, w, h, *,
    fill=None, line_color=None, line_pt=1.25, rounded=False, adj=0.04
):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(l), Inches(t), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = adj
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_text(
    slide, l, t, w, h, text, *,
    size=16, bold=False, italic=False, color=C_NAVY,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18,
    margin=(0.04, 0.04, 0.02, 0.02)
):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_rich_paragraphs(
    slide, l, t, w, h, paragraphs, *,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.20,
    space_after=5, margin=(0.04, 0.04, 0.02, 0.02)
):
    """paragraphs: list of list of tuples (text, size, bold, italic, color)."""
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin[0])
    tf.margin_right = Inches(margin[1])
    tf.margin_top = Inches(margin[2])
    tf.margin_bottom = Inches(margin[3])
    for idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if idx < len(paragraphs) - 1:
            p.space_after = Pt(space_after)
        for txt, sz, bld, itl, col in runs:
            r = p.add_run()
            r.text = txt
            r.font.name = FONT_MAIN
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.italic = itl
            r.font.color.rgb = col
    return tb


def add_header(slide, kicker, title, subtitle):
    # Clean white background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = C_WHITE

    # Left vertical teal bar (matching Slide 10)
    add_rect(slide, 0.56, 0.36, 0.13, 1.24, fill=C_TEAL)

    # Kicker (matching Slide 9)
    add_text(
        slide, 0.85, 0.30, 18.4, 0.34, kicker,
        size=13.5, bold=True, color=C_TEAL, margin=(0, 0, 0, 0)
    )
    # Main Title
    add_text(
        slide, 0.85, 0.62, 18.4, 0.62, title,
        size=32, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
    )
    # Subtitle
    add_text(
        slide, 0.85, 1.25, 18.4, 0.42, subtitle,
        size=17.5, color=C_SLATE, margin=(0, 0, 0, 0)
    )


def add_panel(slide, l, t, w, h, header_text):
    # Outer container
    add_rect(
        slide, l, t, w, h,
        fill=C_PANEL_BG, line_color=C_BORDER, line_pt=1.25, rounded=True, adj=0.02
    )
    # Top navy header bar
    add_rect(slide, l, t, w, 0.64, fill=C_NAVY_HDR)
    add_text(
        slide, l + 0.24, t + 0.08, w - 0.48, 0.48, header_text,
        size=19, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE, margin=(0, 0, 0, 0)
    )


def add_badge(slide, l, t, w, h, text, *, fill, text_color, size=12.5):
    sh = add_rect(slide, l, t, w, h, fill=fill, rounded=True, adj=0.35)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = text_color
    return sh


def build_slide_11(slide):
    clear_slide(slide)
    add_header(
        slide,
        "PENJELASAN TEKNIS  /  METODE USULAN",
        "Histeresis Asimetris Sekuensial",
        "Pengambilan keputusan dua arah berbasis akumulasi bukti (CUSUM) dan zona penyangga dengan ambang evakuasi berbeda dari pemulihan."
    )

    # ==================================================================
    # PANEL 01 (Left): 3 Pillars + Trajectory Chart + NAT note
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.92, 11.75, 8.80
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Konsep 3 Pilar & Mekanisme Akumulasi Bukti")

    # 3 Pillar Cards side-by-side
    card_t = 2.74
    card_h = 2.28
    card_gap = 0.20
    inner_l = p1_l + 0.28
    inner_w = p1_w - 0.56  # 11.19
    card_w = (inner_w - 2 * card_gap) / 3.0  # 3.597

    pillars = [
        (
            "1. Sekuensial",
            "CUSUM Dua Arah",
            C_BLUE, C_BLUE_BG,
            [
                [("Akumulasi bukti ", 14.0, False, False, C_SLATE),
                 ("LLR lintas siklus", 14.0, True, False, C_NAVY),
                 (" (tidak reaktif 1 sampel):", 14.0, False, False, C_SLATE)],
                [("S\u2193 = max(0, S\u2193 + \u2113\u2096)  ", 13.5, True, False, C_RED),
                 ("degradasi", 12.8, False, True, C_SLATE)],
                [("S\u2191 = max(0, S\u2191 \u2212 \u2113\u2096)  ", 13.5, True, False, C_TEAL_DARK),
                 ("pemulihan", 12.8, False, True, C_SLATE)],
            ]
        ),
        (
            "2. Histeresis",
            "Zona Penyangga",
            C_AMBER, C_AMBER_BG,
            [
                [("Dua syarat transisi terpisah untuk status ", 14.0, False, False, C_SLATE),
                 ("SEHAT \u21c4 DIEVAKUASI", 14.0, True, False, C_NAVY),
                 (".", 14.0, False, False, C_SLATE)],
                [("Selama ", 14.0, False, False, C_SLATE),
                 ("S\u2193 < h\u2193", 14.0, True, False, C_NAVY),
                 (" & ", 14.0, False, False, C_SLATE),
                 ("S\u2191 < h\u2191", 14.0, True, False, C_NAVY),
                 (", status ditahan \u2192 meredam ", 14.0, False, False, C_SLATE),
                 ("flapping", 14.0, True, True, C_AMBER_DARK),
                 (".", 14.0, False, False, C_SLATE)],
            ]
        ),
        (
            "3. Asimetris",
            "Ambang h\u2191 \u2260 h\u2193",
            C_TEAL, C_TEAL_BG,
            [
                [("Evakuasi lebih cepat ", 14.0, True, False, C_RED),
                 ("(h\u2193 rendah)", 14.0, True, False, C_NAVY),
                 (" agar koneksi baru tidak masuk jalur buruk.", 14.0, False, False, C_SLATE)],
                [("Pemulihan lebih hati-hati ", 14.0, True, False, C_TEAL_DARK),
                 ("(h\u2191 > h\u2193)", 14.0, True, False, C_NAVY),
                 (" cegah kembali prematur.", 14.0, False, False, C_SLATE)],
            ]
        ),
    ]

    for idx, (title, tag, accent, tag_bg, paras) in enumerate(pillars):
        cl = inner_l + idx * (card_w + card_gap)
        add_rect(slide, cl, card_t, card_w, card_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.05)
        # Top colored accent bar
        add_rect(slide, cl + 0.04, card_t + 0.02, card_w - 0.08, 0.09, fill=accent)
        add_text(
            slide, cl + 0.16, card_t + 0.18, card_w - 0.32, 0.36, title,
            size=17.5, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
        )
        add_badge(slide, cl + 0.16, card_t + 0.54, 1.78, 0.30, tag, fill=tag_bg, text_color=accent, size=11.8)
        add_rich_paragraphs(
            slide, cl + 0.16, card_t + 0.92, card_w - 0.32, card_h - 1.00,
            paras, line_spacing=1.16, space_after=4, margin=(0, 0, 0, 0)
        )

    # Embedded crisp concept trajectory chart inside white card
    chart_box_t = 5.20
    chart_box_h = 4.54
    add_rect(
        slide, inner_l, chart_box_t, inner_w, chart_box_h,
        fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.03
    )
    img1 = ASSET_DIR / "chart_histeresis_asimetris_konsep.png"
    # Aspect ratio 9.8 / 3.85 = 2.5454 -> fit W=10.95, H=4.30
    pic_w = 10.95
    pic_h = pic_w * (3.85 / 9.8)
    pic_l = inner_l + (inner_w - pic_w) / 2.0
    pic_t = chart_box_t + (chart_box_h - pic_h) / 2.0
    slide.shapes.add_picture(str(img1), Inches(pic_l), Inches(pic_t), width=Inches(pic_w), height=Inches(pic_h))

    # Bottom teal callout inside Panel 01
    add_rect(slide, inner_l, 9.90, inner_w, 0.64, fill=C_TEAL_BG, rounded=True, adj=0.22)
    add_rich_paragraphs(
        slide, inner_l + 0.16, 9.94, inner_w - 0.32, 0.56,
        [[
            ("Aturan eksekusi: ", 13.6, True, False, C_TEAL_DARK),
            ("Transisi status mereset S\u2193 = S\u2191 = 0; perubahan rasio PCC hanya berlaku bagi ", 13.6, False, False, C_NAVY),
            ("koneksi baru", 13.6, True, False, C_NAVY),
            (" (koneksi lama tetap di NAT awal).", 13.6, False, False, C_NAVY),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=(0, 0, 0, 0)
    )

    # ==================================================================
    # PANEL 02 (Right): Comparison of 3 Decision Rules + Takeaway
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 12.65, 1.92, 6.75, 8.80
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Perbandingan 3 Aturan Keputusan")

    c2_l = p2_l + 0.28
    c2_w = p2_w - 0.56  # 6.19

    comp_cards = [
        (
            2.76, 1.92, C_RED, C_BORDER, C_RED_BG, "Heuristik", C_RED,
            "Histeresis k-Sampel Berturut",
            [
                [("Hanya menghitung kejadian beruntun tanpa menimbang bobot bukti (LLR) tiap pengamatan.", 14.0, False, False, C_SLATE)],
                [("Pra-penelitian 13 Nov: ", 13.8, True, False, C_NAVY),
                 ("55 perubahan/jam (flapping)", 13.8, True, False, C_RED),
                 (", paparan E = 6,24%.", 13.8, False, False, C_NAVY)],
            ]
        ),
        (
            4.86, 1.92, C_AMBER, C_BORDER, C_AMBER_BG, "h\u2191 = h\u2193", C_AMBER_DARK,
            "CUSUM Dua Arah Simetris",
            [
                [("Akumulasi bukti sekuensial sudah optimal, tetapi menganggap biaya salah evakuasi = salah pulih.", 14.0, False, False, C_SLATE)],
                [("Pra-penelitian 13 Nov: ", 13.8, True, False, C_NAVY),
                 ("16,9 perubahan/jam", 13.8, True, False, C_AMBER_DARK),
                 (", paparan E = 1,53%.", 13.8, False, False, C_NAVY)],
            ]
        ),
        (
            6.96, 2.16, C_TEAL, C_TEAL, C_TEAL, "Usulan", C_WHITE,
            "Histeresis Asimetris Sekuensial",
            [
                [("Menggabungkan akumulasi bukti LLR dengan pembedaan konsekuensi evakuasi vs pemulihan per-koneksi.", 14.2, False, False, C_NAVY)],
                [("Pra-penelitian 13 Nov (4\u00d7): ", 14.0, True, False, C_NAVY),
                 ("1,6 perubahan/jam", 14.0, True, False, C_TEAL_DARK),
                 (", paparan E turun ke ", 14.0, False, False, C_NAVY),
                 ("0,18%", 14.2, True, False, C_TEAL_DARK),
                 (".", 14.0, False, False, C_NAVY)],
            ]
        ),
    ]

    for ct, ch, bar_c, brd_c, bdg_bg, bdg_txt, bdg_tc, title, paras in comp_cards:
        lw = 1.8 if brd_c == C_TEAL else 1.15
        add_rect(slide, c2_l, ct, c2_w, ch, fill=C_WHITE, line_color=brd_c, line_pt=lw, rounded=True, adj=0.05)
        add_rect(slide, c2_l + 0.04, ct + 0.14, 0.10, ch - 0.28, fill=bar_c)
        add_text(
            slide, c2_l + 0.26, ct + 0.16, c2_w - 1.70, 0.40, title,
            size=16.8, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
        )
        add_badge(slide, c2_l + c2_w - 1.38, ct + 0.17, 1.22, 0.34, bdg_txt, fill=bdg_bg, text_color=bdg_tc, size=12.0)
        add_rich_paragraphs(
            slide, c2_l + 0.26, ct + 0.62, c2_w - 0.42, ch - 0.72,
            paras, line_spacing=1.18, space_after=6, margin=(0, 0, 0, 0)
        )

    # Bottom Dark Navy Key Takeaway Box
    add_rect(slide, c2_l, 9.28, c2_w, 1.26, fill=C_NAVY, rounded=True, adj=0.08)
    add_text(
        slide, c2_l + 0.22, 9.38, c2_w - 0.44, 0.30, "INTI KEUNGGULAN METODE",
        size=12.5, bold=True, color=C_TEAL_LIGHT, margin=(0, 0, 0, 0)
    )
    add_text(
        slide, c2_l + 0.22, 9.70, c2_w - 0.44, 0.74,
        "Cepat melindungi koneksi baru saat degradasi nyata, namun sabar dan stabil sebelum memulihkan jalur (tahan transien 15 detik).",
        size=13.5, color=C_WHITE, line_spacing=1.16, margin=(0, 0, 0, 0)
    )

    # Speaker Notes
    notes = (
        "Slide ini menjelaskan makna tiga kata pada metode usulan: Histeresis Asimetris Sekuensial.\n\n"
        "1. Sekuensial (CUSUM dua arah): Keputusan tidak diambil dari satu sampel ping yang bising, "
        "melainkan mengakumulasi bukti Log-Likelihood Ratio (LLR) lintas siklus pengamatan (Δt ≈ 6 detik). "
        "Statistik S↓ mengumpulkan bukti degradasi saat jalur SEHAT, sedangkan S↑ mengumpulkan bukti pemulihan saat jalur DIEVAKUASI.\n"
        "2. Histeresis: Menciptakan zona penyangga antara kondisi SEHAT dan DIEVAKUASI sehingga fluktuasi singkat "
        "(seperti transien handover Starlink 15 detik) teredam dan tidak memicu flapping.\n"
        "3. Asimetris (h↑ > h↓): Ambang evakuasi h↓ dibuat lebih rendah agar koneksi baru segera dialihkan dari jalur buruk, "
        "sedangkan ambang pemulihan h↑ dibuat lebih tinggi agar sistem tidak terburu-buru mengembalikan koneksi baru ke jalur yang belum benar-benar pulih.\n\n"
        "Pada data pra-penelitian 13 November (panel kanan), aturan k-sampel berturut memicu 55 perubahan/jam (E = 6,24%), "
        "CUSUM simetris 16,9 perubahan/jam (E = 1,53%), sedangkan CUSUM asimetris 4× menurunkannya menjadi hanya 1,6 perubahan/jam dengan paparan E = 0,18%."
    )
    slide.notes_slide.notes_text_frame.text = notes


def build_slide_12(slide):
    clear_slide(slide)
    add_header(
        slide,
        "PENJELASAN TEKNIS  /  AMBANG ADAPTIF & BUKTI PRA-PENELITIAN",
        "Mengapa Ambang Asimetris Harus Adaptif (h\u2193 dan h\u2191)?",
        "Besaran asimetri tidak ditetapkan statis (4\u00d7 atau 8\u00d7), melainkan diturunkan dari konsekuensi komitmen per-koneksi dan headroom kapasitas H."
    )

    # ==================================================================
    # PANEL 01 (Left): Asymmetric Consequences & Headroom Adaptation
    # ==================================================================
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.92, 9.35, 8.80
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Asimetri Biaya Per-Koneksi & Peran Headroom H")

    in_l = p1_l + 0.28
    in_w = p1_w - 0.56  # 8.79

    # Card 1: Evakuasi (h_down)
    add_rect(slide, in_l, 2.76, in_w, 1.88, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.05)
    add_rect(slide, in_l + 0.04, 2.90, 0.10, 1.60, fill=C_RED)
    add_text(
        slide, in_l + 0.26, 2.88, 6.20, 0.38, "Arah Evakuasi  (SEHAT \u2192 DIEVAKUASI)",
        size=16.8, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
    )
    add_badge(slide, in_l + in_w - 1.72, 2.89, 1.56, 0.34, "Ambang h\u2193", fill=C_RED_BG, text_color=C_RED, size=12.5)
    add_rich_paragraphs(
        slide, in_l + 0.26, 3.34, in_w - 0.42, 1.24,
        [
            [("\u2022 Terlambat evakuasi: ", 14.2, True, False, C_RED),
             ("koneksi baru (\u03bbw\u0394t) tertambat di jalur buruk sepanjang E[min(L, G)] akibat NAT/conntrack.", 14.2, False, False, C_NAVY)],
            [("\u2022 Salah evakuasi: ", 14.2, True, False, C_SLATE),
             ("kapasitas jalur sehat menganggur sementara \u2014 biaya kecil bila headroom H longgar.", 14.2, False, False, C_SLATE)],
        ],
        line_spacing=1.16, space_after=5, margin=(0, 0, 0, 0)
    )

    # Card 2: Pemulihan (h_up)
    add_rect(slide, in_l, 4.80, in_w, 1.88, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.05)
    add_rect(slide, in_l + 0.04, 4.94, 0.10, 1.60, fill=C_TEAL)
    add_text(
        slide, in_l + 0.26, 4.92, 6.20, 0.38, "Arah Pemulihan  (DIEVAKUASI \u2192 SEHAT)",
        size=16.8, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
    )
    add_badge(slide, in_l + in_w - 1.72, 4.93, 1.56, 0.34, "Ambang h\u2191", fill=C_TEAL_BG, text_color=C_TEAL_DARK, size=12.5)
    add_rich_paragraphs(
        slide, in_l + 0.26, 5.38, in_w - 0.42, 1.24,
        [
            [("\u2022 Salah pulih (prematur): ", 14.2, True, False, C_RED),
             ("koneksi baru kembali tertambat pada jalur yang masih rusak (konsekuensi tinggi).", 14.2, False, False, C_NAVY)],
            [("\u2022 Terlambat pulih: ", 14.2, True, False, C_AMBER_DARK),
             ("kapasitas sehat tertahan (U) meningkat \u2014 bobot \u03b2(H) membesar saat kapasitas sempit.", 14.2, False, False, C_SLATE)],
        ],
        line_spacing=1.16, space_after=5, margin=(0, 0, 0, 0)
    )

    # Loop Lambat Sub-heading
    add_text(
        slide, in_l, 6.84, in_w, 0.36,
        "Adaptasi Otomatis pada Loop Lambat (tiap 2 menit)  \u2014  H = max(0, C_sehat \u2212 B) / C_sehat",
        size=14.0, bold=True, color=C_NAVY, margin=(0, 0, 0, 0)
    )

    # Two Regime Boxes side-by-side
    reg_w = (in_w - 0.22) / 2.0  # 4.285
    reg_t = 7.26
    reg_h = 2.16

    # Regime A: Headroom Longgar
    add_rect(slide, in_l, reg_t, reg_w, reg_h, fill=C_TEAL_BG, line_color=C_TEAL, line_pt=1.35, rounded=True, adj=0.06)
    add_text(
        slide, in_l + 0.18, reg_t + 0.14, reg_w - 0.36, 0.38,
        "Headroom H Longgar (Jam Normal)",
        size=15.2, bold=True, color=C_TEAL_DARK, margin=(0, 0, 0, 0)
    )
    add_rich_paragraphs(
        slide, in_l + 0.18, reg_t + 0.58, reg_w - 0.36, reg_h - 0.68,
        [
            [("\u2022 Bobot kelangkaan \u03b2(H) kecil.", 13.8, False, False, C_NAVY)],
            [("\u2022 ", 13.8, False, False, C_NAVY),
             ("h\u2193 rendah, h\u2191 tinggi", 13.8, True, False, C_TEAL_DARK),
             (" \u2192 asimetri besar.", 13.8, False, False, C_NAVY)],
            [("\u2022 Prioritas: proteksi cepat & cegah pemulihan prematur.", 13.8, False, False, C_SLATE)],
        ],
        line_spacing=1.18, space_after=4, margin=(0, 0, 0, 0)
    )

    # Regime B: Headroom Sempit
    reg2_l = in_l + reg_w + 0.22
    add_rect(slide, reg2_l, reg_t, reg_w, reg_h, fill=C_AMBER_BG, line_color=C_AMBER, line_pt=1.35, rounded=True, adj=0.06)
    add_text(
        slide, reg2_l + 0.18, reg_t + 0.14, reg_w - 0.36, 0.38,
        "Headroom H Sempit (Jam Sibuk)",
        size=15.2, bold=True, color=C_AMBER_DARK, margin=(0, 0, 0, 0)
    )
    add_rich_paragraphs(
        slide, reg2_l + 0.18, reg_t + 0.58, reg_w - 0.36, reg_h - 0.68,
        [
            [("\u2022 Beban puncak 174 Mbps > maks FO 82 Mbps.", 13.8, False, False, C_NAVY)],
            [("\u2022 \u03b2(H) membesar \u2192 ", 13.8, False, False, C_NAVY),
             ("h\u2193 naik, h\u2191 turun", 13.8, True, False, C_AMBER_DARK),
             (".", 13.8, False, False, C_NAVY)],
            [("\u2022 Asimetri mengecil otomatis agar kapasitas sehat tidak tertahan.", 13.8, False, False, C_SLATE)],
        ],
        line_spacing=1.18, space_after=4, margin=(0, 0, 0, 0)
    )

    # Bottom Mechanism Pill inside Panel 01
    add_rect(slide, in_l, 9.62, in_w, 0.88, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.14)
    add_rich_paragraphs(
        slide, in_l + 0.20, 9.68, in_w - 0.40, 0.76,
        [
            [("Mekanisme matematis: ", 14.0, True, False, C_TEAL_DARK),
             ("\u03b2(H) = \u03b2\u2080 / (H + \u03b5)", 14.0, True, False, C_NAVY),
             (" berada di pembilang h\u2193 dan penyebut h\u2191.", 14.0, False, False, C_NAVY)],
            [("Saat headroom menipis, rasio h\u2191/h\u2193 mengecil otomatis dari fungsi objektif tanpa penyetelan manual.", 13.6, False, True, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=2, margin=(0, 0, 0, 0)
    )

    # ==================================================================
    # PANEL 02 (Right): Preliminary Data Chart + Synthesis
    # ==================================================================
    p2_l, p2_t, p2_w, p2_h = 10.25, 1.92, 9.15, 8.80
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Bukti Pra-Penelitian: Rasio Tetap Tidak Cukup")

    in2_l = p2_l + 0.28
    in2_w = p2_w - 0.56  # 8.59

    # Chart card
    ch_t = 2.74
    ch_h = 5.56
    add_rect(slide, in2_l, ch_t, in2_w, ch_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.15, rounded=True, adj=0.03)
    img2 = ASSET_DIR / "chart_bukti_pra_penelitian_adaptif.png"
    # Aspect ratio 8.4 / 5.55 = 1.5135 -> fit W=8.08, H=5.34
    pw2 = 8.08
    ph2 = pw2 * (5.55 / 8.4)
    pl2 = in2_l + (in2_w - pw2) / 2.0
    pt2 = ch_t + (ch_h - ph2) / 2.0
    slide.shapes.add_picture(str(img2), Inches(pl2), Inches(pt2), width=Inches(pw2), height=Inches(ph2))

    # Bottom Synthesis Box inside Panel 02
    add_rect(slide, in2_l, 8.48, in2_w, 2.04, fill=C_TEAL_BG, line_color=C_TEAL, line_pt=1.35, rounded=True, adj=0.07)
    add_text(
        slide, in2_l + 0.22, 8.58, in2_w - 0.44, 0.32,
        "KESIMPULAN: DASAR KEBARUAN AMBANG ADAPTIF",
        size=13.2, bold=True, color=C_TEAL_DARK, margin=(0, 0, 0, 0)
    )
    add_rich_paragraphs(
        slide, in2_l + 0.22, 8.94, in2_w - 0.44, 1.48,
        [
            [("\u2022 Degradasi nyata (13 Nov): ", 13.6, True, False, C_NAVY),
             ("asimetri 4\u00d7 menekan E (1,53% \u2192 0,18%) & flapping (16,9 \u2192 1,6/jam).", 13.6, False, False, C_NAVY)],
            [("\u2022 Episode singkat (25 Nov): ", 13.6, True, False, C_NAVY),
             ("asimetri tetap 8\u00d7 menahan ", 13.6, False, False, C_NAVY),
             ("21% kapasitas sehat", 13.6, True, False, C_RED),
             (" dengan perbaikan E tipis.", 13.6, False, False, C_NAVY)],
            [("\u2022 Solusi usulan: ", 13.6, True, False, C_TEAL_DARK),
             ("ambang adaptif memilih titik pertukaran E\u2013U\u2013F optimal sesuai kondisi jaringan.", 13.6, True, False, C_NAVY)],
        ],
        line_spacing=1.15, space_after=4, margin=(0, 0, 0, 0)
    )

    # Speaker Notes
    notes = (
        "Slide ini menjawab pertanyaan kritis penguji: mengapa ambang h↓ dan h↑ tidak ditetapkan statis saja, misalnya selalu 4× atau 8×?\n\n"
        "Di sisi kiri, kedua arah transisi memiliki struktur biaya yang tidak simetris akibat komitmen per-koneksi (NAT/conntrack). "
        "Keterlambatan evakuasi dan pemulihan prematur sama-sama menambatkan koneksi baru di jalur rusak sepanjang umur koneksi. "
        "Sebaliknya, salah evakuasi dan keterlambatan pemulihan menahan kapasitas jalur sehat — kerugian yang kecil saat headroom H longgar, "
        "tetapi besar saat jam sibuk (pada data 25 November, beban puncak 174 Mbps jauh melebihi kapasitas maksimum teramati FO 82 Mbps).\n\n"
        "Karena bobot kelangkaan β(H) = β₀/(H + ε) berada di pembilang h↓ sekaligus penyebut h↑, saat headroom menipis, h↓ otomatis naik dan h↑ turun, "
        "sehingga rasio asimetri mengecil sendiri tanpa penyetelan manual.\n\n"
        "Di sisi kanan, data studi pendahuluan membuktikan hal ini: pada sesi 13 November asimetri 4× sangat efektif menurunkan paparan E menjadi 0,18% "
        "dan flapping menjadi 1,6×/jam. Namun pada sesi 25 November yang didominasi episode singkat (~4 detik), asimetri tetap 8× menahan 21% kapasitas sehat "
        "padahal perbaikan E hanya 0,17%. Inilah alasan ambang harus diturunkan secara adaptif dari fungsi objektif dan kondisi operasional."
    )
    slide.notes_slide.notes_text_frame.text = notes


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    # Safety backup to scratch before editing
    BACKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(PPT_PATH))
    if len(prs.slides) < 12:
        raise RuntimeError(f"Expected 12 slides, found {len(prs.slides)}")

    build_slide_11(prs.slides[10])
    build_slide_12(prs.slides[11])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Updated {PPT_PATH} (Slides 11 & 12 populated)")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: Target file open in PowerPoint; saved to {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
