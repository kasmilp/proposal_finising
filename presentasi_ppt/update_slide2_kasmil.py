# -*- coding: utf-8 -*-
"""Redesign the right-side explanation layout of Slide 2 (LATAR BELAKANG) in
presentasi_ppt/kasmil_papalia_proposal.pptx so it is cleaner, simpler, uniformly
aligned, and visually cohesive with the UNHAS Royal Blue (#004AAD) & Orange (#FBA319)
theme — while keeping all left-side visuals, logo, branding, and other slides untouched.

Idempotent: removes only shapes inside the right-side content zone
(7.05 <= L <= 19.0 and 2.30 <= T <= 9.55) before adding the redesigned native shapes.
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
BACKUP_PATH = pathlib.Path(
    r"C:\Users\kasmi\.gemini\antigravity\brain\77f85ab4-cd56-4289-b29a-8710bd848853\scratch\kasmil_pre_slide2_backup.pptx"
)

# Exact theme palette from Slides 1-5
C_BLUE = RGBColor(0x00, 0x4A, 0xAD)
C_BLUE_SOFT = RGBColor(0xEE, 0xF5, 0xFF)
C_BLUE_LINE = RGBColor(0xBF, 0xDB, 0xFE)
C_ORANGE = RGBColor(0xFB, 0xA3, 0x19)
C_ORANGE_DARK = RGBColor(0xB4, 0x53, 0x09)
C_ORANGE_SOFT = RGBColor(0xFF, 0xF7, 0xE6)
C_ORANGE_LINE = RGBColor(0xF6, 0xCE, 0x86)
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


def add_rect(
    slide, l, t, w, h, *,
    fill=None, line_color=None, line_pt=1.25, rounded=True, adj=0.08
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


def add_down_arrow(slide, cx, top, w=0.34, h=0.20, color=C_BLUE):
    sh = slide.shapes.add_shape(
        MSO_SHAPE.ISOSCELES_TRIANGLE,
        Inches(cx - w / 2.0), Inches(top), Inches(w), Inches(h)
    )
    sh.rotation = 180
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_text(
    slide, l, t, w, h, text, *,
    font=FONT_BODY, size=16, bold=False, italic=False, color=C_NAVY,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18
):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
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
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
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


def add_step_badge(slide, l, t, num_str, label_str, accent=C_BLUE):
    # Small circle number badge + clean section heading
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(l), Inches(t), Inches(0.36), Inches(0.36))
    circ.fill.solid()
    circ.fill.fore_color.rgb = accent
    circ.line.fill.background()
    circ.shadow.inherit = False
    tf = circ.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Inches(0)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = num_str
    r.font.name = FONT_BODY
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = C_WHITE

    add_text(
        slide, l + 0.46, t + 0.02, 10.6, 0.34, label_str,
        font=FONT_BODY, size=16.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE
    )


def rebuild_slide_2(slide):
    # Remove ONLY right-side content shapes (strictly preserve left topology, logo, title, divider, corner art)
    removed = 0
    for sh in list(slide.shapes):
        l_in = sh.left / 914400.0
        t_in = sh.top / 914400.0
        if l_in >= 7.05 and 2.30 <= t_in <= 9.55:
            el = sh._element
            el.getparent().remove(el)
            removed += 1
    print(f"Removed {removed} old right-side shapes on Slide 2.")

    # Right column grid: L = 7.35 .. 18.65 (W = 11.30 in)
    # Safely below UNHAS logo (bottom = 2.86) and above bottom-right graphic (top = 9.62)
    X0 = 7.35
    W = 11.30
    CX = X0 + W / 2.0  # 13.00

    # ==================================================================
    # STEP 1: Dinamika Kualitas Jalur (2 balanced cards side-by-side)
    # ==================================================================
    add_step_badge(slide, X0, 2.72, "1", "Dinamika Kualitas Jalur Multi-WAN", accent=C_BLUE)

    c1_t = 3.16
    c1_h = 1.46
    gap2 = 0.28
    w2 = (W - gap2) / 2.0  # 5.51

    # Card 1A: Fiber Optic
    add_rect(slide, X0, c1_t, w2, c1_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.3, adj=0.10)
    add_rect(slide, X0 + 0.06, c1_t + 0.03, w2 - 0.12, 0.09, fill=C_BLUE, rounded=False)
    add_rich(
        slide, X0 + 0.22, c1_t + 0.20, w2 - 0.44, c1_h - 0.28,
        [
            [("Fiber Optic (Terestrial)", FONT_BODY, 16, True, False, C_BLUE)],
            [("Kualitas dapat turun saat jam sibuk akibat ", FONT_BODY, 14.5, False, False, C_NAVY),
             ("oversubscription & kongesti", FONT_BODY, 14.5, True, False, C_NAVY),
             (".", FONT_BODY, 14.5, False, False, C_NAVY)],
            [("(Fontugne et al., 2020; Badshah et al., 2024)", FONT_BODY, 12.2, False, True, C_SLATE)],
        ],
        line_spacing=1.15, space_after=4
    )

    # Card 1B: Satelit LEO Starlink
    x1b = X0 + w2 + gap2
    add_rect(slide, x1b, c1_t, w2, c1_h, fill=C_WHITE, line_color=C_BORDER, line_pt=1.3, adj=0.10)
    add_rect(slide, x1b + 0.06, c1_t + 0.03, w2 - 0.12, 0.09, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, x1b + 0.22, c1_t + 0.20, w2 - 0.44, c1_h - 0.28,
        [
            [("Satelit LEO (Starlink)", FONT_BODY, 16, True, False, C_ORANGE_DARK)],
            [("Turun ", FONT_BODY, 14.5, False, False, C_NAVY),
             ("\u00b1137 \u2192 90 Mbps", FONT_BODY, 14.5, True, False, C_NAVY),
             (" saat hujan & fluktuasi ", FONT_BODY, 14.5, False, False, C_NAVY),
             ("siklus 15 detik", FONT_BODY, 14.5, True, False, C_NAVY),
             (".", FONT_BODY, 14.5, False, False, C_NAVY)],
            [("(Ullah et al., 2025; Garcia et al., 2025)", FONT_BODY, 12.2, False, True, C_SLATE)],
        ],
        line_spacing=1.15, space_after=4
    )

    # Connector arrow 1 -> 2
    add_down_arrow(slide, CX, 4.70, w=0.30, h=0.16, color=C_BORDER)

    # ==================================================================
    # STEP 2: Keterbatasan Load Balancing (Statis vs Dinamis)
    # ==================================================================
    add_step_badge(slide, X0, 4.92, "2", "Keterbatasan Pendekatan Pembagian Beban", accent=C_BLUE)

    c2_t = 5.36
    c2_h = 1.12

    # Card 2A: Statis
    add_rect(slide, X0, c2_t, w2, c2_h, fill=C_PANEL, line_color=C_BORDER, line_pt=1.2, adj=0.12)
    add_rect(slide, X0 + 0.04, c2_t + 0.14, 0.10, c2_h - 0.28, fill=C_RED, rounded=False)
    add_rich(
        slide, X0 + 0.26, c2_t + 0.14, w2 - 0.42, c2_h - 0.24,
        [
            [("Load Balancing Statis", FONT_BODY, 15.5, True, False, C_RED)],
            [("Rasio tetap \u2192 koneksi baru terus masuk ke jalur yang sedang buruk.", FONT_BODY, 14.3, False, False, C_NAVY)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=3
    )

    # Card 2B: Dinamis (Migrasi Sesi)
    add_rect(slide, x1b, c2_t, w2, c2_h, fill=C_PANEL, line_color=C_BORDER, line_pt=1.2, adj=0.12)
    add_rect(slide, x1b + 0.04, c2_t + 0.14, 0.10, c2_h - 0.28, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, x1b + 0.26, c2_t + 0.14, w2 - 0.42, c2_h - 0.24,
        [
            [("Dinamis (Migrasi Sesi Aktif)", FONT_BODY, 15.5, True, False, C_ORANGE_DARK)],
            [("Memindah sesi aktif berisiko mengubah IP publik (NAT) & memutus koneksi.", FONT_BODY, 14.3, False, False, C_NAVY)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.16, space_after=3
    )

    # Connector arrow 2 -> 3
    add_down_arrow(slide, CX, 6.56, w=0.30, h=0.16, color=C_BORDER)

    # ==================================================================
    # STEP 3: Tantangan Keputusan (3 crisp aligned cards)
    # ==================================================================
    add_step_badge(
        slide, X0, 6.76, "3",
        "Tantangan Keputusan: Kapan Rasio Layak Disesuaikan?",
        accent=C_ORANGE
    )

    c3_t = 7.20
    c3_h = 0.98
    gap3 = 0.22
    w3 = (W - 2 * gap3) / 3.0  # 3.62

    dilemma = [
        ("Terlalu Cepat", "Flapping & kapasitas sehat tertahan.", C_RED_SOFT, C_RED_LINE, C_RED),
        ("Terlalu Lambat", "Koneksi baru terpapar jalur buruk.", C_ORANGE_SOFT, C_ORANGE_LINE, C_ORANGE_DARK),
        ("Kebutuhan Utama", "Adaptif tanpa migrasi sesi aktif.", C_BLUE_SOFT, C_BLUE_LINE, C_BLUE),
    ]
    for i, (head, desc, bg_c, ln_c, hd_c) in enumerate(dilemma):
        cx_l = X0 + i * (w3 + gap3)
        add_rect(slide, cx_l, c3_t, w3, c3_h, fill=bg_c, line_color=ln_c, line_pt=1.25, adj=0.14)
        add_rich(
            slide, cx_l + 0.16, c3_t + 0.10, w3 - 0.32, c3_h - 0.20,
            [
                [(head, FONT_BODY, 15.2, True, False, hd_c)],
                [(desc, FONT_BODY, 13.8, False, False, C_NAVY)],
            ],
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=4
        )

    # Connector arrow 3 -> Solution
    add_down_arrow(slide, CX, 8.24, w=0.34, h=0.18, color=C_BLUE)

    # ==================================================================
    # STEP 4: Solusi Usulan (Bold Royal Blue anchored banner)
    # ==================================================================
    sol_t = 8.48
    sol_h = 1.12
    add_rect(slide, X0, sol_t, W, sol_h, fill=C_BLUE, adj=0.12)
    # Warm orange left accent strip inside banner
    add_rect(slide, X0 + 0.06, sol_t + 0.15, 0.11, sol_h - 0.30, fill=C_ORANGE, rounded=False)
    add_rich(
        slide, X0 + 0.34, sol_t + 0.10, W - 0.54, sol_h - 0.20,
        [
            [("SOLUSI YANG DIUSULKAN", FONT_BODY, 12.2, True, False, C_GOLD_TXT)],
            [("Lapisan keputusan histeresis asimetris sekuensial dengan ambang adaptif", FONT_BODY, 18.5, True, False, C_WHITE)],
            [("Kontroler eksternal membaca statistik antarmuka via RouterOS API & menyesuaikan rasio koneksi baru secara stabil.", FONT_BODY, 13.0, False, False, C_SUB_LIGHT)],
        ],
        valign=MSO_ANCHOR.MIDDLE, line_spacing=1.15, space_after=3
    )

    # Natural, concise academic Speaker Notes for Slide 2 (~45 seconds)
    slide.notes_slide.notes_text_frame.text = (
        "Pada jaringan multi-WAN heterogen yang menggabungkan Fiber Optic dan satelit LEO Starlink, "
        "kedua jenis jalur sama-sama rentan mengalami degradasi: FO dapat mengalami kongesti pada jam sibuk "
        "(Fontugne et al., 2020; Badshah et al., 2024), sedangkan Starlink mengalami penurunan throughput dari "
        "±137 Mbps menjadi 90 Mbps saat hujan (Ullah et al., 2025) serta transien siklus 15 detik (Garcia et al., 2025).\n\n"
        "Pembagian beban statis tetap mengirimkan koneksi baru ke jalur yang sedang terdegradasi. Sebaliknya, "
        "pendekatan dinamis yang memindahkan koneksi aktif antar-ISP berisiko mengubah alamat IP publik akibat NAT "
        "dan memutus sesi pelanggan.\n\n"
        "Oleh karena itu, tantangan utamanya adalah menentukan kapan rasio koneksi baru layak disesuaikan melalui "
        "kontroler eksternal: jika terlalu cepat terjadi flapping dan kapasitas sehat tertahan, jika terlalu lambat "
        "koneksi baru terpapar jalur buruk. Sebagai solusi, penelitian ini mengusulkan lapisan keputusan histeresis "
        "asimetris sekuensial dengan ambang adaptif."
    )


def main():
    if not PPT_PATH.exists():
        raise FileNotFoundError(PPT_PATH)

    BACKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(PPT_PATH, BACKUP_PATH)
    print(f"Backup saved: {BACKUP_PATH}")

    prs = Presentation(str(PPT_PATH))
    rebuild_slide_2(prs.slides[1])
    prs.save(str(PPT_PATH))
    print(f"SUCCESS: Updated Slide 2 in {PPT_PATH}")


if __name__ == "__main__":
    main()
