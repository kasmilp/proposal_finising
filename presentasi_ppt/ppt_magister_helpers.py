"""
Shared helpers and Main Presentation slides (Cover + Slides 1-5 + Slide 7 Backup Menu)
for the UNHAS Magister Teknik Informatika Thesis Proposal Seminar deck.
100% native editable PowerPoint elements on Main Slides; zero shadows, zero 3D, zero gradients.
"""
import os
from PIL import Image
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

BASE_DIR = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\presentasi_ppt"
ASSETS = os.path.join(BASE_DIR, "assets_magister_unhas")

# Minimalist Academic Palette (Bagian D)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x0F, 0x2D, 0x52)      # Primary dark blue
C_NAVY_SOFT = RGBColor(0xE8, 0xEF, 0xF7) # Pale blue tint
C_BLUE = RGBColor(0x1E, 0x4E, 0x8C)      # Secondary academic blue
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)      # Proposed method / target accent
C_TEAL_BG = RGBColor(0xF0, 0xFD, 0xFA)   # Very pale teal
C_RED = RGBColor(0xB9, 0x1C, 0x1C)       # Degradation / problem accent (limited)
C_RED_BG = RGBColor(0xFE, 0xF2, 0xF2)    # Very pale red
C_INK = RGBColor(0x1E, 0x29, 0x3B)       # Primary body text
C_GRAY = RGBColor(0x47, 0x55, 0x69)      # Secondary text
C_MUTED = RGBColor(0x64, 0x74, 0x8B)     # Footnote / caption
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)    # Crisp thin border
C_BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)   # Subtle neutral card fill
C_BG_GRAY = RGBColor(0xF1, 0xF5, 0xF9)   # Subtle pill/header fill

FONT = "Arial"


def set_bg(slide, color=C_WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, fc=C_WHITE, ec=None, lw=1.0, rounded=False, radius=0.06, dashed=False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = radius
    if fc is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fc
    else:
        sh.fill.background()
    if ec is not None:
        sh.line.color.rgb = ec
        sh.line.width = Pt(lw)
        if dashed:
            ln = sh.line._get_or_add_ln()
            ln.append(parse_xml('<a:prstDash xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="dash"/>'))
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def arrow_shape(slide, x, y, w, h, direction="right", fc=C_NAVY):
    mapping = {
        "right": MSO_SHAPE.RIGHT_ARROW,
        "down": MSO_SHAPE.DOWN_ARROW,
        "left": MSO_SHAPE.LEFT_ARROW,
        "up": MSO_SHAPE.UP_ARROW,
    }
    sh = slide.shapes.add_shape(mapping[direction], Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fc
    sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def textbox(slide, x, y, w, h, text="", fs=18, bold=False, italic=False,
            color=C_INK, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.15):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = text
        r.font.name = FONT
        r.font.size = Pt(fs)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def bullets(slide, x, y, w, h, items, fs=16, color=C_INK, space_after=5, line_spacing=1.16, bullet_char="▪ "):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, it in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if isinstance(it, tuple):
            head, tail = it
            r0 = p.add_run()
            r0.text = bullet_char + head
            r0.font.name = FONT
            r0.font.size = Pt(fs)
            r0.font.bold = True
            r0.font.color.rgb = C_NAVY
            if tail:
                r1 = p.add_run()
                r1.text = tail
                r1.font.name = FONT
                r1.font.size = Pt(fs)
                r1.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = bullet_char + it
            r0.font.name = FONT
            r0.font.size = Pt(fs)
            r0.font.color.rgb = color
    return tb


def add_nav_btn(slide, x, y, w, h, label, target_slide=None, fc=C_BG_GRAY, ec=C_BORDER,
                color=C_NAVY, fs=9.5, bold=True):
    sh = rect(slide, x, y, w, h, fc=fc, ec=ec, lw=0.8, rounded=True, radius=0.25)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT
    r.font.size = Pt(fs)
    r.font.bold = bold
    r.font.color.rgb = color
    if target_slide is not None:
        sh.click_action.target_slide = target_slide
    return sh


def add_picture_fit(slide, img_path, x, y, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if ratio > (max_w / max_h):
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    return slide.shapes.add_picture(img_path, Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def style_cell(cell, text, fs=12, bold=False, color=C_INK, bg=None,
               align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE):
    cell.vertical_anchor = valign
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04)
    cell.margin_bottom = Inches(0.04)
    if bg is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.12
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(fs)
    r.font.bold = bold
    r.font.color.rgb = color


def cell_borders(cell, hex_col="CBD5E1", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = parse_xml(
            f'<a:{edge} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{int(sz)*1270}">'
            f'<a:solidFill><a:srgbClr val="{hex_col}"/></a:solidFill></a:{edge}>'
        )
        tcPr.append(ln)


def add_main_chrome(slide, slide_label, title, footer_ref="", backup_menu_slide=None):
    """Minimalist header for Main Slides (30-32 pt title) + clean footer + Backup nav button."""
    set_bg(slide, C_WHITE)
    rect(slide, 0, 0, 13.333, 0.08, fc=C_NAVY)

    # Top left section tag
    textbox(slide, 0.55, 0.16, 6.0, 0.24, slide_label, fs=10.5, bold=True, color=C_TEAL)

    # Top right subtle Backup navigation pill
    btn = add_nav_btn(slide, 11.25, 0.16, 1.55, 0.30, "Backup Slides ↗",
                      target_slide=backup_menu_slide, fc=C_BG_GRAY, ec=C_BORDER, color=C_NAVY, fs=9.5)

    # Main Title (30 pt Bold — strictly inside 30-36 pt requirement!)
    textbox(slide, 0.55, 0.40, 10.60, 0.56, title, fs=30, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    # Minimal divider rule
    rect(slide, 0.55, 1.02, 12.23, 0.015, fc=C_BORDER)
    rect(slide, 0.55, 1.01, 1.55, 0.04, fc=C_NAVY)

    # Footer
    rect(slide, 0.55, 7.06, 12.23, 0.012, fc=C_BORDER)
    if footer_ref:
        textbox(slide, 0.55, 7.10, 9.20, 0.30, footer_ref, fs=8.8, italic=True, color=C_MUTED, valign=MSO_ANCHOR.MIDDLE)
    textbox(slide, 9.85, 7.10, 2.93, 0.30, "Kasmil Papalia · Magister Informatika UNHAS",
            fs=9.0, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    return btn


def add_backup_chrome(slide, b_code, title, badge_text="", badge_color=C_NAVY, footer_ref="",
                      nav_refs=None):
    """Consistent clean header + working navigation bar for Backup Slides B1-B20."""
    set_bg(slide, C_WHITE)
    rect(slide, 0, 0, 13.333, 0.06, fc=C_NAVY)

    # Backup code badge
    sh_b = rect(slide, 0.50, 0.18, 0.72, 0.34, fc=C_NAVY, rounded=True, radius=0.22)
    textbox(slide, 0.50, 0.18, 0.72, 0.34, b_code, fs=11, bold=True, color=C_WHITE,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Title (auto-scaled so 100% of Backup Titles stay cleanly on ONE single line!)
    title_w = 8.40 if badge_text else 9.85
    t_fs = 17.5 if len(title) > 54 else (19.0 if len(title) > 46 else 21.0)
    textbox(slide, 1.32, 0.14, title_w, 0.44, title, fs=t_fs, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    # Optional status badge (e.g. DATA EMPIRIS / ILUSTRASI NUMERIK / TARGET)
    if badge_text:
        bg_c = C_TEAL_BG if badge_color == C_TEAL else (C_RED_BG if badge_color == C_RED else C_NAVY_SOFT)
        rect(slide, 9.80, 0.19, 1.55, 0.30, fc=bg_c, ec=badge_color, lw=0.9, rounded=True, radius=0.22)
        textbox(slide, 9.80, 0.19, 1.55, 0.30, badge_text, fs=8.5, bold=True, color=badge_color,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Navigation buttons top-right (wired later in nav_refs list)
    b_menu = add_nav_btn(slide, 11.44, 0.19, 0.84, 0.30, "Menu", fc=C_BG_GRAY, ec=C_BORDER, color=C_NAVY, fs=8.8)
    b_main = add_nav_btn(slide, 12.34, 0.19, 0.54, 0.30, "Utama", fc=C_NAVY_SOFT, ec=C_NAVY, color=C_NAVY, fs=8.5)
    if nav_refs is not None:
        nav_refs.append((b_menu, "menu"))
        nav_refs.append((b_main, "main"))

    # Divider
    rect(slide, 0.50, 0.64, 12.38, 0.014, fc=C_BORDER)
    rect(slide, 0.50, 0.63, 1.15, 0.032, fc=C_TEAL)

    # Footer
    rect(slide, 0.50, 7.08, 12.38, 0.012, fc=C_BORDER)
    if footer_ref:
        textbox(slide, 0.50, 7.12, 9.60, 0.28, footer_ref, fs=8.5, italic=True, color=C_MUTED, valign=MSO_ANCHOR.MIDDLE)
    textbox(slide, 10.20, 7.12, 2.68, 0.28, f"Backup {b_code} · Seminar Proposal 2026",
            fs=8.5, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)


# ==============================================================================
# BUILD MAIN PRESENTATION (COVER + SLIDES 1-5) + BACKUP MENU (SLIDE 7)
# ==============================================================================
def build_main_and_menu(prs, nav_refs):
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # COVER — IDENTITAS PENELITIAN (Slide 1)
    # ------------------------------------------------------------------
    s0 = prs.slides.add_slide(blank)
    set_bg(s0, C_WHITE)
    rect(s0, 0, 0, 0.28, 7.5, fc=C_NAVY)
    rect(s0, 0.28, 0, 0.06, 7.5, fc=C_TEAL)

    # Top tag
    rect(s0, 0.85, 0.62, 3.45, 0.40, fc=C_NAVY_SOFT, ec=C_NAVY, lw=0.9, rounded=True, radius=0.25)
    textbox(s0, 0.85, 0.62, 3.45, 0.40, "SEMINAR PROPOSAL TESIS · 2026",
            fs=11.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Title (32 pt Bold — formal, minimalist, academic!)
    textbox(
        s0, 0.85, 1.28, 11.65, 2.30,
        "Pengembangan Histeresis Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban Multi-WAN Fiber Optic dan Satelit LEO",
        fs=31.0, bold=True, color=C_NAVY, line_spacing=1.18
    )
    textbox(
        s0, 0.85, 3.55, 11.65, 0.50,
        "(Studi Kasus: Per-Connection Classifier pada Router MikroTik)",
        fs=20.0, bold=True, color=C_TEAL
    )

    # Clean divider
    rect(s0, 0.85, 4.22, 11.65, 0.018, fc=C_BORDER)
    rect(s0, 0.85, 4.21, 2.20, 0.045, fc=C_NAVY)

    # Author & Advisor columns (20 pt names, clear hierarchy)
    textbox(s0, 0.85, 4.46, 5.20, 0.30, "MAHASISWA", fs=11, bold=True, color=C_MUTED)
    textbox(s0, 0.85, 4.76, 5.20, 0.42, "Kasmil Papalia", fs=22, bold=True, color=C_NAVY)
    textbox(s0, 0.85, 5.20, 5.20, 0.34, "NIM: D082252011", fs=16, color=C_GRAY)

    textbox(s0, 6.45, 4.46, 6.05, 0.30, "PEMBIMBING", fs=11, bold=True, color=C_MUTED)
    textbox(s0, 6.45, 4.76, 6.05, 0.42, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", fs=19, bold=True, color=C_NAVY)
    textbox(s0, 6.45, 5.20, 6.05, 0.34, "NIP: 19750313 200912 1 003", fs=14, color=C_GRAY)

    # Institution + UNHAS Logo bottom
    logo_path = os.path.join(ASSETS, "logo_unhas.png")
    if os.path.exists(logo_path):
        add_picture_fit(s0, logo_path, 0.85, 5.86, 1.00, 1.22)
        ix = 2.00
    else:
        ix = 0.85
    textbox(
        s0, ix, 5.95, 8.80, 1.10,
        "Program Studi Magister Teknik Informatika\nDepartemen Teknik Informatika · Fakultas Teknik\nUniversitas Hasanuddin · 2026",
        fs=14.5, bold=True, color=C_NAVY, line_spacing=1.28
    )

    # Subtle jump to backup menu on cover bottom-right
    b_cov = add_nav_btn(s0, 10.95, 6.55, 1.75, 0.38, "Indeks Backup ↗", fc=C_BG_GRAY, ec=C_BORDER, color=C_NAVY, fs=10)
    nav_refs.append((b_cov, "menu"))

    set_notes(s0, (
        "Assalamualaikum warahmatullahi wabarakatuh. Yang terhormat Bapak dan Ibu Dewan Penguji serta "
        "Pembimbing, Dr. Eng. Ady Wahyudi Paundu. Saya Kasmil Papalia dari Program Studi Magister Teknik "
        "Informatika Universitas Hasanuddin. Hari ini saya akan memaparkan proposal tesis berjudul "
        "'Pengembangan Histeresis Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban "
        "Multi-WAN Fiber Optic dan Satelit LEO', dengan PCC Router MikroTik sebagai studi kasus implementasi. "
        "Paparan utama ini saya sampaikan dalam lima slide inti kurang dari lima menit."
    ))

    # ------------------------------------------------------------------
    # SLIDE 1 — LATAR BELAKANG (Slide 2) — 5 Alur + Diagram 4 Tingkat
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    b1 = add_main_chrome(
        s1, "SLIDE 1 / 5 · LATAR BELAKANG",
        "Latar Belakang",
        "Rujukan: Ma et al. (2023); Garcia et al. (2025); Cao et al. (2000); Duliades & Agtriadi (2026); studi pendahuluan (2026)."
    )
    nav_refs.append((b1, "menu"))

    # LEFT COLUMN (x=0.55..6.35, w=5.80): 5 Structured Points exactly per user text
    left_points = [
        ("1. Dinamika kualitas jaringan",
         "Integrasi Fiber Optic dan satelit LEO menghadirkan karakteristik kualitas jalur yang berbeda, terutama fluktuasi RTT dan packet loss pada jaringan satelit.",
         C_NAVY, C_BG_SOFT, 1.04),
        ("2. Keterbatasan load balancing statis",
         "Rasio pembagian beban tetap tidak mampu merespons degradasi kualitas jalur secara adaptif.",
         C_GRAY, C_BG_SOFT, 0.88),
        ("3. Tantangan load balancing dinamis",
         "Perpindahan koneksi aktif antar-ISP berpotensi mengubah alamat IP publik akibat perubahan jalur NAT sehingga mengganggu sesi koneksi klien.",
         C_RED, C_RED_BG, 1.12),
        ("4. Celah penelitian",
         "Diperlukan mekanisme pengambilan keputusan untuk menyesuaikan pembagian beban berdasarkan kualitas jalur dan kondisi operasional tanpa memindahkan sesi aktif.",
         C_NAVY, C_NAVY_SOFT, 1.18),
        ("5. Solusi yang diusulkan",
         "Pengembangan histeresis asimetris sekuensial dengan ambang adaptif untuk meningkatkan keandalan pembagian beban jaringan multi-WAN.",
         C_TEAL, C_TEAL_BG, 1.04),
    ]
    cur_y = 1.18
    for title_p, desc_p, col_p, bg_p, h_p in left_points:
        rect(s1, 0.55, cur_y, 5.80, h_p, fc=bg_p, ec=col_p if col_p in (C_RED, C_TEAL) else C_BORDER, lw=1.1 if col_p == C_TEAL else 0.9, rounded=True, radius=0.08)
        rect(s1, 0.55, cur_y + 0.05, 0.08, h_p - 0.10, fc=col_p)
        textbox(s1, 0.72, cur_y + 0.05, 5.52, 0.26, title_p, fs=12.5, bold=True, color=col_p)
        textbox(s1, 0.72, cur_y + 0.31, 5.52, h_p - 0.35, desc_p, fs=11.3, color=C_INK, line_spacing=1.14)
        cur_y += h_p + 0.11

    # RIGHT COLUMN (x=6.58..12.78, w=6.20): 4-Tier Visual Flow Diagram (per uploaded concept)
    dx, dw = 6.58, 6.20
    # Outer minimalist subtle container frame
    rect(s1, dx, 1.18, dw, 5.72, fc=C_BG_SOFT, ec=C_BORDER, lw=1.0, rounded=True, radius=0.04)

    # Tier 1: Jaringan Multi-WAN Heterogen
    ix, iw = dx + 0.18, dw - 0.36
    rect(s1, ix, 1.34, iw, 1.24, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True, radius=0.08)
    textbox(s1, ix, 1.40, iw, 0.28, "Jaringan Multi-WAN Heterogen", fs=13.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    # Two sub-items inside Tier 1 separated by subtle vertical divider
    rect(s1, ix + iw / 2 - 0.008, 1.76, 0.016, 0.70, fc=C_BORDER)
    textbox(s1, ix + 0.12, 1.74, iw / 2 - 0.24, 0.30, "Fiber Optic", fs=12.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    textbox(s1, ix + 0.12, 2.04, iw / 2 - 0.24, 0.44, "Degradasi saat kongesti", fs=10.8, color=C_GRAY, align=PP_ALIGN.CENTER)
    textbox(s1, ix + iw / 2 + 0.12, 1.74, iw / 2 - 0.24, 0.30, "Satelit LEO", fs=12.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    textbox(s1, ix + iw / 2 + 0.12, 2.04, iw / 2 - 0.24, 0.44, "Fluktuasi kualitas jalur\n(RTT & packet loss)", fs=10.5, color=C_GRAY, align=PP_ALIGN.CENTER, line_spacing=1.12)

    # Arrow 1 -> 2
    arrow_shape(s1, dx + dw / 2 - 0.10, 2.63, 0.20, 0.20, "down", C_GRAY)

    # Tier 2: Load Balancing Statis vs Load Balancing Dinamis (2 side-by-side boxes)
    hw = (iw - 0.16) / 2.0
    # Left box: Statis
    rect(s1, ix, 2.88, hw, 1.24, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True, radius=0.08)
    textbox(s1, ix + 0.08, 2.94, hw - 0.16, 0.28, "Load Balancing Statis", fs=12.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    rect(s1, ix + 0.22, 3.26, hw - 0.44, 0.014, fc=C_BORDER)
    textbox(s1, ix + 0.10, 3.34, hw - 0.20, 0.30, "✓  Menjaga konsistensi sesi", fs=10.5, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)
    textbox(s1, ix + 0.10, 3.66, hw - 0.20, 0.38, "✗  Tidak adaptif terhadap degradasi", fs=10.3, bold=True, color=C_RED, align=PP_ALIGN.CENTER)

    # Right box: Dinamis
    rx = ix + hw + 0.16
    rect(s1, rx, 2.88, hw, 1.24, fc=C_WHITE, ec=C_BORDER, lw=1.0, rounded=True, radius=0.08)
    textbox(s1, rx + 0.08, 2.94, hw - 0.16, 0.28, "Load Balancing Dinamis", fs=12.2, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    rect(s1, rx + 0.22, 3.26, hw - 0.44, 0.014, fc=C_BORDER)
    textbox(s1, rx + 0.10, 3.34, hw - 0.20, 0.30, "✓  Adaptif terhadap kualitas jalur", fs=10.5, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)
    textbox(s1, rx + 0.10, 3.64, hw - 0.20, 0.44, "✗  Risiko gangguan sesi jika koneksi\naktif dipindahkan (NAT)", fs=9.9, bold=True, color=C_RED, align=PP_ALIGN.CENTER, line_spacing=1.12)

    # Arrow 2 -> 3
    arrow_shape(s1, dx + dw / 2 - 0.10, 4.17, 0.20, 0.20, "down", C_GRAY)

    # Tier 3: Research Gap
    rect(s1, ix, 4.42, iw, 0.90, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.1, rounded=True, radius=0.08)
    textbox(s1, ix + 0.12, 4.47, iw - 0.24, 0.26, "Research Gap", fs=12.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    textbox(s1, ix + 0.16, 4.74, iw - 0.32, 0.52,
            "Bagaimana menghasilkan pembagian beban yang adaptif sekaligus menjaga konsistensi sesi koneksi?",
            fs=11.0, color=C_INK, align=PP_ALIGN.CENTER, line_spacing=1.16)

    # Arrow 3 -> 4
    arrow_shape(s1, dx + dw / 2 - 0.10, 5.37, 0.20, 0.20, "down", C_TEAL)

    # Tier 4: Metode yang Diusulkan (Teal highlighted box)
    rect(s1, ix, 5.62, iw, 1.12, fc=C_TEAL_BG, ec=C_TEAL, lw=1.6, rounded=True, radius=0.08)
    textbox(s1, ix + 0.10, 5.68, iw - 0.20, 0.24, "Metode yang Diusulkan", fs=10.5, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)
    textbox(s1, ix + 0.10, 5.93, iw - 0.20, 0.34, "Histeresis Asimetris Sekuensial dengan Ambang Adaptif",
            fs=13.0, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    rect(s1, ix + 0.35, 6.32, iw - 0.70, 0.014, fc=C_TEAL)
    textbox(s1, ix + 0.10, 6.38, iw - 0.20, 0.28, "Keandalan koneksi   •   Stabilitas keputusan   •   Pemanfaatan kapasitas",
            fs=10.4, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)

    set_notes(s1, (
        "Latar belakang penelitian ini berangkat dari dinamika kualitas jaringan multi-WAN heterogen yang "
        "menggabungkan Fiber Optic dan satelit LEO. Fiber Optic dapat mengalami degradasi saat kongesti, "
        "sedangkan satelit LEO mengalami fluktuasi RTT dan packet loss. Seperti terlihat pada diagram di sisi "
        "kanan, load balancing statis menjaga konsistensi sesi tetapi tidak adaptif terhadap degradasi. "
        "Sebaliknya, load balancing dinamis yang memindahkan koneksi aktif berisiko mengubah alamat IP publik "
        "akibat jalur NAT sehingga mengganggu sesi klien. Celah penelitiannya adalah bagaimana menghasilkan "
        "pembagian beban yang adaptif berdasarkan kualitas jalur dan kondisi operasional tanpa memindahkan "
        "sesi aktif. Sebagai solusi, kami mengusulkan histeresis asimetris sekuensial dengan ambang adaptif "
        "untuk menjaga keandalan koneksi, stabilitas keputusan, dan pemanfaatan kapasitas."
    ))

    # ------------------------------------------------------------------
    # SLIDE 2 — RUMUSAN MASALAH DAN HIPOTESIS (Slide 3)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    b2 = add_main_chrome(
        s2, "SLIDE 2 / 5 · RUMUSAN MASALAH & HIPOTESIS",
        "Rumusan Masalah dan Hipotesis",
        "Sumber: Subbab 1.3 (Rumusan Masalah) dan Subbab 1.4 (Hipotesis Penelitian) proposal_baru.docx."
    )
    nav_refs.append((b2, "menu"))

    # Focus Box: Rumusan Masalah (21 pt Bold)
    rect(s2, 0.55, 1.18, 12.23, 1.24, fc=C_NAVY, rounded=True)
    textbox(s2, 0.78, 1.26, 11.78, 0.26, "RUMUSAN MASALAH", fs=11, bold=True, color=C_TEAL_BG)
    textbox(
        s2, 0.78, 1.54, 11.78, 0.80,
        "“Bagaimana meningkatkan keandalan koneksi pada jaringan multi-WAN heterogen ketika terjadi degradasi kualitas jalur ISP berdasarkan parameter packet loss dan RTT?”",
        fs=20.0, bold=True, color=C_WHITE, line_spacing=1.22, valign=MSO_ANCHOR.MIDDLE
    )

    # Proposed Method Strip (17 pt)
    rect(s2, 0.55, 2.58, 12.23, 0.90, fc=C_TEAL_BG, ec=C_TEAL, lw=1.4, rounded=True)
    textbox(s2, 0.78, 2.64, 11.78, 0.24, "METODE YANG DIUSULKAN", fs=10.5, bold=True, color=C_TEAL)
    textbox(
        s2, 0.78, 2.88, 11.78, 0.54,
        "Histeresis asimetris sekuensial dengan ambang adaptif berbasis kondisi operasional untuk penyesuaian rasio pembagian beban secara dinamis.",
        fs=16.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE
    )

    # Two Hypothesis Columns (H1 & H2)
    # Left Column: H1
    rect(s2, 0.55, 3.68, 5.95, 3.22, fc=C_BG_SOFT, ec=C_NAVY, lw=1.3, rounded=True)
    rect(s2, 0.55, 3.68, 5.95, 0.54, fc=C_NAVY)
    textbox(s2, 0.75, 3.70, 5.55, 0.50, "H1 — Evaluasi Metode", fs=19, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    textbox(
        s2, 0.75, 4.34, 5.55, 1.48,
        "Metode usulan mampu menurunkan paparan koneksi pada jalur terdegradasi (E) pada kapasitas tertahan (U) yang setara serta menurunkan frekuensi rekonfigurasi (F) dibandingkan histeresis k-sampel-berturut dan CUSUM simetris.",
        fs=15.5, color=C_INK, line_spacing=1.22
    )
    # Visual metric pills for H1: E↓, F↓, U setara
    for px, lbl, bg, col in [(0.75, "E  ↓", C_TEAL_BG, C_TEAL), (2.68, "F  ↓", C_TEAL_BG, C_TEAL), (4.61, "U  setara", C_NAVY_SOFT, C_NAVY)]:
        rect(s2, px, 6.00, 1.72, 0.68, fc=bg, ec=col, lw=1.5, rounded=True, radius=0.18)
        textbox(s2, px, 6.00, 1.72, 0.68, lbl, fs=18, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Right Column: H2
    rect(s2, 6.83, 3.68, 5.95, 3.22, fc=C_BG_SOFT, ec=C_TEAL, lw=1.3, rounded=True)
    rect(s2, 6.83, 3.68, 5.95, 0.54, fc=C_TEAL)
    textbox(s2, 7.03, 3.70, 5.55, 0.50, "H2 — Evaluasi Implementasi", fs=19, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    textbox(
        s2, 7.03, 4.34, 5.55, 1.48,
        "Penerapan metode usulan pada PCC mampu menurunkan paparan koneksi pada jalur terdegradasi (E) dan meningkatkan QoS sisi klien (delay, jitter, packet loss, throughput) dibandingkan PCC statis.",
        fs=15.5, color=C_INK, line_spacing=1.22
    )
    # Visual metric pills for H2: E↓, QoS↑
    for px, lbl, bg, col in [(7.25, "E  ↓", C_TEAL_BG, C_TEAL), (9.95, "QoS  ↑", C_TEAL_BG, C_TEAL)]:
        rect(s2, px, 6.00, 2.38, 0.68, fc=bg, ec=col, lw=1.5, rounded=True, radius=0.18)
        textbox(s2, px, 6.00, 2.38, 0.68, lbl, fs=18, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    set_notes(s2, (
        "Rumusan masalah penelitian ini adalah bagaimana meningkatkan keandalan koneksi multi-WAN heterogen "
        "saat degradasi jalur ISP berdasarkan packet loss dan RTT. Untuk menjawabnya, kami mengusulkan "
        "histeresis asimetris sekuensial dengan ambang adaptif berbasis kondisi operasional. "
        "Kami merumuskan dua hipotesis. Pertama, H1 mengevaluasi metode: metode usulan menurunkan paparan "
        "jalur terdegradasi E pada kapasitas tertahan U yang setara serta menurunkan frekuensi rekonfigurasi F "
        "dibanding histeresis k-sampel-berturut dan CUSUM simetris. Kedua, H2 mengevaluasi implementasi pada "
        "aktuator PCC: metode usulan menurunkan E sekaligus meningkatkan QoS sisi klien dibanding PCC statis."
    ))

    # ------------------------------------------------------------------
    # SLIDE 3 — RESEARCH GAP DAN KEBARUAN PENELITIAN (Slide 4)
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    b3 = add_main_chrome(
        s3, "SLIDE 3 / 5 · RESEARCH GAP & KEBARUAN",
        "Research Gap dan Kebaruan Penelitian",
        "Referensi: Page (1954); Lorden (1971); Tartakovsky et al. (2006); Alhabo & Zhang (2018); Juan et al. (2022); Tournaire et al. (2023); Troia et al. (2025)."
    )
    nav_refs.append((b3, "menu"))

    # Left half: Comparison Table (editable native PPT table) + Research Gap box
    t_sh = s3.shapes.add_table(5, 2, Inches(0.55), Inches(1.18), Inches(6.25), Inches(3.45))
    t = t_sh.table
    t.columns[0].width = Inches(2.55)
    t.columns[1].width = Inches(3.70)
    style_cell(t.cell(0, 0), "Pendekatan Terdahulu", fs=14, bold=True, color=C_WHITE, bg=C_NAVY)
    style_cell(t.cell(0, 1), "Keterbatasan Utama", fs=14, bold=True, color=C_WHITE, bg=C_NAVY)
    cell_borders(t.cell(0, 0), "0F2D52")
    cell_borders(t.cell(0, 1), "0F2D52")

    gap_rows = [
        ("Load balancing statis", "Rasio tidak adaptif terhadap degradasi jalur"),
        ("Histeresis k-sampel-berturut", "Kurang mampu mengakumulasi bukti secara fleksibel"),
        ("CUSUM simetris", "Ambang evakuasi dan pemulihan ditetapkan sama"),
        ("Histeresis berbasis heuristik", "Ambang belum diturunkan dari konsekuensi per-koneksi"),
    ]
    for ri, (pnd, ket) in enumerate(gap_rows, start=1):
        bg = C_WHITE if ri % 2 == 1 else C_BG_SOFT
        style_cell(t.cell(ri, 0), pnd, fs=13.5, bold=True, color=C_NAVY, bg=bg)
        style_cell(t.cell(ri, 1), ket, fs=13.5, color=C_INK, bg=bg)
        cell_borders(t.cell(ri, 0))
        cell_borders(t.cell(ri, 1))

    # Research Gap callout bottom-left
    rect(s3, 0.55, 4.82, 6.25, 2.08, fc=C_RED_BG, ec=C_RED, lw=1.3, rounded=True)
    textbox(s3, 0.75, 4.92, 5.85, 0.30, "RESEARCH GAP", fs=12.5, bold=True, color=C_RED)
    textbox(
        s3, 0.75, 5.26, 5.85, 1.54,
        "Belum ditemukan perumusan ambang evakuasi dan pemulihan secara terpisah yang diturunkan secara analitis dari komitmen per-koneksi dan kondisi operasional jaringan multi-WAN.",
        fs=15.5, color=C_INK, line_spacing=1.24
    )

    # Right half: Novelty Title + 3 Components + Theory vs Novelty boundary
    rect(s3, 7.05, 1.18, 5.73, 1.05, fc=C_TEAL, rounded=True)
    textbox(s3, 7.25, 1.24, 5.33, 0.26, "KEBARUAN UTAMA PENELITIAN", fs=10.5, bold=True, color=C_TEAL_BG)
    textbox(s3, 7.25, 1.50, 5.33, 0.66, "Histeresis Asimetris Sekuensial dengan Ambang Adaptif Berbasis Kondisi Operasional",
            fs=15.5, bold=True, color=C_WHITE, line_spacing=1.15)

    # 3 component native cards
    comps = [
        (2.38, "1. Sekuensial", "Akumulasi bukti degradasi & pemulihan menggunakan CUSUM dua arah.", C_NAVY, C_BG_SOFT),
        (3.42, "2. Asimetris", "Membedakan konsekuensi kesalahan keputusan evakuasi vs pemulihan.", C_NAVY, C_BG_SOFT),
        (4.46, "3. Adaptif", "Ambang diturunkan dari fungsi objektif, komitmen per-koneksi, laju & umur koneksi, serta headroom.", C_TEAL, C_TEAL_BG),
    ]
    for cy, ct, cd, col, bg in comps:
        rect(s3, 7.05, cy, 5.73, 0.92, fc=bg, ec=col, lw=1.2, rounded=True)
        rect(s3, 7.05, cy + 0.06, 0.09, 0.80, fc=col)
        textbox(s3, 7.26, cy + 0.06, 5.38, 0.30, ct, fs=15.0, bold=True, color=col)
        textbox(s3, 7.26, cy + 0.36, 5.38, 0.52, cd, fs=13.2, color=C_INK, line_spacing=1.15)

    # Clarification box: Landasan Teori vs Kebaruan
    rect(s3, 7.05, 5.50, 5.73, 1.40, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.1, rounded=True)
    textbox(s3, 7.25, 5.56, 5.35, 0.26, "BATAS LANDASAN TEORI VS KEBARUAN", fs=10.5, bold=True, color=C_NAVY)
    textbox(
        s3, 7.25, 5.84, 5.35, 1.00,
        "CUSUM dan histeresis merupakan landasan teori; kebaruan utama adalah penurunan ambang asimetris secara adaptif dari konsekuensi keputusan per-koneksi (PCC MikroTik hanya aktuator).",
        fs=12.2, color=C_INK, line_spacing=1.15
    )

    set_notes(s3, (
        "Pada tabel kiri terlihat keterbatasan empat pendekatan terdahulu: load balancing statis tidak adaptif, "
        "histeresis k-sampel kurang fleksibel mengakumulasi bukti, CUSUM simetris menyamakan ambang kedua arah, "
        "dan histeresis heuristik belum menurunkan ambang dari komitmen per-koneksi. Celah inilah yang kami isi. "
        "Kebaruan utama kami adalah histeresis asimetris sekuensial dengan ambang adaptif yang terdiri atas tiga "
        "komponen: sekuensial lewat CUSUM dua arah, asimetris karena biaya salah evakuasi dan salah pulih berbeda, "
        "serta adaptif terhadap laju koneksi, umur koneksi, dan headroom. Kami tegaskan bahwa CUSUM dan histeresis "
        "adalah landasan teori, sedangkan penurunan ambang adaptif berbasis komitmen per-koneksi adalah kebaruan utama."
    ))

    # ------------------------------------------------------------------
    # SLIDE 4 — RANCANGAN EKSPERIMEN DAN PENGUJIAN (Slide 5)
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    b4 = add_main_chrome(
        s4, "SLIDE 4 / 5 · RANCANGAN EKSPERIMEN",
        "Rancangan Eksperimen dan Pengujian",
        "Desain kuasi-eksperimental 3 WAN (1 Fiber Optic + 2 LEO Starlink) · Sumber: Subbab 2.6–2.7, Tabel 7–9."
    )
    nav_refs.append((b4, "menu"))

    # Top row: 4 Validation Stages Chain (Replay -> Shadow -> Active -> Evaluasi)
    textbox(s4, 0.55, 1.12, 12.23, 0.30, "Tahapan Validasi Berjenjang (3 WAN: 1 Fiber Optic + 2 Satelit LEO Starlink)",
            fs=16.5, bold=True, color=C_NAVY)
    stages = [
        (0.55, "1. Replay Data", "Bandingkan A–D pada rekaman pengamatan yang identik.", C_NAVY, C_BG_SOFT),
        (3.69, "2. Shadow Mode", "Evaluasi keputusan real-time tanpa ubah konfigurasi router.", C_NAVY, C_BG_SOFT),
        (6.83, "3. Implementasi Aktif", "Bandingkan PCC statis (A) vs Usulan (D) pada produksi.", C_TEAL, C_TEAL_BG),
        (9.97, "4. Evaluasi", "Uji efektivitas & statistik berdasarkan H1 dan H2.", C_NAVY, C_NAVY_SOFT),
    ]
    for sx, st, sd, col, bg in stages:
        rect(s4, sx, 1.48, 2.81, 1.24, fc=bg, ec=col, lw=1.3, rounded=True)
        textbox(s4, sx + 0.12, 1.56, 2.58, 0.32, st, fs=14.5, bold=True, color=col)
        textbox(s4, sx + 0.12, 1.90, 2.58, 0.76, sd, fs=12.6, color=C_INK, line_spacing=1.18)
    for ax_x in (3.41, 6.55, 9.69):
        arrow_shape(s4, ax_x, 1.98, 0.23, 0.24, "right", C_GRAY)

    # Middle-Left: 4 Main Scenarios A-D (native cards)
    textbox(s4, 0.55, 2.88, 6.00, 0.30, "Empat Skenario Pengujian Utama", fs=16.5, bold=True, color=C_NAVY)
    scens = [
        ("A", "PCC Statis (Rasio 1:1:1)", C_RED, C_RED_BG),
        ("B", "Histeresis k-Sampel-Berturut", C_GRAY, C_BG_SOFT),
        ("C", "CUSUM Dua Arah Simetris (h↑ = h↓)", C_GRAY, C_BG_SOFT),
        ("D", "Usulan: Histeresis Asimetris Sekuensial Adaptif", C_TEAL, C_TEAL_BG),
    ]
    for idx, (kd, nm, col, bg) in enumerate(scens):
        sy = 3.24 + idx * 0.62
        rect(s4, 0.55, sy, 0.56, 0.52, fc=col, rounded=True, radius=0.15)
        textbox(s4, 0.55, sy, 0.56, 0.52, kd, fs=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        rect(s4, 1.18, sy, 5.42, 0.52, fc=bg, ec=col, lw=1.1 if kd == "D" else 0.8, rounded=True, radius=0.12)
        textbox(s4, 1.32, sy, 5.18, 0.52, nm, fs=14.5, bold=(kd == "D"), color=C_NAVY if kd == "D" else C_INK, valign=MSO_ANCHOR.MIDDLE)

    # Bottom-Left: Hypothesis Test Pairing box
    rect(s4, 0.55, 5.84, 6.05, 1.06, fc=C_NAVY_SOFT, ec=C_NAVY, lw=1.2, rounded=True)
    textbox(s4, 0.72, 5.91, 5.70, 0.26, "PENGUJIAN HIPOTESIS", fs=11, bold=True, color=C_NAVY)
    textbox(s4, 0.72, 6.20, 5.70, 0.62,
            "H1: Skenario D dibandingkan B & C  (E pada U setara, dan F)\nH2: Skenario D dibandingkan A  (E dan QoS sisi klien)",
            fs=13.5, bold=True, color=C_INK, line_spacing=1.26)

    # Right side: Conditions & 4 Evaluation Indicators
    rect(s4, 6.83, 2.88, 5.95, 2.02, fc=C_BG_SOFT, ec=C_BORDER, lw=1.1, rounded=True)
    textbox(s4, 7.03, 2.98, 5.55, 0.30, "Kondisi Pengujian", fs=16, bold=True, color=C_NAVY)
    bullets(s4, 7.03, 3.34, 5.55, 1.50, [
        "Kondisi normal & degradasi jalur Fiber Optic.",
        "Degradasi jalur Starlink & degradasi bersamaan kedua Starlink (SRLG).",
        "Kapasitas cadangan (headroom) longgar dan terbatas.",
    ], fs=13.8, space_after=6)

    rect(s4, 6.83, 5.04, 5.95, 1.86, fc=C_TEAL_BG, ec=C_TEAL, lw=1.2, rounded=True)
    textbox(s4, 7.03, 5.12, 5.55, 0.30, "Empat Indikator Evaluasi Utama", fs=16, bold=True, color=C_TEAL)
    bullets(s4, 7.03, 5.46, 5.55, 1.38, [
        ("E: ", "paparan koneksi pada jalur terdegradasi."),
        ("U & F: ", "kapasitas sehat tertahan & frekuensi rekonfigurasi."),
        ("QoS: ", "delay, jitter, packet loss, dan throughput klien."),
    ], fs=13.8, space_after=4)

    set_notes(s4, (
        "Pengujian dirancang secara kuasi-eksperimental pada topologi tiga WAN: satu Fiber Optic dan dua Starlink. "
        "Validasi berjalan dalam empat tahap berjenjang: dimulai dari Replay Data dengan masukan identik, "
        "dilanjutkan Shadow Mode real-time tanpa mengubah router, lalu Implementasi Aktif pada produksi, dan "
        "Evaluasi statistik. Kami membandingkan empat skenario utama: A PCC statis, B histeresis k-sampel, "
        "C CUSUM simetris, dan D metode usulan pada berbagai kondisi—normal, degradasi FO, Starlink tunggal, "
        "degradasi bersamaan dua Starlink, serta headroom longgar maupun terbatas. Kinerja diukur melalui E, U, F, "
        "dan QoS klien untuk menguji H1 antara D terhadap B dan C, serta H2 antara D terhadap A."
    ))

    # ------------------------------------------------------------------
    # SLIDE 5 — TARGET HASIL DAN KONTRIBUSI PENELITIAN (Slide 6)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    b5 = add_main_chrome(
        s5, "SLIDE 5 / 5 · TARGET HASIL & KONTRIBUSI",
        "Target Hasil dan Kontribusi Penelitian",
        "Seluruh target di atas merupakan hasil yang diharapkan (hipotesis yang akan diuji), bukan hasil akhir penelitian."
    )
    nav_refs.append((b5, "menu"))

    # Top row: 4 Target Outcome Indicators (explicitly labeled TARGET YANG DIHARAPKAN)
    textbox(s5, 0.55, 1.12, 12.23, 0.28, "Target Hasil yang Diharapkan (Belum Diuji pada Fase Aktif)",
            fs=15.0, bold=True, color=C_TEAL)
    targets = [
        (0.55, "E  ↓", "Paparan jalur terdegradasi menurun", C_TEAL, C_TEAL_BG),
        (3.69, "F  ↓", "Frekuensi rekonfigurasi & flapping berkurang", C_TEAL, C_TEAL_BG),
        (6.83, "U terkendali", "Pemanfaatan kapasitas sehat tetap terjaga", C_NAVY, C_NAVY_SOFT),
        (9.97, "QoS  ↑", "Kualitas layanan sisi klien meningkat", C_TEAL, C_TEAL_BG),
    ]
    for tx, metric, desc, col, bg in targets:
        rect(s5, tx, 1.46, 2.81, 1.12, fc=bg, ec=col, lw=1.4, rounded=True)
        textbox(s5, tx + 0.10, 1.52, 2.61, 0.44, metric, fs=22, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        textbox(s5, tx + 0.10, 1.98, 2.61, 0.54, desc, fs=12.4, color=C_INK, align=PP_ALIGN.CENTER, line_spacing=1.14)

    # Middle: Two Contribution Columns (Teoretis & Praktis)
    rect(s5, 0.55, 2.74, 5.95, 2.94, fc=C_BG_SOFT, ec=C_NAVY, lw=1.2, rounded=True)
    rect(s5, 0.55, 2.74, 5.95, 0.46, fc=C_NAVY)
    textbox(s5, 0.75, 2.76, 5.55, 0.42, "Kontribusi Teoretis", fs=17, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    bullets(s5, 0.75, 3.26, 5.55, 2.36, [
        "Model keputusan yang memuat komitmen per-koneksi secara eksplisit.",
        "Penurunan ambang evakuasi & pemulihan secara analitis berbasis fungsi objektif.",
        "Mekanisme adaptasi ambang terhadap kondisi operasional jaringan.",
        "Model umum yang tidak bergantung pada merek perangkat tertentu.",
    ], fs=13.0, space_after=4.5, line_spacing=1.14)

    rect(s5, 6.83, 2.74, 5.95, 2.94, fc=C_BG_SOFT, ec=C_TEAL, lw=1.2, rounded=True)
    rect(s5, 6.83, 2.74, 5.95, 0.46, fc=C_TEAL)
    textbox(s5, 7.03, 2.76, 5.55, 0.42, "Kontribusi Praktis", fs=17, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    bullets(s5, 7.03, 3.30, 5.55, 2.30, [
        "Penyesuaian rasio pembagian beban secara otomatis berdasarkan kualitas jalur.",
        "Implementasi pada PCC MikroTik tanpa memindahkan koneksi aktif antar-gateway.",
        "Potensi penerapan pada pembagi berbasis hash lain (ECMP, nftables Linux, SD-WAN).",
    ], fs=14.2, space_after=8, line_spacing=1.20)

    # Bottom Closing Key Message Banner: Reliable Dynamic Load Balancing
    rect(s5, 0.55, 5.84, 12.23, 1.08, fc=C_NAVY, rounded=True)
    textbox(s5, 0.80, 5.92, 9.60, 0.42, "Reliable Dynamic Load Balancing",
            fs=22.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
    textbox(s5, 0.80, 6.38, 9.60, 0.44,
            "Pembagian beban yang adaptif terhadap kualitas jalur, stabil dalam pengambilan keputusan, dan andal menjaga koneksi pelanggan.",
            fs=13.5, color=C_TEAL_BG, valign=MSO_ANCHOR.MIDDLE)
    b_qa = add_nav_btn(s5, 10.62, 6.14, 1.95, 0.48, "Buka Backup Slides →",
                       fc=C_TEAL, ec=C_WHITE, color=C_WHITE, fs=11, bold=True)
    nav_refs.append((b_qa, "menu"))

    set_notes(s5, (
        "Sebagai target hasil yang diharapkan dari pengujian nanti, metode usulan diharapkan mampu menurunkan "
        "paparan jalur terdegradasi E, menekan frekuensi rekonfigurasi dan flapping F, menjaga kapasitas tertahan "
        "U tetap terkendali, serta meningkatkan QoS sisi klien. Secara teoretis, penelitian ini menyumbangkan "
        "model keputusan berbasis komitmen per-koneksi dan penurunan analitis ambang adaptif yang netral perangkat. "
        "Secara praktis, sistem menghadirkan penyesuaian rasio otomatis pada PCC MikroTik tanpa memindahkan "
        "koneksi aktif serta dapat direplikasi ke aktuator hash lainnya. Demikian paparan utama kami menuju "
        "Reliable Dynamic Load Balancing. Terima kasih, kami siap memasuki sesi tanya jawab dengan dukungan "
        "backup slides."
    ))

    # ------------------------------------------------------------------
    # SLIDE 7 — MENU NAVIGASI BACKUP SLIDES (20 Hyperlink Buttons)
    # ------------------------------------------------------------------
    s_menu = prs.slides.add_slide(blank)
    set_bg(s_menu, C_WHITE)
    rect(s_menu, 0, 0, 13.333, 0.08, fc=C_NAVY)
    textbox(s_menu, 0.55, 0.18, 8.80, 0.46, "Indeks Navigasi Backup Slides (Sesi Tanya Jawab)",
            fs=25, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    textbox(s_menu, 0.55, 0.64, 9.80, 0.28, "Klik salah satu topik B1–B20 untuk melompat langsung ke penjelasan rinci, persamaan, dan data empiris.",
            fs=11.5, color=C_GRAY)
    b_back_main = add_nav_btn(s_menu, 10.75, 0.26, 2.05, 0.38, "← Kembali ke Slide Utama",
                              target_slide=s5, fc=C_NAVY, ec=C_NAVY, color=C_WHITE, fs=10)
    rect(s_menu, 0.55, 0.98, 12.23, 0.015, fc=C_BORDER)

    groups = [
        ("A. Konteks & Literatur (B1–B4)", C_NAVY, [
            ("B1", "State of the Art & Matriks Literatur"),
            ("B2", "Karakteristik Degradasi FO & LEO"),
            ("B3", "Mekanisme PCC Statis & Dinamis"),
            ("B4", "Komitmen Per-Koneksi & NAT"),
        ]),
        ("B. Metodologi & Arsitektur (B5–B8)", C_BLUE, [
            ("B5", "Metodologi Kerangka NDLC"),
            ("B6", "Topologi Jaringan Penelitian"),
            ("B7", "Arsitektur Kontroler Eksternal"),
            ("B8", "Flowchart Dua Loop (Cepat & Lambat)"),
        ]),
        ("C. Formulasi Matematis (B9–B15)", C_TEAL, [
            ("B9", "Pers. (1): Klasifikasi Loss & RTT"),
            ("B10", "Pers. (2): Model Distribusi q0 & q1"),
            ("B11", "Pers. (3): Log-Likelihood Ratio (LLR)"),
            ("B12", "Pers. (4–5): CUSUM Dua Arah & Lorden"),
            ("B13", "Mekanisme Histeresis Asimetris"),
            ("B14", "Pers. (6–9): Ambang Adaptif & Headroom"),
            ("B15", "Pers. (10): Peta Aksi SRLG & Kuantisasi"),
        ]),
        ("D. Data, Pengujian & Referensi (B16–B20)", C_NAVY, [
            ("B16", "Data Empiris Studi Pendahuluan"),
            ("B17", "Analisis Trade-Off E, U, dan F"),
            ("B18", "Variabel & Skenario Pengujian"),
            ("B19", "Metode Analisis Statistik & Hipotesis"),
            ("B20", "Batasan Penelitian & Referensi"),
        ]),
    ]

    menu_buttons = {}
    col_x = [0.55, 6.80]
    # Left column: Group A (y=1.15) & Group B (y=4.10)
    # Right column: Group C (y=1.15) & Group D (y=4.95) -- wait Group C has 7 items, Group D has 5 items -> put A(4)+B(4) = 8 on left, C(7) middle, D(5) right? Better: 2 balanced columns!
    # Left col (x=0.55, w=5.95): Group A (4 items) + Group D (5 items) = 9 items? Better keep sequential order A->B->C->D across 2 columns:
    # Actually 3 columns is SO clean: Col 1 = A (4) + B (4) [8 items], Col 2 = C (7 items), Col 3 = D (5 items)!
    # Let's check widths: 3 cols x 3.92 in + 2 gaps x 0.23 in = 12.22 in! Fits 100% cleanly!
    # Col 1 (x=0.55): Group A (4) y=1.14..3.88, Group B (4) y=4.08..6.86
    # Col 2 (x=4.70): Group C (7) y=1.14..6.86
    # Col 3 (x=8.85): Group D (5) y=1.14..5.25 + Legend Box y=5.48..6.86
    layout_spec = [
        (0, 0.55, 1.14, 3.92, 0.54),  # A
        (1, 0.55, 4.10, 3.92, 0.54),  # B
        (2, 4.70, 1.14, 3.92, 0.68),  # C (7 items -> 7*0.68 = 4.76 + header 0.42 = 5.18)
        (3, 8.85, 1.14, 3.93, 0.68),  # D (5 items)
    ]
    for gi, gx, gy, gw, step_h in layout_spec:
        gtitle, gcol, gitems = groups[gi]
        rect(s_menu, gx, gy, gw, 0.40, fc=gcol, rounded=True, radius=0.14)
        textbox(s_menu, gx + 0.12, gy, gw - 0.24, 0.40, gtitle, fs=12.0, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE)
        for ii, (code, label) in enumerate(gitems):
            by = gy + 0.48 + ii * step_h
            bh = step_h - 0.08
            btn = add_nav_btn(s_menu, gx, by, gw, bh, f"{code}  ·  {label}",
                              fc=C_BG_SOFT, ec=C_BORDER, color=C_NAVY, fs=11.0, bold=False)
            btn.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
            btn.text_frame.margin_left = Inches(0.14)
            menu_buttons[code] = btn

    # Info card bottom right (Col 3)
    rect(s_menu, 8.85, 5.18, 3.93, 1.72, fc=C_TEAL_BG, ec=C_TEAL, lw=1.1, rounded=True)
    textbox(s_menu, 9.02, 5.28, 3.60, 0.28, "PANDUAN LABEL DATA", fs=10.5, bold=True, color=C_TEAL)
    bullets(s_menu, 9.02, 5.58, 3.60, 1.25, [
        ("DATA EMPIRIS: ", "rekaman pra-penelitian 45 & 106 jam."),
        ("ILUSTRASI NUMERIK: ", "contoh hitung mekanisme rumus."),
        ("TARGET HASIL: ", "hipotesis yang akan diuji."),
    ], fs=10.5, space_after=4)

    rect(s_menu, 0.55, 7.08, 12.23, 0.012, fc=C_BORDER)
    textbox(s_menu, 0.55, 7.12, 12.23, 0.28, "Navigasi Interaktif · Seminar Proposal Tesis Magister Teknik Informatika UNHAS 2026",
            fs=9.0, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    set_notes(s_menu, "Slide menu navigasi untuk mengakses 20 backup slides secara langsung selama sesi tanya jawab bersama dewan penguji.")

    return [s0, s1, s2, s3, s4, s5], s_menu, menu_buttons
