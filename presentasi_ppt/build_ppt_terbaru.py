"""
Build the brand-new 12-slide Thesis Proposal Seminar Presentation (.pptx):
  Slide  1    : Cover / Judul
  Slide  2-3  : 1. Latar Belakang dan Permasalahan
  Slide  4-5  : 2. Research Gap dan Kebaruan
  Slide  6-8  : 3. Metodologi Penelitian
  Slide  9-10 : 4. Rancangan Eksperimen dan Pengujian
  Slide 11-12 : 5. Target Hasil dan Kontribusi Penelitian

All numbers, tables, hypotheses, and citations come strictly from proposal_baru.docx.
"""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml

BASE_DIR = r"c:\Users\kasmi\OneDrive\Dokumen\GitHub\proposal_finising\presentasi_ppt"
ASSETS = os.path.join(BASE_DIR, "assets_terbaru")
OUT_PPTX = os.path.join(BASE_DIR, "Presentasi_Seminar_Proposal_Terbaru_2026.pptx")

# Palette
C_NAVY = RGBColor(0x0F, 0x29, 0x42)
C_BLUE = RGBColor(0x1D, 0x5F, 0xA7)
C_BLUE_PALE = RGBColor(0xEF, 0xF6, 0xFF)
C_BLUE_LIGHT = RGBColor(0xDB, 0xEA, 0xFE)
C_GREEN = RGBColor(0x15, 0x80, 0x3D)
C_GREEN_LIGHT = RGBColor(0xDC, 0xFC, 0xE7)
C_RED = RGBColor(0xB9, 0x1C, 0x1C)
C_RED_LIGHT = RGBColor(0xFE, 0xE2, 0xE2)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_DARK = RGBColor(0xB4, 0x53, 0x09)
C_AMBER_LIGHT = RGBColor(0xFE, 0xF3, 0xC7)
C_SLATE = RGBColor(0x1E, 0x29, 0x3B)
C_TEXT = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
C_BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)
C_PILL_BG = RGBColor(0xF1, 0xF5, 0xF9)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Arial"

SECTIONS = [
    "1. Latar Belakang & Permasalahan",
    "2. Research Gap & Kebaruan",
    "3. Metodologi Penelitian",
    "4. Rancangan Eksperimen",
    "5. Target Hasil & Kontribusi",
]

TOTAL_SLIDES = 12


def set_slide_bg(slide, color=C_WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fc=C_WHITE, ec=None, lw=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = 0.08
    if fc is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fc
    else:
        sh.fill.background()
    if ec is not None:
        sh.line.color.rgb = ec
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_textbox(slide, x, y, w, h, text="", fs=10.5, bold=False, italic=False,
                color=C_SLATE, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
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


def add_bullets(slide, x, y, w, h, items, fs=10.2, color=C_TEXT, space_after=5, line_spacing=1.18):
    """items: list of (bold_prefix, normal_rest) tuples or plain strings."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = line_spacing
        if isinstance(item, tuple):
            prefix, rest = item
            r0 = p.add_run()
            r0.text = "▪  " + prefix
            r0.font.name = FONT
            r0.font.size = Pt(fs)
            r0.font.bold = True
            r0.font.color.rgb = C_NAVY
            if rest:
                r1 = p.add_run()
                r1.text = rest
                r1.font.name = FONT
                r1.font.size = Pt(fs)
                r1.font.color.rgb = color
        else:
            r0 = p.add_run()
            r0.text = "▪  " + item
            r0.font.name = FONT
            r0.font.size = Pt(fs)
            r0.font.color.rgb = color
    return tb


def add_card(slide, x, y, w, h, title, items, accent=C_BLUE, bg=C_BG_SOFT,
             title_fs=11.0, body_fs=9.6, space_after=4):
    add_rect(slide, x, y, w, h, fc=bg, ec=C_BORDER, lw=0.9, rounded=True)
    # Left vertical accent stripe
    add_rect(slide, x, y + 0.06, 0.07, h - 0.12, fc=accent, ec=None)
    add_textbox(slide, x + 0.16, y + 0.08, w - 0.24, 0.30, title,
                fs=title_fs, bold=True, color=accent)
    add_bullets(slide, x + 0.16, y + 0.39, w - 0.24, h - 0.45, items,
                fs=body_fs, color=C_TEXT, space_after=space_after, line_spacing=1.16)


def add_picture_fit(slide, img_path, x, y, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = max_w / max_h
    if ratio > box_ratio:
        w = max_w
        h = max_w / ratio
    else:
        h = max_h
        w = max_h * ratio
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    return slide.shapes.add_picture(img_path, Inches(px), Inches(py), width=Inches(w), height=Inches(h))


def add_notes(slide, text):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.text = text


def add_chrome(slide, sec_idx, slide_no, title, subtitle, citation=""):
    """Consistent header breadcrumb bar, title, takeaway subtitle, divider, and footer."""
    set_slide_bg(slide, C_WHITE)

    # Top thin navy strip
    add_rect(slide, 0, 0, 13.333, 0.06, fc=C_NAVY)

    # 5 section breadcrumb pills
    pill_y = 0.14
    pill_h = 0.26
    total_w = 12.43
    gap = 0.10
    pw = (total_w - gap * 4) / 5.0
    for i, label in enumerate(SECTIONS):
        px = 0.45 + i * (pw + gap)
        active = (i == sec_idx)
        sh = add_rect(slide, px, pill_y, pw, pill_h,
                      fc=C_NAVY if active else C_PILL_BG,
                      ec=C_NAVY if active else C_BORDER, lw=0.6, rounded=True)
        if len(sh.adjustments) > 0:
            sh.adjustments[0] = 0.35
        add_textbox(slide, px, pill_y, pw, pill_h, label,
                    fs=8.0, bold=active,
                    color=C_WHITE if active else C_MUTED,
                    align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Title & Subtitle
    add_textbox(slide, 0.45, 0.48, 12.43, 0.38, title, fs=19.5, bold=True, color=C_NAVY)
    add_textbox(slide, 0.45, 0.85, 12.43, 0.28, subtitle, fs=10.3, color=C_MUTED)

    # Divider line with accent bar
    add_rect(slide, 0.45, 1.16, 12.43, 0.015, fc=C_BORDER)
    add_rect(slide, 0.45, 1.15, 1.60, 0.035, fc=C_BLUE)

    # Footer separator + text
    add_rect(slide, 0.45, 7.08, 12.43, 0.012, fc=C_BORDER)
    if citation:
        add_textbox(slide, 0.45, 7.12, 8.60, 0.28, citation, fs=7.8, italic=True, color=C_MUTED,
                    valign=MSO_ANCHOR.MIDDLE)
    add_textbox(slide, 9.10, 7.12, 3.78, 0.28,
                f"Kasmil Papalia · Magister Teknik Informatika UNHAS   |   {slide_no:02d} / {TOTAL_SLIDES:02d}",
                fs=8.0, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)


def style_table_cell(cell, text, fs=8.8, bold=False, color=C_SLATE, bg=None,
                     align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE):
    cell.vertical_anchor = valign
    cell.margin_left = Inches(0.07)
    cell.margin_right = Inches(0.07)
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


def set_cell_borders(cell, color_hex="CBD5E1", sz="6"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        old = tcPr.find(qn(f"a:{edge}"))
        if old is not None:
            tcPr.remove(old)
        ln = parse_xml(
            f'<a:{edge} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="{int(sz)*1270}">'
            f'<a:solidFill><a:srgbClr val="{color_hex}"/></a:solidFill></a:{edge}>'
        )
        tcPr.append(ln)


# ==============================================================================
# BUILD ALL 12 SLIDES
# ==============================================================================
def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: COVER / JUDUL
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_WHITE)

    # Left deep-navy structural band
    add_rect(s1, 0, 0, 0.32, 7.5, fc=C_NAVY)
    add_rect(s1, 0.32, 0, 0.08, 7.5, fc=C_BLUE)

    # Top badge: SEMINAR PROPOSAL TESIS
    badge = add_rect(s1, 0.72, 0.55, 3.05, 0.36, fc=C_BLUE_PALE, ec=C_BLUE, lw=1.0, rounded=True)
    badge.adjustments[0] = 0.35
    add_textbox(s1, 0.72, 0.55, 3.05, 0.36, "SEMINAR PROPOSAL TESIS · 2026",
                fs=9.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # UNHAS Logo top-left next to badge? Better: bottom-left beside institution text (like Pedoman UNHAS!)
    # Title ID
    add_textbox(
        s1, 0.72, 1.12, 7.05, 2.05,
        "Pengembangan Histeresis Asimetris Sekuensial untuk Penyesuaian Rasio Dinamis Pembagian Beban Multi-WAN Fiber Optic dan Satelit LEO",
        fs=22.0, bold=True, color=C_NAVY, line_spacing=1.18
    )
    add_textbox(
        s1, 0.72, 3.16, 7.05, 0.42,
        "(Studi Kasus: Per-Connection Classifier pada Router MikroTik)",
        fs=13.0, bold=True, color=C_BLUE
    )
    add_textbox(
        s1, 0.72, 3.60, 7.05, 0.65,
        "Development of Asymmetric Sequential Hysteresis for Dynamic Ratio Adjustment in Multi-WAN Fiber–LEO Satellite Load Balancing",
        fs=10.2, italic=True, color=C_MUTED, line_spacing=1.22
    )

    # Divider
    add_rect(s1, 0.72, 4.38, 6.85, 0.02, fc=C_BORDER)
    add_rect(s1, 0.72, 4.37, 1.80, 0.04, fc=C_AMBER)

    # Presenter & Advisor info
    add_textbox(s1, 0.72, 4.58, 3.40, 0.25, "PENELITI", fs=8.3, bold=True, color=C_MUTED)
    add_textbox(s1, 0.72, 4.80, 3.40, 0.30, "Kasmil Papalia", fs=13.5, bold=True, color=C_NAVY)
    add_textbox(s1, 0.72, 5.10, 3.40, 0.26, "NIM: D082252011", fs=10.5, color=C_TEXT)

    add_textbox(s1, 4.25, 4.58, 3.55, 0.25, "PEMBIMBING", fs=8.3, bold=True, color=C_MUTED)
    add_textbox(s1, 4.25, 4.80, 3.55, 0.30, "Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.", fs=11.0, bold=True, color=C_NAVY)
    add_textbox(s1, 4.25, 5.10, 3.55, 0.26, "NIP: 19750313 200912 1 003", fs=9.5, color=C_TEXT)

    # Bottom Institution + UNHAS Logo
    logo_path = os.path.join(ASSETS, "logo_unhas.png")
    if os.path.exists(logo_path):
        add_picture_fit(s1, logo_path, 0.72, 5.75, 0.95, 1.15)
        inst_x = 1.78
    else:
        inst_x = 0.72
    add_textbox(
        s1, inst_x, 5.80, 5.95, 1.10,
        "Program Studi Magister Teknik Informatika\nDepartemen Teknik Informatika · Fakultas Teknik\nUniversitas Hasanuddin · Gowa · 2026",
        fs=10.5, bold=True, color=C_NAVY, line_spacing=1.32
    )

    # Right side: bespoke conceptual schematic
    add_picture_fit(s1, os.path.join(ASSETS, "fig_s01_cover.png"), 7.95, 0.78, 5.05, 5.95)

    # Agenda strip bottom right
    add_textbox(
        s1, 7.95, 6.80, 5.05, 0.45,
        "Alur Paparan:  Latar Belakang → Gap & Kebaruan → Metodologi → Eksperimen → Target & Kontribusi",
        fs=8.0, italic=True, color=C_MUTED, align=PP_ALIGN.CENTER
    )

    add_notes(s1, (
        "Assalamualaikum warahmatullahi wabarakatuh. Selamat pagi/siang Bapak dan Ibu dosen penguji. "
        "Saya Kasmil Papalia akan memaparkan proposal tesis berjudul 'Pengembangan Histeresis Asimetris Sekuensial "
        "untuk Penyesuaian Rasio Dinamis Pembagian Beban Multi-WAN Fiber Optic dan Satelit LEO', dengan studi kasus "
        "PCC pada router MikroTik. Paparan dibagi menjadi lima bagian utama: latar belakang dan permasalahan, "
        "research gap dan kebaruan, metodologi penelitian, rancangan eksperimen, serta target hasil dan kontribusi."
    ))

    # ------------------------------------------------------------------
    # SLIDE 2: BAGIAN 1 — LATAR BELAKANG & PERMASALAHAN (TOPOLOGI & PCC)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_chrome(
        s2, 0, 2,
        "Multi-WAN FO–LEO Heterogen & Keterbatasan Pembagian Beban Statis",
        "Rasio PCC tetap tidak merespons degradasi jalur, sementara komitmen NAT menambatkan koneksi pada jalur bermasalah",
        "Sumber: Studi pendahuluan RT/RW Net Desa Waeura (2026); Ma et al. (2023); Garcia et al. (2025); Ullah et al. (2025); Cui et al. (2002)."
    )

    add_picture_fit(s2, os.path.join(ASSETS, "fig_s02_topologi_pcc.png"), 0.45, 1.30, 8.20, 5.65)

    # Right summary cards (3 compact stacked cards)
    add_card(
        s2, 8.82, 1.32, 4.06, 1.75,
        "1. Heterogenitas FO vs Satelit LEO",
        [
            ("Fiber Optic: ", "latensi rendah, tetapi rentan oversubscription & degradasi operasional (57% siklus buruk sesi 17–18 Nov)."),
            ("LEO Starlink: ", "rain fade (median 137→90 Mbps) & lonjakan transien periodik tiap 15 detik."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.5, body_fs=9.1
    )
    add_card(
        s2, 8.82, 3.22, 4.06, 1.75,
        "2. Risiko Bersama (SRLG) & Beban Puncak",
        [
            ("Korelasi LEO: ", "P(SL-B buruk | SL-A buruk) = 0,64 (≈86× peluang dasar) — keduanya bukan cadangan independen."),
            ("Kapasitas: ", "beban puncak 174 Mbps (rerata 110 Mbps) melampaui batas FO (82 Mbps) → semua jalur dibutuhkan."),
        ],
        accent=C_AMBER_DARK, bg=C_AMBER_LIGHT, title_fs=10.5, body_fs=9.1
    )
    add_card(
        s2, 8.82, 5.12, 4.06, 1.82,
        "3. Sifat Mengikat Komitmen Per-Koneksi",
        [
            ("Tambatan NAT: ", "perubahan rasio PCC hanya memengaruhi koneksi baru; sesi lama tetap di gateway awal."),
            ("Dilema: ", "evakuasi lambat / pulih terlalu cepat menjebak koneksi baru di jalur rusak sepanjang umur sesi."),
        ],
        accent=C_RED, bg=C_RED_LIGHT, title_fs=10.5, body_fs=9.1
    )

    add_notes(s2, (
        "Pada jaringan nyata lokasi penelitian, kami menggabungkan satu jalur Fiber Optic IndiHome dengan dua terminal "
        "Starlink LEO melalui router MikroTik RB1100AHx4. Ketiga jalur ini heterogen: FO bisa turun karena gangguan "
        "operasional, sedangkan Starlink mengalami rain fade skala menit dan lonjakan latensi periodik 15 detik. "
        "Lebih penting lagi, data awal membuktikan kedua Starlink berbagi risiko bersama dengan peluang 0,64—sekitar "
        "86 kali peluang dasar—dan beban puncak mencapai 174 Mbps, jauh di atas kapasitas FO 82 Mbps. "
        "Karena PCC statis memakai rasio tetap 1:1:1 dan NAT menambatkan koneksi ke gateway awal, koneksi baru tetap "
        "dikirim ke jalur yang terdegradasi."
    ))

    # ------------------------------------------------------------------
    # SLIDE 3: BAGIAN 1 — BUKTI EMPIRIS PRA-PENELITIAN & RUMUSAN MASALAH
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_chrome(
        s3, 0, 3,
        "Bukti Empiris Pra-Penelitian & Rumusan Masalah",
        "Rekaman 106 jam membuktikan histeresis asimetris menekan flapping 84,5%, tetapi asimetri tetap tidak optimal di semua kondisi",
        "Data empiris: Kolektor read-only produksi (5 sesi awal 45 jam & 19 sesi lanjutan 105,8–106,0 jam, 13 Nov–3 Des 2026)."
    )

    add_picture_fit(s3, os.path.join(ASSETS, "fig_s03_empiris.png"), 0.45, 1.28, 12.43, 3.92)

    # Bottom Left: Rumusan Masalah (verbatim Subbab 1.3)
    add_rect(s3, 0.45, 5.32, 7.65, 1.64, fc=C_NAVY, ec=C_NAVY, rounded=True)
    add_textbox(s3, 0.65, 5.42, 7.25, 0.28, "RUMUSAN MASALAH (SUBBAB 1.3)",
                fs=9.0, bold=True, color=C_AMBER_LIGHT)
    add_textbox(
        s3, 0.65, 5.74, 7.25, 1.10,
        "“Bagaimana meningkatkan keandalan koneksi jaringan multi-WAN ketika terjadi degradasi kualitas jalur ISP berdasarkan parameter packet loss dan RTT?”",
        fs=12.2, bold=True, color=C_WHITE, line_spacing=1.28
    )

    # Bottom Right: 3 Dilemma Metrics E, U, F
    add_rect(s3, 8.28, 5.32, 4.60, 1.64, fc=C_BG_SOFT, ec=C_BLUE, lw=1.2, rounded=True)
    add_textbox(s3, 8.46, 5.41, 4.25, 0.28, "TIGA METRIK DILEMA KEPUTUSAN",
                fs=9.2, bold=True, color=C_BLUE)
    add_bullets(s3, 8.46, 5.72, 4.25, 1.18, [
        ("Paparan (E): ", "porsi koneksi baru masuk jalur buruk."),
        ("Kapasitas Tertahan (U): ", "kapasitas sehat yang ditahan (21% pada ×8 di sesi 25 Nov)."),
        ("Osilasi (F): ", "frekuensi rekonfigurasi/flapping per jam."),
    ], fs=9.2, space_after=3)

    add_notes(s3, (
        "Grafik kiri menunjukkan bukti empiris 19 sesi selama sekitar 106 jam: aturan k-sampel berturut memicu "
        "387 kali perubahan status pada Starlink A, sementara CUSUM asimetris menekannya hingga 60 kali—turun 84,5%, "
        "dengan alarm palsu bersih 0,00 per jam pada jalur FO. Namun grafik kanan memperlihatkan inti persoalan: "
        "asimetri tetap 4 kali sangat efektif saat degradasi nyata 13 November (menurunkan paparan E dari 6,62% "
        "menjadi 0,18%), tetapi pada sesi 25 November yang didominasi gangguan singkat 4 detik, asimetri besar 8 kali "
        "justru menahan 21% kapasitas sehat demi penurunan paparan yang sangat tipis. Karena itu rumusan masalah kami "
        "berfokus pada peningkatan keandalan multi-WAN berbasis packet loss dan RTT dengan menyeimbangkan E, U, dan F."
    ))

    # ------------------------------------------------------------------
    # SLIDE 4: BAGIAN 2 — STATE OF THE ART & RESEARCH GAP
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_chrome(
        s4, 1, 4,
        "State of the Art & Pemetaan Research Gap",
        "Sintesis 19 studi rujukan (Lampiran 1, Tabel 10) menunjukkan celah integrasi uji sekuensial, komitmen per-koneksi, dan headroom",
        "Rujukan utama: Page (1954); Lorden (1971); Cui (2002); Natarajan (2009); Alhabo (2018); Juan (2022); Tournaire (2023); Ali (2025); Troia (2025)."
    )

    # Native crisp PowerPoint comparison table
    rows, cols = 7, 7
    tbl_shape = s4.shapes.add_table(rows, cols, Inches(0.45), Inches(1.32), Inches(12.43), Inches(4.32))
    tbl = tbl_shape.table
    col_widths = [2.45, 2.25, 1.35, 1.35, 1.65, 1.35, 2.03]
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    headers = [
        "Klaster Penelitian Terdahulu",
        "Contoh Rujukan Utama",
        "Deteksi Sekuensial",
        "Asimetri Evakuasi–Pulih",
        "Ambang dari Komitmen & Headroom",
        "Sadar SRLG",
        "Celah / Keterbatasan Utama",
    ]
    for ci, htxt in enumerate(headers):
        c = tbl.cell(0, ci)
        style_table_cell(c, htxt, fs=8.7, bold=True, color=C_WHITE, bg=C_NAVY, align=PP_ALIGN.CENTER)
        set_cell_borders(c, "0F2942", "6")

    data_rows = [
        ("PCC Statis MikroTik", "Amalia (2022); Arfianita (2024); Duliades (2026)", "✗", "✗", "✗", "✗",
         "Rasio tetap 1:1:1; tidak ada umpan balik kondisi jalur real-time"),
        ("Flow-Aware Hash, SD-WAN & ML", "Cao (2000); Troia (2025); Ali et al. (2025)", "△", "✗", "✗", "✗",
         "Ambang SLA/timer heuristik atau ANN berat; abaikan osilasi & komitmen NAT"),
        ("Histeresis Handover & Auto-Scaling", "Alhabo (2018); Juan (2022); Tournaire (2023)", "✗", "✓", "△", "✗",
         "Margin heuristik/MDP domain seluler & cloud; bukan multi-WAN berbasis hash"),
        ("CUSUM Sekuensial Klasik & Jaringan", "Page (1954); Lorden (1971); Tartakovsky (2006)", "✓", "✗", "✗", "✗",
         "Ambang tetap berbasis ARL satu arah; tidak dikaitkan konsekuensi & kapasitas"),
        ("SRLG & Multipath Transport", "Cui et al. (2002); Natarajan et al. (2009)", "✗", "△", "✗", "✓",
         "Lapisan transport (SCTP) / backup pasif; tanpa adaptasi headroom per-koneksi"),
        ("USULAN PENELITIAN INI", "Histeresis Asimetris Sekuensial + Ambang Adaptif", "✓", "✓", "✓", "✓",
         "CUSUM 2 arah + ambang analitis (λ, L, H) + SRLG + validasi PCC & nftables"),
    ]

    for ri, row in enumerate(data_rows, start=1):
        is_prop = (ri == len(data_rows))
        row_bg = C_GREEN_LIGHT if is_prop else (C_WHITE if ri % 2 == 1 else C_BG_SOFT)
        for ci, val in enumerate(row):
            c = tbl.cell(ri, ci)
            if ci in (2, 3, 4, 5):
                if val == "✓":
                    vcol = C_GREEN
                elif val == "△":
                    vcol = C_AMBER_DARK
                else:
                    vcol = C_RED
                style_table_cell(c, val, fs=12.0, bold=True, color=vcol, bg=row_bg, align=PP_ALIGN.CENTER)
            else:
                style_table_cell(c, val, fs=8.5, bold=(ci == 0 or is_prop),
                                 color=C_NAVY if (ci == 0 or is_prop) else C_TEXT,
                                 bg=row_bg, align=PP_ALIGN.LEFT)
            set_cell_borders(c, "15803D" if is_prop else "CBD5E1", "8" if is_prop else "5")

    # Bottom Research Gap Synthesis Box
    add_rect(s4, 0.45, 5.78, 12.43, 1.18, fc=C_AMBER_LIGHT, ec=C_AMBER, lw=1.3, rounded=True)
    add_rect(s4, 0.45, 5.84, 0.10, 1.06, fc=C_AMBER)
    add_textbox(s4, 0.68, 5.86, 12.05, 0.28, "KESENJANGAN PENELITIAN (RESEARCH GAP — SUBBAB 1.2.10)",
                fs=9.6, bold=True, color=C_AMBER_DARK)
    add_textbox(
        s4, 0.68, 6.16, 12.05, 0.72,
        "Belum ditemukan penelitian yang menurunkan asimetri ambang deteksi perubahan sekuensial secara analitis dari dinamika operasional jalur, komitmen per-koneksi (λ dan umur koneksi), dan headroom kapasitas untuk pembagian beban multi-WAN berbasis hash yang memiliki risiko bersama (SRLG).   (Keterangan: ✓ terpenuhi  |  △ parsial  |  ✗ belum ada)",
        fs=9.8, color=C_NAVY, line_spacing=1.24
    )

    add_notes(s4, (
        "Dari telaah 19 publikasi utama pada Tabel 10 Lampiran 1, kami mengelompokkannya menjadi lima klaster. "
        "Studi PCC MikroTik masih memakai rasio statis. Literatur SD-WAN dan agregasi multi-ISP memakai ambang heuristik "
        "atau model machine learning yang berat. Histeresis pada handover seluler dan auto-scaling sudah mengakui manfaat "
        "ambang asimetris, tetapi berada di domain berbeda dan tidak menyertakan komitmen per-koneksi. Sementara CUSUM klasik "
        "optimal secara statistik tetapi memakai ambang tetap. Celah inilah yang kami isi secara langsung."
    ))

    # ------------------------------------------------------------------
    # SLIDE 5: BAGIAN 2 — KEBARUAN (NOVELTY) & POSISI ILMIAH
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_chrome(
        s5, 1, 5,
        "Kebaruan Penelitian (Novelty) & Posisi Ilmiah",
        "Asimetri ambang tidak lagi ditetapkan secara heuristik, melainkan diturunkan dari konsekuensi komitmen per-koneksi dan headroom",
        "Dasar teoretis: Pendekatan orde-pertama Lorden (1971), Hukum Little L = K/λ (Little, 1961), dan pola offloading controller (Ali et al., 2025)."
    )

    add_picture_fit(s5, os.path.join(ASSETS, "fig_s05_novelty.png"), 0.45, 1.30, 7.10, 5.65)

    # Right column: 3 Pillars of Novelty + Scientific Position card
    add_card(
        s5, 7.75, 1.32, 5.13, 1.32,
        "Kebaruan 1 · Model Komitmen Per-Koneksi Eksplisit",
        [
            ("Kaitkan deteksi & NAT: ", "menghitung langsung biaya keterlambatan evakuasi dan pemulihan prematur terhadap λ, porsi w, serta umur koneksi E[min(L, G)]."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.3, body_fs=9.1
    )
    add_card(
        s5, 7.75, 2.75, 5.13, 1.36,
        "Kebaruan 2 · Penurunan Analitis Ambang Adaptif",
        [
            ("Pengganti heuristik: ", "ambang evakuasi h↓(t) dan pemulihan h↑(t) diturunkan dari fungsi objektif yang memuat divergensi KL dan bobot kapasitas β(H) sesuai headroom aktual."),
        ],
        accent=C_AMBER_DARK, bg=C_AMBER_LIGHT, title_fs=10.3, body_fs=9.1
    )
    add_card(
        s5, 7.75, 4.22, 5.13, 1.28,
        "Kebaruan 3 · Peta Aksi SRLG & Validasi Lintas Aktuator",
        [
            ("Sadar risiko bersama: ", "evakuasi Starlink dialihkan ke FO (bukan sesama LEO) dengan kuantisasi minimal, diuji pada PCC MikroTik dan Linux nftables."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=10.3, body_fs=9.1
    )

    # Scientific positioning highlight banner
    add_rect(s5, 7.75, 5.62, 5.13, 1.32, fc=C_NAVY, ec=C_NAVY, rounded=True)
    add_textbox(s5, 7.95, 5.71, 4.75, 0.28, "PENEGASAN POSISI ILMIAH",
                fs=9.2, bold=True, color=C_AMBER_LIGHT)
    add_textbox(
        s5, 7.95, 6.00, 4.75, 0.86,
        "Kontribusi ilmiah utama adalah lapisan keputusan histeresis asimetris sekuensial dengan ambang adaptif yang netral perangkat. PCC MikroTik ditempatkan sebagai studi kasus aktuator implementasi dan pengujian.",
        fs=9.3, color=C_WHITE, line_spacing=1.24
    )

    add_notes(s5, (
        "Diagram di sebelah kiri menjelaskan inti kebaruan kami. Pada pembagian beban per-koneksi, dua kesalahan keputusan "
        "punya biaya yang tidak setara: salah pulih atau telat evakuasi menjebak koneksi baru di jalur rusak sepanjang umur "
        "sesinya, sedangkan salah evakuasi hanya menahan kapasitas jalur sehat. Karena itu, saat headroom longgar, sistem "
        "memakai h-up jauh lebih besar dari h-down agar sangat berhati-hati sebelum pulih. Sebaliknya saat jam sibuk dan "
        "headroom menipis, bobot beta(H) naik sehingga jarak asimetri menyempit otomatis. Kami juga menegaskan di kotak kanan "
        "bawah: kontribusi ilmiah utamanya adalah lapisan keputusan yang netral vendor, bukan sekadar konfigurasi MikroTik."
    ))

    # ------------------------------------------------------------------
    # SLIDE 6: BAGIAN 3 — METODOLOGI PENELITIAN (R&D, NDLC, LOKASI, ALAT)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_chrome(
        s6, 2, 6,
        "Desain Penelitian, Tahapan NDLC, Lokasi & Infrastruktur",
        "Pendekatan Research & Development (R&D) berkerangka NDLC 3 bulan dipadukan kuasi-eksperimen berjenjang pada jaringan riil",
        "Sumber: Bab II Subbab 2.1–2.4, Tabel 1 (Jadwal 3 Bulan), Tabel 2 (Perangkat Keras), dan Tabel 3 (Perangkat Lunak); Amalia et al. (2022)."
    )

    add_picture_fit(s6, os.path.join(ASSETS, "fig_s06_ndlc.png"), 0.45, 1.28, 12.43, 3.05)

    # Bottom 3 structured cards
    add_card(
        s6, 0.45, 4.46, 3.98, 2.48,
        "Lokasi & Karakteristik Objek Nyata",
        [
            ("Lokasi: ", "RT/RW Net komersial Desa Waeura, Kec. Waplau, Kab. Buru, Maluku (±1 tahun operasi)."),
            ("Topologi: ", "1 FO IndiHome (ether3) + 2 Starlink LEO Gen 4 (ether1 & ether2)."),
            ("Justifikasi: ", "mewakili keterbatasan backbone terestrial Indonesia timur dengan pola trafik pelanggan riil."),
        ],
        accent=C_NAVY, bg=C_BG_SOFT, title_fs=10.3, body_fs=9.1
    )
    add_card(
        s6, 4.62, 4.46, 4.02, 2.48,
        "Perangkat Keras (Tabel 2)",
        [
            ("Router Produksi: ", "MikroTik RB1100AHx4 (ARM) sebagai eksekutor PCC."),
            ("Server Kontroler: ", "Mini-PC / Raspberry Pi (≥4-core, RAM 4 GB, storage 32 GB)."),
            ("Akses & Uji: ", "Modem/ONT ZTE, 2× Starlink Gen 4, Switch 24-port, Switch uji 5–8 port, Laptop uji (Core Ultra 5)."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.3, body_fs=9.1
    )
    add_card(
        s6, 8.83, 4.46, 4.05, 2.48,
        "Perangkat Lunak & Kolektor (Tabel 3)",
        [
            ("Sistem & Bahasa: ", "RouterOS 7.22.2 (API-SSL), Ubuntu Server 22.04 LTS, Python 3.11.9."),
            ("Pustaka & Log: ", "librouteros ≥ 3.2, NumPy/SciPy/pandas, penyimpanan deret waktu JSONL."),
            ("Pembanding & Uji: ", "Linux nftables (jhash), tc/netem, Wireshark, ping, iperf3, speedtest-cli."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=10.3, body_fs=9.1
    )

    add_notes(s6, (
        "Metodologi kami memadukan Research and Development berkerangka NDLC enam tahap selama tiga bulan dengan "
        "evaluasi kuasi-eksperimental. Agar aman terhadap pelanggan komersial di Desa Waeura, Kabupaten Buru, pengujian "
        "dilakukan berjenjang: dimulai dari replay offline atas rekaman probe yang identik, lalu mode bayangan read-only "
        "pada jaringan produksi, dan baru masuk fase aktif terbatas pada aturan mangle dengan tombol rollback seketika. "
        "Di bagian bawah tercantum spesifikasi perangkat keras dan lunak riil yang sudah diverifikasi lewat API-SSL."
    ))

    # ------------------------------------------------------------------
    # SLIDE 7: BAGIAN 3 — ARSITEKTUR & FLOWCHART DUA LOOP
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_chrome(
        s7, 2, 7,
        "Arsitektur & Alur Kerja Sistem Dua Loop Paralel",
        "Pemisahan skala waktu menjaga operasi keputusan tetap ringan (±6 dtk) sementara adaptasi ambang berjalan periodik (2 mnt)",
        "Sumber: Subbab 2.5.1–2.5.6 & Gambar 11 proposal_baru.docx (kontribusi penelitian ditandai garis putus-putus tebal melintasi kedua loop)."
    )

    add_picture_fit(s7, os.path.join(ASSETS, "fig_s07_flowchart_dua_loop.png"), 0.42, 1.24, 8.55, 5.76)

    # Right explanation panel (3 crisp takeaways)
    add_card(
        s7, 9.10, 1.30, 3.78, 1.78,
        "1. Pemisahan Dua Skala Waktu",
        [
            ("Loop Cepat (±6 dtk): ", "probe 2 target ping/WAN, klasifikasi pola, LLR, dan penjumlahan CUSUM 2 arah → komputasi sangat ringan."),
            ("Loop Lambat (2 mnt): ", "membaca stok koneksi K & laju baru λ (mangle), mengestimasi umur koneksi L = K/λ (Hukum Little) & headroom."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.2, body_fs=8.9
    )
    add_card(
        s7, 9.10, 3.20, 3.78, 1.88,
        "2. Makna Kotak Putus-Putus Tebal",
        [
            ("Inti Novelty: ", "bukan rumus CUSUM terpisah, melainkan kopling lintas-loop tempat ambang adaptif (h↓, h↑) menggantikan ambang statis."),
            ("Histeresis Dinamis: ", "zona penyangga asimetris terbentuk saat perbandingan bukti CUSUM memutuskan perubahan status."),
        ],
        accent=C_AMBER_DARK, bg=C_AMBER_LIGHT, title_fs=10.2, body_fs=8.9
    )
    add_card(
        s7, 9.10, 5.20, 3.78, 1.72,
        "3. Aktuator & Tambatan NAT",
        [
            ("Event-Driven: ", "Reset CUSUM & SRLG hanya jalan jika status berubah; API-SSL hanya dipanggil bila bucket berubah."),
            ("Aman Sesi Aktif: ", "pembaruan PCC hanya berlaku untuk koneksi baru; koneksi lama tetap di gateway awal."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=10.2, body_fs=8.9
    )

    add_notes(s7, (
        "Diagram alur ini menunjukkan bagaimana sistem berjalan secara paralel pada dua skala waktu. Di sebelah kiri, "
        "Loop Cepat setiap sekitar 6 detik mengambil sampel packet loss dan RTT ke dua target ping pada FO, Starlink A, "
        "dan Starlink B, menyimpannya ke JSONL, mengklasifikasikan pola 00/01/10/11, menghitung LLR, dan memperbarui "
        "CUSUM dua arah. Di sebelah kanan, Loop Lambat setiap 2 menit menghitung stok koneksi, estimasi umur koneksi "
        "berdasarkan Hukum Little, headroom kapasitas, lalu memperbarui ambang aktif h-down dan h-up. "
        "Kotak putus-putus tebal yang melintasi kedua loop adalah inti kontribusi penelitian kami—titik kopling tempat "
        "ambang adaptif membentuk histeresis asimetris sekuensial. Jika status berubah, CUSUM di-reset, peta aksi SRLG "
        "dan kuantisasi minimal dijalankan, dan API-SSL hanya menulis ulang PCC bila pemetaan hash berubah."
    ))

    # ------------------------------------------------------------------
    # SLIDE 8: BAGIAN 3 — MEKANISME INTI (4 PANEL TEKNIS)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_chrome(
        s8, 2, 8,
        "Mekanisme Inti: Observasi, CUSUM Dua Arah, Ambang Adaptif & SRLG",
        "Menggabungkan kalibrasi empiris q₀ (Tabel 5–6), akumulasi bukti optimal Lorden, adaptasi headroom, dan pengalihan sadar risiko",
        "Data Panel 1: Kalibrasi awal rekaman produksi (Tabel 5 & 6, subbab 2.5.3). Panel 2 & 3 berlabel ilustrasi konsep (Pers. 1–10)."
    )

    add_picture_fit(s8, os.path.join(ASSETS, "fig_s08_mekanisme.png"), 0.45, 1.26, 12.43, 5.25)

    # Bottom concise formula anchor strip (clean, uncluttered)
    add_rect(s8, 0.45, 6.56, 12.43, 0.44, fc=C_BG_SOFT, ec=C_BORDER, lw=0.8, rounded=True)
    add_textbox(
        s8, 0.60, 6.59, 12.15, 0.38,
        "Ringkasan Kunci Model:   Sampel buruk: gagal / RTT > med(W) + 30 ms   |   CUSUM: S↓ = max(0, S↓ + ℓ), S↑ = max(0, S↑ − ℓ)   |   Headroom: Hₜ = max(0, (C_sehat − Bₜ)/C_sehat)   |   Kuantisasi: min. perubahan bucket",
        fs=8.5, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
    )

    add_notes(s8, (
        "Slide ini merinci empat mekanisme inti metode kami. Pertama, pada kalibrasi nyata Tabel 5 dan 6, sampel dinyatakan "
        "buruk bila gagal atau RTT melebihi median bergulir ditambah 30 ms; karena pola normal FO sangat bersih, nilai LLR "
        "degradasinya lebih tinggi (8,48) sehingga evakuasi FO lebih cepat sekitar 38 detik dibanding Starlink sekitar 100 detik. "
        "Kedua, CUSUM dua arah meredam lonjakan transien singkat sambil membentuk zona penyangga asimetris. Ketiga, ketika "
        "headroom menipis, bobot kapasitas naik sehingga jarak antara h-up dan h-down menyempit otomatis. Keempat, peta aksi "
        "SRLG memindahkan bucket Starlink A yang terdegradasi ke FO—bukan ke Starlink B—dengan mengubah sesedikit mungkin aturan mangle."
    ))

    # ------------------------------------------------------------------
    # SLIDE 9: BAGIAN 4 — RANCANGAN EKSPERIMEN: SKENARIO A–E & VARIABEL
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_chrome(
        s9, 3, 9,
        "Rancangan Eksperimen: Skenario A–E & Variabel Penelitian",
        "Lima konfigurasi diuji pada aliran probe identik (replay & shadow mode) serta blok waktu berimbang pada jaringan produksi",
        "Sumber: Subbab 2.6.1–2.6.2, Tabel 7 (Variabel Penelitian), dan Tabel 8 (Skenario Pengujian)."
    )

    # Left: Crisp table of Scenarios A–E (Tabel 8)
    add_textbox(s9, 0.45, 1.30, 6.95, 0.30, "Skenario Pengujian Komparatif (Tabel 8)",
                fs=11.0, bold=True, color=C_NAVY)

    t9 = s9.shapes.add_table(6, 3, Inches(0.45), Inches(1.66), Inches(6.95), Inches(4.28)).table
    t9.columns[0].width = Inches(0.60)
    t9.columns[1].width = Inches(2.05)
    t9.columns[2].width = Inches(4.30)

    for ci, h in enumerate(["Kode", "Skenario", "Konfigurasi Sistem & Peran dalam Uji"]):
        c = t9.cell(0, ci)
        style_table_cell(c, h, fs=9.0, bold=True, color=C_WHITE, bg=C_NAVY,
                         align=PP_ALIGN.CENTER if ci == 0 else PP_ALIGN.LEFT)
        set_cell_borders(c, "0F2942", "6")

    sc_rows = [
        ("A", "Baseline\n(PCC Statis)", "Rasio tetap 1:1:1 sesuai konfigurasi eksisting lokasi penelitian (pembanding utama H2)."),
        ("B", "Histeresis\nk-Sampel Berturut", "Status berubah setelah k sampel buruk/baik berturut-turut (acuan k = 3 + variasi k↑ = m·k↓; pembanding H1)."),
        ("C", "CUSUM\nSimetris", "CUSUM dua arah dengan ambang simetris h↑ = h↓ dan peta aksi SRLG identik dengan D (pembanding H1)."),
        ("D", "USULAN\n(Ambang Adaptif)", "CUSUM dua arah + ambang adaptif berbasis kondisi operasional (λ, L, H) + SRLG + kuantisasi minimal."),
        ("E", "Acuan Batas\n(FO + Failover)", "FO sebagai jalur utama dengan failover ke Starlink; pematok batas kurva E–U (bukan kandidat)."),
    ]
    for ri, (kode, nama, desc) in enumerate(sc_rows, start=1):
        is_d = (kode == "D")
        bg = C_GREEN_LIGHT if is_d else (C_WHITE if ri % 2 == 1 else C_BG_SOFT)
        k_bg = C_GREEN if is_d else (C_RED if kode == "A" else (C_AMBER if kode in ("B", "C") else C_MUTED))
        style_table_cell(t9.cell(ri, 0), kode, fs=10.5, bold=True, color=C_WHITE, bg=k_bg, align=PP_ALIGN.CENTER)
        style_table_cell(t9.cell(ri, 1), nama, fs=9.0, bold=True, color=C_NAVY, bg=bg)
        style_table_cell(t9.cell(ri, 2), desc, fs=8.7, bold=is_d, color=C_NAVY if is_d else C_TEXT, bg=bg)
        for ci in range(3):
            set_cell_borders(t9.cell(ri, ci), "15803D" if is_d else "CBD5E1", "8" if is_d else "5")

    # Bottom-left note on sensitivity & counterbalancing
    add_rect(s9, 0.45, 6.08, 6.95, 0.86, fc=C_BLUE_PALE, ec=C_BLUE, lw=1.0, rounded=True)
    add_textbox(
        s9, 0.62, 6.14, 6.62, 0.74,
        "Kontrol Fair Comparison:  (1) Pada replay & shadow mode, seluruh Skenario A–E memproses aliran probe yang 100% identik;  (2) Pada fase produksi aktif, Skenario A dan D dijalankan bergantian pada blok waktu berimbang (jam sibuk & normal sepadan).",
        fs=8.8, color=C_NAVY, line_spacing=1.24
    )

    # Right: Variable map diagram
    add_picture_fit(s9, os.path.join(ASSETS, "fig_s09_variabel.png"), 7.58, 1.30, 5.30, 5.65)

    add_notes(s9, (
        "Rancangan eksperimen membandingkan lima skenario A hingga E. Skenario A adalah PCC statis eksisting sebagai "
        "pembanding H2. Skenario B mewakili failover k-sampel berturut yang umum di lapangan, dan Skenario C adalah "
        "CUSUM dua arah simetris—keduanya menjadi pembanding H1 untuk mengisolasi dampak ambang adaptif kami pada "
        "Skenario D. Skenario E (FO utama dengan failover) hanya dipakai sebagai acuan batas kurva E–U. "
        "Di kanan terlihat pemetaan lengkap variabel bebas, kontrol, penyerta untuk stratifikasi cuaca dan beban, "
        "serta variabel terikat meliputi E, U, F, tunda deteksi, alarm palsu, dan QoS sisi klien."
    ))

    # ------------------------------------------------------------------
    # SLIDE 10: BAGIAN 4 — PROTOKOL PENGUJIAN & ANALISIS STATISTIK
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_chrome(
        s10, 3, 10,
        "Protokol Pengujian Berjenjang & Rencana Analisis Statistik",
        "Kombinasi uji lapangan, injeksi gangguan terkendali pada dua aktuator, dan uji hipotesis berpasangan dengan ukuran efek",
        "Sumber: Subbab 2.6.3–2.6.4, Subbab 2.7.1–2.7.5, dan Tabel 9 (Uji Hipotesis)."
    )

    add_picture_fit(s10, os.path.join(ASSETS, "fig_s10_protokol.png"), 0.45, 1.28, 12.43, 3.22)

    # Bottom Left: Statistical Pipeline (Tabel 9)
    add_card(
        s10, 0.45, 4.62, 7.55, 2.34,
        "Alur Analisis Statistik & Uji Hipotesis (Subbab 2.7 & Tabel 9)",
        [
            ("1. Deskriptif & Kurva E–U: ", "rerata, median, simpangan baku, deret waktu CUSUM, serta sapuan titik operasi E–U."),
            ("2. Uji Normalitas: ", "Shapiro–Wilk (p > 0,05 → parametrik; p ≤ 0,05 → non-parametrik)."),
            ("3. Uji Beda (α = 0,05): ", "Paired t-test / Wilcoxon signed-rank untuk data berpasangan (H1: D vs B, D vs C; H2 berpasangan); Mann–Whitney U untuk fase produksi berurutan (A vs D)."),
            ("4. Signifikansi Praktis: ", "dilengkapi effect size (Cohen's d atau r) dan interval kepercayaan bootstrap 95%."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.3, body_fs=9.1, space_after=3
    )

    # Bottom Right: Stratification & Flapping Analysis
    add_card(
        s10, 8.18, 4.62, 4.70, 2.34,
        "Analisis Stratifikasi & Audit Flapping",
        [
            ("Strata Headroom (Klaim Inti): ", "headroom longgar vs langka — membuktikan asimetri optimum menyempit saat kapasitas ketat."),
            ("Strata Cuaca & Beban: ", "hujan vs cerah (stabilitas LEO) dan jam sibuk vs normal (stabilitas FO)."),
            ("Audit Rekonfigurasi (F): ", "garis waktu status B, C, D berdampingan; komponen remap transisi & bobot dilaporkan terpisah."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=10.3, body_fs=9.1, space_after=4
    )

    add_notes(s10, (
        "Pengujian dirancang melalui empat tahap berurutan yang saling melengkapi: replay offline, mode bayangan "
        "tanpa menyentuh trafik pelanggan, pengujian terkendali pelengkap dengan tc/netem pada jam sepi—yang "
        "sekaligus menguji portabilitas pada dua aktuator berbeda yakni PCC RouterOS dan nftables Linux—serta "
        "penerapan aktif berimbang di jaringan produksi dengan rollback instan. Data kemudian dianalisis mulai dari "
        "uji normalitas Shapiro-Wilk, uji hipotesis berpasangan atau Mann-Whitney U pada alfa 0,05 lengkap dengan "
        "effect size dan bootstrap 95%, serta analisis stratifikasi cuaca, jam sibuk, dan headroom."
    ))

    # ------------------------------------------------------------------
    # SLIDE 11: BAGIAN 5 — TARGET HASIL, HIPOTESIS & KRITERIA KEBERHASILAN
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_chrome(
        s11, 4, 11,
        "Hipotesis Penelitian & Target Hasil yang Diharapkan",
        "Metode usulan (D) ditargetkan mendominasi kurva pertukaran E–U, meredam osilasi F, dan memperbaiki QoS klien saat degradasi",
        "Catatan akademik: Kurva kiri bersifat ilustratif (belum diuji di fase produksi aktif). Hipotesis mengacu Subbab 1.4 & Tabel 9."
    )

    add_picture_fit(s11, os.path.join(ASSETS, "fig_s11_target_pareto.png"), 0.45, 1.30, 6.45, 5.60)

    # Right column: H1, H2, and Measurable Targets
    add_card(
        s11, 7.08, 1.32, 5.80, 1.72,
        "Hipotesis 1 (H1) — Keunggulan Ambang Adaptif vs B & C",
        [
            ("Pernyataan: ", "ambang adaptif berbasis kondisi operasional menurunkan paparan E dan frekuensi rekonfigurasi F dibanding histeresis k-sampel (B) dan CUSUM simetris (C) pada kapasitas tertahan U yang setara."),
            ("Kriteria terima: ", "p < 0,05 (paired t-test / Wilcoxon) dengan arah E_D < E_B, E_C serta F_D < F_B, F_C."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=10.4, body_fs=9.1
    )
    add_card(
        s11, 7.08, 3.16, 5.80, 1.72,
        "Hipotesis 2 (H2) — Keunggulan Sistem Usulan vs PCC Statis (A)",
        [
            ("Pernyataan: ", "sistem usulan (D) menurunkan paparan E serta memperbaiki QoS sisi klien (delay, jitter, packet loss lebih rendah; throughput lebih tinggi) dibanding PCC statis (A) saat degradasi."),
            ("Kriteria terima: ", "p < 0,05 (paired / Mann–Whitney U) disertai ukuran efek bermakna dan U dilaporkan transparan."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=10.4, body_fs=9.1
    )
    add_card(
        s11, 7.08, 5.00, 5.80, 1.92,
        "Target Luaran Terukur Lainnya (Tujuan Subbab 1.5)",
        [
            ("Bukti Adaptivitas Headroom: ", "pada strata headroom sempit (jam sibuk / emulasi antrean), rasio asimetri h↑/h↓ terukur mengecil tanpa lonjakan E berlebih."),
            ("Portabilitas Lintas Aktuator: ", "perilaku deteksi, tunda, dan F konsisten pada PCC RouterOS MikroTik maupun Linux nftables (jhash)."),
            ("Keamanan Operasi: ", "beban komputasi loop cepat ringan (±6 dtk) dengan mekanisme rollback terverifikasi."),
        ],
        accent=C_NAVY, bg=C_BG_SOFT, title_fs=10.4, body_fs=9.0
    )

    add_notes(s11, (
        "Untuk membedakan dengan jelas antara data pra-penelitian dan target yang masih akan diuji, grafik di sisi kiri "
        "kami beri label eksplisit 'Ilustrasi Target Hipotesis'. Secara konseptual, Skenario D yang diusulkan ditargetkan "
        "berada paling dekat dengan sudut optimal kiri-bawah: menurunkan paparan E pada kapasitas tertahan U yang setara "
        "dibanding skenario B dan C sekaligus menekan osilasi F untuk menguji H1, serta menurunkan E dan memperbaiki QoS "
        "sisi klien dibanding PCC statis A untuk menguji H2. Selain signifikansi statistik p kurang dari 0,05, kami juga "
        "menargetkan verifikasi pengecilan asimetri saat headroom sempit dan konsistensi lintas aktuator PCC dan nftables."
    ))

    # ------------------------------------------------------------------
    # SLIDE 12: BAGIAN 5 — KONTRIBUSI PENELITIAN, BATASAN & PENUTUP
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_chrome(
        s12, 4, 12,
        "Kontribusi Penelitian, Batasan Utama & Penutup",
        "Menghadirkan landasan analitis bagi pembagian beban per-koneksi adaptif sekaligus solusi praktis berbiaya rendah untuk FO–LEO",
        "Sumber: Subbab 1.6.1 (Manfaat Teoretis), Subbab 1.6.2 (Manfaat Praktis), dan Subbab 1.7 (Batasan Masalah)."
    )

    # Top two large contribution cards
    add_card(
        s12, 0.45, 1.34, 6.05, 3.05,
        "Kontribusi Teoretis (Subbab 1.6.1)",
        [
            ("Integrasi Deteksi Sekuensial & Komitmen Per-Koneksi: ", "menghubungkan teori quickest change detection (CUSUM) secara eksplisit dengan sifat mengikat NAT per-koneksi (λ, umur sesi L)."),
            ("Penurunan Analitis Asimetri Ambang: ", "mengganti parameter heuristik menjadi rumus ambang adaptif (h↓, h↑) yang merespons headroom kapasitas secara dinamis."),
            ("Kerangka Umum Netral-Vendor: ", "model terpisah dari aktuator sehingga dapat digeneralisasi ke pembagi berbasis hash lain (ECMP, Linux nftables, dan SD-WAN)."),
        ],
        accent=C_BLUE, bg=C_BLUE_PALE, title_fs=11.5, body_fs=9.8, space_after=7
    )

    add_card(
        s12, 6.83, 1.34, 6.05, 3.05,
        "Kontribusi Praktis (Subbab 1.6.2)",
        [
            ("Otomatisasi Tanpa Flapping: ", "mengurangi intervensi manual operator dan osilasi konfigurasi melalui penyesuaian rasio otomatis berbasis kondisi jalur."),
            ("Keandalan FO–LEO Wilayah Terbatas: ", "membantu penyedia layanan internet di area minim backbone terestrial menjaga kualitas koneksi pelanggan tanpa perangkat proprietary mahal."),
            ("Siap Replikasi Berbiaya Terjangkau: ", "prototipe Python + API-SSL dan dokumentasi teknis lengkap yang mudah direplikasi oleh RT/RW Net, sekolah, dan kantor kecil-menengah."),
        ],
        accent=C_GREEN, bg=C_GREEN_LIGHT, title_fs=11.5, body_fs=9.8, space_after=7
    )

    # Middle concise scope/limitations strip (Subbab 1.7)
    add_rect(s12, 0.45, 4.55, 12.43, 0.88, fc=C_BG_SOFT, ec=C_BORDER, lw=1.0, rounded=True)
    add_rect(s12, 0.45, 4.61, 0.08, 0.76, fc=C_AMBER)
    add_textbox(s12, 0.65, 4.62, 12.08, 0.25, "RUANG LINGKUP & BATASAN UTAMA (SUBBAB 1.7)",
                fs=9.0, bold=True, color=C_AMBER_DARK)
    add_textbox(
        s12, 0.65, 4.89, 12.08, 0.48,
        "Topologi 3 WAN (1 FO + 2 LEO) pada 1 RT/RW Net komersial  ·  Probe aktif M = 2 target/WAN  ·  Aproksimasi orde-pertama Lorden (bukan MDP eksak)  ·  Hanya memengaruhi koneksi baru (tanpa migrasi sesi / MPTCP)  ·  Aktuator PCC RouterOS & nftables.",
        fs=8.8, color=C_TEXT, line_spacing=1.24
    )

    # Closing Banner
    add_rect(s12, 0.45, 5.62, 12.43, 1.30, fc=C_NAVY, ec=C_NAVY, rounded=True)
    add_textbox(s12, 0.70, 5.76, 11.93, 0.46, "Terima Kasih — Mohon Masukan dan Arahan Dewan Penguji",
                fs=17.5, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(
        s12, 0.70, 6.28, 11.93, 0.46,
        "Kasmil Papalia (D082252011)   |   Pembimbing: Dr. Eng. Ady Wahyudi Paundu, S.T., M.T.\nProgram Studi Magister Teknik Informatika · Fakultas Teknik · Universitas Hasanuddin · 2026",
        fs=9.8, color=C_BLUE_LIGHT, align=PP_ALIGN.CENTER, line_spacing=1.28
    )

    add_notes(s12, (
        "Sebagai penutup, penelitian ini diharapkan memberikan kontribusi teoretis berupa model analitis yang "
        "mengaitkan deteksi perubahan sekuensial dengan komitmen per-koneksi dan headroom secara netral vendor, "
        "serta kontribusi praktis berupa solusi multi-WAN FO–LEO otomatis berbiaya rendah bagi RT/RW Net, sekolah, "
        "dan kantor kecil-menengah di wilayah keterbatasan infrastruktur terestrial. Kami juga mencatat batasan ruang "
        "lingkup secara terbuka agar evaluasi tetap terukur. Terima kasih atas perhatian Bapak dan Ibu penguji; "
        "kami sangat mengharapkan masukan dan arahan untuk penyempurnaan penelitian ini."
    ))

    prs.save(OUT_PPTX)
    print("Saved PPTX:", OUT_PPTX)


if __name__ == "__main__":
    build()
