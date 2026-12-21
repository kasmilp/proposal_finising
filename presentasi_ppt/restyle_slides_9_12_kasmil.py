# -*- coding: utf-8 -*-
"""Restyle Slides 9, 10, 11, and 12 of presentasi_ppt/kasmil_papalia_proposal.pptx
to match the exact visual identity of Slides 1-8:
  - UNHAS Royal Blue (#004AAD) + Warm Orange (#FBA319) palette
  - Top-left double-circle branding motif (Slide 3 signature)
  - Bold uppercase Garet Bold titles + Arimo clean body typography
  - UNHAS emblem at top-right (Slide 5 & Slide 7 placement)
  - Clean white/slate cards (#D2DEE4 borders) with #004AAD panel headers
  - Subtle bottom-right Royal Blue / Orange corner ornament (zero overlap)

Slides 1-8 are preserved 100% untouched.
Reads via a safe temporary copy so even if PowerPoint holds the source open, reading
succeeds cleanly; saves back to PPT_PATH if writable, else to FALLBACK_PATH.
"""
import pathlib
import shutil
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = pathlib.Path(__file__).resolve().parent
PPT_PATH = BASE_DIR / "kasmil_papalia_proposal.pptx"
FALLBACK_PATH = BASE_DIR / "kasmil_papalia_proposal_seragam.pptx"
ASSET_DIR = BASE_DIR / "assets_kasmil"
LOGO_PATH = BASE_DIR / "assets_magister_unhas" / "logo_unhas.png"
SCRATCH_DIR = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch"
)
READ_COPY = SCRATCH_DIR / "kasmil_read_src.pptx"
BACKUP_PATH = SCRATCH_DIR / "kasmil_pre_restyle_9_12_backup.pptx"

# ======================================================================
# Exact Slide 1-8 UNHAS Royal Blue + Warm Orange Palette
# ======================================================================
C_BLUE = RGBColor(0x00, 0x4A, 0xAD)
C_BLUE_DARK = RGBColor(0x00, 0x35, 0x80)
C_BLUE_SOFT = RGBColor(0xEE, 0xF5, 0xFF)
C_BLUE_LINE = RGBColor(0xBF, 0xDB, 0xFE)
C_ORANGE = RGBColor(0xFB, 0xA3, 0x19)
C_ORANGE_DARK = RGBColor(0xB4, 0x53, 0x09)
C_ORANGE_SOFT = RGBColor(0xFF, 0xF7, 0xE6)
C_ORANGE_LINE = RGBColor(0xF6, 0xCE, 0x86)
C_TEAL = RGBColor(0x0D, 0x94, 0x88)
C_TEAL_SOFT = RGBColor(0xEB, 0xFA, 0xF8)
C_TEAL_LINE = RGBColor(0x99, 0xE2, 0xD9)
C_RED = RGBColor(0xC6, 0x28, 0x28)
C_RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
C_RED_LINE = RGBColor(0xF5, 0xB8, 0xB8)
C_NAVY = RGBColor(0x10, 0x28, 0x3C)
C_SLATE = RGBColor(0x47, 0x55, 0x69)
C_PANEL = RGBColor(0xF8, 0xFA, 0xFC)
C_BORDER = RGBColor(0xD2, 0xDE, 0xE4)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_GOLD_TXT = RGBColor(0xFF, 0xD5, 0x7E)
C_SUB_LIGHT = RGBColor(0xDB, 0xEA, 0xFE)

FONT_HEAD = "Garet Bold"
FONT_BODY = "Arimo"


def clear_slide(slide):
    for sp in list(slide.shapes):
        el = sp._element
        el.getparent().remove(el)


def add_rect(
    slide, l, t, w, h, *,
    fill=None, line_color=None, line_pt=1.25, rounded=True, adj=0.05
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


def add_circle(slide, l, t, d, *, fill, line_color=None, line_pt=1.0):
    sh = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(l), Inches(t), Inches(d), Inches(d))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_arrow_tri(slide, cx, cy, w=0.26, h=0.16, direction="down", color=C_BLUE):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ISOSCELES_TRIANGLE,
        Inches(cx - w / 2.0), Inches(cy - h / 2.0), Inches(w), Inches(h)
    )
    rot_map = {"up": 0, "right": 90, "down": 180, "left": 270}
    sh.rotation = rot_map[direction]
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_line_seg(slide, x1, y1, x2, y2, *, color=C_BLUE, pt=2.0):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(pt)
    conn.shadow.inherit = False
    return conn


def add_text(
    slide, l, t, w, h, text, *,
    font=FONT_BODY, size=16, bold=False, italic=False, color=C_NAVY,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.16
):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_rich(
    slide, l, t, w, h, paragraphs, *,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18, space_after=4
):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    for idx, runs in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        if idx < len(paragraphs) - 1:
            p.space_after = Pt(space_after)
        for txt, font, sz, bld, itl, col in runs:
            r = p.add_run()
            r.text = txt
            r.font.name = font
            r.font.size = Pt(sz)
            r.font.bold = bld
            r.font.italic = itl
            r.font.color.rgb = col
    return tb


def add_badge(slide, l, t, w, h, text, *, fill, text_color, size=12.0):
    sh = add_rect(slide, l, t, w, h, fill=fill, rounded=True, adj=0.38)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = text_color
    return sh


def add_num_circle(slide, l, t, d, num_str, *, fill=C_ORANGE, text_color=C_WHITE, size=16):
    sh = add_circle(slide, l, t, d, fill=fill)
    tf = sh.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = num_str
    r.font.name = FONT_BODY
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = text_color
    return sh


def add_unhas_chrome(slide, title_upper, subtitle, tag_label="PENJELASAN TEKNIS"):
    """Apply exact Slide 1-8 UNHAS visual chrome:
    - White background
    - Top-left Orange + Royal Blue circles (Slide 3 motif)
    - Uppercase Garet Bold title + Arimo subtitle + subtle orange tag
    - UNHAS logo at top-right (Slide 5/7 placement)
    - Subtle bottom-right Royal Blue / Orange corner accent (clear of content)
    """
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_WHITE

    # Top-left Slide 3 double-circle signature
    add_circle(slide, 0.34, 0.30, 0.80, fill=C_ORANGE)
    add_circle(slide, 1.28, 0.30, 0.80, fill=C_BLUE)

    # Small orange tag pill above/beside or clean inline kicker
    add_text(
        slide, 2.34, 0.22, 15.2, 0.30, tag_label,
        font=FONT_BODY, size=12.5, bold=True, color=C_ORANGE_DARK
    )
    # Main uppercase Garet Bold title (matching Slides 2-7)
    add_text(
        slide, 2.34, 0.50, 15.4, 0.64, title_upper,
        font=FONT_HEAD, size=31, bold=True, color=C_NAVY
    )
    # Subtitle
    add_text(
        slide, 2.34, 1.18, 15.4, 0.42, subtitle,
        font=FONT_BODY, size=16.5, color=C_SLATE
    )

    # UNHAS Logo at top-right (matching Slide 5 & Slide 7 proportions)
    if LOGO_PATH.exists():
        slide.shapes.add_picture(
            str(LOGO_PATH), Inches(18.14), Inches(0.22), width=Inches(1.28), height=Inches(1.53)
        )

    # Subtle bottom-right corner flourish (tucked safely beyond panel right=19.05, bottom=10.68)
    add_circle(slide, 19.16, 10.28, 2.10, fill=C_BLUE)
    add_circle(slide, 19.52, 10.64, 1.38, fill=C_ORANGE)


def add_panel(slide, l, t, w, h, header_text):
    add_rect(slide, l, t, w, h, fill=C_PANEL, line_color=C_BORDER, line_pt=1.3, rounded=True, adj=0.02)
    add_rect(slide, l, t, w, 0.64, fill=C_BLUE, rounded=False)
    # Subtle warm orange accent line at bottom of header bar
    add_rect(slide, l, t + 0.61, w, 0.04, fill=C_ORANGE, rounded=False)
    add_text(
        slide, l + 0.24, t + 0.07, w - 0.48, 0.48, header_text,
        font=FONT_BODY, size=18.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE
    )


# ======================================================================
# SLIDE 9: CARA KERJA PCC (PER CONNECTION CLASSIFIER)
# ======================================================================
def build_slide_9(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "CARA KERJA PCC (PER CONNECTION CLASSIFIER)",
        "Klasifikasi koneksi berbasis hash untuk pembagian beban tiga jalur ISP pada Router MikroTik.",
        tag_label="PENJELASAN TEKNIS  /  PCC MIKROTIK"
    )

    # Left Panel: Visual Diagram of Hash mod 3 -> Buckets -> 3 WANs
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 10.60, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Visualisasi Pembagian Koneksi Berbasis Hash")

    in_l = p1_l + 0.34
    in_w = p1_w - 0.68  # 9.92
    gap_wan = 0.34
    wan_w = (in_w - 2 * gap_wan) / 3.0  # 3.08

    # Top row: 3 ISP cards
    wan_t = 2.84
    wan_h = 1.24
    wans = [
        ("Fiber Optic", "\u2248 33,3%", C_BLUE, C_BLUE_SOFT, C_BLUE_LINE),
        ("Starlink A", "\u2248 33,3%", C_TEAL, C_TEAL_SOFT, C_TEAL_LINE),
        ("Starlink B", "\u2248 33,3%", C_ORANGE_DARK, C_ORANGE_SOFT, C_ORANGE_LINE),
    ]
    wan_cxs = []
    for i, (name, pct, col, bg_c, ln_c) in enumerate(wans):
        wl = in_l + i * (wan_w + gap_wan)
        wan_cxs.append(wl + wan_w / 2.0)
        add_rect(slide, wl, wan_t, wan_w, wan_h, fill=bg_c, line_color=col, line_pt=1.8, adj=0.12)
        add_text(
            slide, wl + 0.10, wan_t + 0.16, wan_w - 0.20, 0.44, name,
            font=FONT_BODY, size=18.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER
        )
        add_text(
            slide, wl + 0.10, wan_t + 0.66, wan_w - 0.20, 0.40, pct,
            font=FONT_BODY, size=18.0, bold=True, color=col, align=PP_ALIGN.CENTER
        )

    # Middle box: Router MikroTik container
    rtr_l = in_l
    rtr_t = 4.72
    rtr_w = in_w
    rtr_h = 3.24
    add_rect(slide, rtr_l, rtr_t, rtr_w, rtr_h, fill=C_WHITE, line_color=C_BLUE, line_pt=2.2, adj=0.05)

    # 3 Buckets inside Router (top row inside Router)
    bkt_t = 5.04
    bkt_h = 0.78
    bkt_w = 2.66
    bkt_labels = [
        ("Bucket 0 (3/0)", C_BLUE, C_BLUE_SOFT),
        ("Bucket 1 (3/1)", C_TEAL, C_TEAL_SOFT),
        ("Bucket 2 (3/2)", C_ORANGE_DARK, C_ORANGE_SOFT),
    ]
    for cx, (blbl, col, bg_c) in zip(wan_cxs, bkt_labels):
        bl = cx - bkt_w / 2.0
        add_rect(slide, bl, bkt_t, bkt_w, bkt_h, fill=bg_c, line_color=col, line_pt=1.6, adj=0.14)
        add_text(
            slide, bl + 0.08, bkt_t + 0.16, bkt_w - 0.16, 0.46, blbl,
            font=FONT_BODY, size=16.5, bold=True, color=C_NAVY,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
        )
        # Upward arrow from Bucket -> ISP
        add_line_seg(slide, cx, bkt_t, cx, wan_t + wan_h + 0.14, color=C_NAVY, pt=2.0)
        add_arrow_tri(slide, cx, wan_t + wan_h + 0.12, w=0.22, h=0.16, direction="up", color=C_NAVY)

    # PCC Hash bar inside Router
    hash_w = 6.20
    hash_h = 0.72
    hash_l = rtr_l + (rtr_w - hash_w) / 2.0
    hash_t = 6.42
    add_rect(slide, hash_l, hash_t, hash_w, hash_h, fill=C_BLUE, adj=0.16)
    add_text(
        slide, hash_l + 0.16, hash_t + 0.10, hash_w - 0.32, 0.52,
        "PCC: Hash mod 3",
        font=FONT_BODY, size=19, bold=True, color=C_WHITE,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # Arrows UP from PCC Hash bar -> 3 Buckets (FIXED direction: upward!)
    mid_y = (hash_t + bkt_t + bkt_h) / 2.0  # 6.12
    cx_mid = wan_cxs[1]
    add_line_seg(slide, cx_mid, hash_t, cx_mid, mid_y, color=C_NAVY, pt=2.0)
    add_line_seg(slide, wan_cxs[0], mid_y, wan_cxs[2], mid_y, color=C_NAVY, pt=2.0)
    for cx in wan_cxs:
        add_line_seg(slide, cx, mid_y, cx, bkt_t + bkt_h + 0.14, color=C_NAVY, pt=2.0)
        add_arrow_tri(slide, cx, bkt_t + bkt_h + 0.12, w=0.20, h=0.14, direction="up", color=C_NAVY)

    # Router MikroTik label at bottom inside Router box
    add_text(
        slide, rtr_l, 7.34, rtr_w, 0.44, "Router MikroTik",
        font=FONT_BODY, size=18.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER
    )

    # Upward arrow from incoming connections -> Router MikroTik
    add_line_seg(slide, cx_mid, 8.66, cx_mid, rtr_t + rtr_h + 0.14, color=C_BLUE, pt=2.4)
    add_arrow_tri(slide, cx_mid, rtr_t + rtr_h + 0.12, w=0.26, h=0.18, direction="up", color=C_BLUE)

    # Bottom incoming 9 numbered connections (1..9 color-coded mod 3)
    sq_d = 0.68
    sq_gap = 0.24
    tot_sq_w = 9 * sq_d + 8 * sq_gap  # 8.04
    sq_x0 = p1_l + (p1_w - tot_sq_w) / 2.0
    sq_t = 8.76
    mod_styles = [
        (C_BLUE, C_BLUE_SOFT),       # 1, 4, 7 -> FO
        (C_TEAL, C_TEAL_SOFT),       # 2, 5, 8 -> SL-A
        (C_ORANGE_DARK, C_ORANGE_SOFT),  # 3, 6, 9 -> SL-B
    ]
    for n in range(1, 10):
        col, bg_c = mod_styles[(n - 1) % 3]
        sl = sq_x0 + (n - 1) * (sq_d + sq_gap)
        sh = add_rect(slide, sl, sq_t, sq_d, sq_d, fill=bg_c, line_color=col, line_pt=1.6, adj=0.16)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(n)
        r.font.name = FONT_BODY
        r.font.size = Pt(16.5)
        r.font.bold = True
        r.font.color.rgb = C_NAVY

    # Incoming connections banner
    add_rect(slide, in_l + 0.40, 9.60, in_w - 0.80, 0.46, fill=C_BLUE_SOFT, rounded=True, adj=0.24)
    add_text(
        slide, in_l + 0.40, 9.64, in_w - 0.80, 0.38, "Koneksi baru pelanggan",
        font=FONT_BODY, size=16.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )
    add_text(
        slide, in_l, 10.12, in_w, 0.36, "Dikelompokkan secara deterministik berdasarkan hasil hash atribut koneksi.",
        font=FONT_BODY, size=14.0, color=C_SLATE, align=PP_ALIGN.CENTER
    )

    # Right Panel: 3 Numbered Steps + Takeaway Banner
    p2_l, p2_t, p2_w, p2_h = 11.50, 1.90, 7.55, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Bagaimana PCC Membagi Koneksi?")

    r_l = p2_l + 0.30
    r_w = p2_w - 0.60  # 6.95

    steps = [
        ("1", C_ORANGE, "Ambil atribut koneksi",
         "IP sumber, IP tujuan, dan port (sesuai parameter classifier pada aturan mangle)."),
        ("2", C_BLUE, "Hitung hash dan remainder",
         "r = H(atribut koneksi) mod 3\nMenghasilkan indeks kelompok 0, 1, atau 2."),
        ("3", C_ORANGE, "Pilih bucket dan gateway",
         "0 \u2192 Fiber Optic  |  1 \u2192 Starlink A\n2 \u2192 Starlink B (ditandai routing-mark)."),
    ]
    st_y = 2.86
    st_h = 1.62
    st_gap = 0.22
    for num, c_fill, head, body in steps:
        add_rect(slide, r_l, st_y, r_w, st_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.08)
        add_num_circle(slide, r_l + 0.22, st_y + 0.48, 0.64, num, fill=c_fill, size=18)
        add_rich(
            slide, r_l + 1.06, st_y + 0.18, r_w - 1.24, st_h - 0.32,
            [
                [(head, FONT_BODY, 17.5, True, False, C_NAVY)],
                [(body, FONT_BODY, 14.8, False, False, C_SLATE)],
            ],
            valign=MSO_ANCHOR.MIDDLE, line_spacing=1.20, space_after=4
        )
        st_y += st_h + st_gap

    # Bottom Royal Blue Banner with Orange Accent Strip (exact Slide 2 & Slide 5 style!)
    bn_t = 8.60
    bn_h = 1.76
    add_rect(slide, r_l, bn_t, r_w, bn_h, fill=C_BLUE, adj=0.08)
    add_rect(slide, r_l + 0.06, bn_t + 0.18, 0.12, bn_h - 0.36, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.36, bn_t + 0.18, r_w - 0.56, bn_h - 0.32,
        [
            [("CATATAN PENTING RASIO PCC", FONT_BODY, 12.2, True, False, C_GOLD_TXT)],
            [("Rasio 1 : 1 : 1 \u2248 33,3% per WAN", FONT_BODY, 19.5, True, False, C_WHITE)],
            [("Menyatakan proporsi jumlah koneksi baru yang diharapkan, bukan jaminan bandwidth terbagi rata setiap saat.", FONT_BODY, 14.2, False, False, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=4
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menjelaskan mekanisme dasar PCC (Per Connection Classifier) pada Router MikroTik.\n\n"
        "Setiap kali koneksi baru datang dari pelanggan, router mengambil atribut koneksi (IP sumber, IP tujuan, dan port), "
        "menghitung nilai hash, lalu mengambil sisa pembagian modulo N (pada konfigurasi nominal N = 3). "
        "Sisa 0 diarahkan ke Bucket 0 (Fiber Optic), sisa 1 ke Bucket 1 (Starlink A), dan sisa 2 ke Bucket 2 (Starlink B).\n\n"
        "Dengan demikian rasio 1:1:1 membagi sekitar 33,3% jumlah koneksi baru ke masing-masing ISP — "
        "bukan jaminan bandwidth merata karena besar trafik tiap koneksi berbeda."
    )


# ======================================================================
# SLIDE 10: PCC PADA MIKROTIK — NORMAL VS DEGRADASI
# ======================================================================
def build_slide_10(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "PCC PADA MIKROTIK: NORMAL VS DEGRADASI",
        "Klasifikasi berbasis hash pada kondisi normal dan penyesuaian rasio saat salah satu jalur terdegradasi.",
        tag_label="PENJELASAN TEKNIS  /  PCC MIKROTIK"
    )

    # Left Panel: 01 | Cara Kerja PCC (Flow)
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 10.60, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Alur Klasifikasi PCC pada Kondisi Normal")

    in_l = p1_l + 0.34
    in_w = p1_w - 0.68  # 9.92
    cx = p1_l + p1_w / 2.0

    # Box 1: Koneksi baru pelanggan
    add_rect(slide, in_l + 1.10, 2.80, in_w - 2.20, 1.06, fill=C_WHITE, line_color=C_BORDER, line_pt=1.4, adj=0.14)
    add_rich(
        slide, in_l + 1.26, 2.86, in_w - 2.52, 0.94,
        [
            [("Koneksi Baru Pelanggan", FONT_BODY, 18.5, True, False, C_NAVY)],
            [("Atribut: IP sumber, IP tujuan, dan port (classifier)", FONT_BODY, 14.5, False, False, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=3
    )

    # Arrow down 1 -> 2
    add_line_seg(slide, cx, 3.86, cx, 4.18, color=C_BLUE, pt=2.0)
    add_arrow_tri(slide, cx, 4.22, w=0.24, h=0.16, direction="down", color=C_BLUE)

    # Box 2: Hash calculation
    add_rect(slide, in_l, 4.34, in_w, 1.12, fill=C_BLUE_SOFT, line_color=C_BLUE, line_pt=1.6, adj=0.12)
    add_rich(
        slide, in_l + 0.20, 4.40, in_w - 0.40, 1.00,
        [
            [("Hash atribut koneksi \u2192 sisa pembagian (remainder)", FONT_BODY, 17.5, True, False, C_BLUE)],
            [("r = H(atribut koneksi) mod N    |    Konfigurasi nominal N = 3", FONT_BODY, 15.2, True, False, C_NAVY)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=4
    )

    # Split arrows down to 3 buckets
    b_gap = 0.28
    b_w = (in_w - 2 * b_gap) / 3.0  # 3.12
    b_cxs = [in_l + i * (b_w + b_gap) + b_w / 2.0 for i in range(3)]
    split_y = 5.74
    add_line_seg(slide, cx, 5.46, cx, split_y, color=C_NAVY, pt=2.0)
    add_line_seg(slide, b_cxs[0], split_y, b_cxs[2], split_y, color=C_NAVY, pt=2.0)
    for bcx in b_cxs:
        add_line_seg(slide, bcx, split_y, bcx, 6.02, color=C_NAVY, pt=2.0)
        add_arrow_tri(slide, bcx, 6.06, w=0.20, h=0.14, direction="down", color=C_NAVY)

    # 3 Bucket cards
    b_t = 6.18
    b_h = 1.62
    buckets = [
        ("Bucket 0  \u2022  3/0", "Fiber Optic", "\u2248 33,3%", C_BLUE),
        ("Bucket 1  \u2022  3/1", "Starlink A", "\u2248 33,3%", C_TEAL),
        ("Bucket 2  \u2022  3/2", "Starlink B", "\u2248 33,3%", C_ORANGE),
    ]
    for i, (sub, name, pct, top_c) in enumerate(buckets):
        bl = in_l + i * (b_w + b_gap)
        add_rect(slide, bl, b_t, b_w, b_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.35, adj=0.08)
        add_rect(slide, bl + 0.04, b_t + 0.02, b_w - 0.08, 0.11, fill=top_c, rounded=False)
        txt_c = C_ORANGE_DARK if top_c == C_ORANGE else top_c
        add_rich(
            slide, bl + 0.10, b_t + 0.22, b_w - 0.20, b_h - 0.28,
            [
                [(sub, FONT_BODY, 13.8, False, False, C_SLATE)],
                [(name, FONT_BODY, 18.0, True, False, C_NAVY)],
                [(pct, FONT_BODY, 16.5, True, False, txt_c)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=4
        )

    # Arrow down from buckets -> Connection mark
    add_line_seg(slide, cx, b_t + b_h, cx, 8.10, color=C_NAVY, pt=2.0)
    add_arrow_tri(slide, cx, 8.14, w=0.22, h=0.14, direction="down", color=C_NAVY)

    # Box 4: Connection mark -> Routing mark -> Gateway
    add_rect(slide, in_l, 8.26, in_w, 1.38, fill=C_WHITE, line_color=C_BLUE, line_pt=1.5, adj=0.10)
    add_rich(
        slide, in_l + 0.22, 8.34, in_w - 0.44, 1.22,
        [
            [("Connection mark  \u2192  Routing mark  \u2192  Gateway", FONT_BODY, 17.5, True, False, C_NAVY)],
            [("NAT / conntrack mempertahankan jalur koneksi aktif tetap pada gateway awal.", FONT_BODY, 14.8, False, False, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, space_after=4
    )

    add_text(
        slide, in_l, 9.88, in_w, 0.46,
        "Rasio adalah proporsi koneksi baru yang diharapkan, bukan jaminan bandwidth merata.",
        font=FONT_BODY, size=14.0, italic=True, color=C_SLATE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # Right Panel: 02 | Saat Starlink A Terdegradasi
    p2_l, p2_t, p2_w, p2_h = 11.50, 1.90, 7.55, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Saat Starlink A Terdegradasi")

    r_l = p2_l + 0.30
    r_w = p2_w - 0.60  # 6.95

    # Card A: PCC Statis 1:1:1
    c1_t = 2.82
    c1_h = 2.38
    add_rect(slide, r_l, c1_t, r_w, c1_h, fill=C_WHITE, line_color=C_RED_LINE, line_pt=1.5, adj=0.07)
    add_text(
        slide, r_l + 0.24, c1_t + 0.18, 4.0, 0.44, "PCC Statis",
        font=FONT_BODY, size=19.0, bold=True, color=C_RED
    )
    add_text(
        slide, r_l + r_w - 2.30, c1_t + 0.18, 2.06, 0.44, "1 : 1 : 1",
        font=FONT_BODY, size=20.0, bold=True, color=C_RED, align=PP_ALIGN.RIGHT
    )
    # 3 equal stacked bars
    bar_l = r_l + 0.24
    bar_w = r_w - 0.48  # 6.47
    bar_t = c1_t + 0.80
    bar_h = 0.62
    seg_w = bar_w / 3.0
    for idx, (col, lbl) in enumerate([(C_BLUE, "33%"), (C_RED, "33%"), (C_ORANGE, "33%")]):
        sh = add_rect(slide, bar_l + idx * seg_w, bar_t, seg_w, bar_h, fill=col, rounded=False)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = lbl
        r.font.name = FONT_BODY
        r.font.size = Pt(15.5)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    add_text(
        slide, r_l + 0.24, c1_t + 1.60, r_w - 0.48, 0.62,
        "Koneksi baru tetap dialokasikan ke jalur Starlink A yang sedang buruk (buta kualitas).",
        font=FONT_BODY, size=14.8, color=C_SLATE, line_spacing=1.18
    )

    # Card B: Metode Usulan 2:0:1
    c2_t = 5.44
    c2_h = 2.38
    add_rect(slide, r_l, c2_t, r_w, c2_h, fill=C_WHITE, line_color=C_BLUE, line_pt=1.8, adj=0.07)
    add_text(
        slide, r_l + 0.24, c2_t + 0.18, 4.0, 0.44, "Metode Usulan",
        font=FONT_BODY, size=19.0, bold=True, color=C_BLUE
    )
    add_text(
        slide, r_l + r_w - 2.30, c2_t + 0.18, 2.06, 0.44, "2 : 0 : 1",
        font=FONT_BODY, size=20.0, bold=True, color=C_BLUE, align=PP_ALIGN.RIGHT
    )
    bar2_t = c2_t + 0.80
    for sl_x, sw, col, lbl in [
        (bar_l, bar_w * 2 / 3.0, C_BLUE, "67%  (FO)"),
        (bar_l + bar_w * 2 / 3.0, bar_w / 3.0, C_ORANGE, "33%"),
    ]:
        sh = add_rect(slide, sl_x, bar2_t, sw, bar_h, fill=col, rounded=False)
        tf = sh.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = lbl
        r.font.name = FONT_BODY
        r.font.size = Pt(15.5)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    add_text(
        slide, r_l + 0.24, c2_t + 1.60, r_w - 0.48, 0.62,
        "Porsi koneksi baru Starlink A dialihkan ke FO (menghindari SL-B yang satu grup SRLG).",
        font=FONT_BODY, size=14.8, color=C_NAVY, line_spacing=1.18
    )

    # Legend strip
    leg_t = 8.04
    leg_items = [(C_BLUE, "FO (Sehat)"), (C_RED, "SL-A (Terdegradasi)"), (C_ORANGE, "SL-B (SRLG)")]
    lx = r_l + 0.14
    for col, txt in leg_items:
        add_rect(slide, lx, leg_t + 0.05, 0.26, 0.26, fill=col, rounded=True, adj=0.2)
        add_text(slide, lx + 0.36, leg_t, 1.95, 0.36, txt, font=FONT_BODY, size=13.5, bold=True, color=C_SLATE, valign=MSO_ANCHOR.MIDDLE)
        lx += 2.26

    # Bottom Royal Blue Banner with Orange Accent Strip
    bn_t = 8.64
    bn_h = 1.72
    add_rect(slide, r_l, bn_t, r_w, bn_h, fill=C_BLUE, adj=0.08)
    add_rect(slide, r_l + 0.06, bn_t + 0.18, 0.12, bn_h - 0.36, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.36, bn_t + 0.18, r_w - 0.56, bn_h - 0.34,
        [
            [("PRINSIP KEAMANAN SESI (NAT)", FONT_BODY, 12.2, True, False, C_GOLD_TXT)],
            [("Koneksi lama tetap pada gateway awal.", FONT_BODY, 18.5, True, False, C_WHITE)],
            [("Ilustrasi evakuasi penuh (2:0:1) saat kapasitas FO mencukupi; hanya 1 aturan mangle (3/1) yang diperbarui.", FONT_BODY, 13.6, False, True, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after=4
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini membandingkan perilaku PCC statis dan metode usulan ketika Starlink A mengalami degradasi.\n\n"
        "Pada PCC statis 1:1:1, sepertiga koneksi baru terus diarahkan ke Starlink A yang sedang buruk. "
        "Pada metode usulan, kontroler hanya mengubah satu aturan mangle pada bucket 3/1 dari Starlink A ke Fiber Optic "
        "(menghindari Starlink B karena berbagi risiko SRLG), sehingga rasio koneksi baru berubah menjadi 2:0:1.\n\n"
        "Koneksi pelanggan yang sudah berjalan tetap dipertahankan oleh tabel NAT/conntrack pada gateway awalnya sehingga tidak memutus sesi aktif."
    )


# ======================================================================
# SLIDE 11: HISTERESIS ASIMETRIS SEKUENSIAL (UNHAS THEME)
# ======================================================================
def build_slide_11(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "HISTERESIS ASIMETRIS SEKUENSIAL",
        "Pengambilan keputusan dua arah berbasis akumulasi bukti (CUSUM) dan zona penyangga dengan ambang evakuasi berbeda dari pemulihan.",
        tag_label="PENJELASAN TEKNIS  /  METODE USULAN"
    )

    # Left Panel: 01 | 3 Pillars + Trajectory Chart
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 11.45, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Konsep 3 Pilar & Mekanisme Akumulasi Bukti")

    in_l = p1_l + 0.28
    in_w = p1_w - 0.56  # 10.89
    card_t = 2.72
    card_h = 2.26
    card_gap = 0.20
    card_w = (in_w - 2 * card_gap) / 3.0  # 3.497

    pillars = [
        (
            "1. Sekuensial", "CUSUM Dua Arah", C_BLUE, C_BLUE_SOFT,
            [
                [("Akumulasi bukti ", FONT_BODY, 13.8, False, False, C_SLATE),
                 ("LLR lintas siklus", FONT_BODY, 13.8, True, False, C_NAVY),
                 (" (bukan 1 sampel):", FONT_BODY, 13.8, False, False, C_SLATE)],
                [("S\u2193 = max(0, S\u2193 + \u2113\u2096) ", FONT_BODY, 13.2, True, False, C_RED),
                 ("degradasi", FONT_BODY, 12.2, False, True, C_SLATE)],
                [("S\u2191 = max(0, S\u2191 \u2212 \u2113\u2096) ", FONT_BODY, 13.2, True, False, C_BLUE),
                 ("pemulihan", FONT_BODY, 12.2, False, True, C_SLATE)],
            ]
        ),
        (
            "2. Histeresis", "Zona Penyangga", C_ORANGE_DARK, C_ORANGE_SOFT,
            [
                [("Dua syarat transisi terpisah (", FONT_BODY, 13.8, False, False, C_SLATE),
                 ("SEHAT \u21c4 DIEVAKUASI", FONT_BODY, 13.5, True, False, C_NAVY),
                 (").", FONT_BODY, 13.8, False, False, C_SLATE)],
                [("Selama ", FONT_BODY, 13.8, False, False, C_SLATE),
                 ("S\u2193 < h\u2193", FONT_BODY, 13.8, True, False, C_NAVY),
                 (" & ", FONT_BODY, 13.8, False, False, C_SLATE),
                 ("S\u2191 < h\u2191", FONT_BODY, 13.8, True, False, C_NAVY),
                 (", status ditahan \u2192 redam ", FONT_BODY, 13.8, False, False, C_SLATE),
                 ("flapping", FONT_BODY, 13.8, True, True, C_ORANGE_DARK),
                 (".", FONT_BODY, 13.8, False, False, C_SLATE)],
            ]
        ),
        (
            "3. Asimetris", "Ambang h\u2191 \u2260 h\u2193", C_BLUE, C_BLUE_SOFT,
            [
                [("Evakuasi cepat ", FONT_BODY, 13.8, True, False, C_RED),
                 ("(h\u2193 rendah)", FONT_BODY, 13.8, True, False, C_NAVY),
                 (" agar koneksi baru hindari jalur buruk.", FONT_BODY, 13.8, False, False, C_SLATE)],
                [("Pemulihan hati-hati ", FONT_BODY, 13.8, True, False, C_BLUE),
                 ("(h\u2191 > h\u2193)", FONT_BODY, 13.8, True, False, C_NAVY),
                 (" cegah kembali prematur.", FONT_BODY, 13.8, False, False, C_SLATE)],
            ]
        ),
    ]

    for idx, (title, tag, accent, tag_bg, paras) in enumerate(pillars):
        cl = in_l + idx * (card_w + card_gap)
        top_bar_c = C_ORANGE if idx == 1 else C_BLUE
        add_rect(slide, cl, card_t, card_w, card_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.06)
        add_rect(slide, cl + 0.04, card_t + 0.02, card_w - 0.08, 0.09, fill=top_bar_c, rounded=False)
        add_text(slide, cl + 0.16, card_t + 0.18, card_w - 0.32, 0.36, title, font=FONT_BODY, size=17.0, bold=True, color=C_NAVY)
        add_badge(slide, cl + 0.16, card_t + 0.54, 1.76, 0.30, tag, fill=tag_bg, text_color=accent, size=11.5)
        add_rich(slide, cl + 0.16, card_t + 0.90, card_w - 0.32, card_h - 0.98, paras, line_spacing=1.15, space_after=4)

    # Embedded recolored concept chart
    ch_t = 5.14
    ch_h = 4.56
    add_rect(slide, in_l, ch_t, in_w, ch_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.03)
    img1 = ASSET_DIR / "chart_histeresis_asimetris_konsep.png"
    pw1 = 10.65
    ph1 = pw1 * (3.85 / 9.8)
    slide.shapes.add_picture(
        str(img1),
        Inches(in_l + (in_w - pw1) / 2.0),
        Inches(ch_t + (ch_h - ph1) / 2.0),
        width=Inches(pw1), height=Inches(ph1)
    )

    # Bottom execution note strip
    add_rect(slide, in_l, 9.86, in_w, 0.62, fill=C_BLUE_SOFT, line_color=C_BLUE_LINE, line_pt=1.1, adj=0.20)
    add_rich(
        slide, in_l + 0.18, 9.90, in_w - 0.36, 0.54,
        [[
            ("Aturan eksekusi: ", FONT_BODY, 13.5, True, False, C_BLUE),
            ("Transisi status mereset S\u2193 = S\u2191 = 0; perubahan rasio PCC hanya berlaku bagi ", FONT_BODY, 13.5, False, False, C_NAVY),
            ("koneksi baru", FONT_BODY, 13.5, True, False, C_NAVY),
            (" (koneksi lama tetap di NAT awal).", FONT_BODY, 13.5, False, False, C_NAVY),
        ]],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    # Right Panel: 02 | Comparison of 3 Decision Rules
    p2_l, p2_t, p2_w, p2_h = 12.35, 1.90, 6.70, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Perbandingan 3 Aturan Keputusan")

    r_l = p2_l + 0.26
    r_w = p2_w - 0.52  # 6.18

    comp_cards = [
        (
            2.72, 1.92, C_RED, C_BORDER, C_RED_SOFT, "Heuristik", C_RED,
            "Histeresis k-Sampel Berturut",
            [
                [("Hanya menghitung kejadian beruntun tanpa menimbang bobot bukti (LLR) tiap pengamatan.", FONT_BODY, 13.8, False, False, C_SLATE)],
                [("Pra-penelitian 13 Nov: ", FONT_BODY, 13.5, True, False, C_NAVY),
                 ("55 perubahan/jam (flapping)", FONT_BODY, 13.5, True, False, C_RED),
                 (", paparan E = 6,24%.", FONT_BODY, 13.5, False, False, C_NAVY)],
            ]
        ),
        (
            4.82, 1.92, C_ORANGE, C_BORDER, C_ORANGE_SOFT, "h\u2191 = h\u2193", C_ORANGE_DARK,
            "CUSUM Dua Arah Simetris",
            [
                [("Akumulasi bukti sekuensial sudah optimal, tetapi menganggap biaya salah evakuasi = salah pulih.", FONT_BODY, 13.8, False, False, C_SLATE)],
                [("Pra-penelitian 13 Nov: ", FONT_BODY, 13.5, True, False, C_NAVY),
                 ("16,9 perubahan/jam", FONT_BODY, 13.5, True, False, C_ORANGE_DARK),
                 (", paparan E = 1,53%.", FONT_BODY, 13.5, False, False, C_NAVY)],
            ]
        ),
        (
            6.92, 2.14, C_BLUE, C_BLUE, C_BLUE, "Usulan", C_WHITE,
            "Histeresis Asimetris Sekuensial",
            [
                [("Menggabungkan akumulasi bukti LLR dengan pembedaan konsekuensi evakuasi vs pemulihan per-koneksi.", FONT_BODY, 14.0, False, False, C_NAVY)],
                [("Pra-penelitian 13 Nov (4\u00d7): ", FONT_BODY, 13.8, True, False, C_NAVY),
                 ("1,6 perubahan/jam", FONT_BODY, 13.8, True, False, C_BLUE),
                 (", paparan E turun ke ", FONT_BODY, 13.8, False, False, C_NAVY),
                 ("0,18%", FONT_BODY, 14.0, True, False, C_BLUE),
                 (".", FONT_BODY, 13.8, False, False, C_NAVY)],
            ]
        ),
    ]

    for ct, ch, bar_c, brd_c, bdg_bg, bdg_txt, bdg_tc, title, paras in comp_cards:
        lw = 1.9 if brd_c == C_BLUE else 1.2
        add_rect(slide, r_l, ct, r_w, ch, fill=C_WHITE, line_color=brd_c, line_pt=lw, adj=0.06)
        add_rect(slide, r_l + 0.04, ct + 0.14, 0.10, ch - 0.28, fill=bar_c, rounded=False)
        add_text(slide, r_l + 0.24, ct + 0.16, r_w - 1.64, 0.38, title, font=FONT_BODY, size=16.2, bold=True, color=C_NAVY)
        add_badge(slide, r_l + r_w - 1.36, ct + 0.17, 1.20, 0.34, bdg_txt, fill=bdg_bg, text_color=bdg_tc, size=11.8)
        add_rich(slide, r_l + 0.24, ct + 0.60, r_w - 0.40, ch - 0.68, paras, line_spacing=1.16, space_after=5)

    # Bottom Royal Blue Banner with Orange Accent Strip (matching Slide 2 & Slide 5!)
    bn_t = 9.24
    bn_h = 1.24
    add_rect(slide, r_l, bn_t, r_w, bn_h, fill=C_BLUE, adj=0.09)
    add_rect(slide, r_l + 0.06, bn_t + 0.15, 0.11, bn_h - 0.30, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, r_l + 0.32, bn_t + 0.12, r_w - 0.48, bn_h - 0.24,
        [
            [("INTI KEUNGGULAN METODE", FONT_BODY, 12.0, True, False, C_GOLD_TXT)],
            [("Cepat melindungi koneksi baru saat degradasi nyata, namun sabar dan stabil sebelum memulihkan jalur (tahan transien 15 detik).", FONT_BODY, 13.4, False, False, C_WHITE)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=4
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menjelaskan makna tiga kata pada metode usulan: Histeresis Asimetris Sekuensial.\n\n"
        "1. Sekuensial (CUSUM dua arah): Keputusan mengakumulasi bukti Log-Likelihood Ratio (LLR) lintas siklus pengamatan (Δt ≈ 6 detik). "
        "Statistik S↓ mengumpulkan bukti degradasi saat jalur SEHAT, sedangkan S↑ mengumpulkan bukti pemulihan saat jalur DIEVAKUASI.\n"
        "2. Histeresis: Zona penyangga antara SEHAT dan DIEVAKUASI meredam transien singkat 15 detik dan mencegah flapping.\n"
        "3. Asimetris (h↑ > h↓): Ambang evakuasi h↓ dibuat lebih rendah agar koneksi baru segera terlindungi, sedangkan ambang pemulihan h↑ "
        "lebih tinggi agar tidak kembali prematur ke jalur bermasalah.\n\n"
        "Pada data pra-penelitian 13 November, k-sampel berturut memicu 55 perubahan/jam (E = 6,24%), CUSUM simetris 16,9/jam (E = 1,53%), "
        "sedangkan CUSUM asimetris 4× menurunkannya menjadi 1,6 perubahan/jam dengan paparan E = 0,18%."
    )


# ======================================================================
# SLIDE 12: AMBANG ASIMETRIS ADAPTIF (h↓ DAN h↑) (UNHAS THEME)
# ======================================================================
def build_slide_12(slide):
    clear_slide(slide)
    add_unhas_chrome(
        slide,
        "AMBANG ASIMETRIS ADAPTIF (h\u2193 DAN h\u2191)",
        "Besaran asimetri diturunkan dari konsekuensi komitmen per-koneksi (NAT) dan headroom kapasitas H, bukan angka tetap (4\u00d7 / 8\u00d7).",
        tag_label="PENJELASAN TEKNIS  /  AMBANG ADAPTIF & BUKTI PRA-PENELITIAN"
    )

    # Left Panel: 01 | Asimetri Biaya & Headroom H
    p1_l, p1_t, p1_w, p1_h = 0.60, 1.90, 9.10, 8.76
    add_panel(slide, p1_l, p1_t, p1_w, p1_h, "01  |  Asimetri Biaya Per-Koneksi & Peran Headroom H")

    in_l = p1_l + 0.28
    in_w = p1_w - 0.56  # 8.54

    # Card 1: Evakuasi (h_down)
    add_rect(slide, in_l, 2.74, in_w, 1.88, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.06)
    add_rect(slide, in_l + 0.04, 2.88, 0.10, 1.60, fill=C_RED, rounded=False)
    add_text(slide, in_l + 0.24, 2.86, 6.0, 0.36, "Arah Evakuasi  (SEHAT \u2192 DIEVAKUASI)", font=FONT_BODY, size=16.5, bold=True, color=C_NAVY)
    add_badge(slide, in_l + in_w - 1.68, 2.87, 1.52, 0.34, "Ambang h\u2193", fill=C_RED_SOFT, text_color=C_RED, size=12.2)
    add_rich(
        slide, in_l + 0.24, 3.30, in_w - 0.40, 1.24,
        [
            [("\u2022 Terlambat evakuasi: ", FONT_BODY, 14.0, True, False, C_RED),
             ("koneksi baru (\u03bbw\u0394t) tertambat di jalur buruk sepanjang E[min(L, G)] akibat NAT/conntrack.", FONT_BODY, 14.0, False, False, C_NAVY)],
            [("\u2022 Salah evakuasi: ", FONT_BODY, 14.0, True, False, C_SLATE),
             ("kapasitas jalur sehat menganggur sementara \u2014 biaya kecil bila headroom H longgar.", FONT_BODY, 14.0, False, False, C_SLATE)],
        ],
        line_spacing=1.16, space_after=5
    )

    # Card 2: Pemulihan (h_up)
    add_rect(slide, in_l, 4.78, in_w, 1.88, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.06)
    add_rect(slide, in_l + 0.04, 4.92, 0.10, 1.60, fill=C_BLUE, rounded=False)
    add_text(slide, in_l + 0.24, 4.90, 6.0, 0.36, "Arah Pemulihan  (DIEVAKUASI \u2192 SEHAT)", font=FONT_BODY, size=16.5, bold=True, color=C_NAVY)
    add_badge(slide, in_l + in_w - 1.68, 4.91, 1.52, 0.34, "Ambang h\u2191", fill=C_BLUE_SOFT, text_color=C_BLUE, size=12.2)
    add_rich(
        slide, in_l + 0.24, 5.34, in_w - 0.40, 1.24,
        [
            [("\u2022 Salah pulih (prematur): ", FONT_BODY, 14.0, True, False, C_RED),
             ("koneksi baru kembali tertambat pada jalur yang masih rusak (konsekuensi tinggi).", FONT_BODY, 14.0, False, False, C_NAVY)],
            [("\u2022 Terlambat pulih: ", FONT_BODY, 14.0, True, False, C_ORANGE_DARK),
             ("kapasitas sehat tertahan (U) meningkat \u2014 bobot \u03b2(H) membesar saat kapasitas sempit.", FONT_BODY, 14.0, False, False, C_SLATE)],
        ],
        line_spacing=1.16, space_after=5
    )

    # Loop Lambat label
    add_text(
        slide, in_l, 6.80, in_w, 0.34,
        "Adaptasi Otomatis pada Loop Lambat (tiap 2 menit)  \u2014  H = max(0, C_sehat \u2212 B) / C_sehat",
        font=FONT_BODY, size=13.6, bold=True, color=C_NAVY
    )

    # Two Regime Boxes (Royal Blue soft + Warm Orange soft!)
    reg_w = (in_w - 0.22) / 2.0  # 4.16
    reg_t = 7.22
    reg_h = 2.16

    add_rect(slide, in_l, reg_t, reg_w, reg_h, fill=C_BLUE_SOFT, line_color=C_BLUE, line_pt=1.4, adj=0.07)
    add_text(slide, in_l + 0.18, reg_t + 0.14, reg_w - 0.36, 0.36, "Headroom H Longgar (Jam Normal)", font=FONT_BODY, size=14.6, bold=True, color=C_BLUE)
    add_rich(
        slide, in_l + 0.18, reg_t + 0.56, reg_w - 0.36, reg_h - 0.66,
        [
            [("\u2022 Bobot kelangkaan \u03b2(H) kecil.", FONT_BODY, 13.5, False, False, C_NAVY)],
            [("\u2022 ", FONT_BODY, 13.5, False, False, C_NAVY),
             ("h\u2193 rendah, h\u2191 tinggi", FONT_BODY, 13.5, True, False, C_BLUE),
             (" \u2192 asimetri besar.", FONT_BODY, 13.5, False, False, C_NAVY)],
            [("\u2022 Fokus: proteksi cepat & cegah pemulihan prematur.", FONT_BODY, 13.5, False, False, C_SLATE)],
        ],
        line_spacing=1.18, space_after=4
    )

    reg2_l = in_l + reg_w + 0.22
    add_rect(slide, reg2_l, reg_t, reg_w, reg_h, fill=C_ORANGE_SOFT, line_color=C_ORANGE, line_pt=1.4, adj=0.07)
    add_text(slide, reg2_l + 0.18, reg_t + 0.14, reg_w - 0.36, 0.36, "Headroom H Sempit (Jam Sibuk)", font=FONT_BODY, size=14.6, bold=True, color=C_ORANGE_DARK)
    add_rich(
        slide, reg2_l + 0.18, reg_t + 0.56, reg_w - 0.36, reg_h - 0.66,
        [
            [("\u2022 Puncak 174 Mbps > maks FO 82 Mbps.", FONT_BODY, 13.5, False, False, C_NAVY)],
            [("\u2022 \u03b2(H) membesar \u2192 ", FONT_BODY, 13.5, False, False, C_NAVY),
             ("h\u2193 naik, h\u2191 turun", FONT_BODY, 13.5, True, False, C_ORANGE_DARK),
             (".", FONT_BODY, 13.5, False, False, C_NAVY)],
            [("\u2022 Asimetri mengecil otomatis jaga kapasitas sehat.", FONT_BODY, 13.5, False, False, C_SLATE)],
        ],
        line_spacing=1.18, space_after=4
    )

    # Bottom mathematical note card
    add_rect(slide, in_l, 9.56, in_w, 0.90, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.14)
    add_rich(
        slide, in_l + 0.16, 9.62, in_w - 0.32, 0.78,
        [
            [("Mekanisme matematis: ", FONT_BODY, 13.6, True, False, C_BLUE),
             ("\u03b2(H) = \u03b2\u2080 / (H + \u03b5)", FONT_BODY, 13.6, True, False, C_NAVY),
             (" berada di pembilang h\u2193 dan penyebut h\u2191.", FONT_BODY, 13.6, False, False, C_NAVY)],
            [("Saat headroom menipis, rasio h\u2191/h\u2193 mengecil otomatis dari fungsi objektif tanpa setelan manual.", FONT_BODY, 12.6, False, True, C_SLATE)],
        ],
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
    )

    # Right Panel: 02 | Preliminary Empirical Proof + Royal Blue Synthesis Banner
    p2_l, p2_t, p2_w, p2_h = 10.00, 1.90, 9.05, 8.76
    add_panel(slide, p2_l, p2_t, p2_w, p2_h, "02  |  Bukti Pra-Penelitian: Rasio Tetap Tidak Cukup")

    in2_l = p2_l + 0.28
    in2_w = p2_w - 0.56  # 8.49

    ch_t = 2.74
    ch_h = 5.54
    add_rect(slide, in2_l, ch_t, in2_w, ch_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.25, adj=0.03)
    img2 = ASSET_DIR / "chart_bukti_pra_penelitian_adaptif.png"
    pw2 = 8.02
    ph2 = pw2 * (5.55 / 8.4)
    slide.shapes.add_picture(
        str(img2),
        Inches(in2_l + (in2_w - pw2) / 2.0),
        Inches(ch_t + (ch_h - ph2) / 2.0),
        width=Inches(pw2), height=Inches(ph2)
    )

    # Bottom Royal Blue Synthesis Banner with Warm Orange Accent Strip (exact Slide 2/5 style!)
    bn_t = 8.44
    bn_h = 2.04
    add_rect(slide, in2_l, bn_t, in2_w, bn_h, fill=C_BLUE, adj=0.07)
    add_rect(slide, in2_l + 0.06, bn_t + 0.16, 0.12, bn_h - 0.32, fill=C_ORANGE, rounded=False)
    add_text(
        slide, in2_l + 0.32, bn_t + 0.14, in2_w - 0.48, 0.30,
        "KESIMPULAN: DASAR KEBARUAN AMBANG ADAPTIF",
        font=FONT_BODY, size=12.4, bold=True, color=C_GOLD_TXT
    )
    add_rich(
        slide, in2_l + 0.32, bn_t + 0.48, in2_w - 0.48, 1.44,
        [
            [("\u2022 Degradasi nyata (13 Nov): ", FONT_BODY, 12.8, True, False, C_WHITE),
             ("asimetri 4\u00d7 menekan E (1,53% \u2192 0,18%) & flapping (16,9 \u2192 1,6/jam).", FONT_BODY, 12.8, False, False, C_SUB_LIGHT)],
            [("\u2022 Episode singkat (25 Nov): ", FONT_BODY, 12.8, True, False, C_WHITE),
             ("asimetri tetap 8\u00d7 menahan ", FONT_BODY, 12.8, False, False, C_SUB_LIGHT),
             ("21% kapasitas sehat", FONT_BODY, 12.8, True, False, C_GOLD_TXT),
             (" dengan perbaikan E tipis.", FONT_BODY, 12.8, False, False, C_SUB_LIGHT)],
            [("\u2022 Solusi usulan: ", FONT_BODY, 12.8, True, False, C_GOLD_TXT),
             ("ambang adaptif memilih titik optimal E\u2013U\u2013F sesuai kondisi jaringan.", FONT_BODY, 12.8, True, False, C_WHITE)],
        ],
        line_spacing=1.18, space_after=5
    )

    slide.notes_slide.notes_text_frame.text = (
        "Slide ini menjawab pertanyaan mengapa ambang h↓ dan h↑ tidak ditetapkan statis (misalnya 4× atau 8×).\n\n"
        "Di sisi kiri, kedua arah transisi memiliki biaya kesalahan yang berbeda akibat komitmen per-koneksi (NAT/conntrack). "
        "Ketika headroom H longgar, bobot kelangkaan β(H) kecil sehingga asimetri besar aman diterapkan. "
        "Ketika jam sibuk (beban puncak 174 Mbps jauh melampaui kapasitas maksimum FO 82 Mbps), β(H) membesar sehingga "
        "h↓ naik dan h↑ turun, memperkecil asimetri otomatis agar kapasitas sehat tidak tertahan.\n\n"
        "Di sisi kanan, data studi pendahuluan memperlihatkan bahwa asimetri 4× sangat efektif pada degradasi nyata 13 November, "
        "tetapi pada episode singkat 25 November (~4 detik), asimetri tetap 8× menahan 21% kapasitas sehat demi penurunan E hanya 0,17%. "
        "Inilah dasar perlunya penurunan ambang adaptif dari fungsi objektif."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, READ_COPY)
    shutil.copy2(READ_COPY, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(READ_COPY))
    if len(prs.slides) < 12:
        raise RuntimeError(f"Expected 12 slides, found {len(prs.slides)}")

    build_slide_9(prs.slides[8])
    build_slide_10(prs.slides[9])
    build_slide_11(prs.slides[10])
    build_slide_12(prs.slides[11])

    try:
        prs.save(str(PPT_PATH))
        print(f"SUCCESS: Updated Slides 9-12 in {PPT_PATH}")
    except PermissionError:
        prs.save(str(FALLBACK_PATH))
        print(f"LOCKED: {PPT_PATH.name} sedang terbuka di PowerPoint; disimpan ke {FALLBACK_PATH}")


if __name__ == "__main__":
    main()
