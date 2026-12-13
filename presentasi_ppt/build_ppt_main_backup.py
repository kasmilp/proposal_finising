# -*- coding: utf-8 -*-
"""Build the 22-slide Master's Thesis Proposal Seminar Presentation:
- Part A (Slides 1-7): Main Presentation (5-minute cap; speaker notes <= 4m 30s;
  80% visual / 20% text; concept-first without formula overload).
- Part B (Slides 8-22): 15 Interactive Backup Slides (B1 Interactive TOC + B2-B15
  detailed proofs, equations (1)-(10), empirical tables/figures, and methodology),
  fully linked with native PowerPoint internal slide-jump hyperlinks.

Source of truth: `proposal_baru.docx`.
Output: `presentasi_ppt/Presentasi_Sempro_Main_Backup_2026.pptx`.
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets_main_backup")
MEDIA_DIR = os.path.join(ASSET_DIR, "proposal_media")
OUT_PPTX = os.path.join(BASE_DIR, "Presentasi_Sempro_Main_Backup_2026.pptx")

# ---------------------------------------------------------------------------
# Color Palette (Synchronized with gen_main_backup_assets.py)
# ---------------------------------------------------------------------------
C_NAVY     = RGBColor(0x0B, 0x1F, 0x3A)
C_NAVY_L   = RGBColor(0x1B, 0x36, 0x5D)
C_BLUE     = RGBColor(0x1D, 0x5B, 0x9B)
C_BLUE_B   = RGBColor(0x25, 0x63, 0xEB)
C_BLUE_T   = RGBColor(0xEF, 0xF6, 0xFF)
C_TEAL     = RGBColor(0x0F, 0x76, 0x6E)
C_TEAL_T   = RGBColor(0xF0, 0xFD, 0xFA)
C_GREEN    = RGBColor(0x15, 0x80, 0x3D)
C_GREEN_T  = RGBColor(0xDC, 0xFC, 0xE7)
C_RED      = RGBColor(0xB9, 0x1C, 0x1C)
C_RED_T    = RGBColor(0xFE, 0xE2, 0xE2)
C_AMBER    = RGBColor(0xB4, 0x53, 0x09)
C_AMBER_T  = RGBColor(0xFE, 0xF3, 0xC7)
C_PURPLE   = RGBColor(0x6D, 0x28, 0xD9)
C_PURPLE_T = RGBColor(0xF3, 0xE8, 0xFF)
C_SLATE    = RGBColor(0x47, 0x55, 0x69)
C_MUTED    = RGBColor(0x64, 0x74, 0x8B)
C_BORDER   = RGBColor(0xCB, 0xD5, 0xE1)
C_BG_SOFT  = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)
C_GOLD     = RGBColor(0xD9, 0x77, 0x06)

FONT_NAME = "Segoe UI"


# ---------------------------------------------------------------------------
# Low-Level Shape & Text Helpers
# ---------------------------------------------------------------------------
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill=C_WHITE, line=None, lw=1.0, rounded=False, radius=0.08):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(stype, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(slide, x, y, w, h, text, size=10, color=C_NAVY, bold=False,
                italic=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_sp=1.15):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, ln in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_sp
        r = p.add_run()
        r.text = ln
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
    return tb


def add_pill(slide, x, y, w, h, text, fill=C_BLUE, tc=C_WHITE, size=8.5,
             target_slide=None, line=None):
    sh = add_rect(slide, x, y, w, h, fill=fill, line=line, lw=0.9 if line else 0,
                  rounded=True, radius=0.45)
    tf = sh.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.01)
    tf.margin_bottom = Inches(0.01)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_NAME
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = tc
    if target_slide is not None:
        sh.click_action.target_slide = target_slide
    return sh


def add_pic_fit(slide, path, x, y, max_w, max_h):
    from PIL import Image
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    ox = x + (max_w - w) / 2
    oy = y + (max_h - h) / 2
    return slide.shapes.add_picture(path, Inches(ox), Inches(oy), Inches(w), Inches(h))


def set_notes(slide, text):
    ns = slide.notes_slide
    tf = ns.notes_text_frame
    tf.text = text


def add_styled_table(slide, x, y, w, h, headers, rows, col_widths=None,
                     font_size=8.2, header_fill=C_NAVY, stripe_fill=C_BG_SOFT,
                     highlight_last=False, left_align_all=False, bold_first_col=True):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)
    # Header row
    for c, htxt in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.06)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.03)
        cell.margin_bottom = Inches(0.03)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if (left_align_all or c <= 1) else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for r_idx, row in enumerate(rows, start=1):
        is_hl = highlight_last and (r_idx == len(rows))
        bg = C_GREEN_T if is_hl else (stripe_fill if r_idx % 2 == 0 else C_WHITE)
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.025)
            cell.margin_bottom = Inches(0.025)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (left_align_all or c <= 1) else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size - 0.2)
            r.font.bold = ((c == 0) and bold_first_col) or is_hl
            r.font.color.rgb = C_GREEN if (is_hl and c == 0) else C_NAVY
    return tbl_shape


# ---------------------------------------------------------------------------
# Chrome: Standardized Header & Footer Bars (Main vs Backup)
# ---------------------------------------------------------------------------
def chrome_main(slide, slide_num, title, subtitle, epistemic_badge=None,
                backup_jumps=None, slides_map=None, citation=""):
    set_slide_bg(slide, C_WHITE)
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.08, fill=C_NAVY)
    # Section pill
    add_pill(slide, 0.42, 0.20, 2.05, 0.26, f"SLIDE UTAMA  ·  {slide_num} / 7", fill=C_BLUE, size=7.8)
    # Epistemic badge (optional)
    if epistemic_badge:
        b_text, b_fill = epistemic_badge
        add_pill(slide, 2.58, 0.20, 2.75, 0.26, b_text, fill=b_fill, size=7.4)

    # Title & subtitle
    add_textbox(slide, 0.40, 0.50, 12.50, 0.42, title, size=20.5, color=C_NAVY, bold=True)
    if subtitle:
        add_textbox(slide, 0.40, 0.90, 12.50, 0.28, subtitle, size=10.2, color=C_SLATE)

    # Hairline under header
    add_rect(slide, 0.42, 1.20, 12.49, 0.015, fill=C_BORDER)

    # Footer bar
    add_rect(slide, 0, 7.04, 13.333, 0.46, fill=C_BG_SOFT)
    add_rect(slide, 0, 7.04, 13.333, 0.015, fill=C_BORDER)
    if citation:
        add_textbox(slide, 0.40, 7.12, 6.90, 0.28, citation, size=7.6, color=C_MUTED)

    # Right navigation buttons (always includes Backup Hub B1)
    rx = 12.92
    # Universal Backup TOC button
    bw = 1.62
    rx -= bw
    add_pill(slide, rx, 7.13, bw, 0.27, "☰ Daftar Backup ↗", fill=C_NAVY, tc=C_WHITE,
             size=7.6, target_slide=slides_map[8])

    if backup_jumps:
        for lbl, target_idx in reversed(backup_jumps):
            pw = max(1.18, len(lbl) * 0.082 + 0.30)
            rx -= (pw + 0.08)
            add_pill(slide, rx, 7.13, pw, 0.27, lbl, fill=C_BLUE_T, tc=C_BLUE,
                     size=7.4, target_slide=slides_map[target_idx], line=C_BLUE)


def chrome_backup(slide, b_code, title, subtitle, return_main_num, slides_map,
                  epistemic_badge=None, citation="", cur_idx=9):
    set_slide_bg(slide, C_WHITE)
    # Top accent bar (Teal/Navy for Backup Slides)
    add_rect(slide, 0, 0, 13.333, 0.08, fill=C_TEAL)

    # Left pills
    add_pill(slide, 0.42, 0.19, 1.72, 0.26, f"CADANGAN  ·  {b_code} / 15", fill=C_TEAL, size=7.8)
    if epistemic_badge:
        b_text, b_fill = epistemic_badge
        add_pill(slide, 2.24, 0.19, 2.75, 0.26, b_text, fill=b_fill, size=7.4)

    # Top-right two-way navigation buttons (Return to Main + Backup TOC)
    add_pill(slide, 9.52, 0.18, 1.68, 0.28, "☰ Daftar Backup", fill=C_NAVY, tc=C_WHITE,
             size=7.8, target_slide=slides_map[8])
    add_pill(slide, 11.28, 0.18, 1.64, 0.28, f"↩ Utama (S{return_main_num})", fill=C_BLUE, tc=C_WHITE,
             size=7.8, target_slide=slides_map[return_main_num])

    # Title & subtitle
    add_textbox(slide, 0.40, 0.49, 12.50, 0.40, title, size=19.0, color=C_NAVY, bold=True)
    if subtitle:
        add_textbox(slide, 0.40, 0.87, 12.50, 0.26, subtitle, size=9.8, color=C_SLATE)

    add_rect(slide, 0.42, 1.16, 12.49, 0.015, fill=C_BORDER)

    # Footer bar with prev/next Q&A stepper
    add_rect(slide, 0, 7.06, 13.333, 0.44, fill=C_BG_SOFT)
    add_rect(slide, 0, 7.06, 13.333, 0.015, fill=C_BORDER)
    if citation:
        add_textbox(slide, 0.40, 7.13, 9.70, 0.28, citation, size=7.5, color=C_MUTED)

    if cur_idx > 8:
        add_pill(slide, 10.74, 7.14, 1.04, 0.25, "◀ Sebelum", fill=C_WHITE, tc=C_NAVY,
                 size=7.4, target_slide=slides_map[cur_idx - 1], line=C_BORDER)
    if cur_idx < 22:
        add_pill(slide, 11.86, 7.14, 1.04, 0.25, "Berikut ▶", fill=C_WHITE, tc=C_NAVY,
                 size=7.4, target_slide=slides_map[cur_idx + 1], line=C_BORDER)


# ---------------------------------------------------------------------------
# Build Entire 22-Slide Deck
# ---------------------------------------------------------------------------
def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Pre-create all 22 slides so every hyperlink can target any slide cleanly
    S = {}
    for i in range(1, 23):
        S[i] = prs.slides.add_slide(blank)

    main_durations = {}
    main_words = {}

    def record_main_notes(idx, dur_s, text):
        set_notes(S[idx], text)
        main_durations[idx] = dur_s
        # Count spoken words excluding bracketed header lines
        spoken = " ".join(ln for ln in text.splitlines() if not ln.strip().startswith("["))
        main_words[idx] = len(spoken.split())

    # =======================================================================
    # SLIDE 1 — JUDUL PENELITIAN (Main 1/7)
    # =======================================================================
    s1 = S[1]
    set_slide_bg(s1, C_NAVY)
    # Left subtle light stripe & right cover graphic
    add_rect(s1, 0, 0, 0.16, 7.5, fill=C_GOLD)
    add_rect(s1, 0.16, 0, 7.55, 7.5, fill=C_NAVY)

    # Unhas Crest + University header
    unhas_logo = os.path.join(MEDIA_DIR, "image2.png")
    if os.path.exists(unhas_logo):
        add_pic_fit(s1, unhas_logo, 0.50, 0.42, 0.85, 0.96)
    add_textbox(s1, 1.48, 0.46, 6.00, 0.85,
                "SEMINAR PROPOSAL TESIS  ·  MAGISTER TEKNIK INFORMATIKA\n"
                "DEPARTEMEN TEKNIK INFORMATIKA  ·  FAKULTAS TEKNIK\n"
                "UNIVERSITAS HASANUDDIN  ·  2026",
                size=9.5, color=RGBColor(0xBF, 0xDB, 0xFE), bold=True, line_sp=1.25)

    add_pill(s1, 0.50, 1.54, 4.10, 0.30, "PRESENTASI UTAMA (5 MENIT)  +  15 SLIDE CADANGAN",
             fill=C_BLUE_B, tc=C_WHITE, size=8.0)

    # Main Thesis Title (Verbatim from proposal_baru.docx)
    add_textbox(s1, 0.48, 1.98, 7.05, 2.35,
                "Pengembangan Histeresis Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban Multi-WAN Fiber Optic dan Satelit LEO",
                size=22.5, color=C_WHITE, bold=True, line_sp=1.18)

    # Subtitle emphasizing Case Study framing
    add_rect(s1, 0.50, 4.30, 6.95, 0.66, fill=C_NAVY_L, line=RGBColor(0x3B, 0x82, 0xF6), lw=1.2, rounded=True, radius=0.14)
    add_textbox(s1, 0.66, 4.38, 6.65, 0.52,
                "Studi Kasus Implementasi & Pengujian: Per-Connection Classifier (PCC) pada Router MikroTik\n"
                "Kontribusi Utama: Lapisan Keputusan Adaptif Berbasis Kondisi Operasional (Independen Merek)",
                size=9.6, color=RGBColor(0xE0, 0xF2, 0xFE), bold=True, line_sp=1.22)

    # Presenter & Advisor Metadata
    add_rect(s1, 0.50, 5.18, 6.95, 1.56, fill=RGBColor(0x10, 0x29, 0x4C),
             line=RGBColor(0x2B, 0x4C, 0x7E), lw=1.0, rounded=True, radius=0.10)
    add_textbox(s1, 0.68, 5.30, 3.25, 1.32,
                "PENELITI\nKasmil Papalia\nNIM: D082252011\nLokasi Uji: RT/RW Net Desa Waeura,\nKab. Buru, Provinsi Maluku",
                size=9.5, color=C_WHITE, bold=False, line_sp=1.26)
    add_textbox(s1, 4.05, 5.30, 3.28, 1.32,
                "PEMBIMBING I\nDr. Eng. Ady Wahyudi Paundu, S.T., M.T.\nNIP: 19750313 200912 1 003\n\nKETUA PRODI S2 INFORMATIKA\nProf. Dr. Ir. Zahir Zainuddin, M.Sc",
                size=9.2, color=RGBColor(0xCB, 0xD5, 0xE1), line_sp=1.22)

    # Right Cover Visual
    add_pic_fit(s1, os.path.join(ASSET_DIR, "fig_s1_cover.png"), 7.72, 0.38, 5.25, 6.38)

    # Bottom navigation pills on Cover
    add_pill(s1, 0.50, 6.94, 2.05, 0.32, "▶ Mulai Presentasi (S2)", fill=C_GREEN, tc=C_WHITE,
             size=8.4, target_slide=S[2])
    add_pill(s1, 2.70, 6.94, 2.35, 0.32, "☰ Daftar 15 Slide Cadangan ↗", fill=C_BLUE_B, tc=C_WHITE,
             size=8.4, target_slide=S[8])

    record_main_notes(1, 20,
        "[SLIDE 1 — DURASI: 20 DETIK | TARGET KUMULATIF: 0:20]\n"
        "Assalamualaikum warahmatullahi wabarakatuh, selamat pagi Bapak dan Ibu dosen penguji. "
        "Saya Kasmil Papalia memaparkan proposal tesis mengenai pengembangan metode histeresis asimetris sekuensial dengan ambang adaptif untuk pembagian beban multi-WAN Fiber Optic dan satelit LEO. "
        "Fokus kontribusi ilmiah kami adalah lapisan keputusan adaptifnya, sementara PCC MikroTik berperan sebagai studi kasus implementasi dan pengujian.")

    # =======================================================================
    # SLIDE 2 — LATAR BELAKANG & PERMASALAHAN (Main 2/7)
    # =======================================================================
    chrome_main(
        S[2], 2,
        "Latar Belakang: Mengapa Load Balancing Statis & Reaktif Gagal pada FO + LEO?",
        "Jaringan multi-WAN RT/RW Net menggabungkan jalur stabil (FO) dengan dua satelit LEO yang dinamis dan berbagi risiko cuaca",
        epistemic_badge=("DATA EMPIRIS STUDI AWAL + ILUSTRASI", C_GREEN),
        backup_jumps=[("B5: ISP & SRLG ↗", 12), ("B4: PCC ↗", 11)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 1.1–1.2.4; Ma et al. (2023); Hammer et al. (2024); Garcia et al. (2025); Cui et al. (2002)."
    )
    add_pic_fit(S[2], os.path.join(ASSET_DIR, "fig_s2_problem.png"), 0.38, 1.26, 12.56, 5.08)

    # Bottom 20% concise synthesis strip
    add_rect(S[2], 0.40, 6.40, 12.52, 0.56, fill=C_BLUE_T, line=C_BLUE, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[2], 0.56, 6.47, 12.22, 0.44,
                "INTI MASALAH:  (1) Rasio statis buta degradasi → koneksi baru terus masuk jalur rusak;  "
                "(2) Dinamis heuristik/k-sampel mudah flapping oleh transien 15 s Starlink atau terburu memulihkan jalur sehingga koneksi baru tertambat di jalur buruk.",
                size=9.2, color=C_NAVY, bold=True)

    record_main_notes(2, 40,
        "[SLIDE 2 — DURASI: 40 DETIK | TARGET KUMULATIF: 1:00]\n"
        "Di lokasi penelitian, jaringan menggabungkan satu Fiber Optic dan dua terminal Starlink. "
        "Data pendahuluan menunjukkan puncak beban mencapai 174 Mbps, jauh melampaui puncak FO 82 Mbps, sehingga ketiga jalur wajib bekerja bersama. "
        "Masalahnya, kedua Starlink mengalami siklus 15 detik, rain fade, dan degradasi bersamaan dengan peluang 0,64. "
        "Bila memakai PCC statis 1:1:1, koneksi baru tetap masuk ke jalur rusak. "
        "Sebaliknya, aturan dinamis reaktif seperti k-sampel mudah mengalami flapping atau memulihkan jalur terlalu cepat padahal NAT mengunci koneksi baru di jalur tersebut.")

    # =======================================================================
    # SLIDE 3 — KONSEP METODE USULAN (Main 3/7 — ZERO RAW FORMULAS)
    # =======================================================================
    chrome_main(
        S[3], 3,
        "Metode Usulan: Histeresis Asimetris Sekuensial dengan Ambang Adaptif",
        "Empat mekanisme terpadu untuk menyaring transien, menghormati komitmen per-koneksi, dan menyesuaikan headroom kapasitas",
        epistemic_badge=("ILUSTRASI KONSEP METODE", C_AMBER),
        backup_jumps=[("B9: CUSUM ↗", 16), ("B10: Histeresis ↗", 17), ("B11: Headroom ↗", 18), ("B12: Rumus ↗", 19)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 1.2.6–1.2.10 & 2.5.3–2.5.5; Page (1954); Lorden (1971)."
    )
    add_pic_fit(S[3], os.path.join(ASSET_DIR, "fig_s3_concept.png"), 0.38, 1.26, 12.56, 5.04)

    add_rect(S[3], 0.40, 6.38, 12.52, 0.58, fill=C_PURPLE_T, line=C_PURPLE, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[3], 0.56, 6.45, 12.22, 0.44,
                "GAGASAN KUNCI:  Evakuasi dan pemulihan memiliki konsekuensi asimetris akibat komitmen per-koneksi. "
                "Ambang adaptif secara otomatis melebarkan zona aman saat kapasitas longgar dan menyempitkannya saat jam sibuk agar kapasitas sehat tidak tertahan.",
                size=9.2, color=C_NAVY, bold=True)

    record_main_notes(3, 45,
        "[SLIDE 3 — DURASI: 45 DETIK | TARGET KUMULATIF: 1:45]\n"
        "Untuk menjawab persoalan tersebut, kami mengusulkan empat tahap mekanisme yang saling terhubung. "
        "Pertama, CUSUM dua arah mengakumulasi bukti degradasi dan pemulihan dari probe loss serta RTT sehingga transien 15 detik tidak langsung memicu perpindahan. "
        "Kedua, histeresis asimetris menetapkan evakuasi lebih sigap daripada pemulihan karena koneksi baru yang masuk jalur belum pulih akan tertambat sepanjang umurnya. "
        "Ketiga, pasangan ambang tersebut tidak ditebak, melainkan beradaptasi terhadap headroom kapasitas: melebar saat jam normal dan otomatis menyempit saat jam sibuk. "
        "Keempat, peta aksi sadar SRLG mengalihkan beban Starlink ke FO dengan perubahan kelompok hash seminimal mungkin.")

    # =======================================================================
    # SLIDE 4 — RESEARCH GAP & NOVELTY (Main 4/7)
    # =======================================================================
    chrome_main(
        S[4], 4,
        "Research Gap dan Kebaruan Penelitian (Novelty)",
        "Menjembatani empat klaster literatur terpisah (19 studi Tabel 10) ke dalam satu mekanisme keputusan adaptif yang ringan",
        epistemic_badge=("SINTESIS LITERATUR · TABEL 10", C_PURPLE),
        backup_jumps=[("B2: State of the Art ↗", 9), ("B3: Pemilihan Metode ↗", 10)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 1.2.10 & Lampiran 1 Tabel 10 (19 penelitian terdahulu terindeks)."
    )
    add_pic_fit(S[4], os.path.join(ASSET_DIR, "fig_s4_gap_novelty.png"), 0.38, 1.26, 12.56, 5.06)

    add_rect(S[4], 0.40, 6.40, 12.52, 0.56, fill=C_GREEN_T, line=C_GREEN, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[4], 0.56, 6.47, 12.22, 0.44,
                "POSISI KONTRIBUSI:  Kebaruan utama berada pada perumusan lapisan keputusan adaptif (N1–N3) — "
                "bukan pada konfigurasi dasar PCC MikroTik yang telah banyak dibahas studi sebelumnya.",
                size=9.4, color=C_NAVY, bold=True)

    record_main_notes(4, 35,
        "[SLIDE 4 — DURASI: 35 DETIK | TARGET KUMULATIF: 2:20]\n"
        "Penelusuran terhadap 19 penelitian terdahulu terbagi dalam empat klaster: deteksi perubahan sekuensial, histeresis handover dan cloud, pembagian beban multi-WAN dan PCC, serta pengukuran Starlink. "
        "Hingga saat ini, belum ada studi yang menurunkan asimetri ambang deteksi sekuensial secara analitis dari komitmen per-koneksi dan headroom untuk multi-WAN berbasis hash yang berbagi risiko. "
        "Celah inilah yang kami tutup melalui tiga kebaruan: ambang asimetris adaptif analitis, integrasi CUSUM dua arah dengan peta aksi SRLG, serta kuantisasi minimal-remap yang independen terhadap merek perangkat.")

    # =======================================================================
    # SLIDE 5 — RUMUSAN MASALAH, HIPOTESIS, & TUJUAN (Main 5/7)
    # =======================================================================
    chrome_main(
        S[5], 5,
        "Rumusan Masalah, Hipotesis, dan Tujuan Penelitian",
        "Keterkaitan langsung antara permasalahan keandalan multi-WAN, tiga tujuan khusus, dua hipotesis kerja (H1–H2), dan indikator evaluasi",
        epistemic_badge=("HIPOTESIS · BELUM DIUJI", C_PURPLE),
        backup_jumps=[("B15: Metodologi & Uji ↗", 22)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 1.3 (Rumusan Masalah), 1.4 (Hipotesis H1 & H2), 1.5 (Tujuan Penelitian), & Tabel 7 (Variabel)."
    )
    add_pic_fit(S[5], os.path.join(ASSET_DIR, "fig_s5_framework.png"), 0.38, 1.26, 12.56, 5.04)

    add_rect(S[5], 0.40, 6.38, 12.52, 0.58, fill=C_BG_SOFT, line=C_BORDER, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[5], 0.56, 6.46, 12.22, 0.42,
                "CATATAN BATASAN (Subbab 1.7):  Pengujian mencakup 3 WAN (1 FO + 2 Starlink), probe /ping M=2, aproksimasi orde-pertama Lorden "
                "(bukan MDP eksak), hanya memengaruhi koneksi baru (tanpa migrasi sesi aktif), dan dilaksanakan pada satu RT/RW Net.",
                size=8.8, color=C_SLATE, bold=False)

    record_main_notes(5, 35,
        "[SLIDE 5 — DURASI: 35 DETIK | TARGET KUMULATIF: 2:55]\n"
        "Rumusan masalah penelitian ini adalah bagaimana meningkatkan keandalan koneksi multi-WAN saat terjadi degradasi jalur ISP berdasarkan packet loss dan RTT. "
        "Tujuan khususnya mencakup perumusan model CUSUM dua arah dan ambang adaptif berbasis headroom, perancangan peta aksi SRLG beserta kuantisasi minimal-remap di PCC RouterOS dan nftables, serta evaluasi komparatif terhadap baseline. "
        "Dari situ kami mengajukan dua hipotesis yang akan diuji: H1 menurunkan paparan E dan frekuensi rekonfigurasi F pada U yang setara dibanding k-sampel dan CUSUM simetris; serta H2 menurunkan E dan memperbaiki QoS klien dibanding PCC statis.")

    # =======================================================================
    # SLIDE 6 — ARSITEKTUR METODE & STUDI KASUS PCC MIKROTIK (Main 6/7)
    # =======================================================================
    chrome_main(
        S[6], 6,
        "Arsitektur Metode Usulan dan Studi Kasus PCC MikroTik",
        "Pemisahan tegas antara lapisan keputusan adaptif di kontroler eksternal (kontribusi inti) dan aktuator data plane (studi kasus)",
        epistemic_badge=("RANCANGAN ARSITEKTUR · SUBBAB 2.5", C_BLUE),
        backup_jumps=[("B14: Loop Cepat/Lambat ↗", 21), ("B4: Mekanisme PCC ↗", 11)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 2.4–2.5 (Tabel 2–4, Gambar 8 & 11) dan implementasi kolektor read-only (collector.py)."
    )
    add_pic_fit(S[6], os.path.join(ASSET_DIR, "fig_s6_arch_case.png"), 0.38, 1.26, 12.56, 5.04)

    add_rect(S[6], 0.40, 6.38, 12.52, 0.58, fill=C_TEAL_T, line=C_TEAL, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[6], 0.56, 6.46, 12.22, 0.42,
                "KEAMANAN OPERASI:  Kontroler berjalan di luar jalur data (out-of-band via API-SSL :8729). "
                "Jika kontroler mati, router tetap meneruskan paket (fail-static); saklar rollback mengembalikan rasio 1:1:1 tanpa memutus koneksi aktif.",
                size=9.1, color=C_NAVY, bold=True)

    record_main_notes(6, 40,
        "[SLIDE 6 — DURASI: 40 DETIK | TARGET KUMULATIF: 3:35]\n"
        "Secara arsitektural, seluruh kecerdasan keputusan ditempatkan pada kontroler eksternal dengan dua skala waktu. "
        "Loop cepat setiap sekitar enam detik hanya menjalankan penjumlahan CUSUM, peta aksi SRLG, dan kuantisasi remap minimal. "
        "Sementara loop lambat setiap dua menit memperkirakan umur koneksi dengan Hukum Little dan menghitung headroom untuk memperbarui ambang. "
        "Router MikroTik RB1100AHx4 bertindak sebagai studi kasus aktuator melalui API-SSL port 8729, di mana perubahan cukup menyentuh routing-mark pada kelompok yang berpindah saja. "
        "Kami juga menyiapkan Linux nftables pada mode bayangan untuk membuktikan bahwa metode ini independen terhadap merek perangkat.")

    # =======================================================================
    # SLIDE 7 — BUKTI STUDI PENDAHULUAN & RENCANA EVALUASI (Main 7/7)
    # =======================================================================
    chrome_main(
        S[7], 7,
        "Bukti Studi Pendahuluan dan Rencana Evaluasi Penelitian",
        "Memisahkan temuan empiris pra-penelitian (19 sesi / ~106 jam) dari tahapan pengujian kuasi-eksperimental yang akan dijalankan",
        epistemic_badge=("DATA EMPIRIS  vs  RENCANA EVALUASI", C_GREEN),
        backup_jumps=[("B13: Data Empiris ↗", 20), ("B15: Metodologi Uji ↗", 22)],
        slides_map=S,
        citation="Sumber: Proposal Subbab 1.1, Tabel 11, Gambar 4 & 10 (Studi Pendahuluan) serta Subbab 2.3, 2.6, 2.7 (Rencana Evaluasi NDLC 3 Bulan)."
    )

    # LEFT ZONE (62%): DATA EMPIRIS STUDI PENDAHULUAN
    add_rect(S[7], 0.40, 1.28, 7.82, 5.62, fill=C_BG_SOFT, line=C_GREEN, lw=1.5, rounded=True, radius=0.05)
    add_pill(S[7], 0.56, 1.40, 3.65, 0.28, "DATA EMPIRIS · STUDI PENDAHULUAN (13 NOV–3 DES 2026)", fill=C_GREEN, size=7.4)
    add_pic_fit(S[7], os.path.join(ASSET_DIR, "fig_s7_evidence.png"), 0.50, 1.74, 7.62, 3.62)

    # 3 crisp empirical stat badges under chart
    emp_cards = [
        ("Korelasi SRLG LEO", "0,64 (86× dasar)", "Rentang 0,57–0,78 di 4/5 sesi", C_RED),
        ("Tekanan Kapasitas", "174 vs 82 Mbps", "Puncak 3 WAN vs puncak FO", C_AMBER),
        ("Dataset Baseline", "19 Sesi (~106 j)", "Kalibrasi q₀ + uji histeresis", C_BLUE),
    ]
    for i, (h, v, d, col) in enumerate(emp_cards):
        cx = 0.56 + i * 2.52
        add_rect(S[7], cx, 5.46, 2.40, 1.28, fill=C_WHITE, line=col, lw=1.2, rounded=True, radius=0.10)
        add_textbox(S[7], cx + 0.08, 5.54, 2.24, 0.26, h, size=8.0, color=C_SLATE, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(S[7], cx + 0.08, 5.82, 2.24, 0.38, v, size=14.0, color=col, bold=True, align=PP_ALIGN.CENTER)
        add_textbox(S[7], cx + 0.08, 6.26, 2.24, 0.38, d, size=7.4, color=C_MUTED, align=PP_ALIGN.CENTER)

    # RIGHT ZONE (36%): RENCANA EVALUASI (BELUM DIUJI)
    add_rect(S[7], 8.38, 1.28, 4.54, 5.62, fill=RGBColor(0xFA, 0xF5, 0xFF), line=C_PURPLE, lw=1.5, rounded=True, radius=0.05)
    add_pill(S[7], 8.54, 1.40, 3.35, 0.28, "RENCANA EVALUASI · BELUM DIUJI (NDLC 3 BLN)", fill=C_PURPLE, size=7.3)

    eval_steps = [
        ("1. Replay Offline (19 Sesi · ~106 Jam)",
         "Bandingkan Skenario A–E pada masukan probe identik; kunci kalibrasi q₀, β₀, ε_H & kurva E–U.", C_BLUE),
        ("2. Uji Terkendali (tc/netem + nftables)",
         "Emulasi transien 15 s, rain fade, SRLG, & headroom sempit pada PCC MikroTik dan Linux nftables.", C_TEAL),
        ("3. Mode Bayangan (ctrl-ro · write = 0)",
         "Hitung serentak B/C/D/E dari stream /ping produksi tanpa menyentuh konfigurasi router.", C_AMBER),
        ("4. Produksi Blok Seimbang (A vs D) & Uji",
         "Uji H1 (Wilcoxon/t-test) & H2 (Mann–Whitney U, α=0,05) + stratifikasi cuaca, jam sibuk, & headroom.", C_PURPLE),
    ]
    ey = 1.82
    for t, desc, col in eval_steps:
        add_rect(S[7], 8.54, ey, 4.22, 1.12, fill=C_WHITE, line=col, lw=1.3, rounded=True, radius=0.10)
        add_rect(S[7], 8.54, ey, 0.10, 1.12, fill=col)
        add_textbox(S[7], 8.74, ey + 0.08, 3.92, 0.30, t, size=9.0, color=col, bold=True)
        add_textbox(S[7], 8.74, ey + 0.38, 3.92, 0.68, desc, size=8.0, color=C_SLATE, line_sp=1.18)
        ey += 1.24

    record_main_notes(7, 45,
        "[SLIDE 7 — DURASI: 45 DETIK | TARGET KUMULATIF: 4:20 (<= 4:30!)]\n"
        "Sebagai penutup, saya memisahkan bukti studi pendahuluan di kiri dari rencana evaluasi yang belum diuji di kanan. "
        "Dari 19 sesi rekaman pra-penelitian sekitar 106 jam, CUSUM asimetris menurunkan perubahan status Starlink A sebesar 84,5 persen dibanding k-sampel, dan pada sesi 13 November menekan paparan E dari 6,62 persen menjadi 0,18 persen. "
        "Pada tahap tesis, ambang adaptif penuh akan diuji melalui replay offline, injeksi gangguan terkendali pada PCC dan nftables, mode bayangan, serta blok waktu seimbang A lawan D di lapangan untuk membuktikan H1 dan H2. "
        "Terima kasih, saya siap menjawab pertanyaan menggunakan 15 slide cadangan yang tersedia.")

    # =======================================================================
    # SLIDE 8 — BACKUP B1: DAFTAR ISI INTERAKTIF (Q&A NAVIGATION HUB)
    # =======================================================================
    s8 = S[8]
    set_slide_bg(s8, C_WHITE)
    add_rect(s8, 0, 0, 13.333, 0.08, fill=C_NAVY)
    add_pill(s8, 0.42, 0.20, 2.65, 0.28, "BAGIAN B · 15 SLIDE CADANGAN (Q&A)", fill=C_NAVY, size=8.0)
    add_pill(s8, 10.62, 0.19, 2.30, 0.30, "↩ Kembali ke Slide Utama (S1)", fill=C_BLUE, tc=C_WHITE,
             size=8.2, target_slide=S[1])
    add_textbox(s8, 0.40, 0.52, 12.50, 0.42, "Daftar Isi Interaktif — Slide Cadangan Sesi Tanya Jawab",
                size=20.0, color=C_NAVY, bold=True)
    add_textbox(s8, 0.40, 0.92, 12.50, 0.28,
                "Klik kartu topik mana pun untuk melompat langsung ke pembuktian rumus, data empiris, literatur, atau detail arsitektur",
                size=10.0, color=C_SLATE)
    add_rect(s8, 0.42, 1.22, 12.49, 0.015, fill=C_BORDER)

    # 4 Q&A Category Columns covering ALL 14 Backup Topics (B2-B15)
    groups = [
        ("1. LITERATUR & FONDASI", C_PURPLE, C_PURPLE_T, [
            ("B2 · State of the Art", "19 studi Tabel 10 & celah riset", 9),
            ("B3 · Dasar Pemilihan Metode", "SAW/ML/MDP/k-sampel vs CUSUM", 10),
            ("B4 · Mekanisme PCC & Remap", "Hashing, conntrack & Pers. (10)", 11),
            ("B5 · Karakteristik ISP & SRLG", "FO vs Starlink, 15 s & korelasi 0,64", 12),
        ]),
        ("2. OBSERVASI & DETEKSI", C_BLUE, C_BLUE_T, [
            ("B6 · Klasifikasi RTT & Loss", "Probe M=2, Pers. (1), pola 00..11", 13),
            ("B7 · Median Bergulir", "Jendela W=900 s vs rata-rata, +30 ms", 14),
            ("B8 · Log-Likelihood Ratio", "Pers. (2)–(3), Tabel 5–6 & Bernoulli", 15),
            ("B9 · CUSUM Dua Arah", "Pers. (4)–(5), reset keduanya, Lorden", 16),
        ]),
        ("3. AMBANG ADAPTIF & BUKTI", C_GREEN, C_GREEN_T, [
            ("B10 · Histeresis Asimetris", "Gambar 4 & Tabel 11 (~106 jam)", 17),
            ("B11 · Headroom & β(H)", "Pers. (7) & respons jam sibuk", 18),
            ("B12 · Rumus Ambang Adaptif", "Pers. (6), (8), (9) & Hukum Little", 19),
            ("B13 · Data Empiris Lengkap", "Kurva E–U Gambar 10 (3 rezim)", 20),
        ]),
        ("4. ARSITEKTUR & PENGUJIAN", C_TEAL, C_TEAL_T, [
            ("B14 · Loop Cepat & Lambat", "API-SSL :8729, JSONL, 6 s vs 120 s", 21),
            ("B15 · Metodologi Pengujian", "NDLC, Skenario A–E, Tabel 9 & strata", 22),
        ]),
    ]

    col_w = 2.98
    gap = 0.19
    for gi, (gtitle, col, fc, items) in enumerate(groups):
        gx = 0.42 + gi * (col_w + gap)
        add_rect(s8, gx, 1.38, col_w, 4.78, fill=C_BG_SOFT, line=col, lw=1.3, rounded=True, radius=0.05)
        add_pill(s8, gx + 0.12, 1.50, col_w - 0.24, 0.30, gtitle, fill=col, size=8.0)

        cy = 1.94
        for lbl, sub, tidx in items:
            sh = add_rect(s8, gx + 0.12, cy, col_w - 0.24, 0.92, fill=C_WHITE, line=col, lw=1.2,
                          rounded=True, radius=0.12)
            # Clickable shape covering full card
            tf = sh.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = Inches(0.12)
            tf.margin_right = Inches(0.10)
            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.LEFT
            r1 = p1.add_run()
            r1.text = f"{lbl}  ↗"
            r1.font.name = FONT_NAME
            r1.font.size = Pt(9.6)
            r1.font.bold = True
            r1.font.color.rgb = col
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.LEFT
            p2.space_before = Pt(3)
            r2 = p2.add_run()
            r2.text = sub
            r2.font.name = FONT_NAME
            r2.font.size = Pt(8.0)
            r2.font.color.rgb = C_SLATE
            sh.click_action.target_slide = S[tidx]
            cy += 1.03

        # Fill helpful Q&A tip in Column 4 bottom empty area
        if gi == 3:
            add_rect(s8, gx + 0.12, 4.04, col_w - 0.24, 1.96, fill=C_AMBER_T, line=C_AMBER, lw=1.1,
                     rounded=True, radius=0.10)
            add_textbox(s8, gx + 0.22, 4.14, col_w - 0.44, 1.78,
                        "PANDUAN LABEL EPISTEMIK:\n"
                        "• Hijau: Data Empiris Studi Awal\n"
                        "  (19 sesi / ~106 j & 5 sesi / ~45 j)\n"
                        "• Oranye: Ilustrasi Konsep / Rumus\n"
                        "• Ungu: Hipotesis / Rencana Uji\n"
                        "  (belum diuji di fase produksi)\n\n"
                        "Setiap slide cadangan memiliki\ntombol kembali ke Utama & Hub.",
                        size=7.9, color=C_NAVY, line_sp=1.20)

    # Bottom Quick-Return Strip to ALL 7 Main Slides (S1–S7)
    add_rect(s8, 0.42, 6.28, 12.49, 0.92, fill=C_NAVY, rounded=True, radius=0.10)
    add_textbox(s8, 0.60, 6.35, 12.00, 0.26, "LOMPAT CEPAT KEMBALI KE SLIDE UTAMA (BAGIAN A):",
                size=8.2, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    main_labels = [
        ("S1 · Judul", 1), ("S2 · Masalah", 2), ("S3 · Konsep", 3),
        ("S4 · Gap/Novelty", 4), ("S5 · RM/Hipotesis", 5),
        ("S6 · Arsitektur", 6), ("S7 · Bukti/Uji", 7),
    ]
    mw = 1.62
    for mi, (ml, midx) in enumerate(main_labels):
        add_pill(s8, 0.60 + mi * (mw + 0.13), 6.66, mw, 0.36, ml, fill=C_BLUE_B, tc=C_WHITE,
                 size=8.2, target_slide=S[midx])

    set_notes(s8,
        "[SLIDE CADANGAN B1 / Q&A — Di luar durasi 5 menit utama]\n"
        "Menu navigasi interaktif untuk sesi tanya jawab penguji. Setiap kartu terhubung langsung lewat hyperlink ke slide B2–B15, "
        "dan baris bawah melompat langsung kembali ke Slide Utama S1–S7.")

    # =======================================================================
    # SLIDE 9 — BACKUP B2: STATE OF THE ART (19 STUDI TABEL 10)
    # =======================================================================
    chrome_backup(
        S[9], "B2",
        "State of the Art: Ringkasan 19 Penelitian Terdahulu (Tabel 10)",
        "Pemetaan metode, hasil utama, dan celah keterbatasan dari seluruh rujukan inti proposal",
        return_main_num=4, slides_map=S, cur_idx=9,
        epistemic_badge=("TINJAUAN PUSTAKA · LAMPIRAN 1", C_PURPLE),
        citation="Sumber: Proposal Lampiran 1 Tabel 10 (19 penelitian terindeks IEEE, ACM, Elsevier, IETF, & jurnal nasional)."
    )
    add_styled_table(
        S[9], 0.40, 1.26, 12.52, 4.92,
        headers=["Klaster & Studi (Tabel 10)", "Objek / Fokus", "Metode Utama", "Celah terhadap Penelitian Ini"],
        rows=[
            ["1. Deteksi Perubahan Sekuensial\nPage (1954); Lorden (1971); Moustakides (1986); Xie et al. (2021)",
             "Pergeseran distribusi & batas optimalitas tunda–ARL",
             "CUSUM satu arah, kriteria minimaks (τ ≈ h/D, ARL ≈ e^h), survei QCD",
             "Kerangka 1-arah berbasis ARL; belum memodelkan konsekuensi asimetris & komitmen per-koneksi"],
            ["2. CUSUM Jaringan (Keamanan)\nWang et al. (2002); Tartakovsky et al. (2006)",
             "Deteksi serangan SYN flooding & intrusi jaringan",
             "CUSUM nonparametrik & sequential adaptif ringan",
             "Fokus keamanan; ambang dari ARL, tidak memetakan ke rasio beban multi-WAN"],
            ["3. Histeresis Handover & Cloud\nJuan et al. (2022); Alhabo & Zhang (2018); Stevens-Navarro (2008); Tournaire (2023); Natarajan (2009)",
             "Handover LEO 5G, HetNet, vertical handoff, auto-scaling, SCTP",
             "Histeresis/TTT, margin bergantung beban, MDP, status potentially-failed",
             "Domain seluler/cloud/transport atau butuh MDP eksak; tidak memuat pembagian hash per-koneksi"],
            ["4. Multi-WAN, SD-WAN & PCC\nCao et al. (2000); Akella et al. (2008); Troia et al. (2025); Ali et al. (2025); Amalia (2022); Arfianita (2024)",
             "Hash per-aliran, multihoming, SD-WAN, agregasi FO–LEO, PCC 2–3 ISP",
             "Hash statis, route control, SLA probe, ANN (DCH), PCC MikroTik statis",
             "Rasio tetap, ambang SLA heuristik, atau ANN berat; tanpa asimetri adaptif & SRLG"],
            ["5. Karakterisasi Empiris Starlink\nMa et al. (2023); Hammer et al. (2024); Garcia et al. (2025)",
             "Latensi, throughput, outage & siklus rekonfigurasi Starlink",
             "Pengukuran aktif (>500 jt paket) & pasif dari sisi pengguna/edge router",
             "Deskriptif (ungkap siklus 15 s & dinamika tinggi); belum menawarkan kendali alokasi beban"],
            ["POSISI USULAN (Tesis Ini)\nKasmil Papalia (2026)",
             "Multi-WAN heterogen 1 FO + 2 LEO Starlink (RT/RW Net)",
             "CUSUM 2-arah + ambang adaptif (komitmen & headroom) + SRLG + remap min",
             "Menutup seluruh celah di atas secara ringan, analitis orde-pertama, & independen merek"],
        ],
        col_widths=[3.15, 2.45, 3.22, 3.70],
        font_size=8.1, highlight_last=True
    )
    add_rect(S[9], 0.40, 6.28, 12.52, 0.66, fill=C_PURPLE_T, line=C_PURPLE, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[9], 0.56, 6.36, 12.22, 0.50,
                "KESIMPULAN SOTA:  Literatur telah matang secara terpisah di masing-masing klaster, tetapi belum ada karya yang menyatukan deteksi sekuensial dua arah, "
                "penurunan analitis asimetri ambang dari komitmen per-koneksi & headroom, serta peta aksi sadar SRLG pada aktuator hash.",
                size=8.8, color=C_NAVY, bold=True)
    set_notes(S[9], "[SLIDE CADANGAN B2 / Q&A]\nGunakan tabel ini saat penguji menanyakan peta pustaka, kebaruan dibanding penelitian PCC terdahulu (Amalia 2022; Arfianita 2024), SD-WAN (Troia 2025), maupun ANN (Ali 2025).")

    # =======================================================================
    # SLIDE 10 — BACKUP B3: DASAR PEMILIHAN METODE
    # =======================================================================
    chrome_backup(
        S[10], "B3",
        "Dasar Pemilihan Metode: Mengapa CUSUM Dua Arah + Aproksimasi Lorden?",
        "Evaluasi komparatif lima kandidat pendekatan keputusan berdasarkan memori, pembobotan bukti, beban komputasi, dan adaptivitas",
        return_main_num=4, slides_map=S, cur_idx=10,
        epistemic_badge=("ANALISIS METODE · SUBBAB 1.2.6", C_BLUE),
        citation="Sumber: Proposal Subbab 1.2.6 (Gambar 2) & 1.7; Wang & Kuo (2013); Page (1954); Lorden (1971); Moustakides (1986); Ali et al. (2025)."
    )
    add_pic_fit(S[10], os.path.join(ASSET_DIR, "fig_b3_method_comp.png"), 0.42, 1.24, 12.48, 4.92)
    add_rect(S[10], 0.42, 6.26, 12.48, 0.68, fill=C_BLUE_T, line=C_BLUE, lw=1.1, rounded=True, radius=0.14)
    add_textbox(S[10], 0.58, 6.33, 12.16, 0.54,
                "CATATAN TEORETIS (Subbab 1.7 & 2.5.3):  Karena deret pengamatan jaringan riil mengandung autokorelasi antarsiklus, "
                "aproksimasi orde-pertama Lorden digunakan untuk menurunkan bentuk analitis ambang, sedangkan pemenuhan ARL & kinerja aktual diverifikasi secara empiris melalui replay.",
                size=8.6, color=C_NAVY, bold=False)
    set_notes(S[10], "[SLIDE CADANGAN B3 / Q&A]\nGunakan saat penguji bertanya: 'Mengapa tidak memakai SAW/TOPSIS, Machine Learning/ANN, atau MDP eksak?' Tegaskan trade-off komputasi ringan, ketahanan transien 15 s, dan tidak butuh matriks transisi penuh.")

    # =======================================================================
    # SLIDE 11 — BACKUP B4: MEKANISME PCC & MINIMAL REMAP
    # =======================================================================
    chrome_backup(
        S[11], "B4",
        "Mekanisme PCC, Komitmen Per-Koneksi, & Kuantisasi Hash Minimal-Remap",
        "Cara kerja pembagian koneksi berbasis hash dan pembaruan rasio dengan gangguan minimal terhadap pemetaan kelompok",
        return_main_num=6, slides_map=S, cur_idx=11,
        epistemic_badge=("ILUSTRASI MEKANISME + PERS. (10)", C_AMBER),
        citation="Sumber: Proposal Subbab 1.2.4, 1.2.9, & 2.5.5 (Pers. 10); Cao, Wang & Zegura (2000); Hopps (2000); Amalia et al. (2022)."
    )
    add_pic_fit(S[11], os.path.join(ASSET_DIR, "fig_b4_pcc_remap.png"), 0.42, 1.24, 12.48, 4.56)

    # Bottom Eq. (10) box
    add_rect(S[11], 0.42, 5.90, 12.48, 1.04, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[11], 0.58, 6.02, 2.25, 0.28, "PERSAMAAN (10) · SUBBAB 2.5.5", fill=C_BLUE_B, size=7.6)
    add_textbox(S[11], 3.00, 5.98, 9.72, 0.36,
                "m(t)  =  argmin_{ m : |m⁻¹(i)| = n_i }  Σ_{j=1..N}  1{ m_j ≠ m_j(t⁻) },    dengan  n_i = Q_N(w_i),   Σ_i n_i = N",
                size=11.5, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True)
    add_textbox(S[11], 0.58, 6.40, 12.16, 0.48,
                "Jumlah kelompok berpindah selalu minimum: N − Σ_i min(c_i, n_i).  Di RouterOS, penulisan dilakukan melalui /ip/firewall/mangle/set (mengubah new-routing-mark) "
                "hanya jika pemetaan benar-benar berubah; di Linux nftables, operasi setara berupa pembaruan peta numgen/jhash ke tanda rute.",
                size=8.4, color=RGBColor(0xE2, 0xE8, 0xF0))
    set_notes(S[11], "[SLIDE CADANGAN B4 / Q&A]\nJelaskan bahwa PCC adalah studi kasus aktuator; metode kuantisasi Pers. (10) berlaku umum untuk hash load balancer mana pun termasuk Linux nftables. Koneksi aktif tetap aman di conntrack.")

    # =======================================================================
    # SLIDE 12 — BACKUP B5: KARAKTERISTIK ISP & SRLG
    # =======================================================================
    chrome_backup(
        S[12], "B5",
        "Karakteristik ISP Heterogen (Fiber Optic vs Starlink LEO) & Bukti SRLG",
        "Perbedaan karakter media fisik dan temuan empiris korelasi degradasi serta beban kapasitas di lokasi penelitian",
        return_main_num=2, slides_map=S, cur_idx=12,
        epistemic_badge=("DATA EMPIRIS · STUDI PENDAHULUAN", C_GREEN),
        citation="Sumber: Proposal Subbab 1.1, 1.2.2, Tabel 2; Ma et al. (2023); Hammer et al. (2024); Garcia et al. (2025); Boeckenholt (2024); Ullah (2025); Cui (2002)."
    )
    add_pic_fit(S[12], os.path.join(ASSET_DIR, "fig_b5_isp_srlg.png"), 0.42, 1.24, 12.48, 3.88)

    # 3 ISP characteristic cards below
    isp_cards = [
        ("WAN1 · Fiber Optic (IndiHome · ether3-ISP-C)", C_TEAL, C_TEAL_T,
         "• Grup risiko: G_FO (terestrial, kebal hujan lokal)\n"
         "• Latensi rendah & stabil, tetapi bisa turun akibat oversubscription\n"
         "• Data studi awal: 57% siklus buruk sesi 17–18 Nov berasal dari FO;\n"
         "  puncak throughput teramati ≤ 82 Mbps"),
        ("WAN2 & WAN3 · Starlink A & B (ether1/2-ISP-A/B)", C_AMBER, C_AMBER_T,
         "• Grup risiko bersama: G_LEO (orbit ±550 km, cuaca & konstelasi sama)\n"
         "• Dua sumber fluktuasi: (1) siklus rekonfigurasi/handover 15 detik\n"
         "  (Hammer 2024; Garcia 2025), (2) rain fade saat hujan tropis\n"
         "• Peluang SL-B buruk saat SL-A buruk = 0,64 (86× peluang dasar)"),
        ("Implikasi pada Peta Aksi SRLG (Subbab 2.5.5)", C_NAVY, C_BLUE_T,
         "• Starlink dievakuasi → alihkan porsinya ke FO (lintas grup risiko),\n"
         "  BUKAN ke Starlink lain\n"
         "• FO dievakuasi → bagi porsi proporsional ke Starlink yang sehat\n"
         "• Semua dievakuasi → pertahankan bobot nominal (tidak ada alternatif)\n"
         "• Karena beban puncak 174 Mbps > FO 82 Mbps, headroom wajib dipantau"),
    ]
    cw = 4.02
    for i, (h, col, fc, body) in enumerate(isp_cards):
        cx = 0.42 + i * (cw + 0.21)
        add_rect(S[12], cx, 5.22, cw, 1.72, fill=fc, line=col, lw=1.3, rounded=True, radius=0.08)
        add_textbox(S[12], cx + 0.12, 5.30, cw - 0.24, 0.30, h, size=8.4, color=col, bold=True)
        add_textbox(S[12], cx + 0.12, 5.60, cw - 0.24, 1.26, body, size=7.6, color=C_NAVY, line_sp=1.18)
    set_notes(S[12], "[SLIDE CADANGAN B5 / Q&A]\nTekankan dua temuan lapangan yang kuat: (1) SRLG bukan sekadar asumsi, terbukti 0,64 (86× peluang dasar), (2) FO juga mengalami gangguan (57% sesi 17–18 Nov) dan puncaknya 82 Mbps < total beban 174 Mbps.")

    # =======================================================================
    # SLIDE 13 — BACKUP B6: KLASIFIKASI RTT & PACKET LOSS
    # =======================================================================
    chrome_backup(
        S[13], "B6",
        "Klasifikasi RTT dan Packet Loss Berbasis Probe Multi-Target (M = 2)",
        "Mengubah hasil /ping satu paket menjadi pola biner y_k untuk memisahkan gangguan target dari degradasi jalur",
        return_main_num=3, slides_map=S, cur_idx=13,
        epistemic_badge=("FORMULASI MODEL · PERS. (1)", C_BLUE),
        citation="Sumber: Proposal Subbab 2.5.3 (Persamaan 1) & implementasi Kolektor_Baseline/collector.py."
    )
    # Formula banner Eq. (1)
    add_rect(S[13], 0.42, 1.26, 12.48, 1.02, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[13], 0.58, 1.38, 2.20, 0.28, "PERSAMAAN (1) · SUBBAB 2.5.3", fill=C_BLUE_B, size=7.6)
    add_textbox(S[13], 2.95, 1.34, 9.75, 0.40,
                "b_{k,g}  =  1{ hilang_{k,g} }  ∨  1{ RTT_{k,g} − med_W(RTT_g) > 30 ms }",
                size=14.0, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True)
    add_textbox(S[13], 0.58, 1.80, 12.16, 0.40,
                "k = indeks siklus (Δt ≈ 6 s; 6× /ping berurutan via API-SSL)  ·  g ∈ {1, 2} (target 1.1.1.1 & 8.8.8.8)  ·  W = 900 s (~150 siklus)  ·  Pola y_k = (b_{k,1}, b_{k,2})",
                size=8.6, color=RGBColor(0xE2, 0xE8, 0xF0))

    add_pic_fit(S[13], os.path.join(ASSET_DIR, "fig_b6_obs_pattern.png"), 0.42, 2.40, 12.48, 3.84)

    add_rect(S[13], 0.42, 6.32, 12.48, 0.62, fill=C_BG_SOFT, line=C_BORDER, lw=1.0, rounded=True, radius=0.12)
    add_textbox(S[13], 0.58, 6.40, 12.16, 0.46,
                "MENGAPA M = 2 TARGET PUBLIK?  Satu target saja rentan alarm palsu bila server DNS target yang sibuk/rate-limit. "
                "Dengan M = 2 (Cloudflare & Google), gangguan pada jalur WAN memengaruhi kedua target serentak (pola 11), sedangkan gangguan target hanya memicu 10 atau 01.",
                size=8.6, color=C_NAVY)
    set_notes(S[13], "[SLIDE CADANGAN B6 / Q&A]\nGunakan untuk menjawab pertanyaan: 'Mengapa loss dan RTT digabung menjadi biner?' dan 'Mengapa pakai 2 target 1.1.1.1 & 8.8.8.8, bukan 1 atau 5 target?' (6 ping berurutan menjaga Δt ≈ 6 s tetap ringan di router).")

    # =======================================================================
    # SLIDE 14 — BACKUP B7: MEDIAN BERGULIR
    # =======================================================================
    chrome_backup(
        S[14], "B7",
        "Median Bergulir (W = 900 s) & Ambang Deviasi +30 ms",
        "Mengapa referensi RTT normal menggunakan median bergulir ~150 siklus, bukan rata-rata bergerak atau ambang RTT statis",
        return_main_num=3, slides_map=S, cur_idx=14,
        epistemic_badge=("ILUSTRASI KONSEP · SUBBAB 2.5.3", C_AMBER),
        citation="Sumber: Proposal Subbab 2.5.3 (Persamaan 1). Grafik di atas merupakan ilustrasi konsep perilaku estimator (bukan rekaman mentah)."
    )
    add_pic_fit(S[14], os.path.join(ASSET_DIR, "fig_b7_rolling_median.png"), 0.42, 1.24, 12.48, 4.02)

    b7_cards = [
        ("1. Tahan Lonjakan (Outlier Robust)", C_BLUE, C_BLUE_T,
         "Rata-rata bergerak mudah terangkat oleh lonjakan RTT sesaat 200–500 ms (sehingga menyembunyikan degradasi berikutnya). "
         "Median bergulir tetap stabil selama < 50% jendela berupa lonjakan."),
        ("2. Adaptif thd Baseline FO vs LEO", C_TEAL, C_TEAL_T,
         "RTT dasar FO (~10–25 ms) dan Starlink (~35–60 ms, berubah mengikuti perpindahan satelit) sangat berbeda. "
         "Jendela W = 900 s (~150 siklus) otomatis mengikuti baseline masing-masing jalur."),
        ("3. Makna Margin +30 ms", C_AMBER, C_AMBER_T,
         "Deviasi > 30 ms di atas median lokal menandai antrean/kongesti atau kemunduran rute yang berdampak pada responsivitas klien; "
         "parameter ini bersifat terkonfigurasi & diverifikasi sensitivitasnya saat replay."),
    ]
    cw = 4.02
    for i, (h, col, fc, body) in enumerate(b7_cards):
        cx = 0.42 + i * (cw + 0.21)
        add_rect(S[14], cx, 5.36, cw, 1.58, fill=fc, line=col, lw=1.3, rounded=True, radius=0.08)
        add_textbox(S[14], cx + 0.12, 5.44, cw - 0.24, 0.28, h, size=8.6, color=col, bold=True)
        add_textbox(S[14], cx + 0.12, 5.74, cw - 0.24, 1.12, body, size=7.8, color=C_NAVY, line_sp=1.18)
    set_notes(S[14], "[SLIDE CADANGAN B7 / Q&A]\nGunakan saat penguji menanyakan alasan pemilihan median bergulir W = 900 s (15 menit / ~150 siklus) dan margin +30 ms. Tegaskan grafik ini adalah ilustrasi mekanisme estimator.")

    # =======================================================================
    # SLIDE 15 — BACKUP B8: LOG-LIKELIHOOD RATIO (LLR)
    # =======================================================================
    chrome_backup(
        S[15], "B8",
        "Model Observasi & Log-Likelihood Ratio (LLR) — Pers. (2)–(3)",
        "Pembobotan bukti statistik berbasis distribusi normal terkalibrasi (Tabel 5) dan divergensi KL per jalur (Tabel 6)",
        return_main_num=3, slides_map=S, cur_idx=15,
        epistemic_badge=("DATA EMPIRIS KALIBRASI · 19 SESI", C_GREEN),
        citation="Sumber: Proposal Subbab 2.5.3 (Pers. 2–3, Tabel 5 & 6) — kalibrasi 19 sesi (13 Nov–3 Des 2026, ~106 jam/jalur, penghalusan Laplace, p₁ = 0,25)."
    )

    # Left Column: Equations (2) & (3) + Bernoulli comparison variant
    add_rect(S[15], 0.42, 1.26, 5.55, 3.20, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[15], 0.58, 1.40, 2.75, 0.28, "MODEL CAMPURAN DUA NILAI (UTAMA)", fill=C_BLUE_B, size=7.5)
    add_textbox(S[15], 0.58, 1.76, 5.22, 0.58,
                "Pers. (2):  q₁(y) = p₁ · 1{y = 11} + (1 − p₁) · q₀(y)\n"
                "                   dengan p₁ = 0,25 (peluang tambahan kedua target buruk)",
                size=9.2, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True, line_sp=1.22)
    add_textbox(S[15], 0.58, 2.44, 5.22, 1.00,
                "Pers. (3):  ℓ(y) = ln( q₁(y) / q₀(y) )\n"
                "  • Jika y = 11:       ℓ(11) = ln( 1 − p₁ + p₁ / q₀(11) )   [> 0]\n"
                "  • Jika y ≠ 11:       ℓ(lainnya) = ln( 1 − p₁ ) = −0,288   [< 0]",
                size=9.2, color=C_WHITE, bold=True, line_sp=1.28)
    add_textbox(S[15], 0.58, 3.56, 5.22, 0.80,
                "Keunggulan: LLR hanya memiliki dua nilai terkomputasi di muka sehingga loop cepat sangat ringan, "
                "dan otomatis memberi bobot bukti lebih besar pada FO (karena q₀(11) FO jauh lebih kecil dari Starlink).",
                size=7.9, color=RGBColor(0xCB, 0xD5, 0xE1), line_sp=1.20)

    # Bottom-left: Bernoulli comparison variant note
    add_rect(S[15], 0.42, 4.58, 5.55, 2.34, fill=C_BG_SOFT, line=C_BORDER, lw=1.2, rounded=True, radius=0.10)
    add_pill(S[15], 0.58, 4.70, 3.15, 0.26, "VARIAN PEMBANDING DI KOLEKTOR BASELINE", fill=C_SLATE, size=7.2)
    add_textbox(S[15], 0.58, 5.04, 5.22, 1.76,
                "Kolektor baseline juga menyediakan varian Bernoulli per-bit independen dengan 3 nilai LLR untuk b ∈ {0, 1, 2}:\n\n"
                "  ℓ(b) = b · ln(q_{1,b} / q_{0,b}) + (M − b) · ln((1 − q_{1,b}) / (1 − q_{0,b}))\n\n"
                "• q_{0,b}: laju bit buruk kondisi normal; q_{1,b}: diestimasi dari siklus berat (loss ≥ 50% atau RTT > med + 100 ms).\n"
                "• Seluruh Tabel 6 & Gambar 4 memakai model dua nilai (Pers. 2–3); mode dicatat pada setiap keluaran.",
                size=8.0, color=C_NAVY, line_sp=1.20)

    # Right Column: Exact Tabel 5 & Tabel 6 from Proposal
    add_textbox(S[15], 6.18, 1.24, 6.72, 0.30, "Tabel 5. Kalibrasi Awal Distribusi Pola Normal q₀ (19 Sesi, ~106 Jam/Jalur)",
                size=9.2, color=C_NAVY, bold=True)
    add_styled_table(
        S[15], 6.18, 1.56, 6.72, 1.88,
        headers=["Jalur", "Pola 00\n(normal)", "Pola 10\n(T1 saja)", "Pola 01\n(T2 saja)", "Pola 11\n(keduanya)"],
        rows=[
            ["LEO (Starlink A)", "0,98557", "0,00384", "0,00386", "0,00674"],
            ["LEO (Starlink B)", "0,98645", "0,00391", "0,00359", "0,00606"],
            ["Fiber Optic (FO)", "0,99627", "0,00263", "0,00105", "0,00005"],
        ],
        col_widths=[1.82, 1.22, 1.22, 1.22, 1.24], font_size=8.3
    )

    add_textbox(S[15], 6.18, 3.62, 6.72, 0.30, "Tabel 6. Nilai LLR, Divergensi KL, & Tunda Orde-Pertama (p₁=0,25; h=12; Δt=6 s)",
                size=9.2, color=C_NAVY, bold=True)
    add_styled_table(
        S[15], 6.18, 3.94, 6.72, 2.02,
        headers=["Jalur", "ℓ(11)", "ℓ(lain)", "D↓", "D↑", "τ Evak (s)", "τ Pulih (s)"],
        rows=[
            ["Starlink A", "+3,63", "−0,288", "0,71", "0,26", "≈ 101", "≈ 276"],
            ["Starlink B", "+3,74", "−0,288", "0,74", "0,26", "≈ 98", "≈ 273"],
            ["Fiber Optic", "+8,48", "−0,288", "1,90", "0,29", "≈ 38", "≈ 251"],
        ],
        col_widths=[1.46, 0.85, 0.90, 0.72, 0.72, 1.02, 1.05], font_size=8.3
    )

    add_rect(S[15], 6.18, 6.10, 6.72, 0.82, fill=C_GREEN_T, line=C_GREEN, lw=1.1, rounded=True, radius=0.10)
    add_textbox(S[15], 6.32, 6.18, 6.44, 0.66,
                "TEMUAN KUNCI TABEL 6:  Pada ambang simetris sama (h = 12), pemulihan butuh waktu 2,7× hingga 6,6× lebih lama dibanding evakuasi karena "
                "satu sampel 11 memberi bukti jauh lebih kuat (+3,63 s.d. +8,48 nat) dibanding satu sampel baik (−0,288 nat).",
                size=8.1, color=C_NAVY, bold=True, line_sp=1.18)
    set_notes(S[15], "[SLIDE CADANGAN B8 / Q&A]\nBuktikan secara eksak mengapa ℓ(11) FO (+8,48) jauh lebih tinggi dari Starlink (+3,63 / +3,74): karena FO sangat jarang memunculkan pola 11 saat normal (q₀(11)=0,00005), sehingga dua sampel buruk FO sudah merupakan sinyal kuat!")

    # =======================================================================
    # SLIDE 16 — BACKUP B9: CUSUM DUA ARAH
    # =======================================================================
    chrome_backup(
        S[16], "B9",
        "Algoritma CUSUM Dua Arah & Pendekatan Lorden — Pers. (4)–(5)",
        "Akumulasi bukti degradasi & pemulihan secara sekuensial dengan reset kedua statistik pada setiap transisi status",
        return_main_num=3, slides_map=S, cur_idx=16,
        epistemic_badge=("FORMULASI PERS. (4)–(5) + ILUSTRASI", C_BLUE),
        citation="Sumber: Proposal Subbab 2.5.3 (Pers. 4–5); Page (1954); Lorden (1971); Moustakides (1986); Xie et al. (2021)."
    )
    # Top twin formula cards
    add_rect(S[16], 0.42, 1.24, 6.95, 1.38, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[16], 0.58, 1.35, 2.35, 0.25, "PERSAMAAN (4) · CUSUM DUA ARAH", fill=C_BLUE_B, size=7.4)
    add_textbox(S[16], 0.58, 1.66, 6.65, 0.40,
                "S_k↓ = max(0,  S_{k−1}↓ + ℓ(y_k))       S_k↑ = max(0,  S_{k−1}↑ − ℓ(y_k))",
                size=11.0, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True)
    add_textbox(S[16], 0.58, 2.08, 6.65, 0.48,
                "• SEHAT → DIEVAKUASI jika S_k↓ ≥ h↓  (lalu RESET kedua S↓ = 0 dan S↑ = 0)\n"
                "• DIEVAKUASI → SEHAT jika S_k↑ ≥ h↑  (lalu RESET kedua S↓ = 0 dan S↑ = 0)",
                size=8.2, color=C_WHITE, line_sp=1.22)

    add_rect(S[16], 7.52, 1.24, 5.38, 1.38, fill=C_BLUE_T, line=C_BLUE, lw=1.3, rounded=True, radius=0.10)
    add_pill(S[16], 7.68, 1.35, 2.55, 0.25, "PERSAMAAN (5) · TUNDA LORDEN", fill=C_BLUE, size=7.4)
    add_textbox(S[16], 7.68, 1.66, 5.08, 0.40,
                "τ ≈ (h / D) · Δt     |     D↓ = KL(q₁ ∥ q₀),   D↑ = KL(q₀ ∥ q₁)",
                size=10.2, color=C_NAVY, bold=True)
    add_textbox(S[16], 7.68, 2.08, 5.08, 0.48,
                "ARL alarm palsu orde-pertama ≈ e^h siklus.  Karena jaringan punya autokorelasi, "
                "Lorden dipakai menurunkan bentuk ambang & diverifikasi secara empiris di replay.",
                size=7.9, color=C_SLATE, line_sp=1.18)

    add_pic_fit(S[16], os.path.join(ASSET_DIR, "fig_b9_cusum.png"), 0.42, 2.72, 12.48, 4.24)
    set_notes(S[16], "[SLIDE CADANGAN B9 / Q&A]\nSoroti dua poin teknis penting saat ditanya penguji: (1) mengapa S↑ memakai −ℓ(y_k) (karena ln(q₀/q₁) = −ln(q₁/q₀)), dan (2) mengapa KEDUA statistik S↓ dan S↑ direset ke 0 setiap transisi (mencegah sisa akumulasi memicu transisi balik seketika).")

    # =======================================================================
    # SLIDE 17 — BACKUP B10: HISTERESIS ASIMETRIS (GAMBAR 4 + TABEL 11)
    # =======================================================================
    chrome_backup(
        S[17], "B10",
        "Histeresis Asimetris: Bukti Empiris 19 Sesi (~106 Jam, Tabel 11)",
        "Perbandingan aturan k-berturut (k=3), CUSUM simetris (h=12), dan CUSUM asimetris (h↓=12, h↑=48) pada data lapangan",
        return_main_num=3, slides_map=S, cur_idx=17,
        epistemic_badge=("DATA EMPIRIS · GAMBAR 4 & TABEL 11", C_GREEN),
        citation="Sumber: Proposal Gambar 4 (Subbab 1.2.8), Lampiran 2 Gambar 12–13, & Tabel 11 (13 November s.d. 3 Desember 2026)."
    )
    # Left: Authentic Gambar 4 from proposal_baru.docx (Starlink A 105.8 h)
    add_rect(S[17], 0.40, 1.24, 6.72, 5.70, fill=C_WHITE, line=C_BORDER, lw=1.1, rounded=True, radius=0.05)
    add_pic_fit(S[17], os.path.join(MEDIA_DIR, "image6.png"), 0.48, 1.32, 6.56, 5.20)
    add_textbox(S[17], 0.52, 6.56, 6.48, 0.34,
                "Gambar 4 (asli dari proposal): Rekaman Starlink A 105,8 jam efektif (19 sesi) — perbandingan tiga aturan histeresis.",
                size=7.6, color=C_SLATE, italic=True, align=PP_ALIGN.CENTER)

    # Right: Exact Tabel 11 + Quantitative Insights
    add_textbox(S[17], 7.28, 1.26, 5.64, 0.32, "Tabel 11. Ringkasan 3 Aturan Histeresis pada Ketiga Jalur WAN",
                size=9.2, color=C_NAVY, bold=True)
    add_styled_table(
        S[17], 7.28, 1.60, 5.64, 2.52,
        headers=["Jalur\n(Jam)", "q₀(11)", "Alarm\nPalsu/j", "k=3\n(per j)", "CUSUM\nSim (h=12)", "CUSUM Asim\n(12 / 48)"],
        rows=[
            ["FO\n(106,0 j)", "0,00005", "0,00", "45\n(0,42/j)", "37\n(0,35/j)", "36\n(0,34/j)"],
            ["Starlink A\n(105,8 j)", "0,00674", "0,34", "387\n(3,66/j)", "79\n(0,75/j)", "60\n(0,57/j)"],
            ["Starlink B\n(106,0 j)", "0,00606", "0,33", "320\n(3,02/j)", "60\n(0,57/j)", "50\n(0,47/j)"],
        ],
        col_widths=[1.12, 0.80, 0.78, 0.94, 0.98, 1.02], font_size=7.6
    )

    add_rect(S[17], 7.28, 4.28, 5.64, 2.66, fill=C_GREEN_T, line=C_GREEN, lw=1.3, rounded=True, radius=0.08)
    add_textbox(S[17], 7.44, 4.38, 5.32, 0.30, "ANALISIS EMPIRIS 19 SESI (~106 JAM):", size=8.8, color=C_GREEN, bold=True)
    add_textbox(S[17], 7.44, 4.70, 5.32, 2.12,
                "1. Redaman flapping ekstrem pada LEO:\n"
                "   • Starlink A: 387 → 79 → 60 perubahan (−84,5% vs k=3; −24,1% vs simetris).\n"
                "   • Starlink B: 320 → 60 → 50 perubahan (−84,4% vs k=3; −16,7% vs simetris).\n\n"
                "2. Jalur FO stabil: alarm palsu 0,00/jam; ketiga aturan hampir identik (45 → 36).\n\n"
                "3. Mengapa perlu ambang adaptif? Di sini rasio h↑/h↓ = 4 masih tetap (statis). "
                "Pada jam sibuk (headroom sempit), asimetri 4× menahan kapasitas sehat terlalu lama → "
                "diselesaikan oleh mekanisme headroom (Slide B11–B12).",
                size=8.0, color=C_NAVY, line_sp=1.18)
    set_notes(S[17], "[SLIDE CADANGAN B10 / Q&A]\nMenunjukkan bukti grafik empiris asli dari proposal (Gambar 4) dan angka penuh Tabel 11. Jelaskan transisi logis mengapa asimetri statis 4× belum cukup sehingga butuh ambang adaptif berbasis headroom.")

    # =======================================================================
    # SLIDE 18 — BACKUP B11: HEADROOM & FUNGSI KELANGKAAN β(H)
    # =======================================================================
    chrome_backup(
        S[18], "B11",
        "Headroom Kapasitas H(t) & Fungsi Kelangkaan β(H) — Pers. (7)",
        "Mekanisme otomatis yang menyempitkan asimetri ambang ketika kapasitas jalur sehat menipis pada jam sibuk",
        return_main_num=3, slides_map=S, cur_idx=18,
        epistemic_badge=("FORMULASI PERS. (7) + ILUSTRASI KURVA", C_BLUE),
        citation="Sumber: Proposal Subbab 1.1 & 2.5.4 (Persamaan 7–9). Kurva (b) adalah ilustrasi arah perilaku matematis Pers. (8)–(9)."
    )
    add_rect(S[18], 0.42, 1.24, 12.48, 1.08, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[18], 0.58, 1.35, 2.35, 0.26, "PERSAMAAN (7) · SUBBAB 2.5.4", fill=C_BLUE_B, size=7.4)
    add_textbox(S[18], 3.10, 1.32, 9.60, 0.40,
                "H(t) = max( 0,  [ C_sehat(t) − B(t) ] / C_sehat(t) )          dan          β(H) = β₀ / ( H + ε_H )",
                size=12.2, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True)
    add_textbox(S[18], 0.58, 1.78, 12.16, 0.46,
                "C_sehat(t) = kapasitas agregat jalur berstatus SEHAT  ·  B(t) = beban trafik total terukur (/interface/print)  ·  "
                "β₀ > 0 = skala konversi koneksi-detik ↔ kapasitas-detik (dikunci di Simulation Prototyping)  ·  ε_H > 0 = pengaman saat H → 0.",
                size=8.2, color=RGBColor(0xE2, 0xE8, 0xF0), line_sp=1.18)

    add_pic_fit(S[18], os.path.join(ASSET_DIR, "fig_b11_headroom.png"), 0.42, 2.42, 12.48, 3.84)

    add_rect(S[18], 0.42, 6.32, 12.48, 0.62, fill=C_AMBER_T, line=C_AMBER, lw=1.1, rounded=True, radius=0.12)
    add_textbox(S[18], 0.58, 6.40, 12.16, 0.46,
                "KAITAN EMPIRIS:  Beban puncak RT/RW Net mencapai 174 Mbps (rerata 110 Mbps malam 25 Nov), jauh di atas puncak FO 82 Mbps. "
                "Karena β(H) ada di pembilang h↓* sekaligus penyebut h↑*, menipisnya H otomatis menaikkan h↓* dan menurunkan h↑*.",
                size=8.5, color=C_NAVY, bold=True)
    set_notes(S[18], "[SLIDE CADANGAN B11 / Q&A]\nGunakan saat penguji bertanya: 'Bagaimana sistem mencegah FO kebanjiran saat jam sibuk bila kedua Starlink sempat dievakuasi?' Tunjukkan peran langsung β(H) di pembilang h↓* dan penyebut h↑*.")

    # =======================================================================
    # SLIDE 19 — BACKUP B12: RUMUS AMBANG ADAPTIF (PERS. 6, 8, 9)
    # =======================================================================
    chrome_backup(
        S[19], "B12",
        "Rumus Ambang Adaptif Berbasis Kondisi Operasional — Pers. (6), (8), (9)",
        "Penurunan analitis orde-pertama dari keseimbangan biaya keputusan salah dan biaya penundaan kedua arah",
        return_main_num=3, slides_map=S, cur_idx=19,
        epistemic_badge=("FORMULASI ANALITIS · SUBBAB 2.5.4", C_BLUE),
        citation="Sumber: Proposal Subbab 2.5.4 (Pers. 6, 8, 9) & Subbab 2.5.6; Little (1961); Lorden (1971)."
    )

    # Left Column: 3 Display Equation Cards (Eq 6, Eq 8, Eq 9)
    add_rect(S[19], 0.42, 1.26, 7.15, 1.48, fill=C_NAVY, rounded=True, radius=0.10)
    add_pill(S[19], 0.58, 1.37, 2.55, 0.25, "PERSAMAAN (6) · BENTUK UMUM", fill=C_BLUE_B, size=7.4)
    add_textbox(S[19], 0.58, 1.70, 6.82, 0.46,
                "h*  ≈  ln (  [ C_salah · D ]  /  [ ν · Δt · C_tunda ]  )",
                size=13.5, color=RGBColor(0xFE, 0xF0, 0x8A), bold=True)
    add_textbox(S[19], 0.58, 2.22, 6.82, 0.44,
                "Menyeimbangkan ARL alarm palsu (≈ e^h) dengan tunda deteksi (≈ h/D). Skala absolut biaya saling meniadakan karena ambang hanya bergantung pada rasio C_salah / C_tunda.",
                size=7.9, color=RGBColor(0xE2, 0xE8, 0xF0))

    add_rect(S[19], 0.42, 2.86, 7.15, 1.94, fill=C_RED_T, line=C_RED, lw=1.4, rounded=True, radius=0.10)
    add_pill(S[19], 0.58, 2.97, 3.25, 0.25, "PERSAMAAN (8) · AMBANG EVAKUASI  h↓*(i)", fill=C_RED, size=7.4)
    add_textbox(S[19], 0.58, 3.30, 6.82, 0.52,
                "h↓*(i)  ≈  ln (  [ β(H) · c_i · τ_fp · D↓ ]  /  [ ν↓ · Δt² · λ · w_i · E[min(L, G)] ]  )",
                size=10.8, color=C_NAVY, bold=True)
    add_textbox(S[19], 0.58, 3.88, 6.82, 0.84,
                "• Pembilang (C_salah evakuasi palsu): kapasitas jalur sehat c_i menganggur selama τ_fp (kapasitas-detik), diboboti kelangkaan β(H).\n"
                "• Penyebut (C_tunda): λ·w_i·Δt koneksi baru/siklus masuk jalur buruk selama E[min(L, G)] (koneksi-detik).",
                size=8.1, color=C_NAVY, line_sp=1.20)

    add_rect(S[19], 0.42, 4.92, 7.15, 2.00, fill=C_GREEN_T, line=C_GREEN, lw=1.4, rounded=True, radius=0.10)
    add_pill(S[19], 0.58, 5.03, 3.35, 0.25, "PERSAMAAN (9) · AMBANG PEMULIHAN  h↑*(i)", fill=C_GREEN, size=7.4)
    add_textbox(S[19], 0.58, 5.36, 6.82, 0.52,
                "h↑*(i)  ≈  ln (  [ λ · w_i · τ_ev · E[min(L, G)] · D↑ ]  /  [ ν↑ · Δt² · β(H) · c_i ]  )",
                size=10.8, color=C_NAVY, bold=True)
    add_textbox(S[19], 0.58, 5.94, 6.82, 0.88,
                "• Pembilang (C_salah pemulihan palsu): koneksi baru tertambat di jalur masih buruk selama jendela τ_ev sebelum evakuasi ulang (koneksi-detik).\n"
                "• Penyebut (C_tunda): kapasitas jalur sehat c_i yang tertahan per siklus (kapasitas-detik), diboboti β(H).",
                size=8.1, color=C_NAVY, line_sp=1.20)

    # Right Column: Units, Little's Law & Operational Guards
    add_rect(S[19], 7.76, 1.26, 5.14, 5.66, fill=C_BG_SOFT, line=C_BORDER, lw=1.3, rounded=True, radius=0.10)
    add_pill(S[19], 7.92, 1.38, 3.45, 0.26, "SATUAN & OPERASIONALISASI LOOP LAMBAT", fill=C_NAVY, size=7.4)
    add_textbox(S[19], 7.92, 1.74, 4.82, 5.06,
                "1. Satuan Biaya (Bukan Uang):\n"
                "   • Keterlambatan / paparan: koneksi-detik.\n"
                "   • Kapasitas tertahan: kapasitas-detik.\n"
                "   • β₀ mengonversi satuan secara konsisten; dikunci di tahap Simulation Prototyping.\n\n"
                "2. Estimasi Umur Koneksi L (Hukum Little, 1961):\n"
                "   • L = K / λ  (K: stok connection_stock tiap 120 s; λ: Δcounter mangle connection-state=new).\n"
                "   • Lama paparan rata-rata: E[min(L, G)] ≈ L·G / (L + G).\n\n"
                "3. Parameter Dinamis & Penjaga Stabilitas:\n"
                "   • τ_fp didekati tunda pemulihan rata-rata; τ_ev = jendela paparan sebelum evakuasi ulang.\n"
                "   • Untuk jalur DIEVAKUASI, w_i pada Pers. (9) memakai bobot pasca-pemulihan.\n"
                "   • ν↓, ν↑, G diestimasi pada jendela bergerak (lantai ν_min > 0 agar ln terdefinisi).\n"
                "   • Kedua ambang dibatasi rentang [h_min, h_max].",
                size=8.1, color=C_NAVY, line_sp=1.18)
    set_notes(S[19], "[SLIDE CADANGAN B12 / Q&A]\nGunakan saat penguji membedah rumus inti tesis. Pastikan menegaskan dua hal yang sering ditanyakan penguji: (1) biaya bukan dalam Rupiah tetapi koneksi-detik & kapasitas-detik, (2) L diestimasi ringan lewat Hukum Little L = K/λ tanpa melacak setiap koneksi satu per satu.")

    # =======================================================================
    # SLIDE 20 — BACKUP B13: DATA EMPIRIS STUDI PENDAHULUAN (GAMBAR 10)
    # =======================================================================
    chrome_backup(
        S[20], "B13",
        "Data Empiris Studi Pendahuluan: Kurva Pertukaran E–U pada Tiga Rezim",
        "Mengapa rasio asimetri tetap (×1, ×2, ×4, ×8) gagal optimal di seluruh kondisi operasional (Gambar 10 proposal)",
        return_main_num=7, slides_map=S, cur_idx=20,
        epistemic_badge=("DATA EMPIRIS · GAMBAR 10 PROPOSAL", C_GREEN),
        citation="Sumber: Proposal Subbab 1.1 & 2.5.4 (Gambar 10) — studi pendahuluan 5 sesi awal (~45 jam efektif, 13–26 Nov 2026) & 19 sesi (~106 jam)."
    )
    # Top: Authentic Gambar 10 (image12.png)
    add_rect(S[20], 0.42, 1.24, 12.48, 3.60, fill=C_WHITE, line=C_BORDER, lw=1.1, rounded=True, radius=0.05)
    add_pic_fit(S[20], os.path.join(MEDIA_DIR, "image12.png"), 0.56, 1.30, 12.20, 3.46)

    # Bottom: Exact Empirical Comparison Table across the 3 Regimes
    add_styled_table(
        S[20], 0.42, 4.94, 12.48, 1.98,
        headers=["Rezim Data Empiris (Gambar 10)", "PCC Statis\n(1:1:1)", "k-berturut\n(k = 3)", "CUSUM Simetris\n(1×)", "CUSUM Asimetris\n(4× / 8×)", "Implikasi bagi Ambang Adaptif"],
        rows=[
            ["(a) 13 Nov pagi\n(Degradasi Starlink nyata)", "E = 6,62%", "E = 6,24%\nF = 55/jam", "E = 1,53%\nF = 16,9/jam", "4×: E = 0,18%\nF = 1,6/jam",
             "Asimetri besar (4×) sangat efektif saat degradasi persisten"],
            ["(b) 25 Nov\n(Episode singkat, med ~4 s)", "E = 1,71%", "E ≈ 1,70%", "E = 1,69%\nU = 3,2%", "4×: E = 1,60%, U = 12,0%\n(8×: E = 1,52%)",
             "Asimetri 4×–8× menaikkan U hampir 4× lipat untuk gain E tipis!"],
            ["(c) Gabungan 5 sesi\n(±45 jam efektif)", "E ≈ 1,28%", "di atas kurva\nCUSUM", "E ≈ 0,98%", "2×: E=0,90%, U=3,5%\n8×: E=0,85%, U=8,7%",
             "Titik lutut kurva E–U bergeser menurut rezim → ambang harus adaptif!"],
        ],
        col_widths=[2.35, 1.25, 1.45, 1.62, 2.25, 3.56], font_size=7.8
    )
    set_notes(S[20], "[SLIDE CADANGAN B13 / Q&A]\nSlide pamungkas untuk menjawab: 'Mengapa tidak pakai rasio tetap h↑ = 4·h↓ saja?' Tunjukkan panel (a) vs (b) Gambar 10: di 13 Nov rasio 4× luar biasa (E 1,53% → 0,18%), tetapi di 25 Nov rasio 4× justru mengorbankan U dari 3,2% ke 12,0% hanya demi 0,09% penurunan E!")

    # =======================================================================
    # SLIDE 21 — BACKUP B14: ARSITEKTUR LOOP CEPAT & LOOP LAMBAT
    # =======================================================================
    chrome_backup(
        S[21], "B14",
        "Arsitektur Teknis: Loop Cepat (6 s), Loop Lambat (120 s), API-SSL & JSONL",
        "Detail komunikasi aktual RouterOS API-SSL (librouteros), penyimpanan JSONL primer (Tabel 4), dan spesifikasi perangkat",
        return_main_num=6, slides_map=S, cur_idx=21,
        epistemic_badge=("ARSITEKTUR SISTEM · TABEL 2–4", C_BLUE),
        citation="Sumber: Proposal Subbab 2.4–2.5 (Tabel 2, 3, 4; Gambar 8, 9, 11) & Kolektor_Baseline/collector.py."
    )
    add_pic_fit(S[21], os.path.join(ASSET_DIR, "fig_b14_twoloop.png"), 0.42, 1.22, 12.48, 4.38)

    # Bottom: Compact Tabel 4 (Schema JSONL) & Software/Hardware summary
    add_styled_table(
        S[21], 0.42, 5.68, 12.48, 1.28,
        headers=["Skema Data Primer JSONL (Tabel 4 Proposal)", "Perangkat Keras Utama (Tabel 2)", "Perangkat Lunak & Protokol (Tabel 3)"],
        rows=[
            ["• timestamp, siklus_k, link_id (FO/SL-A/SL-B + SRLG)\n"
             "• rtt_ms, success, bad, pola_y, llr\n"
             "• S_down, S_up, h_down, h_up, status, bucket_map\n"
             "• total, by_mark (connection_stock 120 s), laju_baru",
             "• Router: MikroTik RB1100AHx4 (ARM)\n"
             "• WAN: ONT FO (ether3-ISP-C), SL-A (ether1-ISP-A), SL-B (ether2-ISP-B)\n"
             "• Kontroler: Mini-PC/RPi (≥4-core, 4 GB RAM, 32 GB)\n"
             "• LAN: Switch Client 24p + Switch Uji + PC1 (Acer Ultra 5)",
             "• RouterOS 7.22.2 · API-SSL :8729 (librouteros ≥ 3.2)\n"
             "• REST API tidak dipakai (tak dapat diakses dari luar)\n"
             "• Ubuntu 22.04 LTS · Python 3.11.9 · NumPy/SciPy/pandas\n"
             "• JSONL primer · Linux nftables (jhash) · tc/netem · iperf3"],
        ],
        col_widths=[4.25, 4.10, 4.13], font_size=7.4, left_align_all=True, bold_first_col=False
    )
    set_notes(S[21], "[SLIDE CADANGAN B14 / Q&A]\nGunakan untuk pertanyaan teknis implementasi: mengapa bukan REST API (sudah diverifikasi pra-penelitian tidak dapat diakses dari luar), mengapa JSONL (konsisten dengan collector.py), dan mengapa q₀ tidak diperbarui otomatis di loop lambat (mencegah drift model saat degradasi panjang).")

    # =======================================================================
    # SLIDE 22 — BACKUP B15: METODOLOGI PENGUJIAN & UJI STATISTIK
    # =======================================================================
    chrome_backup(
        S[22], "B15",
        "Metodologi Pengujian: NDLC, Skenario A–E, Uji Terkendali & Statistik",
        "Desain kuasi-eksperimental berpasangan, blok waktu seimbang di produksi, uji hipotesis Tabel 9, dan analisis stratifikasi",
        return_main_num=7, slides_map=S, cur_idx=22,
        epistemic_badge=("RENCANA EVALUASI · BELUM DIUJI", C_PURPLE),
        citation="Sumber: Proposal Subbab 2.1, 2.3 (Tabel 1), 2.6 (Tabel 7–8), & 2.7 (Tabel 9, Subbab 2.7.1–2.7.5)."
    )

    # Top: 6-Stage NDLC Timeline Bar (Tabel 1, 3 Bulan)
    ndlc = [
        ("1. Analysis (Bln 1)", "Studi literatur &\nbaseline ≥14 hari"),
        ("2. Design (Bln 1)", "Model CUSUM,\nambang & arsitektur"),
        ("3. Sim. Prototyping", "Replay 19 sesi &\ntc/netem (Bln 1–2)"),
        ("4. Implementation", "Bayangan (ro) →\naktif (rw) (Bln 2)"),
        ("5. Monitoring", "Ambil data E, U,\nF & QoS (Bln 2–3)"),
        ("6. Management", "Uji H1–H2, strata,\nlaporan (Bln 3)"),
    ]
    nw = 1.98
    for i, (nt, nd) in enumerate(ndlc):
        nx = 0.42 + i * (nw + 0.12)
        col = C_BLUE if i < 2 else (C_TEAL if i < 4 else C_PURPLE)
        add_rect(S[22], nx, 1.24, nw, 0.86, fill=C_BG_SOFT, line=col, lw=1.2, rounded=True, radius=0.08)
        add_pill(S[22], nx + 0.08, 1.31, nw - 0.16, 0.24, nt, fill=col, size=7.1)
        add_textbox(S[22], nx + 0.08, 1.58, nw - 0.16, 0.46, nd, size=7.2, color=C_NAVY, align=PP_ALIGN.CENTER)

    # Middle-Left: Tabel 8 (Skenario A–E)
    add_textbox(S[22], 0.42, 2.20, 6.20, 0.26, "Tabel 8. Lima Skenario Pengujian Lapangan (Kuasi-Eksperimental)",
                size=8.8, color=C_NAVY, bold=True)
    add_styled_table(
        S[22], 0.42, 2.48, 6.20, 2.60,
        headers=["Sken.", "Konfigurasi Kebijakan", "Mode Uji"],
        rows=[
            ["A", "Baseline: PCC statis 1:1:1 (eksisting lokasi)", "Replay + Blok Aktif"],
            ["B", "Histeresis k-berturut (acuan k=3; variasi asim k↑=m·k↓)", "Replay + Bayangan"],
            ["C", "CUSUM dua arah simetris (h↑ = h↓), peta aksi = D", "Replay + Bayangan"],
            ["D", "Usulan: CUSUM 2-arah + ambang adaptif + SRLG + remap min", "Replay+Bayang+Aktif"],
            ["E", "Acuan batas: FO utama + failover Starlink (bukan kandidat)", "Replay + Bayangan"],
        ],
        col_widths=[0.65, 3.85, 1.70], font_size=7.6
    )

    # Bottom-Left: Pengujian Terkendali (2.6.3) & Pemisahan F (2.7.4)
    add_rect(S[22], 0.42, 5.18, 6.20, 1.76, fill=C_TEAL_T, line=C_TEAL, lw=1.2, rounded=True, radius=0.08)
    add_textbox(S[22], 0.56, 5.26, 5.92, 0.26, "Pengujian Terkendali (2.6.3) & Audit Frekuensi F (2.7.4):",
                size=8.4, color=C_TEAL, bold=True)
    add_textbox(S[22], 0.56, 5.54, 5.92, 1.32,
                "• Injeksi gangguan (tc/netem + antrean pembatas) pada jendela sepi: (1) transien 15 s,\n"
                "  (2) degradasi lambat / rain fade, (3) SRLG 2 Starlink serentak, (4) headroom sempit.\n"
                "• Diulang identik pada PCC RouterOS dan Linux nftables untuk membuktikan independensi merek.\n"
                "• F pada replay = transisi status/jam; pada fase aktif, F status & F remap loop lambat dilaporkan terpisah.\n"
                "• Label ground truth degradasi: keburukan probe seluruh target dalam 60 detik berikutnya (2.6.4).",
                size=7.5, color=C_NAVY, line_sp=1.18)

    # Middle-Right: Tabel 9 (Uji Hipotesis)
    add_textbox(S[22], 6.82, 2.20, 6.08, 0.26, "Tabel 9. Rancangan Uji Hipotesis (α = 0,05 + Efek & Bootstrap 95%)",
                size=8.8, color=C_NAVY, bold=True)
    add_styled_table(
        S[22], 6.82, 2.48, 6.08, 2.18,
        headers=["Hip.", "Variabel & Pasangan", "Uji Statistik (pra-uji Shapiro–Wilk)"],
        rows=[
            ["H1", "E & F per jam pada U setara:\nSkenario D vs B & D vs C\n(sapuan kurva E–U)",
             "Sampel berpasangan (replay & bayangan):\nUji-t berpasangan (normal) atau\nWilcoxon signed-rank (non-normal)"],
            ["H2", "E & QoS klien per jam (delay,\njitter, loss, throughput; U sbg\npembanding): D vs A",
             "Berpasangan (replay/bayangan) atau\nMann–Whitney U (fase produksi blok\nwaktu seimbang A vs D)"],
        ],
        col_widths=[0.62, 2.46, 3.00], font_size=7.6
    )

    # Bottom-Right: Stratifikasi Kondisi Lingkungan (2.7.5)
    add_rect(S[22], 6.82, 4.78, 6.08, 2.16, fill=C_PURPLE_T, line=C_PURPLE, lw=1.2, rounded=True, radius=0.08)
    add_textbox(S[22], 6.96, 4.86, 5.80, 0.28, "Analisis Stratifikasi Kondisi Lingkungan (Subbab 2.7.5):",
                size=8.5, color=C_PURPLE, bold=True)
    add_textbox(S[22], 6.96, 5.16, 5.80, 1.68,
                "1. Strata Headroom (Longgar vs Langka):\n"
                "   Menguji klaim inti tesis — apakah asimetri optimum benar-benar mengecil ketika kapasitas cadangan menipis.\n"
                "2. Strata Cuaca (Hujan vs Cerah):\n"
                "   Menguji konsistensi kinerja terhadap gangguan atmosferik (rain fade) pada LEO.\n"
                "3. Strata Jam Beban (Sibuk vs Normal):\n"
                "   Menguji keunggulan baik pada ketidakstabilan LEO maupun oversubscription FO.\n"
                "• Dilengkapi ukuran efek (Cohen's d / r) & selang kepercayaan bootstrap 95%.",
                size=7.7, color=C_NAVY, line_sp=1.18)
    set_notes(S[22], "[SLIDE CADANGAN B15 / Q&A]\nGunakan untuk menjawab seluruh pertanyaan metodologi: bagaimana perbandingan adil tanpa router kembar (replay + bayangan counterfactual + blok waktu seimbang A vs D), bagaimana uji statistik non-parametrik, dan bagaimana menguji klaim headroom lewat stratifikasi.")

    # Save presentation
    prs.save(OUT_PPTX)

    total_sec = sum(main_durations.values())
    total_w = sum(main_words.values())
    print(f"SAVED: {OUT_PPTX}")
    print(f"Total slides: {len(prs.slides)} (7 Main + 15 Backup)")
    print(f"Main speaker notes total duration: {total_sec} s ({total_sec//60}m {total_sec%60:02d}s) | words: {total_w} (~{total_w/(total_sec/60):.0f} wpm)")
    for k in range(1, 8):
        print(f"  S{k}: {main_durations[k]}s ({main_words[k]} kata)")
    assert len(prs.slides) == 22, "Must be exactly 22 slides!"
    assert total_sec <= 270, f"Main speaker notes duration {total_sec}s exceeds 4m30s (270s)!"


if __name__ == "__main__":
    build()
